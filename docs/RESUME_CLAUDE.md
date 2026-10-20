# Continue after accepted Main functional integration

Current owner update2026-10-20: FastX access and actual scheduler pilots are verified; all primary nine DC/PT measurements completed from committed flow081f8a2 under the frozen25ns profile. Setup8/9 MET, hold9/9 MET; Main N16 has32 setup violations and worst−0.870709ns. All cases have OPEN electrical findings; power is NOT_RUN. The native synthesis-reviewer hit HTTP429 and exited1 without a report; the authorized Sol/high fallback completed independent review. See [final measured results](PPA_RESULTS_2026-10-20.md). See [current execution record](PPA_EXECUTION_2026-10-20.md); older manual-only/stop/quota-reset statements below are history. Future Opus5.5 invocations use **medium** effort. If Claude allowance runs out, the owner explicitly authorizes **GPT6.1 Sol/high** to continue without waiting for a reset; preserve evidence/file ownership and record the fallback. Existing high-effort invocations need not be restarted. No RTL/model/Spec rewrite is part of this synthesis task.

**Historical owner handoff2026-10-17 (superseded for actual synthesis by2026-10-20 authorization):** stop further implementation at this accepted stage. The owner will execute [FastX手動操作](FASTX_HANDOFF.md) and return pilot/results. Read [階段小結](STAGE_SUMMARY_2026-10-17.md) first. No fresh Claude call, RTL rewrite, Algorithm-2 task or PPA claim is needed to deliver this handoff. Resume engineering review from the owner's actual logs, not assumed remote success.

Updated2026-10-17 (Asia/Taipei). **M5_MAIN_FUNCTIONAL_ACCEPTED**. Approved Spec v1.0 remains frozen at `1af80967bbc2fb83224f4725c4fb450889e69c62`. Verified source: `cefbbb0bda8dab21c9dd962378041fc5e0c4a426`. This accepts Main functional integration and the common/FCFS/RR regression, not the whole project or PPA.

Native final-review outcome: both reports, all raw audits, post-review hashes and the manifest were saved before the final-summary API call returned HTTP429/session limit. The CLI then exited1 naturally after its built-in retries; this is not a successful CLI exit. It reported reset2026-10-17 13:50 Asia/Taipei (an estimate, not verified availability). All148 actual inference response records are claude-opus-5-5; the additional synthetic record is the API error, not another model. Native written verdict PASS_M5_MAIN_FUNCTIONAL and Codex acceptance rest on inspectable completed evidence, not process success. No further API retry, settings change or automation was started. Future native Claude work waits for account availability; current documentation/independent acceptance can finish locally.

## Do not repeat completed work

M1-M5 functional milestones are accepted, primary functional matrix180/180, and the full current common/FCFS/RR regression passed. Do not recreate the repository/toolchain, regenerate accepted RTL/models/tests, rerun long scopes without a new change/failure/concern, or reopen approved Q1-Q3/Option A. The new final-summary quota result is recorded above; do not reuse earlier reset times.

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

M5 unit805 =196 reference pytest +39 TB-helper pytest +570 cocotb (19 cases x N4/8/16 x W64/256 x seeds509..513). Each full M5 unit run also passed27 strict lint configurations and9 structural probes;3 Algorithm-2 expected rejections are separate negative checks. Repeated reference/helper collections across scopes are not unique additional RTL coverage. Final scopes have zero failures/errors/skips/NOT_RUN and no simulator warning relaxations.

Full stress30 covers N4/8/16 x W64/256 x seeds509..513,400,000/800,000 measured trace cycles:18million total, with all16 Main state/evidence transitions in every run. These trace cycles include recorded resets. Primary60 covers N4/8/16 x seeds509..528 x100,000 measured cycles:6million total, all60 intended trace hashes match the tracked FCFS record. Every primary cycle matches the FCFS mirror and the accepted FCFS common metrics. No primary window closes at W5,000,000; this is pre-classification evidence, not a fairness/adaptation conclusion.

Production3 runs each simulate20,000,000 actual non-reset measured cycles at W5,000,000:60million total and12 complete windows. No time skip, state deposit/preload or smaller-window substitute. All three N configurations verify closing-edge fire inclusion, S=sum(B), exact integer thresholds, Main class changes, held grants across boundaries and final drain/response conservation. B/S/index are23-bit and threshold operations unsigned32-bit. Per-cycle oracle, independent pin/history, full105-bit/source/order/hold checks remain active.

## Next task and remaining constraints

Latest actual outcome: the [cap075 FCFS4 pilot](PPA_CLOSURE_DIAGNOSIS_2026-10-20.md) completes DC/PT/wrapper exit0 at046721b with original-limit PT cap/slew0/0, setup+9.881229ns, hold+0.033790ns, area103730.908806 (+0.70%).390 temporary library limits restored; all27231 used remapped output pins have defined original limits and0CCS cap violations. Native-calibrated float32/six-decimal exact readback repair is tested (44unique Windows/WSL infrastructure cases); preserve the original failed pilot and all historical baselines. Candidate profile `syn/profiles/saed32-rvt-tt-25ns-forqa-cap075-pilot-v1.json` remains PILOT, canonical51a518e98d01ffd5788ee73ab4e39951e680411f494294c59da52bd4cb98fe6f. Next run the identical method on Main N16 before deciding on a common new nine-case measurement. No Main16 repair or all-nine electrical acceptance follows from FCFS4. No RTL/model/TB/Spec has changed.

