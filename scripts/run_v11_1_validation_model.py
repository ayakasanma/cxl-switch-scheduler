#!/usr/bin/env python3
"""V11.1 targeted validation model & accounting suite: B1_CTRL and B3_ACCT.

1. B1_CTRL (Fixed-one-Sparse Multi-Heavy Control):
   N=16, strictly 1 Sparse host (High, B=8 bursts) + H in {1, 2, 4, 8} continuously backlogged
   Heavy hosts (Low) + (15 - H) idle ports, fixed initial classes, always-ready downstream,
   balanced host-ID / pointer phase rotation across 20 seeds (101..120), 16 independent bursts
   per seed (horizon=16,384, first burst >= cycle 64 after Heavy FIFOs fill).

2. B3_ACCT (B3 Goodput & Traffic Accounting Verification):
   Replays the exact V11 B3 stimulus (12 loads in [0.20, 0.85], 20 seeds) collecting all 11
   Part V.2 traffic accounting counters and checking bit-exact parity against existing V11
   RTL summary/per-seed results under artifacts/implementation/v11-n16-rtl-20261129/.
"""
from __future__ import annotations

import argparse
from collections import deque
from concurrent.futures import ProcessPoolExecutor
import csv
from dataclasses import dataclass
import hashlib
import json
from pathlib import Path
import random
from statistics import fmean, stdev
import sys
from typing import Any

sys.dont_write_bytecode = True

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT / "scripts") not in sys.path:
    sys.path.insert(0, str(ROOT / "scripts"))
for rel in ("refc", "sim/common", "sim/performance", "sim/switch_top_fai"):
    p = str(ROOT / rel)
    if p not in sys.path:
        sys.path.insert(0, p)

import run_v11_n16_benchmarks_model as v11m  # noqa: E402
from fai_stream import StreamProducers  # noqa: E402
from followup import Gaps  # noqa: E402

N_SRC = v11m.N_SRC
FIFO_DEPTH = v11m.FIFO_DEPTH
FAI_WINDOW = v11m.FAI_WINDOW
BURST_SIZE = v11m.BURST_SIZE
BLOCK_PERIOD = v11m.BLOCK_PERIOD
B1_CTRL_HORIZON = 16_384
B1_CTRL_WARMUP = 64
FULL_SEEDS = v11m.FULL_SEEDS
RTL_POLICIES = v11m.RTL_POLICIES
B3_RTL_BOUNDARY_IDS = ("B3_L030", "B3_L040", "B3_L060", "B3_L085")
DEFAULT_OUT_DIR = ROOT / "artifacts/implementation/v11.1-validation-20261129"
V11_RTL_DIR = ROOT / "artifacts/implementation/v11-n16-rtl-20261129"


@dataclass(frozen=True)
class CtrlSpec:
    """Definition of one Fixed-one-Sparse multi-Heavy control configuration."""

    config_id: str
    n_src: int
    n_heavy: int
    horizon: int
    burst_size: int = BURST_SIZE
    warmup_cycles: int = B1_CTRL_WARMUP


CTRL_SPECS: list[CtrlSpec] = [
    CtrlSpec(config_id=f"B1_CTRL_H{h}", n_src=N_SRC, n_heavy=h, horizon=B1_CTRL_HORIZON)
    for h in (1, 2, 4, 8)
]
CTRL_SPECS_BY_ID: dict[str, CtrlSpec] = {s.config_id: s for s in CTRL_SPECS}


def ctrl_port_assignment(n_src: int, n_heavy: int, seed: int) -> tuple[tuple[int, ...], int, tuple[str, ...]]:
    """Return balanced rotated (heavy_ids, sparse_id, initial_classes) for `(n_heavy, seed)`."""
    offset = (int(seed) - 101) % n_src
    heavy_ids = tuple((offset + i) % n_src for i in range(n_heavy))
    sparse_id = (offset + n_heavy) % n_src
    classes = ["H"] * n_src
    for h in heavy_ids:
        classes[h] = "L"
    return heavy_ids, sparse_id, tuple(classes)


