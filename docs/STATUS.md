# CXL Scheduler status

## Current FastX execution —2026-10-20

**PILOTS_EXECUTED; COMMON_MEASUREMENT_PROFILE_FROZEN; PRIMARY_NINE_PENDING.** Owner-authorized SSH and pinned host-key verification succeeded. Actual FastX DC/PT W-2024.09 read the existing SAED32 RVT library and ran scheduler synthesis/STA. Source83cec17 was uploaded into a new `~/cxl` subdirectory and all150 exported checksums verified. No proprietary asset was downloaded; RTL/models/TB/frozen Spec remain unchanged.

FCFS N4 at10ns and Main N16 at20ns pilots completed DC/PT with no setup/hold violations. The final full wrapper pilot, FCFS N4 at25ns, also completed both batches, exact markers, mandatory reports and result-hash review. Its cell area103009.393996, PT worst setup+9.860374ns/hold+0.049066ns;1118 PT max-capacitance and31 max-transition violations remain OPEN. Its64 untested setup/hold checks are explicitly constant-disabled D pins. This is actual execution, not electrical-rule closure or PPA signoff.

Native RTL Agent Team Opus5.5/high authored and repaired the reproducible runner; all263 actual inference records use the required model and all three CLI invocations exited0. Codex independently reviewed it, fixed the common DC core limit and reran36 infrastructure tests across Windows/WSL, with all36 unique tests actually executed in at least one environment. The25ns/TT/FO4/ForQA-top/compile-medium/single-core profile is frozen for the forthcoming nine comparative measurements. Outstanding electrical-rule findings are recorded, not waived. Power, Algorithm-2, formal equivalence and physical implementation remain NOT_RUN/NOT_STARTED.

See [actual runs, failures and limitations](PPA_EXECUTION_2026-10-20.md), [runner documentation](phase-5-verification/PPA-runner-preparation.md), and [frozen measurement profile](../syn/profiles/saed32-rvt-tt-25ns-forqa-v1.json). The dated17th-October handoff/access statements below are historical and superseded by this execution record.

## Functional acceptance and historical handoff —2026-10-17

Owner handoff2026-10-17: [階段小結](STAGE_SUMMARY_2026-10-17.md) and [FastX手動操作](FASTX_HANDOFF.md). Functional work is closed for this stage; the owner will run commercial EDA. The handoff describes explicit N/policy selection in a manual DC copy; generic remote runner parameterization and all actual FastX execution remain pending. No RTL/model/test/toolchain or frozen Spec changes in this handoff.

Updated2026-10-17 (Asia/Taipei). **M5_MAIN_FUNCTIONAL_ACCEPTED**. Approved Spec v1.0 remains frozen at `1af80967bbc2fb83224f4725c4fb450889e69c62`. Verified source: `cefbbb0bda8dab21c9dd962378041fc5e0c4a426`. This accepts Main functional integration and the common/FCFS/RR regression, not the whole project or PPA.

Native final-review outcome: both reports, all raw audits, post-review hashes and the manifest were saved before the final-summary API call returned HTTP429/session limit. The CLI then exited1 naturally after its built-in retries; this is not a successful CLI exit. It reported reset2026-10-17 13:50 Asia/Taipei (an estimate, not verified availability). All148 actual inference response records are claude-opus-5-5; the additional synthetic record is the API error, not another model. Native written verdict PASS_M5_MAIN_FUNCTIONAL and Codex acceptance rest on inspectable completed evidence, not process success. No further API retry, settings change or automation was started. Future native Claude work waits for account availability; current documentation/independent acceptance can finish locally.

## Accepted functional milestones

M1 descriptor/FIFO, M2 common output/hold, M3 FCFS/C1, M4 RR and M5 Main FAI are functionally accepted. One policy-selectable switch_top retains the shared105-bit descriptor, D16 per-source FIFOs, M1 output, ready/valid timing, hold controller and TB-only responses. No policy-specific pipeline/bypass/buffering was introduced. RR has no unused timestamp bank/counter/oldest selector; FCFS/Main retain required arrival metadata, confirmed by structural positive/negative controls. Existing independent common review remains applicable with the current full regressions.

