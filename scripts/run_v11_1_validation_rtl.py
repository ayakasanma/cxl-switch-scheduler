#!/usr/bin/env python3
"""Ubuntu WSL Verilator + cocotb runner for V11.1 B1_CTRL and B3_ACCT RTL validation.

Runs:
  - B1_CTRL: B1_CTRL_H{1,2,4,8} x 5 policies x 20 seeds (400 runs, unified switch_top POLICY=4
    for Stage 2 CGOF) + 4 standalone cgof_unit_top Stage 2 seed-101 cross-checks + 15 grant/credit traces.
  - B3_ACCT: B3_L030, B3_L040, B3_L060, B3_L085 x 5 policies x 20 seeds (400 instrumented runs).

Usage (inside Ubuntu WSL after ``source scripts/wsl_env.sh``):
  python3 -B scripts/run_v11_1_validation_rtl.py --pilot --jobs 8
  python3 -B scripts/run_v11_1_validation_rtl.py --full --jobs 8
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
import run_v11_1_validation_model as valm  # noqa: E402

PILOT_SEEDS = [101]
FULL_SEEDS = list(valm.FULL_SEEDS)
RTL_POLICIES = tuple(valm.RTL_POLICIES)
B3_BOUNDARY_IDS = tuple(valm.B3_RTL_BOUNDARY_IDS)

DEFAULT_OUT_DIR = ROOT / "artifacts/implementation/v11.1-validation-20261129"
DEFAULT_BUILD_ROOT = Path(
    os.environ.get("CXL_BUILD_ROOT", str(Path.home() / ".cache/cxl-scheduler/build/v11.1-validation"))
)

B1_TRACE_KEYS = {(f"B1_CTRL_H{h}", pol, 101) for h in (1, 4, 8) for pol in RTL_POLICIES}


def rtl_config_for_job(policy: str, top_override: str | None = None) -> dict[str, Any]:
    """Return Verilator config for B1_CTRL / B3_ACCT RTL policies (unified Stage 2 default)."""
    if policy == "CGOF (2:1, RR)":
        if top_override == "cgof_unit_top":
            return {
                "policy": policy,
                "slug": "cgof2_rr_standalone_n16",
                "top": "cgof_unit_top",
                "filelist": "rtl/experimental/filelist_cgof_unit.f",
                "params": {
                    "N_SRC": valm.N_SRC,
                    "DEPTH": valm.FIFO_DEPTH,
                    "FAI_W": valm.FAI_WINDOW,
                    "HIGH_WEIGHT": 2,
                    "ELIGIBLE_RR": 1,
                },
            }
        return {
            "policy": policy,
            "slug": "cgof2_rr_unified_n16",
            "top": "switch_top",
            "filelist": "rtl/filelist_switch.f",
            "params": {
                "N_SRC": valm.N_SRC,
                "POLICY": 4,
                "RR_QUANTUM": 10,
                "FAI_W": valm.FAI_WINDOW,
            },
        }
    if policy == "CGOF (2:1, OF)":
        cfg = dict(e4b.rtl_config_for_policy("CGOF (2:1)"))
        cfg["policy"] = policy
        cfg["slug"] = "cgof2_of_n16"
        return cfg
    return dict(e4b.rtl_config_for_policy(policy))


def select_jobs(*, seeds: list[int], include_crosscheck: bool = True) -> list[dict[str, Any]]:
    jobs: list[dict[str, Any]] = []
    for spec in valm.CTRL_SPECS:
        for pol in RTL_POLICIES:
            cfg = rtl_config_for_job(pol)
            for seed in seeds:
                capture_trace = (spec.config_id, pol, int(seed)) in B1_TRACE_KEYS
                jobs.append(
                    {
                        "id": f"{spec.config_id}_s{seed}_{cfg['slug']}",
                        "suite": "B1_CTRL",
                        "config_id": spec.config_id,
                        "policy": pol,
                        "seed": int(seed),
                        "top": cfg["top"],
                        "capture_trace": capture_trace,
                        "crosscheck": False,
                        "config": cfg,
                    }
                )
    if include_crosscheck and 101 in seeds:
        sc_cfg = rtl_config_for_job("CGOF (2:1, RR)", top_override="cgof_unit_top")
        for spec in valm.CTRL_SPECS:
            jobs.append(
                {
                    "id": f"{spec.config_id}_s101_{sc_cfg['slug']}_xchk",
                    "suite": "B1_CTRL",
                    "config_id": spec.config_id,
                    "policy": "CGOF (2:1, RR)",
                    "seed": 101,
                    "top": "cgof_unit_top",
                    "capture_trace": spec.config_id in ("B1_CTRL_H1", "B1_CTRL_H4", "B1_CTRL_H8"),
                    "crosscheck": True,
                    "config": sc_cfg,
                }
            )
    for cid in B3_BOUNDARY_IDS:
        for pol in RTL_POLICIES:
            cfg = rtl_config_for_job(pol)
            for seed in seeds:
                jobs.append(
                    {
                        "id": f"{cid}_s{seed}_{cfg['slug']}",
                        "suite": "B3_ACCT",
                        "config_id": cid,
                        "policy": pol,
                        "seed": int(seed),
                        "top": cfg["top"],
                        "capture_trace": False,
                        "crosscheck": False,
                        "config": cfg,
                    }
                )
    return jobs


def _load_reference_maps(
    out_dir: Path,
) -> tuple[
    dict[tuple[str, str, str, int], dict[str, Any]],
    dict[tuple[str, str, int], list[dict[str, Any]]],
]:
    ref_map: dict[tuple[str, str, str, int], dict[str, Any]] = {}
    b1_path = out_dir / "b1-ctrl-model.json"
    if b1_path.is_file():
        for rec in json.loads(b1_path.read_text(encoding="utf-8")).get("records", []):
            ref_map[("B1_CTRL", rec["config_id"], rec["policy"], int(rec["seed"]))] = rec
    b3_path = out_dir / "b3-acct-model.json"
    if b3_path.is_file():
        for rec in json.loads(b3_path.read_text(encoding="utf-8")).get("records", []):
            ref_map[("B3_ACCT", rec["config_id"], rec["policy"], int(rec["seed"]))] = rec
    trace_map: dict[tuple[str, str, int], list[dict[str, Any]]] = {}
    tr_path = out_dir / "b1-ctrl-model-traces.json"
    if tr_path.is_file():
        for tr in json.loads(tr_path.read_text(encoding="utf-8")).get("traces", []):
            trace_map[(tr["config_id"], tr["policy"], int(tr["seed"]))] = tr["events"]
    return ref_map, trace_map


def _run_job(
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
            "COCOTB_TEST_MODULES": "test_v11_1_validation_rtl",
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
            "CXL_VAL_JOB": json.dumps(
                {k: v for k, v in job.items() if k not in ("config", "crosscheck")},
                sort_keys=True,
            ),
            "CXL_VAL_RESULT_PATH": str(result_path),
        }
    )
    if ref_row is not None:
        env["CXL_VAL_EXPECTED_ROW"] = json.dumps(ref_row)

    t0 = time.monotonic()
    sim_code = e4b._run_logged([str(exe)], cwd=run_dir, log_path=log_path, env=env, timeout_s=timeout_s)
    wall = round(time.monotonic() - t0, 3)

    counts = rv.junit_counts(xml_path) if xml_path.is_file() else {}
    problems = rv.judge_counts(counts, expect_tests=1) if xml_path.is_file() else ["missing JUnit XML"]
    if xml_path.is_file() and str(counts.get("xml_random_seed")) != str(job["seed"]):
        problems.append(f"JUnit seed mismatch: {counts.get('xml_random_seed')} != {job['seed']}")
    if sim_code != 0:
        problems.append(f"sim exit code {sim_code}")

    row = None
    trace_parity = "NOT_CAPTURED"
    if result_path.is_file():
        row = json.loads(result_path.read_text(encoding="utf-8"))
        if ref_row is not None and row.get("holdout_parity") != "BIT_EXACT":
            problems.append(f"holdout_parity={row.get('holdout_parity')!r} != 'BIT_EXACT'")
        if job["policy"] == "CGOF (2:1, RR)" and row.get("stage2_zero_ts_checks", 0) <= 0:
            problems.append("missing Stage 2 zero-TS checks")
        if ref_trace is not None:
            if row.get("trace") == ref_trace:
                trace_parity = "BIT_EXACT"
            else:
                trace_parity = "MISMATCH"
                problems.append("captured trace != b1-ctrl-model-traces.json")
    else:
        problems.append("missing result json")

    return {
        "id": job_id,
        "suite": job["suite"],
        "config_id": job["config_id"],
        "policy": job["policy"],
        "seed": job["seed"],
        "top": job["top"],
        "crosscheck": job["crosscheck"],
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


def _write_summary_md(
    *,
    path: Path,
    manifest: dict[str, Any],
    b1_summary: list[dict[str, Any]],
    b3_summary: list[dict[str, Any]],
    xchk_rows: list[dict[str, Any]],
) -> None:
    sm = manifest["summary"]
    b1_map = {(r["config_id"], r["policy"]): r for r in b1_summary}
    lines = [
        "# V11.1 Targeted RTL Validation Summary (B1_CTRL & B3_ACCT)",
        "",
        f"- **Generated (UTC)**: `{manifest['generated_utc']}`",
        f"- **Status**: `{manifest['status']}`",
        f"- **Verilator**: `{manifest['verilator_version']}`",
        f"- **Runs Passed**: `{sm['runs_passed']} / {sm['runs_total']}` (`BIT_EXACT` holdout parity: `{sm['bit_exact_holdout_matches']} / {sm['runs_total']}`)",
        f"- **B1_CTRL Runs**: `{sm['b1_ctrl_runs']}` (20 seeds x 4 H x 5 policies) + `{sm['crosscheck_runs']}` standalone Stage 2 cross-checks",
        f"- **B3_ACCT Runs**: `{sm['b3_acct_runs']}` (20 seeds x 4 boundary loads x 5 policies)",
        f"- **Trace Parity Events**: `{sm['trace_exact_matches']} / {sm['trace_total']}`",
        f"- **Total Verified Cycles**: `{sm['total_sim_cycles']:,}` (`{sm['pin_checks_total']:,}` pin checks, wall `{sm['end_to_end_wall_s']} s`)",
        "",
        "## B1_CTRL (Fixed-one-Sparse Multi-Heavy Control, N=16, 20 Seeds, RTL_SIM)",
        "",
        "| Config | Policy | Burst FCT Mean | Burst FCT P99 | Sp P99 | HvGapMax | vs RR1 |",
        "|---|---|---:|---:|---:|---:|---:|",
    ]
    for h in (1, 2, 4, 8):
        cid = f"B1_CTRL_H{h}"
        for pol in RTL_POLICIES:
            r = b1_map[(cid, pol)]
            lines.append(
                f"| {cid} | {r['display_name']} | {r['fct_mean']:.2f} | {r['fct_p99']:.2f} | "
                f"{r['sp_p99']:.2f} | {r['hv_gap_max']:.2f} | {r['fct_pct_vs_rr1']:+.1f}% |"
            )

    lines.extend(
        [
            "",
            "## Stage 2 Unified `switch_top` vs Standalone `cgof_unit_top` Cross-Check (Seed 101)",
            "",
            "| Config | Unified FCT Mean | Standalone FCT Mean | Trace Parity | Match |",
            "|---|---:|---:|---|---|",
        ]
    )
    for x in xchk_rows:
        lines.append(
            f"| {x['config_id']} | {x['unified_fct_mean']:.4f} | {x['standalone_fct_mean']:.4f} | "
            f"{x['trace_equal']} | {x['bit_exact_match']} |"
        )

    lines.extend(
        [
            "",
            "## B3_ACCT Instrumented RTL Boundary Summary (20 Seeds, `RTL_SIM`)",
            "",
            "| Config | Policy | Heavy Gen | Total Fired | Drain Cyc | Goodput | Heavy Del | Heavy BP | Peak Out | SLO Pass |",
            "|---|---|---:|---:|---:|---:|---:|---:|---:|---:|",
        ]
    )
    b3_map = {(r["config_id"], r["policy"]): r for r in b3_summary}
    for cid in B3_BOUNDARY_IDS:
        for pol in RTL_POLICIES:
            r = b3_map[(cid, pol)]
            lines.append(
                f"| {cid} | {r['display_name']} | {r['heavy_generated']:.1f} | {r['total_fired']:.1f} | "
                f"{r['drain_cycles']:.1f} | {r['thr']:.4f} | {r['heavy_delivered_thr']:.4f} | "
                f"{r['heavy_bp_cycles']:.1f} | {r['max_outstanding_peak']} | {100.0 * r['slo_pass_rate']:.0f}% |"
            )
    path.write_text("\n".join(lines) + "\n", encoding="utf-8", newline="\n")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--pilot", action="store_true", help="Run seed 101 pilot across B1_CTRL & B3_ACCT")
    mode.add_argument("--full", action="store_true", help="Run full 20-seed B1_CTRL & B3_ACCT RTL suite")
    parser.add_argument("--jobs", type=int, default=8)
    parser.add_argument("--make-jobs", type=int, default=4)
    parser.add_argument("--timeout-s", type=int, default=1800)
    parser.add_argument("--out-dir", type=Path, default=DEFAULT_OUT_DIR)
    parser.add_argument("--build-root", type=Path, default=DEFAULT_BUILD_ROOT)
    args = parser.parse_args(argv)

    if sys.platform != "linux":
        raise SystemExit("run_v11_1_validation_rtl.py must run inside Ubuntu WSL")

    seeds = PILOT_SEEDS if args.pilot else FULL_SEEDS
    mode_tag = "pilot" if args.pilot else "full"

    out_dir = args.out_dir.resolve()
    mode_dir = out_dir / mode_tag
    build_root = args.build_root.resolve()
    scratch_runs_root = build_root / f"runs_{mode_tag}"
    for p in (out_dir, mode_dir, build_root, scratch_runs_root):
        p.mkdir(parents=True, exist_ok=True)

    configs = [rtl_config_for_job(p) for p in RTL_POLICIES]
    configs.append(rtl_config_for_job("CGOF (2:1, RR)", top_override="cgof_unit_top"))

    t0 = time.monotonic()
    with ThreadPoolExecutor(max_workers=min(args.jobs, len(configs))) as pool:
        lint_steps = list(pool.map(lambda c: e4b._lint_one(c, mode_dir), configs))
    lint_fail = [s for s in lint_steps if s["status"] != "PASS"]

    build_steps: list[dict[str, Any]] = []
    run_records: list[dict[str, Any]] = []
    if not lint_fail:
        verilator_cpp, libs_dir, gpi_users = e4b._cocotb_runtime_paths()
        with ThreadPoolExecutor(max_workers=min(args.jobs, len(configs))) as pool:
            build_steps = list(
                pool.map(
                    lambda c: e4b._build_one(c, build_root, mode_dir, verilator_cpp, libs_dir, args.make_jobs),
                    configs,
                )
            )
        build_map = {b["name"].removeprefix("build:"): Path(b["exe"]) for b in build_steps if b["status"] == "PASS"}
        if len(build_map) == len(configs):
            ref_map, trace_map = _load_reference_maps(out_dir)
            jobs = select_jobs(seeds=seeds, include_crosscheck=True)
            total_jobs = len(jobs)
            progress_step = 50 if mode_tag == "full" else 10
            ordered: list[dict[str, Any] | None] = [None] * total_jobs
            done_cnt = pass_cnt = fail_cnt = 0
            with ThreadPoolExecutor(max_workers=args.jobs) as pool:
                fut_to_idx = {
                    pool.submit(
                        _run_job,
                        j,
                        build_map[j["config"]["slug"]],
                        mode_dir,
                        scratch_runs_root,
                        gpi_users,
                        ref_map.get((j["suite"], j["config_id"], j["policy"], j["seed"])),
                        trace_map.get((j["config_id"], j["policy"], j["seed"])) if j["capture_trace"] else None,
                        args.timeout_s,
                    ): idx
                    for idx, j in enumerate(jobs)
                }
                for fut in as_completed(fut_to_idx):
                    idx = fut_to_idx[fut]
                    rec = fut.result()
                    ordered[idx] = rec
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
            run_records = [r for r in ordered if r is not None]

    passed_runs = [r for r in run_records if r["status"] == "PASS"]
    all_rows = [r["row"] for r in passed_runs if r["row"] is not None]
    primary_rows = [r["row"] for r in passed_runs if r["row"] is not None and not r["crosscheck"]]
    xchk_records = [r for r in run_records if r["crosscheck"]]

    # Verify unified switch_top POLICY=4 matches standalone cgof_unit_top Stage 2 bit-exactly
    uni_by_cid = {
        r["config_id"]: r["row"]
        for r in run_records
        if not r["crosscheck"] and r["suite"] == "B1_CTRL" and r["policy"] == "CGOF (2:1, RR)" and r["seed"] == 101 and r["row"]
    }
    xchk_rows: list[dict[str, Any]] = []
    xchk_ok = True
    for r in xchk_records:
        st_row = r["row"]
        un_row = uni_by_cid.get(r["config_id"])
        if st_row is None or un_row is None:
            xchk_ok = False
            continue
        compare_keys = (
            "fct_mean",
            "fct_p99",
            "sp_p99",
            "hv_gap_max",
            "thr",
            "heavy_fires_total",
            "sparse_fires_total",
            "cycles_executed",
            "n_bursts",
        )
        metrics_eq = all(un_row.get(k) == st_row.get(k) for k in compare_keys)
        trace_eq = None if ("trace" not in un_row and "trace" not in st_row) else (un_row.get("trace") == st_row.get("trace"))
        match = metrics_eq and (trace_eq is None or trace_eq)
        xchk_ok = xchk_ok and match
        xchk_rows.append(
            {
                "config_id": r["config_id"],
                "seed": 101,
                "unified_fct_mean": un_row["fct_mean"],
                "standalone_fct_mean": st_row["fct_mean"],
                "trace_equal": trace_eq,
                "bit_exact_match": match,
            }
        )

    b1_primary = [r for r in primary_rows if r["suite"] == "B1_CTRL"]
    b3_primary = [r for r in primary_rows if r["suite"] == "B3_ACCT"]
    total_cycles = sum(r["cycles_executed"] for r in all_rows)
    total_sim_wall = sum(r["wall_s"] for r in all_rows)
    pin_checks_total = sum(r["pin_checks"] for r in all_rows)
    bit_exact_count = sum(1 for r in all_rows if r.get("holdout_parity") == "BIT_EXACT")
    trace_total = sum(1 for r in run_records if r["trace_parity"] != "NOT_CAPTURED")
    trace_exact = sum(1 for r in run_records if r["trace_parity"] == "BIT_EXACT")

    overall_pass = (
        not lint_fail
        and len(build_steps) == len(configs)
        and all(b["status"] == "PASS" for b in build_steps)
        and len(passed_runs) == len(run_records)
        and len(run_records) > 0
        and xchk_ok
    )
    verilator_ver = subprocess.check_output(["verilator", "--version"], text=True).strip()
    manifest_name = "rtl-pilot-manifest.json" if mode_tag == "pilot" else "rtl-manifest.json"
    manifest = {
        "schema": "cxl-v11.1-validation-rtl-v1",
        "evidence_kind": "RTL_SIM",
        "mode": mode_tag,
        "status": "PASS" if overall_pass else "FAIL",
        "generated_utc": dt.datetime.now(dt.timezone.utc).isoformat(),
        "source_revision": e4b._source_revision(),
        "verilator_version": verilator_ver,
        "seeds": seeds,
        "policies": list(RTL_POLICIES),
        "lint_steps": lint_steps,
        "build_steps": build_steps,
        "crosscheck_unified_vs_standalone": xchk_rows,
        "runs": [{k: v for k, v in r.items() if k != "row"} for r in run_records],
        "summary": {
            "lint_passed": sum(1 for s in lint_steps if s["status"] == "PASS"),
            "lint_total": len(lint_steps),
            "builds_passed": sum(1 for b in build_steps if b["status"] == "PASS"),
            "builds_total": len(build_steps),
            "runs_passed": len(passed_runs),
            "runs_total": len(run_records),
            "b1_ctrl_runs": len(b1_primary),
            "b3_acct_runs": len(b3_primary),
            "crosscheck_runs": len(xchk_records),
            "crosscheck_all_exact": xchk_ok,
            "bit_exact_holdout_matches": bit_exact_count,
            "trace_exact_matches": trace_exact,
            "trace_total": trace_total,
            "pin_checks_total": pin_checks_total,
            "total_sim_cycles": total_cycles,
            "sum_cocotb_wall_s": round(total_sim_wall, 3),
            "end_to_end_wall_s": round(time.monotonic() - t0, 3),
        },
    }
    manifest_path = out_dir / manifest_name
    v11m.write_json(manifest, manifest_path)

    if mode_tag == "full" and overall_pass:
        clean_b1 = [{k: v for k, v in r.items() if k != "trace"} for r in b1_primary]
        b1_traces = [
            {
                "config_id": r["config_id"],
                "n_heavy": r["n_heavy"],
                "policy": r["policy"],
                "seed": r["seed"],
                "events": r["trace"],
            }
            for r in b1_primary
            if "trace" in r
        ]
        b1_summary = valm.summarize_ctrl(clean_b1)
        hs = [1.0, 2.0, 4.0, 8.0]
        by_id = {(r["config_id"], r["policy"]): r for r in b1_summary}
        fits = {}
        for pol in RTL_POLICIES:
            ys = [by_id[(f"B1_CTRL_H{int(h)}", pol)]["fct_mean"] for h in hs]
            slp, icp = valm.linear_fit(hs, ys)
            fits[pol] = {"slope": slp, "intercept": icp, "fct_by_h": dict(zip([1, 2, 4, 8], ys))}

        v11m.write_json(
            {"suite": "v11_1_b1_ctrl_rtl", "evidence_kind": "RTL_SIM", "seeds": seeds, "fits": fits, "summary": b1_summary, "records": clean_b1},
            out_dir / "b1-ctrl-rtl.json",
        )
        v11m.write_json(
            {"suite": "v11_1_b1_ctrl_rtl_summary", "evidence_kind": "RTL_SIM", "seeds": seeds, "fits": fits, "summary": b1_summary},
            out_dir / "b1-ctrl-rtl-summary.json",
        )
        v11m.write_json({"traces": b1_traces}, out_dir / "b1-ctrl-rtl-traces.json")

        clean_b3 = [{k: v for k, v in r.items() if k != "trace"} for r in b3_primary]
        b3_summary = valm.summarize_b3_acct(clean_b3)
        v11m.write_json(
            {"suite": "v11_1_b3_acct_rtl", "evidence_kind": "RTL_SIM", "seeds": seeds, "summary": b3_summary, "records": clean_b3},
            out_dir / "b3-acct-rtl.json",
        )
        v11m.write_json(
            {"suite": "v11_1_b3_acct_rtl_summary", "evidence_kind": "RTL_SIM", "seeds": seeds, "summary": b3_summary},
            out_dir / "b3-acct-rtl-summary.json",
        )
        v11m.write_json({"rows": xchk_rows, "all_exact": xchk_ok}, out_dir / "stage2-unified-vs-standalone-crosscheck.json")
        _write_summary_md(
            path=out_dir / "validation-summary.md",
            manifest=manifest,
            b1_summary=b1_summary,
            b3_summary=b3_summary,
            xchk_rows=xchk_rows,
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
