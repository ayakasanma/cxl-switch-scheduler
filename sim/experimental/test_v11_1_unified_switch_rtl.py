"""V11.1 cycle-exact cocotb checks of the unified rtl/top/switch_top.sv, POLICY 0..4.

DUT: rtl/top/switch_top.sv (rtl/filelist_switch.f): common FIFOs + unchanged cxl_out_hold + one
policy slot. POLICY 4 is the integrated Stage 2 CGOF (2:1, eligible RR, L_TS_EN=0) branch
gen_policy_cgof_stage2.u_cgof_sched; POLICY 0..3 are the accepted FCFS / RR / FAI Main /
FAI Algorithm-2 branches (regression parity after the integration).

Independent oracles (refc/cxl_model):
  POLICY 0  FcfsSwitchModel(N)
  POLICY 1  RrSwitchModel(N, quantum=RR_QUANTUM)
  POLICY 2  FaiMainSwitchModel(N, window=FAI_W)
  POLICY 3  FaiAlg2SwitchModel(N, window=FAI_W)
  POLICY 4  ExperimentalSwitchModel(N, "CGOF(2:1)", window=FAI_W, high_weight=2,
                                    ordering="eligible-round-robin")

Every cycle goes through ``Harness.cycle``:
  1. pin parity with the oracle view: o_in_ready, o_out_valid and, when valid, o_out_source,
     all 105 descriptor bits and grant_held; grant context (FCFS/RR: 0, FAI: the 5-bit hardware
     context of the view, CGOF: {class_high[N-1:0], refill} decoded into the committed credit
     snapshot and compared with Choice.credits);
  2. head_ts: 0 on every cycle (reset included) for POLICY 1 and 4 (no arrival metadata), the
     model timestamps of valid heads for POLICY 0/2/3;
  3. policy registers: POLICY 4 cls_q, idx_q, b_q, s_q, credit_q, gen_order_rr.rr_ptr_q pre-edge
     (falling edge) and again 1 ns after the closing rising edge; POLICY 2 cls_q / idx_q / b_q /
     s_q; POLICY 1 ptr_q == model polling position;
  4. model-free pin rules: strict per-source FIFO order, exactly-once 105-bit integrity,
     readiness = occupancy < 16 (full before pop), no empty bypass, no avoidable bubble, reset
     suppression, held-grant stability (source, descriptor, context) until it fires. POLICY 4 adds
     the CGOF rules of sim/experimental/test_cgof_sched.py: refill bit == no active source with
     credit, offered source == first pool source from an independently tracked pointer, class
     snapshot == current effective classes, credit_q changes only on fire to snapshot - one-hot,
     pointer 0 after reset and (grant + 1) mod N after a fire.

Environment (all optional):
  CXL_UNIFIED_N_SRC (4)  CXL_UNIFIED_POLICY (4)  CXL_UNIFIED_RR_QUANTUM (10)
  CXL_UNIFIED_FAI_W (5000000)  CXL_UNIFIED_CYCLES (20000 for POLICY 4, else 4000)
  CXL_UNIFIED_SEED (509)  CXL_UNIFIED_RESULT_PATH (summary JSON)
The same N_SRC / POLICY / RR_QUANTUM / FAI_W must be passed to Verilator with -G.
"""
from __future__ import annotations

import json
import os
import random
import sys
from collections import deque
from pathlib import Path

import cocotb
from cocotb.clock import Clock
from cocotb.triggers import FallingEdge, ReadOnly, RisingEdge, Timer

ROOT = (
    Path(os.environ["CXL_REPO_ROOT"])
    if "CXL_REPO_ROOT" in os.environ
    else Path(__file__).resolve().parents[2]
)
for _rel in ("refc", "sim/common"):
    _p = str(ROOT / _rel)
    if _p not in sys.path:
        sys.path.insert(0, _p)

from hier_util import hierarchy_paths  # noqa: E402
from cxl_model.experimental import ExperimentalSwitchModel  # noqa: E402
from cxl_model.fai_alg2_model import FaiAlg2SwitchModel  # noqa: E402
from cxl_model.fai_main_model import FaiMainSwitchModel  # noqa: E402
from cxl_model.fcfs_model import FcfsSwitchModel  # noqa: E402
from cxl_model.rr_model import RrSwitchModel  # noqa: E402


def _env_int(name: str, default: int) -> int:
    return int(os.environ.get(name, default))


N = _env_int("CXL_UNIFIED_N_SRC", 4)
POLICY = _env_int("CXL_UNIFIED_POLICY", 4)
RR_QUANTUM = _env_int("CXL_UNIFIED_RR_QUANTUM", 10)
W = _env_int("CXL_UNIFIED_FAI_W", 5_000_000)
CYCLES = _env_int("CXL_UNIFIED_CYCLES", 20_000 if POLICY == 4 else 4_000)
SEED = _env_int("CXL_UNIFIED_SEED", 509)
RESULT_PATH = os.environ.get("CXL_UNIFIED_RESULT_PATH")

assert N in (4, 8, 16), f"CXL_UNIFIED_N_SRC={N} not in 4/8/16"
assert POLICY in (0, 1, 2, 3, 4), f"CXL_UNIFIED_POLICY={POLICY} not in 0..4"
assert RR_QUANTUM in (1, 10), f"CXL_UNIFIED_RR_QUANTUM={RR_QUANTUM} not in 1/10"
assert W in (64, 256, 5_000_000), f"CXL_UNIFIED_FAI_W={W} not in 64/256/5000000"

