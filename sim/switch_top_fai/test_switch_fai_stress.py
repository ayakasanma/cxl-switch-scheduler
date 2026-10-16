"""Long random STRESS regression of switch_top FAI Main at the stress windows (spec 8.5, 9).

Run through scripts/run_verify.sh M5-stress: N 4/8/16 x FAI_W 64 / 256 (passed with -G) x seeds
509..513, CXL_STRESS_CYCLES trace cycles per run (W64: 400,000, W256: 800,000 = 6,250 / 3,125
nominal windows; resets restart the window, so the closed-window count is somewhat lower; >= 80 %
of the nominal count is required).

Stimulus: ``fai_stream.make_fai_stress_trace`` (pure function of seed, N, cycles, W; SHA-256
recorded), a window-scaled class-dynamics trace: per-window share skew (hot / medium / cold
sources), uniform, single-source, flip (two source sets alternating hot every window: opposing
evidence), idle for several windows (S = 0 windows after the backlog drains), whole-window output
stalls (S = 0 windows with backlog, offers held across several closing edges, full FIFOs), and
saturation; plus random long stalls and random + directed resets (mid-window / mid-visit / mid-hold).
It is replayed by the accepted ``switch_fcfs_tb.run_trace`` (producer hold, measured vs drain-only
populations, drain, TB responses) unchanged.

Every cycle of the run goes through every SwitchFaiTb layer: the independent oracle (pins, FIFO
state, cls_q / idx_q / b_q / s_q / turn_q / used_q, offered / held context, edge records incl.
closing counts / evidence / class maps vs the RTL nets), the model-free pin/history trackers (own
spec 8.1 evidence + literal spec 8.2 table, window position from the TB cycle count, B/S from pin
fires, visit/quota tracker, FCFS-in-class order), the scoreboard, the observed-pin input hold and the
TB-only tagged responses. Mandatory per run: all 16 (state x evidence) Main transitions, all four
states, effective class changes, every visit outcome, held grants across closing edges whose class
changes, closing-edge fires, Low service, full-plus-pop refusals and resets in the middle of
windows / visits / holds. Results: fai_stress_metrics.json in the run directory.
"""

from __future__ import annotations

import os
import time

from fai_stream import make_fai_stress_trace
from switch_fai_tb import SwitchFaiTb, fai_summary, run_seed, run_trace, write_json

import cocotb

METRICS_FILE = "fai_stress_metrics.json"
SCHEMA = "cxl-m5-fai-stress-v1"
ALL16 = sorted(f"{s}/{e}" for s in ("H", "B_H", "L", "B_L") for e in ("UP", "DOWN", "KEEP", "S0"))


