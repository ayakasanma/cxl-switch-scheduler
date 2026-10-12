# CXL Spec v1.0 RC Decision Register

Updated 2026-10-13 (Asia/Taipei). Full specification status: RELEASE_CANDIDATE / NOT_APPROVED. Implementation gate: CLOSED.

## Classification and sources

Exactly one primary category is assigned to each item:

| Category | Meaning |
| --- | --- |
| USER_CONFIRMED | Explicit direct user confirmation, including S0 section1's instruction to preserve previously approved decisions. Approval applies only to the stated item. |
| SPECIFIED_IN_PRIOR_DOCUMENTS | Restored prior-document requirement supplied through S0 sections2–4. Included in RC, not independently mislabeled as explicit user approval. |
| PROPOSED_DEFAULT_PENDING_APPROVAL | Agent recommendation completing an unstated detail; approve with the RC or amend it. |
| REQUIRES_USER_DECISION | Remaining correctness-affecting choice or the explicit final release approval. |
| OPTIONAL_OR_DEFERRED | Supplemental/deferred work or execution information outside the main architecture gate. |

S0 = [user reconciliation request](../docs/sources/USER_RECONCILIATION_REQUEST_2026-10-13.md). S1 = earlier direct user six-decision message, retained through Git history and v0.2. Original Revised Proposal/First Progress Report files are not available locally; SPECIFIED_IN_PRIOR_DOCUMENTS means user-supplied account of them, not independent primary-source inspection. See [SPEC_REVIEW.md](../docs/SPEC_REVIEW.md).

## Reconciled decisions

D01–D24 preserve the old register IDs while replacing stale blanket TBDs. New IDs isolate unstated details rather than reopening specified design behavior.