The2026-10-20 [closure diagnosis](PPA_CLOSURE_DIAGNOSIS_2026-10-20.md) now includes real same-net DC/PT receiver-load checks and a completed isolated FCFS N4 high-effort pilot with no improvement. Read that record before repeating experiments. Three sampled disagreements are explained by ordinary versus CCS receiver-load totals; all-nine reconciliation remains open. Sol/high identified the shared32-bit ripple comparator chains as the largest term in Main16's path. Next: full-net load-ratio assessment and a supported conservative synthesis-only optimization target, retaining the original PT/library limits. No blanket0.85 margin is established by three samples. No RTL rewrite, Main16 high run or replacement sweep has been performed.

Nine commercial measurements and source/result audits are complete; read [results](PPA_RESULTS_2026-10-20.md), [execution history](PPA_EXECUTION_2026-10-20.md) and [methodology review](../reviews/phase-5-verify/FastX-PPA-methodology-review.md). Do not rerun completed functional scopes or the sweep solely because Main N16 has a measured timing failure. Preserve that baseline and its raw reports.

Next: investigate the unresolved DC/PT capacitance disagreement and Main N16 critical path, then review a common closure plan. No architecture change is authorized by this report: no extra policy-specific stage, bypass, FIFO rewrite, multicycle or disabled library check. Any flow revision must be recorded and applied equally across all nine configurations. Power needs real activity annotation/capability checks; equivalence, physical/multicorner work remain NOT_RUN. Algorithm-2 remains a separate NOT_STARTED supplement after the baseline review.

FastX SSH/module/DC/PT/library use is now actually VERIFIED. University assets stay remote. The remote session is task-scoped and must be closed after evidence collection; a future connection needs valid authentication, with the already approved pinned host key. Do not save credentials or change global auth/service settings.

## Native workflow and evidence

Native Claude Code2.1.301 and installed RTL Agent Team0.14.6 actually ran the focused verification and implementation/verification workflows. All inspected root/subagent response models are `claude-opus-5-5`, with explicit invocation-local high effort and route `claude/claude-opus-5-5`; global service/settings preserved. Native sessions `49e427c2-a597-447d-b40b-a8ece8c67d92`, `d14dce3f-1edc-44a4-bc34-ba8319dc7b19` and `b10049ae-345e-4f26-8930-b6b83e1caf8e` cover long-run preparation and the narrow TB repair. Final installed `rtl-agent-team:func-verifier` review session: `19094c25-e5cc-4189-a1af-68113637ad07`.

Claude authored RTL/models/TB/runner and the exact eight-stage batch script. Detached native launches failed before batch startup; failed launch evidence is preserved. Codex then executed that same native-authored script in foreground WSL, exit0, and independently audited original JUnit, metrics, exact scope gates and source hashes. Final native func-verifier reviewed the completed evidence; it did not personally execute the long batch. Codex did not substitute as RTL/TB author.

For future Claude calls in the current execution/review work, invoke native Windows Claude Code with the installed focused RTL Agent Team workflow, `--model claude/claude-opus-5-5 --effort medium`, invocation-local settings and actual response-model checks for every agent. If allowance is exhausted, the owner's2026-10-20 exception authorizes GPT6.1 Sol/high to continue and requires recording that provenance. Codex orchestrates and independently reviews; no concurrent writers or unapproved replacement of RTL/TB authorship. Preserve exact prompt/commands/logs/diff/hashes/results. Do not change global auth/service/settings. Do not run rat-auto-design.

WSL uses `source scripts/wsl_env.sh`: Python3.12.3, Verilator5.052, cocotb2.1.0, pytest9.1.1. Native Git Bash calls need LF wrappers and MSYS_NO_PATHCONV=1 for `/mnt/c` paths. Native Claude is the installed agent; no WSL-Claude replacement or reinstall is needed.

Evidence roots (ignored raw files stay local): `artifacts/implementation/<scope>/<run-id>/` contains summary/logs/raw JUnit/metrics. `.setup-logs/implementation/resume-20261017/m5-long-regression-2/` contains exact batch commands/exits, all144 tracked-file launch hashes, native provenance and Codex `stress-audit.json`, `primary-audit.json`, `production-audit.json`, `batch-audit.json`. The source stayed unchanged through the complete batch. Unit independent audit is in `m5-stress-boundary-repair/codex-review/independent-m5-verdict.json`. Native final review logs/diff/manifest are in `m5-final-review/`.

Algorithm-2 is NOT_STARTED, remains a separate approved interpretation, and follows the primary nine synthesis experiments. No IEEE PDF inspection or cycle-identical paper reproduction is claimed; Main four-state hysteresis and the shared one-output10/10 alternation follow the approved project specification. Multi-output/APR/optional extensions remain deferred.

**Historical2026-10-17 checkpoint, superseded by the final nine-case results above:** All nine FastX synthesis/STA/power/PPA configurations were NOT_RUN. SSH/tool/license access was NOT_VERIFIED; the registered-adder smoke is user-reported environment evidence only. Existing remote templates need reviewed N/policy parameter selection and a frozen pilot-derived common methodology before the sweep. Formal/CDC/SystemC/UVM, numerical coverage and RTL mutation campaigns are NOT_RUN/deferred, not PASS; prior14 model mutants do not establish RTL coverage. Strict Verilator checks passed; the earlier default Verible style conflicts remain separately recorded.
