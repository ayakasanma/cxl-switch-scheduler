#!/usr/bin/env python3
"""Reference-model workload suite and 20-seed N=16 evaluator for CXL Scheduler V11.

Provides shared deterministic workload drivers (`WorkloadSpec`, `WorkloadSession`)
for both pure-Python reference execution and Stage A cocotb Verilator verification:
  - B1 (4 configs): Multi-Heavy contention scaling (H in {1, 2, 4, 8})
  - B2 (5 configs): Closed-loop barrier-ed Sparse applications (H, T_comp)
  - B3 (12 configs): Joint SLO-constrained Heavy-load sweep (0.20..0.85, ready=0.90)

Produces reproducible JSON/CSV summaries and exact 6-seed parity checks against the
exploratory baseline under artifacts/implementation/v11-n16-rtl-20261129/.
"""
from __future__ import annotations

import argparse
from collections import deque
from concurrent.futures import ProcessPoolExecutor
import csv
from dataclasses import asdict, dataclass
import hashlib
import json
from pathlib import Path
import random
from statistics import fmean, stdev
import sys
from typing import Any

sys.dont_write_bytecode = True

ROOT = Path(__file__).resolve().parent.parent
for rel in ("refc", "sim/common", "sim/performance", "sim/switch_top_fai"):
    p = str(ROOT / rel)
    if p not in sys.path:
        sys.path.insert(0, p)

from cxl_model.experimental import ExperimentalSwitchModel  # noqa: E402
from cxl_model.fai_main_model import FaiMainSwitchModel  # noqa: E402
from cxl_model.rr_model import RrSwitchModel  # noqa: E402
from fai_stream import StreamProducers  # noqa: E402
from followup import Gaps  # noqa: E402

N_SRC = 16
FIFO_DEPTH = 16
FAI_WINDOW = 5_000_000
BURST_SIZE = 8
BLOCK_PERIOD = 1024

REPRO_SEEDS = list(range(101, 107))
FULL_SEEDS = list(range(101, 121))

SLO_SP_P99_LIMIT = 40.0
SLO_FCT_P99_LIMIT = 48.0

BOOTSTRAP_RESAMPLES = 10_000
BOOTSTRAP_SEED = 20261129

MODEL_POLICIES = (
    "Main",
    "RR10",
    "RR1",
    "CGOF (1:1, OF)",
    "CGOF (2:1, OF)",
    "CGOF (2:1, RR)",
)
RTL_POLICIES = (
    "Main",
    "RR10",
    "RR1",
    "CGOF (2:1, OF)",
    "CGOF (2:1, RR)",
)
POLICY_DISPLAY_NAMES = {
    "Main": "Main FAI",
    "RR10": "RR10",
    "RR1": "RR1",
    "CGOF (1:1, OF)": "CGOF (1:1, OF)",
    "CGOF (2:1, OF)": "CGOF (2:1, OF)",
    "CGOF (2:1, RR)": "Stage 2 CGOF (2:1, RR)",
}

B3_LOADS = (0.20, 0.30, 0.40, 0.45, 0.50, 0.55, 0.60, 0.65, 0.70, 0.75, 0.80, 0.85)


@dataclass(frozen=True)
class WorkloadSpec:
    """Immutable definition of one N=16 benchmark configuration."""

    config_id: str
    benchmark: str
    n_src: int
    n_heavy: int
    horizon: int
    ready_p: float
    burst_size: int = BURST_SIZE
    t_comp: int | None = None
    total_heavy_p: float | None = None
    drain_to_empty: bool = False


def build_specs() -> list[WorkloadSpec]:
    """Return the 21 ordered V11 N=16 benchmark configurations (4 B1 + 5 B2 + 12 B3)."""
    specs: list[WorkloadSpec] = []
    for n_heavy in (1, 2, 4, 8):
        specs.append(
            WorkloadSpec(
                config_id=f"B1_H{n_heavy}",
                benchmark="B1",
                n_src=N_SRC,
                n_heavy=n_heavy,
                horizon=8192,
                ready_p=1.0,
            )
        )
    for n_heavy, t_comp, horizon in (
        (1, 40, 12_000),
        (4, 60, 12_000),
        (8, 80, 12_000),
        (4, 300, 20_000),
        (8, 300, 20_000),
    ):
        specs.append(
            WorkloadSpec(
                config_id=f"B2_H{n_heavy}_T{t_comp}",
                benchmark="B2",
                n_src=N_SRC,
                n_heavy=n_heavy,
                horizon=horizon,
                ready_p=1.0,
                t_comp=t_comp,
            )
        )
    for load in B3_LOADS:
        specs.append(
            WorkloadSpec(
                config_id=f"B3_L{int(round(load * 100)):03d}",
                benchmark="B3",
                n_src=N_SRC,
                n_heavy=4,
                horizon=8192,
                ready_p=0.90,
                total_heavy_p=load,
                drain_to_empty=True,
            )
        )
    return specs


