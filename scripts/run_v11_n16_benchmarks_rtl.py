#!/usr/bin/env python3
"""Ubuntu WSL Verilator + cocotb runner for CXL Scheduler V11 N=16 benchmarks (2,100 runs).

Reuses rtl_config_for_policy, Verilator lint/build flags, and cocotb VPI wiring from
scripts/run_v9_e4b_n16_rtl.py, plus shared WorkloadSpec/summary logic from
scripts/run_v11_n16_benchmarks_model.py.

Usage (inside Ubuntu WSL after ``source scripts/wsl_env.sh``):
  python3 -B scripts/run_v11_n16_benchmarks_rtl.py --lint-only
  python3 -B scripts/run_v11_n16_benchmarks_rtl.py --pilot --jobs 8
  python3 -B scripts/run_v11_n16_benchmarks_rtl.py --full --jobs 8
"""
from __future__ import annotations

import argparse
from concurrent.futures import ThreadPoolExecutor, as_completed
import datetime as dt
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
import time
from typing import Any

sys.dont_write_bytecode = True

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT / "scripts") not in sys.path:
    sys.path.insert(0, str(ROOT / "scripts"))

import run_verify as rv  # noqa: E402
import run_v9_e4b_n16_rtl as e4b  # noqa: E402
import run_v11_n16_benchmarks_model as v11m  # noqa: E402

PILOT_SEEDS = [101]
FULL_SEEDS = v11m.FULL_SEEDS
RTL_POLICIES = v11m.RTL_POLICIES

DEFAULT_OUT_DIR = ROOT / "artifacts/implementation/v11-n16-rtl-20261129"
DEFAULT_HOLDOUT = DEFAULT_OUT_DIR / "model-20seeds.json"
DEFAULT_TRACES_HOLDOUT = DEFAULT_OUT_DIR / "model-traces.json"
DEFAULT_BUILD_ROOT = Path(
    os.environ.get("CXL_BUILD_ROOT", str(Path.home() / ".cache/cxl-scheduler/build/v11-n16-rtl"))
)

TRACE_KEYS = (
    {("B1_H8", pol, 101) for pol in RTL_POLICIES}
    | {("B2_H4_T300", pol, 101) for pol in ("RR1", "CGOF (2:1, OF)", "CGOF (2:1, RR)")}
    | {("B3_L080", pol, 101) for pol in ("RR1", "CGOF (2:1, OF)", "CGOF (2:1, RR)")}
)


def rtl_config_for_policy(policy: str) -> dict[str, Any]:
    """Return Verilator build configuration for each V11 N=16 RTL policy."""
    if policy == "CGOF (2:1, RR)":
        return {
            "policy": "CGOF (2:1, RR)",
            "slug": "cgof2_rr_n16_stage2",
            "top": "cgof_unit_top",
            "filelist": "rtl/experimental/filelist_cgof_unit.f",
            "params": {
                "N_SRC": v11m.N_SRC,
                "DEPTH": v11m.FIFO_DEPTH,
                "FAI_W": v11m.FAI_WINDOW,
                "HIGH_WEIGHT": 2,
                "ELIGIBLE_RR": 1,
            },
        }
    if policy == "CGOF (2:1, OF)":
        cfg = dict(e4b.rtl_config_for_policy("CGOF (2:1)"))
        cfg["policy"] = "CGOF (2:1, OF)"
        cfg["slug"] = "cgof2_of_n16"
        return cfg
    return dict(e4b.rtl_config_for_policy(policy))


def select_jobs(
    *,
    seeds: list[int],
    policies: tuple[str, ...] | list[str] = RTL_POLICIES,
    configs: list[v11m.WorkloadSpec] | None = None,
) -> list[dict[str, Any]]:
    specs = configs if configs is not None else v11m.build_specs()
    jobs: list[dict[str, Any]] = []
    for spec in specs:
        for pol in policies:
            cfg = rtl_config_for_policy(pol)
            for seed in seeds:
                capture_trace = (spec.config_id, pol, int(seed)) in TRACE_KEYS
                jobs.append(
                    {
                        "id": f"{spec.config_id}_s{seed}_{cfg['slug']}",
                        "config_id": spec.config_id,
                        "benchmark": spec.benchmark,
                        "policy": pol,
                        "seed": int(seed),
                        "capture_trace": capture_trace,
                        "config": cfg,
                    }
                )
    return jobs


