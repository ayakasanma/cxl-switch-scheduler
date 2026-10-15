"""Policy-independent intended-traffic and downstream-ready trace generator (spec 9, 10).

The trace is a pure function of (seed, n_src, cycles, profile). It never looks at the DUT, so the
same intended trace can be replayed for FCFS (M3), RR (M4) and FAI, and differences in actual
input acceptance are attributable to the policy alone.

Contents, indexed by active cycle k = 0 .. cycles-1 (cycle 0 is the first cycle after the initial
reset):

* generation events: (k, source, descriptor). The descriptor is a full 105-bit value whose 32-bit
  Tag is globally unique within the trace (never reused within a run / epoch); the other 73 bits
  are random. A generated descriptor joins the source's producer queue at the beginning of cycle k.
* ready[k]: downstream out_ready during cycle k. Bounded random stall patterns per phase plus
  explicit directed long stalls.
* reset[k]: rst_n held low during cycle k (only profiles that declare resets).

Load phases include overload (offered load > 1 descriptor/cycle in total and per-source bursts)
so FIFOs fill and input backpressure occurs.

``trace_sha256`` hashes a canonical text serialisation of all three parts plus the header, so a
later run can prove it used the identical intended trace.
"""

from __future__ import annotations

import hashlib
import random
from collections import deque
from dataclasses import dataclass, field
from typing import Deque, Dict, List, Optional, Tuple

GENERATOR_VERSION = "cxl-traffic-trace-v1"
DESC_W = 105
TAG_LSB = 73
TAG_MASK = (1 << 32) - 1
_NON_TAG_MASK = (1 << TAG_LSB) - 1
# Tag permutation: serial -> (serial * odd + offset) mod 2^32 is a bijection on 32-bit values.
_TAG_MULT = 0x9E3779B1

# Phase kinds: (name, total offered load per cycle as multiple of 1 fire/cycle, ready probability)
# Load is split over sources by a per-phase weight vector.
_PHASES = {
    "idle": (0.0, (1.0,)),
    "light": (0.3, (1.0, 0.9)),
    "balanced": (0.9, (1.0, 0.95, 0.8)),
    "overload": (1.6, (1.0, 0.9, 0.6)),
    "burst_one": (1.2, (1.0, 0.7)),  # most load on one source: its FIFO fills
    "saturate": (2.0, (0.5, 0.2, 0.05)),  # every FIFO fills, downstream slow
}

PROFILES = {
    # 100,000-cycle primary measurement profile: no resets.
    "primary": {
        "phases": ["light", "balanced", "overload", "burst_one", "saturate", "light", "idle", "balanced"],
        "phase_len": (300, 2500),
        "long_stall_every": 4000,  # mean cycles between directed long stalls
        "long_stall_len": (64, 400),
        "reset_every": None,
    },
    # Short random profile for the per-seed M3 random test: resets included.
    "short": {
        "phases": ["light", "balanced", "overload", "burst_one", "saturate", "idle"],
        "phase_len": (100, 600),
        "long_stall_every": 1200,
        "long_stall_len": (40, 200),
        "reset_every": 2500,
    },
}


@dataclass
class Trace:
    seed: int
    n_src: int
    cycles: int
    profile: str
    gen: List[List[Tuple[int, int]]] = field(default_factory=list)  # gen[k] = [(source, desc)]
    ready: bytearray = field(default_factory=bytearray)
    reset: bytearray = field(default_factory=bytearray)
    phases: List[Tuple[int, int, str]] = field(default_factory=list)  # (start, length, kind)
    long_stalls: List[Tuple[int, int]] = field(default_factory=list)  # (start, length)
    sha256: str = ""

    @property
    def generated(self) -> int:
        return sum(len(g) for g in self.gen)


def _tag(serial: int) -> int:
    assert 0 <= serial < (1 << 32)
    return (serial * _TAG_MULT + 0x5A5A0000) & TAG_MASK


