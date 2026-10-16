# CXL Scheduler status

Updated 2026-10-17 (Asia/Taipei). Approved Spec v1.0 remains frozen at `1af80967bbc2fb83224f4725c4fb450889e69c62`. Specification approval is unchanged.

## Current M5 checkpoint 2026-10-17 (Asia/Taipei)

**M5 PARTIAL_UNIT_VERIFIED_LONG_REGRESSIONS_PENDING**, source `db96961935060fe4ccac686fc9c0fe1b277e38f0`. Native Claude Code 2.1.301 / RTL Agent Team 0.14.6 actually invoked `/rtl-agent-team:rtl-p5s-func-verify M5-verify-resume`, session `1b78e4d1-9fc8-4c5d-a586-7d28154d2dca`. Root, p5s-func-verify-orchestrator and serial testbench-dev all returned `claude-opus-5-5`; high effort was explicitly configured. The TB/runner are now implemented and the M5 unit scope passed; the complete M5 integration gate is not accepted yet.

Claude final M5 `20261016T193753Z_5024` and independent Codex final M5 `20261016T194435Z_363` each PASS **775 tests = 196 reference + 39 TB-helper pytest + 540 cocotb** (18 cases x N4/8/16 x W64/256 x seeds509..513), zero failures/errors/skips. Each also passed27 strict lint configurations and9 structural probes, plus3 Algorithm-2 expected rejections (not simulation tests). Codex parsed raw JUnit and confirmed source hashes stable during its final run. All RTL, models and frozen Spec are unchanged in this continuation.

Registered but NOT_RUN: full M5-stress30 (W64 400k/W256 800k cycles), M5-primary60 (100k cycles, exact tracked FCFS/RR intended hashes), M5-production3 (each20million real non-reset cycles =4 windows), current full M1-M4/q1 regression and final func-verifier. Smoke runs are labelled INFRA_SMOKE_PASS and never full-scope acceptance. N16 production-harness smoke300k/2million cycles passed with0windows; the2million run observed2856.3cycles/s and49184KiB peak RSS. Offline model-only stress planning reached16/16 transitions in30cases; it is not RTL stress evidence.

The testbench-dev then returned actual HTTP429/session limit, reporting **2026-10-17 08:00 Asia/Taipei** reset (CLI estimate). Codex stopped only this matching task CLI after the error; wrapper4294967295 (Windows -1), not natural success. No final verifier launched and no full long run remains active. No repeated quota probe, authentication/settings/service change, substitute RTL author or new architecture decision. Source/logs/native transcripts/full patch/hashes: `.setup-logs/implementation/resume-20261017/m5-verify-resume/checkpoint/`. Next task is native final-verifier long regressions after availability; see docs/RESUME_CLAUDE.md and docs/phase-5-verification/M5-results.md.

Primary functional matrix remains120/180 (60FCFS+60RR); FAI60 and all nine PPA results remain NOT_RUN. Prior M1-M4 acceptance remains for its recorded source. Algorithm-2 stays separate.

## Accepted M4 execution baseline (before M5)

**M4 COMPLETE; common/FCFS/RR independent review ACCEPTED.** RR verification source: `75270b8808946e880ca039a2fa06b629dff32cd8`. Existing RR RTL `e727eba` and abstract oracle `d09db33` are unchanged. This continuation added RR cocotb and the runner, ran the full 60-case RR primary matrix, and independently reviewed the shared framework. No new correctness-critical contradiction or owner architecture decision remains.

Actual Claude Code 2.1.301 / RTL Agent Team 0.14.6 session `2822abc6-fe5c-4052-9a4c-cf37e0cd5fd1` completed exit 0. The root, orchestrator, testbench-dev and func-verifier response models are all `claude-opus-5-5`; high effort was explicitly configured. The existing proxy required its full namespaced model route. Two preceding mismatched-model calls were stopped before tracked edits; no global setting or service route was changed. Earlier API/OAuth/quota blockers did not occur in that successful M4 session; the later M5 quota interruption is recorded above.

| Milestone | State | Actual evidence |
| --- | --- | --- |
| M1 descriptor/FIFO | COMPLETE | Recorded M4-baseline regression 183 tests = 93 reference pytest + 90 FIFO cocotb. |
| M2 shared output/hold | COMPLETE | Recorded M4-baseline regression 423 = 93 reference pytest + 330 cocotb. |
| M3 FCFS | COMPLETE; C1 CLOSED | Recorded M4-baseline regression 431 = 93 reference + 23 utilities + 105 selector + 210 top cocotb; 60 FCFS primary runs reconfirmed. |
| M4 RR quantum 10 | COMPLETE | Claude and independent Codex full M4 each PASS311 = 93 reference + 23 utilities + 195 cocotb. |
| RR quantum 1 | VERIFIED_SUPPLEMENT | Claude and independent Codex each PASS195; separate from primary nine configurations. |
| RR primary | COMPLETE_60 | N4/8/16 x seeds509..528 x100000 measured cycles: 60 PASS, 6 million cycles, all60 hashes match the tracked FCFS record. |
| Shared switch_top/common architecture review | ACCEPTED_M1_M4 | Same descriptor/FIFO/output-hold/timing; RR omits timestamp storage/counter/oldest selector, FCFS positive controls retain them. |
| Main FAI | PARTIAL_UNIT_VERIFIED_LONG_REGRESSIONS_PENDING | Source db96961; Claude and Codex M5 each775PASS; full stress/primary/production/final verifier pending quota. |
| Algorithm-2 | NOT_STARTED | Separate later supplement. |
| Primary functional matrix | PARTIAL_120_OF_180 | 60 FCFS + 60 RR complete; 60 Main FAI runs and production/stress windows NOT_RUN. Repeated regressions do not add unique configurations. |
| FastX / scheduler PPA | NOT_VERIFIED / NOT_RUN | No scheduler synthesis, STA, power or remote invocation result. |

