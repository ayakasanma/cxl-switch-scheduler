# Project Status

Updated2026-10-16 (Asia/Taipei). Approved Spec v1.0: `1af80967bbc2fb83224f4725c4fb450889e69c62`; Project owner, Option A. Verified M1 source checkpoint: `d0f2989f20ead8e1866e94e67dfc0ca4d3a0acdb`. Verified M2 source checkpoint: `7febabbb67584c0d5df65e8e77394127abfd8422`. Existing repo/toolchain preserved.

## Current execution state

M3 COMPLETE/C1 CLOSED at07d12ca, independently accepted. Owner requested another native retry; CLI2.1.301/plugin0.14.6 session24a5679a-23ab-420d-925a-85573a8b1d61 delegated testbench-dev and authored RR abstract oracle/tests atd09db3330ff8d59f4a1735d905ac3243b9e0efca. Claude39 RR pytest and Codex93 total reference pytest PASS,0failure/error/skip. RR RTLe727eba unchanged/lint-clean; no RR cocotb/runner/primary regression. Native API then hit HTTP429 session limit, reported reset2026-10-16 at06:30 Asia/Taipei; no current safeguards/auth error or settings change. M4 PARTIAL_MODEL_UNIT, no functional acceptance; next complete cocotb/runner after account availability. FAI/PPA remain pending.

| Milestone | State | Observed evidence / remaining work |
| --- | --- | --- |
| M1 descriptor package/shared FIFO | COMPLETE_M1 | Strict TS_EN0/1 lint;20 Python +90 cocotb tests,5 seeds509..513; no failures/errors/skips. Claude full runs and independent Codex rerun agree. |
| M2 common hold/output controller | COMPLETE_M2 | Strict lint and full367-test M2 scope pass, including independent Codex execution. |
| Shared switch_top | FCFS_VERIFIED_RR_LINT | RR now elaborates alongside FCFS; common FIFO/hold unchanged, no extra stage/bypass. FAI unsupported; no RR simulation yet. |
| M3 FCFS/model | COMPLETE_M3 | Corrected source07d12ca, Codex PASS392 + original diagnostic PASS1;60 corrected primary runs/hash/accounting audited; C1 CLOSED. |
| M4 RR/model | PARTIAL_MODEL_UNIT | RTLe727eba lint-clean; oracled09db33 has39 RR model tests PASS,93 total reference pytest. Cocotb/runner/primary NOT_STARTED; current session-limit block. |
| Main FAI/model | NOT_STARTED | Frozen previous-class hysteresis; implementation awaits common/FCFS/RR review. |
| Algorithm-2/model | NOT_STARTED | Approved separate target-priority interpretation, not substituted into Main. |
| Integrated switch/random regression | FCFS_COMPLETE |60 FCFS runs x100000cycles accepted after C1 repair; other120 primary runs and FAI windows pending. |
| TB response/tag tracking | VERIFIED_FCFS | Measurement and drain-only accepts tracked separately, exactly-once epoch/tag completion checked. |
| Additional instrumentation/extensions | NOT_STARTED | Optional/deferred; no additional RTL authorized implicitly. |

## Verification and evaluation

| Check | State | Scope |
| --- | --- | --- |
| Shared FIFO lint/cocotb/model tests | PASS_M1 | Independent Codex full rerun: artifacts/implementation/M1/20261013T004258Z_375;110 tests,13 steps, zero failure/error/skip. |
| Common-control lint/cocotb/model tests | PASS_M2 | Codex full M2/20261013T063859Z_367:367 tests,0 failure/error/skip; twelve rejections separate. |
| Output hold/top/policy simulation | PASS_FCFS_M3 | Codex M3/20261015T175123Z_363 PASS392; prior boundary failure repaired and unchanged diagnostic PASS1. |
| Full180-run primary regression | INCOMPLETE |60 FCFS corrected runs accepted; RR/FAI120 runs NOT_RUN. |
| FAI stress/production windows | NOT_RUN | No FAI RTL/model. |
| Formal/CDC/SystemC/UVM | NOT_RUN | Optional/deferred; single clock needs no CDC baseline. |
| FastX access/preflight | NOT_VERIFIED | SSH/account/authentication/library paths not supplied. |
| Scheduler synthesis/STA/power/PPA | NOT_RUN | No project remote invocation or numerical result. |

First trial failures were verification-harness issues: redundant parameter overrides produced unused-package-parameter lint warnings; cocotb per-test derived seed was incorrectly compared to the global seed. Claude corrected these and full runs passed with zero warnings/no suppression. Expected negative/mutation checks are recorded separately; they do not indicate a failing final FIFO. The CLI600s wait ceiling interrupted the first authoring run, then supported invocation-local lifetime configuration repaired it. That earlier quota block was overcome by the user-requested continuation. The then-reported account reset was16:20 on2026-10-13; M2 completed before it. It is not a current reset estimate.

Architecture approval is complete. Implementation acceptance remains gated by actual tests and independent review. The full common-framework review before FAI is NOT_COMPLETE because M4 functional verification is unfinished; M3 is accepted. No unresolved correctness-critical Spec contradiction was discovered. The earlier missing-alias finding was erroneous: aliases already existed in d0f2989, and the review is corrected. Current Claude invocation succeeded after owner reauthentication; later FastX inputs remain prerequisites. C1 is closed and did not change Spec approval.

