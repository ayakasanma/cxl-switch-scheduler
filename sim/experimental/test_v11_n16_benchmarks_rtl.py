"""Cocotb V11 N=16 benchmark RTL replay (B1/B2/B3) against independent Python models.

DUTs (N_SRC=16, DEPTH=16, FAI_W=5000000, DESC_W=105):
  - "Main", "RR10", "RR1" run on rtl/top/switch_top.sv (rtl/filelist_switch.f).
  - "CGOF (2:1, OF)" and "CGOF (2:1, RR)" run on rtl/experimental/cgof_unit_top.sv
    (HIGH_WEIGHT=2, ELIGIBLE_RR=0/1). Stage 2 ELIGIBLE_RR=1 elaborates L_TS_EN=0: no
    timestamp storage and no arrival counter, so head_ts must read 0 on every cycle.

Oracle: scripts/run_v11_n16_benchmarks_model.make_model (FaiMainSwitchModel, RrSwitchModel,
ExperimentalSwitchModel). Stimulus and metrics come from the shared WorkloadSession; every
fire, acceptance and head-presence observation fed back into the session is taken from RTL
pins, so all metrics are computed from RTL behavior.

Environment:
  CXL_V11_JOB           JSON {"id", "config_id", "policy", "seed", "capture_trace"}
  CXL_V11_RESULT_PATH   output JSON row for this single RTL run
  CXL_V11_EXPECTED_ROW  optional JSON reference record (fast path)
  CXL_V11_HOLDOUT_PATH  optional model-20seeds.json (fallback reference lookup)
"""
from __future__ import annotations

import json
import os
from pathlib import Path
import sys
import time

import cocotb
from cocotb.triggers import Timer

ROOT = (
    Path(os.environ["CXL_REPO_ROOT"])
    if "CXL_REPO_ROOT" in os.environ
    else Path(__file__).resolve().parents[2]
)
for _rel in ("scripts", "refc", "sim/performance", "sim/switch_top_fai", "sim/common"):
    _p = str(ROOT / _rel)
    if _p not in sys.path:
        sys.path.insert(0, _p)

from hier_util import hierarchy_paths  # noqa: E402
from run_v11_n16_benchmarks_model import (  # noqa: E402
    FIFO_DEPTH,
    N_SRC,
    RTL_POLICIES,
    SPECS_BY_ID,
    WorkloadSession,
    make_model,
)

DESC_W = 105
TS_W = 32
CRED_W = 2  # clog2(HIGH_WEIGHT + 1) for HIGH_WEIGHT = 2
CRED_MASK = (1 << CRED_W) - 1
CLASS_CODES = {"H": 0, "L": 1, "B_H": 2, "B_L": 3}
STAGE2_POLICY = "CGOF (2:1, RR)"
CGOF_POLICIES = ("CGOF (2:1, OF)", STAGE2_POLICY)
FORBIDDEN_STAGE2_PATHS = ("ts_mem_q", "gen_ts", "arrival_cnt_q", "gen_arrival_ts")


def _pack_classes(classes) -> int:
    """Pack per-source class names into the RTL 2-bit-per-source cls_q word."""
    return sum(CLASS_CODES[c] << (2 * h) for h, c in enumerate(classes))


def _pack_bits(bits) -> int:
    return sum(int(b) << h for h, b in enumerate(bits))


def _load_reference(job: dict) -> dict | None:
    """Return the matching model-20seeds.json record, or None if no reference is configured."""
    expected_env = os.environ.get("CXL_V11_EXPECTED_ROW")
    if expected_env:
        ref = json.loads(expected_env)
    else:
        holdout_env = os.environ.get("CXL_V11_HOLDOUT_PATH")
        if not holdout_env:
            return None
        payload = json.loads(Path(holdout_env).read_text(encoding="utf-8"))
        ref = next(
            (
                r
                for r in payload.get("records", [])
                if r["config_id"] == job["config_id"]
                and r["policy"] == job["policy"]
                and int(r["seed"]) == int(job["seed"])
            ),
            None,
        )
        assert ref is not None, (
            f"no holdout record for config_id={job['config_id']} policy={job['policy']} "
            f"seed={job['seed']}"
        )
    assert (ref["config_id"], ref["policy"], int(ref["seed"])) == (
        job["config_id"],
        job["policy"],
        int(job["seed"]),
    ), ("reference record does not match job", ref.get("config_id"), ref.get("policy"))
    return ref


