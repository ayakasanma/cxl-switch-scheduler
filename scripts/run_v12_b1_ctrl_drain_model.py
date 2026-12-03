#!/usr/bin/env python3
"""Reference-model replay of the matched B1_CTRL cohort with saturated Bulk tail drain."""
from __future__ import annotations

import argparse
from concurrent.futures import ProcessPoolExecutor
import hashlib
from itertools import product
from pathlib import Path
import random
from statistics import fmean
from struct import Struct
import sys

import run_v11_1_validation_model as prior


OUT = prior.ROOT / "artifacts/implementation/v12-b1-ctrl-drain-20261130"
MODEL_FILE = "b1-ctrl-drain-model-summary.json"
HORIZON = prior.B1_CTRL_HORIZON
BURSTS = 16
DRAIN_LIMIT = 512
POLICIES = prior.RTL_POLICIES
SEEDS = tuple(prior.FULL_SEEDS)
HEAVY_COUNTS = tuple(spec.n_heavy for spec in prior.CTRL_SPECS)
CASES = tuple(product(HEAVY_COUNTS, POLICIES, SEEDS))
METRICS = ("fct_mean", "fct_p99", "sp_p99", "hv_gap_max")
BOOTSTRAP_SEED = 20261130
FIT_RESAMPLES = 5_000
PINS = Struct("<HHB14s")
DESCRIPTOR_BYTES = 14


def pack_bits(bits):
    return sum(bool(bit) << index for index, bit in enumerate(bits))


class DrainSession(prior.CtrlSession):
    def __init__(self, heavy, seed):
        super().__init__(prior.CTRL_SPECS_BY_ID[f"B1_CTRL_H{heavy}"], seed)
        assert len(self.sparse_starts) == BURSTS and max(self.sparse_starts) < HORIZON
        self.bulk_mask = sum(1 << source for source in self.heavy_ids)
        self.pin_digest = hashlib.sha256()
        self.horizon_metrics = None

    def has_more_cycles(self):
        if self.cycle < HORIZON:
            return True
        if len(self.burst_fcts) == BURSTS:
            return False
        assert self.cycle < HORIZON + DRAIN_LIMIT, (
            self.spec.config_id, self.seed, self.cycle, len(self.burst_fcts)
        )
        return True

    def observe(self, valid_bits, ready_bits, head_bits, source, desc):
        assert valid_bits & self.bulk_mask == self.bulk_mask, ("Bulk offer", self.cycle)
        if self.cycle >= HORIZON:
            assert head_bits & self.bulk_mask == self.bulk_mask, ("Bulk backlog", self.cycle)
        fire = source != self.n_src
        assert fire == bool(head_bits), ("work conservation", self.cycle)
        self.pin_digest.update(PINS.pack(ready_bits, head_bits, source, desc.to_bytes(DESCRIPTOR_BYTES, "little")))
        self.finish_cycle(
            fire=fire, out_source=source, out_desc=desc,
            in_ready=[bool(ready_bits & (1 << index)) for index in range(self.n_src)],
            head_valid=[bool(head_bits & (1 << index)) for index in range(self.n_src)],
        )
        if self.cycle == HORIZON:
            self.horizon_metrics = self.metrics()

    def result(self, policy):
        assert len(self.burst_fcts) == BURSTS and not self.active_bursts
        assert self.per_host_fires[self.sparse_id] == BURSTS * self.spec.burst_size
        assert not self.queues[self.sparse_id] and not self.producers.pending[self.sparse_id]
        last_fire = max(self.sparse_starts) + self.burst_fcts[-1] - 1
        assert self.cycle == max(HORIZON, last_fire + 1)
        return {
            "config_id": self.spec.config_id, "n_heavy": self.n_heavy,
            "policy": policy, "seed": self.seed, "completed_bursts": len(self.burst_fcts),
            "cycles_executed": self.cycle, "extra_drain_cycles": self.cycle - HORIZON,
            "last_burst_completion_cycle": last_fire, "burst_release_cycles": list(self.sparse_starts),
            "burst_fcts": self.burst_fcts, "pin_trace_sha256": self.pin_digest.hexdigest(),
            "horizon_metrics": self.horizon_metrics, **self.metrics(),
        }


def replay(case):
    heavy, policy, seed = case
    session = DrainSession(heavy, seed)
    model = prior.make_ctrl_model(policy, session.n_src, heavy, session.initial_classes)
    while session.has_more_cycles():
        ready, valid, descs, _offers = session.prepare_cycle()
        view = model.view(ready)
        model.commit(ready, valid, descs)
        session.observe(
            pack_bits(valid), pack_bits(view.in_ready), pack_bits(view.head_valid),
            view.out_source if view.fire else session.n_src, view.out_desc if view.fire else 0,
        )
    return session.result(policy)


