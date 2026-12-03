#!/usr/bin/env python3
"""Ubuntu WSL runner for E3b Stage 2 CGOF(2:1)/eligible-RR 20-seed E2a burst RTL verification."""
from __future__ import annotations

import argparse
from concurrent.futures import ThreadPoolExecutor
import datetime as dt
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
import time
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import run_verify as rv  # noqa: E402
import run_v9_e4b_n16_rtl as e4b  # noqa: E402
import run_v9_model_controls as v9  # noqa: E402

E3B_POLICY = "CGOF_1_2_2_2_RR"
E3B_ARM = "independent_bursts"
E3B_SEEDS = v9.E2_SEEDS
DEFAULT_OUT_DIR = ROOT / "artifacts/implementation/v9-e3b-stage2-burst-20261128"
DEFAULT_HOLDOUT = ROOT / "artifacts/implementation/v9-model-controls-20261128/e2-burst-matched-share.json"
DEFAULT_BUILD_ROOT = Path(
    os.environ.get("CXL_BUILD_ROOT", str(Path.home() / ".cache/cxl-scheduler/build/v9-e3b-stage2-burst"))
)

E2_COMPARE_KEYS = (
    "arm",
    "seed",
    "policy",
    "generated",
    "total_cycles",
    "sparse_p99",
    "sparse_max",
    "sparse_g2a_mean",
    "sparse_a2f_mean",
    "sparse_g2f_mean",
    "heavy_max_ready_gap",
    "heavy_max_wall_gap",
    "heavy_p99_wall_gap",
    "per_host_g2f_mean",
    "trace_heavy_sha256",
    "trace_ready_sha256",
)


def rtl_config() -> dict[str, Any]:
    """Return Stage 2 CGOF(2:1) eligible-RR (L_TS_EN=0) RTL configuration."""
    return {
        "policy": E3B_POLICY,
        "slug": "cgof2_rr_n4_stage2",
        "top": "cgof_unit_top",
        "filelist": "rtl/experimental/filelist_cgof_unit.f",
        "params": {
            "N_SRC": 4,
            "DEPTH": 16,
            "FAI_W": 5_000_000,
            "HIGH_WEIGHT": 2,
            "ELIGIBLE_RR": 1,
        },
    }


def select_jobs(*, seeds: tuple[int, ...] | list[int] = E3B_SEEDS) -> list[dict[str, Any]]:
    seed_list = [int(s) for s in seeds]
    if not seed_list or len(seed_list) != len(set(seed_list)):
        raise ValueError("unique non-empty seeds required")
    cfg = rtl_config()
    return [
        {
            "id": f"e2a_s{seed}_{cfg['slug']}",
            "seed": seed,
            "arm": E3B_ARM,
            "policy": E3B_POLICY,
            "config": cfg,
        }
        for seed in seed_list
    ]


def compare_with_holdout(rtl_row: dict[str, Any], holdout_path: Path) -> str:
    """Verify exact bit parity of one E2a Stage 2 RTL row against e2-burst-matched-share.json."""
    payload = json.loads(holdout_path.read_text(encoding="utf-8"))
    ref = None
    for cand in payload.get("rows", []):
        if (
            cand["arm"] == rtl_row["arm"]
            and cand["seed"] == rtl_row["seed"]
            and cand["policy"] == rtl_row["policy"]
        ):
            ref = cand
            break
    if ref is None:
        return "NO_REFERENCE_ROW"
    for key in E2_COMPARE_KEYS:
        if rtl_row[key] != ref[key]:
            raise AssertionError(
                f"holdout parity mismatch for s{rtl_row['seed']} {key}: "
                f"rtl={rtl_row[key]!r} != ref={ref[key]!r}"
            )
    return "BIT_EXACT"


