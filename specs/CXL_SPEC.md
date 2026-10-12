# CXL Specification Review v0.2

**Project:** UIUC ECE509 CXL-inspired Switch Scheduler

**Revision:** Specification Review v0.2 — user decision synchronization, 2026-10-13 (Asia/Taipei)

**State:** UNDER_REVIEW — six scope/tool decisions confirmed; complete architecture approval pending

**Implementation authorization:** None; scheduler and switch RTL must not begin until the specification is approved.

## 1. Purpose and current scope

Prepare a reproducible development environment and reviewable specification for a CXL-inspired switch scheduling project. The primary comparison is FCFS, round-robin (RR), and FAI-inspired across N=4,8,16 with one Memory Output (M=1). Scheduler interfaces and algorithm details remain under review. The term FAI-inspired does not establish conformance to a named published FAI algorithm; the policy/reference must be specified.

This draft records open requirements; it does not establish CXL protocol compliance, an implementation architecture, or performance targets. Any protocol subset and compliance claim require an explicit decision.

## 2. Known inputs

- The project is for UIUC ECE509 and concerns a CXL-inspired switch scheduler.
- FCFS, RR, FAI-inspired, and switch RTL remain NOT_STARTED; scheduler verification and all PPA experiments remain incomplete and NOT_RUN.
- The repository should retain the RTL Agent Team directory conventions where practical.
- Local and university FastX tool availability must be assessed separately.
- The user reports a validated FastX environment: module `Synopsys_x86-64/2024`, Design Compiler W-2024.09, PrimeTime W-2024.09, and SAED32 RVT library `saed32rvt_tt0p78v25c.db`.
- The user reports successful standalone registered-adder synthesis and STA on FastX. This is user-provided environment evidence, not a result for this project or a new verification by this agent.
- University libraries, licenses, PDK files, and proprietary executables must remain outside the repository.

## 2a. Confirmed decisions from the project owner

Source: the user's direct message on 2026-10-13 summarizing decisions confirmed in ChatGPT web. These facts are approved individually. They do not approve the entire specification or authorize RTL implementation.

| ID | Confirmed decision | Boundary |
| --- | --- | --- |
| U01 | Preserve the full 105-bit Descriptor: Tag32, Address32, Opcode1, Length8, Payload32. | No reduced descriptor in baseline storage/transport. Bit packing, field semantics, and transaction timing remain to be specified. |
| U02 | Baseline has one Memory Output, M=1. Response Tracking resides in the Testbench. | Do not add synthesized response-tracking RTL to the baseline. Queues and scheduling state boundaries still need review. |
| U03 | Compare FCFS, RR, FAI-inspired for N=4,8,16: nine synthesis experiments. | N's entity definition and each policy's exact behavior need confirmation; all nine use the common approved baseline. |
| U04 | WSL installation of Verilator, cocotb, and necessary open-source verification tools is authorized. | Compatible versions, essential build/lint prerequisites, and a dedicated venv are routine setup choices. Heavy SystemC/CDC, cloud, and unrelated dependencies are not automatically authorized. |
| U05 | Commercial synthesis/STA uses UIUC FastX Design Compiler, PrimeTime, and SAED32. | Existing university assets stay on the host; actual remote access, paths, timing constraints, and run results remain pending. |
| U06 | Scheduler RTL, scheduler verification, and PPA are not complete. | Prior infrastructure tests or an external adder smoke test do not count as completed scheduler work. |

### Full descriptor contract

| Field | Width (bits) | Status / remaining meaning |
| --- | ---: | --- |
| Tag | 32 | Width CONFIRMED; uniqueness/reuse and testbench response matching semantics pending. |
| Address | 32 | Width CONFIRMED; addressing unit/alignment and any scheduling relevance pending. |
| Opcode | 1 | Width CONFIRMED; opcode mapping and supported operations pending. |
| Length | 8 | Width CONFIRMED; bytes/beats/count encoding and service-cost interpretation pending. |
| Payload | 32 | Width CONFIRMED; relation to Length and whether this is inline data or an abstract request field pending. |
| **Total** | **105** | **32+32+1+8+32=105; confirmed.** |

Bit offsets are not inferred from the field-list order. A deterministic packing may be proposed during interface review; no packed RTL type is generated now. A 32-bit Payload alongside an 8-bit Length is not itself contradictory, but the transaction model must define whether Length may describe data beyond the inline payload.

### Synthesis experiment matrix

| Policy | N=4 | N=8 | N=16 |
| --- | --- | --- | --- |
| FCFS | FCFS_N4_M1 — NOT_RUN | FCFS_N8_M1 — NOT_RUN | FCFS_N16_M1 — NOT_RUN |
| RR | RR_N4_M1 — NOT_RUN | RR_N8_M1 — NOT_RUN | RR_N16_M1 — NOT_RUN |
| FAI-inspired | FAI_INSP_N4_M1 — NOT_RUN | FAI_INSP_N8_M1 — NOT_RUN | FAI_INSP_N16_M1 — NOT_RUN |

