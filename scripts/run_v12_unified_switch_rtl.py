#!/usr/bin/env python3
"""Verify and seal unified switch_top POLICY=0..6 using Ubuntu WSL."""
from __future__ import annotations

import argparse
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
import json
import os
from pathlib import Path
import subprocess
import sys
import zipfile

sys.dont_write_bytecode = True

import run_v11_1_unified_switch_rtl as prior


ROOT, FILELIST, TOP = prior.ROOT, prior.FILELIST, prior.TOP_MODULE
DEFAULT_OUT = ROOT / "artifacts/implementation/v12-unified-switch-rtl-20261130"
DEFAULT_BUILD = Path(os.environ.get("CXL_BUILD_ROOT", Path.home() / ".cache/cxl-scheduler/build")) / "v12-unified"
TEST = "test_v12_unified_switch_rtl"
CASES = (
    ("fcfs", "FCFS", 0, 10), ("rr1", "RR1", 1, 1), ("rr10", "RR10", 1, 10),
    ("main", "FAI Main", 2, 10), ("alg2", "FAI ImmBuf", 3, 10),
    ("stage2", "CGRR", 4, 10), ("cgof", "CGOF", 5, 10), ("cgrr-ts", "CGRR with TS", 6, 10),
)


def configurations():
    return [
        prior._cfg(slug=f"{tag}_n{sources}_{window_tag}", label=f"{label} N{sources} {window_tag}",
                   n_src=sources, policy=policy, rr_quantum=quantum, fai_w=window,
                   cycles=20_000 if policy >= 4 else 4_000)
        for sources in (4, 8, 16)
        for window, window_tag in ((64, "w64"), (5_000_000, "w5m"))
        for tag, label, policy, quantum in CASES
    ]


def parity_config(cfg, build_root):
    folder = build_root / cfg["slug"]
    folder.mkdir(parents=True, exist_ok=True)
    wrapper = folder / "v12_parity_top.sv"

    def instance(module, name, params, output):
        return f"""    {module} #({params}) {name} (
      .clk(clk), .rst_n(rst_n), .i_in_valid(i_in_valid), .i_in_desc(i_in_desc),
      .i_out_ready(i_out_ready), .o_in_ready({output}[N_SRC-1:0]),
      .o_out_valid({output}[N_SRC]),
      .o_out_source({output}[N_SRC+1 +: $clog2(N_SRC)]),
      .o_out_desc({output}[N_SRC+1+$clog2(N_SRC) +: DESC_W])
    );"""

    common = ".N_SRC(N_SRC), .FAI_W(FAI_W)"
    primary = instance(TOP, "u_dut", common + ", .POLICY(POLICY), .RR_QUANTUM(RR_QUANTUM)", "o_dut")
    oldest = instance("cgof_unit_top", "u_ref", common + ", .DEPTH(16), .HIGH_WEIGHT(2), .ELIGIBLE_RR(0)", "o_ref")
    rr = instance(TOP, "u_ref", common + ", .POLICY(4), .RR_QUANTUM(RR_QUANTUM)", "o_ref")
    wrapper.write_text(f"""module v12_parity_top #(
  parameter int unsigned N_SRC = 4, POLICY = 5, RR_QUANTUM = 10, FAI_W = 64,
  localparam int unsigned DESC_W = cxl_sched_pkg::L_DESC_W
) (
  input logic clk, rst_n, i_out_ready,
  input logic [N_SRC-1:0] i_in_valid,
  input logic [N_SRC*DESC_W-1:0] i_in_desc,
  output logic [N_SRC+DESC_W+$clog2(N_SRC):0] o_dut, o_ref
);
{primary}
  if (POLICY == 5) begin : gen_oldest
{oldest}
  end else begin : gen_eligible_rr
{rr}
  end
endmodule
""", encoding="ascii", newline="\n")
    filelist = folder / "v12_parity.f"
    filelist.write_text(
        f"-f {FILELIST}\nrtl/experimental/cgof_unit_top.sv\n{wrapper}\n", encoding="ascii", newline="\n",
    )
    return cfg | {"top": "v12_parity_top", "filelist": str(filelist)}


