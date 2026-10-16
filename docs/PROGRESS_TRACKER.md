# CXL Project progress tracker

Updated 2026-10-17 (Asia/Taipei). Local evidence only; no recovered web document or fabricated milestone.

## Continuity

Existing repository `C:\Users\jay92\Documents\Coding Space\CXL\cxl-scheduler`, branch main. Scaffold `e001b77`, WSL setup `d1c9d02`, RC1 `a518e1e`, frozen approved Spec v1.0 `1af80967bbc2fb83224f4725c4fb450889e69c62` are preserved. M1 `d0f2989`, M2 `7febabbb`, accepted FCFS/C1 `07d12ca`/`6bbc4bf`, RR RTL `e727eba`, RR oracle `d09db33`, and verified RR cocotb/runner `75270b8808946e880ca039a2fa06b629dff32cd8` remain in history.

Baseline full105, N4/8/16, D16, M1 output, TB responses, FCFS/RR10/Main FAI nine synthesis configurations. Q1-Q3/Option A approved; Algorithm-2 stays a separate supplement. No new architecture decision was opened.

## Current M5 checkpoint 2026-10-17 (Asia/Taipei)

**M5 PARTIAL_UNIT_VERIFIED_LONG_REGRESSIONS_PENDING**, source `db96961935060fe4ccac686fc9c0fe1b277e38f0`. Native Claude Code 2.1.301 / RTL Agent Team 0.14.6 actually invoked `/rtl-agent-team:rtl-p5s-func-verify M5-verify-resume`, session `1b78e4d1-9fc8-4c5d-a586-7d28154d2dca`. Root, p5s-func-verify-orchestrator and serial testbench-dev all returned `claude-opus-5-5`; high effort was explicitly configured. The TB/runner are now implemented and the M5 unit scope passed; the complete M5 integration gate is not accepted yet.

Claude final M5 `20261016T193753Z_5024` and independent Codex final M5 `20261016T194435Z_363` each PASS **775 tests = 196 reference + 39 TB-helper pytest + 540 cocotb** (18 cases x N4/8/16 x W64/256 x seeds509..513), zero failures/errors/skips. Each also passed27 strict lint configurations and9 structural probes, plus3 Algorithm-2 expected rejections (not simulation tests). Codex parsed raw JUnit and confirmed source hashes stable during its final run. All RTL, models and frozen Spec are unchanged in this continuation.

Registered but NOT_RUN: full M5-stress30 (W64 400k/W256 800k cycles), M5-primary60 (100k cycles, exact tracked FCFS/RR intended hashes), M5-production3 (each20million real non-reset cycles =4 windows), current full M1-M4/q1 regression and final func-verifier. Smoke runs are labelled INFRA_SMOKE_PASS and never full-scope acceptance. N16 production-harness smoke300k/2million cycles passed with0windows; the2million run observed2856.3cycles/s and49184KiB peak RSS. Offline model-only stress planning reached16/16 transitions in30cases; it is not RTL stress evidence.

The testbench-dev then returned actual HTTP429/session limit, reporting **2026-10-17 08:00 Asia/Taipei** reset (CLI estimate). Codex stopped only this matching task CLI after the error; wrapper4294967295 (Windows -1), not natural success. No final verifier launched and no full long run remains active. No repeated quota probe, authentication/settings/service change, substitute RTL author or new architecture decision. Source/logs/native transcripts/full patch/hashes: `.setup-logs/implementation/resume-20261017/m5-verify-resume/checkpoint/`. Next task is native final-verifier long regressions after availability; see docs/RESUME_CLAUDE.md and docs/phase-5-verification/M5-results.md.

Primary functional matrix remains120/180 (60FCFS+60RR); FAI60 and all nine PPA results remain NOT_RUN. Prior M1-M4 acceptance remains for its recorded source. Algorithm-2 stays separate.

## Actual progress (accepted source evidence unless noted)

| Item | State | Evidence |
| --- | --- | --- |
| Spec approval / repository / WSL | PRESERVED_READY | Existing v1.0 and toolchain, no recreation/reinstall. |
| Native Claude workflow | M4_COMPLETE_M5_UNIT_QUOTA | Current M5 root/orchestrator/testbench-dev actual Opus5.5/high; quota after unit success, final verifier NOT_RUN. Prior successful M4 session remains recorded. |
| M1 descriptor/FIFO | COMPLETE | Recorded M4-baseline PASS183, same90 FIFO cocotb cases plus93 reference pytest. |
| M2 common hold/output | COMPLETE | Recorded M4-baseline PASS423, same330 common cocotb plus93 reference pytest. |
| M3 FCFS/model; C1 | COMPLETE / CLOSED | Recorded M4-baseline PASS431;60 FCFS primary reruns match accepted C1 metrics/hashes exactly except wall time. |
| M4 RR/model | COMPLETE | Claude311 and Codex311 tests PASS; Q1 supplement Claude195 and Codex195 PASS; full105 integrity/order/conservation/hold/quota checked. |
| RR primary | COMPLETE_60 | N4/8/16 x20seeds x100000cycles,60PASS,6million cycles,60trace hashes match;516 drain-only requests accounted separately. |
| Common/FCFS/RR review | ACCEPTED | Same shared FIFO/output/timing; no unused RR timestamps; FCFS metadata positive controls; no correctness-critical conflict. |
| Primary functional matrix | PARTIAL_120_OF_180 |60FCFS +60RR complete,60Main FAI and FAI stress/production NOT_RUN. |
| Main FAI | PARTIAL_UNIT_VERIFIED_LONG_REGRESSIONS_PENDING | Source db96961; native and independent775PASS, strict lint/probes; full stress/primary/production pending. |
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

Preserve verified Main unit/TB/runner source db96961. After account availability (reported2026-10-17 08:00 reset), native final func-verifier runs W64/W256 full stress30, primary60, four real production windows per N, and applicable common/FCFS/RR regressions. Complete M5 acceptance remains pending. No extra architecture approval is required for the frozen decisions. Still pending: remaining FAI60 primary runs, Algorithm-2 supplement, remote access and PPA. Formal/mutation/numerical coverage are not claimed. Some stimulus bins include drain; measurement-only populations are explicitly recorded. Full history remains in IMPLEMENTATION_RESULTS.md, earlier phase reports and Git.
