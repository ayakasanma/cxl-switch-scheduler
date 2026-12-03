"""Measure B1_CTRL with continued Bulk contention directly on unified switch_top."""
from __future__ import annotations

import json
import os
from pathlib import Path

import cocotb
from cocotb.triggers import Timer

from run_v12_b1_ctrl_drain_model import DrainSession, pack_bits


CLASS_PATHS = {
    "Main": "gen_policy_fai_main",
    "CGOF (2:1, RR)": "gen_policy_cgof_stage2",
    "CGOF (2:1, OF)": "gen_policy_cgof_ts",
}
DESC_WIDTH = 105


@cocotb.test()
async def b1_ctrl_drain(dut):
    heavy, policy, seed = json.loads(os.environ["CXL_DRAIN_CASE"])
    session = DrainSession(heavy, seed)
    assert len(dut.i_in_valid) == session.n_src == 16
    assert len(dut.i_in_desc) == session.n_src * DESC_WIDTH

    cls = None
    if policy in CLASS_PATHS:
        branch = getattr(dut, CLASS_PATHS[policy])
        cls = (branch.u_fai_sched if policy == "Main" else branch.u_cgof_sched).cls_q
    cls_word = sum((name == "L") << (2 * index) for index, name in enumerate(session.initial_classes))
    clk, rst = dut.clk, dut.rst_n
    in_valid, in_desc, out_ready = dut.i_in_valid, dut.i_in_desc, dut.i_out_ready
    in_ready, out_valid, out_source, out_desc = dut.o_in_ready, dut.o_out_valid, dut.o_out_source, dut.o_out_desc
    head_valid, grant_held = dut.head_valid, dut.grant_held
    timestamps = dut.head_ts if policy == "CGOF (2:1, RR)" else None

    rst.value = 0
    in_valid.value = 0
    in_desc.value = 0
    out_ready.value = 0
    for _ in range(2):
        clk.value = 0
        await Timer(5, unit="ns")
        assert not int(in_ready.value) and not int(out_valid.value)
        clk.value = 1
        await Timer(5, unit="ns")
    if cls is not None:
        assert int(cls.value) == 0
        cls.value = cls_word
        await Timer(1, unit="ns")
        assert int(cls.value) == cls_word

    rst.value = 1
    out_ready.value = 1
    shifts = [DESC_WIDTH * index for index in range(session.n_src)]
    while session.has_more_cycles():
        ready, valid, descs, _offers = session.prepare_cycle()
        assert ready
        valid_bits = pack_bits(valid)
        clk.value = 0
        in_valid.value = valid_bits
        in_desc.value = sum(desc << shift for desc, shift in zip(descs, shifts) if desc)
        await Timer(5, unit="ns")
        ready_bits = int(in_ready.value)
        head_bits = int(head_valid.value)
        firing = bool(int(out_valid.value))
        assert not int(grant_held.value), ("unexpected hold with ready sink", session.cycle)
        if cls is not None:
            assert int(cls.value) == cls_word, ("fixed class changed", session.cycle)
        if timestamps is not None:
            assert not int(timestamps.value), ("CGOF RR arrival metadata", session.cycle)
        source = int(out_source.value) if firing else session.n_src
        desc = int(out_desc.value) if firing else 0
        clk.value = 1
        await Timer(5, unit="ns")
        session.observe(valid_bits, ready_bits, head_bits, source, desc)

    row = session.result(policy)
    Path(os.environ["CXL_DRAIN_RESULT"]).write_text(
        json.dumps(row, indent=2) + "\n", encoding="utf-8", newline="\n"
    )
    dut._log.info("PASS H=%d %s seed=%d: %d completed bursts, %d drain cycles",
                  heavy, policy, seed, row["completed_bursts"], row["extra_drain_cycles"])