def simulate(cfg, build, out, scratch, gpi_users, seed, timeout):
    executable = Path(build["exe"])
    if cfg["policy_code"] < 5:
        return prior._run_cocotb_cfg(cfg, executable, out, scratch, gpi_users, seed, timeout)

    slug = cfg["slug"]
    xml = out / "junit" / f"{slug}.xml"
    result = out / "results" / f"{slug}.json"
    log = out / "logs" / f"sim_{slug}.log"
    for path in (xml, result, log):
        path.unlink(missing_ok=True)
    run_dir = scratch / slug
    run_dir.mkdir(parents=True, exist_ok=True)
    env = os.environ | {
        "COCOTB_TOPLEVEL": "v12_parity_top", "COCOTB_TEST_MODULES": TEST,
        "TOPLEVEL_LANG": "verilog", "COCOTB_RANDOM_SEED": str(seed),
        "COCOTB_RESULTS_FILE": str(xml), "COCOTB_TRUST_INERTIAL_WRITES": "1",
        "PYGPI_PYTHON_BIN": sys.executable, "GPI_USERS": gpi_users,
        "PYTHONPATH": os.pathsep.join(str(ROOT / path) for path in ("refc", "sim/common", "sim/experimental")),
        "PYTHONDONTWRITEBYTECODE": "1", "PYTHONUNBUFFERED": "1",
        "CXL_UNIFIED_N_SRC": str(cfg["n_src"]), "CXL_UNIFIED_POLICY": str(cfg["policy_code"]),
        "CXL_UNIFIED_FAI_W": str(cfg["fai_w"]), "CXL_UNIFIED_CYCLES": str(cfg["cycles"]),
        "CXL_UNIFIED_SEED": str(seed), "CXL_UNIFIED_RESULT_PATH": str(result),
    }
    code = prior.e4b._run_logged([str(executable)], cwd=run_dir, log_path=log, env=env, timeout_s=timeout)
    counts = prior.rv.junit_counts(xml) if xml.is_file() else {}
    evidence = json.loads(result.read_bytes()) if result.is_file() else {}
    passed = (
        code == 0 and counts.get("tests") == 1 and counts.get("skipped") == 0
        and counts.get("failures") == 0 and counts.get("errors") == 0
        and str(counts.get("xml_random_seed")) == str(seed)
        and evidence.get("result") == "PASS" and evidence.get("policy") == cfg["policy_code"]
        and evidence.get("seed") == seed
    )
    return {
        "slug": slug, "params": cfg["params"], "status": "PASS" if passed else "FAIL",
        "sim_exit": code, "junit_counts": counts, "junit": xml.relative_to(ROOT).as_posix(),
        "result_json": result.relative_to(ROOT).as_posix(), "log": log.relative_to(ROOT).as_posix(),
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--jobs", type=int, default=8)
    parser.add_argument("--make-jobs", type=int, default=2)
    parser.add_argument("--seed", type=int, default=509)
    parser.add_argument("--timeout-s", type=int, default=600)
    parser.add_argument("--out-dir", type=Path, default=DEFAULT_OUT)
    parser.add_argument("--build-root", type=Path, default=DEFAULT_BUILD)
    args = parser.parse_args()
    if sys.platform != "linux":
        parser.error("run inside Ubuntu WSL after sourcing scripts/wsl_env.sh")
    if min(args.jobs, args.make_jobs, args.timeout_s) <= 0:
        parser.error("jobs, make-jobs and timeout-s must be positive")
    version = subprocess.check_output(["verilator", "--version"], text=True).strip()
    if version.split()[:2] != ["Verilator", "5.052"]:
        parser.error(f"expected Verilator 5.052, got {version}")
    out = args.out_dir.resolve()
    build_root = args.build_root.resolve()
    for name in ("logs", "junit", "results"):
        (out / name).mkdir(parents=True, exist_ok=True)
    manifest_path = out / "manifest.json"
    manifest_path.unlink(missing_ok=True)
    rtl_sources = prior.prep.parse_filelist(ROOT)
    sealed = [*rtl_sources, FILELIST]
    verification_inputs = [
        "rtl/experimental/cgof_unit_top.sv",
        "scripts/run_v9_e4b_n16_rtl.py", "scripts/run_verify.py", "scripts/wsl_env.sh",
        "scripts/run_v11_1_unified_switch_rtl.py", "scripts/run_v12_unified_switch_rtl.py",
        "sim/common/hier_util.py", "sim/experimental/test_v11_1_unified_switch_rtl.py",
        f"sim/experimental/{TEST}.py",
        *(path.relative_to(ROOT).as_posix() for path in sorted((ROOT / "refc/cxl_model").glob("*.py"))),
    ]
    hashes = {name: prior._sha256_file(ROOT / name) for name in sealed + verification_inputs}
    configs = configurations()
    negative_log = out / "logs" / "neg_policy7.log"
    negative_log.unlink(missing_ok=True)
    negative_cfg = prior._cfg(slug="invalid", label="Invalid POLICY", n_src=4, policy=7)
    with ThreadPoolExecutor(max_workers=args.jobs) as pool:
        lint = list(pool.map(lambda cfg: prior.e4b._lint_one(cfg, out), configs))
        code = prior.e4b._run_logged(prior.e4b.lint_cmd(negative_cfg), cwd=ROOT, log_path=negative_log)
        text = negative_log.read_text(encoding="utf-8", errors="replace")
        fatal = "%Warning-USERFATAL" in text and "switch_top: POLICY=7 is not supported" in text
        negative = dict(status="PASS" if code != 0 and fatal else "FAIL", lint_exit=code,
                        fatal_message_matched=fatal, log=negative_log.relative_to(ROOT).as_posix())
        print(f"Lint PASS {sum(step['status'] == 'PASS' for step in lint)}/{len(lint)}, POLICY=7 {negative['status']}",
              flush=True)
        builds, sims = [], []
        if negative["status"] == "PASS" and all(step["status"] == "PASS" for step in lint):
            verilator_cpp, libs_dir, gpi_users = prior.e4b._cocotb_runtime_paths()
            specs = [cfg if cfg["policy_code"] < 5 else parity_config(cfg, build_root) for cfg in configs]
            builds = list(pool.map(lambda cfg: prior.e4b._build_one(
                cfg, build_root, out, verilator_cpp, libs_dir, args.make_jobs), specs))
            print(f"Build PASS {sum(step['status'] == 'PASS' for step in builds)}/{len(configs)}", flush=True)
            sims = list(pool.map(lambda pair: simulate(
                *pair, out, build_root / "runs", gpi_users, args.seed, args.timeout_s),
                [(cfg, build) for cfg, build in zip(configs, builds, strict=True) if build["status"] == "PASS"]))
    summary = {
        "lint_passed": sum(step["status"] == "PASS" for step in lint), "lint_total": len(configs),
        "negative_passed": negative["status"] == "PASS",
        "builds_passed": sum(step["status"] == "PASS" for step in builds), "builds_total": len(configs),
        "sims_passed": sum(step["status"] == "PASS" for step in sims), "sims_total": len(configs),
        "tests_executed": sum(step["junit_counts"].get("tests", 0) -
                              step["junit_counts"].get("skipped", 0) for step in sims),
    }
    unchanged = all(prior._sha256_file(ROOT / name) == digest for name, digest in hashes.items())
    passed = unchanged and summary["negative_passed"] and all(
        summary[f"{stage}_passed"] == len(configs) for stage in ("lint", "builds", "sims"))
    manifest = {
        "schema": "cxl-v12-unified-switch-rtl-v1", "status": "PASS" if passed else "FAIL",
        "evidence_kind": "RTL_SIM", "top_module": TOP, "filelist": FILELIST,
        "generated_utc": datetime.now(timezone.utc).isoformat(),
        "source_revision": prior.e4b._source_revision(),
        "verilator_version": version,
        "cocotb_version": subprocess.check_output(["cocotb-config", "--version"], text=True).strip(),
        "rtl_filelist_order": rtl_sources, "source_files": {name: hashes[name] for name in sealed},
        "verification_inputs": {name: hashes[name] for name in verification_inputs}, "inputs_unchanged": unchanged,
        "lint_steps": lint, "negative_check": negative, "build_steps": builds,
        "sim_runs": [{key: val for key, val in run.items() if key != "result"} for run in sims], "summary": summary,
    }
    if passed:
        archive = out / "sources.zip"
        with zipfile.ZipFile(archive, "w", compression=zipfile.ZIP_DEFLATED) as bundle:
            for name in sealed:
                data = (ROOT / name).read_bytes()
                if b"\r" in data or b"\xc2\xb7" in data or prior.hashlib.sha256(data).hexdigest() != hashes[name]:
                    raise ValueError(f"Cannot seal changed or nonconforming source {name}")
                info = zipfile.ZipInfo(name, date_time=(2026, 11, 30, 0, 0, 0))
                info.external_attr = 0o644 << 16
                bundle.writestr(info, data, compress_type=zipfile.ZIP_DEFLATED)
        manifest.update(sources_zip=archive.relative_to(ROOT).as_posix(),
                        sources_zip_sha256=prior._sha256_file(archive))
    manifest_path.write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8", newline="\n")
    print(json.dumps(dict(status=manifest["status"], manifest_sha256=prior._sha256_file(manifest_path),
                          sources_zip_sha256=manifest.get("sources_zip_sha256"), summary=summary), indent=2))
    return 0 if passed else 1


if __name__ == "__main__":
    raise SystemExit(main())
