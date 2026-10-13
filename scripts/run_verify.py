#!/usr/bin/env python3
"""Fail-fast lint / pytest / cocotb runner for the controlled CXL scheduler milestones.

Invoke through scripts/run_verify.sh (WSL, after ``source scripts/wsl_env.sh``).

Every step is a real tool invocation whose exit code AND result file are checked:

* lint    : ``verilator --lint-only -Wall -Wpedantic -Werror-IMPLICIT``. No ``-Wno-*`` of any
            kind; a non-zero exit or any ``%Warning``/``%Error`` line in the log is a FAIL.
* pytest  : JUnit XML must exist, tests > 0, failures == errors == skipped == 0, exit code 0.
* cocotb  : Verilator build + run. Results XML must exist, tests > 0 (and equal to the declared
            ``expect_tests`` when given), failures == errors == skipped == 0, every process exit
            code 0, and the seed recorded in the XML must equal the requested seed.
* elab_reject : NEGATIVE elaboration check, a separate step kind. The same strict lint command is
            run on a configuration that must NOT elaborate (an unimplemented policy of
            switch_top). The step is satisfied only by a non-zero exit AND exactly one USERFATAL
            with the declared intentional message AND no diagnostic other than the declared
            consequences of the absent logic. Its status is XREJECT ("expected rejection - not a
            simulation pass"); it never has a test count and adds nothing to the test totals.

A missing or empty XML is a FAIL. The runner stops at the first failing step (remaining steps are
recorded as NOT_RUN) unless ``--keep-going`` is given; either way a failure gives exit status 1.

Simulation-build warning policy: the cocotb build uses exactly the lint strictness
(``-Wall -Wpedantic -Werror-IMPLICIT``, warnings fatal) plus the flags cocotb needs
(``--vpi --public-flat-rw``). SIM_BUILD_RELAXATIONS below is the single place where a relaxation
for the simulation build may be declared; it is empty, i.e. nothing is relaxed.

Evidence: artifacts/implementation/<milestone>/<run-id>/ (never deleted by this script).
Build directories: ${CXL_BUILD_ROOT:-$HOME/.cache/cxl-scheduler/build}/<milestone>/<run-id>/<job>.
Git is used read-only (rev-parse / status).
"""

from __future__ import annotations

import argparse
import concurrent.futures
import glob
import json
import os
import re
import shlex
import shutil
import subprocess
import sys
import threading
import time
import xml.etree.ElementTree as ET
from pathlib import Path
from typing import Dict, List, Optional

FROZEN_SPEC_COMMIT = "1af80967bbc2fb83224f4725c4fb450889e69c62"

LINT_FLAGS = ["--lint-only", "-Wall", "-Wpedantic", "-Werror-IMPLICIT"]
SIM_STRICT_FLAGS = ["-Wall", "-Wpedantic", "-Werror-IMPLICIT"]
# Verilator warnings relaxed for the SIMULATION build only, as (flag, reason). Lint is never
# relaxed. Keep this empty unless a relaxation is unavoidable, and report every entry.
SIM_BUILD_RELAXATIONS: List[tuple] = []
SIM_TIMESCALE = "1ns/1ps"
STEP_TIMEOUT_S = 3600

# --------------------------------------------------------------------------------------------
# Declarative milestone table.
#
# Later serial milestones append entries here. Each implemented entry has:
#   lint   : list of {name, top, filelist, params}
#   elab_reject : list of {name, top, filelist, params, expect_message, allowed_undriven,
#                          allowed_unused}  (negative elaboration checks, see the file header)
#   pytest : list of {name, target, min_tests}
#   cocotb : list of {name, top, filelist, params, default_params, test_dir, test_module, seeds,
#                     env, expect_tests, elab_checks}
# ``params`` become -G<NAME>=<value> and are exported to cocotb tests as CXL_PARAM_<NAME>.
# ``default_params`` are NOT passed to Verilator (the RTL default applies); they are only exported
# as CXL_PARAM_<NAME> so the test can verify on the DUT that the default has the expected value.
# ``seeds`` expands to one independent job (own build directory) per seed.
# ``elab_checks`` are source-of-truth checks on the Verilated model of that exact parameter set:
#   {glob, pattern, expect: "present"|"absent", why}.
# An entry with "implemented": False (or a name missing from the table) makes the runner exit
# non-zero; it can never pass silently. Integrated milestones are expected to add one cocotb entry
# per policy and N (4/8/16) and a separate long random-regression milestone entry.
# --------------------------------------------------------------------------------------------

# Only TS_EN is overridden with -G. DEPTH/DESC_W/TS_W stay at their RTL defaults, which come from
# cxl_sched_pkg: overriding them on the command line leaves the package constants L_FIFO_DEPTH,
# L_DESC_W and L_TS_W unreferenced and strict lint then (correctly) reports UNUSEDPARAM. The
# baseline values are still exported to the tests, which verify them on the DUT pins.
_FIFO_PARAMS_TS0 = {"TS_EN": 0}
_FIFO_PARAMS_TS1 = {"TS_EN": 1}
_FIFO_DEFAULTS = {"DEPTH": 16, "DESC_W": 105, "TS_W": 32}
_M1_SEEDS = [509, 510, 511, 512, 513]
_GENERATED = "Vtop*.h"