def make_ctrl_model(policy: str, n_src: int, n_heavy: int, classes: tuple[str, ...]):
    """Instantiate model for B1_CTRL with rotated fixed initial classes."""
    model = v11m.make_model(policy, n_src, n_heavy, window=FAI_WINDOW)
    if hasattr(model, "cls"):
        model.cls = list(classes)
    return model


class CtrlSession:
    """Shared cycle-by-cycle driver for B1_CTRL (Model and RTL)."""

    def __init__(self, spec: CtrlSpec, seed: int, capture_trace: bool = False) -> None:
        self.spec = spec
        self.seed = seed
        self.capture_trace = capture_trace
        self.n_src = spec.n_src
        self.n_heavy = spec.n_heavy
        self.heavy_ids, self.sparse_id, self.initial_classes = ctrl_port_assignment(
            spec.n_src, spec.n_heavy, seed
        )
        self.heavy_set = set(self.heavy_ids)
        self.producers = StreamProducers(spec.n_src)
        self.queues: list[deque[tuple[int, int]]] = [deque() for _ in range(spec.n_src)]
        self.heavy_gaps = {h: Gaps() for h in self.heavy_ids}
        self.per_host_fires = [0] * spec.n_src
        self.total_fired = 0
        self.tag = 0
        self.cycle = 0

        rng = random.Random(f"b1ctrl:{seed}:{spec.n_src}:{spec.n_heavy}")
        self.sparse_starts: dict[int, int] = {}
        blocks = spec.horizon // BLOCK_PERIOD
        for blk in range(blocks):
            lo = spec.warmup_cycles if blk == 0 else 0
            cyc = blk * BLOCK_PERIOD + rng.randrange(lo, BLOCK_PERIOD)
            self.sparse_starts[cyc] = self.sparse_id
        self.first_burst_cycle = min(self.sparse_starts)
        self.first_burst_done = False

        self.active_bursts: deque[list[int]] = deque()
        self.burst_fcts: list[int] = []
        self.sparse_delays: list[int] = []
        self.trace_events: list[dict[str, Any]] = []

    def has_more_cycles(self) -> bool:
        return self.cycle < self.spec.horizon

    def prepare_cycle(self) -> tuple[bool, list[bool], list[int], dict[int, tuple[int, int]]]:
        cyc = self.cycle
        new: list[tuple[int, int]] = []
        for h in self.heavy_ids:
            if len(self.producers.pending[h]) < 2:
                new.append((h, self.tag))
                self.tag += 1
        if cyc in self.sparse_starts:
            self.active_bursts.append([cyc, self.spec.burst_size])
            for _ in range(self.spec.burst_size):
                new.append((self.sparse_id, self.tag))
                self.tag += 1
        if new:
            self.producers.generate(cyc, new)
        offers = self.producers.offers()
        in_valid = [h in offers for h in range(self.n_src)]
        in_desc = [offers[h][1] if h in offers else 0 for h in range(self.n_src)]
        return True, in_valid, in_desc, offers

    def finish_cycle(
        self,
        *,
        fire: bool,
        out_source: int,
        out_desc: int,
        in_ready: list[bool],
        head_valid: list[bool],
        credits_before: list[int] | None = None,
        credits_after: list[int] | None = None,
        rr_ptr_before: int | None = None,
    ) -> None:
        cyc = self.cycle
        fire_host = out_source if fire else None
        burst_just_finished = False

        if fire_host is not None:
            gen_cyc, exp_desc = self.queues[fire_host].popleft()
            if exp_desc != out_desc:
                raise AssertionError(
                    f"{self.spec.config_id} seed={self.seed} cyc={cyc} host={fire_host}: "
                    f"exp {exp_desc} != {out_desc}"
                )
            self.total_fired += 1
            self.per_host_fires[fire_host] += 1
            if fire_host == self.sparse_id:
                self.sparse_delays.append(cyc - gen_cyc)
                burst = self.active_bursts[0]
                burst[1] -= 1
                if burst[1] == 0:
                    self.burst_fcts.append((cyc + 1) - burst[0])
                    self.active_bursts.popleft()
                    if not self.first_burst_done:
                        self.first_burst_done = True
                        burst_just_finished = True

        for h, offered in self.producers.offers().items():
            if in_ready[h]:
                self.producers.accept(h, cyc)
                self.queues[h].append(offered)

        for h in self.heavy_ids:
            self.heavy_gaps[h].observe(head_valid[h], fire_host == h, True, bool(self.queues[h]))

        if self.capture_trace and (self.first_burst_cycle - 2) <= cyc <= (self.first_burst_cycle + 120):
            if not self.first_burst_done or burst_just_finished or cyc <= self.first_burst_cycle + 4:
                refill_event = None
                if credits_before is not None:
                    elig_cred = any(hv and credits_before[i] > 0 for i, hv in enumerate(head_valid))
                    refill_event = not elig_cred and any(head_valid)
                ev: dict[str, Any] = {
                    "cycle": cyc,
                    "fire_host": fire_host,
                    "fire_role": (
                        "S" if fire_host == self.sparse_id else ("H" if fire_host in self.heavy_set else "I")
                    ),
                    "sparse_id": self.sparse_id,
                    "sparse_q_depth": len(self.queues[self.sparse_id]),
                }
                if credits_before is not None:
                    ev["sparse_cred_before"] = credits_before[self.sparse_id]
                    ev["credits_before_active"] = [credits_before[i] for i in (*self.heavy_ids, self.sparse_id)]
                    ev["refill"] = refill_event
                if credits_after is not None:
                    ev["sparse_cred_after"] = credits_after[self.sparse_id]
                    ev["credits_after_active"] = [credits_after[i] for i in (*self.heavy_ids, self.sparse_id)]
                if rr_ptr_before is not None:
                    ev["rr_ptr_before"] = rr_ptr_before
                self.trace_events.append(ev)

        self.cycle += 1

    def metrics(self) -> dict[str, Any]:
        gaps = [v11m.gap_max(g) for g in self.heavy_gaps.values()]
        heavy_fires_total = sum(self.per_host_fires[h] for h in self.heavy_ids)
        sparse_fires_total = self.per_host_fires[self.sparse_id]
        idle_fires_total = self.total_fired - heavy_fires_total - sparse_fires_total
        assert idle_fires_total == 0, f"unexpected idle port fires: {idle_fires_total}"
        return {
            "heavy_ids": list(self.heavy_ids),
            "sparse_id": self.sparse_id,
            "n_bursts": len(self.burst_fcts),
            "sp_p99": v11m.percentile_nearest(self.sparse_delays, 99),
            "fct_mean": float(fmean(self.burst_fcts)),
            "fct_p99": v11m.percentile_nearest(self.burst_fcts, 99),
            "hv_gap_max": float(max(gaps)),
            "hv_gap_mean": float(fmean(gaps)),
            "thr": float(self.total_fired / self.cycle),
            "heavy_fires_total": int(heavy_fires_total),
            "sparse_fires_total": int(sparse_fires_total),
            "per_host_fires": list(self.per_host_fires),
        }


