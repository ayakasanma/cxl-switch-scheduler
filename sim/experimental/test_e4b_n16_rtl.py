"""Cocotb E4b N=16 finite-Heavy RTL simulation testbench against independent Python oracles."""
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
import run_v9_model_controls as v9  # noqa: E402

DESC_W = 105
FIFO_DEPTH = 16
EXPECTED_CLS_CODE = 1  # cls_q[0] = CLS_L (2'b01), cls_q[1..15] = CLS_H (2'b00) -> bitmask 0x1
CLASS_CODES = {"H": 0, "L": 1, "B_H": 2, "B_L": 3}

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


def _cls_handle(dut, policy: str):
    if policy == "Main":
        return dut.gen_policy_fai_main.u_fai_sched.cls_q
    if policy in ("CGOF (1:1)", "CGOF (2:1)"):
        return dut.u_cgof_sched.cls_q
    return None


def _pack_classes(classes) -> int:
    return sum(CLASS_CODES[c] << (2 * h) for h, c in enumerate(classes))


def _check_pre_edge_pins(
    cycle: int,
    n: int,
    ready: int,
    valid: list[bool],
    descs: list[int],
    reset: bool,
    seen_ready: int,
    seen_valid: int,
    source: int | None,
    out_desc: int | None,
    seen_held: int,
    oracle,
    queues: list[deque],
    blocked: dict[int, int],
    prev_stalled: tuple[int, int] | None,
    cls_handle,
    expected_cls_word: int,
) -> tuple[int, int, int]:
    """Assert exact bit parity against the independent model view and pin invariants."""
    checks = 0
    assert seen_ready == sum(int(v) << h for h, v in enumerate(oracle.in_ready)), (
        cycle, "model o_in_ready mismatch",
    )
    assert seen_valid == int(oracle.out_valid), (cycle, "model o_out_valid mismatch")
    checks += 2
    if seen_valid:
        assert (source, out_desc) == (oracle.out_source, oracle.out_desc), (
            cycle, "model grant mismatch", (source, out_desc), (oracle.out_source, oracle.out_desc),
        )
        checks += 2

    if reset:
        assert seen_ready == 0 and seen_valid == 0, (cycle, "reset suppression failed")
        return checks + 1, 0, 0

    assert seen_held == int(oracle.held), (cycle, "grant_held model mismatch")
    assert seen_ready == sum((len(q) < FIFO_DEPTH) << h for h, q in enumerate(queues)), (
        cycle, "scoreboard o_in_ready mismatch",
    )
    assert seen_valid == int(any(queues)), (cycle, "work-conservation / o_out_valid mismatch")
    checks += 3
    if seen_valid:
        assert queues[source] and queues[source][0][1] == out_desc, (
            cycle, "FIFO head descriptor mismatch", source,
        )
        checks += 1
    held_inc = 0
    if prev_stalled is not None:
        assert seen_valid and (source, out_desc) == prev_stalled and seen_held == 1, (
            cycle, "stalled grant was not held unchanged",
        )
        held_inc = 1
        checks += 1
    else:
        assert seen_held == 0, (cycle, "unexpected grant_held without previous stall")
        checks += 1

    input_hold_inc = 0
    for h, held_desc in blocked.items():
        assert valid[h] and descs[h] == held_desc, (cycle, "producer input hold violated", h)
        input_hold_inc += 1
        checks += 1

    if cls_handle is not None:
        assert int(cls_handle.value) == expected_cls_word, (
            cycle, "trained class register drift", int(cls_handle.value), expected_cls_word,
        )
        checks += 1
    return checks, held_inc, input_hold_inc


def _find_holdout_row(holdout_path: Path, row: dict) -> dict | None:
    payload = json.loads(holdout_path.read_text(encoding="utf-8"))
    for candidate in payload.get("e1a_rows", []):
        if (
            candidate["seed"] == row["seed"]
            and candidate["demand"] == row["demand"]
            and candidate["timing"] == row["timing"]
            and candidate["drain_mode"] == row["drain_mode"]
            and candidate["sync_hosts"] == row["sync_hosts"]
            and candidate["policy"] == row["policy"]
        ):
            return candidate
    return None


