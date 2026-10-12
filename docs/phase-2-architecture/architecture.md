# CXL baseline architecture review — v0.2

State: PARTIAL_DECISIONS_CONFIRMED / UNDER_REVIEW. This is a decision synchronization memo, not an approved implementation architecture. See `specs/CXL_SPEC.md` and `specs/DECISIONS.md` for the authoritative contract and unresolved questions.

## Confirmed scope

The baseline preserves each complete 105-bit descriptor, has one Memory Output (M=1), and places Response Tracking in the Testbench. Compare FCFS, RR and FAI-inspired for the exact N values 4,8,16. The three by three synthesis matrix is approved as experiment scope; every experiment is NOT_RUN.

N is provisionally understood as requester/input count for discussion; that entity definition is not yet approved locally and must be confirmed before defining ports. No input queue ownership/depth, arbitration state, memory service model or pipeline is inferred here.

The Testbench will own response tracking when verification is authorized. No synthesized response tracker is part of the baseline. The full descriptor is not reduced to arbitration metadata for baseline storage/transport; any scheduling sideband/state must be separately specified.

## Boundaries that remain unresolved

- Whether the synthesized DUT includes ingress FIFOs and what queue depths/storage implementation it contains.
- Whether one accepted descriptor represents an atomic service or locks the output for multiple cycles; Opcode and Length semantics relative to Payload32.
- Exact FCFS/RR/FAI-inspired rules, acceptance/stall behavior, state update and tie handling.
- Interface handshake, enqueue/dequeue visibility, output pipeline, clock/reset and required fairness guarantees.
- Common PPA boundary and timing constraints; power methodology if required.

FAI-inspired must identify an algorithm/reference, not rely on the name alone. If it depends on completion/response information, its observable inputs and state must be reconciled with TB-only response tracking before RTL is authorized.

## Tool and comparison policy

WSL Verilator/cocotb provides the approved local verification environment. Commercial synthesis/STA uses FastX DC/PT with SAED32. The earlier generic TSMC28/NanGate45 proxy guide does not apply. The prior registered-adder smoke test is user-provided environment evidence; this architecture has no synthesis/STA result.

Do not automatically infer async reset or SRAM macros from plugin templates. An uncharacterized/blackboxed queue cannot be omitted from area/timing while claiming a complete comparable PPA result. Remote library assets stay on the university host.

## Gate

RTL/implementation remains CLOSED. Resolve the review groups in `specs/DECISIONS.md`, record explicit approval of an exact specification revision, then prepare implementation and scheduler verification. Environment smoke checks do not open this gate.
