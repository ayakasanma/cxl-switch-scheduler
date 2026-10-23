# Accepted Main: baseline audit and causal diagnosis

## Material Passport

- Origin: owner Main-SQ task; Codex independent audit, 2026-10-23 (Asia/Taipei).
- Verification status: archive audit **PASS**; tag-linked actual-RTL replay **NOT_RUN** yet.
- Baseline branch point: `bb7f407623812c1866bafe2352a0433ffad263c8`.
- No accepted architecture, RTL, old measurements or Final manuscript is changed by this audit.

## Independently reproduced archived observations — PASS

The 15 original metrics files in `artifacts/implementation/HS-main/20261022T034507Z_311/`
were re-audited with `scripts/audit_hog_sparse.py`, actual exit 0. Independent read-only
review also recomputed the statistics from the raw histograms and checked raw JUnit/exits.
This reproduces recorded calculations, not a new RTL execution.

| Sparse profile | FCFS mean run P99 | RR10 mean run P99 | Main mean run P99 | Main vs FCFS paired reduction | Main vs RR10 paired reduction |
| --- | ---: | ---: | ---: | ---: | ---: |
| A: singles | 18.2 | 11.0 | 10.0 | 45.0292% | 9.0909% |
| B: eight-request bursts | 33.8 | 17.2 | 20.8 | 38.6401% | -20.7843% |

Units are scheduler cycles. Negative reduction denotes worse Main latency. Each P99 is
nearest rank `ceil(0.99*K)` on **direct generation-to-fire** for the complete sparse
generation cohort; no stage percentiles are added. Table P99s are means of five run P99s.
Percentages are calculated per paired seed and then averaged. They are not ratios of
the table means. No population confidence interval or significance claim is made.

| Policy | B run P99s, seeds 509–513 | Sample SD |
| --- | --- | ---: |
| FCFS | 34, 34, 36, 31, 34 | 1.78885 |
| RR10 | 17, 17, 18, 17, 17 | 0.447214 |
| Main | 24, 19, 24, 17, 20 | 3.11448 |

All use N4, D16, descriptor105, RR quantum10, W5M and identical per-seed intended traffic
and sink-ready1. Main naturally trains for **10,000,000 real nonreset cycles**; the two
closing states are B_H/H/H/H then L/H/H/H. A/B remain L/H/H/H and end before the third
window closes. Main and FCFS match the complete first10M observed pin digests in all seeds.

A cohort counts per run are 2,284 / 2,346 / 2,405 / 2,346 / 2,257 sparse requests; B has
800/source, 2,400/run. All complete with heavy generation still active, including any
measurement-end spill into the background-on guard. Final drain completes all generated
producer/FIFO/response work, including heavy backlog. No unfinished sparse request is omitted.

All30 measured A/B intervals have fires = measured cycles = ready cycles = eligible-ready
cycles. Therefore both total throughput and eligible-ready utilization are1 here. This is
not a statement about every training/drain cycle or real CXL link bandwidth.

Heavy service means **heavy fires / all measured fires**, not accepted/offered heavy demand
or a guaranteed allocation. A means FCFS/RR/Main are 97.6728/97.6726/97.6724%; B means
97.657617/97.656445/97.656445%. Empty High visits relinquish unused credit.

## Hypothesis status before grant replay

| Hypothesis | Current evidence | Status / remaining test |
| --- | --- | --- |
| H1 shared High quota10 | Class quota expires despite remaining High heads; actual aggregate visits exist. | Plausible, not yet tail-attributed. Join actual tail tags to Low visits. |
| H2 within-High FCFS concentration | Main selects oldest accepted head within class, source-ID tie break. Aggregate histograms do not expose competing heads. | Unresolved. Count other-High fires while each tail request is head-eligible. |
| H3 slow classification | Cold Main matches FCFS; protection waits two W5M windows. Production A/B class map is already fixed. | Explains adaptation lag; excluded as a new class-transition cause of the measured trained B difference. |
| H4 sparse FIFO admission blockage | Across all45 B source/seed/policy cohorts, sparse full events are0; exact G2A histogram is100 samples at each delay0…7/source. | Rejected for these cases. The3.5-cycle mean is burst serialization; confirm tail-tag joins in replay. |

