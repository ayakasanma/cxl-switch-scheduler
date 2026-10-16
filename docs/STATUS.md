# CXL Scheduler status

Updated 2026-10-16 (Asia/Taipei). Approved Spec v1.0 remains frozen at `1af80967bbc2fb83224f4725c4fb450889e69c62`. Specification approval is unchanged.

## Current execution state

**M4 COMPLETE; common/FCFS/RR independent review ACCEPTED.** RR verification source: `75270b8808946e880ca039a2fa06b629dff32cd8`. Existing RR RTL `e727eba` and abstract oracle `d09db33` are unchanged. This continuation added RR cocotb and the runner, ran the full 60-case RR primary matrix, and independently reviewed the shared framework. No new correctness-critical contradiction or owner architecture decision remains.

Actual Claude Code 2.1.301 / RTL Agent Team 0.14.6 session `2822abc6-fe5c-4052-9a4c-cf37e0cd5fd1` completed exit 0. The root, orchestrator, testbench-dev and func-verifier response models are all `claude-opus-5-5`; high effort was explicitly configured. The existing proxy required its full namespaced model route. Two preceding mismatched-model calls were stopped before tracked edits; no global setting or service route was changed. The old API/OAuth/quota blockers are historical, not current.

| Milestone | State | Actual evidence |
| --- | --- | --- |
| M1 descriptor/FIFO | COMPLETE | Current regression 183 tests = 93 reference pytest + 90 FIFO cocotb. |
| M2 shared output/hold | COMPLETE | Current regression 423 = 93 reference pytest + 330 cocotb. |
| M3 FCFS | COMPLETE; C1 CLOSED | Current regression 431 = 93 reference + 23 utilities + 105 selector + 210 top cocotb; 60 FCFS primary runs reconfirmed. |
| M4 RR quantum 10 | COMPLETE | Claude and independent Codex full M4 each PASS311 = 93 reference + 23 utilities + 195 cocotb. |
| RR quantum 1 | VERIFIED_SUPPLEMENT | Claude and independent Codex each PASS195; separate from primary nine configurations. |
| RR primary | COMPLETE_60 | N4/8/16 x seeds509..528 x100000 measured cycles: 60 PASS, 6 million cycles, all60 hashes match the tracked FCFS record. |
| Shared switch_top/common architecture review | ACCEPTED_M1_M4 | Same descriptor/FIFO/output-hold/timing; RR omits timestamp storage/counter/oldest selector, FCFS positive controls retain them. |
| Main FAI / Algorithm-2 | NOT_STARTED | Frozen definitions retained; next development milestone is Main FAI. |
| Primary functional matrix | PARTIAL_120_OF_180 | 60 FCFS + 60 RR complete; 60 Main FAI runs and production/stress windows NOT_RUN. Repeated regressions do not add unique configurations. |
| FastX / scheduler PPA | NOT_VERIFIED / NOT_RUN | No scheduler synthesis, STA, power or remote invocation result. |

All final scopes above have zero failures, errors or skips. Strict Verilator diagnostics remain fatal with no simulation relaxations. The six expected FAI elaboration rejections are separate negative checks, not simulation passes. Increased pytest counts do not imply new FIFO/FCFS RTL coverage.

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

Next planned development: Main FAI on the reviewed shared framework, independent oracle and W64/W256 boundary tests, then production W5,000,000 tests over three windows per N. This continuation stops after RR/common review. No fresh specification approval is needed for the frozen decisions. Algorithm-2 remains separate; supplementary comparisons follow primary nine completion.

All nine synthesis configurations remain NOT_RUN. FastX still needs verified host/account/authentication/work path and the existing SAED32 .db path. Use DC/PT W-2024.09 and SAED32 RVT; never copy proprietary assets. Freeze the shared pilot-derived constraints/methodology before the nine-run PPA sweep. The prior registered-adder smoke result is user-provided environment evidence only.

## Preserved setup/history

One existing repository, branch main; no recreation or new toolchain install. WSL Verilator5.052, cocotb2.1.0, Python3.12.3, pytest9.1.1 and Verible are preserved. See `docs/WSL_SETUP.md`, `docs/ENVIRONMENT.md`, `docs/SETUP.md` and `docs/FASTX.md`. Initial rat-setup/init audit limitations remain historical records, including the optional diagram-rule write. Full execution history and earlier accepted M1/M2/M3/C1 results are retained in `docs/IMPLEMENTATION_RESULTS.md`, phase reports and Git history.