| Scope | Actual tests | Run ID |
| --- | --- | --- |
| Main M5, native verifier | 805 PASS | `20261017T012755Z_5680` |
| Main M5, independent Codex execution | 805 PASS | `20261017T012115Z_2007` |
| Main stress | 30 PASS | `20261017T013952Z_8032` |
| Main primary | 60 PASS | `20261017T015238Z_9805` |
| Main production | 3 PASS | `20261017T015838Z_13196` |
| M1 descriptor/FIFO regression | 286 PASS | `20261017T034126Z_13943` |
| M2 common output/hold regression | 526 PASS | `20261017T034156Z_14547` |
| M3 FCFS regression | 550 PASS | `20261017T034300Z_16317` |
| M4 RR10 regression | 430 PASS | `20261017T034404Z_18077` |
| M4-q1 supplementary regression | 195 PASS | `20261017T034453Z_19058` |

Both805-test unit runs recorded ae5a682 with the repaired code uncommitted; audited tested-file hashes match committed cefbbb0 (the later report document is excluded). The full long batch ran clean at cefbbb0.

M5 unit805 =196 reference pytest +39 TB-helper pytest +570 cocotb (19 cases x N4/8/16 x W64/256 x seeds509..513). Each full M5 unit run also passed27 strict lint configurations and9 structural probes;3 Algorithm-2 expected rejections are separate negative checks. Repeated reference/helper collections across scopes are not unique additional RTL coverage. Final scopes have zero failures/errors/skips/NOT_RUN and no simulator warning relaxations.

Full stress30 covers N4/8/16 x W64/256 x seeds509..513,400,000/800,000 measured trace cycles:18million total, with all16 Main state/evidence transitions in every run. These trace cycles include recorded resets. Primary60 covers N4/8/16 x seeds509..528 x100,000 measured cycles:6million total, all60 intended trace hashes match the tracked FCFS record. Every primary cycle matches the FCFS mirror and the accepted FCFS common metrics. No primary window closes at W5,000,000; this is pre-classification evidence, not a fairness/adaptation conclusion.

Production3 runs each simulate20,000,000 actual non-reset measured cycles at W5,000,000:60million total and12 complete windows. No time skip, state deposit/preload or smaller-window substitute. All three N configurations verify closing-edge fire inclusion, S=sum(B), exact integer thresholds, Main class changes, held grants across boundaries and final drain/response conservation. B/S/index are23-bit and threshold operations unsigned32-bit. Per-cycle oracle, independent pin/history, full105-bit/source/order/hold checks remain active.

Primary functional matrix is **180/180**: accepted FCFS60 (`20261016T014224Z_3877`), RR60 (`20261016T013811Z_371`) and current Main60. This does not mean nine synthesis experiments completed.

## Actual agent execution and repaired failure

Native Claude Code2.1.301 and installed RTL Agent Team0.14.6 actually ran the focused verification and implementation/verification workflows. All inspected root/subagent response models are `claude-opus-5-5`, with explicit invocation-local high effort and route `claude/claude-opus-5-5`; global service/settings preserved. Native sessions `49e427c2-a597-447d-b40b-a8ece8c67d92`, `d14dce3f-1edc-44a4-bc34-ba8319dc7b19` and `b10049ae-345e-4f26-8930-b6b83e1caf8e` cover long-run preparation and the narrow TB repair. Final installed `rtl-agent-team:func-verifier` review session: `19094c25-e5cc-4189-a1af-68113637ad07`.

Claude authored RTL/models/TB/runner and the exact eight-stage batch script. Detached native launches failed before batch startup; failed launch evidence is preserved. Codex then executed that same native-authored script in foreground WSL, exit0, and independently audited original JUnit, metrics, exact scope gates and source hashes. Final native func-verifier reviewed the completed evidence; it did not personally execute the long batch. Codex did not substitute as RTL/TB author.