Each experiment retains the full descriptor and excludes testbench response tracking from synthesis. Queue inclusion/depth, pipeline boundary, timing constraints, and the meanings of N and each policy must be common and explicit before comparison. No area/timing results exist.

## 3. Requirements to review

Confirmed facts above replace corresponding TBDs only. The remaining choices below are unresolved; `DECISIONS.md` tracks partial decisions and their evidence.

| Area | Review requirement | Unresolved details |
| --- | --- | --- |
| Protocol and scope | Define the modeled CXL-inspired behavior and project deliverables. | Protocol subset/version, abstraction level, exclusions, required compliance checks: TBD. |
| Topology | M=1 Memory Output; evaluate N=4,8,16. | N's entity definition, scheduler/queue boundary, and memory-output contract: TBD. Multi-output routing/multicast is outside this baseline unless separately approved. |
| Data model | Full 105-bit descriptor with confirmed field widths. | Atomic descriptor versus multi-cycle service, field meanings, packing, ordering domains: TBD. |
| Queues | Define ownership, organization, and capacity. | Per-port/per-destination queues, depth, enqueue/dequeue rules, overflow policy: TBD. |
| FCFS | Define arrival ordering and eligibility precisely. | Timestamp/event definition, ties, blocked oldest item, ordering scope: TBD. |
| RR | Define rotation and eligible participants. | Per-port/per-queue rotation, initialization, pointer advance condition, idle behavior: TBD. |
| FAI-inspired | Define the comparison policy and its reference. | Ranking/service unit/history, update rules, tie handling, and required observations: TBD. Any dependence on responses must be reconciled with tracking in the TB. |
| Arbitration | Define request, grant, and acceptance behavior. | Multiple simultaneous grants, conflicts, atomicity, persistence, cancellation: TBD. |
| Flow control | Define how availability changes selection and transfer. | Ready/valid or credit model, credit timing, backpressure, stalls, retry rules: TBD. |
| Fairness and ordering | State required properties and their assumptions. | Starvation guarantees, service bounds, packet order, head-of-line policy: TBD. |
| Timing | Define cycle-level behavior. | Selection/transfer latency, pipeline stages, throughput, combinational boundaries: TBD. |
| Clock and reset | Define the clock/reset contract. | Clock domains, frequency target, reset polarity/type, state after reset, mid-traffic reset: TBD. |
| Parameters | Descriptor105, M=1, experiment N=4,8,16 confirmed. | Queue depths, state widths, legal other combinations, invalid configuration behavior: TBD. |
| Observability | Define any required external counters or debug signals. | Counters, widths, overflow, sampling/reset behavior, synthesizable debug: TBD. |
| Evaluation | Define workload and comparison methodology. | Traffic patterns, offered load, seeds, warmup, measurement windows, common configurations: TBD. |
| PPA | Nine primary synthesis experiments on FastX DC/PT + SAED32. | Top/synthesized boundary, remote access/path, clock, I/O delays, loads, corner methodology and power scope: TBD. |

## 4. Interface contract checklist

Descriptor field widths and M=1 are approved; other port names, handshake/state behavior, field encodings, and cycle semantics remain pending. Before RTL begins, specify:

1. N's entity definition, descriptor input and single memory-output interface, grant/transfer signals, and ownership of queue state. Do not add destination bits to the fixed descriptor without a reviewed change.
2. Flow-control signals and the exact event that accepts a request or completes a transfer.
3. Simultaneous enqueue/dequeue behavior, empty/full transitions, and same-cycle arbitration visibility.
4. Behavior under sustained backpressure, downstream recovery, invalid inputs, and reset.
5. Arbitration priority and tie resolution, including what state changes on a stalled or rejected grant.
6. Parameter types, legal combinations, default values, and compile-time checks.
7. Any clock-domain boundaries and whether a CDC flow is required. Do not add CDC infrastructure without an approved need.
8. How Tag/address/opcode/length/payload are interpreted and how TB-only response tracking matches accepted requests without unapproved RTL response state.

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

Use the authorized WSL Verilator/cocotb toolchain for local verification setup. Response Tracking belongs to the future testbench; no such scheduler testbench is implemented now. Review compiler/lint availability, simulator/version support, regression commands, test seeds, failure artifacts, and required FastX synthesis/STA checks. Decide whether formal/CDC checks are required after their scope is known. Heavy SystemC, CDC, cloud, or unrelated EDA dependencies remain deferred. Generic isolated infrastructure fixtures may verify tool operation and must be reported separately from scheduler results.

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
| Specification Review v0.2 | Six user-confirmed scope/tool decisions synchronized; conflicts and remaining blockers reviewed. | Individual U01–U06 confirmed; complete-spec approval PENDING. |
