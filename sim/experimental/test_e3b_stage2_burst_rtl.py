"""Cocotb E3b Stage 2 E2 independent-burst RTL replay of CGOF(2:1) eligible round-robin.

DUT: rtl/experimental/cgof_unit_top.sv with N_SRC=4, DEPTH=16, FAI_W=5000000, HIGH_WEIGHT=2,
ELIGIBLE_RR=1 (L_TS_EN=0: no timestamp storage, no arrival counter).
Oracle: run_v9_model_controls.new_e2_model("CGOF_1_2_2_2_RR") (independent Python model).

The traffic, ready schedule and metric bookkeeping replay run_v9_model_controls.run_e2_job for
arm "independent_bursts" cycle for cycle; every fire, acceptance and gap observation is taken
from the RTL pins, so every E2 metric is computed from RTL behavior. With CXL_E3B_HOLDOUT_PATH
set, the RTL metrics must equal the MODEL_ONLY row of e2-burst-matched-share.json bit-exactly.

Environment:
  CXL_E3B_JOB          JSON {"seed": int, "arm": "independent_bursts", "policy": "CGOF_1_2_2_2_RR"}
  CXL_E3B_RESULT_PATH  output JSON row
  CXL_E3B_HOLDOUT_PATH optional e2-burst-matched-share.json for BIT_EXACT parity
"""
from __future__ import annotations

from collections import deque
import hashlib
import json
import os
from pathlib import Path
import sys
import time

import cocotb
from cocotb.triggers import Timer

ROOT = Path(os.environ["CXL_REPO_ROOT"]) if "CXL_REPO_ROOT" in os.environ else Path(__file__).resolve().parents[2]
for _rel in ("scripts", "refc", "sim/performance", "sim/switch_top_fai", "sim/common"):
    _p = str(ROOT / _rel)
    if _p not in sys.path:
        sys.path.insert(0, _p)

from followup import Gaps  # noqa: E402
from fai_stream import StreamProducers, StreamStats  # noqa: E402
from hier_util import hierarchy_paths  # noqa: E402
import run_v9_model_controls as v9  # noqa: E402

DESC_W = 105
FIFO_DEPTH = 16
N_SRC = v9.E2_N_SRC
TS_W = 32
CRED_W = 2  # clog2(HIGH_WEIGHT + 1) for HIGH_WEIGHT = 2
EXPECTED_ARM = "independent_bursts"
EXPECTED_POLICY = "CGOF_1_2_2_2_RR"
EXPECTED_CLASSES = ("L", "H", "H", "H")
CLASS_CODES = {"H": 0, "L": 1, "B_H": 2, "B_L": 3}
EXPECTED_CLS_WORD = sum(CLASS_CODES[c] << (2 * h) for h, c in enumerate(EXPECTED_CLASSES))
assert EXPECTED_CLS_WORD == 1