def _load_reference_maps(
    holdout_path: Path, traces_path: Path
) -> tuple[dict[tuple[str, str, int], dict[str, Any]], dict[tuple[str, str, int], list[dict[str, Any]]]]:
    ref_map: dict[tuple[str, str, int], dict[str, Any]] = {}
    if holdout_path.is_file():
        payload = json.loads(holdout_path.read_text(encoding="utf-8"))
        for rec in payload.get("records", []):
            ref_map[(rec["config_id"], rec["policy"], int(rec["seed"]))] = rec
    trace_map: dict[tuple[str, str, int], list[dict[str, Any]]] = {}
    if traces_path.is_file():
        t_payload = json.loads(traces_path.read_text(encoding="utf-8"))
        for tr in t_payload.get("traces", []):
            trace_map[(tr["config_id"], tr["policy"], int(tr["seed"]))] = tr["events"]
    return ref_map, trace_map


def _run_cocotb_job(
    job: dict[str, Any],
    exe: Path,
    mode_dir: Path,
    scratch_runs_root: Path,
    gpi_users: str,
    ref_row: dict[str, Any] | None,
    ref_trace: list[dict[str, Any]] | None,
    timeout_s: int,
) -> dict[str, Any]:
    cfg = job["config"]
    job_id = job["id"]
    run_dir = scratch_runs_root / job_id
    run_dir.mkdir(parents=True, exist_ok=True)
    xml_path = mode_dir / "junit" / f"{job_id}.xml"
    xml_path.parent.mkdir(parents=True, exist_ok=True)
    log_path = mode_dir / "logs" / f"sim_{job_id}.log"
    if log_path.exists():
        log_path.unlink()
    result_path = mode_dir / "results" / f"{job_id}.json"
    result_path.parent.mkdir(parents=True, exist_ok=True)

    pythonpath_parts = [
        str(ROOT),
        str(ROOT / "sim/experimental"),
        str(ROOT / "sim/performance"),
        str(ROOT / "sim/switch_top_fai"),
        str(ROOT / "sim/common"),
        str(ROOT / "scripts"),
        str(ROOT / "refc"),
    ] + [p for p in sys.path if p]

    env = os.environ.copy()
    env.update(
        {
            "COCOTB_TOPLEVEL": cfg["top"],
            "COCOTB_TEST_MODULES": "test_v11_n16_benchmarks_rtl",
            "TOPLEVEL_LANG": "verilog",
            "COCOTB_RANDOM_SEED": str(job["seed"]),
            "COCOTB_RESULTS_FILE": str(xml_path),
            "COCOTB_TRUST_INERTIAL_WRITES": "1",
            "PYGPI_PYTHON_BIN": sys.executable,
            "GPI_USERS": gpi_users,
            "PYTHONPATH": os.pathsep.join(pythonpath_parts),
            "PYTHONDONTWRITEBYTECODE": "1",
            "PYTHONUNBUFFERED": "1",
            "CXL_REPO_ROOT": str(ROOT),
            "CXL_V11_JOB": json.dumps({k: v for k, v in job.items() if k != "config"}, sort_keys=True),
            "CXL_V11_RESULT_PATH": str(result_path),
        }
    )
    if ref_row is not None:
        env["CXL_V11_EXPECTED_ROW"] = json.dumps(ref_row)

    t0 = time.monotonic()
    sim_code = e4b._run_logged([str(exe)], cwd=run_dir, log_path=log_path, env=env, timeout_s=timeout_s)
    wall = round(time.monotonic() - t0, 3)

    counts = rv.junit_counts(xml_path) if xml_path.is_file() else {}
    problems = rv.judge_counts(counts, expect_tests=1) if xml_path.is_file() else ["missing JUnit XML"]
    if xml_path.is_file() and str(counts.get("xml_random_seed")) != str(job["seed"]):
        problems.append(f"JUnit seed mismatch: {counts.get('xml_random_seed')} != {job['seed']}")
    if sim_code != 0:
        problems.append(f"simulation exit code {sim_code}")

    row = None
    trace_parity = "NOT_CAPTURED"
    if result_path.is_file():
        row = json.loads(result_path.read_text(encoding="utf-8"))
        if ref_row is not None and row.get("holdout_parity") != "BIT_EXACT":
            problems.append(f"holdout_parity={row.get('holdout_parity')!r} != 'BIT_EXACT'")
        if job["policy"] == "CGOF (2:1, RR)" and row.get("stage2_zero_ts_checks", 0) <= 0:
            problems.append("missing Stage 2 zero-TS checks")
        if ref_trace is not None:
            got_trace = row.get("trace")
            if got_trace == ref_trace:
                trace_parity = "BIT_EXACT"
            else:
                trace_parity = "MISMATCH"
                problems.append("captured trace != model-traces.json")
    else:
        problems.append("missing result json")

    return {
        "id": job_id,
        "status": "PASS" if not problems else "FAIL",
        "problems": problems,
        "sim_exit": sim_code,
        "runner_wall_s": wall,
        "trace_parity": trace_parity,
        "junit": xml_path.relative_to(ROOT).as_posix(),
        "log": log_path.relative_to(ROOT).as_posix(),
        "result_json": result_path.relative_to(ROOT).as_posix(),
        "row": row,
    }