DEPTH = 16
DESC_W = 105
DESC_MASK = (1 << DESC_W) - 1
TS_W = 32
HW = 2  # Stage 2 CGOF High weight (L_CGOF_HIGH_WEIGHT)
CGOF = POLICY == 4
TS_EN = POLICY in (0, 2, 3)  # switch_top L_TS_EN
FAI = POLICY in (2, 3)
CRED_W = HW.bit_length()
BS_W = W.bit_length()
IDX_W = (W - 1).bit_length()
SRC_W = (N - 1).bit_length()
CTX_W = {0: 1, 1: 1, 2: 5, 3: 5, 4: N + 1}[POLICY]
SMALL_W = W <= 256
CLS_CODE = {"H": 0, "L": 1, "B_H": 2, "B_L": 3}
POLICY_NAME = {0: "FCFS", 1: f"RR{RR_QUANTUM}", 2: "FAI Main", 3: "FAI Alg2",
               4: "Stage 2 CGOF (2:1, RR)"}[POLICY]
CONFIG_TAG = f"n{N}_p{POLICY}_q{RR_QUANTUM}_w{W}"
FORBIDDEN_STAGE2_PATHS = ("ts_mem_q", "gen_ts", "arrival_cnt_q", "gen_arrival_ts", "u_fcfs_sel",
                          "u_rr_sched", "u_fai_sched")


def field(value: int, i: int, width: int) -> int:
    return (value >> (i * width)) & ((1 << width) - 1)


def pack(values, width: int) -> int:
    return sum(v << (i * width) for i, v in enumerate(values))


def class_high(cls_codes):
    """Effective-High bit per source from 2-bit RTL codes (bit0 = effective Low)."""
    return [int(not (c & 1)) for c in cls_codes]


def decode_ctx(ctx: int):
    """(refill, effective-High snapshot) of a Stage 2 CGOF grant context."""
    return ctx & 1, [(ctx >> (1 + h)) & 1 for h in range(N)]


def snapshot(refill, hi, credits):
    """Credit vector a CGOF grant commits: refill weights of its class snapshot, or credit_q."""
    if refill:
        return [HW if hi[h] else 1 for h in range(N)]
    return list(credits)


def new_model():
    if POLICY == 0:
        return FcfsSwitchModel(N)
    if POLICY == 1:
        return RrSwitchModel(N, quantum=RR_QUANTUM)
    if POLICY == 2:
        return FaiMainSwitchModel(N, window=W)
    if POLICY == 3:
        return FaiAlg2SwitchModel(N, window=W)
    return ExperimentalSwitchModel(N, "CGOF(2:1)", window=W, high_weight=HW,
                                   ordering="eligible-round-robin")


def write_summary(name: str, payload: dict) -> None:
    """Merge one test summary into CXL_UNIFIED_RESULT_PATH (LF line endings)."""
    if not RESULT_PATH:
        return
    path = Path(RESULT_PATH)
    data = (json.loads(path.read_text(encoding="utf-8")) if path.is_file() else
            dict(config=CONFIG_TAG, dut="switch_top", policy=POLICY, policy_name=POLICY_NAME,
                 params=dict(N_SRC=N, POLICY=POLICY, RR_QUANTUM=RR_QUANTUM, FAI_W=W),
                 seed=SEED, tests={}))
    data["tests"][name] = payload
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, indent=2, sort_keys=True) + "\n", encoding="utf-8",
                    newline="\n")


