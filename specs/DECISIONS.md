# Pending Architecture Decisions

**State:** PENDING_REVIEW

**Approved specification:** None

**RTL implementation authorization:** None

No architectural choice is inferred from this scaffold. Record the selected choice, rationale, approver, approval date, and specification revision when a decision is made. A proposed choice is not an approved choice.

| ID | Topic | Decision needed | Status | Approved choice |
| --- | --- | --- | --- | --- |
| D01 | Project scope | CXL-inspired protocol subset, abstraction level, required deliverables, and any compliance claim. | PENDING | TBD |
| D02 | Topology | Port counts, connectivity, input/output arbitration boundaries, and multicast scope. | PENDING | TBD |
| D03 | Scheduling unit | Request, packet, or flit; metadata, sizes, and destination encoding. | PENDING | TBD |
| D04 | Queue architecture | Queue ownership, per-port/per-destination organization, depths, and capacity policy. | PENDING | TBD |
| D05 | Interface | Signal names/widths, acceptance events, grant/transfer contract, and cancellation behavior. | PENDING | TBD |
| D06 | FCFS semantics | Arrival event, ordering scope, ties, and behavior when the oldest item is blocked. | PENDING | TBD |
| D07 | RR semantics | Rotation population, initial pointer, advancement event, and idle/stall behavior. | PENDING | TBD |
| D08 | FAI definition | Expansion, intended algorithm, ranking/state updates, and tie resolution. | PENDING | TBD |
| D09 | Arbitration conflicts | Number of grants, resource exclusivity, simultaneous operations, and atomicity. | PENDING | TBD |
| D10 | Backpressure/flow control | Ready/valid or credits, availability timing, persistent grants, and recovery. | PENDING | TBD |
| D11 | Fairness and order | Starvation/service requirements, eligible population, ordering guarantees, and head-of-line behavior. | PENDING | TBD |
| D12 | Cycle behavior | Selection/transfer latency, pipeline boundaries, and enqueue/dequeue visibility. | PENDING | TBD |
| D13 | Clock/reset | Clock domains, frequency target, reset polarity/type, initialized state, and mid-traffic reset behavior. | PENDING | TBD |
| D14 | Parameterization | Counts/widths/depths, defaults, legal ranges, non-power-of-two cases, and invalid combinations. | PENDING | TBD |
| D15 | Exceptional cases | Empty/full behavior, overflow, invalid destination, malformed request, and retry/drop policy. | PENDING | TBD |
| D16 | Observability | Required counters/debug ports, widths, wrap/saturation, and sampling/reset semantics. | PENDING | TBD |
| D17 | Workloads | Traffic patterns/load levels, seeds, warmup, windows, and configurations shared across policies. | PENDING | TBD |
| D18 | Metrics/targets | Throughput, latency, fairness, occupancy/loss definitions, and acceptance thresholds. | PENDING | TBD |
| D19 | Verification | Reference-model language/contract, simulator, directed/random tests, invariants, and required checks. | PENDING | TBD |
| D20 | Formal/CDC scope | Whether these flows are required, property/domain scope, available tools, and dependency approval. | PENDING | TBD |
| D21 | Synthesis/STA | Top module, SDC constraints, library/corner, reports, comparison methodology, and required PPA metrics. | PENDING | TBD |
| D22 | FastX integration | Authorized SSH host/account, remote workspace, module setup, external library path, and artifact retrieval. | PENDING | TBD |
| D23 | Repository workflow | Supported host/runtime versions, regression entrypoints, review process, and result retention policy. | PENDING | TBD |
| D24 | Implementation approval | Approver, exact approved specification revision, resolved blockers, and explicitly deferred items. | PENDING | TBD |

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

**CLOSED.** No specification approval has been recorded. Environment and specification scaffolding may proceed; RTL generation and `rat-auto-design` must wait.