The accepted M4-baseline final scopes above have zero failures, errors or skips; they do not claim current M5 acceptance. Strict Verilator diagnostics remain fatal with no simulation relaxations. The six expected FAI elaboration rejections are separate negative checks, not simulation passes. Increased pytest counts do not imply new FIFO/FCFS RTL coverage.

## Independent evidence and review

- Codex M4: `artifacts/implementation/M4/20261016T014545Z_7139` PASS311.
- Codex M4-q1: `artifacts/implementation/M4-q1/20261016T014656Z_8457` PASS195.
- Claude RR primary: `artifacts/implementation/M4-primary/20261016T013811Z_371` PASS60.
- Claude current FCFS primary: `artifacts/implementation/M3-primary/20261016T014224Z_3877` PASS60; all60 metrics equal accepted C1 run `20261015T175309Z_4038`, excluding wall time.
- Current M1/M2/M3 regressions: `20261016T012805Z_2386` / `20261016T012826Z_2985` / `20261016T012919Z_4752`.
- Codex parsed raw JUnit counts/seeds, strict logs, structural checks and each primary metrics JSON. All60 RR hashes and complete trace objects match FCFS; all per-source service vectors differ. Measured/drain conservation holds; all516 drain-only accepted requests complete separately.
- Detailed results: `docs/phase-5-verification/M4-results.md`; native review: `reviews/phase-5-verify/M4-functional-verification.md`; independent acceptance: `reviews/phase-4-rtl/codex-common-review.md`.
- Ignored evidence: `.setup-logs/implementation/resume-20261016/m4-verify-opus-high-2/`, including prompt/settings/stream/native transcripts/full patch/source hashes and `codex-review/audit.json`.

Earlier authoring failures were test expectations: polling state before a circular skip, Q1 expiry taking precedence over the equivalent emptied-turn label, and a random stimulus bin absent under saturation. Corrections retained literal directed requirements and all cycle-level assertions. A deliberately incomplete seed509 primary smoke failed the full-matrix gate as intended. The Codex launch wrapper first failed Bash parsing due to CRLF and was fixed before any test ran. Original failures/logs remain preserved. No RTL bug, waiver or skipped requirement was inferred.

## Remaining limits and next milestone

Some primary stimulus bins describe the whole run including drain; measurement metrics remain separate. Saturated finite-run traffic and outstanding/backlog labels are retained; no steady-state fairness or throughput conclusion is claimed. RR mutation testing and numerical coverage have not run. Formal/CDC/SystemC/UVM remain deferred under this single-clock project's approved scope; none is claimed PASS. M3-primary's hash comparison was independently audited; its gate is not yet pinned to the tracked TSV as M4-primary is.

Next: preserve the verified M5 unit/TB/runner checkpoint and invoke native final func-verifier after account availability for full stress, primary60, production W5,000,000 over four real windows per N, and applicable common/FCFS/RR regressions. Do not regenerate completed RTL/model/TB. Current HTTP429 interruption (reported08:00 reset) is the blocker. No fresh specification approval is needed for the frozen decisions. Algorithm-2 remains separate; supplementary comparisons follow primary nine completion.

All nine synthesis configurations remain NOT_RUN. FastX still needs verified host/account/authentication/work path and the existing SAED32 .db path. Use DC/PT W-2024.09 and SAED32 RVT; never copy proprietary assets. Freeze the shared pilot-derived constraints/methodology before the nine-run PPA sweep. The prior registered-adder smoke result is user-provided environment evidence only.

## Preserved setup/history

One existing repository, branch main; no recreation or new toolchain install. WSL Verilator5.052, cocotb2.1.0, Python3.12.3, pytest9.1.1 and Verible are preserved. See `docs/WSL_SETUP.md`, `docs/ENVIRONMENT.md`, `docs/SETUP.md` and `docs/FASTX.md`. Initial rat-setup/init audit limitations remain historical records, including the optional diagram-rule write. Full execution history and earlier accepted M1/M2/M3/C1 results are retained in `docs/IMPLEMENTATION_RESULTS.md`, phase reports and Git history.
