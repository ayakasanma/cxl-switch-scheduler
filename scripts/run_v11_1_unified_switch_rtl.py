#!/usr/bin/env python3
"""Ubuntu WSL Verilator lint, negative-parameter, and cocotb verification for unified switch_top.

Verifies the Step 1 Stage 2 CGOF (POLICY=4, L_TS_EN=0) integration into rtl/top/switch_top.sv
across N in {4, 8, 16} and FAI_W in {64, 5_000_000}, verifies POLICY=0..3 regressions on the
updated filelist (including unified RR1 at N=4, 8, 16), tests POLICY=5 $fatal rejection, and
seals a source-hashed verification archive + manifest for FastX bundle binding.

Usage (inside Ubuntu WSL after ``source scripts/wsl_env.sh``):
  python3 -B scripts/run_v11_1_unified_switch_rtl.py --jobs 8
"""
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
import zipfile

sys.dont_write_bytecode = True

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT / "scripts") not in sys.path:
    sys.path.insert(0, str(ROOT / "scripts"))

import prepare_ppa_run as prep  # noqa: E402
import run_verify as rv  # noqa: E402
import run_v9_e4b_n16_rtl as e4b  # noqa: E402

DEFAULT_OUT_DIR = ROOT / "artifacts/implementation/v11.1-unified-switch-rtl-20261129"
DEFAULT_BUILD_ROOT = Path(
    os.environ.get("CXL_BUILD_ROOT", str(Path.home() / ".cache/cxl-scheduler/build/v11.1-unified-switch"))
)
FILELIST = "rtl/filelist_switch.f"
TOP_MODULE = "switch_top"
ZIP_FIXED_DT = (2026, 11, 29, 0, 0, 0)


