# CXL Scheduler Spec v1.0 Release Candidate

**Revision:** v1.0 RC1, 2026-10-13 (Asia/Taipei)

**State:** RELEASE_CANDIDATE / NOT_APPROVED

**Implementation gate:** CLOSED. Scheduler RTL, independent models and testbenches remain NOT_STARTED. Scheduler verification, synthesis, STA and PPA remain NOT_RUN.

## 1. Authority and source evidence

This RC reconciles v0.2 with the user's [reconciliation request](../docs/sources/USER_RECONCILIATION_REQUEST_2026-10-13.md), called **S0** below. Section 1 explicitly reiterates previously approved baseline decisions. Sections 2–4 restore previously documented interface, policy, verification and PPA requirements; inclusion in this RC does not turn a prior-document statement into separate explicit user approval.

The original CXL Scheduler Revised Proposal and ECE509 First Progress Report are not present locally or in the supplied attachment directory. Their contents are known here through S0's account only. No original page numbers, direct quotations, complete source inspection or original-document dates are claimed. [SPEC_REVIEW.md](../docs/SPEC_REVIEW.md) records this limitation.

Decision categories are USER_CONFIRMED, SPECIFIED_IN_PRIOR_DOCUMENTS, PROPOSED_DEFAULT_PENDING_APPROVAL, REQUIRES_USER_DECISION, and OPTIONAL_OR_DEFERRED; see [DECISIONS.md](DECISIONS.md). These are provenance/review categories, not implementation progress. Proposed defaults below are reviewable proposals, not binding recovered requirements.

The approved full descriptor supersedes an older Tag-only proposal. Prior-report claims that FCFS/RR were implemented or verified are not local project evidence. No scheduler implementation or result exists in this checkout.

## 2. Confirmed baseline and scope

USER_CONFIRMED by S0 section 1 and earlier direct messages:

- N means request sources, with primary values 4,8,16.
- D=16 FIFO entries per source; M=1 Memory Output.
- Full105-bit descriptor: Tag32, Address32, Opcode1, Length8, Payload32.
- Equal-cost atomic descriptor service, with at most one completed output transfer per cycle. Length does not increase service cycles or quota cost.
- Compare FCFS, RR and FAI-inspired in nine primary synthesis configurations.
- Response generation and tag matching stay in the Testbench; response latency is outside scheduler service accounting.
- No destination-memory ID is added to the descriptor; M=1 is the implicit sole destination.
- Local verification uses WSL Verilator/cocotb; commercial synthesis/STA uses UIUC FastX DC/PT and SAED32.

SPECIFIED_IN_PRIOR_DOCUMENTS via S0 section 2: this is a descriptor-level study, with no CXL packet engine, coherence, link-credit protocol or real DRAM controller. First Progress Report references to routing do not authorize another memory output or destination bits in this baseline. Multi-output routing is OPTIONAL_OR_DEFERRED.

## 3. Descriptor and proposed logical ports

Store and transport all 105 bits intact. Policy metadata is separate and cannot substitute for descriptor storage.

| Field | Width | Baseline role | Proposed packed slice |
| --- | ---: | --- | --- |
| Tag | 32 | Preserved; TB response correlation. | [104:73] |
| Address | 32 | Preserved; no multi-memory selection. | [72:41] |
| Opcode | 1 | Preserved; equal service cost. | [40] |
| Length | 8 | Preserved; no extra service cycles. | [39:32] |
| Payload | 32 | Preserved; no additional payload beats implied. | [31:0] |
| Total | 105 | 32+32+1+8+32=105. | [104:0] |

PROPOSED_DEFAULT_PENDING_APPROVAL: pack fields in listed order, most to least significant bit. These offsets are a deterministic proposal, not a recovered original packing. The scheduler treats descriptor contents as opaque. Real memory read/write semantics are outside baseline scope; any later functional memory model cannot change the approved atomic service cost.

Proposed port names/layout, also PROPOSED_DEFAULT_PENDING_APPROVAL:

| Signal | Logical width | Meaning |
| --- | --- | --- |
| clk, rst_n | 1 each | Single clock; synchronous active-low reset. |
| i_in_valid, o_in_ready | N each | Per-source handshake. |
| i_in_desc | N descriptors of105 bits | Input data. |
| o_out_valid, i_out_ready | 1 each | Single memory-output handshake. |
| o_out_desc | 105 | Complete selected descriptor. |
| o_out_source | ceil(log2(N)) | Selected source sideband for TB observation; outside the105-bit descriptor. |