class B3AcctSession:
    """Exact V11 B3 WorkloadSession wrapper collecting all 11 Part V.2 traffic accounting counters."""

    def __init__(self, spec: v11m.WorkloadSpec, seed: int) -> None:
        assert spec.benchmark == "B3"
        self.inner = v11m.WorkloadSession(spec, seed, capture_trace=False)
        self.spec = spec
        self.seed = seed
        self.heavy_generated = 0
        self.sparse_generated = 0
        self.heavy_admitted = 0
        self.sparse_admitted = 0
        self.heavy_bp_cycles = 0
        self.sparse_bp_cycles = 0
        self.heavy_bp_cycles_horizon = 0
        self.max_fifo_occupancy = 0
        self.max_heavy_fifo_occupancy = 0
        self.max_sparse_fifo_occupancy = 0
        self.max_outstanding_requests = 0

    def has_more_cycles(self) -> bool:
        return self.inner.has_more_cycles()

    def prepare_cycle(self) -> tuple[bool, list[bool], list[int], dict[int, tuple[int, int]]]:
        cyc = self.inner.cycle
        measuring = cyc < self.spec.horizon
        ready, in_valid, in_desc, offers = self.inner.prepare_cycle()
        # Count generated requests directly via StreamProducers arrivals at `cyc`?
        # Track by checking pending items stamped with `gen_cyc == cyc`:
        if measuring:
            for h in range(self.spec.n_src):
                gen_now = sum(1 for item in self.inner.producers.pending[h] if item[0] == cyc)
                if h < self.spec.n_heavy:
                    self.heavy_generated += gen_now
                else:
                    self.sparse_generated += gen_now
        return ready, in_valid, in_desc, offers

    def finish_cycle(
        self,
        *,
        ready: bool,
        offers: dict[int, tuple[int, int]],
        fire: bool,
        out_source: int,
        out_desc: int,
        in_ready: list[bool],
        head_valid: list[bool],
    ) -> None:
        cyc = self.inner.cycle
        measuring = cyc < self.spec.horizon
        for h in offers:
            if in_ready[h]:
                if h < self.spec.n_heavy:
                    self.heavy_admitted += 1
                else:
                    self.sparse_admitted += 1
            else:
                if h < self.spec.n_heavy:
                    self.heavy_bp_cycles += 1
                    if measuring:
                        self.heavy_bp_cycles_horizon += 1
                else:
                    self.sparse_bp_cycles += 1

        self.inner.finish_cycle(
            ready=ready,
            offers=offers,
            fire=fire,
            out_source=out_source,
            out_desc=out_desc,
            in_ready=in_ready,
            head_valid=head_valid,
        )
        hv_occ = max(len(self.inner.queues[h]) for h in range(self.spec.n_heavy))
        sp_occ = max(len(self.inner.queues[h]) for h in range(self.spec.n_heavy, self.spec.n_src))
        self.max_heavy_fifo_occupancy = max(self.max_heavy_fifo_occupancy, hv_occ)
        self.max_sparse_fifo_occupancy = max(self.max_sparse_fifo_occupancy, sp_occ)
        self.max_fifo_occupancy = max(self.max_fifo_occupancy, hv_occ, sp_occ)
        out_req = sum(len(q) for q in self.inner.queues) + sum(
            len(p) for p in self.inner.producers.pending
        )
        self.max_outstanding_requests = max(self.max_outstanding_requests, out_req)

    def metrics(self) -> dict[str, Any]:
        base = self.inner.metrics()
        hv_comp = sum(self.inner.heavy_fires)
        sp_comp = sum(self.inner.sparse_fires)
        tot_fired = self.inner.total_fired
        cyc = self.inner.cycle
        rem_queues = sum(len(q) for q in self.inner.queues)
        rem_pending = sum(len(p) for p in self.inner.producers.pending)
        drain_complete = (
            rem_queues == 0
            and rem_pending == 0
            and hv_comp == self.heavy_generated == self.heavy_admitted
            and sp_comp == self.sparse_generated == self.sparse_admitted
            and tot_fired == hv_comp + sp_comp
        )
        assert drain_complete, f"B3 drain accounting conservation failed on {self.spec.config_id} s{self.seed}"
        return {
            **base,
            "heavy_generated": int(self.heavy_generated),
            "heavy_admitted": int(self.heavy_admitted),
            "heavy_completed": int(hv_comp),
            "sparse_generated": int(self.sparse_generated),
            "sparse_admitted": int(self.sparse_admitted),
            "sparse_completed": int(sp_comp),
            "total_fired": int(tot_fired),
            "heavy_bp_cycles": int(self.heavy_bp_cycles),
            "heavy_bp_cycles_horizon": int(self.heavy_bp_cycles_horizon),
            "sparse_bp_cycles": int(self.sparse_bp_cycles),
            "max_fifo_occupancy": int(self.max_fifo_occupancy),
            "max_heavy_fifo_occupancy": int(self.max_heavy_fifo_occupancy),
            "max_sparse_fifo_occupancy": int(self.max_sparse_fifo_occupancy),
            "max_outstanding_requests": int(self.max_outstanding_requests),
            "drain_cycles": int(cyc - self.spec.horizon),
            "drain_completed": bool(drain_complete),
            "heavy_delivered_thr": float(hv_comp / cyc),
            "sparse_delivered_thr": float(sp_comp / cyc),
        }


