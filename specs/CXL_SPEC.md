# CXL Specification Review v0.1

**Project:** UIUC ECE509 CXL-inspired Switch Scheduler

**Revision:** Specification Review v0.1

**State:** UNDER_REVIEW — architecture approval pending

**Implementation authorization:** None; scheduler and switch RTL must not begin until the specification is approved.

## 1. Purpose and current scope

Prepare a reproducible development environment and reviewable specification for a CXL-inspired switch scheduling project. FCFS, round-robin (RR), FAI, and switch RTL are intended project areas, but their interfaces and behavior remain unapproved. FAI's expansion and algorithm must be supplied or confirmed during review.

This draft records open requirements; it does not establish CXL protocol compliance, an implementation architecture, or performance targets. Any protocol subset and compliance claim require an explicit decision.

## 2. Known inputs

- The project is for UIUC ECE509 and concerns a CXL-inspired switch scheduler.
- FCFS, RR, FAI, and switch RTL must remain NOT_STARTED during environment preparation.
- The repository should retain the RTL Agent Team directory conventions where practical.
- Local and university FastX tool availability must be assessed separately.
- The user reports a validated FastX environment: module `Synopsys_x86-64/2024`, Design Compiler W-2024.09, PrimeTime W-2024.09, and SAED32 RVT library `saed32rvt_tt0p78v25c.db`.
- The user reports successful standalone registered-adder synthesis and STA on FastX. This is user-provided environment evidence, not a result for this project or a new verification by this agent.
- University libraries, licenses, PDK files, and proprietary executables must remain outside the repository.

## 3. Requirements to review

Every TBD below is unresolved. `DECISIONS.md` tracks the choices and their approval evidence.

| Area | Review requirement | Unresolved details |
| --- | --- | --- |
| Protocol and scope | Define the modeled CXL-inspired behavior and project deliverables. | Protocol subset/version, abstraction level, exclusions, required compliance checks: TBD. |
| Topology | Define the switch and arbitration boundaries. | Port count, input/output connectivity, unicast/multicast, ingress/egress arbitration: TBD. |
| Data model | Define the unit of scheduling and information visible to each scheduler. | Request/packet/flit granularity, metadata, sizes, destinations, ordering domains: TBD. |
| Queues | Define ownership, organization, and capacity. | Per-port/per-destination queues, depth, enqueue/dequeue rules, overflow policy: TBD. |
| FCFS | Define arrival ordering and eligibility precisely. | Timestamp/event definition, ties, blocked oldest item, ordering scope: TBD. |
| RR | Define rotation and eligible participants. | Per-port/per-queue rotation, initialization, pointer advance condition, idle behavior: TBD. |
| FAI | Define the name, algorithm, and state. | Expansion, ranking/selection, update rules, tie handling, intended comparison: TBD. |
| Arbitration | Define request, grant, and acceptance behavior. | Multiple simultaneous grants, conflicts, atomicity, persistence, cancellation: TBD. |
| Flow control | Define how availability changes selection and transfer. | Ready/valid or credit model, credit timing, backpressure, stalls, retry rules: TBD. |
| Fairness and ordering | State required properties and their assumptions. | Starvation guarantees, service bounds, packet order, head-of-line policy: TBD. |
| Timing | Define cycle-level behavior. | Selection/transfer latency, pipeline stages, throughput, combinational boundaries: TBD. |
| Clock and reset | Define the clock/reset contract. | Clock domains, frequency target, reset polarity/type, state after reset, mid-traffic reset: TBD. |
| Parameters | Define configurable dimensions and legal values. | Widths, counts, depths, bounds, non-power-of-two support, invalid configuration handling: TBD. |
| Observability | Define any required external counters or debug signals. | Counters, widths, overflow, sampling/reset behavior, synthesizable debug: TBD. |
| Evaluation | Define workload and comparison methodology. | Traffic patterns, offered load, seeds, warmup, measurement windows, common configurations: TBD. |
| PPA | Define the synthesis and STA experiment. | Top module, library path outside repo, clock, I/O delays, loads, corner, reporting units: TBD. |

## 4. Interface contract checklist

No port names, signal widths, or encodings are approved yet. Before RTL begins, specify:

1. Request/data inputs, destination information, grant/data outputs, and ownership of queue state.
2. Flow-control signals and the exact event that accepts a request or completes a transfer.
3. Simultaneous enqueue/dequeue behavior, empty/full transitions, and same-cycle arbitration visibility.
4. Behavior under sustained backpressure, downstream recovery, invalid inputs, and reset.
5. Arbitration priority and tie resolution, including what state changes on a stalled or rejected grant.
6. Parameter types, legal combinations, default values, and compile-time checks.
7. Any clock-domain boundaries and whether a CDC flow is required. Do not add CDC infrastructure without an approved need.

## 5. Metrics and acceptance criteria

| Metric/check | Definition | Acceptance criterion | Result |
| --- | --- | --- | --- |
| Functional correctness | Approved transfer/ordering model: TBD. | TBD. | NOT_RUN |
| Throughput | Unit, denominator, interval, and load conditions: TBD. | TBD. | NOT_RUN |
| Latency | Start/end events, units, percentile/mean reporting: TBD. | TBD. | NOT_RUN |
| Fairness/starvation | Population, statistic/bound, eligibility assumptions: TBD. | TBD. | NOT_RUN |
| Queue occupancy/drops | Sampling convention and loss definition: TBD. | TBD. | NOT_RUN |
| Area | Library/corner and synthesis methodology: TBD. | TBD. | NOT_RUN |
| Timing | Constraint set, corner, clock period, slack definition: TBD. | TBD. | NOT_RUN |
| Power, if required | Activity source, tool, assumptions, and units: TBD. | TBD. | NOT_RUN |

There are no scheduler simulation, synthesis, STA, PPA, or formal results.

## 6. Planned verification review

The verification plan must define a reference model and consistent transaction trace, directed boundary tests, reproducible randomized traffic, and checks for conservation, legal grants, ordering, and fairness where applicable. Exact properties must follow the approved semantics.

Review compiler/lint availability, cocotb integration, simulator/version support, regression commands, test seeds, failure artifacts, and required synthesis/STA checks. Decide whether formal verification is required and which tool is available before preparing a formal flow. Heavy SystemC, CDC, cloud, or unrelated EDA dependencies require user approval before installation.

Future results must identify the source revision, tool/version, configuration, constraints, command, exit status, and output location. Failed or unexecuted checks must be reported explicitly. User-reported external smoke tests cannot substitute for project verification.

## 7. Architecture approval gate

Implementation may begin only after the project owner approves a concrete revision of this specification and records that approval in `DECISIONS.md`. The approved revision must resolve all decisions blocking architecture, interfaces, scheduler semantics, and correctness tests. Optional items may remain deferred only with an explicit rationale and bounded scope. After that approval, mirror the approver, date, and exact specification revision into `specs/APPROVAL.md` using the format in `docs/FASTX.md` to enable the remote synthesis/STA gate. That file is absent until approval is actually given.

Until then:

- Keep every RTL implementation item NOT_STARTED in `docs/STATUS.md`.
- Do not generate FCFS, RR, FAI, queue, fabric, or switch RTL.
- Do not invoke `rat-auto-design`.
- Limit work to environment setup, documentation, and configurable orchestration scaffolding.

## 8. Review record

| Revision | Description | Approval |
| --- | --- | --- |
| Specification Review v0.1 | Initial requirements and open-decision scaffold. | PENDING |