SPECS_BY_ID: dict[str, WorkloadSpec] = {s.config_id: s for s in build_specs()}


def make_model(policy: str, n_src: int, n_heavy: int, window: int = FAI_WINDOW):
    """Instantiate and reset the Python reference model for one policy and Heavy count."""
    if policy == "Main":
        model = FaiMainSwitchModel(n_src, window=window)
    elif policy == "RR10":
        model = RrSwitchModel(n_src, quantum=10)
    elif policy == "RR1":
        model = RrSwitchModel(n_src, quantum=1)
    elif policy == "CGOF (1:1, OF)":
        model = ExperimentalSwitchModel(
            n_src, policy="CGOF", window=window, high_weight=1, ordering="oldest-first"
        )
    elif policy == "CGOF (2:1, OF)":
        model = ExperimentalSwitchModel(
            n_src, policy="CGOF", window=window, high_weight=2, ordering="oldest-first"
        )
    elif policy == "CGOF (2:1, RR)":
        model = ExperimentalSwitchModel(
            n_src,
            policy="CGOF",
            window=window,
            high_weight=2,
            ordering="eligible-round-robin",
        )
    else:
        raise ValueError(f"Unsupported policy: {policy}")
    model.commit(rst_n=False)
    if hasattr(model, "cls"):
        model.cls = ["L"] * n_heavy + ["H"] * (n_src - n_heavy)
    return model