# ----- M2 ---------------------------------------------------------------------------------------
# Fixture (sim-only, real cxl_desc_fifo x N + real cxl_out_hold): one configuration per N. CTX_W
# and TS_EN are fixture parameters with literal defaults, so overriding them is lint-clean. N=16
# uses CTX_W=1, the width switch_top currently instantiates; N=8 also enables arrival metadata.
_M2_SEEDS = [509, 510, 511, 512, 513]
_FIXTURE_CONFIGS = [
    {"N_SRC": 4, "CTX_W": 4, "TS_EN": 0},
    {"N_SRC": 8, "CTX_W": 6, "TS_EN": 1},
    {"N_SRC": 16, "CTX_W": 1, "TS_EN": 0},
]
_FIXTURE_DEFAULTS = {"DEPTH": 16, "DESC_W": 105, "TS_W": 32}
_FIXTURE_FILELIST = "sim/cxl_common_ctrl/filelist_fixture.f"
_FIXTURE_EXPECT_TESTS = 15
# Standalone hold controller (top = cxl_out_hold, test-driven heads). DESC_W stays at its
# package default (see the UNUSEDPARAM note above) and is exported to the test for a pin check.
_HOLD_CONFIGS = [
    {"N_SRC": 4, "CTX_W": 5},
    {"N_SRC": 8, "CTX_W": 1},
    {"N_SRC": 16, "CTX_W": 3},
]
_HOLD_DEFAULTS = {"DESC_W": 105}
_HOLD_EXPECT_TESTS = 7
_POLICY_NAMES = ["POLICY_FCFS", "POLICY_RR", "POLICY_FAI_MAIN", "POLICY_FAI_ALG2"]
# Pins of the absent policy slot of switch_top: the only signals that may be reported undriven /
# unused while every policy branch is an intentional $fatal.
_SLOT_UNDRIVEN = ["cand_valid", "cand_source", "cand_ctx", "arrival_ts"]
_SLOT_UNUSED = ["head_ts", "fifo_count", "push", "grant_ctx", "grant_held", "fire"]


def _hold_lint(params: dict) -> dict:
    return {
        "name": f"cxl_out_hold_n{params['N_SRC']}_ctx{params['CTX_W']}",
        "top": "cxl_out_hold",
        "filelist": "rtl/filelist_common.f",
        "params": params,
    }


def _fixture_lint(params: dict) -> dict:
    return {
        "name": f"cxl_common_ctrl_fixture_n{params['N_SRC']}",
        "top": "cxl_common_ctrl_fixture",
        "filelist": _FIXTURE_FILELIST,
        "params": params,
    }


def _switch_reject(n_src: int, policy: int, policy_name: str) -> dict:
    return {
        "name": f"switch_top_n{n_src}_policy{policy}",
        "top": "switch_top",
        "filelist": "rtl/filelist_switch.f",
        "params": {"N_SRC": n_src, "POLICY": policy},
        "expect_message": f"switch_top: policy {policy_name} (POLICY={policy}) is not implemented",
        "allowed_undriven": _SLOT_UNDRIVEN,
        "allowed_unused": _SLOT_UNUSED,
    }


def _fixture_cocotb(params: dict) -> dict:
    ts_en = bool(params["TS_EN"])
    return {
        "name": f"cxl_common_ctrl_n{params['N_SRC']}",
        "top": "cxl_common_ctrl_fixture",
        "filelist": _FIXTURE_FILELIST,
        "params": params,
        "default_params": _FIXTURE_DEFAULTS,
        "test_dir": "sim/cxl_common_ctrl",
        "test_module": "test_cxl_common_ctrl",
        "seeds": _M2_SEEDS,
        "env": {},
        "expect_tests": _FIXTURE_EXPECT_TESTS,
        "elab_checks": [
            {
                "glob": _GENERATED,
                "pattern": r"held_source_q",
                "expect": "present",
                "why": "control: the real cxl_out_hold state is in the Verilated model",
            },
            {
                "glob": _GENERATED,
                "pattern": r"desc_mem_q",
                "expect": "present",
                "why": "control: the real cxl_desc_fifo storage is in the Verilated model",
            },
            {
                "glob": _GENERATED,
                "pattern": r"ts_mem_q",
                "expect": "present" if ts_en else "absent",
                "why": "arrival-metadata storage exists exactly when TS_EN=1 (spec 6)",
            },
        ],
    }


def _hold_cocotb(params: dict) -> dict:
    return {
        "name": f"cxl_out_hold_n{params['N_SRC']}_ctx{params['CTX_W']}",
        "top": "cxl_out_hold",
        "filelist": "rtl/filelist_common.f",
        "params": params,
        "default_params": _HOLD_DEFAULTS,
        "test_dir": "sim/cxl_out_hold",
        "test_module": "test_cxl_out_hold",
        "seeds": _M2_SEEDS,
        "env": {},
        "expect_tests": _HOLD_EXPECT_TESTS,
        "elab_checks": [
            {
                "glob": _GENERATED,
                "pattern": r"held_source_q",
                "expect": "present",
                "why": "control: the held-grant registers are in the Verilated model",
            },
        ],
    }


# Status of a satisfied negative elaboration check. It is neither PASS nor a test.
XREJECT = "XREJECT"
XREJECT_LABEL = "expected rejection — not a simulation pass"
_DIAG_RE = re.compile(r"^%(Warning|Error)(?:-([A-Z0-9_]+))?: (.*)$")