| ID | Item | Category | Reconciled requirement / recommendation | Source or outstanding action |
| --- | --- | --- | --- | --- |
| D01 | Scope/exclusions | SPECIFIED_IN_PRIOR_DOCUMENTS | Descriptor-level scheduling; no CXL packet/coherence/credit engine or real DRAM controller. | S0 §2. No protocol-version decision needed for this baseline. |
| D02 | Topology | USER_CONFIRMED | N=request sources 4/8/16; M=1 Memory Output, implicit destination. | S0 §1; resolves previous uncertainty about N. |
| D03 | Descriptor/service | USER_CONFIRMED | Full105: Tag32/Address32/Opcode1/Length8/Payload32; atomic equal-cost service, at most one fire per cycle, Length adds no cycles. No memory-ID bits. | S0 §1; takes precedence over Tag-only proposal. |
| D04 | FIFO capacity | USER_CONFIRMED | D=16 entries per source, included in baseline. | S0 §1; no depth/boundary TBD. |
| D05 | Interface | SPECIFIED_IN_PRIOR_DOCUMENTS | Ready/valid inputs/output; push[h]=valid&&ready; fire=out_valid&&out_ready; held descriptor/source/context stable. | S0 §2. Exact port spelling in D30 remains a proposed presentation choice. |
| D06 | FCFS | SPECIFIED_IN_PRIOR_DOCUMENTS | Timestamp at push,32 bits per entry; oldest head, ascending-source ties, modular order with outstanding age<2^31 cycles; directed wrap test. | S0 §3. D29 supplies counter initialization detail only. |
| D07 | RR | SPECIFIED_IN_PRIOR_DOCUMENTS | First nonempty from polling position, at most 10 fires per source turn; advance at quantum/emptiness; stalls consume none; no unused timestamps. | S0 §3. Exact edge convention is Q2/D26. |
| D08 | FAI main policy | SPECIFIED_IN_PRIOR_DOCUMENTS | W=5,000,000; per-source B and total S=sum(B); all configured N in average; exact UP/DOWN inequalities; H/B_H/L/B_L two-window hysteresis and S=0 cancellation. | S0 §3; derived main semantic table in spec §8. Counter interval is Q3/D27. |
| D09 | Output arbitration/service | USER_CONFIRMED | Sole memory output, one atomic accepted descriptor/fire maximum per cycle; no Length-weighted service. | S0 §1. |
| D10 | FIFO timing/backpressure | SPECIFIED_IN_PRIOR_DOCUMENTS | Common per-source FIFO, readiness from beginning occupancy, no bypass, new pushes eligible next cycle, correct push/pop, fire-only dequeue/quota consumption. | S0 §2. Full-plus-pop cannot accept a push. |
| D11 | Extra fairness guarantees | OPTIONAL_OR_DEFERRED | Do not invent universal bounded starvation or a numerical fairness target beyond specified policy/metrics. | Counts/waiting metrics are required in D18; any additional theorem/threshold needs later scope. |
| D12 | Cycle/retention rules | SPECIFIED_IN_PRIOR_DOCUMENTS | Retain selected source/class/quota over stalls; FAI window still advances; closing fire included, new classes visible following cycle; parallel classification baseline. | S0 §§2–3. Global window/class changes do not cancel a held grant. |
| D13 | Clock/reset kind | SPECIFIED_IN_PRIOR_DOCUMENTS | Single clock, synchronous active-low reset. | S0 §2; supersedes imported async-reset default. |
| D14 | Primary parameter/matrix | USER_CONFIRMED | Three policies by N4/8/16, D16,M1,full 105: nine primary synthesis configurations. | S0 §1; no supplemental variant replaces these. |
| D15 | Malformed/unsupported cases | PROPOSED_DEFAULT_PENDING_APPROVAL | Reject unsupported baseline parameters and invalid TB scenarios; no silent drops. Reset is a separate epoch; preserve all fields rather than invent decoder errors. | Spec §§3–5/9. No destination-ID validation is needed for M1. |
| D16 | Responses/observability | USER_CONFIRMED | TB generates responses and matches tags; no synthesized response tracking. FAI B/S are actual policy state, not a TB-only substitution. | S0 §1; selection/source observation proposal D30. |
| D17 | Regression requirements | SPECIFIED_IN_PRIOR_DOCUMENTS |20 seeds/configuration, initially 100,000 cycles; W64/256 stress; at least one production W test across three complete windows; directed FIFO/stall/order/quota/wrap/FAI boundary tests. | S0 §4. Detailed reproducibility defaults D31. |
| D18 | Required metrics | SPECIFIED_IN_PRIOR_DOCUMENTS | Accepted-transfer rate, mean/P99 acceptance-to-fire waiting, per-source fires, generation-to-acceptance delay. | S0 §4; estimator/phase conventions proposed in spec §10. |
| D19 | Reference/scoreboard | SPECIFIED_IN_PRIOR_DOCUMENTS | Independent Python model per policy; all 105 bits, loss/duplication/order, TB tagged responses. | S0 §4; supersedes imported mandatory C11/DPI-C reference guidance. |
| D20 | Formal/CDC/SystemC/UVM | OPTIONAL_OR_DEFERRED | No required CDC flow in this single-clock baseline; formal/extra coverage or heavy frameworks not automatically installed/required. | Existing scope and explicit tool boundaries. |
| D21 | Complete-switch PPA/method | SPECIFIED_IN_PRIOR_DOCUMENTS | Include common FIFOs and policy metadata; exclude TB; freeze library/PVT/clock/SDC/effort/settings; total/FF/combinational area,WNS,critical paths; pilot common clock; attempt annotated pre-layout power or explain inability. | S0 §4. The 5ns adder constraint is not final scheduler timing. |
| D22 | Commercial tools/library | USER_CONFIRMED | FastX DC/PT + SAED32; existing university assets remain external. | S0 §1/S1; known module/corner is user-reported, not new verified access. |
| D23 | Repository/local tooling | USER_CONFIRMED | Continue sole cxl-scheduler repo; local WSL Verilator/cocotb verification. | S0/S1; installation passed environment-only checks before this RC task. |
| D24 | Full release approval | REQUIRES_USER_DECISION | Explicit approval of Spec v1.0, with Q1–Q3 and listed proposed defaults accepted/resolved. | NOT_APPROVED; never create an approval record from this reconciliation request alone. |
| D25 | Initial policy state: Q1 | REQUIRES_USER_DECISION | Recommend RR polling0; all FAI sources H; High first; no pending transition; used quotas/counters0. | Not stated in supplied summary. User may supply original initialization instead. |
| D26 | Turn/empty edge details: Q2 | REQUIRES_USER_DECISION | Recommend RR post-push/pop emptiness; alternating FAI10-fire visits; discard empty-class residual quota; no credit banking or window-triggered quota reset; retain old held grant context. | Clarifies supplied advance/skip/hold rules; affects exact cycle trace. |
| D27 | B/S accounting scope: Q3 | REQUIRES_USER_DECISION | Recommend per-window counters: include closing fire, classify, clear for next window. | Summary did not explicitly specify clearing versus cumulative totals. Idle-window S=0 and finite widths support recommendation. |
| D28 | Reset payload/epoch detail | PROPOSED_DEFAULT_PENDING_APPROVAL | Clear validity/pointers/control, not all invalid FIFO bits; no handshakes during reset; TB clears outstanding epoch. | Not a change to specified synchronous active-low reset. |
| D29 | Timestamp timebase detail | PROPOSED_DEFAULT_PENDING_APPROVAL | Free-running32-bit non-reset cycle counter, start0, includes stalls, pre-edge value stored on push. | Maintains supplied same-cycle ties/modular ordering. |
| D30 | Packing/port/timing presentation | PROPOSED_DEFAULT_PENDING_APPROVAL | Listed MSB-first105-bit packing; source sideband outside descriptor; no mandatory extra output stage; preserve exact cycle/hold contract. | Spec §§3/5. No destination bits or added response interface. |
| D31 | Test/metric defaults | PROPOSED_DEFAULT_PENDING_APPROVAL | Seeds509..528, one long production-window test per FAI N, fixed offered phase plus labeled drain, nearest-rank P99, unique outstanding TB tags/abstract completions. | No model/test implementation now. All estimator/defaults must be identical across policies. |
| D32 | RR quantum1 | SPECIFIED_IN_PRIOR_DOCUMENTS | Planned supplementary comparison, distinct from primary quantum10 matrix. | S0 §3; NOT_RUN, not one of nine primary results. |
| D33 | Literal alternate FAI buffer check | OPTIONAL_OR_DEFERRED | Separately reported interpretation check, initially N4; no replacement of main policy. | S0 §3. Exact original alternate pseudocode unavailable; defer until source-backed. |
| D34 | FastX access/pilot numbers | OPTIONAL_OR_DEFERRED | Supply connection/auth/library paths for future execution; derive/freeze timing profile from actual pilots. | Missing execution inputs, not reopened FIFO/policy decisions. No run performed. |
| D35 | Count/arithmetic bounds | PROPOSED_DEFAULT_PENDING_APPROVAL | Under Q3 window-local accounting: B/S represent W inclusive,23 bits baseline; up to30-bit widened10*N*B at N16. | Derived conditional bounds, not prior-report widths or area measurements. |

