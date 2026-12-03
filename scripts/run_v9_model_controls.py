#!/usr/bin/env python3
"""MODEL_ONLY V9 control experiments (E1 drain/synchrony + E2 N4 burst matched-share).

Reuses the existing unmodified switch models and traffic helpers without changing
any RTL, reference models, or frozen V7/V8 evidence.
"""
from __future__ import annotations

import argparse
from collections import defaultdict, deque
from concurrent.futures import ProcessPoolExecutor, as_completed
from functools import lru_cache
import hashlib
import json
from pathlib import Path
import random
from statistics import fmean
import subprocess
import sys

sys.dont_write_bytecode = True

ROOT = Path(__file__).resolve().parents[1]
OUT_DIR = ROOT / "artifacts/implementation/v9-model-controls-20261128"
HOLDOUT_PATH = ROOT / ".setup-logs/implementation/cgof-n-screen-20261119/holdout-results.json"
HOLDOUT_SHA256 = "956ce95f07a151fc8e6e1c3b55d18f0610a9ccec411146362e74cc1785a8d1fd"

sys.path[:0] = [
    str(ROOT / folder)
    for folder in ("refc", "sim/common", "sim/performance", "sim/switch_top_fai")
]

from cxl_model.diagnosis import IwrrSwitchModel, WrrSwitchModel  # noqa: E402
from cxl_model.experimental import ExperimentalSwitchModel  # noqa: E402
from cxl_model.fai_main_model import FaiMainSwitchModel, HIGH  # noqa: E402
from cxl_model.revision_baselines import FaiVariantSwitchModel  # noqa: E402
from cxl_model.rr_model import RrSwitchModel  # noqa: E402
from fai_stream import StreamProducers, StreamStats  # noqa: E402
from followup import Gaps  # noqa: E402
from hog_sparse import Traffic as HogSparseTraffic  # noqa: E402

E1_PERIOD = 1024
E1_BLOCKS = 8
E1_HORIZON = E1_PERIOD * E1_BLOCKS
E1_HEAVY_P = 0.78
E1_READY_P = 0.90
E1_N_SRC = 16
E1_SEEDS = tuple(range(18501, 18521))
E1_POLICIES = ("Main", "RR10", "RR1", "CGOF (1:1)", "CGOF (2:1)")
E1_CASES = (
    ("per-host", "random"),
    ("per-host", "synchronized"),
    ("fixed-total", "random"),
)

E2_N_SRC = 4
E2_WINDOW = 5_000_000
E2_SEEDS = tuple(range(529, 549))
E2_BLOCK_CYCLES = 1024
E2_BLOCKS = 100
E2_BURST_CYCLES = E2_BLOCK_CYCLES * E2_BLOCKS
E2_GUARD_CYCLES = 1024
E2_LEADIN_STALL_CYCLES = 16
E2_LEADIN_READY_CYCLES = 16
E2_POLICIES = (
    "Main_10_10",
    "Class_6_1",
    "Class_12_2",
    "WRR_1_2_2_2",
    "IWRR_1_2_2_2",
    "RR1",
    "RR10",
    "CGOF_1_1_1_1_OF",
    "CGOF_1_2_2_2_OF",
    "CGOF_1_2_2_2_RR",
    "CGOF_2_4_4_4_OF",
)
E2C_POLICIES = (
    "Main_10_10",
    "Class_6_1",
    "WRR_1_2_2_2",
    "IWRR_1_2_2_2",
    "RR1",
    "RR10",
    "CGOF_1_1_1_1_OF",
    "CGOF_1_2_2_2_OF",
)
BOOTSTRAP_RESAMPLES = 10_000
BOOTSTRAP_SEED = 20261128


class ClassSixOne(FaiVariantSwitchModel):
    def quota(self, cls):
        return 6 if cls == HIGH else 1


class ClassTwelveTwo(FaiVariantSwitchModel):
    def quota(self, cls):
        return 12 if cls == HIGH else 2


class ScaledCredit(ExperimentalSwitchModel):
    def __init__(self, scale, **kwargs):
        super().__init__(**kwargs)
        self.scale = scale

    def choice(self):
        choice = super().choice()
        if (
            choice is not None
            and self._held_choice is None
            and not any(
                self.arrivals[source] and self.credits[source] > 0
                for source in range(self.n_src)
            )
        ):
            return choice._replace(
                credits=tuple(value * self.scale for value in choice.credits)
            )
        return choice


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 16), b""):
            h.update(chunk)
    return h.hexdigest()


def write_json(path: Path, data, *, compact: bool = False) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(".tmp")
    text = json.dumps(
        data,
        sort_keys=True,
        allow_nan=False,
        indent=None if compact else 2,
        separators=(",", ":") if compact else None,
    )
    tmp.write_text(text + "\n", encoding="utf-8")
    tmp.replace(path)


