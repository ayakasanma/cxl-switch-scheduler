#!/usr/bin/env python3
"""Ubuntu WSL runner for E4b N=16 finite-Heavy RTL verification against V9 holdout."""
from __future__ import annotations

import argparse
from concurrent.futures import ThreadPoolExecutor
import datetime as dt
import hashlib
import json
import os
from pathlib import Path
import re
import subprocess
import sys
import time
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import run_verify as rv  # noqa: E402
import run_v9_model_controls as v9  # noqa: E402

E4B_N_SRC = 16
E4B_DEPTH = 16
E4B_WINDOW = 5_000_000
E4B_DRAIN_MODE = "continued_p090"
E4B_POLICIES = v9.E1_POLICIES
E4B_CASES = v9.E1_CASES
E4B_PILOT_SEEDS = (18501,)
E4B_ANCHOR_SEEDS = (18501, 18505, 18510, 18515, 18520)
E4B_ALL_SEEDS = v9.E1_SEEDS
DEFAULT_OUT_DIR = ROOT / "artifacts/implementation/v9-e4b-n16-rtl-20261128"
DEFAULT_HOLDOUT = ROOT / "artifacts/implementation/v9-model-controls-20261128/e1-drain-holdout.json"
DEFAULT_BUILD_ROOT = Path(
    os.environ.get("CXL_BUILD_ROOT", str(Path.home() / ".cache/cxl-scheduler/build/v9-e4b-n16-rtl"))
)

SCALAR_COMPARE_KEYS = (
    "n",
    "seed",
    "demand",
    "timing",
    "drain_mode",
    "sync_hosts",
    "policy",
    "trace",
    "ready_prefix_sha256",
    "drain_ready_sha256",
    "generated",
    "active_fires",
    "sparse_p99",
    "sparse_mean",
    "sparse_max",
    "heavy_max_gap",
    "heavy_mean",
    "heavy_done",
    "total_cycles",
    "drain_cycles",
    "sparse_completed_in_drain",
    "heavy_completed_in_drain",
)


def rtl_config_for_policy(policy: str) -> dict[str, Any]:
    """Return top module, filelist, and RTL elaboration parameters for one E4b policy."""
    if policy == "Main":
        return {
            "policy": policy,
            "slug": "main_n16",
            "top": "switch_top",
            "filelist": "rtl/filelist_switch.f",
            "params": {"N_SRC": E4B_N_SRC, "POLICY": 2, "RR_QUANTUM": 10, "FAI_W": E4B_WINDOW},
        }
    if policy == "RR10":
        return {
            "policy": policy,
            "slug": "rr10_n16",
            "top": "switch_top",
            "filelist": "rtl/filelist_switch.f",
            "params": {"N_SRC": E4B_N_SRC, "POLICY": 1, "RR_QUANTUM": 10, "FAI_W": E4B_WINDOW},
        }
    if policy == "RR1":
        return {
            "policy": policy,
            "slug": "rr1_n16",
            "top": "switch_top",
            "filelist": "rtl/filelist_switch.f",
            "params": {"N_SRC": E4B_N_SRC, "POLICY": 1, "RR_QUANTUM": 1, "FAI_W": E4B_WINDOW},
        }
    if policy in ("CGOF (1:1)", "CGOF (2:1)"):
        hw = 1 if policy == "CGOF (1:1)" else 2
        return {
            "policy": policy,
            "slug": f"cgof_hw{hw}_n16",
            "top": "cgof_unit_top",
            "filelist": "rtl/experimental/filelist_cgof_unit.f",
            "params": {
                "N_SRC": E4B_N_SRC,
                "DEPTH": E4B_DEPTH,
                "FAI_W": E4B_WINDOW,
                "HIGH_WEIGHT": hw,
                "ELIGIBLE_RR": 0,
            },
        }
    raise ValueError(f"unsupported E4b policy {policy!r}")


def gflags(params: dict[str, int]) -> list[str]:
    return [f"-G{k}={v}" for k, v in params.items()]


def lint_cmd(cfg: dict[str, Any]) -> list[str]:
    return (
        ["verilator"]
        + rv.LINT_FLAGS
        + ["--top-module", cfg["top"]]
        + gflags(cfg["params"])
        + ["-f", cfg["filelist"]]
    )


