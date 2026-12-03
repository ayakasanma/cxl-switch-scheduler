#!/usr/bin/env python3
"""Run and verify the complete B1_CTRL drain cohort in Ubuntu WSL Verilator/cocotb."""
from __future__ import annotations

import argparse
from concurrent.futures import ThreadPoolExecutor, as_completed
from datetime import datetime, timezone
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys

sys.dont_write_bytecode = True

import run_v9_e4b_n16_rtl as tools
import run_v12_b1_ctrl_drain_model as drain
import run_verify as verify


ROOT = drain.prior.ROOT
OUT = drain.OUT
TOP = "switch_top"
FILELIST = "rtl/filelist_switch.f"
TEST = "test_v12_b1_ctrl_drain_rtl"
RTL_FILE = "b1-ctrl-drain-rtl-summary.json"
MANIFEST = "b1-ctrl-drain-manifest.json"
POLICY_CODES = {
    "RR1": ("rr1", 1, 1),
    "RR10": ("rr10", 1, 10),
    "Main": ("main", 2, 10),
    "CGOF (2:1, RR)": ("cgof-rr", 4, 10),
    "CGOF (2:1, OF)": ("cgof-of", 5, 10),
}


def config(policy):
    slug, code, quantum = POLICY_CODES[policy]
    return dict(policy=policy, slug=slug, top=TOP, filelist=FILELIST,
                params=dict(N_SRC=drain.prior.N_SRC, POLICY=code, RR_QUANTUM=quantum, FAI_W=drain.prior.FAI_WINDOW))


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def simulate(case, executable, scratch, gpi_users, timeout):
    heavy, policy, seed = case
    slug = f"h{heavy}-{POLICY_CODES[policy][0]}-s{seed}"
    xml = OUT / "junit" / f"{slug}.xml"
    log = OUT / "logs" / f"sim_{slug}.log"
    result = OUT / "results" / f"{slug}.json"
    for path in (xml, log, result):
        path.unlink(missing_ok=True)
    run_dir = scratch / slug
    run_dir.mkdir(parents=True, exist_ok=True)
    env = os.environ | {
        "COCOTB_TOPLEVEL": TOP, "COCOTB_TEST_MODULES": TEST, "TOPLEVEL_LANG": "verilog",
        "COCOTB_RANDOM_SEED": str(seed), "COCOTB_RESULTS_FILE": str(xml),
        "COCOTB_TRUST_INERTIAL_WRITES": "1", "PYGPI_PYTHON_BIN": sys.executable, "GPI_USERS": gpi_users,
        "PYTHONPATH": os.pathsep.join(str(ROOT / path) for path in ("scripts", "sim/experimental")),
        "PYTHONDONTWRITEBYTECODE": "1", "PYTHONUNBUFFERED": "1",
        "CXL_DRAIN_CASE": json.dumps(case), "CXL_DRAIN_RESULT": str(result),
    }
    try:
        code = tools._run_logged([str(executable)], cwd=run_dir, log_path=log, env=env, timeout_s=timeout)
    except subprocess.TimeoutExpired:
        code = 124
    counts = verify.junit_counts(xml) if xml.is_file() else {}
    row = json.loads(result.read_bytes()) if result.is_file() else {}
    passed = (code == 0 and counts and not verify.judge_counts(counts, expect_tests=1)
              and str(counts.get("xml_random_seed")) == str(seed)
              and (row.get("n_heavy"), row.get("policy"), row.get("seed")) == case
              and row.get("completed_bursts") == drain.BURSTS)
    return row, {
        "config_id": f"B1_CTRL_H{heavy}", "policy": policy, "seed": seed, "status": "PASS" if passed else "FAIL",
        "sim_exit": code, "junit_counts": counts,
        "junit": xml.relative_to(ROOT).as_posix(), "log": log.relative_to(ROOT).as_posix(),
        "result_json": result.relative_to(ROOT).as_posix(),
    }


