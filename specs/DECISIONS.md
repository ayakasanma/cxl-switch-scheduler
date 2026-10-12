# Architecture Decisions and Remaining Questions

**State:** PARTIALLY_CONFIRMED — 2026-10-13 user decision synchronization

**Complete approved specification:** None; Specification Review v0.2 remains UNDER_REVIEW.

**RTL implementation authorization:** None

The user directly confirmed decisions U01–U06 on 2026-10-13 (Asia/Taipei); their exact scope is recorded in `CXL_SPEC.md` section 2a. This is evidence for those individual decisions, not a complete architecture approval. `PARTIAL` means some facts are confirmed while the listed remaining question is unresolved. `PROPOSED` interpretations never count as approved choices.

| ID | Topic | Decision needed | Status | Approved choice |
| --- | --- | --- | --- | --- |
| D01 | Project scope | Define protocol abstraction and acceptance scope; no CXL compliance claim inferred. | PARTIAL | Primary comparison FCFS/RR/FAI-inspired; RTL, verification and PPA all unfinished (U03/U06). |
| D02 | Topology | Confirm what N counts and scheduler/queue boundaries; define the single memory-output interface. | PARTIAL | Baseline M=1 Memory Output; N=4,8,16 experiment values (U02/U03). |
| D03 | Scheduling unit | Field meanings/packing and atomic-descriptor versus multi-cycle service. | PARTIAL | Full105: Tag32, Address32, Opcode1, Length8, Payload32 (U01). |
| D04 | Queue architecture | Queue ownership, per-port/per-destination organization, depths, and capacity policy. | PENDING | TBD |
| D05 | Interface | Signal names/handshakes, acceptance events, grant/transfer contract, and cancellation behavior. | PARTIAL | Descriptor width105 and M=1 fixed; response tracking in TB (U01/U02). |
| D06 | FCFS semantics | Arrival event, ordering scope, ties, and behavior when the oldest item is blocked. | PENDING | TBD |
| D07 | RR semantics | Rotation population, initial pointer, advancement event, and idle/stall behavior. | PENDING | TBD |
| D08 | FAI-inspired policy | Exact reference/formula, ranking/service cost/history, state updates and ties; reconcile any response dependence with TB-only tracking. | PARTIAL | Compare a FAI-inspired policy; no exact published-algorithm conformance inferred (U03). |
| D09 | Arbitration conflicts | Define single-output acceptance, exclusivity, simultaneous operations, and atomicity. | PARTIAL | One Memory Output in baseline (U02); cycle capacity/locking still TBD. |
| D10 | Backpressure/flow control | Ready/valid or credits, availability timing, persistent grants, and recovery. | PENDING | TBD |
| D11 | Fairness and order | Starvation/service requirements, eligible population, ordering guarantees, and head-of-line behavior. | PENDING | TBD |
| D12 | Cycle behavior | Selection/transfer latency, pipeline boundaries, and enqueue/dequeue visibility. | PENDING | TBD |
| D13 | Clock/reset | Clock domains, frequency target, reset polarity/type, initialized state, and mid-traffic reset behavior. | PENDING | TBD |
| D14 | Parameterization | Queue/state widths and other legal combinations/defaults; what N represents. | PARTIAL | Descriptor105; baseline M=1; experiment N=4,8,16 (U01–U03). |
| D15 | Exceptional cases | Empty/full behavior, overflow, invalid destination, malformed request, and retry/drop policy. | PENDING | TBD |
| D16 | Observability | Any scheduler counters/debug ports and required visible acceptance events. | PARTIAL | Response Tracking in TB, outside synthesized baseline RTL (U02). |
| D17 | Workloads | Traffic patterns/load levels, seeds, warmup, windows, and configurations shared across policies. | PENDING | TBD |
| D18 | Metrics/targets | Throughput, latency, fairness, occupancy/loss definitions, and acceptance thresholds. | PENDING | TBD |
| D19 | Verification | Reference-model semantics/language, directed/random tests, invariants and acceptance checks. | PARTIAL | WSL Verilator/cocotb approved; response tracking in future TB; scheduler verification unfinished (U02/U04/U06). |
| D20 | Formal/CDC scope | Whether these flows are required, property/domain scope, available tools, and dependency approval. | PENDING | TBD |
| D21 | Synthesis/STA | Synthesized boundary, SDC clock/I/O/load constraints, reporting and power scope. | PARTIAL | FastX DC/PT + SAED32; three policies by three N values = nine synthesis experiments, all NOT_RUN (U03/U05/U06). |
| D22 | FastX integration | Supply actual SSH host/account/authentication, remote workspace, module setup and external library path. | PARTIAL | University commercial flow selected (U05); access unverified, no proprietary asset transfer. |
| D23 | Repository workflow | Record tested versions/scripts and reproducible environment; regression details follow the approved design. | PARTIAL | Existing repository reused; WSL Verilator/cocotb and necessary open-source tool installs authorized (U04). |
| D24 | Implementation approval | Approver, exact approved specification revision, resolved blockers, and explicitly deferred items. | PENDING | TBD |

