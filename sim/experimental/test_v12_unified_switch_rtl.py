"""Cycle-exact model and RTL-to-RTL checks for unified CGOF and CGRR with timestamps."""
from __future__ import annotations

import json
import os
from pathlib import Path
import random

import cocotb
from cocotb.clock import Clock
from cocotb.triggers import FallingEdge, ReadOnly, RisingEdge, Timer

from cxl_model.experimental import ExperimentalSwitchModel
from hier_util import hierarchy_paths


N = int(os.environ["CXL_UNIFIED_N_SRC"])
POLICY = int(os.environ["CXL_UNIFIED_POLICY"])
W = int(os.environ["CXL_UNIFIED_FAI_W"])
CYCLES = int(os.environ["CXL_UNIFIED_CYCLES"])
SEED = int(os.environ["CXL_UNIFIED_SEED"])
DEPTH = 16
DESC_W = 105
TS_W = 32
CLASS_CODE = {"H": 0, "L": 1, "B_H": 2, "B_L": 3}


def pack(values, width):
    return sum(int(value) << (source * width) for source, value in enumerate(values))


def check_structure(dut, *, timestamps, oldest):
    names = [name for name, _ in hierarchy_paths(dut)]
    counts = {
        suffix: sum(name.endswith(f".{suffix}") for name in names)
        for suffix in ("desc_mem_q", "ts_mem_q", "arrival_cnt_q", "u_fcfs_sel", "rr_ptr_q")
    }
    assert counts == dict(desc_mem_q=N, ts_mem_q=N if timestamps else 0,
                          arrival_cnt_q=int(timestamps), u_fcfs_sel=int(oldest),
                          rr_ptr_q=int(not oldest)), counts
    if timestamps:
        assert len(dut.gen_arrival_ts.arrival_cnt_q.value) == TS_W
    assert len(dut.grant_ctx.value) == N + 1
    return counts