def verilate_cmd(
    cfg: dict[str, Any], build_dir: Path, verilator_cpp: Path, libs_dir: Path
) -> list[str]:
    return (
        [
            "verilator",
            "-cc",
            "--exe",
            "-Mdir",
            str(build_dir),
            "--top-module",
            cfg["top"],
            "--vpi",
            "--public-flat-rw",
            "--prefix",
            "Vtop",
            "-o",
            cfg["top"],
            "-LDFLAGS",
            f"-Wl,-rpath,{libs_dir} -L{libs_dir} -lcocotbvpi_verilator",
            "--timescale",
            rv.SIM_TIMESCALE,
        ]
        + rv.SIM_STRICT_FLAGS
        + gflags(cfg["params"])
        + [str(verilator_cpp), "-f", cfg["filelist"]]
    )


def select_jobs(
    *,
    seeds: tuple[int, ...] | list[int],
    policies: tuple[str, ...] | list[str] = E4B_POLICIES,
    cases: tuple[tuple[str, str], ...] = E4B_CASES,
) -> list[dict[str, Any]]:
    seed_list = [int(s) for s in seeds]
    if not seed_list or len(seed_list) != len(set(seed_list)):
        raise ValueError("unique non-empty seeds required")
    policy_list = list(policies)
    if not policy_list or set(policy_list) - set(E4B_POLICIES):
        raise ValueError(f"unsupported policies {set(policy_list) - set(E4B_POLICIES)}")
    jobs = []
    for seed in seed_list:
        for demand, timing in cases:
            case_slug = f"{demand}_{timing}".replace("-", "_")
            for policy in policy_list:
                cfg = rtl_config_for_policy(policy)
                jobs.append(
                    {
                        "id": f"s{seed}_{case_slug}_{cfg['slug']}",
                        "n": E4B_N_SRC,
                        "seed": seed,
                        "demand": demand,
                        "timing": timing,
                        "drain_mode": E4B_DRAIN_MODE,
                        "sync_hosts": None,
                        "policy": policy,
                        "config": cfg,
                    }
                )
    return jobs


def compare_with_holdout(rtl_row: dict[str, Any], holdout_path: Path) -> str:
    """Verify exact bit parity of one RTL result row against the V9 model holdout JSON."""
    payload = json.loads(holdout_path.read_text(encoding="utf-8"))
    ref = None
    for cand in payload.get("e1a_rows", []):
        if (
            cand["seed"] == rtl_row["seed"]
            and cand["demand"] == rtl_row["demand"]
            and cand["timing"] == rtl_row["timing"]
            and cand["drain_mode"] == rtl_row["drain_mode"]
            and cand["sync_hosts"] == rtl_row["sync_hosts"]
            and cand["policy"] == rtl_row["policy"]
        ):
            ref = cand
            break
    if ref is None:
        return "NO_REFERENCE_ROW"
    for key in SCALAR_COMPARE_KEYS:
        if rtl_row[key] != ref[key]:
            raise AssertionError(
                f"holdout parity mismatch for {rtl_row['policy']} s{rtl_row['seed']} "
                f"{rtl_row['demand']}/{rtl_row['timing']} {key}: rtl={rtl_row[key]!r} != ref={ref[key]!r}"
            )
    return "BIT_EXACT"


def _source_revision() -> dict[str, Any]:
    head = subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=ROOT, text=True).strip()
    return {"git_head": head}


def _cocotb_runtime_paths() -> tuple[Path, Path, str]:
    import cocotb_tools.config as cocotb_config
    import find_libpython

    libpython = find_libpython.find_libpython()
    if libpython is None:
        raise RuntimeError("libpython not found in active Python environment")
    verilator_cpp = Path(cocotb_config.share_dir) / "lib" / "verilator" / "verilator.cpp"
    libs_dir = Path(cocotb_config.libs_dir)
    gpi_users = f"{libpython};{cocotb_config.pygpi_entry_point()}"
    return verilator_cpp, libs_dir, gpi_users


def _run_logged(cmd: list[str], *, cwd: Path, log_path: Path, env: dict[str, str] | None = None, timeout_s: int = 3600) -> int:
    log_path.parent.mkdir(parents=True, exist_ok=True)
    with open(log_path, "ab") as fh:
        fh.write(f"$ {' '.join(cmd)}\n".encode("utf-8"))
        proc = subprocess.run(
            cmd,
            cwd=cwd,
            env=env,
            stdout=fh,
            stderr=subprocess.STDOUT,
            timeout=timeout_s,
        )
        return proc.returncode