@cocotb.test()
async def v11_n16_benchmark_rtl(dut):
    """Replay one V11 N=16 (config, policy, seed) job on RTL with cycle-exact model parity."""
    job = json.loads(os.environ["CXL_V11_JOB"])
    result_path = Path(os.environ["CXL_V11_RESULT_PATH"])
    job_id = str(job["id"])
    config_id = job["config_id"]
    policy = job["policy"]
    seed = int(job["seed"])
    capture_trace = bool(job.get("capture_trace", False))

    # ---- 1. job and DUT shape validation ----
    assert config_id in SPECS_BY_ID, f"unknown config_id {config_id!r}"
    assert policy in RTL_POLICIES, f"policy {policy!r} not in RTL_POLICIES"
    assert N_SRC == 16, f"V11 RTL runner expects N_SRC=16, got {N_SRC}"
    assert len(dut.i_in_valid) == N_SRC, ("i_in_valid width", len(dut.i_in_valid))
    assert len(dut.i_in_desc) == N_SRC * DESC_W, ("i_in_desc width", len(dut.i_in_desc))
    spec = SPECS_BY_ID[config_id]
    assert spec.n_src == N_SRC
    dut._log.info("V11 job %s: %s policy=%s seed=%d", job_id, config_id, policy, seed)

    # ---- 2./3. structural check and policy-state handle binding ----
    stage2 = policy == STAGE2_POLICY
    cls_handle = None
    credit_handle = None
    rr_handle = None
    if stage2:
        names = [p for p, _kind in hierarchy_paths(dut)]
        bad = [p for p in names if any(tok in p for tok in FORBIDDEN_STAGE2_PATHS)]
        assert bad == [], ("Stage 2 eligible RR must not elaborate arrival metadata", bad)
        assert len(dut.head_ts) == N_SRC * TS_W, ("head_ts width", len(dut.head_ts))
        rr_handle = dut.u_cgof_sched.gen_order_rr.rr_ptr_q
    if policy == "Main":
        cls_handle = dut.gen_policy_fai_main.u_fai_sched.cls_q
    elif policy in CGOF_POLICIES:
        cls_handle = dut.u_cgof_sched.cls_q
        credit_handle = dut.u_cgof_sched.credit_q

    model = make_model(policy, N_SRC, spec.n_heavy)
    expected_classes = ("L",) * spec.n_heavy + ("H",) * (N_SRC - spec.n_heavy)
    expected_cls_word = _pack_classes(expected_classes)
    head_ts_sig = dut.head_ts if stage2 else None

    pin_checks = 0
    stage2_zero_ts_checks = 0

    # ---- 4. two synchronous active-low reset edges ----
    for k in (-2, -1):
        dut.clk.value = 0
        dut.rst_n.value = 0
        dut.i_in_valid.value = 0
        dut.i_in_desc.value = 0
        dut.i_out_ready.value = 0
        await Timer(4, unit="ns")
        seen_ready = int(dut.o_in_ready.value)
        seen_valid = int(dut.o_out_valid.value)
        assert seen_ready == 0 and seen_valid == 0, (k, "reset suppression failed")
        oracle = model.view(out_ready=False, rst_n=False)
        assert seen_ready == _pack_bits(oracle.in_ready), (k, "reset model o_in_ready mismatch")
        assert seen_valid == int(oracle.out_valid), (k, "reset model o_out_valid mismatch")
        pin_checks += 3
        if stage2:
            assert int(head_ts_sig.value) == 0, (k, "head_ts must be 0 in reset")
            stage2_zero_ts_checks += 1
        await Timer(1, unit="ns")
        dut.clk.value = 1
        model.commit(
            out_ready=False, in_valid=[False] * N_SRC, in_desc=[0] * N_SRC, rst_n=False
        )
        await Timer(5, unit="ns")

    if stage2:
        assert int(rr_handle.value) == 0, "rr_ptr_q not reset to 0"
    if credit_handle is not None:
        assert int(credit_handle.value) == 0, "credit_q not reset to 0"
    if cls_handle is not None:
        assert int(cls_handle.value) == 0, "cls_q not reset to all-H"
        cls_handle.value = expected_cls_word
        model.cls = list(expected_classes)
        await Timer(1, unit="ns")
        assert int(cls_handle.value) == expected_cls_word, "cls_q deposit failed"

    # ---- 5. cycle-by-cycle execution ----
    session = WorkloadSession(spec, seed, capture_trace=capture_trace)
    queues = session.queues
    src_range = range(N_SRC)
    desc_shifts = [DESC_W * h for h in src_range]
    cred_shifts = [CRED_W * h for h in src_range]
    has_credits = credit_handle is not None
    cycle_limit_base = spec.horizon + 10_000

    held_cycles = 0
    input_hold_checks = 0
    blocked: dict[int, int] = {}
    prev_stalled: tuple[int, int] | None = None
    cached_cls_list: list[str] | None = None
    cached_cls_word = 0
    t0 = time.monotonic()

    while session.has_more_cycles():
        cyc = session.cycle
        ready, valid, descs, offers = session.prepare_cycle()

        dut.clk.value = 0
        dut.rst_n.value = 1
        dut.i_in_valid.value = _pack_bits(valid)
        dut.i_in_desc.value = sum(d << s for d, s in zip(descs, desc_shifts) if d)
        dut.i_out_ready.value = int(ready)
        await Timer(4, unit="ns")

        seen_ready = int(dut.o_in_ready.value)
        seen_valid = int(dut.o_out_valid.value)
        source = int(dut.o_out_source.value) if seen_valid else None
        out_desc = int(dut.o_out_desc.value) if seen_valid else None
        seen_held = int(dut.grant_held.value)

        # bit-exact pin parity against the independent model view
        oracle = model.view(out_ready=bool(ready), rst_n=True)
        if seen_ready != _pack_bits(oracle.in_ready):
            raise AssertionError((cyc, "model o_in_ready mismatch", seen_ready, oracle.in_ready))
        if seen_valid != int(oracle.out_valid):
            raise AssertionError((cyc, "model o_out_valid mismatch", seen_valid))
        if seen_valid and (source, out_desc) != (oracle.out_source, oracle.out_desc):
            raise AssertionError(
                (cyc, "model grant mismatch", (source, out_desc),
                 (oracle.out_source, oracle.out_desc))
            )
        if seen_held != int(oracle.held):
            raise AssertionError((cyc, "grant_held model mismatch", seen_held))
        pin_checks += 5 if seen_valid else 3

        # scoreboard invariants
        exp_ready = 0
        for h in src_range:
            if len(queues[h]) < FIFO_DEPTH:
                exp_ready |= 1 << h
        if seen_ready != exp_ready:
            raise AssertionError((cyc, "scoreboard o_in_ready mismatch", seen_ready, exp_ready))
        head_valid_pins = [bool(q) for q in queues]
        if seen_valid != int(any(head_valid_pins)):
            raise AssertionError((cyc, "work-conservation / bypass o_out_valid mismatch"))
        pin_checks += 2
        if seen_valid:
            if not (queues[source] and queues[source][0][1] == out_desc):
                raise AssertionError((cyc, "FIFO head descriptor mismatch", source))
            pin_checks += 1
        if prev_stalled is not None:
            if not (seen_valid and (source, out_desc) == prev_stalled and seen_held == 1):
                raise AssertionError((cyc, "stalled grant was not held unchanged", prev_stalled))
            held_cycles += 1
        elif seen_held != 0:
            raise AssertionError((cyc, "unexpected grant_held without previous stall"))
        pin_checks += 1
        for h, held_desc in blocked.items():
            if not (valid[h] and descs[h] == held_desc):
                raise AssertionError((cyc, "producer input hold violated", h))
            input_hold_checks += 1
        pin_checks += len(blocked)

        # policy state parity
        if cls_handle is not None:
            if model.cls != cached_cls_list:
                cached_cls_list = list(model.cls)
                cached_cls_word = _pack_classes(cached_cls_list)
            if int(cls_handle.value) != cached_cls_word:
                raise AssertionError(
                    (cyc, "cls_q != model classes", int(cls_handle.value), model.cls)
                )
            pin_checks += 1
        if has_credits:
            credit_word = int(credit_handle.value)
            rtl_credits = [(credit_word >> s) & CRED_MASK for s in cred_shifts]
            if rtl_credits != list(model.credits):
                raise AssertionError((cyc, "credit_q != model", rtl_credits, model.credits))
            pin_checks += 1
        if stage2:
            if int(rr_handle.value) != model.poll:
                raise AssertionError(
                    (cyc, "rr_ptr_q != model poll", int(rr_handle.value), model.poll)
                )
            if int(head_ts_sig.value) != 0:
                raise AssertionError((cyc, "head_ts must be 0 without arrival metadata"))
            stage2_zero_ts_checks += 1
            pin_checks += 2
        if head_valid_pins != list(oracle.head_valid):
            raise AssertionError((cyc, "head_valid mismatch", oracle.head_valid))
        pin_checks += 1

        blocked = {h: descs[h] for h in src_range if valid[h] and not ((seen_ready >> h) & 1)}
        prev_stalled = (source, out_desc) if (seen_valid and not ready) else None

        # rising edge
        await Timer(1, unit="ns")
        dut.clk.value = 1
        model.commit(out_ready=bool(ready), in_valid=valid, in_desc=descs, rst_n=True)
        await Timer(5, unit="ns")

        session.finish_cycle(
            ready=ready,
            offers=offers,
            fire=bool(seen_valid and ready),
            out_source=(source or 0),
            out_desc=(out_desc or 0),
            in_ready=[bool((seen_ready >> h) & 1) for h in src_range],
            head_valid=head_valid_pins,
        )
        if session.cycle >= cycle_limit_base + 4 * session.tag:
            raise AssertionError((session.cycle, "cycle budget exceeded (livelock?)"))

    wall_s = time.monotonic() - t0
    if cls_handle is not None:
        assert int(cls_handle.value) == _pack_classes(model.cls)

    # ---- 6. output and reference comparison ----
    metrics = session.metrics()
    rtl_row = {
        "id": job_id,
        "config_id": config_id,
        "benchmark": spec.benchmark,
        "policy": policy,
        "seed": seed,
        "cycles_executed": session.cycle,
        "evidence_kind": "RTL_SIM",
        "pin_checks": pin_checks,
        "held_cycles": held_cycles,
        "input_hold_checks": input_hold_checks,
        "stage2_zero_ts_checks": stage2_zero_ts_checks,
        "wall_s": round(wall_s, 4),
        "cycles_per_sec": round(session.cycle / wall_s, 2) if wall_s > 0 else None,
        **metrics,
    }
    if capture_trace:
        rtl_row["trace"] = session.trace_events

    ref = _load_reference(job)
    if ref is not None:
        for key in (*metrics.keys(), "cycles_executed"):
            assert key in ref, f"reference record lacks metric {key!r}"
            assert rtl_row[key] == ref[key], (
                f"holdout mismatch on {key}: rtl={rtl_row[key]!r} != ref={ref[key]!r}"
            )
        rtl_row["holdout_parity"] = "BIT_EXACT"
    else:
        rtl_row["holdout_parity"] = "NOT_CHECKED"

    result_path.parent.mkdir(parents=True, exist_ok=True)
    result_path.write_text(json.dumps(rtl_row, indent=2) + "\n", encoding="utf-8", newline="\n")
    dut._log.info(
        "V11 job %s PASS: %d cycles, %d pin checks, parity %s",
        job_id, session.cycle, pin_checks, rtl_row["holdout_parity"],
    )