def _run_cocotb_job(
    job: dict[str, Any],
    exe: Path,
    out_dir: Path,
    holdout_path: Path,
    gpi_users: str,
    timeout_s: int,
) -> dict[str, Any]:
    cfg = job["config"]
    job_id = job["id"]
    run_dir = out_dir / "runs" / job_id
    run_dir.mkdir(parents=True, exist_ok=True)
    xml_path = out_dir / "junit" / f"{job_id}.xml"
    xml_path.parent.mkdir(parents=True, exist_ok=True)
    log_path = out_dir / "logs" / f"sim_{job_id}.log"
    if log_path.exists():
        log_path.unlink()
    result_path = out_dir / "results" / f"{job_id}.json"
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
            "COCOTB_TEST_MODULES": "test_e3b_stage2_burst_rtl",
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
            "CXL_E3B_JOB": json.dumps({k: v for k, v in job.items() if k != "config"}, sort_keys=True),
            "CXL_E3B_RESULT_PATH": str(result_path),
            "CXL_E3B_HOLDOUT_PATH": str(holdout_path),
        }
    )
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
    if result_path.is_file():
        row = json.loads(result_path.read_text(encoding="utf-8"))
        try:
            row["runner_holdout_parity"] = compare_with_holdout(row, holdout_path)
        except AssertionError as exc:
            problems.append(str(exc))
    else:
        problems.append("missing result json")

    return {
        "id": job_id,
        "status": "PASS" if not problems else "FAIL",
        "problems": problems,
        "sim_exit": sim_code,
        "runner_wall_s": wall,
        "junit": xml_path.relative_to(ROOT).as_posix(),
        "log": log_path.relative_to(ROOT).as_posix(),
        "result_json": result_path.relative_to(ROOT).as_posix(),
        "row": row,
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--seeds", type=int, nargs="+", default=list(E3B_SEEDS))
    parser.add_argument("--jobs", type=int, default=8)
    parser.add_argument("--make-jobs", type=int, default=4)
    parser.add_argument("--timeout-s", type=int, default=1800)
    parser.add_argument("--out-dir", type=Path, default=DEFAULT_OUT_DIR)
    parser.add_argument("--build-root", type=Path, default=DEFAULT_BUILD_ROOT)
    parser.add_argument("--holdout", type=Path, default=DEFAULT_HOLDOUT)
    args = parser.parse_args(argv)

    for flag_val in (str(args.out_dir), str(args.build_root)):
        if "\r" in flag_val:
            parser.error("carriage return in path argument; use LF line endings")

    if sys.platform != "linux":
        raise SystemExit("run_v9_e3b_stage2_burst_rtl.py must run inside Ubuntu WSL after scripts/wsl_env.sh")

    out_dir = args.out_dir.resolve()
    holdout_path = args.holdout.resolve()
    build_root = args.build_root.resolve()
    out_dir.mkdir(parents=True, exist_ok=True)
    build_root.mkdir(parents=True, exist_ok=True)

    cfg = rtl_config()
    t0 = time.monotonic()
    lint_step = e4b._lint_one(cfg, out_dir)
    build_step = None
    run_records = []
    if lint_step["status"] == "PASS":
        verilator_cpp, libs_dir, gpi_users = e4b._cocotb_runtime_paths()
        build_step = e4b._build_one(cfg, build_root, out_dir, verilator_cpp, libs_dir, args.make_jobs)
        if build_step["status"] == "PASS":
            exe = Path(build_step["exe"])
            jobs = select_jobs(seeds=args.seeds)
            with ThreadPoolExecutor(max_workers=args.jobs) as pool:
                run_records = list(
                    pool.map(
                        lambda j: _run_cocotb_job(j, exe, out_dir, holdout_path, gpi_users, args.timeout_s),
                        jobs,
                    )
                )

    passed_runs = [r for r in run_records if r["status"] == "PASS"]
    rows = [r["row"] for r in passed_runs if r["row"] is not None]
    total_wall = round(time.monotonic() - t0, 3)
    total_cycles = sum(row["total_cycles"] for row in rows)
    total_sim_wall = sum(row["wall_s"] for row in rows)
    pin_checks_total = sum(row["pin_checks"] for row in rows)
    bit_exact_count = sum(1 for row in rows if row.get("holdout_parity") == "BIT_EXACT")
    overall_pass = (
        lint_step["status"] == "PASS"
        and build_step is not None
        and build_step["status"] == "PASS"
        and len(passed_runs) == len(run_records)
        and len(run_records) > 0
    )
    means = None
    if rows:
        n_rows = len(rows)
        means = {
            "sparse_p99": sum(r["sparse_p99"] for r in rows) / n_rows,
            "heavy_max_ready_gap": sum(r["heavy_max_ready_gap"] for r in rows) / n_rows,
            "heavy_max_wall_gap": sum(r["heavy_max_wall_gap"] for r in rows) / n_rows,
            "sparse_g2f_mean": sum(r["sparse_g2f_mean"] for r in rows) / n_rows,
        }
    manifest = {
        "schema": "cxl-v9-e3b-stage2-burst-rtl-v1",
        "evidence_kind": "RTL_SIM",
        "status": "PASS" if overall_pass else "FAIL",
        "generated_utc": dt.datetime.now(dt.timezone.utc).isoformat(),
        "source_revision": e4b._source_revision(),
        "verilator_version": subprocess.check_output(["verilator", "--version"], text=True).strip(),
        "arm": E3B_ARM,
        "policy": E3B_POLICY,
        "seeds": list(args.seeds),
        "lint_step": lint_step,
        "build_step": build_step,
        "runs": [{k: v for k, v in r.items() if k != "row"} for r in run_records],
        "rows": rows,
        "means": means,
        "summary": {
            "lint_passed": int(lint_step["status"] == "PASS"),
            "lint_total": 1,
            "builds_passed": int(bool(build_step and build_step["status"] == "PASS")),
            "builds_total": 1,
            "runs_passed": len(passed_runs),
            "runs_total": len(run_records),
            "bit_exact_holdout_matches": bit_exact_count,
            "pin_checks_total": pin_checks_total,
            "total_sim_cycles": total_cycles,
            "sum_cocotb_wall_s": round(total_sim_wall, 3),
            "mean_cycles_per_sec": round(total_cycles / total_sim_wall, 2) if total_sim_wall > 0 else None,
            "end_to_end_wall_s": total_wall,
        },
    }
    manifest_path = out_dir / "manifest.json"
    manifest_path.write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
    print(
        json.dumps(
            {
                "status": manifest["status"],
                "manifest": manifest_path.relative_to(ROOT).as_posix(),
                "manifest_sha256": hashlib.sha256(manifest_path.read_bytes()).hexdigest(),
                "means": means,
                "summary": manifest["summary"],
            },
            indent=2,
        )
    )
    return 0 if overall_pass else 1


if __name__ == "__main__":
    raise SystemExit(main())
