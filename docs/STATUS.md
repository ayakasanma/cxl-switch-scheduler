# Project Status

Updated2026-10-15 (Asia/Taipei). Approved Spec v1.0: `1af80967bbc2fb83224f4725c4fb450889e69c62`; Project owner, Option A. Verified M1 source checkpoint: `d0f2989f20ead8e1866e94e67dfc0ca4d3a0acdb`. Verified M2 source checkpoint: `7febabbb67584c0d5df65e8e77394127abfd8422`. Existing repo/toolchain preserved.

## Current execution state

Claude RTL Agent Team remains the implementer/verifier; Codex independently reviews. M1/M2 previously completed and passed their recorded full WSL suites. After the owner repaired the localhost proxy, a real native Phase4/5 session authored M3 FCFS RTL and passed strict lint, independently repeated by Codex. Source checkpoint:99124df75bf28532760601414c62f4f376fc6b6c. HTTP429 weekly quota interrupted testbench-dev before any FCFS model/tests/runner were written. Reported reset2026-10-15 at15:00 Asia/Taipei; no independent future-availability guarantee. M3 is PARTIAL_RTL_LINT, not functional acceptance; M4/FAI are untouched. Global routing is preserved, no Codex replacement RTL. See RESUME_CLAUDE.md.

| Milestone | State | Observed evidence / remaining work |
| --- | --- | --- |
| M1 descriptor package/shared FIFO | COMPLETE_M1 | Strict TS_EN0/1 lint;20 Python +90 cocotb tests,5 seeds509..513; no failures/errors/skips. Claude full runs and independent Codex rerun agree. |
| M2 common hold/output controller | COMPLETE_M2 | Strict lint and full367-test M2 scope pass, including independent Codex execution. |
| Shared switch_top | FCFS_RTL_LINT_ONLY | FCFS0 and shared timestamp counter now elaborate; RR/FAI still explicitly unsupported. No actual top functional simulation yet. |
| M3 FCFS/model | PARTIAL_RTL_LINT | Claude RTL checkpoint99124df; six strict selector/top lint configurations pass. Independent FCFS model/cocotb/runner NOT_STARTED; quota blocked. |
| M4 RR/model | NOT_STARTED | No scheduler or independent RR model. |
| Main FAI/model | NOT_STARTED | Frozen previous-class hysteresis; implementation awaits common/FCFS/RR review. |
| Algorithm-2/model | NOT_STARTED | Approved separate target-priority interpretation, not substituted into Main. |
| Integrated switch/random regression | NOT_STARTED | N4/8/16 policy tests and full seed matrix still pending. |
| TB response/tag tracking | NOT_STARTED | FIFO scoreboard exists; integrated response scoreboard does not. |
| Additional instrumentation/extensions | NOT_STARTED | Optional/deferred; no additional RTL authorized implicitly. |

## Verification and evaluation

| Check | State | Scope |
| --- | --- | --- |
| Shared FIFO lint/cocotb/model tests | PASS_M1 | Independent Codex full rerun: artifacts/implementation/M1/20261013T004258Z_375;110 tests,13 steps, zero failure/error/skip. |
| Common-control lint/cocotb/model tests | PASS_M2 | Codex full M2/20261013T063859Z_367:367 tests,0 failure/error/skip; twelve rejections separate. |
| Output hold/top/policy simulation | NOT_RUN | FCFS RTL exists, functional tests absent; common-control fixture results are historical M2 evidence. |
| Full180-run primary regression | NOT_RUN | Including FCFS/RR120 long runs; M1 unit seeds are separate. |
| FAI stress/production windows | NOT_RUN | No FAI RTL/model. |
| Formal/CDC/SystemC/UVM | NOT_RUN | Optional/deferred; single clock needs no CDC baseline. |
| FastX access/preflight | NOT_VERIFIED | SSH/account/authentication/library paths not supplied. |
| Scheduler synthesis/STA/power/PPA | NOT_RUN | No project remote invocation or numerical result. |

First trial failures were verification-harness issues: redundant parameter overrides produced unused-package-parameter lint warnings; cocotb per-test derived seed was incorrectly compared to the global seed. Claude corrected these and full runs passed with zero warnings/no suppression. Expected negative/mutation checks are recorded separately; they do not indicate a failing final FIFO. The CLI600s wait ceiling interrupted the first authoring run, then supported invocation-local lifetime configuration repaired it. That earlier quota block was overcome by the user-requested continuation. The then-reported account reset was16:20 on2026-10-13; M2 completed before it. It is not a current reset estimate.

Architecture approval is complete. Implementation acceptance remains gated by actual tests and independent review. The full common-framework review before FAI is NOT_COMPLETE because M3-M4 are unfinished. No unresolved correctness-critical Spec contradiction was discovered. The earlier missing-alias finding was erroneous: aliases already existed in d0f2989, and the review is corrected. Claude quota availability and FastX inputs are execution prerequisites.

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

After Claude quota availability, complete M3 independent Python model, reusable traffic trace/TB responses, N4/8/16 selector/top cocotb and primary regression; existing FCFS RTL/arrival counter passed lint. Then M4 RR/model/quantum tests. Update M2's obsolete rejection expectations when each policy is actually supported. Repair failed tests before advancement. Codex independently reviews common/FCFS/RR before FAI. FastX/PPA stays NOT_RUN.

Latest M1 recheck: artifacts/implementation/M1/20261013T062852Z_2130,127 tests PASS (same90 FIFO cocotb +37 shared model tests; original M1 had20 model tests). No FIFO RTL/test change or extra FIFO coverage is inferred from the increased Python count.

Current runner limitation: M2 still has twelve historical rejection entries including now-supported FCFS. The next Claude testbench task must replace its three FCFS negative checks with positive lint and retain RR/FAI checks. No current M2 full run is claimed after this partial M3 source change; the recorded M1/M2 PASS values refer to their source checkpoints. M3 remains unimplemented in run_verify.py and intentionally cannot report PASS. No failed hardware test was waived; no M3 functional test has run.