def _summarize_rtl_rows(rows: list[dict[str, Any]]) -> list[dict[str, Any]]:
    clean_rows = []
    for r in rows:
        rec = {k: v for k, v in r.items() if k != "trace"}
        clean_rows.append(rec)
    all_summary = v11m.summarize_records(clean_rows)
    return [row for row in all_summary if row["policy"] in RTL_POLICIES]


def _write_comparison_md(
    *,
    path: Path,
    manifest: dict[str, Any],
    rtl_summary: list[dict[str, Any]],
    model_summary_path: Path,
) -> None:
    model_rows: dict[tuple[str, str], dict[str, Any]] = {}
    if model_summary_path.is_file():
        m_data = json.loads(model_summary_path.read_text(encoding="utf-8"))
        model_rows = {(r["config_id"], r["policy"]): r for r in m_data.get("summary", [])}

    max_abs_diff = 0.0
    for r in rtl_summary:
        mr = model_rows.get((r["config_id"], r["policy"]))
        if mr:
            for k in ("sp_p99", "fct_mean", "fct_p99", "hv_gap_max", "ws", "thr"):
                if k in r and k in mr:
                    max_abs_diff = max(max_abs_diff, abs(float(r[k]) - float(mr[k])))

    by_id = {(r["config_id"], r["policy"]): r for r in rtl_summary}
    sm = manifest["summary"]

    lines: list[str] = [
        "# V11 N=16 RTL vs Python Reference Model Verification Report",
        "",
        f"- **Generated (UTC)**: `{manifest['generated_utc']}`",
        f"- **Git Revision**: `{manifest['source_revision']['git_head']}`",
        f"- **Verilator**: `{manifest['verilator_version']}`",
        f"- **Status**: `{manifest['status']}`",
        f"- **Runs Passed**: `{sm['runs_passed']} / {sm['runs_total']}` (`BIT_EXACT` holdout parity: `{sm['bit_exact_holdout_matches']} / {sm['runs_total']}`, max summary float diff vs model: `{max_abs_diff:.2e}`)",
        f"- **Trace Parity Events Checked**: `{sm['trace_exact_matches']} / {sm['trace_total']}`",
        f"- **Stage 2 Zero-TS (`L_TS_EN=0`)**: `{sm['stage2_runs_passed']} / {sm['stage2_runs_total']}` runs, `{sm['stage2_zero_ts_checks_total']}` cycle pin assertions (`head_ts == 0`)",
        f"- **Total Verified Simulation Cycles**: `{sm['total_sim_cycles']:,}` (`{sm['pin_checks_total']:,}` pin checks, mean speed `{sm['mean_cycles_per_sec']}` cycles/s, end-to-end `{sm['end_to_end_wall_s']} s`)",
        "",
        "## Benchmark 1 — Multi-Heavy Contention Scaling (N=16, 20 Seeds, RTL_SIM)",
        "",
        "| Config | Policy | Sp P99 | FCT Mean | FCT P99 | HvGapMax | FCT Speedup vs RR1 | Eq1OK |",
        "|---|---|---:|---:|---:|---:|---:|---:|",
    ]
    for h in (1, 2, 4, 8):
        cid = f"B1_H{h}"
        for pol in RTL_POLICIES:
            r = by_id[(cid, pol)]
            lines.append(
                f"| {cid} | {r['display_name']} | {r['sp_p99']:.2f} | {r['fct_mean']:.2f} | "
                f"{r['fct_p99']:.2f} | {r['hv_gap_max']:.2f} | {r['fct_speedup_vs_rr1']:.2f}x | {r['cls_consistent_all']} |"
            )

    lines.extend(
        [
            "",
            "## Benchmark 2 — Closed-Loop Barrier-ed Sparse Apps (N=16, 20 Seeds, RTL_SIM)",
            "",
            "Note: Under B2 closed-loop timing, Sparse hosts stay inside the Main FAI hysteresis dead-band [1.875%, 6.25%], so B2 evaluates grant-rule behavior under fixed initial classification (same methodology as E2/E4b).",
            "",
            "| Config | Policy | FCT Mean | FCT P99 | WS | HS | SpBursts | HvGapMax |",
            "|---|---|---:|---:|---:|---:|---:|---:|",
        ]
    )
    for cid in ("B2_H1_T40", "B2_H4_T60", "B2_H8_T80", "B2_H4_T300", "B2_H8_T300"):
        for pol in RTL_POLICIES:
            r = by_id[(cid, pol)]
            lines.append(
                f"| {cid} | {r['display_name']} | {r['fct_mean']:.2f} | {r['fct_p99']:.2f} | "
                f"{r['ws']:.3f} | {r['hs']:.3f} | {r['sp_bursts']:.1f} | {r['hv_gap_max']:.2f} |"
            )

    lines.extend(
        [
            "",
            "## Benchmark 3 — Joint SLO-Constrained Goodput (`Sp P99 <= 40` & `FCT P99 <= 48`, ready=0.90, RTL_SIM)",
            "",
            "| HvLoad | Main Sp/FCT99 (Rate) | RR10 Sp/FCT99 (Rate) | RR1 Sp/FCT99 (Rate) | CGOF 2:1 OF Sp/FCT99 (Rate) | Stage 2 CGOF 2:1 RR Sp/FCT99 (Rate) |",
            "|---:|---|---|---|---|---|",
        ]
    )
    for load in v11m.B3_LOADS:
        cid = f"B3_L{int(round(load * 100)):03d}"
        cells = []
        for pol in RTL_POLICIES:
            r = by_id[(cid, pol)]
            cells.append(f"{r['sp_p99']:.2f}/{r['fct_p99']:.2f} ({r['slo_pass_rate']:.2f})")
        lines.append(f"| {load:.2f} | " + " | ".join(cells) + " |")

    path.write_text("\n".join(lines) + "\n", encoding="utf-8", newline="\n")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--lint-only", action="store_true", help="Run Verilator strict lint across 5 policies")
    parser.add_argument("--pilot", action="store_true", help="Run 1-seed pilot (seed=101, 105 RTL runs)")
    parser.add_argument("--full", action="store_true", help="Run full 20-seed V11 RTL suite (2,100 RTL runs)")
    parser.add_argument("--seeds", type=int, nargs="+", help="Custom unique seed list")
    parser.add_argument("--policies", nargs="+", choices=RTL_POLICIES, default=list(RTL_POLICIES))
    parser.add_argument("--jobs", type=int, default=8)
    parser.add_argument("--make-jobs", type=int, default=4)
    parser.add_argument("--timeout-s", type=int, default=1800)
    parser.add_argument("--out-dir", type=Path, default=DEFAULT_OUT_DIR)
    parser.add_argument("--build-root", type=Path, default=DEFAULT_BUILD_ROOT)
    parser.add_argument("--holdout", type=Path, default=DEFAULT_HOLDOUT)
    parser.add_argument("--traces-holdout", type=Path, default=DEFAULT_TRACES_HOLDOUT)
    args = parser.parse_args(argv)

    if sys.platform != "linux":
        raise SystemExit("run_v11_n16_benchmarks_rtl.py must run inside Ubuntu WSL after scripts/wsl_env.sh")

    modes = sum(int(bool(x)) for x in (args.pilot, args.full, args.seeds))
    if modes != 1 and not args.lint_only:
        parser.error("select exactly one of --pilot, --full, or --seeds (unless --lint-only)")

    if args.pilot or (args.lint_only and not (args.full or args.seeds)):
        seeds = list(PILOT_SEEDS)
        mode_tag = "pilot"
    elif args.full:
        seeds = list(FULL_SEEDS)
        mode_tag = "full"
    else:
        seeds = [int(s) for s in args.seeds]
        mode_tag = "custom"

    out_dir = args.out_dir.resolve()
    mode_dir = out_dir / mode_tag
    build_root = args.build_root.resolve()
    scratch_runs_root = build_root / f"runs_{mode_tag}"
    out_dir.mkdir(parents=True, exist_ok=True)
    mode_dir.mkdir(parents=True, exist_ok=True)
    build_root.mkdir(parents=True, exist_ok=True)
    scratch_runs_root.mkdir(parents=True, exist_ok=True)

    configs = [rtl_config_for_policy(p) for p in args.policies]
    t0 = time.monotonic()

    with ThreadPoolExecutor(max_workers=min(args.jobs, len(configs))) as pool:
        lint_steps = list(pool.map(lambda c: e4b._lint_one(c, mode_dir), configs))
    lint_fail = [s for s in lint_steps if s["status"] != "PASS"]

    build_steps: list[dict[str, Any]] = []
    run_records: list[dict[str, Any]] = []
    if not lint_fail and not args.lint_only:
        verilator_cpp, libs_dir, gpi_users = e4b._cocotb_runtime_paths()
        with ThreadPoolExecutor(max_workers=min(args.jobs, len(configs))) as pool:
            build_steps = list(
                pool.map(
                    lambda c: e4b._build_one(c, build_root, mode_dir, verilator_cpp, libs_dir, args.make_jobs),
                    configs,
                )
            )
        build_map = {b["policy"]: Path(b["exe"]) for b in build_steps if b["status"] == "PASS"}
        if len(build_map) == len(configs):
            ref_map, trace_map = _load_reference_maps(args.holdout.resolve(), args.traces_holdout.resolve())
            jobs = select_jobs(seeds=seeds, policies=args.policies)
            total_jobs = len(jobs)
            progress_step = 100 if mode_tag == "full" else 25
            ordered_records: list[dict[str, Any] | None] = [None] * total_jobs
            done_cnt = 0
            pass_cnt = 0
            fail_cnt = 0
            with ThreadPoolExecutor(max_workers=args.jobs) as pool:
                fut_to_idx = {
                    pool.submit(
                        _run_cocotb_job,
                        j,
                        build_map[j["policy"]],
                        mode_dir,
                        scratch_runs_root,
                        gpi_users,
                        ref_map.get((j["config_id"], j["policy"], j["seed"])),
                        trace_map.get((j["config_id"], j["policy"], j["seed"])) if j["capture_trace"] else None,
                        args.timeout_s,
                    ): idx
                    for idx, j in enumerate(jobs)
                }
                for fut in as_completed(fut_to_idx):
                    idx = fut_to_idx[fut]
                    rec = fut.result()
                    ordered_records[idx] = rec
                    done_cnt += 1
                    if rec["status"] == "PASS":
                        pass_cnt += 1
                    else:
                        fail_cnt += 1
                    if done_cnt % progress_step == 0 or done_cnt == total_jobs:
                        print(
                            f"[{mode_tag}] progress {done_cnt}/{total_jobs} pass={pass_cnt} fail={fail_cnt} elapsed={time.monotonic() - t0:.1f}s",
                            flush=True,
                        )
            run_records = [r for r in ordered_records if r is not None]

    passed_runs = [r for r in run_records if r["status"] == "PASS"]
    rows = [r["row"] for r in passed_runs if r["row"] is not None]
    total_wall = round(time.monotonic() - t0, 3)

    stage2_rows = [r for r in rows if r["policy"] == "CGOF (2:1, RR)"]
    stage2_expected = sum(1 for r in run_records if r.get("row") and r["row"]["policy"] == "CGOF (2:1, RR)")
    if not stage2_expected and "CGOF (2:1, RR)" in args.policies and run_records:
        stage2_expected = sum(1 for j in select_jobs(seeds=seeds, policies=args.policies) if j["policy"] == "CGOF (2:1, RR)")
    trace_total = sum(1 for r in run_records if r["trace_parity"] != "NOT_CAPTURED")
    trace_exact = sum(1 for r in run_records if r["trace_parity"] == "BIT_EXACT")
    total_cycles = sum(r["cycles_executed"] for r in rows)
    total_sim_wall = sum(r["wall_s"] for r in rows)
    pin_checks_total = sum(r["pin_checks"] for r in rows)
    bit_exact_count = sum(1 for r in rows if r.get("holdout_parity") == "BIT_EXACT")
    stage2_zero_ts_total = sum(r.get("stage2_zero_ts_checks", 0) for r in stage2_rows)

    overall_pass = (
        not lint_fail
        and (
            args.lint_only
            or (
                len(build_steps) == len(configs)
                and all(b["status"] == "PASS" for b in build_steps)
                and len(passed_runs) == len(run_records)
                and len(run_records) > 0
            )
        )
    )
    verilator_ver = subprocess.check_output(["verilator", "--version"], text=True).strip()
    manifest_name = f"rtl-{mode_tag}-manifest.json" if mode_tag != "full" else "rtl-20seeds-manifest.json"
    manifest = {
        "schema": "cxl-v11-n16-rtl-v1",
        "evidence_kind": "RTL_SIM",
        "mode": mode_tag,
        "status": "PASS" if overall_pass else "FAIL",
        "generated_utc": dt.datetime.now(dt.timezone.utc).isoformat(),
        "source_revision": e4b._source_revision(),
        "verilator_version": verilator_ver,
        "seeds": seeds,
        "policies": list(args.policies),
        "n_configs": len(v11m.build_specs()),
        "lint_steps": lint_steps,
        "build_steps": build_steps,
        "runs": [{k: v for k, v in r.items() if k != "row"} for r in run_records],
        "summary": {
            "lint_passed": sum(1 for s in lint_steps if s["status"] == "PASS"),
            "lint_total": len(lint_steps),
            "builds_passed": sum(1 for b in build_steps if b["status"] == "PASS"),
            "builds_total": len(build_steps),
            "runs_passed": len(passed_runs),
            "runs_total": len(run_records),
            "bit_exact_holdout_matches": bit_exact_count,
            "trace_exact_matches": trace_exact,
            "trace_total": trace_total,
            "stage2_runs_passed": len(stage2_rows),
            "stage2_runs_total": stage2_expected,
            "stage2_zero_ts_checks_total": stage2_zero_ts_total,
            "pin_checks_total": pin_checks_total,
            "total_sim_cycles": total_cycles,
            "sum_cocotb_wall_s": round(total_sim_wall, 3),
            "mean_cycles_per_sec": round(total_cycles / total_sim_wall, 2) if total_sim_wall > 0 else None,
            "end_to_end_wall_s": total_wall,
        },
    }

    manifest_path = out_dir / manifest_name
    v11m.write_json(manifest, manifest_path)

    if mode_tag == "full" and overall_pass:
        clean_rows = [{k: v for k, v in r.items() if k != "trace"} for r in rows]
        rtl_traces = [
            {
                "config_id": r["config_id"],
                "policy": r["policy"],
                "seed": r["seed"],
                "events": r["trace"],
            }
            for r in rows
            if "trace" in r
        ]
        rtl_summary = _summarize_rtl_rows(rows)
        v11m.write_json({"suite": "v11_full_20seeds_rtl", "records": clean_rows}, out_dir / "rtl-20seeds.json")
        v11m.write_json(
            {
                "suite": "v11_full_20seeds_rtl_summary",
                "evidence_kind": "RTL_SIM",
                "seeds": seeds,
                "policies": list(RTL_POLICIES),
                "summary": rtl_summary,
            },
            out_dir / "rtl-summary.json",
        )
        v11m.write_summary_csv(rtl_summary, out_dir / "rtl-summary.csv")
        v11m.write_json({"traces": rtl_traces}, out_dir / "rtl-traces.json")
        _write_comparison_md(
            path=out_dir / "rtl-vs-model-comparison.md",
            manifest=manifest,
            rtl_summary=rtl_summary,
            model_summary_path=out_dir / "model-summary.json",
        )

    manifest_sha = hashlib.sha256(manifest_path.read_bytes()).hexdigest()
    print(
        json.dumps(
            {
                "status": manifest["status"],
                "manifest": manifest_path.relative_to(ROOT).as_posix(),
                "manifest_sha256": manifest_sha,
                "summary": manifest["summary"],
            },
            indent=2,
        )
    )
    return 0 if overall_pass else 1


if __name__ == "__main__":
    raise SystemExit(main())