## Documentation and setup record

| Artifact | State |
| --- | --- |
| `specs/CXL_SPEC.md` | APPROVED v1.0 — Q1–Q3, Option A and common framework frozen; no completion claim. |
| `specs/DECISIONS.md` | Q1–Q3 and Option A resolved; source provenance retained. No active architecture decision remains from those questions. |
| `docs/SPEC_REVIEW.md` | Source reconciliation, limitations, document-level checks and recommended defaults; not an RTL test/report. |
| `docs/PROGRESS_TRACKER.md` | Created from local evidence/STATUS; prior file did not exist. M1 is now complete; remaining policy/integration work is separate. |
| `docs/phase-2-architecture/architecture.md` | Approved common framework/policy contract; no implementation claim. |
| `docs/STATUS.md` | Actual milestone/check record updated after Claude and Codex execution. |
| RTL Agent Team plugin | Installed and enabled, version 0.14.6; verified during environment preparation. |
| `/rtl-agent-team:rat-setup` | INITIAL_AUDIT_COMPLETED — invoked through Claude Code after reauthentication, pre-install verdict NOT READY. No ready marker/global deployment. The later authorized WSL installation is recorded separately below. |
| `/rtl-agent-team:rat-init-project` | SCAFFOLD_DEPLOYED — invoked through Claude Code; directories, local coding/verification rules, guides, filelist/Makefiles and wrappers deployed. Generic SV module intentionally omitted. One optional diagram-rule write was denied as sensitive; see `docs/SETUP.md`. |
| Repository, plugin, and tool setup | See environment setup documentation and the setup completion report for observed evidence and missing prerequisites. |
| WSL open-source toolchain | INSTALLED_AND_CHECKED — Verilator5.052, cocotb2.1.0, pytest9.1.1, Verible and required build/runtime tools; see `docs/WSL_SETUP.md`. |

The user reports that a standalone registered-adder synthesis/STA smoke test passed on FastX using the known Synopsys/SAED32 environment. That result is external environment evidence supplied by the user; it is not project verification, a local tool check, or a new run of the remote scripts.

## Infrastructure verification

The read-only environment audit ran on Windows and Ubuntu WSL. Remote orchestration passed nine local unit tests, Python syntax checks, and Bash syntax validation; Tcl checks used mocks rather than DC/PT. These are setup checks, not scheduler verification. No SSH, synthesis, or STA command was executed. Scheduler-policy checks remain NOT_RUN; shared FIFO checks are recorded separately above.

The authorized lightweight WSL profile now passed version/pip/venv/runtime checks, Verilator lint, Verible lint, and real Verilator/cocotb VPI compilation and execution. One generic temporary eight-bit wire testcase passed with six data patterns, seed509, and no skipped tests. The actual embedded Python3.12.3 used the dedicated venv. The fixture and build were removed automatically. These infrastructure results do not complete scheduler verification; full RAT SystemC/CDC/formal dependencies remain outside the selected profile.

## Next milestone

Complete M4 cocotb/runner/60-run primary verification using existing lint-clean RTL and unit-tested RR oracle. First update obsolete RR rejection entries to positive lint; only six FAI XREJECT remain. Keep C1 input hold and shared drain populations, Q10/Q1 and same intended hashes. Independently review common/FCFS/RR before FAI. Native retry executed model work; current account session limit blocks remaining work. No new architecture decision. FastX/PPA NOT_RUN.

Latest M1 recheck: artifacts/implementation/M1/20261013T062852Z_2130,127 tests PASS (same90 FIFO cocotb +37 shared model tests; original M1 had20 model tests). No FIFO RTL/test change or extra FIFO coverage is inferred from the increased Python count.

Current runner now implements M3/M3-primary, replaces obsolete FCFS rejections with positive lint, retains9 RR/FAI XREJECT and rejects incomplete primary scopes. Current M1 rerun144 =54 model +90 FIFO cocotb; M2 rerun384 =54 model +330 common cocotb. M3 raw372 =54 reference pytest +18 trace/response pytest +105 selector cocotb +195 top cocotb. These scopes are separate and repeated runs do not add distinct coverage. C1 diagnostic M3-review-boundary/20261015T101752Z_358 FAIL1 is an unresolved testbench failure, not a scheduler RTL mismatch. No waiver or acceptance despite that finding.

Latest C1 closure supersedes the historical FAIL1 note above: unchanged diagnostic M3-review-boundary/20261015T175123Z_362 PASS1; Codex M3 PASS392; corrected60-run matrix and all516 drain-only requests audited. Source07d12ca. No current blocker remains from old OAuth/quota reports.

Current post-M4 runner caveat: accepted M3 runs above refer to their recorded source. After RR support, M2/M3 rejection registries are stale; lint-only M3/20261015T181142Z_503 FAILs at obsolete RR rejection, not at FCFS positive lint. M4 runner still implemented=false. No current RR simulation or blanket full-regression PASS. Verible default style failures are recorded separately from strict Verilator PASS in M4-results.md.

Latest pure-reference check includes RR: artifacts/independent/m4/model-review/pytest.xml PASS93 =54prior +39RR. Runner still pins54 in some M3 entries and must be updated to include actual full refc scope, alongside stale RR rejection correction. No current M3 full rerun or RR RTL pass is inferred from these Python cases.
