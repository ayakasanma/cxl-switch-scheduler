# CXL Project Progress Tracker

Updated2026-10-15 (Asia/Taipei). This is a local execution record, not a recovered ChatGPT web artifact. Detailed evidence is in STATUS.md and IMPLEMENTATION_RESULTS.md.

## Continuity

Single existing repository: C:\Users\jay92\Documents\Coding Space\CXL\cxl-scheduler, branch main. Preserved initial scaffold e001b77, authorized WSL setup d1c9d02 and RC1 a518e1e. Approved Spec v1.0 frozen at `1af80967bbc2fb83224f4725c4fb450889e69c62`; reviewed controlled plan c10d19a. Verified M1 checkpoint `d0f2989f20ead8e1866e94e67dfc0ca4d3a0acdb`. M2 is now verified/committed at `7febabbb67584c0d5df65e8e77394127abfd8422`; nothing was discarded or recreated.

Baseline full105, N4/8/16, D16, M1 output, TB responses, FCFS/RR10/Main FAI nine configurations. Q1-Q3 and Option A are approved; Algorithm-2 is a separately selected supplement. Commercial DC/PT/SAED32 stays on FastX; local checks use installed WSL Verilator/cocotb.

## Actual progress

| Item | State | Evidence / next action |
| --- | --- | --- |
| Spec v1.0 approval/freeze | COMPLETE | Owner2026-10-13; specs/APPROVAL.md and frozen commit above. |
| Existing repository/WSL toolchain | PRESERVED_READY | No reinitialization or reinstallation; actual current M1 runs succeeded. |
| Native Claude/plugin preflight | PASS | CLI2.1.299, RAT0.14.6; frozen-spec read/write/WSL succeeded on2026-10-15. Repaired-proxy session authored FCFS RTL before weekly quota interruption. |
| RAT Phase4/5 delegation | ACTUALLY_INVOKED | uarch-to-verify-orchestrator -> serial rtl-coder/testbench-dev; prompts/transcripts/diffs retained. |
| Common descriptor/FIFO | COMPLETE_M1 |20 Python +90 cocotb per full run; strict TS_EN0/1 lint; independent Codex rerun PASS. |
| Common hold/output | COMPLETE_M2 |367 tests PASS, strict lint, independent Codex full rerun; logs/review preserved. |
| Shared switch_top | FCFS_RTL_LINT_ONLY | FCFS0/counter/selector present; strict lint N4/8/16 passes; actual switch simulation pending. |
| FCFS/model | PARTIAL_RTL_LINT | RTL checkpoint99124df; independent model/cocotb/runner/60-run regression NOT_STARTED. |
| RR/model | NOT_STARTED | Resume after FCFS milestone. |
| Main FAI/model | NOT_STARTED | Review common/FCFS/RR before integration. |
| Algorithm-2/model | NOT_STARTED | Separate later variant; comparisons after primary nine. |
| Policy/integrated randomized verification | NOT_RUN | Full seed matrix and FAI windows pending. |
| FastX/synthesis/STA/power | NOT_VERIFIED / NOT_RUN | No actual remote scheduler result. |

M2 completed in the October13 continuation; its quota messages are historical. The owner repaired the October15 API blocker and authorized retry. Session c4cabc42-6d6e-4e17-9262-ff68d7de6eaa delegated serial rtl-coder and testbench-dev; FCFS RTL was written/lint-clean, but HTTP429 weekly limit interrupted preparation before model/tests/runner. Reported reset2026-10-15 at15:00 Asia/Taipei. No func-verifier or FCFS simulation/primary regression executed. Codex independently reviewed source/lint, not functional acceptance. Partial RTL commit:99124df75bf28532760601414c62f4f376fc6b6c. No global routing change, verification waiver or Codex RTL fallback. Existing M2 runner's FCFS rejection expectation is stale and must be repaired by Claude before rerunning it. Continue M3 verification using docs/RESUME_CLAUDE.md; RR/FAI and PPA remain pending.

## Nine primary synthesis configurations

| Policy | N4 | N8 | N16 |
| --- | --- | --- | --- |
| FCFS | NOT_RUN | NOT_RUN | NOT_RUN |
| RR quantum10 | NOT_RUN | NOT_RUN | NOT_RUN |
| Main FAI W5,000,000;10/10 | NOT_RUN | NOT_RUN | NOT_RUN |

The prior registered-adder FastX result is user-provided environment evidence only. Current FIFO tests, initial hold lint and intentional negative tests do not create policy performance/PPA/coverage claims. Clock/load/uncertainty/I/O/wire-load/effort/reporting settings will be pilot-derived and frozen identically; no numerical target is invented now.