Tool-compatible flattening may preserve the logical widths. No response tracker/port or simulation-only timestamp-preload/debug port is implied in RTL.

## 4. Cycle-level FIFO/handshake contract

SPECIFIED_IN_PRIOR_DOCUMENTS via S0 section 2. Cycle c is the interval before its closing rising edge. Arbitration and readiness use beginning-of-cycle state; edge commits become visible in c+1.

- One FIFO per source, with common descriptor storage/semantics across all policies. Policy metadata/state may differ.
- push[h] = in_valid[h] && in_ready[h].
- fire = out_valid && out_ready.
- Only fire dequeues the selected request and consumes quota. Selection without acceptance is not service.
- in_ready[h] depends only on beginning-of-cycle occupancy: occupancy[h] < D when not in reset. It does not predict a same-edge pop to accept into a full FIFO.
- No empty-FIFO bypass: a descriptor accepted at edge c becomes eligible no earlier than cycle c+1 and cannot fire at its accepting edge.
- An input producer retains its valid descriptor until push. During output stalls, output valid, all 105 descriptor bits, selected source and pending transfer's class/quota context remain stable; later arrivals cannot preempt it.
- Up to one push per source may occur per edge; at most one output fire occurs. Per-source FIFO order is preserved.

Define pop[h] as fire for the selected source. Simultaneous update rules:

| push[h] | pop[h] | Next occupancy and pointers |
| ---: | ---: | --- |
| 0 | 0 | Unchanged. |
| 1 | 0 | +1; advance tail after writing. |
| 0 | 1 | -1; advance head. |
| 1 | 1 | Unchanged; advance both, preserving order. |

A full FIFO refuses push even when its head fires that edge. An empty FIFO may push but cannot pop that edge. Under these rules simultaneous push/pop requires a previously nonempty, nonfull FIFO. No accepted request may be overwritten or dropped.

**Stall clarification:** stable associated state means retained grant/descriptor/quota context, not every global register. FIFOs may still accept input during a downstream stall. The FAI window clock continues and classifications may change at a window edge; those updates cannot alter the held output. This reconciles S0's hold requirement with its explicit continuously advancing window.

## 5. Clock, reset and output timing

SPECIFIED_IN_PRIOR_DOCUMENTS: one clock, synchronous active-low reset. There is no baseline CDC boundary or asynchronous reset.

PROPOSED_DEFAULT_PENDING_APPROVAL reset detail: a rising edge with rst_n=0 clears occupancy/pointers, held-grant validity, used quotas, served counters, timestamp cycle counter and window index. Handshakes/output valid are inactive during reset. Invalid FIFO data/timestamp bits need not be physically cleared. Reset during traffic starts a new epoch: pending transactions are discarded and the TB resets its outstanding scoreboard.

PROPOSED_DEFAULT_PENDING_APPROVAL selection timing: no mandatory extra output pipeline stage; select from eligible beginning-of-cycle heads and retain an offered transfer if stalled. Empty polling/class visits and quota renewal must not cause control-only bubbles when eligible work exists. With backlog and readiness, this permits one transfer each cycle without claiming a measured clock frequency. Any added externally visible pipeline requires reviewed common-boundary changes.

Initial RR/FAI state and exact quota/turn boundaries are Q1/Q2 in the decision register. No RTL is written to settle them implicitly.

## 6. Shared FCFS timestamp selector

SPECIFIED_IN_PRIOR_DOCUMENTS via S0 section 3:

- A successful input handshake assigns a 32-bit arrival timestamp stored per FIFO entry for FCFS and FAI-inspired.
- Oldest eligible FIFO head wins. Equal timestamps, including same-cycle ties, use ascending source ID.
- Modular ordering assumes every outstanding request remains outstanding less than2^31 cycles. Exactly-half-range comparisons are outside valid environment assumptions.
- Timestamp wraparound is a required directed test.
- FAI uses this shared selector within a class. RR must not contain unused timestamps or an unused arrival counter/selector.

For unequal a,b, a is older than b when 0 < ((b-a) mod2^32) < 2^31. Equal values use source ID; each source maintains its own FIFO order. All simultaneous pushes receive the same cycle timestamp.

PROPOSED_DEFAULT_PENDING_APPROVAL: use a free-running32-bit cycle counter starting at0, advancing on all non-reset cycles, including stalls. A push stores its pre-edge value. A directed wrap test may initialize simulation-only state near wrap, consistently in the independent model, without a synthesized debug interface.

## 7. Round Robin

SPECIFIED_IN_PRIOR_DOCUMENTS via S0 section 3:

- From the current polling position, circularly choose the first nonempty source.
- A source turn allows at most 10 successful descriptor transfers. Length does not alter cost.
- Advance after consuming the quantum or when the selected source becomes empty. Skip empty sources.
- Stalls retain selection/turn context and do not consume quantum.
- Quantum=1 is supplementary, not one of the nine primary configurations.
- RR excludes unnecessary timestamp storage and timestamp-selection state.

PROPOSED_DEFAULT_PENDING_APPROVAL, Q2: evaluate source emptiness after all same-edge pushes/pops. A final head firing while a replacement pushes leaves the source nonempty, retaining its turn unless the quantum expires. Quantum expiry advances regardless of replacement. When all sources are empty, retain the polling position without consuming quota.

## 8. FAI-inspired main interpretation

The supplied main interpretation is SPECIFIED_IN_PRIOR_DOCUMENTS via S0 section 3. No exact conformance to an unavailable original pseudocode/publication is claimed.

### 8.1 Window accounting and thresholds

- Production W=5,000,000 cycles. The window index advances on every non-reset cycle, including downstream stalls, independently of memory responses.
- B[h] counts source h's successful transfers; S counts all successful transfers in the same accounting interval, S=sum(B[h]).
- Only fire increments B and S: +1 to exactly one B[h] and +1 to S. The supplied summary does not explicitly say whether these counters are cumulative or reset at window boundaries; this correctness-critical distinction is Q3.
- The service average includes all N configured sources, including inactive/empty sources.
- Use closing-window counts including the closing-edge fire and exact widened integer comparisons:

| Evidence | Condition |
| --- | --- |
| UP | 10*N*B[h] < 3*S |
| DOWN | N*B[h] > S |
| KEEP | Otherwise, including equality. |

No floating-point approximation, rounded division or truncated multiplication. S=0 follows the explicit no-service rule below.

PROPOSED_DEFAULT_PENDING_APPROVAL, Q3: use window-local B/S, classify from closing counts and then clear them for the next window. This makes S=0 describe an idle window and gives finite per-window counter bounds. Clearing is a boundary action, not a service increment. If S0's "update only on fire" means every non-reset state change, such clearing needs an explicit exception/clarification; this RC does not silently waive that statement. A cumulative alternative changes adaptation and overflow requirements and must not be silently substituted.

### 8.2 Four states and effective priority

H and L mean effective High/Low. Buffer B_H preserves previous High while a decrease is pending; B_L preserves previous Low while an increase is pending. Two consecutive windows supporting the same change switch effective class. Neutral/opposing evidence cancels pending changes. S=0 cancels pending changes while preserving effective class.

| Current / effective | UP | DOWN | KEEP | S=0 |
| --- | --- | --- | --- | --- |
| H / High | H | B_H | H | H |
| B_H / High | H | L | H | H |
| L / Low | B_L | L | L | L |
| B_L / Low | H | L | L | L |

This table derives the supplied previous-effective-class/two-window main semantics. The buffer suffix denotes the retained class (B_H retains High, B_L retains Low); no exact original-pseudocode transcription is claimed. Initial effective classes were not supplied; Q1 proposes all H with no pending transition.

### 8.3 Class scheduling and held grants

- High/Low quotas are10/10 successful transfers.
- Within the chosen effective class, use shared FCFS timestamp/head selection.
- Skip empty classes without unnecessary idle cycles.
- Retain a selected source/class/quota context across stalls and any intervening classifications.
- A held descriptor cannot be preempted by a new class map. Its eventual fire is charged to its retained grant context; subsequent unlocked selections use the current effective classes.

PROPOSED_DEFAULT_PENDING_APPROVAL, Q2: alternate High then Low visits, at most 10 fires per visit. Relinquish unused quota if a class becomes empty and enter the other nonempty class. Renew quota on a new visit; unused credit is not banked. If only one class is nonempty, renew/continue it without a bubble. Window edges do not independently reset visit quota. Complete a held old-class grant before changing its visit context. If both classes are empty, retain the turn with no service consumption.

### 8.4 Closing-edge order

On the Wth non-reset edge of a window:

1. Commit any offered transfer using its retained pre-edge source/class/quota context.
2. Compute B_close[h]=B[h]+fire_from_h and S_close=S+fire.
3. Classify all N sources **in parallel** from closing counts and current four-state values; apply S=0 cancellation where appropriate.
4. Expose new classification in the following cycle and set window index0 for the next window. Under the proposed Q3 window-local accounting, clear B/S only after using their closing values.
5. Preserve any stalled grant through the boundary. It completes with its retained context before unlocked selection uses the new classes.