def run_single_ctrl_model(
    spec: CtrlSpec, policy: str, seed: int, capture_trace: bool = False
) -> dict[str, Any]:
    sess = CtrlSession(spec, seed, capture_trace=capture_trace)
    model = make_ctrl_model(policy, spec.n_src, spec.n_heavy, sess.initial_classes)
    while sess.has_more_cycles():
        ready, in_valid, in_desc, offers = sess.prepare_cycle()
        view = model.view(ready)
        cred_before = list(model.credits) if hasattr(model, "credits") else None
        rr_before = int(model.poll) if hasattr(model, "poll") else None
        model.commit(ready, in_valid, in_desc)
        cred_after = list(model.credits) if hasattr(model, "credits") else None
        sess.finish_cycle(
            fire=view.fire,
            out_source=view.out_source,
            out_desc=view.out_desc,
            in_ready=view.in_ready,
            head_valid=view.head_valid,
            credits_before=cred_before,
            credits_after=cred_after,
            rr_ptr_before=rr_before,
        )
    out: dict[str, Any] = {
        "config_id": spec.config_id,
        "n_heavy": spec.n_heavy,
        "policy": policy,
        "seed": seed,
        "cycles_executed": sess.cycle,
        **sess.metrics(),
    }
    if capture_trace:
        out["trace"] = sess.trace_events
    return out


