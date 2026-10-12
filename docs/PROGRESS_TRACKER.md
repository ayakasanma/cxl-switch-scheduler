# CXL Project Progress Tracker

Updated 2026-10-13 (Asia/Taipei). This file was absent from the initial commit and pre-update checkout; it is now created from `docs/STATUS.md`, existing files and the user's direct confirmed decisions. It is not a recovered ChatGPT web artifact. `STATUS.md` remains the detailed implementation/check record; both documents must agree.

## Continuity and confirmed baseline

The existing repository is `C:\Users\jay92\Documents\Coding Space\CXL\cxl-scheduler`, branch `main`, initial scaffold commit `e001b77`. The pre-update checkout was clean and its 66 tracked files remained present. No second repository was initialized. Prior phase-1/2/3 design directories contained only placeholders; the file names in `docs/CLAUDE.md` were guide examples, not completed architecture documents.

- Full descriptor105: Tag32 + Address32 + Opcode1 + Length8 + Payload32.
- Baseline M=1 Memory Output; Response Tracking in TB.
- Comparison: FCFS, RR, FAI-inspired by N=4,8,16, nine synthesis experiments.
- Local toolchain: authorized WSL Verilator/cocotb and necessary open-source tools.
- Commercial synthesis/STA: UIUC FastX DC/PT + SAED32, access still pending.
- Specification v0.2 is UNDER_REVIEW. RTL gate CLOSED; no full architecture approval.

## Work state

| Work item | State | Evidence / remaining work |
| --- | --- | --- |
| Existing Git/environment scaffold | PRESERVED | Initial commit and previous tracked files verified. |
| Six decision synchronization | COMPLETE | Spec v0.2 and `specs/DECISIONS.md`; individual decisions only. |
| Architecture conflict review | COMPLETE_FOR_CURRENT_FILES | Old NanGate45 proxy superseded; plugin reset/SRAM/domain defaults cannot override the spec. |
| Full architecture/interface/policy approval | PENDING | Review groups R1–R5 in `specs/DECISIONS.md`. |
| WSL minimal toolchain installation | COMPLETE | Verilator5.052, cocotb2.1.0, pytest9.1.1, Verible and required build/runtime tools installed and checked; `docs/WSL_SETUP.md`. |
| Generic environment integration smoke | PASS | Both linters, compilation/linking, real cocotb VPI execution and JUnit checks passed for one temporary wire test; separate from scheduler verification. |
| FCFS RTL | NOT_STARTED | Policy/interface unresolved. |
| RR RTL | NOT_STARTED | Policy/interface unresolved. |
| FAI-inspired RTL | NOT_STARTED | Policy/reference unresolved. |
| Switch/integration/queue RTL | NOT_STARTED | Boundary/queue/handshake unresolved. |
| Scheduler reference model/testbench | NOT_STARTED | Approved semantics required; response tracking belongs in future TB. |
| Scheduler verification | NOT_RUN | No scheduler RTL or tests exist. |
| FastX access/preflight | NOT_VERIFIED | Connection/authentication/remote paths not supplied. |
| Scheduler synthesis/STA/PPA | NOT_RUN | No approved design or real project result. |

## Nine synthesis experiments

| Policy | N=4, M=1 | N=8, M=1 | N=16, M=1 |
| --- | --- | --- | --- |
| FCFS | NOT_RUN | NOT_RUN | NOT_RUN |
| RR | NOT_RUN | NOT_RUN | NOT_RUN |
| FAI-inspired | NOT_RUN | NOT_RUN | NOT_RUN |

Prior remote-runner unit tests and the user-reported standalone FastX registered-adder test are infrastructure/environment evidence only. They do not complete any scheduler milestone. No fabricated timing, area, power, coverage or fairness result is recorded.