def reference_data(jobs):
    path = OUT / drain.MODEL_FILE
    if path.is_file():
        reference = json.loads(path.read_bytes())
        sealed = reference.get("source_files", {})
        current = drain.source_hashes()
        if sealed and all(current.get(name) == sha for name, sha in sealed.items()):
            return reference
    return drain.run_model(jobs)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--jobs", type=int, default=8)
    parser.add_argument("--make-jobs", type=int, default=2)
    parser.add_argument("--timeout-s", type=int, default=600)
    args = parser.parse_args()
    if sys.platform != "linux" or "microsoft" not in os.uname().release.lower():
        parser.error("run inside Ubuntu WSL after sourcing scripts/wsl_env.sh")
    if min(args.jobs, args.make_jobs, args.timeout_s) < 1:
        parser.error("jobs, make-jobs and timeout-s must be positive")

    for name in ("logs", "junit", "results"):
        (OUT / name).mkdir(parents=True, exist_ok=True)
    for name in (MANIFEST, RTL_FILE):
        (OUT / name).unlink(missing_ok=True)
    build_root = Path(os.environ.get("CXL_BUILD_ROOT", Path.home() / ".cache/cxl-scheduler/build")) / OUT.name
    version = subprocess.check_output(["verilator", "--version"], text=True).strip()
    cocotb_version = subprocess.check_output(["cocotb-config", "--version"], text=True).strip()
    rtl_sources = [line.strip() for line in (ROOT / FILELIST).read_text(encoding="utf-8").splitlines()
                   if line.strip() and not line.lstrip().startswith("//")]
    sources = drain.source_hashes() | {
        name: digest(ROOT / name) for name in [FILELIST, *rtl_sources, f"sim/experimental/{TEST}.py", "scripts/wsl_env.sh"]
    }
    configs = [config(policy) for policy in drain.POLICIES]
    lint, builds, simulations = [], [], {}
    with ThreadPoolExecutor(max_workers=args.jobs) as pool:
        lint = list(pool.map(lambda cfg: tools._lint_one(cfg, OUT), configs))
        lint_passed = sum(step["status"] == "PASS" for step in lint)
        print(f"Lint {lint_passed}/{len(configs)} PASS", flush=True)
        if lint_passed == len(configs):
            verilator_cpp, libs_dir, gpi_users = tools._cocotb_runtime_paths()
            builds = list(pool.map(lambda cfg: tools._build_one(
                cfg, build_root, OUT, verilator_cpp, libs_dir, args.make_jobs), configs))
            executables = {step["policy"]: Path(step["exe"]) for step in builds if step["status"] == "PASS"}
            print(f"Build {len(executables)}/{len(configs)} PASS", flush=True)
            if len(executables) == len(configs):
                futures = {
                    pool.submit(simulate, case, executables[case[1]], build_root / "runs", gpi_users, args.timeout_s): case
                    for case in drain.CASES
                }
                for future in as_completed(futures):
                    simulations[futures[future]] = future.result()
                    if len(simulations) % 50 == 0:
                        passed = sum(evidence["status"] == "PASS" for _, evidence in simulations.values())
                        print(f"RTL {len(simulations)}/{len(drain.CASES)} complete, {passed} PASS", flush=True)

    runs = []
    records = []
    matches = 0
    reference = reference_data(args.jobs) if simulations else None
    refs = {(row["n_heavy"], row["policy"], row["seed"]): row for row in reference["records"]} if reference else {}
    if reference:
        assert len(reference["records"]) == len(refs) == len(drain.CASES) and refs.keys() == set(drain.CASES)
    for case in drain.CASES:
        if case not in simulations:
            continue
        row, run = simulations[case]
        expected = refs[case]
        differences = sorted(key for key in row.keys() | expected.keys() if row.get(key) != expected.get(key))
        exact = run["status"] == "PASS" and not differences and row.keys() == expected.keys()
        run["holdout_parity"] = "BIT_EXACT" if exact else "MISMATCH"
        if not exact:
            run["differing_fields"] = differences
            print(f"{case}: {run['status']} / {run['holdout_parity']} {differences}; {run['log']}", flush=True)
        else:
            records.append(row | {"holdout_parity": "BIT_EXACT"})
            matches += 1
        runs.append(run)

    inputs_unchanged = all(digest(ROOT / name) == sha for name, sha in sources.items())
    runs_passed = sum(run["status"] == "PASS" for run in runs)
    all_complete = False
    if matches == len(drain.CASES):
        summary = drain.summarize(records, "RTL_SIM")
        assert summary["summary"] == reference["summary"] and summary["fits"] == reference["fits"]
        all_complete = all(row["total_bursts"] == drain.BURSTS * len(drain.SEEDS) for row in summary["summary"])
        drain.prior.v11m.write_json(summary, OUT / RTL_FILE)
    passed = runs_passed == matches == len(drain.CASES) and all_complete and inputs_unchanged
    manifest = {
        "status": "PASS" if passed else "FAIL", "suite": "B1_CTRL_DRAIN",
        "runs_expected": len(drain.CASES), "runs_passed": runs_passed, "bit_exact_matches": matches,
        "all_320_bursts_complete": all_complete, "top_module": TOP, "filelist": FILELIST,
        "generated_utc": datetime.now(timezone.utc).isoformat(),
        "command": ["python3", "-B", *sys.argv],
        "source_revision": tools._source_revision(), "source_files": sources, "inputs_unchanged": inputs_unchanged,
        "verilator_version": version, "cocotb_version": cocotb_version, "python_version": sys.version.split()[0],
        "rtl_configurations": configs, "lint_steps": lint, "build_steps": builds, "runs": runs,
        "artifact_sha256": {name: digest(OUT / name) for name in (drain.MODEL_FILE, RTL_FILE) if (OUT / name).is_file()},
    }
    drain.prior.v11m.write_json(manifest, OUT / MANIFEST)
    print(f"{manifest['status']}: {runs_passed} RTL runs passed, {matches}/{len(drain.CASES)} BIT_EXACT", flush=True)
    return 0 if passed else 1


if __name__ == "__main__":
    raise SystemExit(main())
