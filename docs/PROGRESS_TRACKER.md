# CXL Project progress tracker

Updated 2026-10-16 (Asia/Taipei). Local evidence only; no recovered web document or fabricated milestone.

## Continuity

Existing repository `C:\Users\jay92\Documents\Coding Space\CXL\cxl-scheduler`, branch main. Scaffold `e001b77`, WSL setup `d1c9d02`, RC1 `a518e1e`, frozen approved Spec v1.0 `1af80967bbc2fb83224f4725c4fb450889e69c62` are preserved. M1 `d0f2989`, M2 `7febabbb`, accepted FCFS/C1 `07d12ca`/`6bbc4bf`, RR RTL `e727eba`, RR oracle `d09db33`, and verified RR cocotb/runner `75270b8808946e880ca039a2fa06b629dff32cd8` remain in history.

Baseline full105, N4/8/16, D16, M1 output, TB responses, FCFS/RR10/Main FAI nine synthesis configurations. Q1-Q3/Option A approved; Algorithm-2 stays a separate supplement. No new architecture decision was opened.

## Actual progress

| Item | State | Evidence |
| --- | --- | --- |
| Spec approval / repository / WSL | PRESERVED_READY | Existing v1.0 and toolchain, no recreation/reinstall. |
| Native Claude workflow | COMPLETED_M4 | CLI2.1.301, plugin0.14.6, actual root/orchestrator/testbench-dev/func-verifier Opus5.5; high effort explicitly set; serial one writer. Session2822abc6-fe5c-4052-9a4c-cf37e0cd5fd1 exit0. |
| M1 descriptor/FIFO | COMPLETE | Current PASS183, same90 FIFO cocotb cases plus93 reference pytest. |
| M2 common hold/output | COMPLETE | Current PASS423, same330 common cocotb plus93 reference pytest. |
| M3 FCFS/model; C1 | COMPLETE / CLOSED | Current PASS431;60 FCFS primary reruns match accepted C1 metrics/hashes exactly except wall time. |
| M4 RR/model | COMPLETE | Claude311 and Codex311 tests PASS; Q1 supplement Claude195 and Codex195 PASS; full105 integrity/order/conservation/hold/quota checked. |
| RR primary | COMPLETE_60 | N4/8/16 x20seeds x100000cycles,60PASS,6million cycles,60trace hashes match;516 drain-only requests accounted separately. |
| Common/FCFS/RR review | ACCEPTED | Same shared FIFO/output/timing; no unused RR timestamps; FCFS metadata positive controls; no correctness-critical conflict. |
| Primary functional matrix | PARTIAL_120_OF_180 |60FCFS +60RR complete,60Main FAI and FAI stress/production NOT_RUN. |
| Main FAI / Algorithm-2 | NOT_STARTED | Next Main FAI; Algorithm-2 comparison after primary nine. |
| FastX / synthesis / STA / power | NOT_VERIFIED / NOT_RUN | No scheduler remote result or PPA measurement. |

Final scopes have zero failure/error/skip; expected FAI rejections count as no tests. Unit/reference tests repeat across scopes and must not be summed as distinct coverage. Detailed run IDs/counts and preserved authoring failures are in STATUS.md, M4-results.md and the independent common review. This current record supersedes old no-model, OAuth, quota and safeguard checkpoints; no such blocker occurred in the successful M4 session.

## Nine primary synthesis configurations

| Policy | N4 | N8 | N16 |
| --- | --- | --- | --- |
| FCFS | NOT_RUN | NOT_RUN | NOT_RUN |
| RR quantum10 | NOT_RUN | NOT_RUN | NOT_RUN |
| Main FAI W5,000,000;10/10 | NOT_RUN | NOT_RUN | NOT_RUN |

The user-provided FastX registered-adder smoke is environment evidence, not a scheduler result. Common constraints/library/corner/effort/reporting must be frozen identically before measurement. No area, delay or power number is invented.

## Next milestone and limits

Main FAI scheduler/reference model on the accepted shared framework, W64/W256 functional boundaries then production three-window tests; not started by this bounded RR continuation. No extra architecture approval is required for the frozen decisions. Still pending: remaining FAI60 primary runs, Algorithm-2 supplement, remote access and PPA. Formal/mutation/numerical coverage are not claimed. Some stimulus bins include drain; measurement-only populations are explicitly recorded. Full history remains in IMPLEMENTATION_RESULTS.md, earlier phase reports and Git.
