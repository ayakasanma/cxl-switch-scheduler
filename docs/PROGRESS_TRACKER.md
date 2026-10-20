# CXL Project progress tracker

## Current FastX execution —2026-10-20

**PILOTS_EXECUTED; PRIMARY_NINE_PENDING.** Owner-authorized SSH, pinned host key, module, DC/PT W-2024.09 license use and existing SAED32 library read are VERIFIED by actual commands. The original functional RTL/Spec/model/TB remains intact; source83cec17 was uploaded and all150 export checksums verified. No university assets copied.

The complete25ns FCFS N4 `run.sh` pilot has real DC/PT exit0, matching markers and independently checked result hashes. Its cell area103009.393996 and PT worst setup+9.860374ns/hold+0.049066ns are measured.1118 capacitance/31 slew violations are OPEN;64 untested checks are constant-disabled, not silently accepted as full coverage. Main N16's20ns pilot also has no negative setup/hold paths. The common25ns/TT/FO4/ForQA-top/compile-medium/single-core measurement profile is frozen, with no claim of electrical closure. Nine comparative DC/PT measurements are pending; power is NOT_RUN and Algorithm-2 remains NOT_STARTED.

Native Opus5.5/high authored the runner and repairs; Codex independently reviewed/tested it. All36 infrastructure tests actually executed across Windows/WSL (28PASS+8 platform skips each; zero jointly skipped tests). These are infrastructure tests, not new RTL coverage. See [execution record](PPA_EXECUTION_2026-10-20.md) and [current status](STATUS.md). The dated17th-October NOT_VERIFIED/NOT_RUN statements below retain the earlier handoff history and are superseded where this section records actual commercial execution.

## Functional acceptance and historical handoff —2026-10-17

Owner handoff2026-10-17: 本階段功能驗收收尾，FastX由 owner依[手動手冊](FASTX_HANDOFF.md)執行；[中文小結](STAGE_SUMMARY_2026-10-17.md)集中列出完成與未完成項目。操作範本／來源匯出不等於商用工具執行或九組 PPA完成。

Updated2026-10-17 (Asia/Taipei). **M5_MAIN_FUNCTIONAL_ACCEPTED**. Approved Spec v1.0 remains frozen at `1af80967bbc2fb83224f4725c4fb450889e69c62`. Verified source: `cefbbb0bda8dab21c9dd962378041fc5e0c4a426`. This accepts Main functional integration and the common/FCFS/RR regression, not the whole project or PPA.

Native final-review outcome: both reports, all raw audits, post-review hashes and the manifest were saved before the final-summary API call returned HTTP429/session limit. The CLI then exited1 naturally after its built-in retries; this is not a successful CLI exit. It reported reset2026-10-17 13:50 Asia/Taipei (an estimate, not verified availability). All148 actual inference response records are claude-opus-5-5; the additional synthetic record is the API error, not another model. Native written verdict PASS_M5_MAIN_FUNCTIONAL and Codex acceptance rest on inspectable completed evidence, not process success. No further API retry, settings change or automation was started. Future native Claude work waits for account availability; current documentation/independent acceptance can finish locally.

## Continuity and completed scope

Existing sole repository: `C:\Users\jay92\Documents\Coding Space\CXL\cxl-scheduler`, main. Scaffold e001b77, WSL d1c9d02, RC1 a518e1e, frozen v1.0, accepted M4/common23f8032, Main RTL/model91bf36f, TB/runnerdb96961 and boundary-accounting fixcefbbb0 remain in Git. Q1-Q3/Option A are approved; no new architecture decision was opened.

| Item | State | Current evidence |
| --- | --- | --- |
| Spec / existing setup | PRESERVED_READY | Approved v1.0; WSL pinned toolchain. |
| M1 common FIFO | COMPLETE | Current full286PASS,90 cocotb. |
| M2 common output/hold | COMPLETE | Current full526PASS,330 cocotb. |
| M3 FCFS/model; C1 | COMPLETE / CLOSED | Current full550PASS;60 accepted primary runs. |
| M4 RR10/model | COMPLETE | Current full430PASS;60 accepted primary runs. |
| RR1 supplement | VERIFIED | Current195PASS. |
| Main M5 | FUNCTIONAL_ACCEPTED | Native and Codex805PASS each; stress30/primary60/production3PASS; native and independent review. |
| Shared architecture | ACCEPTED_FUNCTIONAL | Same FIFO/hold/timing; RR timestamp exclusion and FCFS/Main positive controls. |
| Primary functional matrix | COMPLETE_180_OF_180 | FCFS60 + RR60 + Main60; repeated runs are not new configurations. |
| Algorithm-2 supplement | NOT_STARTED | Separate, after the primary nine synthesis configurations. |
| FastX access | NOT_VERIFIED | Connection/auth/library path and actual preflight pending. |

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

## Nine primary synthesis configurations

| Policy | N4 | N8 | N16 |
| --- | --- | --- | --- |
| FCFS | NOT_RUN | NOT_RUN | NOT_RUN |
| RR quantum10 | NOT_RUN | NOT_RUN | NOT_RUN |
| Main FAI W5,000,000;10/10 | NOT_RUN | NOT_RUN | NOT_RUN |

Algorithm-2 is NOT_STARTED, remains a separate approved interpretation, and follows the primary nine synthesis experiments. No IEEE PDF inspection or cycle-identical paper reproduction is claimed; Main four-state hysteresis and the shared one-output10/10 alternation follow the approved project specification. Multi-output/APR/optional extensions remain deferred.

All nine FastX synthesis/STA/power/PPA configurations are NOT_RUN. SSH/tool/license access is NOT_VERIFIED; the registered-adder smoke is user-reported environment evidence only. Existing remote templates need reviewed N/policy parameter selection and a frozen pilot-derived common methodology before the sweep. Formal/CDC/SystemC/UVM, numerical coverage and RTL mutation campaigns are NOT_RUN/deferred, not PASS; prior14 model mutants do not establish RTL coverage. Strict Verilator checks passed; the earlier default Verible style conflicts remain separately recorded.

Next milestone: the owner runs the manual FastX preflight/pilot, freezes one common PPA profile and then runs the nine DC/PT configurations. Use the exported source snapshot and FASTX_HANDOFF.md; the manual parameter-selection instructions are not yet validated on the host. Required there: working FastX login/tool licenses, a writable project directory, the existing absolute SAED32 RVT `.db` path/permission and pilot-derived constraints. SSH hostname/authentication/host key are needed only if the optional remote automation route is chosen; sharing SSH access with Codex is not required for this manual handoff. Do not copy proprietary assets. DC/PT W-2024.09, module `Synopsys_x86-64/2024`, SAED32 RVT `saed32rvt_tt0p78v25c.db` remain the user-reported target environment.

Parameter plumbing, source lists and constraint proposals are engineering work; final shared clock/uncertainty/I/O/load/transition/effort/wire-load/reporting and power assumptions must be recorded from the real pilot. No new correctness-critical architecture choice or fresh Spec approval is currently needed. Do not start the supplementary Algorithm-2 implementation or claim mapped policy overhead before actual synthesis.

Detailed actual execution, repaired failures, provenance and run IDs: [STATUS](STATUS.md), [M5 results](phase-5-verification/M5-results.md), [history](IMPLEMENTATION_RESULTS.md). Current successful work supersedes prior quota/interruption checkpoints; those are retained as history.