def summarize(records, evidence_kind):
    by_case = {(row["n_heavy"], row["policy"], row["seed"]): row for row in records}
    assert len(records) == len(by_case) == len(CASES) and by_case.keys() == set(CASES)
    assert all(row["completed_bursts"] == BURSTS for row in records)
    summary = []
    for heavy, policy in product(HEAVY_COUNTS, POLICIES):
        group = [by_case[heavy, policy, seed] for seed in SEEDS]
        extra = [row["extra_drain_cycles"] for row in group]
        entry = dict(n_heavy=heavy, config_id=group[0]["config_id"], policy=policy, n_seeds=len(group),
                     total_bursts=sum(row["completed_bursts"] for row in group),
                     extra_drain_cycles_mean=fmean(extra), extra_drain_cycles_max=max(extra))
        for metric in METRICS:
            stats = prior.v11m.bootstrap_mean_ci(
                [row[metric] for row in group],
                prior.v11m._det_seed(BOOTSTRAP_SEED, heavy, policy, metric),
            )
            entry[metric] = stats["mean"]
            for endpoint in ("ci95_low", "ci95_high"):
                entry[f"{metric}_{endpoint}"] = stats[endpoint]
        summary.append(entry)

    means = {(row["n_heavy"], row["policy"]): row["fct_mean"] for row in summary}
    fits = {}
    by_seed = {}
    for policy in POLICIES:
        ys = [means[heavy, policy] for heavy in HEAVY_COUNTS]
        slope, intercept = prior.linear_fit(HEAVY_COUNTS, ys)
        seed_points = [[by_case[heavy, policy, seed]["fct_mean"] for heavy in HEAVY_COUNTS] for seed in SEEDS]
        seed_slopes, seed_intercepts = zip(*(prior.linear_fit(HEAVY_COUNTS, values) for values in seed_points))
        by_seed[policy] = (seed_slopes, seed_intercepts)
        fits[policy] = dict(
            slope=slope, intercept=intercept,
            r2=r_squared(HEAVY_COUNTS, ys, slope, intercept),
            r2_per_seed=r_squared(HEAVY_COUNTS * len(SEEDS),
                                  [value for values in seed_points for value in values], slope, intercept),
            fct_by_h=dict(zip(map(str, HEAVY_COUNTS), ys)),
        )

    rng = random.Random(BOOTSTRAP_SEED)
    draws = [rng.choices(range(len(SEEDS)), k=len(SEEDS)) for _ in range(FIT_RESAMPLES)]
    rr1_slopes = bootstrap_coefficient(by_seed["RR1"][0], draws)
    for policy, fit in fits.items():
        slopes, intercepts = [bootstrap_coefficient(values, draws) for values in by_seed[policy]]
        fit["slope_reduction_vs_rr1_pct"] = reduction(fit["slope"], fits["RR1"]["slope"])
        for metric, samples in (
            ("slope", slopes), ("intercept", intercepts),
            ("slope_reduction_vs_rr1_pct", [reduction(value, baseline) for value, baseline in zip(slopes, rr1_slopes)]),
        ):
            ordered = sorted(samples)
            fit[f"{metric}_ci95_low"] = ordered[int(0.025 * FIT_RESAMPLES)]
            fit[f"{metric}_ci95_high"] = ordered[int(0.975 * FIT_RESAMPLES)]

    return {
        "suite": "B1_CTRL_DRAIN", "evidence_kind": evidence_kind, "seeds": SEEDS,
        "horizon": HORIZON, "warmup_cycles": prior.B1_CTRL_WARMUP, "block_cycles": prior.BLOCK_PERIOD,
        "burst_size": prior.BURST_SIZE, "bursts_per_run": BURSTS, "p_ready": 1.0,
        "max_extra_drain_cycles": DRAIN_LIMIT,
        "bootstrap_seed": BOOTSTRAP_SEED, "fit_bootstrap_resamples": FIT_RESAMPLES,
        "group_bootstrap_resamples": prior.v11m.BOOTSTRAP_RESAMPLES,
        "estimators": {
            "summary": "Mean of per-seed metrics, including nearest-rank per-seed p99s.",
            "fits": "OLS on H means. r2_per_seed uses residuals across all 80 equally weighted seed points.",
            "fit_bootstrap": "Percentile intervals with seed IDs resampled jointly across H and policies.",
        },
        "summary": summary, "fits": fits, "records": records,
    }


def r_squared(xs, ys, slope, intercept):
    mean_y = fmean(ys)
    return 1 - sum((value - (slope * heavy + intercept)) ** 2 for heavy, value in zip(xs, ys)) / sum(
        (value - mean_y) ** 2 for value in ys
    )


def bootstrap_coefficient(values, draws):
    return [fmean(values[index] for index in draw) for draw in draws]


def reduction(slope, rr1_slope):
    return 100 * (1 - slope / rr1_slope)


def source_hashes():
    modules = [Path(module.__file__).resolve() for module in sys.modules.copy().values()
               if getattr(module, "__file__", None)]
    paths = {path for path in modules if path.is_relative_to(prior.ROOT) and path.suffix == ".py"}
    return {path.relative_to(prior.ROOT).as_posix(): hashlib.sha256(path.read_bytes()).hexdigest()
            for path in sorted(paths)}


def run_model(jobs):
    inputs = source_hashes()
    records = []
    with ProcessPoolExecutor(max_workers=jobs) as pool:
        for row in pool.map(replay, CASES, chunksize=1):
            records.append(row)
            if len(records) % 50 == 0:
                print(f"Model {len(records)}/{len(CASES)} complete", flush=True)
    result = summarize(records, "PYTHON_MODEL")
    assert inputs == source_hashes(), "Model sources changed during execution"
    result["source_files"] = inputs
    prior.v11m.write_json(result, OUT / MODEL_FILE)
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--jobs", type=int, default=8)
    args = parser.parse_args()
    if args.jobs < 1:
        parser.error("--jobs must be positive")
    run_model(args.jobs)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