## Decisions that genuinely need the project owner

| Review group | Required decision | Why it matters |
| --- | --- | --- |
| R1 — Boundary/transaction | Confirm N means requester/input count; decide whether ingress FIFOs are synthesized and their depth. Define Opcode/Length and the relation to Payload32; atomic descriptor or multi-cycle service. | Defines ports, state/queue area, service unit and what the nine PPA results compare. A numeric descriptor width alone does not settle these. |
| R2 — Scheduling policies | Provide the exact FAI-inspired policy/reference and service accounting. Set FCFS arrival/tie rules and RR advancement rules under stall/acceptance. | Without these, correctness/fairness is not well-defined; a response-dependent FAI design may conflict with TB-only response tracking. |
| R3 — Interface/cycles | Choose ready/valid versus credits, stalled-output persistence, same-cycle enqueue/dequeue visibility, pipeline latency, and clock/reset semantics. | Changes arbitration eligibility, state updates and timing behavior. Plugin defaults do not resolve it. |
| R4 — Evaluation/PPA | Define the common synthesized boundary, clock/I/O/load constraints, workload goals, latency/fairness metrics and whether power is required. | Ensures the nine experiments are comparable and results have a defined acceptance meaning. |
| R5 — Final approval | Approve an exact revised spec after R1–R4 are resolved or explicitly bounded/deferred. | Individual scope decisions do not open the RTL/remote synthesis gate. |

FastX host/account, VPN/authentication, remote work root and existing library path are required access information, not a new decision about which EDA tools/library to use. Package versions, isolated venv location, build prerequisites, script naming and documentation organization are agent-owned setup choices within U04; do not ask the user to reapprove them. Proposed field packing/names can be made deterministic during interface review without creating a separate product decision unless an external interface imposes a constraint.

## Approval record template

Use this record for each accepted decision; do not fill approval fields before approval is actually provided.

```text
Decision ID:
Selected choice:
Rationale:
Alternatives considered:
Specification revision:
Approver:
Approval date:
Deferred details and scope (if any):
Verification impact:
```

## Environment evidence supplied by the user

The user identifies `Synopsys_x86-64/2024`, Design Compiler W-2024.09, PrimeTime W-2024.09, and SAED32 RVT `saed32rvt_tt0p78v25c.db` on FastX, and reports a successful standalone registered-adder synthesis/STA smoke test there. This does not establish local access or a successful run of this project's scripts. Remote access and every future invocation must be verified separately.

## Gate state

**CLOSED.** U01–U06 are confirmed individually, but complete specification approval has not been recorded. Authorized WSL tool installation, environment checks and documentation synchronization may proceed. Scheduler RTL, scheduler testbenches/reference algorithms, `rat-auto-design`, synthesis and STA must wait.