def run_single_b3_acct_model(spec: v11m.WorkloadSpec, policy: str, seed: int) -> dict[str, Any]:
    model = v11m.make_model(policy, spec.n_src, spec.n_heavy, window=FAI_WINDOW)
    sess = B3AcctSession(spec, seed)
    while sess.has_more_cycles():
        ready, in_valid, in_desc, offers = sess.prepare_cycle()
        view = model.view(ready)
        model.commit(ready, in_valid, in_desc)
        sess.finish_cycle(
            ready=ready,
            offers=offers,
            fire=view.fire,
            out_source=view.out_source,
            out_desc=view.out_desc,
            in_ready=view.in_ready,
            head_valid=view.head_valid,
        )
    return {
        "config_id": spec.config_id,
        "total_heavy_p": spec.total_heavy_p,
        "policy": policy,
        "seed": seed,
        **sess.metrics(),
    }


def _ctrl_worker(args: tuple[CtrlSpec, str, int, bool]) -> dict[str, Any]:
    return run_single_ctrl_model(*args)


def _b3_worker(args: tuple[v11m.WorkloadSpec, str, int]) -> dict[str, Any]:
    return run_single_b3_acct_model(*args)


def summarize_ctrl(records: list[dict[str, Any]]) -> list[dict[str, Any]]:
    grouped: dict[tuple[str, str], list[dict[str, Any]]] = {}
    for r in records:
        grouped.setdefault((r["config_id"], r["policy"]), []).append(r)

    rows: list[dict[str, Any]] = []
    metric_keys = (
        "sp_p99",
        "fct_mean",
        "fct_p99",
        "hv_gap_max",
        "hv_gap_mean",
        "thr",
        "heavy_fires_total",
        "sparse_fires_total",
    )
    for spec in CTRL_SPECS:
        rr1_by_seed = {r["seed"]: r for r in grouped.get((spec.config_id, "RR1"), ())}
        for pol in RTL_POLICIES:
            grp = sorted(grouped.get((spec.config_id, pol), ()), key=lambda x: x["seed"])
            if not grp:
                continue
            entry: dict[str, Any] = {
                "config_id": spec.config_id,
                "n_heavy": spec.n_heavy,
                "policy": pol,
                "display_name": v11m.POLICY_DISPLAY_NAMES[pol],
                "n_seeds": len(grp),
                "total_bursts": sum(r["n_bursts"] for r in grp),
                "theory_rr1_ideal": 8.0 * (spec.n_heavy + 1),
                "theory_cgof_ideal": 4.0 * (spec.n_heavy + 2),
                "analytical_rr1_ctrl": 7.5 * spec.n_heavy + 8.5,
                "analytical_cgof_ctrl": 3.5 * spec.n_heavy + 8.5,
            }
            for mk in metric_keys:
                st = v11m.bootstrap_mean_ci(
                    [float(r[mk]) for r in grp],
                    rng_seed=v11m._det_seed("ctrl", spec.config_id, pol, mk, v11m.BOOTSTRAP_SEED),
                )
                entry[mk] = st["mean"]
                entry[f"{mk}_ci95_low"] = st["ci95_low"]
                entry[f"{mk}_ci95_high"] = st["ci95_high"]
            if rr1_by_seed:
                rr1_fct = float(fmean(rr1_by_seed[r["seed"]]["fct_mean"] for r in grp))
                entry["fct_speedup_vs_rr1"] = rr1_fct / max(entry["fct_mean"], 1e-12)
                entry["fct_pct_vs_rr1"] = 100.0 * (entry["fct_mean"] - rr1_fct) / max(rr1_fct, 1e-12)
            rows.append(entry)
    return rows