class Harness:
    def __init__(self, dut, label: str, seed: int):
        self.dut, self.label = dut, label
        self.rng = random.Random(seed)
        self.model = new_model()
        self.u = None
        if CGOF:
            self.u = dut.gen_policy_cgof_stage2.u_cgof_sched
        elif FAI:
            scope = dut.gen_policy_fai_main if POLICY == 2 else dut.gen_policy_fai_alg2
            self.u = scope.u_fai_sched
        elif POLICY == 1:
            self.u = dut.gen_policy_rr.u_rr_sched
        self.sb = [deque() for _ in range(N)]  # pin scoreboard: (desc, absolute arrival edge)
        self.prev = None  # (stalled, source, desc, ctx) of the previous non-reset cycle
        self.edges = 0  # non-reset edges since the last reset edge
        self.abs_edge = 0
        self.cycles = 0
        self.tag = 0
        self.rr_ptr = 0  # independent CGOF RR pointer
        self.left_with_credit = set()
        self.cov = dict(cycles=0, resets=0, fires=0, stalls=0, held_cycles=0, full_refusals=0,
                        full_refused_while_popping=0, push_pop_same_source=0, max_occupancy=0,
                        offers_checked=0, policy_state_checks=0, zero_ts_checks=0,
                        head_ts_checks=0)
        self.cgof = dict(refill_offers=0, refill_fires=0, overwrite_fires=0,
                         inactive_credit_refills=0, reentry_fires=0, held_refill_cycles=0,
                         held_refill_push_credited=0, held_across_close=0,
                         held_refill_class_change=0, windows=0, class_changes=0, rr_wraps=0,
                         rr_skip_inactive=0, rr_skip_no_credit=0)

    def desc(self, h: int) -> int:
        self.tag += 1
        r = self.rng
        return ((self.tag & 0xFFFFFFFF) << 73) | (r.getrandbits(32) << 41) | \
            (r.getrandbits(1) << 40) | (r.getrandbits(8) << 32) | \
            ((h * 0x01000193 + r.getrandbits(32)) & 0xFFFFFFFF)

    async def start(self):
        dut = self.dut
        dut.rst_n.value = 0
        dut.i_in_valid.value = 0
        dut.i_in_desc.value = 0
        dut.i_out_ready.value = 0
        cocotb.start_soon(Clock(dut.clk, 10, unit="ns").start())
        await RisingEdge(dut.clk)
        self.model.commit(rst_n=False)
        self.abs_edge += 1
        await Timer(1, unit="ns")
        await self.reset(2)

    async def reset(self, k: int = 1, busy: bool = True):
        """Reset edges with every request input asserted (suppression is checked)."""
        for _ in range(k):
            push = {h: self.desc(h) for h in range(N)} if busy else {}
            await self.cycle(push, ready=1, rst_n=0)

    # ----- register access --------------------------------------------------------------------

    def regs(self):
        if CGOF:
            u = self.u
            cls, b, cr = int(u.cls_q.value), int(u.b_q.value), int(u.credit_q.value)
            return dict(cls=[field(cls, h, 2) for h in range(N)], idx=int(u.idx_q.value),
                        b=[field(b, h, BS_W) for h in range(N)], s=int(u.s_q.value),
                        credit=[field(cr, h, CRED_W) for h in range(N)],
                        ptr=int(u.gen_order_rr.rr_ptr_q.value))
        return None

    def inject(self, cls=None):
        """Write CGOF classes into the RTL and the model at the settled point after an edge."""
        assert CGOF
        if cls is not None:
            self.u.cls_q.value = pack([CLS_CODE[c] for c in cls], 2)
            self.model.cls = list(cls)

    def check_policy_state(self, tag: str):
        m = self.model
        if POLICY == 0 or not m.state_known:
            return
        if CGOF:
            r = self.regs()
            assert r["cls"] == [CLS_CODE[c] for c in m.classes()], \
                f"{tag} cls_q {r['cls']} != {m.classes()}"
            pos, b, s = m.window_state()
            assert r["idx"] == pos, f"{tag} idx_q {r['idx']} != {pos}"
            assert r["b"] == list(b), f"{tag} b_q {r['b']} != {list(b)}"
            assert r["s"] == s, f"{tag} s_q {r['s']} != {s}"
            assert r["credit"] == list(m.credits), f"{tag} credit_q {r['credit']} != {m.credits}"
            assert all(0 <= c <= HW for c in r["credit"]), f"{tag} credit range {r['credit']}"
            assert r["ptr"] == m.poll, f"{tag} rr_ptr_q {r['ptr']} != model {m.poll}"
        elif POLICY == 2:
            u = self.u
            cls = int(u.cls_q.value)
            rcls = [field(cls, h, 2) for h in range(N)]
            assert rcls == [CLS_CODE[c] for c in m.classes()], f"{tag} cls_q {rcls} != {m.classes()}"
            pos, b, s = m.window_state()
            bw = int(u.b_q.value)
            assert int(u.idx_q.value) == pos, f"{tag} idx_q != {pos}"
            assert [field(bw, h, BS_W) for h in range(N)] == list(b), f"{tag} b_q != {list(b)}"
            assert int(u.s_q.value) == s, f"{tag} s_q != {s}"
        elif POLICY == 1:
            assert int(self.u.ptr_q.value) == m.polling_state()[0], \
                f"{tag} ptr_q {int(self.u.ptr_q.value)} != model {m.polling_state()}"
        self.cov["policy_state_checks"] += 1

    # ----- one cycle --------------------------------------------------------------------------

    async def cycle(self, push=None, ready=0, rst_n=1):
        """One clock cycle, entered and left 1 ns after a rising edge. Returns the pre-edge
        sample; registers read right after ``await tb.cycle(...)`` are the post-edge state."""
        dut = self.dut
        push = push or {}
        valid = [h in push for h in range(N)]
        descs = [push.get(h, 0) for h in range(N)]
        dut.rst_n.value = rst_n
        dut.i_in_valid.value = sum(1 << h for h in push)
        dut.i_in_desc.value = sum(d << (DESC_W * h) for h, d in push.items())
        dut.i_out_ready.value = ready
        await FallingEdge(dut.clk)
        await ReadOnly()
        o = self.sample(ready, rst_n)
        self.check(o, ready, rst_n)
        await RisingEdge(dut.clk)
        edge = self.model.commit(bool(ready), valid, descs, bool(rst_n))
        await Timer(1, unit="ns")
        self.check_policy_state(f"[{self.label} cycle {self.cycles} post-edge]")
        self.after_edge(o, valid, descs, ready, rst_n, edge)
        return o

    def sample(self, ready, rst_n):
        dut = self.dut
        o = dict(in_ready=int(dut.o_in_ready.value), out_valid=int(dut.o_out_valid.value),
                 ready=ready, rst_n=rst_n, head_ts=int(dut.head_ts.value),
                 grant_ctx=int(dut.grant_ctx.value), held=int(dut.grant_held.value))
        o["out_source"] = int(dut.o_out_source.value) if o["out_valid"] else None
        o["out_desc"] = int(dut.o_out_desc.value) if o["out_valid"] else None
        o["fire"] = bool(o["out_valid"] and ready)
        r = self.regs()
        if r is not None:
            o.update({f"r_{k}": v for k, v in r.items()})
            o["refill"], o["hi"] = decode_ctx(o["grant_ctx"])
        return o

    def check(self, o, ready, rst_n):
        tag = f"[{self.label} cycle {self.cycles} edge {self.edges}]"
        m = self.model
        view = m.view(bool(ready), bool(rst_n))
        exp_ready = sum(int(b) << h for h, b in enumerate(view.in_ready))
        assert o["in_ready"] == exp_ready, \
            f"{tag} o_in_ready {o['in_ready']:#x} != model {exp_ready:#x}"
        assert o["out_valid"] == int(view.out_valid), f"{tag} o_out_valid {o['out_valid']} != model"
        if o["out_valid"]:
            assert (o["out_source"], o["out_desc"]) == (view.out_source, view.out_desc), \
                f"{tag} grant {o['out_source']}/{o['out_desc']:#x} != model " \
                f"{view.out_source}/{view.out_desc}"
            assert o["held"] == int(view.held), f"{tag} grant_held {o['held']} != model {view.held}"
            if CGOF:
                choice = m.choice()
                assert choice is not None and choice.source == o["out_source"], \
                    f"{tag} model choice {choice}"
                snap = snapshot(o["refill"], o["hi"], o["r_credit"])
                assert tuple(snap) == tuple(choice.credits), \
                    f"{tag} ctx refill={o['refill']} hi={o['hi']} -> {snap} != {choice.credits}"
            elif FAI:
                assert o["grant_ctx"] == view.grant_ctx, \
                    f"{tag} grant_ctx {o['grant_ctx']:#x} != model {view.grant_ctx}"
            else:
                assert o["grant_ctx"] == 0, f"{tag} grant_ctx {o['grant_ctx']} != 0"
            self.cov["offers_checked"] += 1
        if TS_EN:
            for h in range(N):
                if view.head_valid[h]:
                    ts = field(o["head_ts"], h, TS_W)
                    assert ts == view.head_ts[h], \
                        f"{tag} head_ts[{h}] {ts:#x} != model {view.head_ts[h]:#x}"
            self.cov["head_ts_checks"] += 1
        else:
            # L_TS_EN == 0 (RR / Stage 2 CGOF): no timestamp storage, head_ts is all-zero always
            assert o["head_ts"] == 0, f"{tag} head_ts {o['head_ts']:#x} != 0 without arrival metadata"
            self.cov["zero_ts_checks"] += 1
        self.check_policy_state(tag)
        if CGOF:
            assert o["r_ptr"] == self.rr_ptr, f"{tag} rr_ptr_q {o['r_ptr']} != independent {self.rr_ptr}"
        # ---- model-free pin rules ----
        if not rst_n:
            assert o["in_ready"] == 0 and o["out_valid"] == 0, f"{tag} outputs not suppressed in reset"
            return
        active = [h for h in range(N) if self.sb[h]]
        for h in range(N):
            occ = len(self.sb[h])
            assert ((o["in_ready"] >> h) & 1) == int(occ < DEPTH), \
                f"{tag} source {h} ready with scoreboard occupancy {occ}"
        assert o["out_valid"] == int(bool(active)), f"{tag} out_valid {o['out_valid']} with {active}"
        if o["out_valid"]:
            q = self.sb[o["out_source"]]
            assert q, f"{tag} output from empty source {o['out_source']} (bypass?)"
            assert q[0][0] == o["out_desc"], f"{tag} out_desc is not the oldest of its source"
        if self.prev is not None and self.prev[0]:
            _, src, d, ctx = self.prev
            assert o["out_valid"] and (o["out_source"], o["out_desc"], o["grant_ctx"]) == \
                (src, d, ctx), f"{tag} stalled grant {src} was not held unchanged"
            assert o["held"], f"{tag} grant_held low on a held cycle"
            self.cov["held_cycles"] += 1
            if CGOF and o["refill"]:
                self.cgof["held_refill_cycles"] += 1
                if any(o["r_credit"][h] > 0 for h in active):
                    self.cgof["held_refill_push_credited"] += 1
        else:
            assert not o["held"], f"{tag} grant_held without a previous stall"
        if CGOF and o["out_valid"] and not o["held"]:
            credit = o["r_credit"]
            elig = [h for h in active if credit[h] > 0]
            assert o["refill"] == int(not elig), f"{tag} refill {o['refill']} with credited {elig}"
            pool = elig or active
            ptr = self.rr_ptr
            exp = min(pool, key=lambda h: (h - ptr) % N)
            if ptr not in active:
                self.cgof["rr_skip_inactive"] += 1
            elif ptr not in pool:
                self.cgof["rr_skip_no_credit"] += 1
            assert o["out_source"] == exp, \
                f"{tag} offered {o['out_source']}, eligible RR choice {exp} of {pool} (ptr {ptr})"
            assert o["hi"] == class_high(o["r_cls"]), f"{tag} class snapshot {o['hi']} != {o['r_cls']}"
            if o["refill"]:
                self.cgof["refill_offers"] += 1
                if any(credit[h] > 0 for h in range(N) if h not in active):
                    self.cgof["inactive_credit_refills"] += 1

    def after_edge(self, o, valid, descs, ready, rst_n, edge):
        tag = f"[{self.label} cycle {self.cycles} after-edge]"
        self.cycles += 1
        self.cov["cycles"] += 1
        self.abs_edge += 1
        post = self.regs()
        if CGOF:
            if not rst_n:
                self.rr_ptr = 0
            elif o["fire"]:
                self.rr_ptr = (o["out_source"] + 1) % N
                self.cgof["rr_wraps"] += int(o["out_source"] == N - 1)
            assert post["ptr"] == self.rr_ptr, f"{tag} rr_ptr_q {post['ptr']} != {self.rr_ptr}"
        if not rst_n:
            if CGOF:
                assert post == dict(cls=[0] * N, idx=0, b=[0] * N, s=0, credit=[0] * N, ptr=0), \
                    f"{tag} reset state {post}"
            self.sb = [deque() for _ in range(N)]
            self.prev = None
            self.edges = 0
            self.left_with_credit = set()
            self.cov["resets"] += 1
            return
        self.edges += 1
        src = o["out_source"] if o["fire"] else None
        if CGOF:
            if src is not None:
                base = snapshot(o["refill"], o["hi"], o["r_credit"])
                assert base[src] >= 1, f"{tag} fired source {src} without credit {base}"
                base[src] -= 1
                assert post["credit"] == base, f"{tag} credit_q {post['credit']} != {base}"
                self.cgof["refill_fires"] += o["refill"]
                self.cgof["overwrite_fires"] += int(bool(o["refill"] and any(o["r_credit"])))
                if o["refill"]:
                    self.left_with_credit = set()
                elif src in self.left_with_credit:
                    self.cgof["reentry_fires"] += 1
                    self.left_with_credit.discard(src)
            else:
                assert post["credit"] == o["r_credit"], f"{tag} credit_q changed without a fire"
            closing = o["r_idx"] == W - 1
            assert post["idx"] == (0 if closing else o["r_idx"] + 1), f"{tag} idx_q step"
            assert (edge.closing is not None) == closing, f"{tag} model/RTL closing edge disagree"
            if closing:
                self.cgof["windows"] += 1
                self.cgof["class_changes"] += int(post["cls"] != o["r_cls"])
                if o["out_valid"] and not ready:
                    self.cgof["held_across_close"] += 1
                    if o["refill"] and o["hi"] != class_high(post["cls"]):
                        self.cgof["held_refill_class_change"] += 1
        if src is not None:
            d, _ = self.sb[src].popleft()
            assert d == o["out_desc"]
            self.cov["fires"] += 1
        for h in range(N):
            if valid[h]:
                if (o["in_ready"] >> h) & 1:
                    self.sb[h].append((descs[h], self.abs_edge))
                    self.cov["push_pop_same_source"] += int(h == src)
                else:
                    self.cov["full_refusals"] += 1
                    self.cov["full_refused_while_popping"] += int(h == src)
            self.cov["max_occupancy"] = max(self.cov["max_occupancy"], len(self.sb[h]))
            if CGOF and not self.sb[h] and post["credit"][h] > 0:
                self.left_with_credit.add(h)
        stalled = bool(o["out_valid"] and not ready)
        self.cov["stalls"] += int(stalled)
        self.prev = (stalled, o["out_source"], o["out_desc"], o["grant_ctx"]) if stalled else None

    def summary(self, name: str, extra=None):
        out = dict(config=CONFIG_TAG, test=name, policy=POLICY, policy_name=POLICY_NAME,
                   coverage=dict(self.cov), oracle=type(self.model).__name__)
        if CGOF:
            out["cgof"] = dict(self.cgof)
        out.update(extra or {})
        write_summary(name, out)
        self.dut._log.info("%s %s summary %s", CONFIG_TAG, name, json.dumps(out, sort_keys=True))
        return out