MILESTONES: Dict[str, dict] = {
    "M1": {
        "description": "Descriptor package + common per-source FIFO (cxl_desc_fifo), TS_EN=0/1",
        "implemented": True,
        "lint": [
            {
                "name": "cxl_desc_fifo_ts0",
                "top": "cxl_desc_fifo",
                "filelist": "rtl/filelist_common.f",
                "params": _FIFO_PARAMS_TS0,
            },
            {
                "name": "cxl_desc_fifo_ts1",
                "top": "cxl_desc_fifo",
                "filelist": "rtl/filelist_common.f",
                "params": _FIFO_PARAMS_TS1,
            },
        ],
        "pytest": [
            {"name": "refc_models", "target": "refc/tests", "min_tests": 1},
        ],
        "cocotb": [
            {
                "name": "cxl_desc_fifo_ts0",
                "top": "cxl_desc_fifo",
                "filelist": "rtl/filelist_common.f",
                "params": _FIFO_PARAMS_TS0,
                "default_params": _FIFO_DEFAULTS,
                "test_dir": "sim/cxl_desc_fifo",
                "test_module": "test_cxl_desc_fifo",
                "seeds": _M1_SEEDS,
                "env": {},
                "expect_tests": 9,
                "elab_checks": [
                    {
                        "glob": _GENERATED,
                        "pattern": r"ts_mem_q",
                        "expect": "absent",
                        "why": "TS_EN=0 must elaborate no timestamp memory (spec 6, RR)",
                    },
                    {
                        "glob": _GENERATED,
                        "pattern": r"desc_mem_q",
                        "expect": "present",
                        "why": "control: descriptor storage is visible in the same files",
                    },
                ],
            },
            {
                "name": "cxl_desc_fifo_ts1",
                "top": "cxl_desc_fifo",
                "filelist": "rtl/filelist_common.f",
                "params": _FIFO_PARAMS_TS1,
                "default_params": _FIFO_DEFAULTS,
                "test_dir": "sim/cxl_desc_fifo",
                "test_module": "test_cxl_desc_fifo",
                "seeds": _M1_SEEDS,
                "env": {},
                "expect_tests": 9,
                "elab_checks": [
                    {
                        "glob": _GENERATED,
                        "pattern": r"ts_mem_q",
                        "expect": "present",
                        "why": "control: with TS_EN=1 the timestamp memory is visible, so its "
                        "absence for TS_EN=0 is a meaningful observation",
                    },
                ],
            },
        ],
    },
    "M2": {
        "description": "Common output hold controller + common FIFO integration (sim-only "
        "candidate-injection fixture); switch_top policies rejected at elaboration",
        "implemented": True,
        "lint": [_hold_lint(c) for c in _HOLD_CONFIGS] + [_fixture_lint(c) for c in _FIXTURE_CONFIGS],
        "elab_reject": [
            _switch_reject(n, policy, pname)
            for n in (4, 8, 16)
            for policy, pname in enumerate(_POLICY_NAMES)
        ],
        "pytest": [
            {"name": "refc_models", "target": "refc/tests", "min_tests": 1},
        ],
        "cocotb": [_fixture_cocotb(c) for c in _FIXTURE_CONFIGS]
        + [_hold_cocotb(c) for c in _HOLD_CONFIGS],
    },
    "M3": {"description": "FCFS policy + independent Python model", "implemented": False},
    "M4": {"description": "RR policy + independent Python model", "implemented": False},
}


# --------------------------------------------------------------------------------------------
# Helpers
# --------------------------------------------------------------------------------------------


def parse_seeds(text: str) -> List[int]:
    """'509..513', '509,511' or a mix like '1,5..7'."""
    seeds: List[int] = []
    for part in text.split(","):
        part = part.strip()
        if not part:
            raise ValueError(f"empty seed element in {text!r}")
        if ".." in part:
            lo_s, hi_s = part.split("..", 1)
            lo, hi = int(lo_s), int(hi_s)
            if hi < lo:
                raise ValueError(f"descending seed range {part!r}")
            seeds.extend(range(lo, hi + 1))
        else:
            seeds.append(int(part))
    if len(set(seeds)) != len(seeds):
        raise ValueError(f"duplicate seeds in {text!r}")
    if any(s < 0 for s in seeds):
        raise ValueError("seeds must be non-negative")
    return seeds


def junit_counts(xml_path: Path) -> dict:
    """Count test cases in a JUnit XML by element, cross-checked against suite attributes.

    Raises ValueError for a missing, empty or unparsable file.
    """
    if not xml_path.is_file():
        raise ValueError(f"results XML missing: {xml_path}")
    if xml_path.stat().st_size == 0:
        raise ValueError(f"results XML empty: {xml_path}")
    try:
        root = ET.parse(xml_path).getroot()
    except ET.ParseError as exc:
        raise ValueError(f"results XML unparsable: {xml_path}: {exc}") from exc

    counts = {"tests": 0, "failures": 0, "errors": 0, "skipped": 0}
    for case in root.iter("testcase"):
        counts["tests"] += 1
        kinds = {child.tag for child in case}
        counts["failures"] += int("failure" in kinds)
        counts["errors"] += int("error" in kinds)
        counts["skipped"] += int("skipped" in kinds)

    # If a suite declares totals they must not report more problems than the elements show.
    attr = {"tests": 0, "failures": 0, "errors": 0, "skipped": 0}
    declared = False
    for suite in root.iter("testsuite"):
        for key in attr:
            if suite.get(key) is not None:
                declared = True
                attr[key] += int(suite.get(key))
    if declared:
        for key in ("failures", "errors", "skipped"):
            counts[key] = max(counts[key], attr[key])
        if attr["tests"] != counts["tests"]:
            raise ValueError(
                f"results XML inconsistent: suite declares {attr['tests']} tests, "
                f"{counts['tests']} testcase elements found: {xml_path}"
            )

    seed = None
    for prop in root.iter("property"):
        if prop.get("name") == "random_seed":
            seed = prop.get("value")
    counts["xml_random_seed"] = seed
    return counts