@cocotb.test()
async def test_cgof_model_and_rtl_parity(top):
    oldest = POLICY == 5
    dut = top.u_dut
    baseline = top.gen_oldest.u_ref if oldest else top.gen_eligible_rr.u_ref
    sched = next(obj for obj in dut if obj._name.startswith("gen_policy_cgof")).u_cgof_sched
    model = ExperimentalSwitchModel(
        N, "CGOF(2:1)", window=W, high_weight=2,
        ordering="oldest-first" if oldest else "eligible-round-robin",
    )
    rng = random.Random(SEED)
    count = dict(cycles=0, fires=0, valid=0, stalls=0, held=0, full=0, closes=0,
                 head_ts=0, resets=0)
    top.clk.value = 0
    top.rst_n.value = 0
    top.i_in_valid.value = 0
    top.i_in_desc.value = 0
    top.i_out_ready.value = 0
    cocotb.start_soon(Clock(top.clk, 10, unit="ns").start())
    await RisingEdge(top.clk)
    model.commit(rst_n=False)
    await Timer(1, unit="ns")

    structure = check_structure(dut, timestamps=True, oldest=oldest)
    reference_structure = check_structure(baseline, timestamps=oldest, oldest=oldest)

    def check_state():
        index, accepted, serviced = model.window_state()
        assert int(sched.idx_q.value) == index
        assert int(sched.b_q.value) == pack(accepted, W.bit_length())
        assert int(sched.s_q.value) == serviced
        assert int(sched.cls_q.value) == pack((CLASS_CODE[c] for c in model.classes()), 2)
        assert int(sched.credit_q.value) == pack(model.credits, 2)
        assert int(dut.gen_arrival_ts.arrival_cnt_q.value) == model.counter()
        if not oldest:
            assert int(sched.gen_order_rr.rr_ptr_q.value) == model.poll

    async def cycle(offers, ready, reset=False):
        descriptors = [offers.get(source, 0) for source in range(N)]
        valid = [source in offers for source in range(N)]
        top.i_in_valid.value = pack(valid, 1)
        top.i_in_desc.value = pack(descriptors, DESC_W)
        top.i_out_ready.value = ready
        top.rst_n.value = not reset
        await FallingEdge(top.clk)
        await ReadOnly()
        assert top.o_dut.value == top.o_ref.value, f"RTL pin mismatch at cycle {count['cycles']}"
        view = model.view(ready, not reset)
        assert int(dut.o_in_ready.value) == pack(view.in_ready, 1)
        assert int(dut.o_out_valid.value) == view.out_valid
        assert int(dut.grant_held.value) == int(baseline.grant_held.value)
        assert int(dut.grant_ctx.value) == int(baseline.grant_ctx.value)
        if view.out_valid:
            assert int(dut.o_out_source.value) == view.out_source
            assert int(dut.o_out_desc.value) == view.out_desc
            assert int(dut.grant_held.value) == view.held
            ctx = int(dut.grant_ctx.value)
            credits = tuple(1 + ((ctx >> (source + 1)) & 1) for source in range(N))
            assert (credits if ctx & 1 else tuple(model.credits)) == model.choice().credits
        if oldest:
            assert int(dut.head_ts.value) == int(baseline.head_ts.value)
        else:
            assert int(baseline.head_ts.value) == 0
        for source in range(N):
            if view.head_valid[source]:
                mask = (1 << TS_W) - 1
                assert (int(dut.head_ts.value) >> (source * TS_W)) & mask == view.head_ts[source]
                count["head_ts"] += 1
        check_state()
        count["cycles"] += 1
        count["valid"] += int(view.out_valid)
        count["stalls"] += int(view.out_valid and not ready)
        count["held"] += int(view.held)
        count["full"] += sum(not flag for flag in view.in_ready) if not reset else 0
        count["closes"] += int(not reset and model.window_state()[0] == W - 1)
        count["resets"] += int(reset)
        await RisingEdge(top.clk)
        edge = model.commit(ready, valid, descriptors, not reset)
        count["fires"] += int(edge.fired is not None)
        await Timer(1, unit="ns")
        check_state()
        return view

    await cycle({source: (1 << DESC_W) - 1 for source in range(N)}, True, reset=True)
    for source in (0, 2, 1):
        await cycle({source: rng.getrandbits(DESC_W)}, False)
    order = [(await cycle({}, True)).out_source for _ in range(3)]
    assert order == ([0, 2, 1] if oldest else [0, 1, 2])

    pending = {}
    for step in range(CYCLES):
        if step == CYCLES // 2:
            await cycle(pending, True, reset=True)
            pending.clear()
            continue
        phase = (step // max(200, CYCLES // 10)) % 5
        for source in range(N):
            probability = (1.2 / N, 0.95 if source == 0 else 0.05,
                           0.7 if step % 120 < 40 else 0, 0.03, 1)[phase]
            if source not in pending and rng.random() < probability:
                pending[source] = rng.getrandbits(DESC_W)
        view = await cycle(pending, step % 97 < 81 and rng.random() < 0.9)
        pending = {source: desc for source, desc in pending.items() if not view.in_ready[source]}
    for _ in range(N * (DEPTH + 1)):
        if not pending and not any(model.occupancy(source) for source in range(N)):
            break
        view = await cycle(pending, True)
        pending = {source: desc for source, desc in pending.items() if not view.in_ready[source]}
    assert not pending and all(model.occupancy(source) == 0 for source in range(N))
    assert count["fires"] > CYCLES // 4 and count["stalls"] > 50
    assert count["head_ts"] > 0 and count["full"] > 0 and count["held"] > 0
    assert W != 64 or count["closes"] > 10
    Path(os.environ["CXL_UNIFIED_RESULT_PATH"]).write_text(
        json.dumps({"result": "PASS", "policy": POLICY, "seed": SEED, "order": order,
                    "counts": count, "structure": structure, "reference_structure": reference_structure,
                    "reference": "cgof_unit_top" if oldest else "switch_top POLICY=4"}, indent=2) + "\n",
        encoding="utf-8", newline="\n",
    )