async def new_harness(dut, name: str) -> Harness:
    seed = (SEED * 1_000_003 + sum(map(ord, name))) & 0xFFFFFFFF
    dut._log.info("test %s config %s policy %s harness seed %d", name, CONFIG_TAG, POLICY_NAME, seed)
    tb = Harness(dut, name, seed)
    await tb.start()
    return tb


def full(*pairs):
    """Credit vector of length N: listed (source, value) pairs, every other source HW."""
    v = [HW] * N
    for h, c in pairs:
        v[h] = c
    return v


def check_structure(dut):
    """Port widths, policy-slot structure and storage of the elaborated switch_top."""
    assert len(dut.i_in_valid) == N and len(dut.o_in_ready) == N
    assert len(dut.i_in_desc) == N * DESC_W and len(dut.o_out_desc) == DESC_W
    assert len(dut.o_out_source) == SRC_W
    assert len(dut.grant_ctx.value) == CTX_W, f"grant_ctx width {len(dut.grant_ctx.value)}"
    assert len(dut.head_ts.value) == N * TS_W
    names = [p for p, _kind in hierarchy_paths(dut)]
    assert len([p for p in names if p.endswith(".desc_mem_q")]) == N, "descriptor storage per source"
    info = dict(paths=len(names))
    if CGOF:
        bad = [p for p in names if any(tok in p for tok in FORBIDDEN_STAGE2_PATHS)]
        assert bad == [], f"Stage 2 CGOF must not elaborate {bad}"
        sched = [p for p in names if "gen_policy_cgof_stage2.u_cgof_sched" in p]
        assert sched, "gen_policy_cgof_stage2.u_cgof_sched missing"
        rr = [p for p in names if p.endswith("gen_order_rr.rr_ptr_q")]
        assert rr == [f"{dut._path}.gen_policy_cgof_stage2.u_cgof_sched.gen_order_rr.rr_ptr_q"], rr
        u = dut.gen_policy_cgof_stage2.u_cgof_sched
        widths = dict(cls_q=len(u.cls_q.value), idx_q=len(u.idx_q.value), b_q=len(u.b_q.value),
                      s_q=len(u.s_q.value), credit_q=len(u.credit_q.value),
                      rr_ptr_q=len(u.gen_order_rr.rr_ptr_q.value),
                      held_ctx_q=len(dut.u_out_hold.held_ctx_q.value))
        expect = dict(cls_q=2 * N, idx_q=IDX_W, b_q=N * BS_W, s_q=BS_W, credit_q=N * CRED_W,
                      rr_ptr_q=SRC_W, held_ctx_q=CTX_W)
        assert widths == expect, f"state widths {widths} != {expect}"
        info["state_bits"] = widths
    elif TS_EN:
        assert len([p for p in names if "ts_mem_q" in p]) == N, "timestamp storage per source"
        assert [p for p in names if "arrival_cnt_q" in p] == [f"{dut._path}.gen_arrival_ts.arrival_cnt_q"]
    else:
        assert [p for p in names if any(t in p for t in FORBIDDEN_STAGE2_PATHS[:4])] == [], \
            "RR must not elaborate arrival metadata"
    return info