The first full stress attempt `20261017T010035Z_1025` executed9 cases (7FAIL/2PASS;21NOT_RUN). Failures were the summary assertion that incorrectly required a full-FIFO closing measurement fire's next-cycle-ready observation to remain inside the frozen measurement snapshot. The first drain cycle owns that observation. Claude's source `cefbbb0` repairs only TB accounting, adds directed case19 and updates the pinned collection/report. The repair asserts exact measured-plus-observed-boundary-owed and exact whole-run relations, including actual first-drain ready/held-push/descriptor checks. No RTL/model/shared-helper/trace/Spec change or arbitrary off-by-one tolerance. Original failed logs remain preserved. Fixed-seed510 six simulations passed, but their subset gate correctly failed; only the later full30 is accepted.

## Evidence and remaining work

Evidence roots (ignored raw files stay local): `artifacts/implementation/<scope>/<run-id>/` contains summary/logs/raw JUnit/metrics. `.setup-logs/implementation/resume-20261017/m5-long-regression-2/` contains exact batch commands/exits, all144 tracked-file launch hashes, native provenance and Codex `stress-audit.json`, `primary-audit.json`, `production-audit.json`, `batch-audit.json`. The source stayed unchanged through the complete batch. Unit independent audit is in `m5-stress-boundary-repair/codex-review/independent-m5-verdict.json`. Native final review logs/diff/manifest are in `m5-final-review/`.

Algorithm-2 is NOT_STARTED, remains a separate approved interpretation, and follows the primary nine synthesis experiments. No IEEE PDF inspection or cycle-identical paper reproduction is claimed; Main four-state hysteresis and the shared one-output10/10 alternation follow the approved project specification. Multi-output/APR/optional extensions remain deferred.

All nine FastX synthesis/STA/power/PPA configurations are NOT_RUN. SSH/tool/license access is NOT_VERIFIED; the registered-adder smoke is user-reported environment evidence only. Existing remote templates need reviewed N/policy parameter selection and a frozen pilot-derived common methodology before the sweep. Formal/CDC/SystemC/UVM, numerical coverage and RTL mutation campaigns are NOT_RUN/deferred, not PASS; prior14 model mutants do not establish RTL coverage. Strict Verilator checks passed; the earlier default Verible style conflicts remain separately recorded.

Next milestone: the owner runs the manual FastX preflight/pilot, freezes one common PPA profile and then runs the nine DC/PT configurations. Use the exported source snapshot and FASTX_HANDOFF.md; the manual parameter-selection instructions are not yet validated on the host. Required there: working FastX login/tool licenses, a writable project directory, the existing absolute SAED32 RVT `.db` path/permission and pilot-derived constraints. SSH hostname/authentication/host key are needed only if the optional remote automation route is chosen; sharing SSH access with Codex is not required for this manual handoff. Do not copy proprietary assets. DC/PT W-2024.09, module `Synopsys_x86-64/2024`, SAED32 RVT `saed32rvt_tt0p78v25c.db` remain the user-reported target environment.

Parameter plumbing, source lists and constraint proposals are engineering work; final shared clock/uncertainty/I/O/load/transition/effort/wire-load/reporting and power assumptions must be recorded from the real pilot. No new correctness-critical architecture choice or fresh Spec approval is currently needed. Do not start the supplementary Algorithm-2 implementation or claim mapped policy overhead before actual synthesis.

See [M5 results](phase-5-verification/M5-results.md), [native integration report](phase-5-verification/M5-integration-results.md), [native review](../reviews/phase-5-verify/M5-functional-verification.md), [independent acceptance](../reviews/phase-4-rtl/codex-fai-main-review.md) and [continuation](RESUME_CLAUDE.md). Historical failures/quota checkpoints remain in IMPLEMENTATION_RESULTS.md, older phase reports and Git. The prior08:00 quota checkpoint is superseded by actual work; the later final-summary429 is recorded above.

Existing repository/main and WSL toolchain are preserved: Python3.12.3, Verilator5.052, cocotb2.1.0, pytest9.1.1. No recreation, reinstall or proprietary asset copy.