def make_trace(seed: int, n_src: int, cycles: int, profile: str) -> Trace:
    if profile not in PROFILES:
        raise ValueError(f"unknown profile {profile!r}")
    if n_src < 2 or cycles < 1:
        raise ValueError("n_src >= 2 and cycles >= 1 required")
    cfg = PROFILES[profile]
    rng = random.Random(f"{GENERATOR_VERSION}:{seed}:{n_src}:{cycles}:{profile}")
    tr = Trace(seed, n_src, cycles, profile)
    tr.gen = [[] for _ in range(cycles)]
    tr.ready = bytearray(cycles)
    tr.reset = bytearray(cycles)

    serial = 0
    k = 0
    stall_left = 0
    reset_left = 0
    while k < cycles:
        kind = rng.choice(cfg["phases"])
        length = min(rng.randint(*cfg["phase_len"]), cycles - k)
        load, ready_choices = _PHASES[kind]
        p_ready = rng.choice(ready_choices)
        if kind == "burst_one":
            hot = rng.randrange(n_src)
            weights = [0.7 if h == hot else 0.3 / (n_src - 1) for h in range(n_src)]
        else:
            raw = [rng.uniform(0.5, 1.5) for _ in range(n_src)]
            total = sum(raw)
            weights = [w / total for w in raw]
        p_gen = [min(1.0, load * w) for w in weights]
        tr.phases.append((k, length, kind))
        for kk in range(k, k + length):
            if cfg["reset_every"] and reset_left == 0 and rng.random() < 1.0 / cfg["reset_every"]:
                reset_left = rng.randint(1, 3)
            if reset_left:
                tr.reset[kk] = 1
                reset_left -= 1
            if stall_left == 0 and rng.random() < 1.0 / cfg["long_stall_every"]:
                stall_left = rng.randint(*cfg["long_stall_len"])
                tr.long_stalls.append((kk, stall_left))
            if stall_left:
                tr.ready[kk] = 0
                stall_left -= 1
            else:
                tr.ready[kk] = int(rng.random() < p_ready)
            for h in range(n_src):
                if rng.random() < p_gen[h]:
                    desc = (_tag(serial) << TAG_LSB) | rng.getrandbits(TAG_LSB)
                    serial += 1
                    tr.gen[kk].append((h, desc))
        k += length
    if serial >= (1 << 32):
        raise ValueError("tag space exhausted")
    tr.sha256 = trace_sha256(tr)
    return tr


def trace_sha256(tr: Trace) -> str:
    """SHA-256 over the canonical text form: header, then one line per cycle."""
    h = hashlib.sha256()
    h.update(f"{GENERATOR_VERSION}\nseed={tr.seed} n_src={tr.n_src} cycles={tr.cycles} "
             f"profile={tr.profile}\n".encode())  # fmt: skip
    for k in range(tr.cycles):
        events = ",".join(f"{s}:{d:027x}" for s, d in tr.gen[k])
        h.update(f"{k} r{tr.ready[k]} x{tr.reset[k]} {events}\n".encode())
    return h.hexdigest()


class Producers:
    """Per-source producer queues: the oldest pending generated descriptor of each source is
    presented with valid held and data stable until it is pushed (spec 4)."""

    def __init__(self, n_src: int) -> None:
        self.n_src = n_src
        self.pending: List[Deque[Tuple[int, int]]] = [deque() for _ in range(n_src)]  # (gen_cycle, desc)

    def generate(self, k: int, events: List[Tuple[int, int]]) -> None:
        for s, d in events:
            self.pending[s].append((k, d))

    def offers(self) -> Dict[int, Tuple[int, int]]:
        """source -> (gen_cycle, desc) currently presented."""
        return {h: q[0] for h, q in enumerate(self.pending) if q}

    def accepted(self, source: int) -> Tuple[int, int]:
        return self.pending[source].popleft()

    def backlog(self) -> int:
        return sum(len(q) for q in self.pending)

    def all_pending(self) -> List[Tuple[int, int, int]]:
        return [(h, g, d) for h, q in enumerate(self.pending) for g, d in q]


def tag_of(desc: int) -> int:
    return (desc >> TAG_LSB) & TAG_MASK


def nearest_rank_p99(samples: List[int]) -> Optional[int]:
    """Nearest-rank P99: sorted 1-based rank ceil(0.99*K); None (N/A) for no samples."""
    if not samples:
        return None
    s = sorted(samples)
    k = len(s)
    rank = -(-99 * k // 100)  # ceil(0.99*K) exactly in integers
    return s[rank - 1]