def summarize_b3_acct(records: list[dict[str, Any]]) -> list[dict[str, Any]]:
    grouped: dict[tuple[str, str], list[dict[str, Any]]] = {}
    for r in records:
        grouped.setdefault((r["config_id"], r["policy"]), []).append(r)

    b3_specs = [s for s in v11m.build_specs() if s.benchmark == "B3"]
    rows: list[dict[str, Any]] = []
    keys = (
        "heavy_generated",
        "heavy_admitted",
        "heavy_completed",
        "sparse_generated",
        "sparse_admitted",
        "sparse_completed",
        "total_fired",
        "heavy_bp_cycles",
        "heavy_bp_cycles_horizon",
        "sparse_bp_cycles",
        "max_fifo_occupancy",
        "max_heavy_fifo_occupancy",
        "max_sparse_fifo_occupancy",
        "max_outstanding_requests",
        "drain_cycles",
        "cycles_executed",
        "thr",
        "heavy_delivered_thr",
        "sparse_delivered_thr",
        "sp_p99",
        "fct_p99",
    )
    for spec in b3_specs:
        for pol in RTL_POLICIES:
            grp = sorted(grouped.get((spec.config_id, pol), ()), key=lambda x: x["seed"])
            if not grp:
                continue
            entry: dict[str, Any] = {
                "config_id": spec.config_id,
                "total_heavy_p": spec.total_heavy_p,
                "policy": pol,
                "display_name": v11m.POLICY_DISPLAY_NAMES[pol],
                "n_seeds": len(grp),
                "drain_completed_all": all(r["drain_completed"] for r in grp),
                "slo_pass_rate": float(fmean(1.0 if r["slo_pass"] else 0.0 for r in grp)),
            }
            for k in keys:
                entry[k] = float(fmean(r[k] for r in grp))
            entry["max_fifo_occupancy_peak"] = int(max(r["max_fifo_occupancy"] for r in grp))
            entry["max_outstanding_peak"] = int(max(r["max_outstanding_requests"] for r in grp))
            rows.append(entry)
    return rows


def linear_fit(xs: list[float], ys: list[float]) -> tuple[float, float]:
    mx, my = fmean(xs), fmean(ys)
    num = sum((x - mx) * (y - my) for x, y in zip(xs, ys))
    den = sum((x - mx) ** 2 for x in xs)
    slope = num / den
    intercept = my - slope * mx
    return slope, intercept


