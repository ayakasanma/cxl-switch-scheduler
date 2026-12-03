#!/usr/bin/env python3
"""V7 literature controls using accepted switch models and read-only RTL evidence."""
from __future__ import annotations

import argparse
from collections import Counter, defaultdict, deque
from concurrent.futures import ProcessPoolExecutor, as_completed
from functools import lru_cache
import gzip
import hashlib
import json
from itertools import product
from pathlib import Path
import random
from statistics import fmean
import sys

sys.dont_write_bytecode = True
ROOT = Path(__file__).resolve().parents[1]
IMPL = ROOT / "artifacts/implementation"
OUT = IMPL / "v7-literature-controls-20261118-v2"
SUMMARY = ROOT / "docs/reviews/v7-literature-controls-20261118.json"
sys.path[:0] = [str(ROOT / folder) for folder in (
    "refc", "sim/common", "sim/performance", "sim/switch_top_fai")]

from cxl_model import fai_main_model
from cxl_model.diagnosis import DiagnosisScenario, IwrrSwitchModel, WrrSwitchModel
from cxl_model.experimental import ExperimentalSwitchModel
from cxl_model.fai_alg2_model import FaiAlg2SwitchModel, STABLE_HIGH, STABLE_LOW
from cxl_model.fai_main_model import FaiMainSwitchModel, HIGH
from cxl_model.fcfs_model import FcfsSwitchModel
from cxl_model.revision_baselines import BlissSwitchModel, FaiVariantSwitchModel
from cxl_model.rr_model import RrSwitchModel
from fai_stream import StreamProducers, StreamStats
from followup import Gaps
from hog_sparse import Traffic

TRAINED = tuple(range(529, 549))
CONFIRM = tuple(range(6201, 6221))
EXPLORE = tuple(range(6101, 6106))
SWITCH = tuple(range(7401, 7421))
SOURCES = range(4)
ALL_HIGH = ("H",) * 4
LHHH = ("L", "H", "H", "H")
W5M = 5_000_000
P1_CYCLES = 20_000
KNEE = ("FCFS", "RR1", "RR10", "Main", "CGOF (1:1)", "CGOF (2:1)")
POLICIES = (*KNEE, "BLISS-inspired")
P1 = ("Main_10_10", "Class_6_1", "WRR_1_2_2_2", "IWRR_1_2_2_2",
      "CGOF_1_2_2_2_OF", "CGOF_1_2_2_2_RR", "CGOF_2_4_4_4_OF", "CGOF_5_10_10_10_OF")
P1_HIGH = ("W1_1_1_1", "W2_2_2_2", "W5_5_5_5", "WRR_1_1_1_1", "RR10")
P4 = ("Main", "FAI-ImmBuf", "CGOF (1:1)", "CGOF (2:1)")
LOADS = (0.39, 0.66, 0.795, 0.84, 0.93)
INTERVALS = (64, 256, 1024, 2500, 10_000, 100_000_000)
STAGES = ("g2a", "a2f", "g2f")


class ClassSixOne(FaiVariantSwitchModel):
    def quota(self, cls):
        return 6 if cls == HIGH else 1


class ScaledCredit(ExperimentalSwitchModel):
    def __init__(self, scale, **kwargs):
        super().__init__(**kwargs)
        self.scale = scale

    def choice(self):
        choice = super().choice()
        if choice is not None and self._held_choice is None and not any(
            self.arrivals[source] and self.credits[source] > 0 for source in SOURCES
        ):
            return choice._replace(credits=tuple(value * self.scale for value in choice.credits))
        return choice


def allow_model_window(window):
    if window == 25_000 and window not in fai_main_model.FAI_SUPPORTED_WINDOWS:
        fai_main_model.FAI_SUPPORTED_WINDOWS = (*fai_main_model.FAI_SUPPORTED_WINDOWS, window)


def new_model(policy, window=W5M, initial=ALL_HIGH, clear_interval=10_000):
    allow_model_window(window)
    if policy == "FCFS":
        model = FcfsSwitchModel(4)
    elif policy in ("RR1", "RR10"):
        model = RrSwitchModel(4, quantum=10 if policy == "RR10" else 1)
    elif policy in ("Main", "Main_10_10"):
        model = FaiMainSwitchModel(4, window=window)
    elif policy == "FAI-ImmBuf":
        model = FaiAlg2SwitchModel(4, window=window)
    elif policy == "Class_6_1":
        model = ClassSixOne(4, window=window)
    elif policy == "BLISS-inspired":
        model = BlissSwitchModel(4, threshold=4, clear_interval=clear_interval)
    elif policy.startswith(("WRR_", "IWRR_")):
        cls = IwrrSwitchModel if policy.startswith("IWRR_") else WrrSwitchModel
        weights = (1, 1, 1, 1) if policy == "WRR_1_1_1_1" else (1, 2, 2, 2)
        model = cls(4, weights=weights)
    elif policy in KNEE[4:] + P1[4:] + P1_HIGH[:3]:
        weight = 1 if policy in ("CGOF (1:1)", *P1_HIGH[:3]) else 2
        scale = {"W2_2_2_2": 2, "W5_5_5_5": 5, "CGOF_2_4_4_4_OF": 2,
                 "CGOF_5_10_10_10_OF": 5}.get(policy, 1)
        options = dict(policy="CGOF", n_src=4, window=window, high_weight=weight,
                       ordering="eligible-round-robin" if policy.endswith("_RR") else "oldest-first")
        model = (ExperimentalSwitchModel(**options) if scale == 1 else ScaledCredit(scale, **options))
    else:
        raise ValueError(f"unknown policy {policy!r}")
    model.commit(rst_n=False)
    if initial != ALL_HIGH and hasattr(model, "cls"):
        model.cls = ([{"H": STABLE_HIGH, "L": STABLE_LOW}[state] for state in initial]
                     if isinstance(model, FaiAlg2SwitchModel) else list(initial))
    return model


