# CXL Project Progress Tracker

Updated 2026-10-13 (Asia/Taipei). This file was absent from the initial commit and pre-update checkout; it is now created from `docs/STATUS.md`, existing files and the user's direct confirmed decisions. It is not a recovered ChatGPT web artifact. `STATUS.md` remains the detailed implementation/check record; both documents must agree.

## Continuity and confirmed baseline

The existing repository is `C:\Users\jay92\Documents\Coding Space\CXL\cxl-scheduler`, branch `main`, initial scaffold commit `e001b77`. The pre-update checkout was clean and its 66 tracked files remained present. No second repository was initialized. Prior phase-1/2/3 design directories contained only placeholders; the file names in `docs/CLAUDE.md` were guide examples, not completed architecture documents.

- Full descriptor105: Tag32 + Address32 + Opcode1 + Length8 + Payload32.
- N=request sources4/8/16; D16 entries per source; equal-cost atomic service, Length adds no service cycles.
- Baseline M=1 Memory Output; Response Tracking in TB.
- Comparison: FCFS, RR, FAI-inspired by N=4,8,16, nine synthesis experiments.
- Local toolchain: authorized WSL Verilator/cocotb and necessary open-source tools.
- Commercial synthesis/STA: UIUC FastX DC/PT + SAED32, access still pending.
- Spec v1.0 is APPROVED. Q1–Q3 resolved; consistent defaults retained. Controlled implementation gate OPEN; no progress inferred from approval.

## Work state

| Work item | State | Evidence / remaining work |
| --- | --- | --- |
| Existing Git/environment scaffold | PRESERVED | Initial commit and previous tracked files verified. |
| Prior six-decision synchronization | COMPLETE | Preserved in history and RC; individual confirmations only. |
| Spec v1.0 reconciliation | APPROVED | Current user-supplied prior design restored; source categories and limitations in `docs/SPEC_REVIEW.md`. No original report inspection claimed. |
| Architecture conflict review | COMPLETE_FOR_CURRENT_FILES | Full105 supersedes Tag-only; synchronous reset/Python references/full FIFO PPA override generic templates. |
| Full Spec v1.0 approval | APPROVED | Project owner2026-10-13; specs/APPROVAL.md. Controlled implementation authorized. |
| WSL minimal toolchain installation | COMPLETE | Verilator5.052, cocotb2.1.0, pytest9.1.1, Verible and required build/runtime tools installed and checked; `docs/WSL_SETUP.md`. |
| Generic environment integration smoke | PASS | Both linters, compilation/linking, real cocotb VPI execution and JUnit checks passed for one temporary wire test; separate from scheduler verification. |
| FCFS RTL | NOT_STARTED | Approved semantics; implementation not started at freeze. |
| RR RTL | NOT_STARTED | Quantum/fire contract restored; Q1/Q2 and approved; implementation not started at freeze. |
| FAI-inspired RTL | NOT_STARTED | Main policy restored; Q1–Q3 and approved; implementation not started at freeze. |
| Switch/integration/queue RTL | NOT_STARTED | N/D/M, FIFO/handshake contract restored; approved; implementation not started at freeze. |
| Scheduler reference model/testbench | NOT_STARTED | Approved semantics required; response tracking belongs in future TB. |
| Scheduler verification | NOT_RUN | No scheduler RTL or tests exist. |
| FastX access/preflight | NOT_VERIFIED | Connection/authentication/remote paths not supplied. |
| Scheduler synthesis/STA/PPA | NOT_RUN | Approved design; RTL/remote execution prerequisites and actual project runs pending. |

## Nine primary synthesis experiments (D16,M1,full105)

| Policy | N=4, M=1 | N=8, M=1 | N=16, M=1 |
| --- | --- | --- | --- |
| FCFS | NOT_RUN | NOT_RUN | NOT_RUN |
| RR quantum10 | NOT_RUN | NOT_RUN | NOT_RUN |
| FAI-inspired W5,000,000;10/10 | NOT_RUN | NOT_RUN | NOT_RUN |

Prior remote-runner unit tests and the user-reported standalone FastX registered-adder test are infrastructure/environment evidence only. They do not complete any scheduler milestone. No fabricated timing, area, power, coverage or fairness result is recorded.

Reports stating that FCFS/RR were already implemented or verified are not local execution evidence. The RC restores design requirements, not those completion claims. RR quantum1, FAI short-window stress and literal-buffer interpretation checks remain supplemental and unrun.

## Current controlled implementation assignment

At freeze, all implementation is still NOT_STARTED and scheduler checks/PPA NOT_RUN. Assign Claude RTL Agent Team sequential milestones: common FIFO/descriptor, common hold/output, FCFS/model, RR/model. Codex independently reviews before FAI integration. No concurrent conflicting writes. FAI and supplement are approved later milestones, not implemented yet. Any claim of progress below requires actual logs/files/test evidence.

Frozen approved specification: `1af80967bbc2fb83224f4725c4fb450889e69c62`. Implementation evidence follows separately.
