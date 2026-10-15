# Project Status

Updated2026-10-16 (Asia/Taipei). Approved Spec v1.0: `1af80967bbc2fb83224f4725c4fb450889e69c62`; Project owner, Option A. Verified M1 source checkpoint: `d0f2989f20ead8e1866e94e67dfc0ca4d3a0acdb`. Verified M2 source checkpoint: `7febabbb67584c0d5df65e8e77394127abfd8422`. Existing repo/toolchain preserved.

## Current execution state

Current execution blocker2026-10-16: actual native C1 workflow invocation failed before agent spawn with expired/unrefreshable OAuth; auth status loggedIn=false. Human `claude auth login --claudeai` is required. Existing CLI/plugin/WSL preflight passed, source/spec unchanged, no C1 repair or new hardware test. Source started clean at ffafe00. Logs: .setup-logs/implementation/resume-20261016/c1-repair-1/. No routing/settings/credential change, waiver or Codex RTL fallback. M3 remains REVIEW_CHANGES_REQUIRED for C1; the quota message in the prior completed-work record below is historical.

Claude RTL Agent Team remains the implementer/verifier; Codex independently reviews. Current testbench/runner source:7a81dc0182aef4df59ca5449688c38b45828e893. Native session1674e596-4f46-44d3-a0d6-24b6426e67b4 completed real M3 PASS372, primary60-run FCFS matrix and M1/M2 rechecks, with actual func-verifier rerun/audit, then stopped on HTTP429 session limit (reported2026-10-15 at21:40 Asia/Taipei). Codex independently audited raw evidence and reproduced C1: offered blocked input is withdrawn when run_trace enters drain. M3 is REVIEW_CHANGES_REQUIRED, not complete; existing passes are provisional until handshake repair/rerun. No RTL/spec/global setting change, verification waiver or Codex RTL fallback. RR/FAI/PPA remain pending. See RESUME_CLAUDE.md and reviews/phase-4-rtl/codex-fcfs-review.md.

| Milestone | State | Observed evidence / remaining work |
| --- | --- | --- |
| M1 descriptor package/shared FIFO | COMPLETE_M1 | Strict TS_EN0/1 lint;20 Python +90 cocotb tests,5 seeds509..513; no failures/errors/skips. Claude full runs and independent Codex rerun agree. |
| M2 common hold/output controller | COMPLETE_M2 | Strict lint and full367-test M2 scope pass, including independent Codex execution. |
| Shared switch_top | FCFS_SIMULATED_REVIEW_OPEN | Actual N4/8/16 FCFS simulation/scoreboard passes exist; C1 testbench input-hold finding open. RR/FAI unsupported. |
| M3 FCFS/model | REVIEW_CHANGES_REQUIRED | RTL/model, selector/top cocotb, strict runner and60-run evidence present. Codex C1 boundary diagnostic FAIL; Claude repair and reruns required before acceptance. |
| M4 RR/model | NOT_STARTED | No scheduler or independent RR model. |
| Main FAI/model | NOT_STARTED | Frozen previous-class hysteresis; implementation awaits common/FCFS/RR review. |
| Algorithm-2/model | NOT_STARTED | Approved separate target-priority interpretation, not substituted into Main. |
| Integrated switch/random regression | FCFS_PROVISIONAL |60 FCFS runs completed; C1 repair/rerun required. Other120 primary runs and FAI stress/production windows pending. |
| TB response/tag tracking | IMPLEMENTED_FCFS_REVIEW_OPEN | TB-only epoch/tag issue/response checks run; C1 drain-only acceptance populations need repair. |
| Additional instrumentation/extensions | NOT_STARTED | Optional/deferred; no additional RTL authorized implicitly. |

## Verification and evaluation

| Check | State | Scope |
| --- | --- | --- |
| Shared FIFO lint/cocotb/model tests | PASS_M1 | Independent Codex full rerun: artifacts/implementation/M1/20261013T004258Z_375;110 tests,13 steps, zero failure/error/skip. |
| Common-control lint/cocotb/model tests | PASS_M2 | Codex full M2/20261013T063859Z_367:367 tests,0 failure/error/skip; twelve rejections separate. |
| Output hold/top/policy simulation | FCFS_RAW_PASS_REVIEW_OPEN | M3/20261015T101013Z_277 PASS372; Codex C1 independently reproduced, no final M3 signoff. |
| Full180-run primary regression | INCOMPLETE |60 FCFS runs x100000cycles passed raw checks; C1 repair/rerun required. RR/FAI120 runs NOT_RUN. |
| FAI stress/production windows | NOT_RUN | No FAI RTL/model. |
| Formal/CDC/SystemC/UVM | NOT_RUN | Optional/deferred; single clock needs no CDC baseline. |
| FastX access/preflight | NOT_VERIFIED | SSH/account/authentication/library paths not supplied. |
| Scheduler synthesis/STA/power/PPA | NOT_RUN | No project remote invocation or numerical result. |

First trial failures were verification-harness issues: redundant parameter overrides produced unused-package-parameter lint warnings; cocotb per-test derived seed was incorrectly compared to the global seed. Claude corrected these and full runs passed with zero warnings/no suppression. Expected negative/mutation checks are recorded separately; they do not indicate a failing final FIFO. The CLI600s wait ceiling interrupted the first authoring run, then supported invocation-local lifetime configuration repaired it. That earlier quota block was overcome by the user-requested continuation. The then-reported account reset was16:20 on2026-10-13; M2 completed before it. It is not a current reset estimate.

Architecture approval is complete. Implementation acceptance remains gated by actual tests and independent review. The full common-framework review before FAI is NOT_COMPLETE because M3-M4 are unfinished. No unresolved correctness-critical Spec contradiction was discovered. The earlier missing-alias finding was erroneous: aliases already existed in d0f2989, and the review is corrected. Claude reauthentication/account availability and later FastX inputs are execution prerequisites. C1 is an implementation/testbench repair; it does not reopen Spec approval.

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

After human reauthentication and account availability, have Claude repair C1 producer hold at measurement/drain boundary, add unconditional input-hold checks and directed boundary regression, separate drain-only accepts from measured populations, and rerun M3/full60 FCFS using unchanged intended traces. Codex independently verifies closure before M4 RR. Retain the saturated workload as labelled finite-run traffic; no new owner architecture decision required. FastX/PPA stays NOT_RUN.

Latest M1 recheck: artifacts/implementation/M1/20261013T062852Z_2130,127 tests PASS (same90 FIFO cocotb +37 shared model tests; original M1 had20 model tests). No FIFO RTL/test change or extra FIFO coverage is inferred from the increased Python count.

Current runner now implements M3/M3-primary, replaces obsolete FCFS rejections with positive lint, retains9 RR/FAI XREJECT and rejects incomplete primary scopes. Current M1 rerun144 =54 model +90 FIFO cocotb; M2 rerun384 =54 model +330 common cocotb. M3 raw372 =54 reference pytest +18 trace/response pytest +105 selector cocotb +195 top cocotb. These scopes are separate and repeated runs do not add distinct coverage. C1 diagnostic M3-review-boundary/20261015T101752Z_358 FAIL1 is an unresolved testbench failure, not a scheduler RTL mismatch. No waiver or acceptance despite that finding.
