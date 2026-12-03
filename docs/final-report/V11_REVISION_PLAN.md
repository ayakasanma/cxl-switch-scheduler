# CXL Scheduler V11 — Readability-First Revision & Targeted N=16 RTL Validation Plan

- **Baseline Release**: `output/pdf/cxl-scheduler-v10-20261128.pdf` (9 pages, SHA-256 `d95805d7df0ee21b5123bc908da9f78e85fe92af37bffc58e7ee9735b9cc1a50`, Round 5 SuperARIS Claim Audit PASS / Review 9.5/10)
- **Target Release**: `output/pdf/cxl-scheduler-v11-20261129.pdf` (`docs/final-report/main-v11.tex` + `docs/final-report/sections/hotnets-body-v11.tex` + `sections/appendix-v11.tex`)
- **Stage Gate**: **Stage A** (Revision Plan + 20-seed Reference Models + Claude Code N=16 Testbench Delegation + 2,100-run Verilator/cocotb RTL Validation) completes with `enter_plan_mode` hand-back before **Stage B** (Figures 1–9 + Gemini LaTeX Authoring + SuperARIS Cross-Family Audit & Review + Development Report Update).

## 0. Immutable Constraints and Boundaries

1. **Zero Modifications to Frozen Files**: Do not modify `rtl/`, `refc/`, V7/V8/V9/V10 TeX or PDF artifacts, `docs/final-report/improvement-20261028/`, or `docs/final-report/update-20261029/`.
2. **Exact N=16 RTL Boundary (`N_SRC=16, DEPTH=16, FAI_W=5000000`)**:
   - `Main` (`POLICY=2, RR_QUANTUM=10`), `RR10` (`POLICY=1, RR_QUANTUM=10`), and `RR1` (`POLICY=1, RR_QUANTUM=1`) execute on `switch_top` (`rtl/filelist_switch.f`).
   - `CGOF (2:1, OF)` (`HIGH_WEIGHT=2, ELIGIBLE_RR=0`) and `Stage 2 CGOF (2:1, RR)` (`HIGH_WEIGHT=2, ELIGIBLE_RR=1`, elaborating `L_TS_EN=0`, zero `ts_mem_q`, zero `arrival_cnt_q`) execute on `cgof_unit_top` (`rtl/experimental/filelist_cgof_unit.f`).
   - Both wrappers instantiate identical per-host 16-entry `cxl_desc_fifo` instances (`DESC_W=105`), identical `cxl_out_hold` output staging, and an identical single `R/W` egress port. Document unified `switch_top` integration of CGOF for FastX SAED32 re-synthesis as an explicit post-V11 item rather than fabricating or modifying audited SAED32 numbers.
3. **Delegation & Verification Policy**:
   - Only `rtl-agent-team:testbench-dev` via Claude Code CLI (`claude-opus-5-5`, `--effort medium`; fallback `GPT6.1 Sol` high only if quota exhausted) authors `sim/experimental/test_v11_n16_benchmarks_rtl.py`.
   - Every benchmark and Stage 2 structural invariant requires `BIT_EXACT` cycle-by-cycle parity between Verilator 5.052 + cocotb 2.1.0 RTL runs and the Python reference models (`FaiMainSwitchModel`, `RrSwitchModel`, `ExperimentalSwitchModel`).
   - Text hygiene: LF (`\n`) line endings and zero `U+00B7` middle dots in all repository outputs.

---

## 1. Priority 1 — Readability and Academic Presentation Plan

Preserve the proven 7-section paper flow while eliminating insider jargon, compressing hardware density, and making figures self-explanatory:

| Section | V10 Pain Point | V11 Readability Upgrade |
|---|---|---|
| **Abstract** | Dense hardware flags and internal experiment labels early on | 4-sentence arc: CXL single-port burst interference -> credit-gated asymmetric service + burst fragmentation insight -> headline N=16 hardware cost (0.64% area/no timestamps in Stage 2) and multi-Heavy / closed-loop / SLO gains |
| **Sec 1 (Intro)** | Jumps quickly into FAI/CGOF acronyms without isolating conflict | State the core scheduling tension (tail latency for latency-sensitive sparse ops vs burst completion time & fairness for bandwidth-heavy ops) plus a reader roadmap |
| **Sec 2 (Classification & Related Work)** | Heavy/Sparse traffic conflated mentally with High/Low classes | Add a **13-term Terminology Glossary** table separating traffic regimes (`Heavy` vs `Sparse`), dynamic scheduler assignments (`High` vs `Low`), scheduler grant credits vs CXL link flit credits, and burst vs per-flit stalls |
| **Sec 3 (Datapath & Policies)** | Single small diagram and dense prose for 5 policies | **3-panel Figure 1**: (a) Top-level 16-FIFO + Hold + Port datapath, (b) Per-cycle arbitration pipeline, (c) Visual grant comparison (`FCFS`, `Main FAI`, `RR10`, `RR1`, `CGOF 2:1 OF`, `Stage 2 CGOF 2:1 RR`) + simplified PPA Table 2 |
| **Sec 4 (Workloads & Metrics)** | Metrics defined late or informally | Early metric box + equations defining `Sparse P99`, `Heavy Gap`, `Burst FCT` (`B=8` req/burst), `Weighted Speedup`, and `SLO-Constrained Goodput`, plus clear separation of synthetic bursts, closed-loop apps, and swept-load SLO probes |
| **Sec 5 (Experimental Results)** | Preserves V10 N4 & N16 independent/same-cycle results, adds 3 new RTL benchmarks | Keep established V10 N4 trained burst & N16 finite-Heavy/same-cycle tables intact; integrate **RTL-backed** N=16 Multi-Heavy (`B1`), Closed-Loop (`B2`), and SLO Goodput (`B3`) with new Figures 7–9 and crisp takeaway headers |
| **Sec 6 (Discussion & Decision Matrix)** | Lacks clear practitioner policy selection guide | Include an explicit **Practitioner Decision Matrix** (`workload profile -> recommended policy -> trade-off`), honest `Stage 2 CGOF (2:1, RR)` long-compute caveat (`H=4, T_comp=300`), and hardware integration limits |
| **Sec 7 (Conclusion) & Appendix A** | Compact wrap-up without artifact map | Structured conclusions, V10-to-V11 changelog, explicit open blockers, and Appendix A Reproducibility / Artifact Provenance table |

---

## 2. Priority 2 — Theoretical Contribution & Benchmark Coverage

### Analytical Burst-Fragmentation Argument (`CGOF 2:1 > RR1`)

Consider `H` simultaneously backlogged Heavy hosts alongside `(N - H)` Sparse hosts issuing `B`-request bursts (`B = 8` descriptors/burst; single egress port delivering 1 descriptor/cycle):
- Under fine-grained `RR1` (`quantum = 1`), the round-robin pointer interleaves single grants across all `H` active Heavy queues (plus `~1` Sparse arrival window per round), delaying final completion of an individual 8-request burst until peers advance through `H + 1` active slots per round:
  `E[T_RR1] ~ B * (H + 1)` (predicted `16 / 24 / 40 / 72` cycles at `H = 1, 2, 4, 8`; exploratory 6-seed model observed `18.01 / 26.00 / 42.09 / 73.25` cycles).
- Under asymmetric `CGOF (2:1, OF)` (`high_weight = 2` grant credits before Low/peer rotation, prioritizing eligible Sparse bursts over saturated Heavy queues while preserving oldest-first tie-breaking), an 8-request Sparse burst drains roughly `2x` faster relative to Heavy interleaving:
  `E[T_CGOF] ~ (B / 2) * (H + 2) = 4 * (H + 2)` (predicted `12 / 16 / 24 / 40` cycles at `H = 1, 2, 4, 8`; exploratory 6-seed model observed `13.44 / 16.80 / 24.24 / 38.48`, reaching `1.90x` lower burst FCT than `RR1` at `H = 8`).