def _assert_holdout_parity(rtl_row: dict, holdout_path: Path) -> str:
    ref = _find_holdout_row(holdout_path, rtl_row)
    if ref is None:
        return "NO_REFERENCE_ROW"
    for key in SCALAR_COMPARE_KEYS:
        assert rtl_row[key] == ref[key], (
            f"holdout mismatch on {key}: rtl={rtl_row[key]!r} != ref={ref[key]!r}"
        )
    return "BIT_EXACT"


@cocotb.test()
async def e4b_n16_rtl(dut):
    """Run one N=16 E4b continued_p090 RTL simulation against model and holdout."""
    job = json.loads(os.environ["CXL_E4B_JOB"])
    result_path = Path(os.environ["CXL_E4B_RESULT_PATH"])
    seed = int(job["seed"])
    n = int(job.get("n", v9.E1_N_SRC))
    demand = job["demand"]
    timing = job["timing"]
    drain_mode = job["drain_mode"]
    sync_hosts = job.get("sync_hosts")
    policy = job["policy"]
    assert n == v9.E1_N_SRC, f"E4b RTL runner expects N={v9.E1_N_SRC}, got {n}"
    assert drain_mode == "continued_p090", f"unexpected E4b drain_mode {drain_mode!r}"

    arrivals, ready_rng, readiness = v9.build_e1_trace(
        n, seed, demand, timing, sync_hosts=sync_hosts
    )
    trace_sha = hashlib.sha256(json.dumps((arrivals, readiness)).encode()).hexdigest()
    ready_prefix_sha = hashlib.sha256(bytes(int(r) for r in readiness)).hexdigest()

    model = v9.new_e1_model(policy, n)
    expected_classes = ("L",) + ("H",) * (n - 1)
    expected_cls_word = _pack_classes(expected_classes)
    assert expected_cls_word == EXPECTED_CLS_CODE
    cls_handle = _cls_handle(dut, policy)

    producers = StreamProducers(n)
    queues = [deque() for _ in range(n)]
    generated = [0] * n
    fired = [0] * n
    active_fires = [0] * n
    sparse_delays = StreamStats()
    heavy_delays = StreamStats()
    heavy_gaps = Gaps()
    drain_ready_seq = []

    pin_checks = 0
    held_cycles = 0
    input_hold_checks = 0
    blocked: dict[int, int] = {}
    prev_stalled: tuple[int, int] | None = None
    t0 = time.monotonic()

    async def step_edge(cycle_idx: int, events: list[tuple[int, int]], ready: int, *, reset: bool = False):
        nonlocal pin_checks, held_cycles, input_hold_checks, blocked, prev_stalled
        if not reset:
            producers.generate(cycle_idx, events)
        offers = producers.offers() if not reset else {}
        valid = [h in offers for h in range(n)]
        descs = [offers[h][1] if h in offers else 0 for h in range(n)]

        dut.clk.value = 0
        dut.rst_n.value = int(not reset)
        dut.i_in_valid.value = sum(int(v) << h for h, v in enumerate(valid))
        dut.i_in_desc.value = sum(d << (DESC_W * h) for h, d in enumerate(descs))
        dut.i_out_ready.value = ready
        await Timer(4, unit="ns")

        seen_ready = int(dut.o_in_ready.value)
        seen_valid = int(dut.o_out_valid.value)
        source = int(dut.o_out_source.value) if seen_valid else None
        out_desc = int(dut.o_out_desc.value) if seen_valid else None
        seen_held = int(dut.grant_held.value)

        oracle = model.view(out_ready=bool(ready), rst_n=not reset)
        c_inc, h_inc, ih_inc = _check_pre_edge_pins(
            cycle_idx,
            n,
            ready,
            valid,
            descs,
            reset,
            seen_ready,
            seen_valid,
            source,
            out_desc,
            seen_held,
            oracle,
            queues,
            blocked,
            prev_stalled,
            cls_handle,
            expected_cls_word,
        )
        pin_checks += c_inc
        held_cycles += h_inc
        input_hold_checks += ih_inc

        if reset:
            blocked = {}
            prev_stalled = None
            heavy_before = False
            fire_host = None
        else:
            blocked = {h: descs[h] for h in range(n) if valid[h] and not ((seen_ready >> h) & 1)}
            prev_stalled = (source, out_desc) if (seen_valid and not ready) else None
            heavy_before = bool(queues[0])
            fire_host = source if (seen_valid and ready) else None

        await Timer(1, unit="ns")
        dut.clk.value = 1
        model.commit(out_ready=bool(ready), in_valid=valid, in_desc=descs, rst_n=not reset)
        await Timer(5, unit="ns")
        return seen_ready, seen_valid, source, out_desc, fire_host, heavy_before, offers

    # Two clean synchronous active-low reset edges, then deposit trained initial classes.
    await step_edge(-2, [], 0, reset=True)
    await step_edge(-1, [], 0, reset=True)
    if hasattr(model, "cls"):
        model.cls = list(expected_classes)
    if cls_handle is not None:
        cls_handle.value = expected_cls_word
        await Timer(1, unit="ns")
        assert int(cls_handle.value) == expected_cls_word

    cycle = tag = 0
    heavy_done = None
    sparse_completed_in_drain = 0
    heavy_completed_in_drain = 0

    while cycle < len(arrivals) or producers.backlog() or any(queues):
        measuring = cycle < len(arrivals)
        new_events: list[tuple[int, int]] = []
        if measuring:
            for host in arrivals[cycle]:
                new_events.append((host, tag))
                tag += 1
                generated[host] += 1
            ready = int(readiness[cycle])
        else:
            ready = int(ready_rng.random() < v9.E1_READY_P)
            drain_ready_seq.append(ready)

        seen_ready, _sv, _src, out_desc, fire_host, heavy_before, offers = await step_edge(
            cycle, new_events, ready, reset=False
        )
        if fire_host is not None:
            generation, desc = queues[fire_host].popleft()
            assert desc == out_desc
            fired[fire_host] += 1
            if measuring:
                active_fires[fire_host] += 1
            if fire_host == 0:
                heavy_delays.add(cycle - generation)
                heavy_done = cycle + 1
                if not measuring:
                    heavy_completed_in_drain += 1
            else:
                sparse_delays.add(cycle - generation)
                if not measuring:
                    sparse_completed_in_drain += 1

        for host, offered in offers.items():
            if (seen_ready >> host) & 1:
                assert offered == producers.accept(host, cycle)
                queues[host].append(offered)

        if measuring:
            heavy_gaps.observe(heavy_before, fire_host == 0, bool(ready), bool(queues[0]))
        cycle += 1
        assert cycle < len(arrivals) + sum(generated) * 4 + 1024

    assert generated == fired
    assert producers.generated == producers.accepted == sum(fired)
    assert sparse_delays.count == sum(generated[1:]) and heavy_delays.count == generated[0]
    assert not hasattr(model, "cls") or model.classes() == expected_classes

    drain_ready_sha = hashlib.sha256(bytes(drain_ready_seq)).hexdigest()
    wall_s = time.monotonic() - t0
    rtl_row = {
        "n": n,
        "seed": seed,
        "demand": demand,
        "timing": timing,
        "drain_mode": drain_mode,
        "sync_hosts": sync_hosts,
        "policy": policy,
        "trace": trace_sha,
        "ready_prefix_sha256": ready_prefix_sha,
        "drain_ready_sha256": drain_ready_sha,
        "generated": generated,
        "active_fires": active_fires,
        "sparse_p99": sparse_delays.p99(),
        "sparse_mean": sparse_delays.total / sparse_delays.count,
        "sparse_max": max(sparse_delays.hist),
        "heavy_max_gap": max(heavy_gaps.samples["inter_service"][0].hist),
        "heavy_mean": heavy_delays.total / heavy_delays.count,
        "heavy_done": heavy_done,
        "total_cycles": cycle,
        "drain_cycles": cycle - len(arrivals),
        "sparse_completed_in_drain": sparse_completed_in_drain,
        "heavy_completed_in_drain": heavy_completed_in_drain,
        "evidence_kind": "RTL_SIM",
        "pin_checks": pin_checks,
        "held_cycles": held_cycles,
        "input_hold_checks": input_hold_checks,
        "wall_s": round(wall_s, 4),
        "cycles_per_sec": round(cycle / wall_s, 2) if wall_s > 0 else None,
    }
    holdout_env = os.environ.get("CXL_E4B_HOLDOUT_PATH")
    if holdout_env:
        rtl_row["holdout_parity"] = _assert_holdout_parity(rtl_row, Path(holdout_env))
    else:
        rtl_row["holdout_parity"] = "NOT_CHECKED"

    result_path.parent.mkdir(parents=True, exist_ok=True)
    result_path.write_text(json.dumps(rtl_row, indent=2) + "\n", encoding="utf-8")