def _lint_one(cfg: dict[str, Any], out_dir: Path) -> dict[str, Any]:
    log_path = out_dir / "logs" / f"lint_{cfg['slug']}.log"
    if log_path.exists():
        log_path.unlink()
    t0 = time.monotonic()
    code = _run_logged(lint_cmd(cfg), cwd=ROOT, log_path=log_path)
    text = log_path.read_text(encoding="utf-8", errors="replace")
    diags = [ln for ln in text.splitlines() if re.match(r"^%(Warning|Error)", ln)]
    ok = code == 0 and not diags
    return {
        "name": f"lint:{cfg['slug']}",
        "policy": cfg["policy"],
        "top": cfg["top"],
        "params": cfg["params"],
        "filelist": cfg["filelist"],
        "status": "PASS" if ok else "FAIL",
        "exit_code": code,
        "diagnostics": len(diags),
        "log": log_path.relative_to(ROOT).as_posix(),
        "wall_s": round(time.monotonic() - t0, 3),
    }


def _build_one(
    cfg: dict[str, Any],
    build_root: Path,
    out_dir: Path,
    verilator_cpp: Path,
    libs_dir: Path,
    make_jobs: int,
) -> dict[str, Any]:
    build_dir = build_root / cfg["slug"]
    log_path = out_dir / "logs" / f"build_{cfg['slug']}.log"
    if log_path.exists():
        log_path.unlink()
    build_dir.mkdir(parents=True, exist_ok=True)
    t0 = time.monotonic()
    v_code = _run_logged(verilate_cmd(cfg, build_dir, verilator_cpp, libs_dir), cwd=ROOT, log_path=log_path)
    m_code = -1
    if v_code == 0:
        make_cmd = ["make", "-j", str(make_jobs), "-C", str(build_dir), "-f", "Vtop.mk", "VM_TRACE=0"]
        m_code = _run_logged(make_cmd, cwd=ROOT, log_path=log_path)
    exe = build_dir / cfg["top"]
    ok = v_code == 0 and m_code == 0 and exe.is_file()
    return {
        "name": f"build:{cfg['slug']}",
        "policy": cfg["policy"],
        "top": cfg["top"],
        "exe": str(exe),
        "status": "PASS" if ok else "FAIL",
        "verilate_exit": v_code,
        "make_exit": m_code,
        "log": log_path.relative_to(ROOT).as_posix(),
        "wall_s": round(time.monotonic() - t0, 3),
    }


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
            "COCOTB_TEST_MODULES": "test_e4b_n16_rtl",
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
            "CXL_E4B_JOB": json.dumps({k: v for k, v in job.items() if k != "config"}, sort_keys=True),
            "CXL_E4B_RESULT_PATH": str(result_path),
            "CXL_E4B_HOLDOUT_PATH": str(holdout_path),
        }
    )
    t0 = time.monotonic()
    sim_code = _run_logged([str(exe)], cwd=run_dir, log_path=log_path, env=env, timeout_s=timeout_s)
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
            parity = compare_with_holdout(row, holdout_path)
            row["runner_holdout_parity"] = parity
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
    parser.add_argument("--pilot", action="store_true", help="Run 1-seed E4b pilot (seed=18501, 15 runs)")
    parser.add_argument("--anchors", action="store_true", help="Run 5 anchor seeds (75 runs)")
    parser.add_argument("--full", action="store_true", help="Run all 20 seeds 18501..18520 (300 runs)")
    parser.add_argument("--seeds", type=int, nargs="+", help="Explicit unique seeds")
    parser.add_argument("--policies", nargs="+", choices=E4B_POLICIES, default=list(E4B_POLICIES))
    parser.add_argument("--jobs", type=int, default=5, help="Parallel Verilator/simulation worker count")
    parser.add_argument("--make-jobs", type=int, default=4, help="Parallel make -j per build")
    parser.add_argument("--timeout-s", type=int, default=1800)
    parser.add_argument("--lint-only", action="store_true")
    parser.add_argument("--out-dir", type=Path, default=DEFAULT_OUT_DIR)
    parser.add_argument("--build-root", type=Path, default=DEFAULT_BUILD_ROOT)
    parser.add_argument("--holdout", type=Path, default=DEFAULT_HOLDOUT)
    args = parser.parse_args(argv)

    for flag_val in (str(args.out_dir), str(args.build_root)):
        if "\r" in flag_val:
            parser.error("carriage return in path argument; use LF line endings")

    if sys.platform != "linux":
        raise SystemExit("run_v9_e4b_n16_rtl.py must run inside Ubuntu WSL after scripts/wsl_env.sh")

    modes = sum(int(bool(x)) for x in (args.pilot, args.anchors, args.full, args.seeds))
    if modes != 1 and not args.lint_only:
        parser.error("select exactly one of --pilot, --anchors, --full, or --seeds (unless --lint-only)")
    seeds = (
        E4B_PILOT_SEEDS
        if args.pilot or (args.lint_only and not (args.anchors or args.full or args.seeds))
        else E4B_ANCHOR_SEEDS
        if args.anchors
        else E4B_ALL_SEEDS
        if args.full
        else tuple(args.seeds)
    )
    out_dir = args.out_dir.resolve()
    holdout_path = args.holdout.resolve()
    build_root = args.build_root.resolve()
    out_dir.mkdir(parents=True, exist_ok=True)
    build_root.mkdir(parents=True, exist_ok=True)

    configs = [rtl_config_for_policy(p) for p in args.policies]
    t0 = time.monotonic()

    with ThreadPoolExecutor(max_workers=min(args.jobs, len(configs))) as pool:
        lint_steps = list(pool.map(lambda c: _lint_one(c, out_dir), configs))
    lint_fail = [s for s in lint_steps if s["status"] != "PASS"]

    build_steps = []
    run_records = []
    if not lint_fail and not args.lint_only:
        verilator_cpp, libs_dir, gpi_users = _cocotb_runtime_paths()
        with ThreadPoolExecutor(max_workers=min(args.jobs, len(configs))) as pool:
            build_steps = list(
                pool.map(
                    lambda c: _build_one(c, build_root, out_dir, verilator_cpp, libs_dir, args.make_jobs),
                    configs,
                )
            )
        build_map = {b["policy"]: Path(b["exe"]) for b in build_steps if b["status"] == "PASS"}
        if len(build_map) == len(configs):
            jobs = select_jobs(seeds=seeds, policies=args.policies)
            with ThreadPoolExecutor(max_workers=args.jobs) as pool:
                run_records = list(
                    pool.map(
                        lambda j: _run_cocotb_job(
                            j, build_map[j["policy"]], out_dir, holdout_path, gpi_users, args.timeout_s
                        ),
                        jobs,
                    )
                )

    passed_runs = [r for r in run_records if r["status"] == "PASS"]
    total_wall = round(time.monotonic() - t0, 3)
    rows = [r["row"] for r in passed_runs if r["row"] is not None]
    total_cycles = sum(row["total_cycles"] for row in rows)
    total_sim_wall = sum(row["wall_s"] for row in rows)
    pin_checks_total = sum(row["pin_checks"] for row in rows)
    bit_exact_count = sum(1 for row in rows if row.get("holdout_parity") == "BIT_EXACT")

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
    manifest = {
        "schema": "cxl-v9-e4b-n16-rtl-v1",
        "evidence_kind": "RTL_SIM",
        "status": "PASS" if overall_pass else "FAIL",
        "generated_utc": dt.datetime.now(dt.timezone.utc).isoformat(),
        "source_revision": _source_revision(),
        "verilator_version": verilator_ver,
        "seeds": list(seeds),
        "policies": list(args.policies),
        "cases": [list(c) for c in E4B_CASES],
        "drain_mode": E4B_DRAIN_MODE,
        "lint_steps": lint_steps,
        "build_steps": build_steps,
        "runs": [{k: v for k, v in r.items() if k != "row"} for r in run_records],
        "rows": rows,
        "summary": {
            "lint_passed": sum(1 for s in lint_steps if s["status"] == "PASS"),
            "lint_total": len(lint_steps),
            "builds_passed": sum(1 for s in build_steps if s["status"] == "PASS"),
            "builds_total": len(build_steps),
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
    summary_sha = hashlib.sha256(manifest_path.read_bytes()).hexdigest()
    print(
        json.dumps(
            {
                "status": manifest["status"],
                "manifest": manifest_path.relative_to(ROOT).as_posix(),
                "manifest_sha256": summary_sha,
                "summary": manifest["summary"],
            },
            indent=2,
        )
    )
    return 0 if overall_pass else 1


if __name__ == "__main__":
    raise SystemExit(main())