def judge_counts(counts: dict, expect_tests: Optional[int] = None, min_tests: int = 1) -> List[str]:
    """Return the list of reasons the counts are not a clean pass (empty list = clean)."""
    problems = []
    if counts["tests"] <= 0:
        problems.append("no test cases in results XML")
    if counts["tests"] < min_tests:
        problems.append(f"only {counts['tests']} tests, at least {min_tests} required")
    if expect_tests is not None and counts["tests"] != expect_tests:
        problems.append(f"{counts['tests']} tests in results XML, exactly {expect_tests} declared")
    for key in ("failures", "errors", "skipped"):
        if counts[key] != 0:
            problems.append(f"{key}={counts[key]} (must be 0)")
    return problems


class Run:
    def __init__(self, args, repo_root: Path) -> None:
        # Nothing below may fail on user input: argument errors are rejected in main() before a
        # run directory is created.
        self.args = args
        self.repo = repo_root
        self.milestone = args.milestone
        self.entry = MILESTONES[self.milestone]
        self.run_id = time.strftime("%Y%m%dT%H%M%SZ", time.gmtime()) + f"_{os.getpid()}"
        self.milestone_dir = self.repo / "artifacts" / "implementation" / self.milestone
        self.out = self.milestone_dir / self.run_id
        self.out.mkdir(parents=True, exist_ok=False)
        (self.out / "logs").mkdir()
        (self.out / "junit").mkdir()
        build_root = Path(
            os.environ.get("CXL_BUILD_ROOT") or "~/.cache/cxl-scheduler/build"
        ).expanduser()
        self.build_root = build_root / self.milestone / self.run_id
        self.steps: List[dict] = []
        self.lock = threading.Lock()
        self.abort = threading.Event()
        self.t0 = time.time()
        self.seeds_override = args.seed_list

    # ----- evidence -----------------------------------------------------------------------------

    def rel(self, path: Path) -> str:
        try:
            return str(path.relative_to(self.out))
        except ValueError:
            return str(path)

    def record_command(self, step: str, cmd: List[str], cwd: Path, env_extra: Optional[dict]) -> None:
        with self.lock, open(self.out / "commands.txt", "a", encoding="utf-8") as f:
            f.write(f"# step: {step}\n# cwd: {cwd}\n")
            for key in sorted(env_extra or {}):
                f.write(f"# env: {key}={shlex.quote(str(env_extra[key]))}\n")
            f.write(shlex.join(cmd) + "\n\n")

    def exec(self, step: str, cmd: List[str], cwd: Path, log: Path, env_extra: Optional[dict] = None) -> int:
        """Run one command in the foreground, appending stdout+stderr to the step log."""
        self.record_command(step, cmd, cwd, env_extra)
        env = dict(os.environ)
        env.update({k: str(v) for k, v in (env_extra or {}).items()})
        with open(log, "ab") as f:
            f.write(f"\n===== $ {shlex.join(cmd)}\n===== cwd: {cwd}\n".encode())
            f.flush()
            try:
                proc = subprocess.run(
                    cmd, cwd=cwd, env=env, stdout=f, stderr=subprocess.STDOUT, timeout=STEP_TIMEOUT_S
                )
                code = proc.returncode
            except subprocess.TimeoutExpired:
                code = 124
                f.write(f"\n===== TIMEOUT after {STEP_TIMEOUT_S}s\n".encode())
            except OSError as exc:
                code = 127
                f.write(f"\n===== could not execute: {exc}\n".encode())
            f.write(f"\n===== exit code: {code}\n".encode())
        return code

    def capture(self, cmd: List[str]) -> str:
        try:
            proc = subprocess.run(
                cmd, cwd=self.repo, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, timeout=120
            )
            return f"$ {shlex.join(cmd)}\n{proc.stdout.rstrip()}\n(exit {proc.returncode})\n"
        except (OSError, subprocess.TimeoutExpired) as exc:
            return f"$ {shlex.join(cmd)}\nFAILED TO RUN: {exc}\n"

    def write_versions(self) -> None:
        py = sys.executable
        chunks = [
            f"run_id: {self.run_id}\nfrozen_spec_commit: {FROZEN_SPEC_COMMIT}\n",
            self.capture(["verilator", "--version"]),
            self.capture([py, "--version"]),
            self.capture([py, "-c", "import cocotb; print('cocotb', cocotb.__version__)"]),
            self.capture([py, "-c", "import pytest; print('pytest', pytest.__version__)"]),
            self.capture(["make", "--version"]),
            self.capture([os.environ.get("CXX", "g++"), "--version"]),
            self.capture(["uname", "-srm"]),
            self.capture(["git", "rev-parse", "HEAD"]),
            self.capture(["git", "status", "--short"]),
        ]
        (self.out / "versions.txt").write_text("\n".join(chunks), encoding="utf-8")

    def write_config(self, plan: dict) -> None:
        config = {
            "milestone": self.milestone,
            "description": self.entry["description"],
            "run_id": self.run_id,
            "argv": sys.argv[1:],
            "scope": "lint-only" if self.args.lint_only else "full",
            "keep_going": self.args.keep_going,
            "jobs": self.args.jobs,
            "seeds_override": self.seeds_override,
            "lint_flags": LINT_FLAGS,
            "sim_strict_flags": SIM_STRICT_FLAGS,
            "sim_build_relaxations": [list(r) for r in SIM_BUILD_RELAXATIONS],
            "sim_timescale": SIM_TIMESCALE,
            "waves": False,
            "build_root": str(self.build_root),
            "frozen_spec_commit": FROZEN_SPEC_COMMIT,
            "plan": plan,
        }
        (self.out / "config.json").write_text(json.dumps(config, indent=2) + "\n", encoding="utf-8")

    def add_step(self, step: dict) -> None:
        with self.lock:
            self.steps.append(step)
            status = step["status"]
            detail = ""
            if "tests" in step:
                detail = (
                    f" tests={step['tests']} failures={step['failures']} "
                    f"errors={step['errors']} skipped={step['skipped']}"
                )
            if step.get("reason"):
                detail += f" [{step['reason']}]"
            print(f"[{status:7s}] {step['name']}{detail}", flush=True)
            if status == "FAIL":
                print(f"          log: {self.out / step['log']}", flush=True)
                if not self.args.keep_going:
                    self.abort.set()
            self.write_summary(final=False)

    def write_summary(self, final: bool) -> str:
        statuses = [s["status"] for s in self.steps]
        if "FAIL" in statuses:
            overall = "FAIL"
        elif not final:
            overall = "RUNNING"
        elif "NOT_RUN" in statuses or not statuses:
            overall = "FAIL"
        else:
            overall = "PASS"
        full_scope = not self.args.lint_only and self.seeds_override is None
        summary = {
            "milestone": self.milestone,
            "run_id": self.run_id,
            "overall": overall,
            "scope": "lint-only" if self.args.lint_only else "full",
            # Only a full-scope run with the table's own seeds is milestone acceptance evidence.
            "milestone_acceptance_scope": full_scope,
            "wall_time_s": round(time.time() - self.t0, 3),
            "counts": {
                "steps": len(statuses),
                "pass": statuses.count("PASS"),
                # Negative elaboration checks: expected rejections, never simulation passes and
                # never part of the test totals below.
                "expected_rejection": statuses.count(XREJECT),
                "fail": statuses.count("FAIL"),
                "not_run": statuses.count("NOT_RUN"),
                "tests": sum(s.get("tests", 0) for s in self.steps),
                "failures": sum(s.get("failures", 0) for s in self.steps),
                "errors": sum(s.get("errors", 0) for s in self.steps),
                "skipped": sum(s.get("skipped", 0) for s in self.steps),
            },
            "sim_build_relaxations": [list(r) for r in SIM_BUILD_RELAXATIONS],
            "status_legend": {XREJECT: XREJECT_LABEL},
            "steps": sorted(self.steps, key=lambda s: s["order"]),
        }
        tmp = self.out / "summary.json.tmp"
        tmp.write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")
        tmp.replace(self.out / "summary.json")
        return overall

    # ----- steps --------------------------------------------------------------------------------

    @staticmethod
    def gflags(params: dict) -> List[str]:
        return [f"-G{name}={value}" for name, value in params.items()]

    def not_run(self, order: int, kind: str, name: str, why: str) -> None:
        self.add_step({"order": order, "kind": kind, "name": name, "status": "NOT_RUN", "reason": why})

    def lint_step(self, order: int, cfg: dict) -> None:
        name = f"lint:{cfg['name']}"
        log = self.out / "logs" / f"lint_{cfg['name']}.log"
        cmd = (
            ["verilator"]
            + LINT_FLAGS
            + ["--top-module", cfg["top"]]
            + self.gflags(cfg["params"])
            + ["-f", cfg["filelist"]]
        )
        t = time.time()
        code = self.exec(name, cmd, self.repo, log)
        text = log.read_text(encoding="utf-8", errors="replace")
        diagnostics = [ln for ln in text.splitlines() if re.match(r"^%(Warning|Error)", ln)]
        problems = []
        if code != 0:
            problems.append(f"exit code {code}")
        if diagnostics:
            problems.append(f"{len(diagnostics)} Verilator diagnostic line(s)")
        self.add_step(
            {
                "order": order,
                "kind": "lint",
                "name": name,
                "status": "FAIL" if problems else "PASS",
                "reason": "; ".join(problems),
                "exit_codes": {"verilator": code},
                "diagnostics": len(diagnostics),
                "params": cfg["params"],
                "top": cfg["top"],
                "filelist": cfg["filelist"],
                "log": self.rel(log),
                "wall_time_s": round(time.time() - t, 3),
            }
        )

    def elab_reject_step(self, order: int, cfg: dict) -> None:
        """Negative elaboration check: the strict lint command must be rejected for the declared
        intentional reason and for nothing else. Never a test, never a simulation pass."""
        name = f"elab_reject:{cfg['name']}"
        log = self.out / "logs" / f"elab_reject_{cfg['name']}.log"
        cmd = (
            ["verilator"]
            + LINT_FLAGS
            + ["--top-module", cfg["top"]]
            + self.gflags(cfg["params"])
            + ["-f", cfg["filelist"]]
        )
        t = time.time()
        code = self.exec(name, cmd, self.repo, log)
        text = log.read_text(encoding="utf-8", errors="replace")
        loc = r"\S+:\d+:\d+: "
        fatal_re = re.compile("^" + loc + re.escape(cfg["expect_message"]) + "$")
        undriven_re = re.compile("^" + loc + r"Signal is not driven: '(\w+)'$")
        unused_re = re.compile("^" + loc + r"Signal is not used: '(\w+)'$")
        exit_re = re.compile(r"^Exiting due to (\d+) warning\(s\)$")
        fatal_hits = 0
        coded = 0
        exit_counts: List[int] = []
        undriven: List[str] = []
        unused: List[str] = []
        unexpected: List[str] = []
        for line in text.splitlines():
            m = _DIAG_RE.match(line)
            if not m:
                continue
            severity, diag_code, body = m.groups()
            if diag_code is not None:
                coded += 1
            if severity == "Warning" and diag_code == "USERFATAL" and fatal_re.match(body):
                fatal_hits += 1
            elif severity == "Warning" and diag_code == "UNDRIVEN" and undriven_re.match(body):
                sig = undriven_re.match(body).group(1)
                undriven.append(sig)
                if sig not in cfg["allowed_undriven"]:
                    unexpected.append(line)
            elif severity == "Warning" and diag_code == "UNUSEDSIGNAL" and unused_re.match(body):
                sig = unused_re.match(body).group(1)
                unused.append(sig)
                if sig not in cfg["allowed_unused"]:
                    unexpected.append(line)
            elif severity == "Error" and diag_code is None and exit_re.match(body):
                exit_counts.append(int(exit_re.match(body).group(1)))
            else:
                unexpected.append(line)
        problems = []
        if code == 0:
            problems.append("elaboration was NOT rejected (exit code 0)")
        if fatal_hits != 1:
            problems.append(f"intentional USERFATAL message found {fatal_hits} time(s), exactly 1 required")
        if unexpected:
            problems.append(f"{len(unexpected)} diagnostic(s) outside the declared rejection: {unexpected[0]}")
        if exit_counts != [coded]:
            problems.append(f"exit line(s) {exit_counts} do not account for the {coded} diagnostics seen")
        self.add_step(
            {
                "order": order,
                "kind": "elab_reject",
                "name": name,
                "status": "FAIL" if problems else XREJECT,
                "label": XREJECT_LABEL,
                "reason": "; ".join(problems),
                "exit_codes": {"verilator": code},
                "expect_message": cfg["expect_message"],
                "userfatal_hits": fatal_hits,
                "undriven_policy_slot_pins": sorted(undriven),
                "unused_policy_slot_pins": sorted(unused),
                "unexpected_diagnostics": unexpected,
                "params": cfg["params"],
                "top": cfg["top"],
                "filelist": cfg["filelist"],
                "log": self.rel(log),
                "wall_time_s": round(time.time() - t, 3),
            }
        )

    def pytest_step(self, order: int, cfg: dict) -> None:
        name = f"pytest:{cfg['name']}"
        log = self.out / "logs" / f"pytest_{cfg['name']}.log"
        xml = self.out / "junit" / f"pytest_{cfg['name']}.xml"
        cmd = [
            sys.executable,
            "-m",
            "pytest",
            cfg["target"],
            "-v",
            "-p",
            "no:cacheprovider",
            "-o",
            "junit_family=xunit2",
            f"--junitxml={xml}",
        ]
        t = time.time()
        code = self.exec(name, cmd, self.repo, log, {"PYTHONDONTWRITEBYTECODE": "1"})
        step = {
            "order": order,
            "kind": "pytest",
            "name": name,
            "exit_codes": {"pytest": code},
            "target": cfg["target"],
            "log": self.rel(log),
            "junit": self.rel(xml),
        }
        problems = [] if code == 0 else [f"exit code {code}"]
        try:
            counts = junit_counts(xml)
            counts.pop("xml_random_seed")
            step.update(counts)
            problems += judge_counts(counts, min_tests=cfg.get("min_tests", 1))
        except ValueError as exc:
            problems.append(str(exc))
        step["status"] = "FAIL" if problems else "PASS"
        step["reason"] = "; ".join(problems)
        step["wall_time_s"] = round(time.time() - t, 3)
        self.add_step(step)

    def cocotb_env(self, cfg: dict, seed: int, xml: Path) -> dict:
        import cocotb_tools.config as cocotb_config
        import find_libpython

        libpython = find_libpython.find_libpython()
        if libpython is None:
            raise RuntimeError("libpython not found for the active interpreter")
        test_dir = self.repo / cfg["test_dir"]
        pythonpath = [str(test_dir), str(self.repo / "sim" / "common")] + [p for p in sys.path if p]
        env = {
            "COCOTB_TOPLEVEL": cfg["top"],
            "COCOTB_TEST_MODULES": cfg["test_module"],
            "TOPLEVEL_LANG": "verilog",
            "COCOTB_RANDOM_SEED": str(seed),
            "COCOTB_RESULTS_FILE": str(xml),
            "COCOTB_TRUST_INERTIAL_WRITES": "1",
            "PYGPI_PYTHON_BIN": sys.executable,
            "GPI_USERS": f"{libpython};{cocotb_config.pygpi_entry_point()}",
            "PYTHONPATH": os.pathsep.join(pythonpath),
            "PYTHONDONTWRITEBYTECODE": "1",
            "CXL_REPO_ROOT": str(self.repo),
            "CXL_MILESTONE": self.milestone,
        }
        overlap = set(cfg["params"]) & set(cfg.get("default_params", {}))
        if overlap:
            raise RuntimeError(f"{cfg['name']}: {sorted(overlap)} in both params and default_params")
        for key, value in {**cfg.get("default_params", {}), **cfg["params"]}.items():
            env[f"CXL_PARAM_{key}"] = str(value)
        env.update({k: str(v) for k, v in cfg.get("env", {}).items()})
        return env

    def cocotb_job(self, order: int, cfg: dict, seed: int) -> None:
        job = f"{cfg['name']}_seed{seed}"
        name = f"cocotb:{job}"
        if self.abort.is_set():
            self.not_run(order, "cocotb", name, "skipped by fail-fast after an earlier failure")
            return
        import cocotb_tools.config as cocotb_config

        log = self.out / "logs" / f"cocotb_{job}.log"
        xml_final = self.out / "junit" / f"cocotb_{job}.xml"
        build = self.build_root / job
        run_dir = build / "run"
        run_dir.mkdir(parents=True, exist_ok=False)
        xml_local = run_dir / "results.xml"
        libs = cocotb_config.libs_dir
        verilator_cpp = cocotb_config.share_dir / "lib" / "verilator" / "verilator.cpp"
        step = {
            "order": order,
            "kind": "cocotb",
            "name": name,
            "top": cfg["top"],
            "filelist": cfg["filelist"],
            "params": cfg["params"],
            "default_params": cfg.get("default_params", {}),
            "test_module": f"{cfg['test_dir']}/{cfg['test_module']}.py",
            "seed": seed,
            "build_dir": str(build),
            "log": self.rel(log),
            "junit": self.rel(xml_final),
            "exit_codes": {},
        }
        t = time.time()
        problems: List[str] = []

        verilate = (
            [
                "verilator",
                "-cc",
                "--exe",
                "-Mdir",
                str(build),
                "--top-module",
                cfg["top"],
                "--vpi",
                "--public-flat-rw",
                "--prefix",
                "Vtop",
                "-o",
                cfg["top"],
                "-LDFLAGS",
                f"-Wl,-rpath,{libs} -L{libs} -lcocotbvpi_verilator",
                "--timescale",
                SIM_TIMESCALE,
            ]
            + SIM_STRICT_FLAGS
            + [flag for flag, _reason in SIM_BUILD_RELAXATIONS]
            + self.gflags(cfg["params"])
            + [str(verilator_cpp), "-f", cfg["filelist"]]
        )
        code = self.exec(name, verilate, self.repo, log)
        step["exit_codes"]["verilate"] = code
        if code != 0:
            problems.append(f"verilate exit code {code}")

        if not problems:
            make = ["make", "-j", str(self.args.make_jobs), "-C", str(build), "-f", "Vtop.mk", "VM_TRACE=0"]
            code = self.exec(name, make, self.repo, log)
            step["exit_codes"]["make"] = code
            if code != 0:
                problems.append(f"make exit code {code}")

        if not problems:
            step["elab_checks"] = []
            for chk in cfg.get("elab_checks", []):
                files = sorted(glob.glob(str(build / chk["glob"])))
                hits = []
                for path in files:
                    text = Path(path).read_text(encoding="utf-8", errors="replace")
                    if re.search(chk["pattern"], text):
                        hits.append(Path(path).name)
                if not files:
                    ok = False
                    note = "no generated files matched the glob"
                else:
                    ok = bool(hits) if chk["expect"] == "present" else not hits
                    note = f"{len(files)} files scanned, {len(hits)} with a match"
                step["elab_checks"].append({**chk, "ok": ok, "note": note, "hits": hits})
                with open(log, "ab") as f:
                    f.write(
                        f"\n===== elab_check /{chk['pattern']}/ in {chk['glob']} expect "
                        f"{chk['expect']}: {'OK' if ok else 'FAIL'} ({note})\n".encode()
                    )
                if not ok:
                    problems.append(f"elab check /{chk['pattern']}/ expected {chk['expect']}: {note}")

        if not problems:
            env = self.cocotb_env(cfg, seed, xml_local)
            code = self.exec(name, [str(build / cfg["top"])], run_dir, log, env)
            step["exit_codes"]["simulation"] = code
            if code != 0:
                problems.append(f"simulation exit code {code}")
            if xml_local.is_file():
                shutil.copyfile(xml_local, xml_final)
            try:
                counts = junit_counts(xml_final)
                xml_seed = counts.pop("xml_random_seed")
                step.update(counts)
                step["xml_random_seed"] = xml_seed
                problems += judge_counts(counts, expect_tests=cfg.get("expect_tests"))
                if xml_seed is None:
                    problems.append("results XML does not record random_seed")
                elif str(xml_seed) != str(seed):
                    problems.append(f"results XML random_seed={xml_seed}, requested {seed}")
            except ValueError as exc:
                problems.append(str(exc))

        step["status"] = "FAIL" if problems else "PASS"
        step["reason"] = "; ".join(problems)
        step["wall_time_s"] = round(time.time() - t, 3)
        self.add_step(step)

    # ----- orchestration ------------------------------------------------------------------------

    def plan(self) -> dict:
        cocotb_jobs = []
        if not self.args.lint_only:
            for cfg in self.entry.get("cocotb", []):
                seeds = self.seeds_override if self.seeds_override is not None else cfg["seeds"]
                if not seeds:
                    raise SystemExit(f"run_verify: cocotb entry {cfg['name']} has no seeds")
                cocotb_jobs += [(cfg, seed) for seed in seeds]
        return {
            "lint": self.entry.get("lint", []),
            "elab_reject": self.entry.get("elab_reject", []),
            "pytest": [] if self.args.lint_only else self.entry.get("pytest", []),
            "cocotb": cocotb_jobs,
        }

    def execute(self) -> int:
        plan = self.plan()
        self.write_versions()
        self.write_config(
            {
                "lint": plan["lint"],
                "elab_reject": plan["elab_reject"],
                "pytest": plan["pytest"],
                "cocotb": [{**cfg, "seeds": None, "seed": seed} for cfg, seed in plan["cocotb"]],
            }
        )
        (self.milestone_dir / "latest.txt").write_text(self.run_id + "\n", encoding="utf-8")
        print(f"run_verify: milestone {self.milestone} run-id {self.run_id}", flush=True)
        print(f"run_verify: evidence {self.out}", flush=True)
        if not plan["lint"]:
            raise SystemExit(f"run_verify: milestone {self.milestone} declares no lint configuration")

        order = 0
        skip = "skipped by fail-fast after an earlier failure"
        for cfg in plan["lint"]:
            order += 1
            if self.abort.is_set():
                self.not_run(order, "lint", f"lint:{cfg['name']}", skip)
            else:
                self.lint_step(order, cfg)
        for cfg in plan["elab_reject"]:
            order += 1
            if self.abort.is_set():
                self.not_run(order, "elab_reject", f"elab_reject:{cfg['name']}", skip)
            else:
                self.elab_reject_step(order, cfg)
        for cfg in plan["pytest"]:
            order += 1
            if self.abort.is_set():
                self.not_run(order, "pytest", f"pytest:{cfg['name']}", skip)
            else:
                self.pytest_step(order, cfg)

        if plan["cocotb"]:
            workers = max(1, min(self.args.jobs, len(plan["cocotb"])))
            with concurrent.futures.ThreadPoolExecutor(max_workers=workers) as pool:
                futures = []
                for cfg, seed in plan["cocotb"]:
                    order += 1
                    futures.append((pool.submit(self.cocotb_job, order, cfg, seed), order, cfg, seed))
                for fut, job_order, cfg, seed in futures:
                    try:
                        fut.result()
                    except Exception as exc:  # runner defect: never a silent pass
                        self.add_step(
                            {
                                "order": job_order,
                                "kind": "cocotb",
                                "name": f"cocotb:{cfg['name']}_seed{seed}",
                                "status": "FAIL",
                                "reason": f"runner exception: {exc!r}",
                                "log": f"logs/cocotb_{cfg['name']}_seed{seed}.log",
                                "seed": seed,
                            }
                        )

        overall = self.write_summary(final=True)
        self.print_table(overall)
        return 0 if overall == "PASS" else 1

    def print_table(self, overall: str) -> None:
        print("")
        print(f"{'step':44s} {'status':8s} {'tests':>5s} {'fail':>5s} {'err':>5s} {'skip':>5s}")
        for s in sorted(self.steps, key=lambda s: s["order"]):
            cols = [str(s.get(k, "-")) for k in ("tests", "failures", "errors", "skipped")]
            print(f"{s['name']:44s} {s['status']:8s} {cols[0]:>5s} {cols[1]:>5s} {cols[2]:>5s} {cols[3]:>5s}")
        rejected = sum(1 for s in self.steps if s["status"] == XREJECT)
        if rejected:
            print(
                f"\n{XREJECT} = {XREJECT_LABEL}: {rejected} negative elaboration check(s), "
                "0 tests, not counted in any test total."
            )
        scope = " (lint-only scope: NOT milestone acceptance)" if self.args.lint_only else ""
        if self.seeds_override is not None:
            scope += " (seed override: NOT the milestone seed set)"
        print(f"\nrun_verify: {self.milestone} {overall}{scope}  [{time.time() - self.t0:.1f}s]")
        print(f"run_verify: summary {self.out / 'summary.json'}", flush=True)


