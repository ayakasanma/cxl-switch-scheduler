"""Cocotb V11.1 validation replay (B1_CTRL / B3_ACCT) on RTL against independent Python models.

DUTs (N_SRC=16, DEPTH=16, FAI_W=5000000, DESC_W=105):
  top "switch_top"    (rtl/filelist_switch.f)
      "Main"            POLICY=2, gen_policy_fai_main.u_fai_sched.cls_q
      "RR10" / "RR1"    POLICY=1, RR_QUANTUM=10 / 1, gen_policy_rr.u_rr_sched.ptr_q
      "CGOF (2:1, RR)"  POLICY=4, unified Stage 2 CGOF gen_policy_cgof_stage2.u_cgof_sched
                        (cls_q, credit_q, gen_order_rr.rr_ptr_q; L_TS_EN=0, head_ts == 0)
  top "cgof_unit_top" (rtl/experimental/filelist_cgof_unit.f), HIGH_WEIGHT=2
      "CGOF (2:1, OF)"  ELIGIBLE_RR=0, u_cgof_sched.{cls_q, credit_q}
      "CGOF (2:1, RR)"  ELIGIBLE_RR=1, u_cgof_sched.{cls_q, credit_q, gen_order_rr.rr_ptr_q}
                        (cross-check of the unified switch_top Stage 2 branch)

Oracle: scripts/run_v11_n16_benchmarks_model.make_model / scripts/run_v11_1_validation_model
make_ctrl_model (FaiMainSwitchModel, RrSwitchModel, ExperimentalSwitchModel). Stimulus and
metrics come from the shared CtrlSession (B1_CTRL) or B3AcctSession (B3_ACCT); every fire,
acceptance, head-presence and (for traces) credit / pointer observation fed back into the session
is taken from RTL pins or RTL registers, so all metrics are computed from RTL behavior.

Environment:
  CXL_VAL_JOB           JSON {"id", "suite": "B1_CTRL" | "B3_ACCT", "config_id", "policy", "seed",
                        "capture_trace", "top": "switch_top" | "cgof_unit_top"}
  CXL_VAL_RESULT_PATH   output JSON row for this single RTL run
  CXL_VAL_EXPECTED_ROW  optional JSON holdout record from b1-ctrl-model.json / b3-acct-model.json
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
import run_v11_n16_benchmarks_model as v11m  # noqa: E402
from run_v11_1_validation_model import (  # noqa: E402
    CTRL_SPECS_BY_ID,
    B3AcctSession,
    CtrlSession,
    make_ctrl_model,
)

N_SRC = v11m.N_SRC
FIFO_DEPTH = v11m.FIFO_DEPTH
RTL_POLICIES = v11m.RTL_POLICIES
DESC_W = 105
TS_W = 32
CRED_W = 2  # clog2(HIGH_WEIGHT + 1) for HIGH_WEIGHT = 2
CRED_MASK = (1 << CRED_W) - 1
CLASS_CODES = {"H": 0, "L": 1, "B_H": 2, "B_L": 3}
STAGE2_POLICY = "CGOF (2:1, RR)"
OF_POLICY = "CGOF (2:1, OF)"
SUITES = ("B1_CTRL", "B3_ACCT")
TOPS = ("switch_top", "cgof_unit_top")
# Policies each top can run (CGOF (2:1, RR) on both: unified Stage 2 and the standalone cross-check)
TOP_POLICIES = {
    "switch_top": ("Main", "RR10", "RR1", STAGE2_POLICY),
    "cgof_unit_top": (OF_POLICY, STAGE2_POLICY),
}
FORBIDDEN_STAGE2_PATHS = ("ts_mem_q", "gen_ts", "arrival_cnt_q", "gen_arrival_ts", "u_fcfs_sel",
                          "u_rr_sched", "u_fai_sched")


def _pack_classes(classes) -> int:
    """Pack per-source class names into the RTL 2-bit-per-source cls_q word."""
    return sum(CLASS_CODES[c] << (2 * h) for h, c in enumerate(classes))


def _pack_bits(bits) -> int:
    return sum(int(b) << h for h, b in enumerate(bits))


def _load_reference(job: dict) -> dict | None:
    """Return the CXL_VAL_EXPECTED_ROW holdout record (validated against the job), or None."""
    expected_env = os.environ.get("CXL_VAL_EXPECTED_ROW")
    if not expected_env:
        return None
    ref = json.loads(expected_env)
    got = (ref["config_id"], ref["policy"], int(ref["seed"]))
    want = (job["config_id"], job["policy"], int(job["seed"]))
    assert got == want, ("reference record does not match job", got, want)
    return ref


@cocotb.test()
async def v11_1_validation_rtl(dut):
    """Replay one V11.1 (suite, config, policy, seed) job on RTL with cycle-exact model parity."""
    job = json.loads(os.environ["CXL_VAL_JOB"])
    result_path = Path(os.environ["CXL_VAL_RESULT_PATH"])
    job_id = str(job["id"])
    suite = job["suite"]
    config_id = job["config_id"]
    policy = job["policy"]
    seed = int(job["seed"])
    capture_trace = bool(job.get("capture_trace", False))
    top = job.get("top", "cgof_unit_top" if policy == OF_POLICY else "switch_top")

    # ---- 1. job and DUT shape validation ----
    assert suite in SUITES, f"unknown suite {suite!r}"
    assert top in TOPS, f"unknown top {top!r}"
    assert policy in RTL_POLICIES, f"policy {policy!r} not in RTL_POLICIES"
    assert policy in TOP_POLICIES[top], f"policy {policy!r} does not run on {top}"
    assert N_SRC == 16, f"V11.1 RTL runner expects N_SRC=16, got {N_SRC}"
    assert len(dut.i_in_valid) == N_SRC, ("i_in_valid width", len(dut.i_in_valid))
    assert len(dut.i_in_desc) == N_SRC * DESC_W, ("i_in_desc width", len(dut.i_in_desc))
    if suite == "B1_CTRL":
        assert config_id in CTRL_SPECS_BY_ID, f"unknown B1_CTRL config_id {config_id!r}"
        spec = CTRL_SPECS_BY_ID[config_id]
        sess = CtrlSession(spec, seed, capture_trace=capture_trace)
        classes = tuple(sess.initial_classes)
        model = make_ctrl_model(policy, spec.n_src, spec.n_heavy, classes)
        queues = sess.queues
    else:
        assert config_id in v11m.SPECS_BY_ID, f"unknown B3_ACCT config_id {config_id!r}"
        spec = v11m.SPECS_BY_ID[config_id]
        assert spec.benchmark == "B3", f"{config_id} is not a B3 configuration"
        sess = B3AcctSession(spec, seed)
        classes = ("L",) * spec.n_heavy + ("H",) * (N_SRC - spec.n_heavy)
        model = v11m.make_model(policy, spec.n_src, spec.n_heavy, window=v11m.FAI_WINDOW)
        queues = sess.inner.queues
    assert spec.n_src == N_SRC
    dut._log.info("V11.1 job %s: %s %s policy=%s seed=%d top=%s", job_id, suite, config_id,
                  policy, seed, top)

    # ---- 2. structural check and policy-state handle binding ----
    stage2 = policy == STAGE2_POLICY
    cls_handle = None
    credit_handle = None
    rr_handle = None
    head_ts_sig = None
    if stage2:
        names = [p for p, _kind in hierarchy_paths(dut)]
        bad = [p for p in names if any(tok in p for tok in FORBIDDEN_STAGE2_PATHS)]
        assert bad == [], ("Stage 2 eligible RR must not elaborate arrival metadata", bad)
        assert len(dut.head_ts) == N_SRC * TS_W, ("head_ts width", len(dut.head_ts))
        sched = (dut.gen_policy_cgof_stage2.u_cgof_sched if top == "switch_top"
                 else dut.u_cgof_sched)
        cls_handle = sched.cls_q
        credit_handle = sched.credit_q
        rr_handle = sched.gen_order_rr.rr_ptr_q
        head_ts_sig = dut.head_ts
    elif policy == "Main":
        cls_handle = dut.gen_policy_fai_main.u_fai_sched.cls_q
    elif policy in ("RR1", "RR10"):
        rr_handle = dut.gen_policy_rr.u_rr_sched.ptr_q
    else:  # CGOF (2:1, OF) on cgof_unit_top: no pointer (model.poll stays 0)
        cls_handle = dut.u_cgof_sched.cls_q
        credit_handle = dut.u_cgof_sched.credit_q

    pin_checks = 0
    stage2_zero_ts_checks = 0

    # ---- 3. two synchronous active-low reset edges, then class deposit ----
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
        model.commit(out_ready=False, in_valid=[False] * N_SRC, in_desc=[0] * N_SRC, rst_n=False)
        await Timer(5, unit="ns")

    if rr_handle is not None:
        assert int(rr_handle.value) == 0, "RR pointer not reset to 0"
    if credit_handle is not None:
        assert int(credit_handle.value) == 0, "credit_q not reset to 0"
    cls_word = _pack_classes(classes)
    if cls_handle is not None:
        assert int(cls_handle.value) == 0, "cls_q not reset to all-H"
        cls_handle.value = cls_word
        model.cls = list(classes)
        await Timer(1, unit="ns")
        assert int(cls_handle.value) == cls_word, "cls_q deposit failed"
    elif hasattr(model, "cls"):
        model.cls = list(classes)

    # ---- 4. cycle-by-cycle execution ----
    is_b1 = suite == "B1_CTRL"
    src_range = range(N_SRC)
    desc_shifts = [DESC_W * h for h in src_range]
    cred_shifts = [CRED_W * h for h in src_range]
    has_credits = credit_handle is not None
    has_rr = rr_handle is not None
    has_cls = cls_handle is not None
    of_pointer = policy == OF_POLICY  # model.poll is constant 0 for oldest-first
    trace_credits = is_b1 and capture_trace and has_credits
    trace_rr = is_b1 and capture_trace and (has_rr or of_pointer)
    cycle_limit_base = spec.horizon + 10_000

    held_cycles = 0
    input_hold_checks = 0
    fixed_class_checks = 0
    blocked: dict[int, int] = {}
    prev_stalled: tuple[int, int] | None = None
    cached_cls_list: list[str] | None = None
    cached_cls_word = 0
    t0 = time.monotonic()

    while sess.has_more_cycles():
        cyc = sess.cycle if is_b1 else sess.inner.cycle
        ready, valid, descs, offers = sess.prepare_cycle()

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
            raise AssertionError((cyc, "model grant mismatch", (source, out_desc),
                                  (oracle.out_source, oracle.out_desc)))
        if seen_held != int(oracle.held):
            raise AssertionError((cyc, "grant_held model mismatch", seen_held))
        pin_checks += 5 if seen_valid else 3

        # scoreboard invariants (full before pop, no bypass / bubble, FIFO order, held grant)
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

        # policy state parity (pre-edge)
        if has_cls:
            rtl_cls = int(cls_handle.value)
            if model.cls != cached_cls_list:
                cached_cls_list = list(model.cls)
                cached_cls_word = _pack_classes(cached_cls_list)
            if rtl_cls != cached_cls_word:
                raise AssertionError((cyc, "cls_q != model classes", rtl_cls, model.cls))
            if is_b1:
                # B1_CTRL fixed-class invariant: no closing edge inside the 16,384-cycle horizon
                if rtl_cls != cls_word:
                    raise AssertionError((cyc, "B1_CTRL cls_q changed", rtl_cls, cls_word))
                fixed_class_checks += 1
            pin_checks += 1
        credits_before = None
        if has_credits:
            credit_word = int(credit_handle.value)
            rtl_credits = [(credit_word >> s) & CRED_MASK for s in cred_shifts]
            if rtl_credits != list(model.credits):
                raise AssertionError((cyc, "credit_q != model", rtl_credits, model.credits))
            if trace_credits:
                credits_before = rtl_credits
            pin_checks += 1
        rr_before = None
        if has_rr:
            rtl_ptr = int(rr_handle.value)
            if rtl_ptr != model.poll:
                raise AssertionError((cyc, "RR pointer != model poll", rtl_ptr, model.poll))
            if trace_rr:
                rr_before = rtl_ptr
            pin_checks += 1
        elif trace_rr:
            assert model.poll == 0, (cyc, "oldest-first model poll must stay 0")
            rr_before = 0
        if stage2:
            if int(head_ts_sig.value) != 0:
                raise AssertionError((cyc, "head_ts must be 0 without arrival metadata"))
            stage2_zero_ts_checks += 1
            pin_checks += 1
        if head_valid_pins != list(oracle.head_valid):
            raise AssertionError((cyc, "head_valid mismatch", oracle.head_valid))
        pin_checks += 1

        blocked = {h: descs[h] for h in src_range if valid[h] and not ((seen_ready >> h) & 1)}
        prev_stalled = (source, out_desc) if (seen_valid and not ready) else None

        # rising edge; post-edge credits are read 1 ns after it (trace capture only)
        await Timer(1, unit="ns")
        dut.clk.value = 1
        model.commit(out_ready=bool(ready), in_valid=valid, in_desc=descs, rst_n=True)
        credits_after = None
        if trace_credits:
            await Timer(1, unit="ns")
            credit_word = int(credit_handle.value)
            credits_after = [(credit_word >> s) & CRED_MASK for s in cred_shifts]
            if credits_after != list(model.credits):
                raise AssertionError((cyc, "post-edge credit_q != model", credits_after,
                                      model.credits))
            await Timer(4, unit="ns")
        else:
            await Timer(5, unit="ns")

        fire = bool(seen_valid and ready)
        in_ready = [bool((seen_ready >> h) & 1) for h in src_range]
        if is_b1:
            sess.finish_cycle(
                fire=fire,
                out_source=(source or 0),
                out_desc=(out_desc or 0),
                in_ready=in_ready,
                head_valid=head_valid_pins,
                credits_before=credits_before,
                credits_after=credits_after,
                rr_ptr_before=rr_before,
            )
        else:
            sess.finish_cycle(
                ready=ready,
                offers=offers,
                fire=fire,
                out_source=(source or 0),
                out_desc=(out_desc or 0),
                in_ready=in_ready,
                head_valid=head_valid_pins,
            )
            if sess.inner.cycle >= cycle_limit_base + 4 * sess.inner.tag:
                raise AssertionError((sess.inner.cycle, "cycle budget exceeded (livelock?)"))

    wall_s = time.monotonic() - t0
    if has_cls:
        assert int(cls_handle.value) == _pack_classes(model.cls)
    cycles = sess.cycle if is_b1 else sess.inner.cycle

    # ---- 5. metrics, trace, reference comparison and output ----
    metrics = sess.metrics()
    rtl_row = {
        "id": job_id,
        "suite": suite,
        "config_id": config_id,
        "policy": policy,
        "seed": seed,
        "top": top,
        "cycles_executed": cycles,
        "evidence_kind": "RTL_SIM",
        "pin_checks": pin_checks,
        "held_cycles": held_cycles,
        "input_hold_checks": input_hold_checks,
        "fixed_class_checks": fixed_class_checks,
        "stage2_zero_ts_checks": stage2_zero_ts_checks,
        "wall_s": round(wall_s, 4),
        "cycles_per_sec": round(cycles / wall_s, 2) if wall_s > 0 else None,
        **metrics,
    }
    if is_b1:
        rtl_row["n_heavy"] = spec.n_heavy
    else:
        rtl_row["total_heavy_p"] = spec.total_heavy_p
    if capture_trace and is_b1:
        rtl_row["trace"] = sess.trace_events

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
    dut._log.info("V11.1 job %s PASS: %d cycles, %d pin checks, parity %s",
                  job_id, cycles, pin_checks, rtl_row["holdout_parity"])