Nonclosing edges advance the index and count fires normally. Do not replace parallel classification with a serialized classifier or arbitrary multicycle/false-path exceptions.

Proposed index convention: start at0; pre-edge index W-1 identifies the closing edge, which includes that edge's fire. Reset edges are not window cycles.

### 8.5 Derived widths and supplementary interpretations

Under proposed Q3 window-local accounting, at most one fire per cycle implies 0 <= B[h] <= S <= W for closing counts. Counts must represent W inclusive: ceil(log2(W+1)) bits suffices. For W=5,000,000, B/S and index0..W-1 each need 23 bits. At N=16, max10*N*B is800,000,000 and needs 30 unsigned bits. Intermediate operations must widen before multiplication. These are conditional derived logical bounds, not measured area; cumulative counts would require a different reviewed overflow contract.

W=64 and W=256 are stress-verification variants, not primary synthesis windows. The alternative literal-pseudocode buffer interpretation is a separately labeled interpretation check, initially N=4; it cannot replace the main table or primary matrix. Its exact source pseudocode is unavailable here, so that supplemental check is deferred until source-backed transition rules exist.

## 9. Verification requirements

SPECIFIED_IN_PRIOR_DOCUMENTS via S0 section 4 unless marked proposed. No reference algorithm, scheduler testbench or test execution is produced by this RC task.

- Independent Python models for FCFS, RR and main FAI, developed after approval. Compare cycle-level acceptance, eligibility, selection/fire and state accounting, not only eventual response totals. Do not copy RTL control code as the reference.
- Directed tests: FIFO empty/full, full-plus-pop readiness, simultaneous push/pop, no bypass/next-cycle eligibility, synchronous reset, stalls, FIFO and policy ordering/ties, quotas, timestamp wrap, four-state FAI transitions, S=0, threshold equality, closing-edge inclusion, and held grants spanning classification changes.
- 20 reproducible random seeds per primary configuration, initially 100,000 active cycles each:180 primary runs across nine configurations, all NOT_RUN. Use comparable generated traffic and downstream-ready traces.
- FAI stress tests W=64 and W=256. A100,000-cycle production-window run does not reach a W=5,000,000 boundary and cannot prove window behavior.
- At least one W=5,000,000 test spans three complete windows: at least 15,000,000 non-reset window cycles. Proposed coverage default: one such test per FAI N value. Supplementary tests do not expand the nine synthesis configurations.
- Scoreboards check descriptor integrity, accepted-request conservation, no loss/duplication, ordering and policy selection. TB-generated tagged responses match outstanding requests exactly once. Response delay/reordering never charges quota or B/S.
- PROPOSED_DEFAULT_PENDING_APPROVAL: globally unique outstanding tags, reuse only after response, reset epochs, abstract tagged-completion memory model; functional DRAM/read-write modeling is outside scope.
- Preserve source/configuration, seed, tools, logs and failure trace. Required absent/skipped/failed runs cannot count as PASS.

Proposed reproducible defaults: seeds509..528, no warmup, explicit bounded ready/stall patterns plus directed long stalls, fixed offered-traffic measurement interval, then a separately reported drain/response-completion phase. Formal proofs, CDC signoff, UVM/SystemC and numerical coverage thresholds are OPTIONAL_OR_DEFERRED unless subsequently required; plugin templates do not create new baseline obligations.

## 10. Required metrics

Report phase boundaries, active cycles and outstanding/censored samples. These required metrics come from S0 section 4; estimator details are proposed defaults.

| Metric | Definition |
| --- | --- |
| Accepted-transfer rate | Completed output descriptors (fire) / measured non-reset cycles; physical maximum1. Also report input push count/rate separately; summed input acceptance can exceed1 while queues fill. |
| Mean/P99 acceptance-to-fire waiting time | Fire-edge cycle minus input push-edge cycle; includes queueing/stalls, not response latency. No bypass implies minimum1 cycle. |
| Per-source service counts | Fires for each configured source over the same interval, including zero-service sources; not only the last FAI window counts. |
| Generation-to-acceptance delay | Push-edge cycle minus TB generation cycle; distinct from scheduler waiting and response time. Report generated but unaccepted requests separately. |

PROPOSED_DEFAULT_PENDING_APPROVAL: arithmetic mean, nearest-rank P99 at sorted1-based rank ceil(0.99*K), N/A for no samples. Include drain-completed waiting times for requests accepted during measurement, but exclude drain fires from offered-phase rate. Label incomplete/censored samples rather than discarding them. Equal-cost request-count comparisons do not claim byte-weighted fairness.