def _sha256_file(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _cfg(
    *,
    slug: str,
    label: str,
    n_src: int,
    policy: int,
    rr_quantum: int = 10,
    fai_w: int = 5_000_000,
    cycles: int | None = None,
) -> dict[str, Any]:
    return {
        "policy": label,
        "label": label,
        "slug": slug,
        "top": TOP_MODULE,
        "filelist": FILELIST,
        "n_src": n_src,
        "policy_code": policy,
        "rr_quantum": rr_quantum,
        "fai_w": fai_w,
        "cycles": cycles if cycles is not None else (20_000 if policy == 4 else 4_000),
        "params": {
            "N_SRC": n_src,
            "POLICY": policy,
            "RR_QUANTUM": rr_quantum,
            "FAI_W": fai_w,
        },
    }


def build_lint_configs() -> list[dict[str, Any]]:
    cfgs: list[dict[str, Any]] = []
    specs = (
        ("fcfs", "FCFS", 0, 10),
        ("rr1", "RR1", 1, 1),
        ("rr10", "RR10", 1, 10),
        ("main", "FAI Main", 2, 10),
        ("alg2", "FAI Alg2", 3, 10),
        ("stage2", "Stage 2 CGOF", 4, 10),
    )
    for n in (4, 8, 16):
        for tag, label, pol, q in specs:
            cfgs.append(_cfg(slug=f"{tag}_n{n}_w5m", label=f"{label} N{n} W5M", n_src=n, policy=pol, rr_quantum=q))
        cfgs.append(
            _cfg(slug=f"stage2_n{n}_w64", label=f"Stage 2 CGOF N{n} W64", n_src=n, policy=4, fai_w=64)
        )
    return cfgs


def build_sim_configs() -> list[dict[str, Any]]:
    cfgs: list[dict[str, Any]] = []
    for n in (4, 8, 16):
        for w, wtag in ((64, "w64"), (5_000_000, "w5m")):
            cfgs.append(
                _cfg(
                    slug=f"stage2_n{n}_{wtag}",
                    label=f"Stage 2 CGOF N{n} ({wtag})",
                    n_src=n,
                    policy=4,
                    fai_w=w,
                    cycles=20_000,
                )
            )
    for n in (4, 8, 16):
        cfgs.append(
            _cfg(
                slug=f"rr1_n{n}_w5m",
                label=f"RR1 N{n} (w5m)",
                n_src=n,
                policy=1,
                rr_quantum=1,
                cycles=4_000,
            )
        )
    for slug, label, pol, q in (
        ("fcfs_n16_w5m", "FCFS N16 (w5m)", 0, 10),
        ("rr10_n16_w5m", "RR10 N16 (w5m)", 1, 10),
        ("main_n16_w5m", "FAI Main N16 (w5m)", 2, 10),
        ("alg2_n16_w5m", "FAI Alg2 N16 (w5m)", 3, 10),
    ):
        cfgs.append(_cfg(slug=slug, label=label, n_src=16, policy=pol, rr_quantum=q, cycles=4_000))
    return cfgs


def _run_negative_policy_check(out_dir: Path) -> dict[str, Any]:
    log_path = out_dir / "logs" / "neg_policy5.log"
    if log_path.exists():
        log_path.unlink()

    t0 = time.monotonic()
    cmd = (
        ["verilator"]
        + rv.LINT_FLAGS
        + [
            "--top-module",
            TOP_MODULE,
            "-GN_SRC=4",
            "-GPOLICY=5",
            "-GRR_QUANTUM=10",
            "-GFAI_W=5000000",
            "-f",
            FILELIST,
        ]
    )
    code = e4b._run_logged(cmd, cwd=ROOT, log_path=log_path)
    text = log_path.read_text(encoding="utf-8", errors="replace")
    fatal_matched = "%Warning-USERFATAL" in text and "switch_top: POLICY=5 is not supported" in text
    ok = code != 0 and fatal_matched
    return {
        "name": "negative:policy5_fatal",
        "status": "PASS" if ok else "FAIL",
        "lint_exit": code,
        "fatal_message_matched": fatal_matched,
        "log": log_path.relative_to(ROOT).as_posix(),
        "wall_s": round(time.monotonic() - t0, 3),
    }


def _run_cocotb_cfg(
    cfg: dict[str, Any],
    exe: Path,
    out_dir: Path,
    scratch_runs: Path,
    gpi_users: str,
    seed: int,
    timeout_s: int,
) -> dict[str, Any]:
    slug = cfg["slug"]
    run_dir = scratch_runs / slug
    run_dir.mkdir(parents=True, exist_ok=True)
    xml_path = out_dir / "junit" / f"{slug}.xml"
    xml_path.parent.mkdir(parents=True, exist_ok=True)
    log_path = out_dir / "logs" / f"sim_{slug}.log"
    if log_path.exists():
        log_path.unlink()
    result_path = out_dir / "results" / f"{slug}.json"
    result_path.parent.mkdir(parents=True, exist_ok=True)
    if result_path.exists():
        result_path.unlink()

    pythonpath_parts = [
        str(ROOT),
        str(ROOT / "sim/experimental"),
        str(ROOT / "sim/common"),
        str(ROOT / "refc"),
    ] + [p for p in sys.path if p]

    env = os.environ.copy()
    env.update(
        {
            "COCOTB_TOPLEVEL": TOP_MODULE,
            "COCOTB_TEST_MODULES": "test_v11_1_unified_switch_rtl",
            "TOPLEVEL_LANG": "verilog",
            "COCOTB_RANDOM_SEED": str(seed),
            "COCOTB_RESULTS_FILE": str(xml_path),
            "COCOTB_TRUST_INERTIAL_WRITES": "1",
            "PYGPI_PYTHON_BIN": sys.executable,
            "GPI_USERS": gpi_users,
            "PYTHONPATH": os.pathsep.join(pythonpath_parts),
            "PYTHONDONTWRITEBYTECODE": "1",
            "PYTHONUNBUFFERED": "1",
            "CXL_REPO_ROOT": str(ROOT),
            "CXL_UNIFIED_N_SRC": str(cfg["n_src"]),
            "CXL_UNIFIED_POLICY": str(cfg["policy_code"]),
            "CXL_UNIFIED_RR_QUANTUM": str(cfg["rr_quantum"]),
            "CXL_UNIFIED_FAI_W": str(cfg["fai_w"]),
            "CXL_UNIFIED_CYCLES": str(cfg["cycles"]),
            "CXL_UNIFIED_SEED": str(seed),
            "CXL_UNIFIED_RESULT_PATH": str(result_path),
        }
    )

    t0 = time.monotonic()
    sim_code = e4b._run_logged([str(exe)], cwd=run_dir, log_path=log_path, env=env, timeout_s=timeout_s)
    wall = round(time.monotonic() - t0, 3)

    problems: list[str] = []
    counts = rv.junit_counts(xml_path) if xml_path.is_file() else {}
    if not xml_path.is_file():
        problems.append("missing JUnit XML")
    else:
        expect_executed = 2 if cfg["policy_code"] == 4 else 1
        expect_skipped = 0 if cfg["policy_code"] == 4 else 1
        if counts.get("tests") != 2:
            problems.append(f"JUnit tests={counts.get('tests')} != 2")
        if counts.get("skipped") != expect_skipped:
            problems.append(f"JUnit skipped={counts.get('skipped')} != {expect_skipped}")
        if counts.get("failures", 0) != 0 or counts.get("errors", 0) != 0:
            problems.append(f"JUnit failures/errors={counts.get('failures')}/{counts.get('errors')}")
        if (counts.get("tests", 0) - counts.get("skipped", 0)) != expect_executed:
            problems.append("executed test count mismatch")
        if str(counts.get("xml_random_seed")) != str(seed):
            problems.append(f"JUnit seed mismatch: {counts.get('xml_random_seed')} != {seed}")
    if sim_code != 0:
        problems.append(f"sim exit code {sim_code}")

    result_data = None
    if result_path.is_file():
        result_data = json.loads(result_path.read_text(encoding="utf-8"))
        tests = result_data.get("tests", {})
        if "test_02_randomized_parity" not in tests:
            problems.append("missing test_02_randomized_parity in result JSON")
        elif tests["test_02_randomized_parity"].get("result") != "PASS":
            problems.append("test_02 result != PASS")
        if cfg["policy_code"] == 4 and "test_01_reset_and_directed_cgof_stage2" not in tests:
            problems.append("missing test_01_reset_and_directed_cgof_stage2 in result JSON")
    else:
        problems.append("missing result JSON")

    return {
        "slug": slug,
        "label": cfg["label"],
        "params": cfg["params"],
        "cycles": cfg["cycles"],
        "seed": seed,
        "status": "PASS" if not problems else "FAIL",
        "problems": problems,
        "sim_exit": sim_code,
        "junit_counts": counts,
        "wall_s": wall,
        "junit": xml_path.relative_to(ROOT).as_posix(),
        "log": log_path.relative_to(ROOT).as_posix(),
        "result_json": result_path.relative_to(ROOT).as_posix(),
        "result": result_data,
    }


def _seal_sources_zip(zip_path: Path, rel_paths: list[str]) -> str:
    if zip_path.exists():
        zip_path.unlink()
    with zipfile.ZipFile(zip_path, "w", compression=zipfile.ZIP_DEFLATED) as zf:
        for rel in sorted(set(rel_paths)):
            src = ROOT / rel
            info = zipfile.ZipInfo(rel, date_time=ZIP_FIXED_DT)
            info.external_attr = 0o644 << 16
            zf.writestr(info, src.read_bytes())
    return _sha256_file(zip_path)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Verify unified switch_top POLICY=0..4 in WSL.")
    parser.add_argument("--jobs", type=int, default=8)
    parser.add_argument("--make-jobs", type=int, default=4)
    parser.add_argument("--seed", type=int, default=509)
    parser.add_argument("--timeout-s", type=int, default=600)
    parser.add_argument("--out-dir", type=Path, default=DEFAULT_OUT_DIR)
    parser.add_argument("--build-root", type=Path, default=DEFAULT_BUILD_ROOT)
    args = parser.parse_args(argv)

    if sys.platform != "linux":
        raise SystemExit("run_v11_1_unified_switch_rtl.py must run inside Ubuntu WSL")

    out_dir = args.out_dir.resolve()
    build_root = args.build_root.resolve()
    scratch_runs = build_root / "runs"
    for p in (out_dir, out_dir / "logs", build_root, scratch_runs):
        p.mkdir(parents=True, exist_ok=True)

    rtl_sources = prep.parse_filelist(ROOT)
    pinned_files = rtl_sources + [
        FILELIST,
        "sim/experimental/test_v11_1_unified_switch_rtl.py",
        "scripts/run_v11_1_unified_switch_rtl.py",
    ]
    source_hashes = {rel: _sha256_file(ROOT / rel) for rel in pinned_files}

    t0 = time.monotonic()
    lint_cfgs = build_lint_configs()
    with ThreadPoolExecutor(max_workers=min(args.jobs, len(lint_cfgs))) as pool:
        lint_steps = list(pool.map(lambda c: e4b._lint_one(c, out_dir), lint_cfgs))

    neg_step = _run_negative_policy_check(out_dir)

    sim_cfgs = build_sim_configs()
    verilator_cpp, libs_dir, gpi_users = e4b._cocotb_runtime_paths()
    with ThreadPoolExecutor(max_workers=min(args.jobs, len(sim_cfgs))) as pool:
        build_steps = list(
            pool.map(
                lambda c: e4b._build_one(c, build_root, out_dir, verilator_cpp, libs_dir, args.make_jobs),
                sim_cfgs,
            )
        )

    build_map = {b["name"].removeprefix("build:"): Path(b["exe"]) for b in build_steps if b["status"] == "PASS"}
    sim_steps: list[dict[str, Any]] = []
    if len(build_map) == len(sim_cfgs):
        with ThreadPoolExecutor(max_workers=min(args.jobs, len(sim_cfgs))) as pool:
            sim_steps = list(
                pool.map(
                    lambda c: _run_cocotb_cfg(
                        c, build_map[c["slug"]], out_dir, scratch_runs, gpi_users, args.seed, args.timeout_s
                    ),
                    sim_cfgs,
                )
            )

    sources_zip_path = out_dir / "sources.zip"
    sources_zip_sha = _seal_sources_zip(sources_zip_path, rtl_sources + [FILELIST])

    verilator_ver = subprocess.check_output(["verilator", "--version"], text=True).strip()
    cocotb_ver = subprocess.check_output(["cocotb-config", "--version"], text=True).strip()
    all_ok = (
        all(s["status"] == "PASS" for s in lint_steps)
        and neg_step["status"] == "PASS"
        and len(build_steps) == len(sim_cfgs)
        and all(b["status"] == "PASS" for b in build_steps)
        and len(sim_steps) == len(sim_cfgs)
        and all(s["status"] == "PASS" for s in sim_steps)
    )

    manifest = {
        "schema": "cxl-v11.1-unified-switch-rtl-v1",
        "evidence_kind": "RTL_SIM",
        "status": "PASS" if all_ok else "FAIL",
        "generated_utc": dt.datetime.now(dt.timezone.utc).isoformat(),
        "top_module": TOP_MODULE,
        "filelist": FILELIST,
        "rtl_filelist_order": rtl_sources,
        "source_revision": e4b._source_revision(),
        "verilator_version": verilator_ver,
        "cocotb_version": cocotb_ver,
        "source_files": source_hashes,
        "sources_zip": sources_zip_path.relative_to(ROOT).as_posix(),
        "sources_zip_sha256": sources_zip_sha,
        "lint_steps": lint_steps,
        "negative_check": neg_step,
        "build_steps": build_steps,
        "sim_runs": [{k: v for k, v in r.items() if k != "result"} for r in sim_steps],
        "summary": {
            "lint_passed": sum(1 for s in lint_steps if s["status"] == "PASS"),
            "lint_total": len(lint_steps),
            "negative_passed": neg_step["status"] == "PASS",
            "builds_passed": sum(1 for b in build_steps if b["status"] == "PASS"),
            "builds_total": len(build_steps),
            "sims_passed": sum(1 for s in sim_steps if s["status"] == "PASS"),
            "sims_total": len(sim_steps),
            "wall_s": round(time.monotonic() - t0, 3),
        },
    }
    manifest_path = out_dir / "manifest.json"
    manifest_path.write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8", newline="\n")
    manifest_sha = _sha256_file(manifest_path)

    lines = [
        "# V11.1 Unified `switch_top` RTL Verification Summary",
        "",
        f"- **Status**: `{manifest['status']}`",
        f"- **Generated (UTC)**: `{manifest['generated_utc']}`",
        f"- **Verilator**: `{verilator_ver}` | **cocotb**: `{cocotb_ver}`",
        f"- **Lint**: `{manifest['summary']['lint_passed']}/{manifest['summary']['lint_total']}` zero-warning Verilator strict lints",
        f"- **Negative POLICY=5**: `{neg_step['status']}` (`lint_exit={neg_step['lint_exit']}`, matched `%Warning-USERFATAL` + `$fatal`)",
        f"- **Cocotb Simulations**: `{manifest['summary']['sims_passed']}/{manifest['summary']['sims_total']}` PASS",
        f"- **Sealed Archive**: `{manifest['sources_zip']}` (`{sources_zip_sha}`)",
        "",
        "| Config | Params | Cycles | JUnit | Status | Wall (s) |",
        "|---|---|---:|---|---|---:|",
    ]
    for r in sim_steps:
        jc = r["junit_counts"]
        p = r["params"]
        pstr = f"N={p['N_SRC']}, P={p['POLICY']}, Q={p['RR_QUANTUM']}, W={p['FAI_W']}"
        lines.append(
            f"| {r['label']} | `{pstr}` | {r['cycles']} | {jc.get('tests')}t/{jc.get('skipped')}s/{jc.get('failures')}f | {r['status']} | {r['wall_s']:.2f} |"
        )
    (out_dir / "SUMMARY.md").write_text("\n".join(lines) + "\n", encoding="utf-8", newline="\n")

    print(
        json.dumps(
            {
                "status": manifest["status"],
                "manifest": manifest_path.relative_to(ROOT).as_posix(),
                "manifest_sha256": manifest_sha,
                "sources_zip_sha256": sources_zip_sha,
                "summary": manifest["summary"],
            },
            indent=2,
        )
    )
    return 0 if all_ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