## Only remaining correctness-critical review questions

### Q1 — Initial state

Recommendation: RR starts at source 0; FAI sources start H with High first; no buffer/pending states and zero used service counts. A deterministic symmetric reset avoids arbitrary mixed priorities and makes identical input traces reproducible. Initial High versus Low/another turn was not stated in S0, so do not silently call it an approved prior requirement.

### Q2 — Turn boundaries

Recommendation: RR tests emptiness after accepted push/pop, so a replacement maintains a nonempty turn until quantum exhaustion. FAI alternates class visits, each with 10 successful-transfer quota; emptiness ends the visit and discards unused quota. Only one nonempty class continues without a bubble; class visits are independent of the window timer. Held transfers keep their grant context through classification, as already specified.

Rationale: no unexplained idle cycles, no accumulated idle credits, and deterministic simultaneous-operation/stall behavior. If original policy intended another visit/order/emptiness convention, replace the proposal explicitly before approval.

### Q3 — Window-local versus cumulative B/S

Recommendation: count per window, include its closing fire before classification, then clear. This enables S=0 to identify an idle window, responds to recent workload changes and bounds arithmetic. If "update only on fire" prohibits every non-reset change, a window clear requires explicit clarification, not an assumed exception. Cumulative totals preserve lifetime history, seldom produce S=0 after first traffic and require an unstated overflow/rebase contract. This distinction cannot be inferred as USER_CONFIRMED.

## Proposed defaults and execution prerequisites

Packing/names, reset invalid-data treatment, timestamp initialization, seed/measurement conventions and derived widths remain visible proposed defaults. Review them together with Spec v1.0 rather than reopening solved architectural questions. Numerical scheduler clock/I/O/load settings must be pilot-derived/frozen; no guessed final frequency is required now. Missing FastX connection data and original alternate pseudocode are deferred execution/source inputs, not an instruction to begin RTL or broaden the baseline.

## Progress and approval evidence

All FCFS/RR/FAI/switch implementation stays NOT_STARTED. All scheduler verification/PPA stays NOT_RUN. Prior adder smoke success is user-reported environment evidence, and local wire/VPI tests are installation evidence only. Earlier report completion claims are not promoted to repository progress.

Approval status: NOT_APPROVED. After an explicit future approval, record actual approver/date/exact version and accepted default choices, then mirror the approved revision into specs/APPROVAL.md using docs/FASTX.md. No such file is created in this task. Do not invoke rat-auto-design.