SQ changes only the ordering of the same10 High fires. It cannot remove the intervening
Low visit. With unchanged admitted traffic and nonfull sparse FIFOs, aggregate High service
opportunities can remain identical while individual waiting times are redistributed. Other
High service is not automatically harmful: older requests may appropriately precede a new
burst. Lower pooled P99, per-source exceptions and max waiting must all be inspected.

**Decision gate remains open.** No SQ RTL/model implementation is authorized by an aggregate
P99 explanation alone. The representative replay targets seed509 (Main24/RR17), with
seed512 (both17) available as a no-regression control if required by the diagnosis.

## RTL/PPA provenance cross-check — PASS

Frozen Spec v1.0 is `1af80967bbc2fb83224f4725c4fb450889e69c62`. Primary mapped RTL source is
`759f86b24f13ed5984c19034eeeea2ca43b0e971`, functional comparator `d82f1b54ca54af2344ad07d914680547003f526f`.
October22 simulations use the later Algorithm2-capable Main source `c8e7ea8c…`, connected to
those primary Main netlists by the recorded N4/8/16 current-Main bridge equivalence proofs.
The two RTL snapshots are **not byte-identical**.

Profile `syn/profiles/saed32-rvt-tt-25ns-forqa-cap075-v2.json`, canonical SHA256
`6f4777f001fba4e80c28ebda22bd071bc316d6ff3b2b267ff688145d8aa9774d`, is the accepted common
SAED32 RVT TT0.78V25C /25ns method. Nine original area summaries and minimum setup slacks
match `docs/ppa/primary-20261021-v2.json`; actual DC/PT exits are0. Main area over FCFS is
5.886106/5.232663/4.974109% at N4/8/16. Main N16 setup slack is +1.158148ns.
Area uses library units; these are pre-layout single-corner measurements, not physical signoff.

## Native execution history

Claude Code2.1.306 / enabled RTL Agent Team0.14.6 was actually invoked, Opus5.5/medium,
session `9f4e4095-5ccb-4e8c-ba98-7769a01f1c44`. The focused functional-verification workflow
read existing sources, then reported an internal response safeguard and returned without
new files or simulations. Outer exit0 after140.459s is **not implementation success**.
Its stale plugin RTL-modified hook list is retained and not waived or deleted; Git confirms
no RTL changes. A smaller direct installed `testbench-dev` task with explicit PROJECT_ROOT
completed, session `9ab3c007-4b1b-4a3d-b32b-526bdc477b88`, actual exit0 after713.204s.
All recorded model fields are Opus5.5; effort medium. No quota fallback was invoked.
Prompts, model usage, stderr, outputs and numeric exits remain in the ignored execution
root documented in [README](README.md).

## Passive replay infrastructure — PASS

Native `MSQ-pilot/20261023T082655Z_633` completed, actual outer exit0 and92.4s runner time:
three strict lint configurations, six new recorder unit cases,26 existing traffic cases,
three actual RTL runs and scope gate PASS. P99 FCFS34/RR18/Main23 exactly matches the
accepted W256 pilot; all nonvolatile metrics match, including the exogenous trace hash.
Each B-plus-guard trace has103,424 actual rows and2,400 joined sparse requests. Codex's
independent reconstruction from those rows also passes and matches every request's timing
and waiting decomposition. W256 remains **infrastructure/sensitivity evidence**.

Two failed unit attempts are retained:4fail/2pass, then1fail/5pass. Repairs covered a
recorder count after deletion, a mistaken fixture age expectation, first-row same-cycle
generation and fixture FIFO-depth handling. Returned raw failure output is preserved in
the native stream and extracted `attempt02/failed-unit-tool-output.txt`; complete standalone
pytest process logs were not captured for those first two attempts. There was no failed
RTL pilot. These repairs did not modify RTL, models or traffic.

An independent order-only design screen feeds the observed Main High slots to source
rotation1/2 while holding actual sparse admissions fixed. In the W256 pilot, pooled P99
changes23→24/25 and max30→33, for each of three initial High pointers. Latency sums remain
equal, as required by the fixed-slot invariant. This is **offline diagnostic analysis,
not SQ RTL execution**, and cannot decide the production gate by itself. Its hand-derived
simultaneous-generation, exact percentile and corruption controls pass3 tests/8 subtests.
The next required checkpoint is exact W5M seed509 RTL reproduction and its tag-level analysis.