def stats_hist(stat):
    return dict(**stat.as_dict(), histogram=stat.hist)


def gap_stats(gap):
    uncensored = [StreamStats(), StreamStats()]
    for kind in ("initial", "inter_service"):
        for target, source in zip(uncensored, gap.samples.get(kind, ())):
            for value, count in source.hist.items():
                target.hist[value] = target.hist.get(value, 0) + count
                target.count += count
                target.total += value * count
    return {name: stats_hist(stat) for name, stat in zip(("wall", "ready"), uncensored)}


def simulate(policy, seed, study, *, initial=ALL_HIGH, window=W5M, heavy_p=1.0,
             sparse_p=0.05, ready_p=0.9, heavy_work=20_000, horizon=None,
             saturated=False, isolated=False, burst=0, phase="staggered",
             roles=(0,), interval=None, observe_blacklist=False):
    model = new_model(policy, window, initial, interval or 10_000)
    official = Traffic(seed, 256) if interval is not None else None
    if official:
        model.since_clear = (2 * W5M - official.training) % interval
        horizon = official.end
    scenario = DiagnosisScenario(seed, n_src=4, window=window, windows=len(roles),
                                 heavy_work=heavy_work, heavy_p=heavy_p, sparse_p=sparse_p,
                                 ready_p=ready_p, heavy_sources=roles)
    producer = StreamProducers(4)
    queues = [deque() for _ in SOURCES]
    generated, accepted, fired, active = ([0] * 4 for _ in range(4))
    sparse_generated = [0] * 4
    gaps = [Gaps() for _ in SOURCES]
    sparse = {stage: StreamStats() for stage in STAGES}
    windows = defaultdict(StreamStats)
    boundaries = []
    blacklist_activations = [0] * 4
    arm_b_clears = all_blacklisted_cycles = all_blacklisted_sparse_fires = 0
    heavy_released = heavy_fired = cycle = 0
    completion = None
    ready_digest = hashlib.sha256()
    traffic_digest = hashlib.sha256()
    role_switch = len(roles) > 1
    profile_traces = study in ("p1-sparse", "p1-all-high", "p2")
    period = 128 * burst
    phase_rng = random.Random(f"v7-bursts:{seed}")
    offset = phase_rng.randrange(period // 3) if burst else 0
    offsets = [offset + (period * index // 3 if phase == "staggered" else 0)
               for index in SOURCES[:3]]
    if burst:
        horizon = 128 * 800
    if study == "p4a":
        assert horizon is None and roles == (0, 0, 1, 1)
    while True:
        generating = cycle < horizon if horizon is not None else heavy_fired < heavy_work
        if not generating and not producer.backlog() and not any(queues):
            break
        events = []
        heavy_source = scenario.heavy_source(cycle) if role_switch else 0
        if not generating:
            ready = 1
        elif official:
            events, ready = official.step(cycle)
        elif saturated:
            events = [(source, 4 * cycle + source) for source in SOURCES
                      if len(producer.pending[source]) < 256]
            ready = 1
        elif burst:
            ready = 1
            events = [(0, cycle * 128)]
            if not isolated:
                events.extend((source, cycle * 128 + source * 32 + index)
                              for source in SOURCES[1:] if cycle % period == offsets[source - 1]
                              for index in range(burst))
        else:
            ready = scenario.ready(cycle)
            before_release_end = heavy_released < heavy_work
            heavy_events = scenario.heavy_events(cycle, heavy_released)
            heavy_released += len(heavy_events)
            events = heavy_events if isolated else heavy_events + scenario.sparse_events(cycle)
            if profile_traces and before_release_end:
                if heavy_events:
                    traffic_digest.update(f"{cycle}:{heavy_events[0][1]}\n".encode())
                ready_digest.update(bytes((ready,)))
        for source, _ in events:
            generated[source] += 1
            if not saturated and source != heavy_source:
                sparse_generated[source] += 1
        producer.generate(cycle, events)
        offers = producer.offers()
        view = model.view(ready)
        observe = observe_blacklist and official.b_start <= cycle < official.b_end
        previous_blacklist = tuple(model.blacklist) if observe else ()
        edge = model.commit(ready, [source in offers for source in SOURCES],
                            [offers[source][1] if source in offers else 0 for source in SOURCES])
        fire_source = view.out_source if view.fire else None
        if observe:
            arm_b_clears += int(edge.cleared)
            if edge.blacklist_applied and not previous_blacklist[edge.blacklisted]:
                blacklist_activations[edge.blacklisted] += 1
            if all(previous_blacklist):
                all_blacklisted_cycles += 1
                all_blacklisted_sparse_fires += int(fire_source in SOURCES[1:])
        if fire_source is not None:
            generation, acceptance, descriptor = queues[fire_source].popleft()
            assert descriptor == view.out_desc
            fired[fire_source] += 1
            if generating:
                active[fire_source] += 1
            generation_heavy = (scenario.heavy_source(generation) if role_switch else 0)
            if saturated or fire_source == generation_heavy:
                heavy_fired += 1
                completion = cycle + 1 if horizon is not None or heavy_fired == heavy_work else None
            else:
                cohort = (official.cohort(generation) if official else
                          generation // window if role_switch else None)
                if not official or cohort in ("A", "B"):
                    for stage, value in zip(STAGES, (acceptance - generation, cycle - acceptance,
                                                      cycle - generation)):
                        sparse[stage].add(value)
                    if cohort is not None:
                        windows[cohort].add(cycle - generation)
        for source, offered in offers.items():
            if view.in_ready[source]:
                generation, descriptor = producer.accept(source, cycle)
                assert offered == (generation, descriptor)
                accepted[source] += 1
                queues[source].append((generation, cycle, descriptor))
        if not official:
            for source in (SOURCES if saturated or role_switch else (0,)):
                gaps[source].observe(view.head_valid[source], fire_source == source, ready,
                                     bool(queues[source]))
        if role_switch and (cycle + 1) % window == 0 and cycle < len(roles) * window:
            if isinstance(model, ExperimentalSwitchModel):
                boundary = edge.closing
            else:
                record = model.window_log[-1]
                boundary = dict(counts=record.b_close, total=record.s_close, evidence=record.evidence,
                                old_classes=record.old_classes, classes=model.classes())
            assert boundary is not None and sum(boundary["counts"]) == boundary["total"]
            boundaries.append(dict(boundary, closing_cycle=cycle))
        cycle += 1
        assert cycle <= (horizon or max(heavy_work * 4, 8 * window if role_switch else 0)) + 4 * heavy_work + 1024
    assert generated == accepted == fired
    assert producer.generated == producer.accepted == sum(fired)
    if horizon is None:
        assert heavy_fired == heavy_released == heavy_work
    if burst:
        assert sparse_generated == ([0] * 4 if isolated else [0, 800, 800, 800])
    if not official:
        assert sparse["g2f"].count == sum(sparse_generated)
    return dict(seed=seed, policy=policy, study=study, isolated=isolated, initial=initial,
                generated=generated, accepted=accepted, fired=fired, active_grants=active,
                grant_shares=[value / sum(active) for value in active],
                sparse_generated=sparse_generated, completion_cycle=completion, total_cycles=cycle,
                heavy_trace_sha256=traffic_digest.hexdigest(), ready_prefix_sha256=ready_digest.hexdigest(),
                sparse={stage: stats_hist(stat) for stage, stat in sparse.items()},
                heavy_gaps=[gap_stats(gap) for gap in gaps],
                windows={key: stats_hist(stat) for key, stat in windows.items()},
                boundaries=boundaries, final_classes=model.classes() if hasattr(model, "classes") else None,
                **(dict(traffic_sha256=official.sha256, clear_count=model.clears,
                        clear_interval=interval, warmup_window=official.window,
                        cadence_alignment_offset=(2 * W5M - official.training) % interval) if official else {}),
                **(dict(blacklist_observations=dict(
                    activations_by_source=blacklist_activations, clear_edges=arm_b_clears,
                    all_blacklisted_cycles=all_blacklisted_cycles,
                    all_blacklisted_sparse_fires=all_blacklisted_sparse_fires)) if observe_blacklist else {}))


def matrix():
    for policy, seed in product(P4, SWITCH):
        yield "p4a", policy, seed, dict(window=25_000, heavy_work=87_500, roles=(0, 0, 1, 1),
                                        heavy_p=0.8, sparse_p=0.02)
    for policy in P4:
        yield "p4a", policy, 7401, dict(window=W5M, heavy_work=17_500_000, roles=(0, 0, 1, 1),
                                        heavy_p=0.8, sparse_p=0.02)
    for interval, seed in product(INTERVALS, TRAINED):
        yield "p4b", "BLISS-inspired", seed, dict(interval=interval)
    for policy, seed in product(P1, CONFIRM):
        yield "p1-saturated", policy, seed, dict(initial=LHHH, horizon=P1_CYCLES, saturated=True)
        for isolated in (False, True):
            yield "p1-sparse", policy, seed, dict(initial=LHHH, horizon=P1_CYCLES, isolated=isolated)
    for policy, seed, isolated in product(P1_HIGH, CONFIRM, (False, True)):
        yield "p1-all-high", policy, seed, dict(horizon=P1_CYCLES, isolated=isolated)
    for policy, seed, initial, load, isolated in product(KNEE, (*EXPLORE, *CONFIRM),
                                                        (ALL_HIGH, LHHH), LOADS, (False, True)):
        yield "p2", policy, seed, dict(initial=initial, heavy_p=load, sparse_p=0.02, isolated=isolated)
    for policy, seed, burst, phase in product(POLICIES, TRAINED, (1, 4, 8, 16, 32),
                                              ("staggered", "synchronized")):
        yield "p3", policy, seed, dict(initial=LHHH, burst=burst, phase=phase, heavy_work=102_400)
    for policy in POLICIES:
        yield "p3-isolated", policy, TRAINED[0], dict(initial=LHHH, burst=1, isolated=True,
                                                        heavy_work=102_400)
    for interval, seed in product((10_000, 100_000_000), TRAINED):
        yield "p4b-observe", "BLISS-inspired", seed, dict(interval=interval, observe_blacklist=True)


def read(path):
    return json.loads(path.read_text(encoding="utf-8"))


def rel(path):
    return path.relative_to(ROOT).as_posix()


def digest(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def write(path, value, *, compact=False):
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_suffix(".tmp")
    temporary.write_text(json.dumps(value, sort_keys=True, allow_nan=False,
                                    indent=None if compact else 2,
                                    separators=(",", ":") if compact else None) + "\n", encoding="utf-8")
    temporary.replace(path)


def run_job(index, spec):
    study, policy, seed, options = spec
    path = OUT / "raw" / f"{study}-{index:05d}-s{seed}.json"
    if path.exists():
        record = read(path)
        assert record["spec"] == json.loads(json.dumps(spec))
    else:
        record = {"spec": spec, "result": simulate(policy, seed, study, **options)}
        write(path, record, compact=True)
    return path


@lru_cache
def bootstrap_draws(count, resamples, rng_seed):
    rng = random.Random(rng_seed)
    return tuple(tuple(rng.randrange(count) for _ in range(count)) for _ in range(resamples))


def mean_ci(values, resamples=10_000, rng_seed=20261118):
    values = tuple(values)
    if not values:
        return None
    mean = fmean(values)
    if min(values) == max(values):
        return dict(mean=mean, ci95=[mean, mean], n=len(values))
    samples = sorted(sum(values[index] for index in draw) / len(values)
                     for draw in bootstrap_draws(len(values), resamples, rng_seed))
    return dict(mean=mean, ci95=[samples[(resamples * 25 + 999) // 1000 - 1],
                                 samples[(resamples * 975 + 999) // 1000 - 1]], n=len(values))


def paired_ci(mixed, isolated, rng_seed=20261118):
    assert mixed.keys() == isolated.keys()
    return mean_ci((mixed[seed] - isolated[seed] for seed in sorted(mixed)), rng_seed=rng_seed)


def jain(values):
    return sum(values) ** 2 / (len(values) * sum(value ** 2 for value in values))


def source_record(path):
    return {"path": rel(path), "sha256": digest(path)}


def seed509_msq():
    audit = ROOT / "docs/experiments/main-sq/data/production_audit.json"
    record = read(audit)
    assert record["status"] == "PASS"
    trace = next(ROOT / item["path"] for item in record["inputs"]
                 if "p2_w5000000_seed509__main_sq_trace" in item["path"])
    assert source_record(trace) in record["inputs"]
    expected = next(row for row in record["results"] if row["policy"] == "FAI_MAIN")
    examples, high_run, ready_low = [], 0, 0
    with gzip.open(trace, "rt", encoding="utf-8") as stream:
        for line in stream:
            row = json.loads(line)
            if row["phase"] != "B":
                continue
            assert row["fire"]
            queued_high = sum(row["occ"][1:])
            if row["src"] == 0:
                high_run = 0
                ready_low += int(queued_high > 0)
            else:
                high_run += 1
                remaining = queued_high - 1 + (row["push"] & 0b1110).bit_count()
                if high_run == 10:
                    if remaining:
                        examples.append(dict(end_cycle=row["k"], remaining_high=remaining))
                    high_run = 0
                elif remaining == 0:
                    high_run = 0
    assert len(examples) == expected["class_visits"]["quota_exhaustions_with_high_pending"]
    assert examples[:5] == expected["class_visits"]["examples"]
    return dict(trace=source_record(trace), audit=source_record(audit),
                direct_g2f_p99=expected["actual_rtl"]["pooled"]["p99"],
                high_turns_expired_with_high_pending=len(examples),
                queued_high_distribution=dict(Counter(row["remaining_high"] for row in examples)),
                ready_low_while_high_wait=ready_low,
                occupancy_timing="High FIFO occupancy after the expiry edge, before the Low-fire edge",
                expiry_events=examples)


def mine_p0():
    revision = ROOT / "docs/final-report/generated/revision_v3_evidence_manifest.json"
    accepted = read(revision)
    base = ROOT / (".setup-logs/implementation/revision-20261024/queue-recovery/"
                   "prepared-20261024T0108Z/runs")
    names = {"FCFS": "FCFS", "RR1": "RR1", "RR10": "RR10", "MAIN": "Main",
             "ALG2": "FAI-ImmBuf", "BLISS": "BLISS-inspired", "INSIGHT_WINNER": "CGOF (2:1)"}
    rows = defaultdict(dict)
    for directory in ("core/00-n4-confirmation", "dac/01-insight-confirmation"):
        for path in sorted((base / directory / "attempt001/results").glob("*.json")):
            data = read(path)
            job = data["job"]
            name, seed = names[job["policy"]], job["seed"]
            assert data["status"] == "PASS" and seed not in rows[name]
            assert (job["n_src"], job["depth"], job["window"], job["training_cycles"]) == (4, 16, W5M, 2 * W5M)
            if name == "RR1":
                assert job["rr_quantum"] == 1
            row = dict(source_record(path), trace_sha256=data["trace_sha256"])
            for arm in ("A", "B"):
                stage = data["metrics"]["cohorts"][arm]["pooled_sparse"]["generation_to_fire"]
                target, cumulative = (99 * stage["count"] + 99) // 100, 0
                for value, count in sorted((int(key), count) for key, count in stage["histogram"].items()):
                    cumulative += count
                    if cumulative >= target:
                        row[arm] = value
                        assert value == stage["p99"]
                        break
            rows[name][seed] = row
    assert set(rows) == set(names.values())
    for name, seeds in rows.items():
        assert sorted(seeds) == list(TRAINED), (name, sorted(seeds))
        assert all(seeds[seed]["trace_sha256"] == rows["Main"][seed]["trace_sha256"] for seed in TRAINED)
    means = {name: {arm: mean_ci((row[arm] for row in seeds.values()), rng_seed=20261023)
                    for arm in ("A", "B")}
             for name, seeds in rows.items()}
    anchors = {"FCFS": (18.10, 33.45), "RR1": (2.00, 16.65), "RR10": (11.00, 17.70),
               "Main": (10.00, 21.05), "FAI-ImmBuf": (10.00, 21.35),
               "BLISS-inspired": (1.15, 33.00), "CGOF (2:1)": (1.10, 12.35)}
    assert all(tuple(means[name][arm]["mean"] for arm in ("A", "B")) == anchor
               for name, anchor in anchors.items())
    paired = {baseline: {name: {arm: paired_ci(
        {seed: rows[name][seed][arm] for seed in TRAINED},
        {seed: rows[baseline][seed][arm] for seed in TRAINED}, rng_seed=20261023) for arm in ("A", "B")}
        for name in rows if name != baseline} for baseline in ("Main", "FCFS", "RR10")}
    assert paired["FCFS"]["Main"]["B"]["ci95"] == [-13.25, -11.55]
    assert paired["RR10"]["Main"]["B"]["ci95"] == [2.25, 4.45]
    assert paired["Main"]["CGOF (2:1)"]["B"]["ci95"] == [-9.5, -7.9]
    arm_deltas = {name: paired_ci({seed: row["B"] for seed, row in seeds.items()},
                                 {seed: row["A"] for seed, row in seeds.items()},
                                 rng_seed=20261023) for name, seeds in rows.items()}

    primary = ROOT / "docs/ppa/primary-20261021-v2.json"
    alg2_path = ROOT / "docs/ppa/algorithm2-n4-20261021.json"
    improvement = ROOT / "docs/final-report/generated/improvement_evidence_manifest.json"
    hardware = read(improvement)
    ppa = read(primary)["cases"]
    area_names = {"fai-main": "Main", "fcfs": "FCFS", "rr": "RR10"}
    areas = {area_names[case["policy"]]: case["cell_area"] for case in ppa if case["N"] == 4}
    assert len(ppa) == 9 and all(case["rr_quantum"] == 10 for case in ppa if case["policy"] == "rr")
    areas.update({case["policy"]: float(case["area"]) for case in hardware["hardware"] if case["n"] == 4})
    alg2_areas = {row["policy"]: row["cell_area"] for row in read(alg2_path)["results"]}
    assert alg2_areas["fai-main"] == areas["Main"]
    areas["FAI-ImmBuf"] = alg2_areas["fai-alg2"]
    power_path = next(ROOT / name for name in accepted["inputs"]
                      if name.endswith("trained-power-results-20261026/analysis-output/analysis.json"))
    assert digest(power_path) == accepted["inputs"][rel(power_path)]
    power_names = {"fai-main": "Main", "fai_main": "Main", "fcfs": "FCFS", "rr": "RR10"}
    powers = defaultdict(dict)
    for row in read(power_path)["summaries"]:
        powers[power_names[row["policy"]]][row["arm"]] = float(row["statistics"]["total"]["mean_W"])
    normalized = {name: dict(area_percent_of_main=100 * (area / areas["Main"]),
                             power_percent_of_main={arm: 100 * (value / powers["Main"][arm])
                                                    for arm, value in powers[name].items()} or None)
                  for name, area in areas.items()}
    for name in ("RR1", "BLISS-inspired"):
        normalized[name] = dict(area_percent_of_main=None, power_percent_of_main=None)
    weights = {"FAI-inspired": (3, 1, 1, 1), "CGOF (1:1)": (1, 1, 1, 1),
               "CGOF (2:1)": (1, 2, 2, 2)}
    finite = {row["policy"]: row for row in hardware["finite_heavy"]}
    fairness = {}
    for row in hardware["fixed_class"]:
        name, shares = row["policy"], row["shares"]
        fairness["Main" if name == "FAI-inspired" else name] = dict(
            target_weights=weights[name], observed_grant_shares=shares,
            weighted_jain=jain([share / weight for share, weight in zip(shares, weights[name])]),
            raw_grant_jain=jain(shares),
            completion_ratio=mean_ci(run["completion_ratio"] for run in finite[name]["runs"]))
    msq = seed509_msq()
    return dict(summary=dict(arm_means=means, paired_deltas_by_baseline=paired,
                             paired_b_minus_a=arm_deltas,
                             bootstrap_rng_seed=20261023,
                             rr_status={"RR1": {"status": "Behavioral RTL confirmed",
                                                 "quantum": 1, "area": None, "sta": None, "power": None},
                                        "RR10": {"status": "Primary synthesized and power-measured RR baseline",
                                                 "quantum": 10}},
                             ppa_n4_normalized=normalized,
                             ppa_power_scope="Three exploratory seeds per policy and trained arm",
                             fairness_triad=fairness,
                             fairness_scope="MODEL_ONLY fixed-class grant shares and finite-Heavy completion pairs",
                             seed509_main_sq={key: value for key, value in msq.items()
                                              if key not in ("trace", "audit", "expiry_events")}),
                raw=dict(trained_rtl=rows, seed509_main_sq=msq, sources=[
                    source_record(path) for path in (revision, primary, alg2_path, improvement, power_path)]))


def existing_role_switch():
    rows = defaultdict(dict)
    for path in sorted((IMPL / "dynamic-role-switch-v2-confirm").glob("*seed*/role-switch-*.json")):
        data = read(path)
        seed = data["job"]["seed"]
        if seed not in SWITCH:
            continue
        assert data["status"] == "PASS" and data["evidence_kind"] == "MODEL_ONLY"
        lane, policy = data["lane"], data["policy"]
        row = dict(source_record(path), lane=lane, policy=policy,
                   completion_cycle=data["heavy"]["completion_cycle"],
                   sparse_g2f_p99=data["generation_roles"]["latency"]["sparse"]["generation_to_fire"]["p99_nearest_rank"],
                   boundaries=data["classifier"])
        rows[policy, lane][seed] = row
    summary, raw = {}, []
    for (policy, lane), seeds in sorted(rows.items()):
        assert sorted(seeds) == list(SWITCH)
        raw.append(dict(policy=policy, lane=lane, seeds=seeds))
        if lane != "mixed":
            continue
        isolated = rows[policy, "isolated"]
        summary[policy] = dict(
            evidence_kind="MODEL_ONLY",
            whole_run_sparse_g2f_p99=mean_ci(row["sparse_g2f_p99"] for row in seeds.values()),
            completion_delta=paired_ci({seed: row["completion_cycle"] for seed, row in seeds.items()},
                                       {seed: row["completion_cycle"] for seed, row in isolated.items()}),
            boundary_states=boundary_summary(seeds.values()),
            window_latency_histograms_available=False)
    return dict(summary=summary, raw=raw)


def boundary_summary(rows):
    states = defaultdict(Counter)
    for row in rows:
        for index, boundary in enumerate(row["boundaries"][:4]):
            states[f"W{index}"]["/".join(boundary["classes"])] += 1
    return states


def sparse_summary(rows):
    return {stage: mean_ci(row["sparse"][stage]["p99_nearest_rank"] for row in rows
                           if row["sparse"][stage]["count"]) for stage in STAGES}


def heavy_summary(rows, source=0):
    summary = {}
    for kind in ("wall", "ready"):
        maxima = [row["heavy_gaps"][source][kind]["max"] for row in rows]
        summary[f"{kind}_max"] = dict(mean_ci(maxima), max_over_seeds=max(maxima))
        summary[f"{kind}_p99_nearest_rank"] = mean_ci(
            row["heavy_gaps"][source][kind]["p99_nearest_rank"] for row in rows)
    return summary


def paired_rows(rows):
    mixed = {row["seed"]: row for row in rows if not row["isolated"]}
    isolated = {row["seed"]: row for row in rows if row["isolated"]}
    assert mixed.keys() == isolated.keys()
    for seed in mixed:
        assert all(mixed[seed][key] == isolated[seed][key]
                   for key in ("heavy_trace_sha256", "ready_prefix_sha256"))
    return mixed, isolated


def completion_summary(mixed, isolated):
    mixed_cycles = {seed: row["completion_cycle"] for seed, row in mixed.items()}
    isolated_cycles = {seed: row["completion_cycle"] for seed, row in isolated.items()}
    return dict(delta_completion_cycles=paired_ci(mixed_cycles, isolated_cycles),
                completion_ratio=mean_ci(mixed_cycles[seed] / isolated_cycles[seed] for seed in mixed))


def summarize(paths):
    groups = defaultdict(list)
    for path in paths:
        record = read(path)
        study, policy, seed, options = record["spec"]
        if study == "p2":
            key = (tuple(options["initial"]), options["heavy_p"], seed in CONFIRM)
        elif study == "p3":
            key = (options["burst"], options["phase"])
        elif study == "p4a":
            key = (options["window"],)
        elif study in ("p4b", "p4b-observe"):
            key = (options["interval"],)
        else:
            key = ()
        groups[study, policy, key].append(record["result"])
    bliss_anchor = {row["seed"]: row["windows"]["B"]["p99_nearest_rank"]
                    for row in groups["p4b", "BLISS-inspired", (10_000,)]}
    assert sorted(bliss_anchor) == list(TRAINED) and fmean(bliss_anchor.values()) == 33.0
    p1, p2, p3, p4a, p4b = [], [], [], [], []
    for (study, policy, key), rows in groups.items():
        if study == "p1-saturated":
            p1.append(dict(study=study, policy=policy,
                           grant_shares=[mean_ci(row["grant_shares"][source] for row in rows) for source in SOURCES],
                           heavy_gaps_by_source=[heavy_summary(rows, source) for source in SOURCES]))
        elif study in ("p1-sparse", "p1-all-high", "p2"):
            mixed, isolated = paired_rows(rows)
            entry = dict(study=study, policy=policy, mixed_sparse_p99=sparse_summary(mixed.values()),
                         mixed_heavy_gaps=heavy_summary(mixed.values()),
                         isolated_heavy_gaps=heavy_summary(isolated.values()),
                         **completion_summary(mixed, isolated))
            if study == "p2":
                initial, load, confirmation = key
                p2.append(dict(entry, panel="all-high" if initial == ALL_HIGH else "fixed-lhhh",
                               heavy_p=load, rho=round((load + 0.06) / 0.9, 2),
                               seed_group="confirmation" if confirmation else "exploration"))
            else:
                p1.append(dict(entry, mixed_grant_shares=[
                    mean_ci(row["grant_shares"][source] for row in mixed.values()) for source in SOURCES]))
        elif study == "p3":
            [baseline] = groups["p3-isolated", policy, ()]
            phase_pair = groups["p3", policy, (key[0], "staggered")]
            observed = {row["seed"]: row["sparse"]["g2f"]["p99_nearest_rank"] for row in rows}
            staggered = {row["seed"]: row["sparse"]["g2f"]["p99_nearest_rank"] for row in phase_pair}
            p3.append(dict(policy=policy, burst=key[0], phase=key[1], sparse_p99=sparse_summary(rows),
                           g2f_p99_delta_vs_staggered=paired_ci(observed, staggered),
                           heavy_gaps=heavy_summary(rows),
                           heavy_isolated_gaps=heavy_summary([baseline]),
                           **completion_summary({row["seed"]: row for row in rows},
                                                dict.fromkeys(observed, baseline))))
        elif study == "p4a":
            reference = groups["p4a", "Main", key]
            p4a.append(dict(policy=policy, window=key[0],
                            sparse_g2f_p99_by_generation_window={
                                f"W{index}": mean_ci(row["windows"][str(index)]["p99_nearest_rank"]
                                                     for row in rows) for index in SOURCES},
                            sparse_g2f_delta_vs_main={
                                f"W{index}": paired_ci(
                                    {row["seed"]: row["windows"][str(index)]["p99_nearest_rank"]
                                     for row in rows},
                                    {row["seed"]: row["windows"][str(index)]["p99_nearest_rank"]
                                     for row in reference}) for index in SOURCES},
                            boundary_states=boundary_summary(rows),
                            whole_run_sparse_g2f_p99=sparse_summary(rows)["g2f"]))
        elif study == "p4b":
            observed = {row["seed"]: row["windows"]["B"]["p99_nearest_rank"] for row in rows}
            entry = dict(clear_interval=key[0], arm_b_g2f_p99=mean_ci(observed.values()),
                         delta_vs_10000=paired_ci(observed, bliss_anchor))
            diagnostics = groups.get(("p4b-observe", policy, key))
            if diagnostics:
                assert {row["seed"]: row["windows"]["B"]["p99_nearest_rank"]
                        for row in diagnostics} == observed
                measurements = [row["blacklist_observations"] for row in diagnostics]
                entry["arm_b_blacklist_observations"] = dict(
                    mean_new_blacklists_by_source=[fmean(row["activations_by_source"][source]
                                                          for row in measurements) for source in SOURCES],
                    **{name: mean_ci(row[name] for row in measurements)
                       for name in ("clear_edges", "all_blacklisted_cycles", "all_blacklisted_sparse_fires")})
            p4b.append(entry)
    return dict(p1=dict(cycles=P1_CYCLES, measurement="fixed exposure then full drain",
                         equal_share_cgof_budgets={"W1_1_1_1": 1, "W2_2_2_2": 2, "W5_5_5_5": 5},
                         saturated_ready_p=1.0, intermittent_ready_p=0.9, rows=p1),
                p2=dict(heavy_work=20_000, sparse_p_per_source=0.02, ready_p=0.9,
                        completion="cycle count through final Heavy fire",
                        sparse_stop="mixed lane final Heavy fire, then complete all generated requests",
                        rows=p2),
                p3=dict(sparse_rate="1/128", sparse_work_per_source=800, exposure_cycles=102_400,
                        burst_timing="whole batch generation in one cycle every 128*B cycles",
                        classifier_start="Empty FIFOs with the trained L/H/H/H classification preset",
                        isolated_lane="One deterministic continuous-Heavy trajectory per policy, shared across seeds",
                        ready_p=1.0, rows=p3),
                p4=dict(role_switch=dict(roles=[0, 0, 1, 1], profile="near", heavy_p=0.8,
                                         sparse_p_per_source=0.02, ready_p=0.9, heavy_work_per_window=3.5,
                                         cohort="generation window through drain",
                                         w3_note="The second post-switch window ends at the settled boundary.",
                                         work_tail_note="The finite Heavy release can extend beyond W3.",
                                         rows=p4a),
                        bliss_cadence=dict(threshold=4, blacklist_on_consecutive_grant=6,
                                           anchor_rtl_arm_b_p99=33.0,
                                           replay="hog_sparse.Traffic W256 lead-in aligned to the W5M clear-clock phase",
                                           inference="The no-clear control tests whether periodic clears are necessary "
                                                     "for the high tail. It does not isolate the streak threshold.",
                                           rows=p4b)))


def frozen_sources():
    return {rel(path): digest(path) for path in (
        *sorted((ROOT / "refc/cxl_model").glob("*.py")),
        *(ROOT / name for name in (
            "sim/switch_top_fai/fai_stream.py", "sim/performance/followup.py",
            "sim/performance/hog_sparse.py", "sim/experimental/cgof_diagnosis_traffic.py",
            "scripts/run_v7_literature_controls.py", "scripts/test_v7_literature_controls.py",
        )))}


def check_production_overlap(paths, existing):
    baseline = {row["policy"]: row["seeds"][7401] for row in existing if row["lane"] == "mixed"}
    names = {"Main": "FAI-inspired", "CGOF (1:1)": "CGOF(1:1)", "CGOF (2:1)": "CGOF(2:1)"}
    checked = {}
    for path in paths:
        if not path.name.startswith("p4a-"):
            continue
        record = read(path)
        _, policy, seed, options = record["spec"]
        if options["window"] != W5M or policy not in names:
            continue
        assert seed == 7401
        raw = record["result"]
        accepted = baseline[names[policy]]
        assert raw["completion_cycle"] == accepted["completion_cycle"] + 1
        assert raw["sparse"]["g2f"]["p99_nearest_rank"] == accepted["sparse_g2f_p99"]
        assert [row["classes"] for row in raw["boundaries"]] == [
            row["classes"] for row in accepted["boundaries"][:4]]
        checked[policy] = dict(seed=seed, whole_run_sparse_g2f_p99=accepted["sparse_g2f_p99"],
                               completion_cycles=raw["completion_cycle"], boundary_matches=4)
    assert checked.keys() == names.keys()
    return checked


def main():
    args = argparse.ArgumentParser(description=__doc__)
    args.add_argument("--workers", type=int, default=8)
    args.add_argument("--compute-only", action="store_true")
    args = args.parse_args()
    sources = frozen_sources() if not args.compute_only else None
    pending = list(enumerate(matrix()))
    raw_paths = []
    with ProcessPoolExecutor(max_workers=args.workers) as pool:
        jobs = [pool.submit(run_job, index, spec) for index, spec in pending]
        if not args.compute_only:
            p0 = mine_p0()
            existing = existing_role_switch()
        for count, job in enumerate(as_completed(jobs), 1):
            raw_paths.append(job.result())
            if count % 100 == 0 or count == len(jobs):
                print(f"{count}/{len(jobs)} model runs", flush=True)
    if args.compute_only:
        return
    assert sources == frozen_sources()
    summary = summarize(sorted(raw_paths))
    summary["p0"] = p0["summary"]
    summary["p4"]["existing_confirmation"] = existing["summary"]
    summary["p4"]["production_overlap"] = check_production_overlap(raw_paths, existing["raw"])
    for study, raw in (("p0", p0["raw"]), ("p4-existing", existing["raw"])):
        path = OUT / f"{study}.json"
        write(path, raw)
        raw_paths.append(path)
    manifest = OUT / "manifest.json"
    write(manifest, dict(schema="cxl-v7-literature-controls-manifest-v2", workers=args.workers,
                         source_sha256=sources,
                         output_sha256={rel(path): digest(path) for path in raw_paths}))
    value = dict(schema="cxl-v7-literature-controls-v2", status="PASS", model_jobs=len(jobs),
                 model_evidence_kind="MODEL_ONLY", n_src=4, depth=16,
                 bootstrap={"resamples": 10_000, "unit": "seed", "method": "percentile nearest rank",
                            "model_rng_seed": 20261118},
                 manifest=source_record(manifest), **summary)
    assert len(json.dumps(value, separators=(",", ":")).encode()) < 300_000
    write(SUMMARY, value, compact=True)


if __name__ == "__main__":
    main()
