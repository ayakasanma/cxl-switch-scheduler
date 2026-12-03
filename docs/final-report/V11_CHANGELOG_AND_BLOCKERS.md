# CXL Scheduler V11 Changelog, SHA-256 Provenance, and Open Blockers

- **Release PDF**: [`output/pdf/cxl-scheduler-v11-20261129.pdf`](file:///C:/Users/jay92/Documents/Coding%20Space/CXL/cxl-scheduler/output/pdf/cxl-scheduler-v11-20261129.pdf) (`555,597` bytes, **15 US Letter pages**, `DIAG_COUNT=0`, SHA-256 `c73127b9f687874920aa976b3c23c2b2277f5de61e949c9e2d4da3959fa7f787`, byte-identical to `.setup-logs/report-v11-20261129/build-r6/main-v11.pdf`).
- **Base Git Revision**: `0b83fe12e306bc604450919fc796af85c7c3fe12` (all V10 scripts/PDFs, `refc/`, `docs/final-report/improvement-20261028/`, `docs/final-report/update-20261029/`, and committed RTL files remain unmodified; `rtl/experimental/cgof_unit_top.sv` retains its pre-existing working-tree Stage 2 `L_TS_EN` parameter edit at SHA-256 `4517491f52d19c6c7e8ad10afacf0228b30bde5be3f9c42fb80e9ab0a8b17698`).

---

## 1. V10 (9 Pages) -> V11 (15 Pages) Changelog

| V11 Location | Addition / Revision | Backing Evidence & Key Refinement |
| --- | --- | --- |
| **Page 1 (Abstract, Sec 1)** | Reorganized Abstract paragraph 2 into three crisp findings (`(1) Burst isolation`, `(2) Application & SLO headroom`, `(3) Zero-timestamp silicon`) plus explicit Main FAI / RR1 win boundary; added accessible cycle-level egress problem framing and contribution bullets. | Resolves Review R2 `W3`, `W4` (`Main FAI highest` beside `+31.5%` at `(8,80)`), `W6` (`result-level bit-exact` + `11/11` traced), and Audit `F1` (`Burst FCT Mean` at `H>=4` + all metrics at `H=8`). |
| **Pages 2–3 (Sec 2, Table 1, Fig 1, Sec 3.1)** | Expanded Classifier & Hysteresis (Sec 2.1), added explicit DRR/WFQ packet-scheduler contrast (Sec 2.2), added 13-term Glossary (**Table 1** distinguishing Heavy/Sparse vs. High/Low and local CGOF credits vs. CXL link credits), and upgraded **Figure 1** to a 3-panel vector diagram (`(a) Shared Switch Datapath`, `(b) Shared Classifier`, `(c) Grant Policies`) with `Table 2` summary. | Eliminates V10 `16 FIFOs/host` / terminology ambiguity; matches panel headings verbatim against captions (`build-r4`). |
| **Page 4 (Sec 3.2, Eqs. 2–3, Sec 4.1)** | Derived burst-fragmentation intuition (`T_RR1 ~ 8(H+1)` vs. `T_CGOF ~ 4(H+2)`, ratio `2(H+1)/(H+2) -> 2`), confirmed against seed-101 `B1_H8` and `B2_H4_T300` (`cycles 900--949`) RTL grant traces; defined metrics & pre-FIFO boundary upfront. | Seed-101 traces verified in `rtl-traces.json` (`TR-02` fixed to `900--949`). |
| **Pages 5–6 (Table 3, Fig 2, Sec 4.2, Sec 5.1–5.4)** | Partitioned all claims in **Table 3** (`RTL_SIM`, `MODEL_ONLY`, `SAED32_DC_PT_FM`, `NOT_RUN`), added `E1--E4` key and **B1/B2/B3** cohort specs with explicit `cls_consistent_all=false` disclosures (all five B2 configs fixed-initial-class; B3 `rho_H in {0.20, 0.30}` including RR1/Main `0.30` >=90% limit, `rho_H>=0.40` 100% classifier-consistent); preserved N4/E2/E4b/SAED32 findings with `91,420.55 / 102,400 = 89.3%` BLISS denominator. | Resolves Audit `F3` and Review R2 `W1`. |
| **Pages 7–8 (Figs 3–5, Tables 4–7)** | Consolidated core N4 trained, E2 matched-share (`Stage 2 E2a RTL 12.30 / 6.05`), N16 E4b finite-Heavy (`300/300 BIT_EXACT`), and 25-build SAED32 + N4 SAIF power tables cleanly inline alongside Section 5.1–5.4. | All 17 upstream inputs and V7/V10 records re-hashed by `generate_v11_figures.py`. |
| **Pages 9–11 (Sec 5.5, Figs 6–9, Sec 6–7)** | Added **Sec 5.5** documenting the new **2,100-run N=16 Verilator RTL campaign** across B1 (**Fig 7**, `H=8` Burst FCT `-47.4%` / `1.90x` OF, `-46.9%` / `1.88x` Stg.2), B2 (**Fig 8**, `+21.4%` at `(4,60)`, `+31.5%` at `(8,80)` [Main highest], Stg.2 `-9.4%` regression at `(1,40)` and `43.46 vs. 32.91` at `(4,300)`), B3 (**Fig 9**, unified `>=90%` seed & 20-seed mean criteria with framed callout boxes matching criteria verbatim), and clean Stage 2 SAED32 pareto (**Fig 6**, `-23.00%` area, `-8,224` FFs, `+11.399 ns` slack to `+6.24%` over RR1); placed **Sec 6** & **Sec 7 Conclusion** evenly across Page 11–12. | Replaced prior `MODEL_ONLY` multi-Heavy results with full `20`-seed `BIT_EXACT` RTL evidence; resolved R4/R5 Fig 6, Fig 7, Fig 9 visual items and Page 11 whitespace. |
| **Page 12 (Table 8, Refs [1]–[19])** | Added 6-row practitioner decision matrix (**Table 8**) summarizing winning regimes & costs across all policies; wrapped `\textup{\texttt{...}}` paths in `Ref [19]` inside balanced 2-column References `[1]--[19]`. | Directly addresses reader policy-selection questions cleanly. |
| **Pages 13–15 (Appendix A & B, Tables 9–12)** | Added Appendix A (SHA-256 provenance **Table 9**, working-tree anchoring on `0b83fe12e306`, 6-seed pilot `0.55 / 0.60 / 0.65` vs. 20-seed RTL reconciliation, explicit blockers) and single-column Appendix B (**Tables 10–12** including all 12 points of B3). | All 432 numeric cells across Tables 10–12 verified against `rtl-summary.csv` and `rtl-summary.json`. |

---

## 2. Verification & Cross-Family Provenance

### Stage A — N=16 Multi-Heavy Model & Verilator RTL Validation
- **Python Reference Campaign** (`scripts/run_v11_n16_benchmarks_model.py`, `scripts/test_v11_n16_benchmarks.py`): `756` 6-seed pilot runs (`repro-6seeds-model.json`) + `2,520` 20-seed runs (`model-summary.json`).
- **Delegated RTL Testbench** (`sim/experimental/test_v11_n16_benchmarks_rtl.py`): Implemented by Claude Code `rtl-agent-team:testbench-dev` (`claude-opus-5-5`, `medium` effort, CLI `2.1.332`, session `a12142f2-9c37-45b6-adfb-83cc6443922c`, 20 turns, `$5.28`, exit `0`; logs in `.setup-logs/implementation/v11-rtl-20261129/task_tb.*`).
- **Verilator 5.052 + cocotb 2.1.0 Execution** (`scripts/run_v11_n16_benchmarks_rtl.py`): `5/5` clean Verilator lint runs (`0` diagnostics), `5/5` strict compiles, **`2,100 / 2,100` PASS & result-level `BIT_EXACT`** across `20` seeds (`101--120`) x `21` configs x `5` policies over **`20,757,705` cycles** (`275,529,919` pin checks; `11/11` cycle-by-cycle traces exact, `2,089` non-traced runs record `trace_parity: NOT_CAPTURED`; `420/420` Stage 2 `L_TS_EN=0` runs with `4,152,381` zero-`head_ts` checks and verified hierarchy absence of `ts_mem_q` & `arrival_cnt_q`).

### Cross-Family Audit & Readability/Visual Peer Review
- **Executor Model**: Gemini (Antigravity) orchestrated figure/LaTeX updates and WSL/Windows verification.
- **Reviewer Quota Event & Substitution**: Initial Round 1 `codex exec -m gpt-6.2-astra` runs hit ChatGPT rolling usage limit at ~10:20 Asia/Taipei (`task-2323` exit `1`; hung `task-2322` killed). Switched all independent claim audits and readability/visual reviews to fresh isolated **Anthropic `claude-opus-5-5` (`medium` effort)** (`AGENTS.md`-compliant cross-family review against Gemini-authored text):
  - **Round 1** (`build-r1`, 15 pp): Claim Audit `ef083182-e594-4d0f-a36c-d0be63bc2920` (`68` turns, `$36.34`) **`FAIL`** (`2` material findings: Main B3 `50-70%` and Fig 8 `(8,80)` winner); Review `2035ba47-f2e9-4d86-b7d3-9680a72563d0` (`51` turns, `$12.55`) **`6.8/10, Almost`**.
  - **Round 2** (`build-r2`, 16 pp): Claim Audit `d326c3f2-caf1-41af-9934-bde3d65354a7` (`74` turns, `$39.16`) **`WARN`** (`0` material findings, `4` minor `F1--F4`); Review `cdf39b5c-cf41-4e52-9f6b-78a7883f383f` (`53` turns, `$7.62`) **`7.6/10, Almost`**.
  - **Round 3** (`build-r3`, 16 pp): Claim Audit `9207950a-f837-4ba5-8c97-dc80860f98ef` (`41` turns, `$21.43`) **`PASS`** (`0` material findings, `2` minor NITs); single-batch visual extraction (`vis-batches`) flagged 4 visual nits (Fig 1b title, Fig 6b/7a arrows, Fig 9b arrow, p13 Ref `[19]`).
  - **Rounds 4–5 Visual Polish** (`build-r4`/`build-r5`, 15 pp): Resolved Fig 1 title, Fig 6 padding/arrows, Fig 7 box, Table 9 alignment, Ref `[19]` upright paths, `TR-02`, and Page 11–12 balance; `vis-batches-r5/batch-10` caught Fig 9(b) arrow target mismatch (`0.45`/`0.40`).
  - **Round 6 Final Sign-Off (`build-r6`, 15 pp)**:
    - Single-batch visual suite (`vis-batches-r6/manifest.json`): Pages 11–12 `4df50630-0f2f-4d57-93f3-ce167c36f4c7` **`PASS`**; Standalone Figs 7 & 9 `5a79ac3a-11c2-4c98-88df-91c8b18a7013` **`PASS`** (remaining byte-identical pages/figs linked to verified R4/R5 sessions).
    - **Claim Audit R6** (`21f03580-1b0a-4719-a78e-1f5143a2d16e`, `67` turns, `$40.02`): **`PASS`** (`0` material findings, `71 VERIFIED` / `1 VERIFIED_APPROX`, `100%` of `F1--F4`, `TR-02`, `B3_classifier_consistency`, `trace_parity_boundary`, `figure_updates`, and `git_rtl_untouched` `RESOLVED`).
    - **Independent Peer Review R6** (`274ab01f-1e2c-4564-ba64-776b8224a808`, `37` turns, `$13.82`): **`8.6/10`, `Verdict: Ready? Yes`** (zero blocking issues; Actionable Fix 1 bookkeeping note recorded in `vis-batches-r6/manifest.json`; remaining nits optional).

---

## 3. Complete SHA-256 Inventory (Final `build-r6` Release)

| Artifact / Source Path | Bytes | SHA-256 Digest |
| --- | ---: | --- |
| `output/pdf/cxl-scheduler-v11-20261129.pdf` | 555,597 | `c73127b9f687874920aa976b3c23c2b2277f5de61e949c9e2d4da3959fa7f787` |
| `.setup-logs/report-v11-20261129/build-r6/main-v11.pdf` | 555,597 | `c73127b9f687874920aa976b3c23c2b2277f5de61e949c9e2d4da3959fa7f787` |
| `.setup-logs/report-v11-20261129/build-r6/main-v11.log` | 30,014 | `965e8388ad0f129363323910e66d1d71f96b6dc9c8b7c2318a91955b6ca1ed72` |
| `docs/final-report/main-v11.tex` | 6,548 | `899fe1827f795fb1fdbbb534023f95b08abb4e2d2fc66182be8716978cb0866e` |
| `docs/final-report/sections/hotnets-body-v11.tex` | 52,615 | `a3b1509bab459133d58e49614b145a32e0f3fcd511b37b8a78eb6287efc400e7` |
| `docs/final-report/sections/appendix-v11.tex` | 8,212 | `f0fd6c20a66426fd07571843167718739215bbe2dfc542894516fd5bfba0198a` |
| `docs/final-report/generated/v11_results.tex` | 7,580 | `d187b50b75f8ddd3ca8ce0e6a01dd20a952705bcf033798ee2be75193166658a` |
| `docs/final-report/generate_v11_figures.py` | 49,316 | `0e8a4c638acb3afa7b0b0a78d409a1422f699f35e33533c9bb97f6104189e319` |
| `docs/final-report/generated/v11_figure_manifest.json` | 5,280 | `532de6ec6420074cae54fc25cfaa1a1896c8088a9119762ae2eb75a2f325a4ed` |
| `docs/final-report/test_v11_figures.py` | 3,324 | `e00798f30f2e9bbdd07a82b71de066834d0fafa5f541e51ca822927f264d25a8` |
| `docs/final-report/V11_REVISION_PLAN.md` | 9,532 | `e99880d63ec2aa8c3ed2680100e53e844648cfafb6226fcb064d8924a3005581` |
| `scripts/run_v11_n16_benchmarks_model.py` | 29,413 | `72f94b12fc753d2c2d8ec8c7e39a8a7c2ac18ebb1329722959c7fc973527875d` |
| `scripts/run_v11_n16_benchmarks_rtl.py` | 22,912 | `3cc14ffac6ef970f23f3574b76f00b9097804b3f7f2a10285c19afe6a2281806` |
| `scripts/test_v11_n16_benchmarks.py` | 7,175 | `32708653c743e5160864a0d648422d61802d2ca708472185e9fec89a381d93d7` |
| `sim/experimental/test_v11_n16_benchmarks_rtl.py` | 14,503 | `48bb08ef811322e7bd7c669ef5c25ef576cbcd6d524a5515aaea14d702ca4d35` |
| `artifacts/implementation/v11-n16-rtl-20261129/rtl-20seeds-manifest.json` | 1,073,834 | `b61afb6caf12664c27cd8a6114b96d367ae6ad13a36725abfdc5ca5ed3b14093` |
| `artifacts/implementation/v11-n16-rtl-20261129/rtl-summary.json` | 162,265 | `bfec1d8a585687c707c15992f3264f817e84124a21f725fa91660f2561123ed7` |
| `artifacts/implementation/v11-n16-rtl-20261129/rtl-summary.csv` | 18,299 | `bffec211351b11e7ff18917f05a1beb09a50f3b343d830bd4a19b4b6e56c8e6c` |
| `artifacts/implementation/v11-n16-rtl-20261129/rtl-traces.json` | 1,640,522 | `45f15d773371cfefc578e8b4c20c4235ce4e909dbf06a3daa5b35280c0d921b1` |
| `artifacts/implementation/v11-n16-rtl-20261129/model-summary.json` | 195,261 | `1fda5cc847576989e5112a100c828def40e33f672d05f4b17821f82ffc559484` |
| `artifacts/implementation/v11-n16-rtl-20261129/repro-6seeds-model.json` | 536,299 | `2ed104f6b0ea6632c0d44c0683aaa101326953fb6f3e8fc629c3f5e5b111f6fe` |
| `artifacts/implementation/v11-n16-rtl-20261129/rtl-vs-model-comparison.md` | 6,259 | `1d3aadd9fb05c035e3b803c60b9db06f90fe75916b36d0b68dc89a990df89318` |
| `rtl/experimental/cgof_unit_top.sv` (untouched pre-existing R2 edit) | 8,738 | `4517491f52d19c6c7e8ad10afacf0228b30bde5be3f9c42fb80e9ab0a8b17698` |

---

## 4. Open Post-V11 Blockers (`NOT_RUN`)

1. **Unified `switch_top` integration & re-synthesis**: CGOF (`OF` and Stage 2 `L_TS_EN=0`) RTL and FastX SAED32 numbers were evaluated on standalone `cgof_unit_top` (which preserves the exact 16-entry FIFO, admission, and output-hold boundary); integrating CGOF directly inside policy-selectable unified `switch_top` for consolidated SAED32 re-synthesis remains unexecuted.
2. **Gate-level SAIF power for RR1 and Stage 1/2 CGOF**: Pre-layout SAED32 zero-delay SAIF power exists for N=4 FCFS, RR10, Main, and CGOF (1:1/2:1, OF), while E3a RR1, FAI-ImmBuf, and Stage 1/2 CGOF (2:1, RR) power remain `NOT_RUN`.
3. **E4a 10M-cycle N=16 dynamic-classification training**: Multi-Heavy B1/B3 and E4b N16 RTL validate window closes over 8k-cycle runs and fixed-total training proxies; full 10M-cycle trained N=16 RTL remains `NOT_RUN`.
4. **Coupled DRAM / CXL.mem endpoint latency simulation**: Cycle-accurate RTL measures FIFO admission and egress arbitration under Bernoulli / patterned sink readiness (`i_out_ready`), leaving downstream memory-controller/media timing (e.g., CXL-DMSim full-system coupling) for follow-up work.