- Under **SLO-constrained shared tenancy** (`H = 4` Heavy, `12` Sparse, `ready_p = 0.90`, joint bounds `Sparse P99 <= 40` cycles and `Burst FCT P99 <= 48` cycles), `RR1` fails above `HvLoad = 0.40`, `Main` and `RR10` fail above `0.60`, whereas `CGOF (2:1)` sustains both SLOs up to `HvLoad = 0.85` (`2.125x` sustainable Heavy goodput relative to `RR1`).

### Three N=16 Benchmarks (`21` Configs x `5` Policies x `20` Seeds = `2,100` RTL Runs)

1. **Benchmark 1 — Multi-Heavy Contention Scaling (`B1`, 4 configs)**:
   - Sweep `H in {1, 2, 4, 8}` saturated Heavy hosts + `(16 - H)` Sparse hosts issuing independent `B = 8` bursts per `1,024`-cycle block over `horizon = 8,192` cycles (`ready_p = 1.0`), recording `Sparse P99`, `Burst FCT Mean/P99`, `Heavy Gap Max/Mean`, and `Eq1` classifier check.
2. **Benchmark 2 — Closed-Loop Barrier-ed Sparse Applications (`B2`, 5 configs)**:
   - `(H, T_comp, horizon) in {(1, 40, 12000), (4, 60, 12000), (8, 80, 12000), (4, 300, 20000), (8, 300, 20000)}` with `B = 8` bursts (`ready_p = 1.0`), comparing `Burst FCT Mean/P99`, `Weighted Speedup (WS)`, `Harmonic Speedup (HS)`, `Sparse Bursts`, `Heavy Gap`, and `Eq1` check — explicitly testing both the `CGOF > RR1` regime and the `H = 4, T_comp = 300` regime where `Stage 2 CGOF (2:1, RR)` regresses relative to timestamped `OF`.
3. **Benchmark 3 — Joint SLO-Constrained Goodput (`B3`, 12 configs)**:
   - Sweep `total_heavy_p in {0.20, 0.30, 0.40, 0.45, 0.50, 0.55, 0.60, 0.65, 0.70, 0.75, 0.80, 0.85}` (`H = 4` Heavy + `12` Sparse issuing `B = 8` bursts per `1,024`-cycle block, `horizon = 8,192` + full queue drain, `ready_p = 0.90`), bracketed cleanly across the `RR1` (`0.40 -> 0.45`), `Main/RR10` (`0.60 -> 0.70`), and `CGOF` (`0.85`) SLO boundaries.

---

## 3. Priority 3 — Stage A Execution Schedule & Verification Plan

| Stage A Step | Deliverable | Verification Criteria |
|---|---|---|
| **Step 1** | `docs/final-report/V11_REVISION_PLAN.md` | Plan aligns V10 preservation, 3-benchmark equations, and Stage A/B gate |
| **Step 2** | `scripts/run_v11_n16_benchmarks_model.py` + `scripts/test_v11_n16_benchmarks.py` | Exact 6-seed parity against exploration baseline; full 20-seed (`101..120`) generation (`artifacts/implementation/v11-n16-rtl-20261129/`); `pytest` PASS |
| **Step 3** | `.setup-logs/implementation/v11-rtl-20261129/prompt_tb.md` + `sim/experimental/test_v11_n16_benchmarks_rtl.py` (Claude Code `rtl-agent-team:testbench-dev`) | Claude session metadata verified (`claude-opus-5-5`, medium effort or documented fallback); `py_compile` PASS; full audit logs preserved |
| **Step 4** | `scripts/run_v11_n16_benchmarks_rtl.py` + 2,100 Verilator/cocotb RTL runs | 5/5 Verilator lint (`0` diagnostics), `--pilot` 105/105 `BIT_EXACT`, `--full` 2,100/2,100 `BIT_EXACT`, 420/420 Stage 2 zero-TS hierarchy assertions PASS, comparison Markdown/CSV/JSON generated |
| **Step 5** | Hand-back via `enter_plan_mode` | Deliver verified 20-seed RTL tables, artifact hashes, and any surprises so Stage B plotting & LaTeX drafting proceed on ground truth |