def percentile_nearest(values: list[int], pct: float) -> float:
    """Compute nearest-rank percentile identically to exploration baseline."""
    if not values:
        return 0.0
    ordered = sorted(values)
    rank = max(1, int((len(ordered) * pct + 99.999999) // 100))
    return float(ordered[min(len(ordered) - 1, rank - 1)])


def gap_max(g: Gaps) -> int:
    hist = g.samples["inter_service"][0].hist
    return max(hist) if hist else 0


class WorkloadSession:
    """Shared cycle-by-cycle workload stimulus and metric collector for Model and RTL.

    Maintains bit-identical RNG streams, producer queues, closed-loop barriers,
    inter-service gap trackers, and Eq. (1) classifier consistency checks.
    """

    def __init__(self, spec: WorkloadSpec, seed: int, capture_trace: bool = False) -> None:
        self.spec = spec
        self.seed = seed
        self.capture_trace = capture_trace
        self.n_src = spec.n_src
        self.n_heavy = spec.n_heavy
        self.producers = StreamProducers(spec.n_src)
        self.queues: list[deque[tuple[int, int]]] = [deque() for _ in range(spec.n_src)]
        self.heavy_gaps = [Gaps() for _ in range(spec.n_heavy)]
        self.heavy_fires = [0] * spec.n_heavy
        self.sparse_fires = [0] * spec.n_src
        self.total_fired = 0
        self.tag = 0
        self.cycle = 0
        self.trace_events: list[dict[str, Any]] = []

        self.active_bursts: list[deque[list[int]]] = [deque() for _ in range(spec.n_src)]
        self.burst_fcts: list[int] = []
        self.sparse_delays: list[int] = []
        self.completed_bursts = [0] * spec.n_src

        if spec.benchmark == "B1":
            rng = random.Random(f"b1:{seed}:{spec.n_src}:{spec.n_heavy}")
            self.sparse_starts: dict[int, list[int]] = {}
            blocks = spec.horizon // BLOCK_PERIOD
            for blk in range(blocks):
                for h in range(spec.n_heavy, spec.n_src):
                    cyc = blk * BLOCK_PERIOD + rng.randrange(BLOCK_PERIOD)
                    self.sparse_starts.setdefault(cyc, []).append(h)
        elif spec.benchmark == "B2":
            assert spec.t_comp is not None
            rng = random.Random(f"b2:{seed}:{spec.n_src}:{spec.n_heavy}:{spec.t_comp}")
            self.ready_rng = random.Random(f"b2r:{seed}:{spec.ready_p}")
            self.sp_think = [0] * spec.n_src
            self.sp_wait_rem = [0] * spec.n_src
            self.sp_burst_start = [0] * spec.n_src
            for h in range(spec.n_heavy, spec.n_src):
                self.sp_think[h] = rng.randrange(max(1, spec.t_comp + spec.burst_size))
        elif spec.benchmark == "B3":
            assert spec.total_heavy_p is not None
            self.h_rng = random.Random(f"b3h:{seed}:{spec.total_heavy_p}")
            self.r_rng = random.Random(f"b3r:{seed}")
            b_rng = random.Random(f"b3b:{seed}")
            self.per_heavy_p = spec.total_heavy_p / spec.n_heavy
            self.sparse_starts = {}
            blocks = spec.horizon // BLOCK_PERIOD
            for blk in range(blocks):
                for h in range(spec.n_heavy, spec.n_src):
                    cyc = blk * BLOCK_PERIOD + b_rng.randrange(BLOCK_PERIOD)
                    self.sparse_starts.setdefault(cyc, []).append(h)
        else:
            raise ValueError(f"Unsupported benchmark: {spec.benchmark}")

    def has_more_cycles(self) -> bool:
        if self.cycle < self.spec.horizon:
            return True
        if self.spec.drain_to_empty:
            return bool(self.producers.backlog() or any(self.queues))
        return False

    def prepare_cycle(self) -> tuple[bool, list[bool], list[int], dict[int, tuple[int, int]]]:
        """Advance arrivals and return `(ready, in_valid, in_desc, offers)` for current cycle."""
        cyc = self.cycle
        measuring = cyc < self.spec.horizon
        new: list[tuple[int, int]] = []

        if self.spec.benchmark == "B1":
            for h in range(self.n_heavy):
                if len(self.producers.pending[h]) < 2:
                    new.append((h, self.tag))
                    self.tag += 1
            for h in self.sparse_starts.get(cyc, ()):
                self.active_bursts[h].append([cyc, self.spec.burst_size])
                for _ in range(self.spec.burst_size):
                    new.append((h, self.tag))
                    self.tag += 1
            ready = True
        elif self.spec.benchmark == "B2":
            for h in range(self.n_heavy):
                if len(self.producers.pending[h]) < 2:
                    new.append((h, self.tag))
                    self.tag += 1
            for h in range(self.n_heavy, self.n_src):
                if self.sp_wait_rem[h] == 0:
                    if self.sp_think[h] == 0:
                        self.sp_wait_rem[h] = self.spec.burst_size
                        self.sp_burst_start[h] = cyc
                        for _ in range(self.spec.burst_size):
                            new.append((h, self.tag))
                            self.tag += 1
                    else:
                        self.sp_think[h] -= 1
            ready = True if self.spec.ready_p >= 1.0 else (self.ready_rng.random() < self.spec.ready_p)
        else:  # B3
            if measuring:
                for h in range(self.n_heavy):
                    if self.h_rng.random() < self.per_heavy_p:
                        new.append((h, self.tag))
                        self.tag += 1
                for h in self.sparse_starts.get(cyc, ()):
                    self.active_bursts[h].append([cyc, self.spec.burst_size])
                    for _ in range(self.spec.burst_size):
                        new.append((h, self.tag))
                        self.tag += 1
            ready = self.r_rng.random() < self.spec.ready_p

        if new:
            self.producers.generate(cyc, new)

        offers = self.producers.offers()
        in_valid = [h in offers for h in range(self.n_src)]
        in_desc = [offers[h][1] if h in offers else 0 for h in range(self.n_src)]
        return ready, in_valid, in_desc, offers

    def finish_cycle(
        self,
        ready: bool,
        offers: dict[int, tuple[int, int]],
        fire: bool,
        out_source: int,
        out_desc: int,
        in_ready: list[bool],
        head_valid: list[bool],
    ) -> None:
        """Consume pre-edge firing/acceptance signals and advance cycle counter."""
        cyc = self.cycle
        measuring = cyc < self.spec.horizon
        fire_host = out_source if fire else None

        if fire_host is not None:
            gen_cyc, exp_desc = self.queues[fire_host].popleft()
            if exp_desc != out_desc:
                raise AssertionError(
                    f"{self.spec.config_id} seed={self.seed} cyc={cyc} "
                    f"host={fire_host}: exp desc {exp_desc} != {out_desc}"
                )
            self.total_fired += 1
            if self.spec.benchmark == "B1":
                if fire_host < self.n_heavy:
                    self.heavy_fires[fire_host] += 1
                else:
                    self.sparse_fires[fire_host] += 1
                    self.sparse_delays.append(cyc - gen_cyc)
                    burst = self.active_bursts[fire_host][0]
                    burst[1] -= 1
                    if burst[1] == 0:
                        self.burst_fcts.append((cyc + 1) - burst[0])
                        self.active_bursts[fire_host].popleft()
            elif self.spec.benchmark == "B2":
                assert self.spec.t_comp is not None
                if fire_host < self.n_heavy:
                    self.heavy_fires[fire_host] += 1
                else:
                    self.sparse_fires[fire_host] += 1
                    self.sparse_delays.append(cyc - gen_cyc)
                    self.sp_wait_rem[fire_host] -= 1
                    if self.sp_wait_rem[fire_host] == 0:
                        self.completed_bursts[fire_host] += 1
                        self.burst_fcts.append((cyc + 1) - self.sp_burst_start[fire_host])
                        self.sp_think[fire_host] = self.spec.t_comp
            else:  # B3
                if fire_host < self.n_heavy:
                    self.heavy_fires[fire_host] += 1
                else:
                    self.sparse_fires[fire_host] += 1
                    self.sparse_delays.append(cyc - gen_cyc)
                    burst = self.active_bursts[fire_host][0]
                    burst[1] -= 1
                    if burst[1] == 0:
                        self.burst_fcts.append((cyc + 1) - burst[0])
                        self.active_bursts[fire_host].popleft()

        for h, offered in offers.items():
            if in_ready[h]:
                self.producers.accept(h, cyc)
                self.queues[h].append(offered)

        if measuring:
            for h in range(self.n_heavy):
                self.heavy_gaps[h].observe(head_valid[h], fire_host == h, ready, bool(self.queues[h]))

        if self.capture_trace and len(self.trace_events) < 400:
            if self.spec.benchmark != "B2" or (cyc < 350 or 900 <= cyc < 1050):
                self.trace_events.append(
                    {
                        "cycle": cyc,
                        "fire_host": fire_host,
                        "ready": int(ready),
                        "q_depths": [len(q) for q in self.queues],
                    }
                )

        self.cycle += 1

    def metrics(self) -> dict[str, Any]:
        """Compute canonical scalar metrics for the finished workload run."""
        gaps = [gap_max(g) for g in self.heavy_gaps]
        hv_gap_max = float(max(gaps)) if gaps else 0.0
        hv_gap_mean = float(fmean(gaps)) if gaps else 0.0
        hv_fires_total = sum(self.heavy_fires)
        sp_bursts_total = sum(self.completed_bursts[self.n_heavy :])

        if self.spec.benchmark == "B1":
            total_fires = hv_fires_total + sum(self.sparse_fires)
            heavy_down_ok = all(self.n_src * hf > total_fires for hf in self.heavy_fires)
            sparse_up_ok = all(
                10 * self.n_src * self.sparse_fires[h] < 3 * total_fires
                for h in range(self.n_heavy, self.n_src)
            )
            return {
                "sp_p99": percentile_nearest(self.sparse_delays, 99),
                "fct_mean": float(fmean(self.burst_fcts)) if self.burst_fcts else 0.0,
                "fct_p99": percentile_nearest(self.burst_fcts, 99),
                "hv_gap_max": hv_gap_max,
                "hv_gap_mean": hv_gap_mean,
                "thr": float(self.total_fired / max(1, self.cycle)),
                "cls_consistent": bool(heavy_down_ok and sparse_up_ok),
            }

        if self.spec.benchmark == "B2":
            assert self.spec.t_comp is not None
            alone_hv_rate = self.spec.ready_p
            alone_sp_rate = 1.0 / (self.spec.t_comp + self.spec.burst_size / self.spec.ready_p)
            hv_norm = [(self.heavy_fires[h] / self.spec.horizon) / alone_hv_rate for h in range(self.n_heavy)]
            sp_norm = [
                (self.completed_bursts[h] / self.spec.horizon) / alone_sp_rate
                for h in range(self.n_heavy, self.n_src)
            ]
            all_norm = hv_norm + sp_norm
            ws = float(sum(all_norm))
            hs = float(self.n_src / sum(1.0 / max(x, 1e-12) for x in all_norm))
            total_fires = hv_fires_total + sp_bursts_total * self.spec.burst_size
            heavy_down_ok = all(self.n_src * hf > total_fires for hf in self.heavy_fires)
            sparse_up_ok = all(
                10 * self.n_src * (self.completed_bursts[h] * self.spec.burst_size) < 3 * total_fires
                for h in range(self.n_heavy, self.n_src)
            )
            return {
                "sp_p99": percentile_nearest(self.sparse_delays, 99),
                "fct_mean": float(fmean(self.burst_fcts)) if self.burst_fcts else 0.0,
                "fct_p99": percentile_nearest(self.burst_fcts, 99),
                "hv_gap_max": hv_gap_max,
                "hv_gap_mean": hv_gap_mean,
                "sp_bursts": float(sp_bursts_total),
                "hv_fires": float(hv_fires_total),
                "ws": ws,
                "hs": hs,
                "sp_speedup_avg": float(fmean(sp_norm)),
                "hv_speedup_avg": float(fmean(hv_norm)),
                "thr": float(self.total_fired / max(1, self.cycle)),
                "cls_consistent": bool(heavy_down_ok and sparse_up_ok),
            }

        # B3
        total_fires = max(1, self.total_fired)
        heavy_down_ok = all(self.n_src * hf > total_fires for hf in self.heavy_fires)
        sparse_up_ok = all(
            10 * self.n_src * self.sparse_fires[h] < 3 * total_fires
            for h in range(self.n_heavy, self.n_src)
        )
        sp_p99 = percentile_nearest(self.sparse_delays, 99)
        fct_p99 = percentile_nearest(self.burst_fcts, 99)
        return {
            "sp_p99": sp_p99,
            "fct_mean": float(fmean(self.burst_fcts)) if self.burst_fcts else 0.0,
            "fct_p99": fct_p99,
            "hv_gap_max": hv_gap_max,
            "hv_gap_mean": hv_gap_mean,
            "thr": float(self.total_fired / max(1, self.cycle)),
            "cycles_executed": int(self.cycle),
            "slo_pass": bool(sp_p99 <= SLO_SP_P99_LIMIT and fct_p99 <= SLO_FCT_P99_LIMIT),
            "cls_consistent": bool(heavy_down_ok and sparse_up_ok),
        }


def run_single_model(
    spec: WorkloadSpec, policy: str, seed: int, capture_trace: bool = False
) -> dict[str, Any]:
    """Run one `(WorkloadSpec, policy, seed)` pair against the Python reference model."""
    model = make_model(policy, spec.n_src, spec.n_heavy, window=FAI_WINDOW)
    session = WorkloadSession(spec, seed, capture_trace=capture_trace)
    while session.has_more_cycles():
        ready, in_valid, in_desc, offers = session.prepare_cycle()
        view = model.view(ready)
        model.commit(ready, in_valid, in_desc)
        session.finish_cycle(
            ready=ready,
            offers=offers,
            fire=view.fire,
            out_source=view.out_source,
            out_desc=view.out_desc,
            in_ready=view.in_ready,
            head_valid=view.head_valid,
        )
    out = {
        "config_id": spec.config_id,
        "benchmark": spec.benchmark,
        "policy": policy,
        "seed": seed,
        "cycles_executed": session.cycle,
        "in_v11_primary_rtl": policy in RTL_POLICIES,
        **session.metrics(),
    }
    if capture_trace:
        out["trace"] = session.trace_events
    return out


def _model_worker(args: tuple[WorkloadSpec, str, int, bool]) -> dict[str, Any]:
    return run_single_model(*args)


def _det_seed(*parts: object) -> int:
    """Return a deterministic 32-bit seed independent of PYTHONHASHSEED."""
    payload = "|".join(str(p) for p in parts).encode("utf-8")
    return int.from_bytes(hashlib.sha256(payload).digest()[:4], "big")


def bootstrap_mean_ci(values: list[float], rng_seed: int) -> dict[str, float]:
    """Return mean, sample std, and 95% bootstrap CI over `values`."""
    n = len(values)
    mean_v = float(fmean(values)) if n else 0.0
    std_v = float(stdev(values)) if n > 1 else 0.0
    if n <= 1:
        return {"mean": mean_v, "std": std_v, "ci95_low": mean_v, "ci95_high": mean_v}
    rng = random.Random(rng_seed)
    boots = sorted(
        sum(values[rng.randrange(n)] for _ in range(n)) / n for _ in range(BOOTSTRAP_RESAMPLES)
    )
    return {
        "mean": mean_v,
        "std": std_v,
        "ci95_low": float(boots[int(0.025 * BOOTSTRAP_RESAMPLES)]),
        "ci95_high": float(boots[int(0.975 * BOOTSTRAP_RESAMPLES)]),
    }


def summarize_records(records: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """Aggregate per-seed records by `(config_id, policy)` with 95% bootstrap CIs and paired RR1 deltas."""
    grouped: dict[tuple[str, str], list[dict[str, Any]]] = {}
    for rec in records:
        grouped.setdefault((rec["config_id"], rec["policy"]), []).append(rec)

    specs_order = build_specs()
    rows: list[dict[str, Any]] = []
    metric_keys = ("sp_p99", "fct_mean", "fct_p99", "hv_gap_max", "hv_gap_mean", "ws", "hs", "sp_bursts", "hv_fires", "thr")

    for spec in specs_order:
        rr1_by_seed = {
            r["seed"]: r for r in grouped.get((spec.config_id, "RR1"), ())
        }
        for pol in MODEL_POLICIES:
            group = sorted(grouped.get((spec.config_id, pol), ()), key=lambda x: x["seed"])
            if not group:
                continue
            entry: dict[str, Any] = {
                "config_id": spec.config_id,
                "benchmark": spec.benchmark,
                "n_heavy": spec.n_heavy,
                "t_comp": spec.t_comp,
                "total_heavy_p": spec.total_heavy_p,
                "policy": pol,
                "display_name": POLICY_DISPLAY_NAMES[pol],
                "in_v11_primary_rtl": pol in RTL_POLICIES,
                "n_seeds": len(group),
                "cls_consistent_all": all(bool(r["cls_consistent"]) for r in group),
                "cycles_mean": float(fmean(r["cycles_executed"] for r in group)),
            }
            for mk in metric_keys:
                if mk in group[0]:
                    stats = bootstrap_mean_ci(
                        [float(r[mk]) for r in group],
                        rng_seed=_det_seed(spec.config_id, pol, mk, BOOTSTRAP_SEED),
                    )
                    entry[mk] = stats["mean"]
                    entry[f"{mk}_std"] = stats["std"]
                    entry[f"{mk}_ci95_low"] = stats["ci95_low"]
                    entry[f"{mk}_ci95_high"] = stats["ci95_high"]
            if "slo_pass" in group[0]:
                entry["slo_pass_rate"] = float(fmean(1.0 if r["slo_pass"] else 0.0 for r in group))
                entry["slo_mean_pass"] = bool(
                    entry["sp_p99"] <= SLO_SP_P99_LIMIT and entry["fct_p99"] <= SLO_FCT_P99_LIMIT
                )
            if rr1_by_seed:
                matched = [r for r in group if r["seed"] in rr1_by_seed]
                if matched:
                    deltas_fct = [float(rr1_by_seed[r["seed"]]["fct_mean"] - r["fct_mean"]) for r in matched]
                    d_stats = bootstrap_mean_ci(
                        deltas_fct,
                        rng_seed=_det_seed(spec.config_id, pol, "delta_rr1_fct", BOOTSTRAP_SEED),
                    )
                    entry["rr1_minus_pol_fct_mean"] = d_stats["mean"]
                    entry["rr1_minus_pol_fct_ci95_low"] = d_stats["ci95_low"]
                    entry["rr1_minus_pol_fct_ci95_high"] = d_stats["ci95_high"]
                    rr1_fct = float(fmean(rr1_by_seed[r["seed"]]["fct_mean"] for r in matched))
                    entry["fct_speedup_vs_rr1"] = rr1_fct / max(entry["fct_mean"], 1e-12)
            rows.append(entry)
    return rows


def write_summary_csv(rows: list[dict[str, Any]], path: Path) -> None:
    fields = [
        "config_id",
        "benchmark",
        "n_heavy",
        "t_comp",
        "total_heavy_p",
        "policy",
        "in_v11_primary_rtl",
        "n_seeds",
        "sp_p99",
        "sp_p99_ci95_low",
        "sp_p99_ci95_high",
        "fct_mean",
        "fct_mean_ci95_low",
        "fct_mean_ci95_high",
        "fct_p99",
        "hv_gap_max",
        "ws",
        "hs",
        "sp_bursts",
        "thr",
        "slo_pass_rate",
        "slo_mean_pass",
        "fct_speedup_vs_rr1",
        "cls_consistent_all",
    ]
    with path.open("w", encoding="utf-8", newline="\n") as fh:
        writer = csv.DictWriter(fh, fieldnames=fields, extrasaction="ignore")
        writer.writeheader()
        for row in rows:
            writer.writerow({k: row.get(k, "") for k in fields})


def run_suite(
    specs: list[WorkloadSpec],
    policies: tuple[str, ...],
    seeds: list[int],
    jobs: int,
    trace_keys: set[tuple[str, str, int]] | None = None,
) -> tuple[list[dict[str, Any]], list[dict[str, Any]]]:
    trace_keys = trace_keys or set()
    tasks = [
        (spec, pol, seed, (spec.config_id, pol, seed) in trace_keys)
        for spec in specs
        for pol in policies
        for seed in seeds
    ]
    if jobs > 1:
        with ProcessPoolExecutor(max_workers=jobs) as pool:
            results = list(pool.map(_model_worker, tasks))
    else:
        results = [_model_worker(t) for t in tasks]

    traces: list[dict[str, Any]] = []
    clean_records: list[dict[str, Any]] = []
    for rec in results:
        if "trace" in rec:
            traces.append(
                {
                    "config_id": rec["config_id"],
                    "policy": rec["policy"],
                    "seed": rec["seed"],
                    "events": rec.pop("trace"),
                }
            )
        clean_records.append(rec)
    return clean_records, traces


def write_json(data: Any, path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8", newline="\n")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repro-6seeds", action="store_true", help="Run 6-seed parity suite (seeds 101..106)")
    parser.add_argument("--full-20seeds", action="store_true", help="Run 20-seed V11 suite (seeds 101..120)")
    parser.add_argument(
        "--out-dir",
        type=Path,
        default=ROOT / "artifacts/implementation/v11-n16-rtl-20261129",
    )
    parser.add_argument("--jobs", type=int, default=8)
    args = parser.parse_args()

    if not args.repro_6seeds and not args.full_20seeds:
        args.repro_6seeds = True
        args.full_20seeds = True

    specs = build_specs()
    args.out_dir.mkdir(parents=True, exist_ok=True)

    if args.repro_6seeds:
        repro_records, _ = run_suite(specs, MODEL_POLICIES, REPRO_SEEDS, args.jobs)
        repro_summary = summarize_records(repro_records)
        write_json(
            {
                "suite": "v11_repro_6seeds_model",
                "seeds": REPRO_SEEDS,
                "n_configs": len(specs),
                "n_policies": len(MODEL_POLICIES),
                "n_runs": len(repro_records),
                "summary": repro_summary,
                "records": repro_records,
            },
            args.out_dir / "repro-6seeds-model.json",
        )
        print(f"[repro-6seeds] completed {len(repro_records)} model runs", flush=True)

    if args.full_20seeds:
        trace_keys = {
            ("B1_H8", pol, 101)
            for pol in RTL_POLICIES
        } | {
            ("B2_H4_T300", pol, 101)
            for pol in ("RR1", "CGOF (2:1, OF)", "CGOF (2:1, RR)")
        } | {
            ("B3_L080", pol, 101)
            for pol in ("RR1", "CGOF (2:1, OF)", "CGOF (2:1, RR)")
        }
        records, traces = run_suite(specs, MODEL_POLICIES, FULL_SEEDS, args.jobs, trace_keys=trace_keys)
        summary = summarize_records(records)
        write_json(
            {
                "suite": "v11_full_20seeds_model",
                "seeds": FULL_SEEDS,
                "n_configs": len(specs),
                "n_policies": len(MODEL_POLICIES),
                "n_runs": len(records),
                "specs": [asdict(s) for s in specs],
                "records": records,
            },
            args.out_dir / "model-20seeds.json",
        )
        write_json(
            {
                "suite": "v11_full_20seeds_summary",
                "seeds": FULL_SEEDS,
                "primary_rtl_policies": list(RTL_POLICIES),
                "summary": summary,
            },
            args.out_dir / "model-summary.json",
        )
        write_summary_csv(summary, args.out_dir / "model-summary.csv")
        write_json({"traces": traces}, args.out_dir / "model-traces.json")
        print(
            f"[full-20seeds] completed {len(records)} model runs ({len(summary)} summary rows)",
            flush=True,
        )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