# ==================================================================================================
# Directed Stage 2 CGOF tests (POLICY 4 only)
# ==================================================================================================


@cocotb.test(skip=not CGOF)
async def test_01_reset_and_directed_cgof_stage2(dut):
    """Hand-derived Stage 2 CGOF (2:1, eligible RR) sequences on the unified switch_top.
    All classes H after reset, refill vector = 2 for every source unless injected."""
    tb = await new_harness(dut, "directed_cgof_stage2")
    results = dict(structure=check_structure(dut))

    # --- (a) reset suppression and reset state ---
    for _ in range(2):
        o = await tb.cycle({h: tb.desc(h) for h in range(N)}, ready=1, rst_n=0)
        assert o["in_ready"] == 0 and o["out_valid"] == 0, "outputs not suppressed in reset"
    assert tb.regs() == dict(cls=[0] * N, idx=0, b=[0] * N, s=0, credit=[0] * N, ptr=0)
    o = await tb.cycle()
    assert o["in_ready"] == (1 << N) - 1 and o["out_valid"] == 0 and o["head_ts"] == 0
    assert o["r_credit"] == [0] * N and o["r_cls"] == [0] * N and o["r_ptr"] == 0

    # --- (b) refill from empty, held refill, exhaustion, inactive does not block, overwrite ---
    # pushes src0 @e1..e3, src1 @e4 with ready 0 (src0 refill offer latched, held), then drain:
    #   0 (refill) 1 0 0 (refill); pointer after each fire 1 2 1 1
    await tb.reset()
    for h in (0, 0, 0, 1):
        await tb.cycle({h: tb.desc(h)}, ready=0)
    seq, ptrs = [], []
    for _ in range(4):
        o = await tb.cycle({}, ready=1)
        assert o["fire"]
        seq.append((o["out_source"], o["refill"], tb.regs()["credit"]))
        ptrs.append(tb.regs()["ptr"])
    expect = [(0, 1, full((0, 1))), (1, 0, full((0, 1), (1, 1))), (0, 0, full((0, 0), (1, 1))),
              (0, 1, full((0, 1)))]
    assert seq == expect, f"(b) {seq} != {expect}"
    assert ptrs == [1, 2, 1, 1], f"(b) RR pointer {ptrs}"
    assert tb.cgof["overwrite_fires"] >= 1 and tb.cgof["inactive_credit_refills"] >= 1
    results["refill_basics"] = dict(sequence=seq, rr_pointer=ptrs)

    # --- (c) 2:1 High/Low credit round: src0 Low, src1 High, both backlogged ---
    await tb.reset()
    tb.inject(cls=["L"] + ["H"] * (N - 1))
    limit = min(W - 8, 900)
    rounds, cur = [], None
    while tb.edges < limit:
        o = await tb.cycle({0: tb.desc(0), 1: tb.desc(1)},
                           int(tb.edges % 7 != 6 or tb.edges < limit // 2))
        if o["fire"]:
            if o["refill"]:
                if cur is not None:
                    rounds.append(cur)
                cur = [0, 0]
            if cur is not None:
                cur[o["out_source"]] += 1
    complete = rounds[1:]
    assert len(complete) >= 5, f"(c) too few rounds {rounds}"
    assert all(r == [1, HW] for r in complete), f"(c) rounds {complete} != [1, 2]"
    assert tb.regs()["cls"] == [1] + [0] * (N - 1), "(c) classes must stay fixed"
    results["round_2to1"] = dict(rounds=len(complete), per_round=[1, HW])

    # --- (d) re-entry keeps credit, held refill across push of a credited source, wrap ---
    await tb.reset()
    await tb.cycle({1: tb.desc(1)}, ready=0)
    for _ in range(3):
        await tb.cycle({0: tb.desc(0)}, ready=0)
    seq = []
    o = await tb.cycle({}, ready=1)
    seq.append((o["out_source"], o["refill"], o["held"], tb.regs()["credit"]))
    o = await tb.cycle({1: tb.desc(1)}, ready=1)  # src1 re-enters with its remaining credit
    seq.append((o["out_source"], o["refill"], o["held"], tb.regs()["credit"]))
    for _ in range(2):
        o = await tb.cycle({}, ready=1)
        seq.append((o["out_source"], o["refill"], o["held"], tb.regs()["credit"]))
    expect = [(1, 1, 1, full((1, 1))), (0, 0, 0, full((0, 1), (1, 1))),
              (1, 0, 0, full((0, 1), (1, 0))), (0, 0, 0, full((0, 0), (1, 0)))]
    assert seq == expect, f"(d) {seq} != {expect}"
    assert tb.cgof["reentry_fires"] >= 1, "(d) src1 re-entry on its remaining credit"
    o = await tb.cycle({}, ready=0)
    assert o["out_source"] == 0 and o["refill"] == 1 and not o["held"]
    o = await tb.cycle({2: tb.desc(2)}, ready=0)  # credited src2 arrives while the refill is held
    assert o["held"]
    o = await tb.cycle({}, ready=0)
    assert o["held"] and o["refill"] == 1 and tb.regs()["credit"][2] == HW
    assert tb.cgof["held_refill_push_credited"] >= 1
    o = await tb.cycle({}, ready=1)
    assert o["fire"] and o["out_source"] == 0 and tb.regs()["credit"] == full((0, HW - 1))
    o = await tb.cycle({}, ready=1)
    assert o["fire"] and o["out_source"] == 2 and o["refill"] == 0
    assert tb.regs()["credit"] == full((0, HW - 1), (2, HW - 1))
    assert not any(tb.sb) and N - 1 in tb.left_with_credit
    await tb.cycle({N - 1: tb.desc(N - 1)}, ready=1)
    o = await tb.cycle({}, ready=1)
    assert o["fire"] and o["out_source"] == N - 1 and o["refill"] == 0
    assert tb.regs()["credit"] == full((0, HW - 1), (2, HW - 1), (N - 1, HW - 1))
    assert tb.regs()["ptr"] == 0 and tb.cgof["rr_wraps"] >= 1, "(d) pointer wraps N-1 -> 0"
    results["reentry_held_refill"] = dict(sequence=seq)

    # --- (e) RR pointer advance (grant+1)%N, hold while stalled, skip idle / no-credit, wrap ---
    await tb.reset()
    last = N - 1
    seq, ptrs = [], []

    async def fire():
        o = await tb.cycle({}, ready=1)
        assert o["fire"]
        seq.append((o["out_source"], o["refill"]))
        ptrs.append(tb.regs()["ptr"])

    await tb.cycle({0: tb.desc(0)}, ready=0)
    await tb.cycle({2: tb.desc(2)}, ready=0)
    await tb.cycle({1: tb.desc(1)}, ready=0)
    for _ in range(3):
        await fire()
    assert seq == [(0, 1), (1, 0), (2, 0)], f"(e) step 1 {seq}"
    seq.clear()
    await tb.cycle({0: tb.desc(0), last: tb.desc(last)}, ready=0)
    o = await tb.cycle({}, ready=0)
    assert o["out_valid"] and not o["held"]
    o = await tb.cycle({1: tb.desc(1)}, ready=0)
    assert o["held"] and o["r_ptr"] == 3, "(e) pointer must not move while the grant is held"
    for _ in range(3):
        await fire()
    assert seq == [(last, 0), (0, 0), (1, 0)], f"(e) step 2 {seq}"
    assert tb.regs()["credit"] == full((0, 0), (1, 0), (2, 1), (last, 1))
    seq.clear()
    skip_credit0, skip_idle0 = tb.cgof["rr_skip_no_credit"], tb.cgof["rr_skip_inactive"]
    await tb.cycle({last: tb.desc(last)}, ready=1)
    await fire()
    await tb.cycle({0: tb.desc(0), 2: tb.desc(2)}, ready=1)
    await fire()
    await fire()
    assert seq == [(last, 0), (2, 0), (0, 1)], f"(e) step 3 {seq}"
    assert ptrs == [1, 2, 3, 0, 1, 2, 0, 3, 1], f"(e) RR pointer sequence {ptrs}"
    assert tb.cgof["rr_skip_no_credit"] > skip_credit0, "(e) no-credit pointer source not skipped"
    assert tb.cgof["rr_skip_inactive"] > skip_idle0, "(e) idle pointer source not skipped"
    results["rr_pointer"] = dict(rr_pointer=ptrs)

    # --- (f) FIFO full-before-pop refusal, no empty bypass, 105-bit integrity ---
    await tb.reset()
    o = await tb.cycle({0: tb.desc(0)}, ready=1)
    assert o["out_valid"] == 0, "(f) push into an empty FIFO must not bypass"
    for i in range(DEPTH - 1):
        o = await tb.cycle({0: tb.desc(0)}, ready=0)
        assert o["in_ready"] & 1, f"(f) source 0 not ready at occupancy {i + 1}"
    o = await tb.cycle({0: tb.desc(0)}, ready=1)
    assert not (o["in_ready"] & 1) and o["fire"], "(f) full FIFO must refuse on the popping edge"
    o = await tb.cycle({0: tb.desc(0)}, ready=0)
    assert o["in_ready"] & 1, "(f) after the pop the FIFO has room again"
    await tb.reset()
    pattern = (DESC_MASK, 0, 1 << 104, 0x15555555555555555555555555 & DESC_MASK)
    for dsc in pattern:
        await tb.cycle({N - 1: dsc}, ready=0)
    got = []
    for _ in range(4):
        o = await tb.cycle({}, ready=1)
        got.append(o["out_desc"])
    assert got == list(pattern), "(f) 105-bit integrity"
    assert tb.cov["full_refused_while_popping"] >= 1

    # --- (g) W64 only: refill snapshot held across a closing edge keeps the old High weight ---
    if W == 64:
        await tb.reset()
        while tb.edges < W:
            await tb.cycle({0: tb.desc(0)}, ready=1)
        assert tb.regs()["cls"][0] == CLS_CODE["B_H"], "(g) hog src0 -> B_H after edge W"
        while tb.edges < 2 * W - 4:
            await tb.cycle({0: tb.desc(0)}, ready=1)
        while tb.regs()["credit"][0] != 0 and tb.edges < 2 * W - 2:
            await tb.cycle({0: tb.desc(0)}, ready=1)
        assert tb.regs()["credit"][0] == 0 and tb.edges <= 2 * W - 2
        o = await tb.cycle({}, ready=0)  # refill offer latched while src0 is still High
        assert o["refill"] == 1 and o["out_source"] == 0 and not o["held"] and o["hi"][0] == 1
        while tb.edges < 2 * W:
            await tb.cycle({}, ready=0)
        assert tb.regs()["cls"][0] == CLS_CODE["L"], "(g) src0 Low after closing edge 2W"
        assert tb.cgof["held_across_close"] >= 1 and tb.cgof["held_refill_class_change"] >= 1
        credits = []
        for _ in range(4):
            o = await tb.cycle({0: tb.desc(0)}, ready=1)
            assert o["fire"] and o["out_source"] == 0
            credits.append((o["held"], o["refill"], tb.regs()["credit"][0]))
        expect = [(1, 1, 1), (0, 0, 0), (0, 1, 0), (0, 1, 0)]
        assert credits == expect, f"(g) {credits} != {expect}"
        results["held_refill_across_close"] = dict(sequence=credits)

    # drain, then a final reset restores the reset state
    while any(tb.sb):
        await tb.cycle({}, ready=1)
    await tb.reset(2)
    assert tb.regs() == dict(cls=[0] * N, idx=0, b=[0] * N, s=0, credit=[0] * N, ptr=0)
    tb.summary("test_01_reset_and_directed_cgof_stage2", results)


# ==================================================================================================
# Randomized parity, every policy
# ==================================================================================================


@cocotb.test()
async def test_02_randomized_parity(dut):
    """Seeded mixed traffic (uniform / hog / burst / sparse / saturate phases), random and bursty
    i_out_ready stalls and sporadic resets, cycle-exact against the policy's oracle."""
    tb = await new_harness(dut, "randomized_parity")
    structure = check_structure(dut)
    r = tb.rng
    phases = ("uniform", "hog", "burst", "sparse", "saturate")
    phase_len = max(200, CYCLES // 10)
    random_resets = 0
    for k in range(CYCLES):
        phase = phases[(k // phase_len) % len(phases)]
        hog = (k // (phase_len * len(phases))) % N
        if phase == "uniform":
            push = {h: tb.desc(h) for h in range(N) if r.random() < 1.2 / N}
            ready = int(r.random() < 0.8)
        elif phase == "hog":
            push = {h: tb.desc(h) for h in range(N) if r.random() < (0.95 if h == hog else 0.05)}
            ready = int(r.random() < 0.9)
        elif phase == "burst":
            on = (k // 40) % 3 == 0
            push = {h: tb.desc(h) for h in range(N) if on and r.random() < 0.7}
            ready = int((k // 25) % 4 != 3)
        elif phase == "sparse":
            push = {h: tb.desc(h) for h in range(N) if r.random() < 0.03}
            ready = int(r.random() < 0.5)
        else:
            push = {h: tb.desc(h) for h in range(N)}
            ready = int(r.random() < 0.97)
        if (k > 0 and r.random() < 0.0004) or k == CYCLES // 2:
            random_resets += 1
            await tb.reset(1 + r.randrange(2))
            continue
        await tb.cycle(push, ready)
    while any(tb.sb):
        await tb.cycle({}, ready=1)
    c = tb.cov
    assert c["fires"] > CYCLES // 4, "random traffic delivered too little"
    assert random_resets >= 1 and c["stalls"] > 50 and c["held_cycles"] > 0
    assert c["full_refusals"] > 0 and c["offers_checked"] > 0
    if TS_EN:
        assert c["head_ts_checks"] == c["cycles"]
    else:
        assert c["zero_ts_checks"] == c["cycles"]
    if CGOF:
        d = tb.cgof
        assert d["refill_fires"] > 0 and d["rr_wraps"] > 0 and d["rr_skip_inactive"] > 0
        assert d["overwrite_fires"] > 0 and d["held_refill_cycles"] > 0
        if SMALL_W:
            assert d["windows"] > 10
    tb.summary("test_02_randomized_parity",
               dict(cycles=CYCLES, random_resets=random_resets, structure=structure,
                    result="PASS"))