## 11. Primary synthesis/STA and PPA

| Policy | N=4,D=16,M=1 | N=8,D=16,M=1 | N=16,D=16,M=1 |
| --- | --- | --- | --- |
| FCFS | NOT_RUN | NOT_RUN | NOT_RUN |
| RR quantum10 | NOT_RUN | NOT_RUN | NOT_RUN |
| FAI W=5,000,000;10/10 | NOT_RUN | NOT_RUN | NOT_RUN |

Keep the nine baseline configurations unchanged. RR quantum1, reduced FAI windows and N=4 alternate buffer interpretation remain supplementary.

SPECIFIED_IN_PRIOR_DOCUMENTS via S0 section 4:

- Synthesize the complete switch: common descriptor FIFOs, selection/output control and policy metadata/state. Exclude TB memory models, response tracking and simulation-only instrumentation.
- Descriptor storage alone is N*16*105 bits:6,720/13,440/26,880 for N=4/8/16. FCFS/FAI add32*N*16 timestamp bits:2,048/4,096/8,192, plus actual policy state. RR omits timestamps. These are logical storage counts, not mapped FF counts/area.
- Do not blackbox FIFO storage or omit its area/timing while claiming complete-switch PPA. No characterized SRAM macro is supplied; the common storage boundary must be completely mapped/accounted for.
- Hold technology library, PVT, clock, SDC, synthesis effort and optimization settings constant. Preserve actual versions, source/config hashes and commands.
- Report total mapped cell area, FF count/area and combinational area, WNS and critical paths. Account for any other sequential category so totals reconcile. No NanGate45 proxy or hardcoded NAND2 conversion.
- Determine one common clock target through pilot runs after implementation authorization, then freeze the shared clock/SDC profile for all nine. The prior5ns registered-adder smoke constraint is not a scheduler target. Do not use different relaxed targets per policy/N.
- Attempt activity-annotated pre-layout power when supported. Report activity window/source, annotation coverage, capability/license/library assumptions. Otherwise document the concrete limitation; no fabricated power or equivalent claim for an unannotated fallback.
- Keep parallel FAI classification on normally timed paths; no arbitrary multicycle/false-path exceptions.

Selected FastX environment: module Synopsys_x86-64/2024, user-reported DC/PT W-2024.09 and SAED32 RVT saed32rvt_tt0p78v25c.db. Actual remote access, library path and capability/license checks remain pending. No project synthesis/STA has run. Numerical clock/I/O-delay/load values belong in the pilot-derived common timing profile; no values are invented here and these execution prerequisites do not reopen specified FIFO/policy semantics.

## 12. Remaining questions and approval

Only these correctness-affecting details require explicit review beyond the restored requirements:

- Q1: initial RR/FAI control state. Proposed: RR polls source 0; all FAI sources start H, High first, no pending transitions, zero used quota/counters. Initial classes/turns were absent from the supplied prior-design summary.
- Q2: exact turn boundaries. Proposed: RR uses post-push/pop emptiness; FAI alternates10-fire class visits, relinquishes unused quota on emptiness, banks no credit and does not reset visit quota at window boundaries. Held old-class grants retain/consume their original quota context through stalls/classification.
- Q3: B/S accounting interval. Proposed: counters measure one window, include its closing-edge fire, then clear. S0 did not explicitly state boundary clearing versus cumulative totals; the choice changes adaptation and required arithmetic widths.

Review other proposed packing/names, reset clearing, measurement/test conventions together with this RC; they are not new major architecture TBDs. Original literal alternate pseudocode is a supplemental-source prerequisite, not a blocker for the main policy. FastX credentials/paths are execution prerequisites, not unresolved architecture choices.

**Do not create specs/APPROVAL.md, start RTL/models/testbenches, invoke rat-auto-design or mark full approval during this task.** The user must explicitly approve Spec v1.0 after resolving/accepting Q1–Q3 and the listed proposed defaults. Until then implementation remains NOT_STARTED and scheduler checks NOT_RUN.

## 13. Revision history

| Revision | Change | Approval |
| --- | --- | --- |
| v0.1 | Initial scaffold. | Not fully approved. |
| v0.2 | Six scope/tool decisions and separate WSL setup. | Individual confirmations only. |
| v1.0 RC1 | Restored supplied cycle contract, policies, verification/PPA and source/default distinctions. | RELEASE_CANDIDATE, NOT_APPROVED. |