E2_METRIC_KEYS = (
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


def _find_holdout_row(holdout_path: Path, row: dict) -> dict | None:
    payload = json.loads(holdout_path.read_text(encoding="utf-8"))
    for candidate in payload.get("rows", []):
        if (
            candidate["arm"] == row["arm"]
            and candidate["seed"] == row["seed"]
            and candidate["policy"] == row["policy"]
        ):
            return candidate
    return None


def _assert_holdout_parity(rtl_row: dict, holdout_path: Path) -> str:
    ref = _find_holdout_row(holdout_path, rtl_row)
    assert ref is not None, (
        f"no holdout row for arm={rtl_row['arm']} seed={rtl_row['seed']} policy={rtl_row['policy']}"
    )
    for key in E2_METRIC_KEYS:
        assert rtl_row[key] == ref[key], (
            f"holdout mismatch on {key}: rtl={rtl_row[key]!r} != ref={ref[key]!r}"
        )
    return "BIT_EXACT"


@cocotb.test()
async def e3b_stage2_burst_rtl(dut):
    """Replay one E2 independent_bursts job on the CGOF(2:1) eligible-RR RTL."""
    job = json.loads(os.environ["CXL_E3B_JOB"])
    result_path = Path(os.environ["CXL_E3B_RESULT_PATH"])
    seed = int(job["seed"])
    arm = job["arm"]
    policy = job["policy"]
    assert arm == EXPECTED_ARM, f"E3b Stage 2 runner expects arm {EXPECTED_ARM!r}, got {arm!r}"
    assert policy == EXPECTED_POLICY, f"E3b Stage 2 runner expects {EXPECTED_POLICY!r}, got {policy!r}"
    dut._log.info("E3b stage2 arm %s policy %s seed %d", arm, policy, seed)

    # ---- structure: eligible RR elaborates no arrival metadata ----
    names = [p for p, _kind in hierarchy_paths(dut)]
    assert [p for p in names if "ts_mem_q" in p or "gen_ts" in p] == [], (
        "eligible RR must not elaborate timestamp storage"
    )
    assert [p for p in names if "arrival_cnt_q" in p or "gen_arrival_ts" in p] == [], (
        "eligible RR must not elaborate arrival counter"
    )
    assert len(dut.i_in_valid) == N_SRC and len(dut.i_in_desc) == N_SRC * DESC_W
    assert len(dut.head_ts) == N_SRC * TS_W

    cls_handle = dut.u_cgof_sched.cls_q
    rr_handle = dut.u_cgof_sched.gen_order_rr.rr_ptr_q
    credit_handle = dut.u_cgof_sched.credit_q

    # ---- run_e2_job state, identical construction ----
    traffic = v9.HogSparseTraffic(seed, 256)
    model = v9.new_e2_model(policy)
    producers = StreamProducers(N_SRC)
    queues = [deque() for _ in range(N_SRC)]
    stages = {
        s: StreamStats()
        for s in ("generation_to_acceptance", "acceptance_to_fire", "generation_to_fire")
    }
    per_host_g2f = [StreamStats() for _ in range(N_SRC)]
    heavy_gaps = Gaps()
    generated = [0] * N_SRC
    accepted = [0] * N_SRC
    fired = [0] * N_SRC
    sparse_burst_generated = [0] * N_SRC
    sparse_burst_completed = [0] * N_SRC

    leadin_cycles = v9.E2_LEADIN_STALL_CYCLES + v9.E2_LEADIN_READY_CYCLES
    measure_start = leadin_cycles
    burst_end = measure_start + v9.E2_BURST_CYCLES
    guard_end = burst_end + v9.E2_GUARD_CYCLES
    heavy_digest = hashlib.sha256()
    ready_digest = hashlib.sha256()

    pin_checks = 0
    held_cycles = 0
    input_hold_checks = 0
    blocked: dict[int, int] = {}
    prev_stalled: tuple[int, int] | None = None
    t0 = time.monotonic()

    async def step_edge(cycle_idx: int, offs: dict, ready: bool, *, reset: bool = False):
        """Drive one cycle (10 ns, manual clock), check pre-edge pins, close the edge."""
        nonlocal pin_checks, held_cycles, input_hold_checks, blocked, prev_stalled
        valid = [h in offs for h in range(N_SRC)]
        descs = [offs[h][1] if h in offs else 0 for h in range(N_SRC)]

        dut.clk.value = 0
        dut.rst_n.value = int(not reset)
        dut.i_in_valid.value = sum(int(v) << h for h, v in enumerate(valid))
        dut.i_in_desc.value = sum(d << (DESC_W * h) for h, d in enumerate(descs))
        dut.i_out_ready.value = int(ready)
        await Timer(4, unit="ns")

        seen_ready = int(dut.o_in_ready.value)
        seen_valid = int(dut.o_out_valid.value)
        source = int(dut.o_out_source.value) if seen_valid else None
        out_desc = int(dut.o_out_desc.value) if seen_valid else None
        seen_held = int(dut.grant_held.value)
        seen_ts = int(dut.head_ts.value)
        tag = (cycle_idx, "reset" if reset else "run")

        # L_TS_EN == 0: no stored head timestamps on any cycle
        assert seen_ts == 0, (tag, "head_ts must be 0 without arrival metadata", hex(seen_ts))
        pin_checks += 1

        # bit-exact parity with the independent model view
        oracle = model.view(out_ready=bool(ready), rst_n=not reset)
        assert seen_ready == sum(int(v) << h for h, v in enumerate(oracle.in_ready)), (
            tag, "model o_in_ready mismatch", seen_ready, oracle.in_ready,
        )
        assert seen_valid == int(oracle.out_valid), (tag, "model o_out_valid mismatch")
        pin_checks += 2
        if seen_valid:
            assert (source, out_desc) == (oracle.out_source, oracle.out_desc), (
                tag, "model grant mismatch", (source, out_desc), (oracle.out_source, oracle.out_desc),
            )
            pin_checks += 2

        if reset:
            assert seen_ready == 0 and seen_valid == 0, (tag, "reset suppression failed")
            pin_checks += 1
            blocked = {}
            prev_stalled = None
            fire_host = None
            heavy_before = False
        else:
            assert seen_held == int(oracle.held), (tag, "grant_held model mismatch")
            # policy state: trained classes stay fixed, RR pointer and credits follow the model
            assert int(cls_handle.value) == EXPECTED_CLS_WORD, (
                tag, "trained class register drift", int(cls_handle.value),
            )
            assert int(rr_handle.value) == model.poll, (
                tag, "rr_ptr_q != model poll", int(rr_handle.value), model.poll,
            )
            credit_word = int(credit_handle.value)
            rtl_credits = [(credit_word >> (CRED_W * h)) & ((1 << CRED_W) - 1) for h in range(N_SRC)]
            assert rtl_credits == list(model.credits), (tag, "credit_q != model", rtl_credits, model.credits)
            pin_checks += 4

            # scoreboard: readiness = occupancy < DEPTH, work conservation / no bypass, FIFO order
            assert seen_ready == sum((len(q) < FIFO_DEPTH) << h for h, q in enumerate(queues)), (
                tag, "scoreboard o_in_ready mismatch",
            )
            assert seen_valid == int(any(queues)), (tag, "work-conservation / bypass o_out_valid mismatch")
            pin_checks += 2
            if seen_valid:
                assert queues[source] and queues[source][0][2] == out_desc, (
                    tag, "FIFO head descriptor mismatch (bypass or reorder)", source,
                )
                pin_checks += 1
            # hold until fire
            if prev_stalled is not None:
                assert seen_valid and (source, out_desc) == prev_stalled and seen_held == 1, (
                    tag, "stalled grant was not held unchanged",
                )
                held_cycles += 1
            else:
                assert seen_held == 0, (tag, "unexpected grant_held without previous stall")
            pin_checks += 1
            # input hold: a refused producer re-presents the same descriptor
            for h, held_desc in blocked.items():
                assert valid[h] and descs[h] == held_desc, (tag, "producer input hold violated", h)
                input_hold_checks += 1
                pin_checks += 1
            assert bool(queues[0]) == bool(oracle.head_valid[0]), (tag, "heavy head presence mismatch")
            pin_checks += 1

            blocked = {h: descs[h] for h in range(N_SRC) if valid[h] and not ((seen_ready >> h) & 1)}
            prev_stalled = (source, out_desc) if (seen_valid and not ready) else None
            fire_host = source if (seen_valid and ready) else None
            heavy_before = bool(queues[0])

        await Timer(1, unit="ns")
        dut.clk.value = 1
        model.commit(
            out_ready=bool(ready),
            in_valid=valid,
            in_desc=descs,
            rst_n=not reset,
        )
        await Timer(5, unit="ns")
        return seen_ready, out_desc, fire_host, heavy_before

    # ---- two synchronous active-low reset edges, then deposit trained classes ----
    for k in (-2, -1):
        await step_edge(k, {}, False, reset=True)
    assert int(rr_handle.value) == 0 and int(credit_handle.value) == 0 and int(cls_handle.value) == 0
    cls_handle.value = EXPECTED_CLS_WORD
    model.cls = list(EXPECTED_CLASSES)
    await Timer(1, unit="ns")
    assert int(cls_handle.value) == EXPECTED_CLS_WORD
    assert model.classes() == EXPECTED_CLASSES

    # ---- exact run_e2_job independent_bursts schedule ----
    cycle = tag = 0
    while cycle < guard_end or producers.backlog() or any(queues):
        ev = []
        if cycle < leadin_cycles:
            ready = cycle >= v9.E2_LEADIN_STALL_CYCLES
            ev.append((0, tag))
            tag += 1
            generated[0] += 1
        elif cycle < guard_end:
            ready = True
            ready_digest.update(bytes((int(ready),)))
            ev.append((0, tag))
            tag += 1
            generated[0] += 1
            heavy_digest.update(f"{cycle}:1\n".encode())
            if cycle < burst_end:
                blk, off = divmod(cycle - measure_start, v9.E2_BLOCK_CYCLES)
                for h in range(1, N_SRC):
                    if traffic.offsets[h][blk] == off:
                        for _ in range(8):
                            ev.append((h, tag))
                            tag += 1
                            generated[h] += 1
                            sparse_burst_generated[h] += 1
        else:
            ready = True

        producers.generate(cycle, ev)
        offs = producers.offers()
        seen_ready, out_desc, fh, heavy_before = await step_edge(cycle, offs, ready)

        if fh is not None:
            gen_c, acc_c, desc = queues[fh].popleft()
            assert desc == out_desc
            fired[fh] += 1
            if fh != 0 and measure_start <= gen_c < burst_end:
                sparse_burst_completed[fh] += 1
                g2a = acc_c - gen_c
                a2f = cycle - acc_c
                g2f = cycle - gen_c
                stages["generation_to_acceptance"].add(g2a)
                stages["acceptance_to_fire"].add(a2f)
                stages["generation_to_fire"].add(g2f)
                per_host_g2f[fh].add(g2f)
            elif fh == 0 and gen_c >= measure_start:
                per_host_g2f[0].add(cycle - gen_c)
        for h in offs:
            if (seen_ready >> h) & 1:
                gen_c, desc = producers.accept(h, cycle)
                accepted[h] += 1
                queues[h].append((gen_c, cycle, desc))
        if measure_start <= cycle < burst_end:
            heavy_gaps.observe(heavy_before, fh == 0, ready, bool(queues[0]))
        cycle += 1
        assert cycle < guard_end + sum(generated) * 4 + 10_000

    assert generated == accepted == fired
    assert producers.generated == producers.accepted == sum(fired)
    assert sparse_burst_completed == sparse_burst_generated == [0, 800, 800, 800]
    assert stages["generation_to_fire"].count == 2400
    assert model.classes() == EXPECTED_CLASSES
    assert int(cls_handle.value) == EXPECTED_CLS_WORD

    wall_s = time.monotonic() - t0
    rtl_row = {
        "arm": arm,
        "seed": seed,
        "policy": policy,
        "trace_heavy_sha256": heavy_digest.hexdigest(),
        "trace_ready_sha256": ready_digest.hexdigest(),
        "generated": generated,
        "sparse_p99": stages["generation_to_fire"].p99(),
        "sparse_g2f_mean": stages["generation_to_fire"].total / 2400,
        "sparse_g2a_mean": stages["generation_to_acceptance"].total / 2400,
        "sparse_a2f_mean": stages["acceptance_to_fire"].total / 2400,
        "sparse_max": max(stages["generation_to_fire"].hist),
        "per_host_g2f_mean": [
            per_host_g2f[h].total / per_host_g2f[h].count for h in range(N_SRC)
        ],
        "heavy_max_wall_gap": max(heavy_gaps.samples["inter_service"][0].hist),
        "heavy_p99_wall_gap": heavy_gaps.samples["inter_service"][0].p99(),
        "heavy_max_ready_gap": max(heavy_gaps.samples["inter_service"][1].hist),
        "total_cycles": cycle,
        "evidence_kind": "RTL_SIM",
        "pin_checks": pin_checks,
        "held_cycles": held_cycles,
        "input_hold_checks": input_hold_checks,
        "wall_s": round(wall_s, 4),
        "cycles_per_sec": round(cycle / wall_s, 2) if wall_s > 0 else None,
    }
    holdout_env = os.environ.get("CXL_E3B_HOLDOUT_PATH")
    if holdout_env:
        rtl_row["holdout_parity"] = _assert_holdout_parity(rtl_row, Path(holdout_env))
    else:
        rtl_row["holdout_parity"] = "NOT_CHECKED"

    result_path.parent.mkdir(parents=True, exist_ok=True)
    result_path.write_text(json.dumps(rtl_row, indent=2) + "\n", encoding="utf-8")
    dut._log.info("E3b stage2 result %s", json.dumps(rtl_row))
