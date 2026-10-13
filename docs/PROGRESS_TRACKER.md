# CXL Project Progress Tracker

Updated2026-10-13 (Asia/Taipei). This is a local execution record, not a recovered ChatGPT web artifact. Detailed evidence is in STATUS.md and IMPLEMENTATION_RESULTS.md.

## Continuity

Single existing repository: C:\Users\jay92\Documents\Coding Space\CXL\cxl-scheduler, branch main. Preserved initial scaffold e001b77, authorized WSL setup d1c9d02 and RC1 a518e1e. Approved Spec v1.0 frozen at `1af80967bbc2fb83224f4725c4fb450889e69c62`; reviewed controlled plan c10d19a. Verified M1 checkpoint `d0f2989f20ead8e1866e94e67dfc0ca4d3a0acdb`. Partial M2 remains visible in the working tree; nothing was discarded or recreated.

Baseline full105, N4/8/16, D16, M1 output, TB responses, FCFS/RR10/Main FAI nine configurations. Q1-Q3 and Option A are approved; Algorithm-2 is a separately selected supplement. Commercial DC/PT/SAED32 stays on FastX; local checks use installed WSL Verilator/cocotb.

## Actual progress

| Item | State | Evidence / next action |
| --- | --- | --- |
| Spec v1.0 approval/freeze | COMPLETE | Owner2026-10-13; specs/APPROVAL.md and frozen commit above. |
| Existing repository/WSL toolchain | PRESERVED_READY | No reinitialization or reinstallation; actual current M1 runs succeeded. |
| Native Claude/plugin preflight | PASS | CLI2.1.289, RAT0.14.6, frozen-spec read/write/WSL commands succeeded noninteractively. |
| RAT Phase4/5 delegation | ACTUALLY_INVOKED | uarch-to-verify-orchestrator -> serial rtl-coder/testbench-dev; prompts/transcripts/diffs retained. |
| Common descriptor/FIFO | COMPLETE_M1 |20 Python +90 cocotb per full run; strict TS_EN0/1 lint; independent Codex rerun PASS. |
| Common hold/output | IN_PROGRESS_BLOCKED | Initial source; lint N4/8/16 PASS, functional tests NOT_RUN. |
| Shared switch_top | IN_PROGRESS_BLOCKED | Shell; missing aliases, unsupported policies, no integrated functional result. |
| FCFS/model | NOT_STARTED | Resume after M2 tests pass. |
| RR/model | NOT_STARTED | Resume after FCFS milestone. |
| Main FAI/model | NOT_STARTED | Review common/FCFS/RR before integration. |
| Algorithm-2/model | NOT_STARTED | Separate later variant; comparisons after primary nine. |
| Policy/integrated randomized verification | NOT_RUN | Full seed matrix and FAI windows pending. |
| FastX/synthesis/STA/power | NOT_VERIFIED / NOT_RUN | No actual remote scheduler result. |

Claude account HTTP429 session limit stopped M2; reported reset11:20am Asia/Taipei. This is an external execution blocker, not a Spec approval question. No Codex-generated replacement RTL. Exact continuation in docs/RESUME_CLAUDE.md.

## Nine primary synthesis configurations

| Policy | N4 | N8 | N16 |
| --- | --- | --- | --- |
| FCFS | NOT_RUN | NOT_RUN | NOT_RUN |
| RR quantum10 | NOT_RUN | NOT_RUN | NOT_RUN |
| Main FAI W5,000,000;10/10 | NOT_RUN | NOT_RUN | NOT_RUN |

The prior registered-adder FastX result is user-provided environment evidence only. Current FIFO tests, initial hold lint and intentional negative tests do not create policy performance/PPA/coverage claims. Clock/load/uncertainty/I/O/wire-load/effort/reporting settings will be pilot-derived and frozen identically; no numerical target is invented now.