def verify_against_existing_v11_rtl(b3_records: list[dict[str, Any]]) -> dict[str, Any]:
    """Assert bit-exact parity of B3_ACCT replay against all 1,200 archived V11 B3 RTL JSONs."""
    checked = 0
    for rec in b3_records:
        cfg_rtl = {
            "Main": "main_n16",
            "RR10": "rr10_n16",
            "RR1": "rr1_n16",
            "CGOF (2:1, OF)": "cgof2_of_n16",
            "CGOF (2:1, RR)": "cgof2_rr_n16_stage2",
        }[rec["policy"]]
        p = V11_RTL_DIR / "full/results" / f"{rec['config_id']}_s{rec['seed']}_{cfg_rtl}.json"
        if not p.is_file():
            raise FileNotFoundError(f"Missing archived V11 B3 RTL result: {p}")
        archived = json.loads(p.read_text(encoding="utf-8"))
        for k in ("sp_p99", "fct_mean", "fct_p99", "hv_gap_max", "thr", "cycles_executed", "slo_pass"):
            if archived[k] != rec[k]:
                raise AssertionError(
                    f"Mismatch vs V11 archived B3 RTL {p.name} key={k}: "
                    f"acct={rec[k]!r} != rtl={archived[k]!r}"
                )
        checked += 1
    return {"v11_archived_b3_rtl_files_verified": checked, "max_diff": 0.0}


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out-dir", type=Path, default=DEFAULT_OUT_DIR)
    parser.add_argument("--jobs", type=int, default=8)
    args = parser.parse_args(argv)

    args.out_dir.mkdir(parents=True, exist_ok=True)

    trace_keys = {
        (f"B1_CTRL_H{h}", pol, 101)
        for h in (1, 4, 8)
        for pol in RTL_POLICIES
    }
    ctrl_tasks = [
        (spec, pol, seed, (spec.config_id, pol, seed) in trace_keys)
        for spec in CTRL_SPECS
        for pol in RTL_POLICIES
        for seed in FULL_SEEDS
    ]
    b3_specs = [s for s in v11m.build_specs() if s.benchmark == "B3"]
    b3_tasks = [
        (spec, pol, seed)
        for spec in b3_specs
        for pol in RTL_POLICIES
        for seed in FULL_SEEDS
    ]

    with ProcessPoolExecutor(max_workers=args.jobs) as pool:
        ctrl_results = list(pool.map(_ctrl_worker, ctrl_tasks))
        b3_results = list(pool.map(_b3_worker, b3_tasks))

    ctrl_traces = []
    ctrl_clean = []
    for rec in ctrl_results:
        if "trace" in rec:
            ctrl_traces.append(
                {
                    "config_id": rec["config_id"],
                    "n_heavy": rec["n_heavy"],
                    "policy": rec["policy"],
                    "seed": rec["seed"],
                    "events": rec.pop("trace"),
                }
            )
        ctrl_clean.append(rec)

    ctrl_summary = summarize_ctrl(ctrl_clean)
    b3_summary = summarize_b3_acct(b3_results)
    v11_parity = verify_against_existing_v11_rtl(b3_results)

    # Linear regression slopes/intercepts on B1_CTRL
    hs = [1.0, 2.0, 4.0, 8.0]
    fits = {}
    ctrl_by_id = {(r["config_id"], r["policy"]): r for r in ctrl_summary}
    for pol in RTL_POLICIES:
        ys = [ctrl_by_id[(f"B1_CTRL_H{int(h)}", pol)]["fct_mean"] for h in hs]
        slp, icp = linear_fit(hs, ys)
        fits[pol] = {"slope": slp, "intercept": icp, "fct_by_h": dict(zip([1, 2, 4, 8], ys))}

    v11m.write_json(
        {
            "suite": "v11_1_b1_ctrl_model",
            "seeds": FULL_SEEDS,
            "n_runs": len(ctrl_clean),
            "fits": fits,
            "summary": ctrl_summary,
            "records": ctrl_clean,
        },
        args.out_dir / "b1-ctrl-model.json",
    )
    v11m.write_json({"traces": ctrl_traces}, args.out_dir / "b1-ctrl-model-traces.json")
    v11m.write_json(
        {
            "suite": "v11_1_b3_acct_model",
            "seeds": FULL_SEEDS,
            "n_runs": len(b3_results),
            "v11_archived_rtl_parity": v11_parity,
            "summary": b3_summary,
            "records": b3_results,
        },
        args.out_dir / "b3-acct-model.json",
    )

    print(
        f"[v11.1-model] B1_CTRL={len(ctrl_clean)} runs, B3_ACCT={len(b3_results)} runs, "
        f"V11 archived RTL verified={v11_parity['v11_archived_b3_rtl_files_verified']}"
    )
    for pol in ("RR1", "CGOF (2:1, OF)", "CGOF (2:1, RR)", "Main", "RR10"):
        f = fits[pol]
        print(f"  FIT {pol:15s}: slope={f['slope']:6.3f} icp={f['intercept']:6.3f} H=[1,2,4,8]={[round(x,2) for x in f['fct_by_h'].values()]}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