def main(argv: Optional[List[str]] = None) -> int:
    parser = argparse.ArgumentParser(
        prog="run_verify.sh", description="Fail-fast lint/pytest/cocotb runner (see file header)."
    )
    parser.add_argument("milestone", nargs="?", help="milestone name, e.g. M1")
    parser.add_argument("--seeds", help="override cocotb seeds: a..b or comma list")
    parser.add_argument("--lint-only", action="store_true", help="run only the lint configurations")
    parser.add_argument("--keep-going", action="store_true", help="run every step even after a failure")
    parser.add_argument(
        "-j",
        "--jobs",
        type=int,
        default=min(8, os.cpu_count() or 1),
        help="parallel cocotb jobs, each in its own build directory (default: min(8, cores))",
    )
    parser.add_argument("--make-jobs", type=int, default=2, help="make -j inside each cocotb build")
    parser.add_argument("--list", action="store_true", help="list the milestone table and exit")
    parser.add_argument("--repo-root", default=str(Path(__file__).resolve().parents[1]))
    args = parser.parse_args(argv)

    if args.list:
        for name, entry in MILESTONES.items():
            state = "implemented" if entry.get("implemented") else "NOT IMPLEMENTED"
            print(f"{name}: {state} - {entry['description']}")
        return 0
    if not args.milestone:
        parser.print_usage(sys.stderr)
        print("run_verify: a milestone is required", file=sys.stderr)
        return 2
    if args.milestone not in MILESTONES:
        print(
            f"run_verify: milestone {args.milestone!r} is not defined "
            f"(known: {', '.join(MILESTONES)}). Nothing was run; this is not a pass.",
            file=sys.stderr,
        )
        return 2
    if not MILESTONES[args.milestone].get("implemented"):
        print(
            f"run_verify: milestone {args.milestone} "
            f"({MILESTONES[args.milestone]['description']}) is declared but not implemented in the "
            "runner table. Nothing was run; this is not a pass.",
            file=sys.stderr,
        )
        return 2
    if args.jobs < 1 or args.make_jobs < 1:
        print("run_verify: -j/--make-jobs must be >= 1", file=sys.stderr)
        return 2
    try:
        args.seed_list = parse_seeds(args.seeds) if args.seeds else None
    except ValueError as exc:
        print(f"run_verify: bad --seeds value: {exc}", file=sys.stderr)
        return 2
    return Run(args, Path(args.repo_root).resolve()).execute()


if __name__ == "__main__":
    sys.exit(main())