# Covers: SPEC §8.1-8.4 under sustained random traffic at W64 / W256 (window-local B/S, closing-edge
#         inclusion, exact thresholds, all sixteen (state x evidence) Main transitions, S=0 and
#         opposing / neutral cancellation, two-window effective change), §8.3 (10/10 visits,
#         relinquish, renewal, held grant context across classifications), §4 (stalls, full-plus-pop,
#         no bypass, producer hold), §5 (resets mid-window / mid-visit / mid-hold), §9 (FAI stress
#         tests W=64 and W=256, scoreboards, TB tagged responses)
@cocotb.test()
async def test_stress_random_regression(dut):
    if "CXL_STRESS_CYCLES" not in os.environ:
        raise RuntimeError("CXL_STRESS_CYCLES is not set: run through scripts/run_verify.sh M5-stress")
    cycles = int(os.environ["CXL_STRESS_CYCLES"])
    smoke = os.environ.get("CXL_INFRA_SMOKE") == "1"
    assert cycles > 0
    seed = run_seed()
    t0 = time.time()
    tb = SwitchFaiTb(dut, "stress", unique_tags=True)
    assert tb.w in (64, 256), f"M5-stress runs the stress windows, built with FAI_W={tb.w}"
    trace = make_fai_stress_trace(seed, tb.n, cycles, tb.w)
    dut._log.info("stress: seed=%d N=%d FAI_W=%d cycles=%d trace sha256=%s generated=%d resets=%d%s", seed,
                  tb.n, tb.w, cycles, trace.sha256, trace.generated, sum(trace.reset),
                  " [INFRA SMOKE]" if smoke else "")  # fmt: skip
    await tb.start()
    sim_t0 = time.time()
    metrics = await run_trace(dut, tb, trace, log_every=50000)
    sim_s = time.time() - sim_t0
    cov_m = metrics["coverage_measurement"]
    fai = fai_summary(cov_m, tb.w)
    result = {
        "schema": SCHEMA,
        "policy": "FAI_MAIN",
        "policy_param": tb.policy,
        "fai_w": tb.w,
        "seed": seed,
        "n_src": tb.n,
        "profile": trace.profile,
        "requested_cycles": cycles,
        "measured_cycles": metrics["phases"]["measurement_cycles"],
        "measured_cycles_note": "trace (measurement) cycles, all simulated; reset cycles inside are "
        "listed in phases.measurement_reset_cycles and restart the window",
        "trace_sha256": trace.sha256,
        "infra_smoke": smoke,
        "windows_closed_measurement": cov_m["windows_closed"],
        "transitions_reached": cov_m["transitions_reached"],
        "states_reached": cov_m["states_reached"],
        "outstanding_after_drain": metrics["wait_acceptance_to_fire"]["outstanding_after_drain"],
        "fai_measurement": fai,
        "throughput": {
            "simulated_cycles_total": tb.cycle_no,
            "trace_and_drain_wall_s": round(sim_s, 3),
            "cycles_per_s": round((tb.cycle_no) / sim_s, 1) if sim_s > 0 else None,
            "peak_rss_kib": _peak_rss_kib(),
        },
        "wall_time_s": round(time.time() - t0, 3),
        **metrics,
    }
    write_json(METRICS_FILE, result)
    cov = tb.cov
    dut._log.info("stress done: windows=%d transitions=%d/16 rate=%.4f fires=%d %.1f cycles/s rss=%s KiB %s",
                  cov_m["windows_closed"], len(cov_m["transitions_reached"]), metrics["accepted_transfer_rate"],
                  metrics["fires_measurement"], result["throughput"]["cycles_per_s"], _peak_rss_kib(),
                  cov.summary())  # fmt: skip
    assert result["measured_cycles"] == cycles
    assert tb.resp.completed == tb.resp.issued == tb.total_delivered
    assert metrics["wait_acceptance_to_fire"]["outstanding_after_drain"] == 0
    if smoke:
        return  # infrastructure smoke: every per-cycle check ran; coverage bins are not required
    c = cov_m
    missing = sorted(set(ALL16) - set(c["transitions_reached"]))
    assert not missing, f"Main transitions not reached in this run: {missing}"
    assert c["states_reached"] == ["B_H", "B_L", "H", "L"] and c["effective_changes"] > 0
    assert c["windows_closed"] >= (cycles // tb.w) * 8 // 10, f"only {c['windows_closed']} windows closed"
    assert all(c["evidence"][e] > 0 for e in ("UP", "DOWN", "KEEP", "S0")), f"evidence {c['evidence']}"
    assert c["closing_fire"] > 0 and c["held_across_closing"] > 0 and c["max_windows_in_hold"] >= 2
    assert c["held_cls_change"] > 0 and c["held_fire_cls_differs"] > 0, "held grant across a class change"
    assert c["visits_continue"] > 0 and c["visits_expired"] > 0 and c["visits_emptied"] > 0
    assert c["visits_relinquished"] > 0 and c["visits_expired_replaced"] > 0 and c["renew_same_class"] > 0
    assert c["class_switch_offers"] > 0 and c["fires_low"] > 0 and c["fires_high"] > 0
    assert c["class_over_age"] > 0 and c["ties_in_class"] > 0
    assert c["full_refused"] > 0 and c["ready_after_full_fire"] + c["full_fire_then_reset"] == c["full_refused"]
    assert c["resets"] >= 1 and c["reset_mid_window"] > 0 and c["reset_mid_visit"] > 0 and c["reset_non_h"] > 0
    assert c["reset_during_hold"] > 0 and c["reset_nonempty"] > 0
    assert c["idle_cycles"] > 0 and c["max_valid_ready_low_run"] >= tb.w
    assert c["fire_sources"] == list(range(tb.n)) and c["min_wait"] == 1
    assert tb.resp.reordered > 0 and tb.resp.cross_epoch_completions > 0


def _peak_rss_kib():
    """Peak resident set size (VmHWM) of this simulator process, KiB (Linux)."""
    try:
        with open("/proc/self/status", encoding="ascii") as f:
            for line in f:
                if line.startswith("VmHWM:"):
                    return int(line.split()[1])
    except OSError:
        return None
    return None
