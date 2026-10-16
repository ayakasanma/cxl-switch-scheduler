# CXL Project progress tracker

Updated 2026-10-16 (Asia/Taipei). Local evidence only; no recovered web document or fabricated milestone.

## Continuity

Existing repository `C:\Users\jay92\Documents\Coding Space\CXL\cxl-scheduler`, branch main. Scaffold `e001b77`, WSL setup `d1c9d02`, RC1 `a518e1e`, frozen approved Spec v1.0 `1af80967bbc2fb83224f4725c4fb450889e69c62` are preserved. M1 `d0f2989`, M2 `7febabbb`, accepted FCFS/C1 `07d12ca`/`6bbc4bf`, RR RTL `e727eba`, RR oracle `d09db33`, and verified RR cocotb/runner `75270b8808946e880ca039a2fa06b629dff32cd8` remain in history.

Baseline full105, N4/8/16, D16, M1 output, TB responses, FCFS/RR10/Main FAI nine synthesis configurations. Q1-Q3/Option A approved; Algorithm-2 stays a separate supplement. No new architecture decision was opened.

## Current M5 checkpoint 2026-10-16 (Asia/Taipei)

**M5 PARTIAL_RTL_MODEL_TB_DRAFT**, source `91bf36f84bff7ad5251a8414509191c3f39f26ab`. Main FAI RTL and abstract Python oracle exist; the cocotb harness and18-case test module are drafts, and the runner M5 entry is unfinished. This is not hardware functional acceptance. Actual native Opus5.5/high workflow session `f9056d2a-3e38-41e7-814f-31cb921d35c3` was interrupted by a testbench-dev HTTP429/session-limit error reporting **2026-10-16 19:20 Asia/Taipei** reset (CLI estimate). Codex stopped only this CLI after that error to avoid quota retries; wrapper exit -1, not a natural successful completion. No auth/settings/service change or substitute author.

Observed: Codex27 strict Verilator configurations PASS with zero diagnostics; Claude103 new Main model pytest PASS and196 full reference pytest PASS; independent Codex196 PASS,0failure/error/skip. All six changed Python files parse, and runner --list exits0, but neither check is RTL simulation. FAI cocotb/stress/primary60/production-three-windows/final func-verifier are NOT_RUN. No architecture contradiction was found in the bounded static/model review; full M5 integration remains pending.

Only policy/top/filelist logic, Main model/exports, focused derivation, new TB drafts and partial runner changed. Common FIFO/hold/FCFS-selector/RR/package and frozen specification are unchanged. Prior M1-M4 acceptance refers to its recorded source; no post-M5 full common/FCFS/RR regression is claimed. Current primary functional matrix remains120/180 (FAI60 pending), all nine synthesis results NOT_RUN. Detailed checkpoint: docs/phase-5-verification/M5-results.md and reviews/phase-4-rtl/codex-fai-main-review.md. Logs/transcripts/full diff/hashes: `.setup-logs/implementation/resume-20261016/m5-fai-main/checkpoint/`.

## Actual progress (accepted source evidence unless noted)

| Item | State | Evidence |
| --- | --- | --- |
| Spec approval / repository / WSL | PRESERVED_READY | Existing v1.0 and toolchain, no recreation/reinstall. |
| Native Claude workflow | M4_COMPLETE_M5_QUOTA | CLI2.1.301, plugin0.14.6, actual root/orchestrator/testbench-dev/func-verifier Opus5.5; high effort explicitly set; serial one writer. Session2822abc6-fe5c-4052-9a4c-cf37e0cd5fd1 exit0. |
| M1 descriptor/FIFO | COMPLETE | Current PASS183, same90 FIFO cocotb cases plus93 reference pytest. |
| M2 common hold/output | COMPLETE | Current PASS423, same330 common cocotb plus93 reference pytest. |
| M3 FCFS/model; C1 | COMPLETE / CLOSED | Current PASS431;60 FCFS primary reruns match accepted C1 metrics/hashes exactly except wall time. |
| M4 RR/model | COMPLETE | Claude311 and Codex311 tests PASS; Q1 supplement Claude195 and Codex195 PASS; full105 integrity/order/conservation/hold/quota checked. |
| RR primary | COMPLETE_60 | N4/8/16 x20seeds x100000cycles,60PASS,6million cycles,60trace hashes match;516 drain-only requests accounted separately. |
| Common/FCFS/RR review | ACCEPTED | Same shared FIFO/output/timing; no unused RR timestamps; FCFS metadata positive controls; no correctness-critical conflict. |
| Primary functional matrix | PARTIAL_120_OF_180 |60FCFS +60RR complete,60Main FAI and FAI stress/production NOT_RUN. |
| Main FAI | PARTIAL_RTL_MODEL_TB_DRAFT | Source91bf36f; independent lint27 and reference pytest196 PASS; TB/runner unfinished, all FAI simulation NOT_RUN. |
| Algorithm-2 | NOT_STARTED | Separate supplement after primary nine. |
| FastX / synthesis / STA / power | NOT_VERIFIED / NOT_RUN | No scheduler remote result or PPA measurement. |

Accepted M4 final scopes have zero failure/error/skip; expected FAI rejections count as no tests. Unit/reference tests repeat across scopes and must not be summed as distinct coverage. Detailed run IDs/counts and preserved authoring failures are in STATUS.md, M4-results.md and the independent common review. The successful M4 session superseded earlier M4 no-model, OAuth, quota and safeguard checkpoints. The later M5 quota interruption remains current as recorded above.

## Nine primary synthesis configurations

| Policy | N4 | N8 | N16 |
| --- | --- | --- | --- |
| FCFS | NOT_RUN | NOT_RUN | NOT_RUN |
| RR quantum10 | NOT_RUN | NOT_RUN | NOT_RUN |
| Main FAI W5,000,000;10/10 | NOT_RUN | NOT_RUN | NOT_RUN |

The user-provided FastX registered-adder smoke is environment evidence, not a scheduler result. Common constraints/library/corner/effort/reporting must be frozen identically before measurement. No area, delay or power number is invented.

## Next milestone and limits

Finish the existing Main FAI TB/runner after the reported19:20 quota reset/account availability, then W64/W256 stress, primary60 and real production three-window tests per N. RTL/model/drafts are preserved at91bf36f, not functionally accepted. No extra architecture approval is required for the frozen decisions. Still pending: remaining FAI60 primary runs, Algorithm-2 supplement, remote access and PPA. Formal/mutation/numerical coverage are not claimed. Some stimulus bins include drain; measurement-only populations are explicitly recorded. Full history remains in IMPLEMENTATION_RESULTS.md, earlier phase reports and Git.