@lru_cache
def _bootstrap_draws(count: int, resamples: int, seed: int):
    rng = random.Random(seed)
    return tuple(
        tuple(rng.randrange(count) for _ in range(count)) for _ in range(resamples)
    )


def mean_ci(values, resamples: int = BOOTSTRAP_RESAMPLES, seed: int = BOOTSTRAP_SEED):
    vals = tuple(values)
    if not vals:
        return None
    m = fmean(vals)
    if min(vals) == max(vals):
        return {"mean": m, "ci95": [m, m], "n": len(vals)}
    draws = _bootstrap_draws(len(vals), resamples, seed)
    samples = sorted(sum(vals[i] for i in draw) / len(vals) for draw in draws)
    lo = samples[(resamples * 25 + 999) // 1000 - 1]
    hi = samples[(resamples * 975 + 999) // 1000 - 1]
    return {"mean": m, "ci95": [lo, hi], "n": len(vals)}


def paired_ci(a_by_seed: dict, b_by_seed: dict, seed: int = BOOTSTRAP_SEED):
    assert a_by_seed.keys() == b_by_seed.keys()
    diffs = [a_by_seed[s] - b_by_seed[s] for s in sorted(a_by_seed)]
    res = mean_ci(diffs, seed=seed)
    res["wins_lt0"] = sum(1 for d in diffs if d < 0)
    res["ties_eq0"] = sum(1 for d in diffs if d == 0)
    res["losses_gt0"] = sum(1 for d in diffs if d > 0)
    return res


def new_e1_model(policy: str, n_src: int = E1_N_SRC):
    if policy == "Main":
        model = FaiMainSwitchModel(n_src)
    elif policy.startswith("RR"):
        model = RrSwitchModel(n_src, quantum=int(policy[2:]))
    elif policy in ("CGOF (1:1)", "CGOF (2:1)"):
        model = ExperimentalSwitchModel(n_src, policy=policy.replace(" ", ""))
    else:
        raise ValueError(f"unknown E1 policy {policy!r}")
    model.commit(rst_n=False)
    if hasattr(model, "cls"):
        model.cls = ["L"] + ["H"] * (n_src - 1)
    return model


def new_e2_model(policy: str):
    n = E2_N_SRC
    w = E2_WINDOW
    if policy == "Main_10_10":
        model = FaiMainSwitchModel(n, window=w)
    elif policy == "Class_6_1":
        model = ClassSixOne(n, window=w, high_quota=10)
    elif policy == "Class_12_2":
        model = ClassTwelveTwo(n, window=w, high_quota=20)
    elif policy == "WRR_1_2_2_2":
        model = WrrSwitchModel(n, weights=(1, 2, 2, 2), window=w)
    elif policy == "IWRR_1_2_2_2":
        model = IwrrSwitchModel(n, weights=(1, 2, 2, 2), window=w)
    elif policy == "RR1":
        model = RrSwitchModel(n, quantum=1)
    elif policy == "RR10":
        model = RrSwitchModel(n, quantum=10)
    elif policy == "CGOF_1_1_1_1_OF":
        model = ExperimentalSwitchModel(
            n, policy="CGOF", window=w, high_weight=1, ordering="oldest-first"
        )
    elif policy == "CGOF_1_2_2_2_OF":
        model = ExperimentalSwitchModel(
            n, policy="CGOF", window=w, high_weight=2, ordering="oldest-first"
        )
    elif policy == "CGOF_1_2_2_2_RR":
        model = ExperimentalSwitchModel(
            n, policy="CGOF", window=w, high_weight=2, ordering="eligible-round-robin"
        )
    elif policy == "CGOF_2_4_4_4_OF":
        model = ScaledCredit(
            2, policy="CGOF", n_src=n, window=w, high_weight=2, ordering="oldest-first"
        )
    else:
        raise ValueError(f"unknown E2 policy {policy!r}")
    model.commit(rst_n=False)
    if hasattr(model, "cls"):
        model.cls = ["L", "H", "H", "H"]
    return model


def build_e1_trace(
    n: int, seed: int, demand: str, timing: str, *, sync_hosts: int | None = None
):
    """Exact screen.py RNG convention, returning (events, ready_rng, initial_readiness)."""
    heavy = random.Random(f"heavy:{seed}")
    ready_rng = random.Random(f"ready:{seed}")
    burst = random.Random(f"burst:{seed}:{n}")
    events = [[0] if heavy.random() < E1_HEAVY_P else [] for _ in range(E1_HORIZON)]
    readiness = [ready_rng.random() < E1_READY_P for _ in events]
    for block in range(E1_BLOCKS):
        offset = burst.randrange(E1_PERIOD)
        for index in range(n - 1):
            even, extra = divmod(24, n - 1)
            batch = (
                8
                if demand == "per-host"
                else even + ((index - block) % (n - 1) < extra)
            )
            if sync_hosts is not None:
                use_sync = index < sync_hosts
            else:
                use_sync = timing == "synchronized"
            cycle = block * E1_PERIOD + (
                offset if use_sync else burst.randrange(E1_PERIOD)
            )
            events[cycle].extend([index + 1] * batch)
    expected = E1_BLOCKS * (8 * (n - 1) if demand == "per-host" else 24)
    assert sum(len(row) - row.count(0) for row in events) == expected
    return events, ready_rng, readiness


def run_e1_job(job: tuple):
    seed, demand, timing, drain_mode, sync_hosts, policy = job
    n = E1_N_SRC
    host_ids = range(n)
    arrivals, ready_rng, readiness = build_e1_trace(
        n, seed, demand, timing, sync_hosts=sync_hosts
    )
    identity = hashlib.sha256(json.dumps((arrivals, readiness)).encode()).hexdigest()
    ready_prefix_sha = hashlib.sha256(bytes(int(r) for r in readiness)).hexdigest()
    model = new_e1_model(policy, n)
    producers = StreamProducers(n)
    queues = [deque() for _ in host_ids]
    generated = [0] * n
    fired = [0] * n
    active_fires = [0] * n
    sparse_delays = StreamStats()
    heavy_delays = StreamStats()
    heavy_gaps = Gaps()
    drain_ready_seq = []
    cycle = tag = 0
    heavy_done = None
    sparse_completed_in_drain = 0
    heavy_completed_in_drain = 0

    while cycle < len(arrivals) or producers.backlog() or any(queues):
        measuring = cycle < len(arrivals)
        if measuring:
            new = []
            for host in arrivals[cycle]:
                new.append((host, tag))
                tag += 1
                generated[host] += 1
            producers.generate(cycle, new)
            ready = readiness[cycle]
        else:
            if drain_mode == "forced_ready":
                ready = True
            elif drain_mode == "continued_p090":
                ready = ready_rng.random() < E1_READY_P
            else:
                raise ValueError(f"unknown drain_mode {drain_mode!r}")
            drain_ready_seq.append(int(ready))

        offers = producers.offers()
        view = model.view(ready)
        model.commit(
            ready,
            [host in offers for host in host_ids],
            [offers[host][1] if host in offers else 0 for host in host_ids],
        )
        fire_host = view.out_source if view.fire else None
        if fire_host is not None:
            generation, desc = queues[fire_host].popleft()
            assert desc == view.out_desc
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
            if view.in_ready[host]:
                assert offered == producers.accept(host, cycle)
                queues[host].append(offered)
        if measuring:
            heavy_gaps.observe(view.head_valid[0], fire_host == 0, ready, bool(queues[0]))
        cycle += 1
        assert cycle < len(arrivals) + sum(generated) * 4 + 1024

    assert generated == fired
    assert producers.generated == producers.accepted == sum(fired)
    assert sparse_delays.count == sum(generated[1:]) and heavy_delays.count == generated[0]
    expected_classes = ("L",) + ("H",) * (n - 1)
    assert not hasattr(model, "cls") or model.classes() == expected_classes

    return {
        "n": n,
        "seed": seed,
        "demand": demand,
        "timing": timing,
        "drain_mode": drain_mode,
        "sync_hosts": sync_hosts,
        "policy": policy,
        "trace": identity,
        "ready_prefix_sha256": ready_prefix_sha,
        "drain_ready_bytes": drain_ready_seq,
        "generated": generated,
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
        "active_fires": active_fires,
    }


def run_e2_saturated_calibration(horizon: int = 21_001) -> dict:
    """Verify exact (1/7, 2/7, 2/7, 2/7) saturated grant shares across all 6:1 controls."""
    policies = (
        "Class_6_1",
        "Class_12_2",
        "WRR_1_2_2_2",
        "IWRR_1_2_2_2",
        "CGOF_1_2_2_2_OF",
        "CGOF_1_2_2_2_RR",
        "CGOF_2_4_4_4_OF",
    )
    out = {}
    for policy in policies:
        model = new_e2_model(policy)
        producers = StreamProducers(E2_N_SRC)
        queues = [deque() for _ in range(E2_N_SRC)]
        active_fires = [0] * E2_N_SRC
        tag = 0
        for cycle in range(horizon):
            ev = []
            for h in range(E2_N_SRC):
                if len(producers.pending[h]) < 256:
                    ev.append((h, tag))
                    tag += 1
            producers.generate(cycle, ev)
            offs = producers.offers()
            view = model.view(True)
            model.commit(
                True,
                [h in offs for h in range(E2_N_SRC)],
                [offs[h][1] if h in offs else 0 for h in range(E2_N_SRC)],
            )
            if view.fire:
                queues[view.out_source].popleft()
                active_fires[view.out_source] += 1
            for h in offs:
                if view.in_ready[h]:
                    queues[h].append(producers.accept(h, cycle))
        total = sum(active_fires)
        shares = [f / total for f in active_fires]
        out[policy] = {"active_fires": active_fires, "total": total, "shares": shares}
    return out


def run_e2_job(job: tuple) -> dict:
    arm, seed, policy = job
    traffic = HogSparseTraffic(seed, 256)
    model = new_e2_model(policy)
    producers = StreamProducers(E2_N_SRC)
    queues = [deque() for _ in range(E2_N_SRC)]
    stages = {
        s: StreamStats()
        for s in ("generation_to_acceptance", "acceptance_to_fire", "generation_to_fire")
    }
    per_host_g2f = [StreamStats() for _ in range(E2_N_SRC)]
    heavy_gaps = Gaps()
    generated = [0] * E2_N_SRC
    accepted = [0] * E2_N_SRC
    fired = [0] * E2_N_SRC
    sparse_burst_generated = [0] * E2_N_SRC
    sparse_burst_completed = [0] * E2_N_SRC

    if arm in ("independent_bursts", "synchronized_bursts"):
        leadin_cycles = E2_LEADIN_STALL_CYCLES + E2_LEADIN_READY_CYCLES
        ready_p = 1.0
        heavy_p = 1.0
        heavy_rng = None
        ready_rng = None
    elif arm == "independent_bursts_ready090":
        leadin_cycles = 0
        ready_p = 0.90
        heavy_p = 0.80
        heavy_rng = random.Random(f"v9-e2-heavy:{seed}")
        ready_rng = random.Random(f"v9-e2-ready:{seed}")
    else:
        raise ValueError(f"unknown E2 arm {arm!r}")

    measure_start = leadin_cycles
    burst_end = measure_start + E2_BURST_CYCLES
    guard_end = burst_end + E2_GUARD_CYCLES
    heavy_digest = hashlib.sha256()
    ready_digest = hashlib.sha256()

    cycle = tag = 0
    while cycle < guard_end or producers.backlog() or any(queues):
        ev = []
        if cycle < leadin_cycles:
            ready = cycle >= E2_LEADIN_STALL_CYCLES
            ev.append((0, tag))
            tag += 1
            generated[0] += 1
        elif cycle < guard_end:
            if ready_rng is None:
                ready = True
            else:
                ready = ready_rng.random() < ready_p
            ready_digest.update(bytes((int(ready),)))
            if heavy_rng is None or heavy_rng.random() < heavy_p:
                ev.append((0, tag))
                tag += 1
                generated[0] += 1
                heavy_digest.update(f"{cycle}:1\n".encode())
            else:
                heavy_digest.update(f"{cycle}:0\n".encode())
            if cycle < burst_end:
                blk, off = divmod(cycle - measure_start, E2_BLOCK_CYCLES)
                for h in range(1, E2_N_SRC):
                    target_off = (
                        traffic.offsets[1][blk]
                        if arm == "synchronized_bursts"
                        else traffic.offsets[h][blk]
                    )
                    if target_off == off:
                        for _ in range(8):
                            ev.append((h, tag))
                            tag += 1
                            generated[h] += 1
                            sparse_burst_generated[h] += 1
        else:
            ready = True if ready_rng is None else (ready_rng.random() < ready_p)

        producers.generate(cycle, ev)
        offs = producers.offers()
        view = model.view(ready)
        model.commit(
            ready,
            [h in offs for h in range(E2_N_SRC)],
            [offs[h][1] if h in offs else 0 for h in range(E2_N_SRC)],
        )
        fh = view.out_source if view.fire else None
        if fh is not None:
            gen_c, acc_c, desc = queues[fh].popleft()
            assert desc == view.out_desc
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
            if view.in_ready[h]:
                gen_c, desc = producers.accept(h, cycle)
                accepted[h] += 1
                queues[h].append((gen_c, cycle, desc))
        if measure_start <= cycle < burst_end:
            heavy_gaps.observe(view.head_valid[0], fh == 0, ready, bool(queues[0]))
        cycle += 1
        assert cycle < guard_end + sum(generated) * 4 + 10_000

    assert generated == accepted == fired
    assert producers.generated == producers.accepted == sum(fired)
    assert sparse_burst_completed == sparse_burst_generated == [0, 800, 800, 800]
    assert stages["generation_to_fire"].count == 2400
    assert not hasattr(model, "cls") or model.classes() == ("L", "H", "H", "H")

    return {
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
            per_host_g2f[h].total / per_host_g2f[h].count for h in range(E2_N_SRC)
        ],
        "heavy_max_wall_gap": max(heavy_gaps.samples["inter_service"][0].hist),
        "heavy_p99_wall_gap": heavy_gaps.samples["inter_service"][0].p99(),
        "heavy_max_ready_gap": max(heavy_gaps.samples["inter_service"][1].hist),
        "total_cycles": cycle,
    }


def verify_holdout_match(e1a_rows: list) -> dict:
    assert HOLDOUT_PATH.exists(), f"missing {HOLDOUT_PATH}"
    actual_sha = sha256_file(HOLDOUT_PATH)
    assert actual_sha == HOLDOUT_SHA256, f"holdout hash drift: {actual_sha}"
    pinned = json.loads(HOLDOUT_PATH.read_bytes())
    pinned_index = {
        (r["demand"], r["timing"], r["seed"], r["policy"]): r for r in pinned["rows"]
    }
    forced = [r for r in e1a_rows if r["drain_mode"] == "forced_ready"]
    assert len(forced) == len(pinned_index) == 300
    for row in forced:
        ref = pinned_index[(row["demand"], row["timing"], row["seed"], row["policy"])]
        for key in (
            "sparse_p99",
            "sparse_mean",
            "sparse_max",
            "heavy_max_gap",
            "heavy_mean",
            "heavy_done",
            "trace",
        ):
            assert row[key] == ref[key], (
                f"mismatch {row['demand']} {row['timing']} {row['seed']} "
                f"{row['policy']} {key}: {row[key]} != {ref[key]}"
            )
    return {
        "verified_path": HOLDOUT_PATH.relative_to(ROOT).as_posix(),
        "sha256": actual_sha,
        "matched_rows": len(forced),
    }


def verify_e1_readiness_sharing(rows: list) -> None:
    by_case_seed = defaultdict(list)
    for row in rows:
        key = (row["demand"], row["timing"], row["sync_hosts"], row["seed"])
        by_case_seed[key].append(row)
    for key, group in by_case_seed.items():
        prefixes = {r["ready_prefix_sha256"] for r in group}
        assert len(prefixes) == 1, f"readiness prefix mismatch for {key}"
        cont = [r for r in group if r["drain_mode"] == "continued_p090"]
        for i in range(len(cont)):
            for j in range(i + 1, len(cont)):
                a, b = cont[i]["drain_ready_bytes"], cont[j]["drain_ready_bytes"]
                m = min(len(a), len(b))
                assert a[:m] == b[:m], f"drain readiness mismatch for {key}"


def summarize_e1(e1a_rows: list, e1b_rows: list) -> dict:
    # Remove large per-cycle drain byte lists after verification
    verify_e1_readiness_sharing(e1a_rows + e1b_rows)
    holdout_check = verify_holdout_match(e1a_rows)

    e1a_summary = {}
    for demand, timing in E1_CASES:
        case_key = f"{demand}/{timing}"
        by_mode = {}
        for mode in ("forced_ready", "continued_p090"):
            mode_rows = [
                r
                for r in e1a_rows
                if (r["demand"], r["timing"], r["drain_mode"]) == (demand, timing, mode)
            ]
            by_pol = {}
            for pol in E1_POLICIES:
                prows = sorted(
                    (r for r in mode_rows if r["policy"] == pol),
                    key=lambda r: r["seed"],
                )
                by_pol[pol] = {
                    "sparse_p99": mean_ci(r["sparse_p99"] for r in prows),
                    "sparse_mean": mean_ci(r["sparse_mean"] for r in prows),
                    "sparse_max": mean_ci(r["sparse_max"] for r in prows),
                    "heavy_max_gap": mean_ci(r["heavy_max_gap"] for r in prows),
                    "heavy_mean": mean_ci(r["heavy_mean"] for r in prows),
                    "drain_cycles": mean_ci(r["drain_cycles"] for r in prows),
                    "sparse_completed_in_drain": mean_ci(
                        r["sparse_completed_in_drain"] for r in prows
                    ),
                }
            # Paired contrasts vs RR10, RR1, CGOF (1:1), Main
            cgof2 = {
                r["seed"]: r
                for r in mode_rows
                if r["policy"] == "CGOF (2:1)"
            }
            contrasts = {}
            for base in ("RR10", "RR1", "CGOF (1:1)", "Main"):
                bmap = {r["seed"]: r for r in mode_rows if r["policy"] == base}
                contrasts[f"CGOF (2:1) minus {base}"] = {
                    "sparse_p99": paired_ci(
                        {s: cgof2[s]["sparse_p99"] for s in E1_SEEDS},
                        {s: bmap[s]["sparse_p99"] for s in E1_SEEDS},
                    ),
                    "heavy_max_gap": paired_ci(
                        {s: cgof2[s]["heavy_max_gap"] for s in E1_SEEDS},
                        {s: bmap[s]["heavy_max_gap"] for s in E1_SEEDS},
                    ),
                    "heavy_done": paired_ci(
                        {s: cgof2[s]["heavy_done"] for s in E1_SEEDS},
                        {s: bmap[s]["heavy_done"] for s in E1_SEEDS},
                    ),
                }
            by_mode[mode] = {"policies": by_pol, "paired_contrasts": contrasts}

        # Paired continued_p090 - forced_ready per policy
        drain_deltas = {}
        for pol in E1_POLICIES:
            f_map = {
                r["seed"]: r
                for r in e1a_rows
                if (r["demand"], r["timing"], r["drain_mode"], r["policy"])
                == (demand, timing, "forced_ready", pol)
            }
            c_map = {
                r["seed"]: r
                for r in e1a_rows
                if (r["demand"], r["timing"], r["drain_mode"], r["policy"])
                == (demand, timing, "continued_p090", pol)
            }
            drain_deltas[pol] = {
                "sparse_p99_delta": paired_ci(
                    {s: c_map[s]["sparse_p99"] for s in E1_SEEDS},
                    {s: f_map[s]["sparse_p99"] for s in E1_SEEDS},
                ),
                "heavy_done_delta": paired_ci(
                    {s: c_map[s]["heavy_done"] for s in E1_SEEDS},
                    {s: f_map[s]["heavy_done"] for s in E1_SEEDS},
                ),
                "drain_cycles_delta": paired_ci(
                    {s: c_map[s]["drain_cycles"] for s in E1_SEEDS},
                    {s: f_map[s]["drain_cycles"] for s in E1_SEEDS},
                ),
            }
        e1a_summary[case_key] = {**by_mode, "drain_mode_deltas": drain_deltas}

    # Combine E1b synchrony sweep (sync_hosts = 1, 4, 8, 15)
    sweep_rows = []
    for r in e1a_rows:
        if r["demand"] == "per-host" and r["drain_mode"] == "continued_p090":
            sh = 1 if r["timing"] == "random" else 15
            sweep_rows.append(dict(r, sync_hosts=sh))
    sweep_rows.extend(e1b_rows)

    e1b_summary = {}
    for sh in (1, 4, 8, 15):
        srows = [r for r in sweep_rows if r["sync_hosts"] == sh]
        by_pol = {}
        for pol in E1_POLICIES:
            prows = [r for r in srows if r["policy"] == pol]
            by_pol[pol] = {
                "sparse_p99": mean_ci(r["sparse_p99"] for r in prows),
                "heavy_max_gap": mean_ci(r["heavy_max_gap"] for r in prows),
                "heavy_mean": mean_ci(r["heavy_mean"] for r in prows),
            }
        cgof2 = {r["seed"]: r for r in srows if r["policy"] == "CGOF (2:1)"}
        rr10 = {r["seed"]: r for r in srows if r["policy"] == "RR10"}
        rr1 = {r["seed"]: r for r in srows if r["policy"] == "RR1"}
        cgof1 = {r["seed"]: r for r in srows if r["policy"] == "CGOF (1:1)"}
        e1b_summary[str(sh)] = {
            "policies": by_pol,
            "cgof2_minus_rr10_p99": paired_ci(
                {s: cgof2[s]["sparse_p99"] for s in E1_SEEDS},
                {s: rr10[s]["sparse_p99"] for s in E1_SEEDS},
            ),
            "cgof2_minus_rr1_p99": paired_ci(
                {s: cgof2[s]["sparse_p99"] for s in E1_SEEDS},
                {s: rr1[s]["sparse_p99"] for s in E1_SEEDS},
            ),
            "cgof2_minus_cgof1_p99": paired_ci(
                {s: cgof2[s]["sparse_p99"] for s in E1_SEEDS},
                {s: cgof1[s]["sparse_p99"] for s in E1_SEEDS},
            ),
        }

    return {
        "holdout_match": holdout_check,
        "e1a_drain_sensitivity": e1a_summary,
        "e1b_synchrony_sweep": e1b_summary,
    }


def summarize_e2(e2_rows: list, sat_check: dict) -> dict:
    # Verify trace consistency within each arm & seed
    by_arm_seed = defaultdict(list)
    for r in e2_rows:
        by_arm_seed[(r["arm"], r["seed"])].append(r)
    for key, group in by_arm_seed.items():
        assert len({r["trace_heavy_sha256"] for r in group}) == 1, key
        assert len({r["trace_ready_sha256"] for r in group}) == 1, key

    arms = {}
    for arm, pols in (
        ("independent_bursts", E2_POLICIES),
        ("synchronized_bursts", E2_POLICIES),
        ("independent_bursts_ready090", E2C_POLICIES),
    ):
        arows = [r for r in e2_rows if r["arm"] == arm]
        by_pol = {}
        for pol in pols:
            prows = sorted((r for r in arows if r["policy"] == pol), key=lambda r: r["seed"])
            by_pol[pol] = {
                "sparse_p99": mean_ci(r["sparse_p99"] for r in prows),
                "sparse_g2f_mean": mean_ci(r["sparse_g2f_mean"] for r in prows),
                "sparse_g2a_mean": mean_ci(r["sparse_g2a_mean"] for r in prows),
                "sparse_a2f_mean": mean_ci(r["sparse_a2f_mean"] for r in prows),
                "sparse_max": max(r["sparse_max"] for r in prows),
                "heavy_max_wall_gap": mean_ci(r["heavy_max_wall_gap"] for r in prows),
                "heavy_p99_wall_gap": mean_ci(r["heavy_p99_wall_gap"] for r in prows),
                "heavy_max_ready_gap": mean_ci(r["heavy_max_ready_gap"] for r in prows),
                "per_host_sparse_g2f_mean": [
                    fmean(r["per_host_g2f_mean"][h] for r in prows) for h in (1, 2, 3)
                ],
            }
        # Key paired contrasts
        contrasts = {}
        pairs = [
            ("Class_6_1", "CGOF_1_2_2_2_OF"),
            ("CGOF_1_2_2_2_OF", "Main_10_10"),
            ("CGOF_1_2_2_2_OF", "RR1"),
            ("CGOF_1_2_2_2_OF", "RR10"),
            ("CGOF_1_2_2_2_OF", "WRR_1_2_2_2"),
            ("CGOF_1_2_2_2_OF", "IWRR_1_2_2_2"),
        ]
        if arm != "independent_bursts_ready090":
            pairs.extend(
                [
                    ("Class_12_2", "CGOF_2_4_4_4_OF"),
                    ("CGOF_1_2_2_2_RR", "CGOF_1_2_2_2_OF"),
                ]
            )
        for p_a, p_b in pairs:
            ma = {r["seed"]: r for r in arows if r["policy"] == p_a}
            mb = {r["seed"]: r for r in arows if r["policy"] == p_b}
            contrasts[f"{p_a} minus {p_b}"] = {
                "sparse_p99": paired_ci(
                    {s: ma[s]["sparse_p99"] for s in E2_SEEDS},
                    {s: mb[s]["sparse_p99"] for s in E2_SEEDS},
                ),
                "heavy_max_wall_gap": paired_ci(
                    {s: ma[s]["heavy_max_wall_gap"] for s in E2_SEEDS},
                    {s: mb[s]["heavy_max_wall_gap"] for s in E2_SEEDS},
                ),
            }
        arms[arm] = {"policies": by_pol, "paired_contrasts": contrasts}
    return {"saturated_calibration": sat_check, "arms": arms}


def frozen_sources() -> dict:
    paths = [
        *sorted((ROOT / "refc/cxl_model").glob("*.py")),
        ROOT / "sim/switch_top_fai/fai_stream.py",
        ROOT / "sim/performance/followup.py",
        ROOT / "sim/performance/hog_sparse.py",
        Path(__file__).resolve(),
        ROOT / "scripts/test_v9_model_controls.py",
        HOLDOUT_PATH,
    ]
    return {
        p.relative_to(ROOT).as_posix(): sha256_file(p)
        for p in paths
        if p.exists()
    }


def strip_drain_bytes(rows: list) -> list:
    cleaned = []
    for r in rows:
        copy = dict(r)
        bytes_seq = copy.pop("drain_ready_bytes", ())
        copy["drain_ready_sha256"] = hashlib.sha256(bytes(bytes_seq)).hexdigest()
        cleaned.append(copy)
    return cleaned


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--workers", type=int, default=6)
    parser.add_argument("--out-dir", type=Path, default=OUT_DIR)
    args = parser.parse_args()

    sources_before = frozen_sources()
    sat_check = run_e2_saturated_calibration()
    for pol, info in sat_check.items():
        assert info["active_fires"] == [3000, 6000, 6000, 6000], (pol, info)

    # E1a: 3 cases * 2 drain modes * 20 seeds * 5 policies = 600 jobs
    e1a_jobs = [
        (seed, demand, timing, mode, None, pol)
        for demand, timing in E1_CASES
        for mode in ("forced_ready", "continued_p090")
        for seed in E1_SEEDS
        for pol in E1_POLICIES
    ]
    # E1b: sync_hosts in (4, 8) * 20 seeds * 5 policies = 200 jobs
    e1b_jobs = [
        (seed, "per-host", f"sync-{sh}", "continued_p090", sh, pol)
        for sh in (4, 8)
        for seed in E1_SEEDS
        for pol in E1_POLICIES
    ]
    # E2: (11 + 11 + 8) * 20 seeds = 600 jobs
    e2_jobs = (
        [
            ("independent_bursts", seed, pol)
            for seed in E2_SEEDS
            for pol in E2_POLICIES
        ]
        + [
            ("synchronized_bursts", seed, pol)
            for seed in E2_SEEDS
            for pol in E2_POLICIES
        ]
        + [
            ("independent_bursts_ready090", seed, pol)
            for seed in E2_SEEDS
            for pol in E2C_POLICIES
        ]
    )

    print(
        f"Running V9 MODEL_ONLY controls: E1a={len(e1a_jobs)}, E1b={len(e1b_jobs)}, E2={len(e2_jobs)} jobs...",
        flush=True,
    )

    with ProcessPoolExecutor(max_workers=args.workers) as pool:
        e1a_rows = list(pool.map(run_e1_job, e1a_jobs, chunksize=5))
        print(f"Completed E1a ({len(e1a_rows)} jobs)", flush=True)
        e1b_rows = list(pool.map(run_e1_job, e1b_jobs, chunksize=5))
        print(f"Completed E1b ({len(e1b_rows)} jobs)", flush=True)
        e2_rows = list(pool.map(run_e2_job, e2_jobs, chunksize=5))
        print(f"Completed E2 ({len(e2_rows)} jobs)", flush=True)

    e1_summary = summarize_e1(e1a_rows, e1b_rows)
    e2_summary = summarize_e2(e2_rows, sat_check)

    try:
        git_rev = subprocess.check_output(
            ["git", "rev-parse", "HEAD"], cwd=ROOT, text=True
        ).strip()
    except Exception:
        git_rev = "UNKNOWN"

    e1_doc = {
        "schema": "cxl-v9-e1-drain-synchrony-v1",
        "evidence_kind": "MODEL_ONLY",
        "source_revision": git_rev,
        "summary": e1_summary,
        "e1a_rows": strip_drain_bytes(e1a_rows),
        "e1b_rows": strip_drain_bytes(e1b_rows),
    }
    e2_doc = {
        "schema": "cxl-v9-e2-burst-matched-share-v1",
        "evidence_kind": "MODEL_ONLY",
        "source_revision": git_rev,
        "leadin": {
            "always_ready_arms": (
                f"{E2_LEADIN_STALL_CYCLES} cycles ready=False + "
                f"{E2_LEADIN_READY_CYCLES} cycles ready=True (Heavy=1/cycle) "
                "to enter Block 0 with saturated Host-0 FIFO, matching post-training state."
            ),
            "ready090_arm": "Start at Block 0 with empty FIFOs, cls=L/H/H/H, heavy_p=0.80, ready_p=0.90.",
        },
        "summary": e2_summary,
        "rows": e2_rows,
    }
    summary_doc = {
        "schema": "cxl-v9-model-controls-summary-v1",
        "evidence_kind": "MODEL_ONLY",
        "source_revision": git_rev,
        "total_jobs": len(e1a_jobs) + len(e1b_jobs) + len(e2_jobs),
        "bootstrap": {
            "method": "percentile nearest rank",
            "resamples": BOOTSTRAP_RESAMPLES,
            "seed": BOOTSTRAP_SEED,
        },
        "e1": e1_summary,
        "e2": e2_summary,
    }

    out_dir = args.out_dir
    e1_path = out_dir / "e1-drain-holdout.json"
    e2_path = out_dir / "e2-burst-matched-share.json"
    sum_path = out_dir / "summary.json"
    write_json(e1_path, e1_doc, compact=True)
    write_json(e2_path, e2_doc, compact=True)
    write_json(sum_path, summary_doc, compact=False)

    sources_after = frozen_sources()
    assert sources_before == sources_after, "source files changed during run"

    manifest = {
        "schema": "cxl-v9-model-controls-manifest-v1",
        "evidence_kind": "MODEL_ONLY",
        "source_revision": git_rev,
        "workers": args.workers,
        "source_sha256": sources_after,
        "output_sha256": {
            p.relative_to(ROOT).as_posix(): sha256_file(p)
            for p in (e1_path, e2_path, sum_path)
        },
    }
    write_json(out_dir / "manifest.json", manifest, compact=False)
    print(f"Wrote V9 model controls to {out_dir}", flush=True)


if __name__ == "__main__":
    main()
