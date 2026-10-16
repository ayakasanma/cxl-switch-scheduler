# M5 Main FAI — unit verified, long regressions pending

Date:2026-10-17 (Asia/Taipei). Source `db96961935060fe4ccac686fc9c0fe1b277e38f0`. Approved v1.0 at1af80967bbc2fb83224f4725c4fb450889e69c62 unchanged. **PARTIAL_UNIT_VERIFIED_LONG_REGRESSIONS_PENDING**; complete M5 integration is not accepted.

## Current M5 checkpoint 2026-10-17 (Asia/Taipei)

**M5 PARTIAL_UNIT_VERIFIED_LONG_REGRESSIONS_PENDING**, source `db96961935060fe4ccac686fc9c0fe1b277e38f0`. Native Claude Code 2.1.301 / RTL Agent Team 0.14.6 actually invoked `/rtl-agent-team:rtl-p5s-func-verify M5-verify-resume`, session `1b78e4d1-9fc8-4c5d-a586-7d28154d2dca`. Root, p5s-func-verify-orchestrator and serial testbench-dev all returned `claude-opus-5-5`; high effort was explicitly configured. The TB/runner are now implemented and the M5 unit scope passed; the complete M5 integration gate is not accepted yet.

Claude final M5 `20261016T193753Z_5024` and independent Codex final M5 `20261016T194435Z_363` each PASS **775 tests = 196 reference + 39 TB-helper pytest + 540 cocotb** (18 cases x N4/8/16 x W64/256 x seeds509..513), zero failures/errors/skips. Each also passed27 strict lint configurations and9 structural probes, plus3 Algorithm-2 expected rejections (not simulation tests). Codex parsed raw JUnit and confirmed source hashes stable during its final run. All RTL, models and frozen Spec are unchanged in this continuation.

Registered but NOT_RUN: full M5-stress30 (W64 400k/W256 800k cycles), M5-primary60 (100k cycles, exact tracked FCFS/RR intended hashes), M5-production3 (each20million real non-reset cycles =4 windows), current full M1-M4/q1 regression and final func-verifier. Smoke runs are labelled INFRA_SMOKE_PASS and never full-scope acceptance. N16 production-harness smoke300k/2million cycles passed with0windows; the2million run observed2856.3cycles/s and49184KiB peak RSS. Offline model-only stress planning reached16/16 transitions in30cases; it is not RTL stress evidence.

The testbench-dev then returned actual HTTP429/session limit, reporting **2026-10-17 08:00 Asia/Taipei** reset (CLI estimate). Codex stopped only this matching task CLI after the error; wrapper4294967295 (Windows -1), not natural success. No final verifier launched and no full long run remains active. No repeated quota probe, authentication/settings/service change, substitute RTL author or new architecture decision. Source/logs/native transcripts/full patch/hashes: `.setup-logs/implementation/resume-20261017/m5-verify-resume/checkpoint/`. Next task is native final-verifier long regressions after availability; see docs/RESUME_CLAUDE.md and docs/phase-5-verification/M5-results.md.

Primary functional matrix remains120/180 (60FCFS+60RR); FAI60 and all nine PPA results remain NOT_RUN. Prior M1-M4 acceptance remains for its recorded source. Algorithm-2 stays separate.


## Current files and verification limits

Eight source files changed: scripts/run_verify.py; sim/common/switch_fai_tb.py; sim/common/tests/test_fai_stream.py; sim/switch_top_fai/{fai_stream.py,test_switch_fai.py,test_switch_fai_primary.py,test_switch_fai_stress.py,test_switch_fai_production.py}. All RTL/model/spec and accepted common/FCFS/RR helpers remain unchanged. No policy-dependent buffering or timing change. New FAI harness hooks provide an opt-in FCFS oracle mirror for pre-classification primary runs and trim append-only informational model logs for long runs without changing model decisions.

Unit tests exercise actual RTL at both stress windows/N4/8/16, all16 literal Main transitions, exact thresholds/widths, closing fires, retained class/quota across stalls/boundaries, resets, visits/empty classes/no banking, FCFS ties/wrap, full-plus-pop/no bypass/105-bit fields and C1 input-hold/drain/response conservation. Twenty-seven strict lint configs, nine structural probes and three separate ALG2 expected rejections passed. Raw JUnit counts independently audited. Numerical coverage, RTL mutations and production behavior are not inferred from unit checks.

Failure preservation and repairs: initial missing run_trace import (NameError); short-random W256/N4/seed510 UP=0 was an unjustified per-seed coverage assumption for the unchanged saturation-heavy common trace. Final test records UP but relies on mandatory directed all16/threshold tests and requires all16 in each full stress run. All every-cycle assertions remain. Original failures/diagnoses: testbench-dev/initial-failures/ and codex-review/initial-failures.json. Stimulus v2 window-aligned flip phases and400k/800k lengths were chosen using offline oracle planning; neither planning nor shortened smoke is RTL stress acceptance.

Production smoke is N16 only, not N4/8 production evidence. The longest smoke reached2million cycles with0windows,2856.3cycles/s and49184KiB peak RSS. This is an observed memory/throughput sample under concurrent work, not a bound or a guaranteed full-run duration. Full production is20million cycles perN with an8-hour timeout; plan bounded parallel simulator processes and preserve every-cycle checking. No time skips or internal FAI-state deposits.

No final func-verifier launched before the new quota error. Current full stress30, primary60, production3 and full post-change M1-M4/q1 are NOT_RUN; only older accepted-source regressions and this continuation's lint-only controls exist. No PPA or Algorithm-2. See docs/RESUME_CLAUDE.md for focused next invocation.

## Historical 2026-10-16 checkpoint (superseded by current section)

# M5 Main FAI checkpoint â€” PARTIAL_RTL_MODEL_TB_DRAFT

Date2026-10-16 (Asia/Taipei). Frozen approved Spec v1.0 `1af80967bbc2fb83224f4725c4fb450889e69c62`, unchanged. Partial source `91bf36f84bff7ad5251a8414509191c3f39f26ab`. Main FAI is not functionally accepted.

## Actual delegation and interruption

Native CLI2.1.301/plugin0.14.6 actually ran `/rtl-agent-team:rat-p4p5-impl-verify M5-fai-main`, sessionf9056d2a-3e38-41e7-814f-31cb921d35c3. Serial foreground Opus agents: uarch-to-verify-orchestrator aa98846661be49424, rtl-coder a3435f3283b780246, testbench-dev model a2c530d3b3b472686, then testbench-dev TB/runner a38ba5a9bd2d7cee7. Codex verified actual returned model IDs are claude-opus-5-5 throughout; invocation --effort high and session-local settings were explicit. Global settings/service were preserved. The model stage's long API wait eventually returned normally.

The TB/runner stage then returned **HTTP429 session limit**, reporting2026-10-16 at19:20 Asia/Taipei reset (CLI estimate). Codex stopped only this task's CLI after that actual error, preserving partial work and avoiding quota retries; wrapper exit-1. This is not a successful completion or a permission/OAuth failure. No final func-verifier launched. Monitor permission denial was an optional orchestration tool earlier; ordinary Read/Bash fallback worked and did not block implementation. No permission workaround or extra install.

## Files and boundaries

| Files | Actual state |
| --- | --- |
| docs/phase-3-uarch/fai_main.md | Main implementation derivation; no Spec change. |
| rtl/common/cxl_fai_main_sched.sv | Main H/B_H/L/B_L policy, one masked shared FCFS selector, window counters/class visits. |
| rtl/top/switch_top.sv and two filelists | Main branch, FAI_W default5million/stress64/256, 5-bit held class/used context only for Main. |
| refc/cxl_model/fai_main_model.py / __init__.py | Abstract class names/unbounded counters/absolute arrival order, isolated context encoding; exports. |
| refc/tests/test_fai_main_model.py |103 new model tests, passing after random-duration correction. |
| sim/common/switch_fai_tb.py | Draft every-cycle oracle + independent pin/history/window/class/visit/105-bit/hold/response checks. NOT_RUN. |
| sim/switch_top_fai/test_switch_fai.py |18 drafted directed/short-random tests, no simulation execution. |
| scripts/run_verify.py | Partial helpers,196 model count, only ALG2 unsupported list; M5 registration and older Main positive-control wiring unfinished. |

Common descriptor FIFO/output hold/FCFS selector/RR/package remain byte-identical to the accepted baseline; no pipeline/bypass/buffering/debug ports. Main uses 5-bit opaque context; FCFS/RR retain1-bit. Production B/S/index23-bit and zero-extended unsigned32 threshold operations; all-source average, fire-only window counts/closing inclusion and no independent window quota reset. Algorithm-2 remains unsupported. This is static/source evidence, not mapped area or behavioral acceptance.

## Actually executed checks

| Check | Result | Evidence |
| --- | --- | --- |
| Native Main lint and simulation-build elaboration | Final PASS; no functional simulation | rtl-coder command logs49-95; required Main top/standalone windows/N and controls. |
| Codex independent strict Verilator | PASS27 configs,0diagnostics | codex-review/lint/audit.json:18 Main top/standalone(N4/8/16 xW64/256/default5m) +9FCFS/RR controls. |
| Claude new Main reference pytest | PASS103,0failure/error/skip | testbench-dev/02.xml,02-fai-model-pytest.log. |
| Claude all reference pytest | PASS196 =93prior +103Main | testbench-dev/05.xml,05-refc-all-pytest.log. |
| Codex independent all reference pytest | PASS196,0failure/error/skip | artifacts/independent/m5/model-review/pytest.xml; source-hashes.json. |
| Model-only mutation checks |14selected mutants killed | testbench-dev/04-fai-model-mutation-check.log; not RTL mutation/coverage. |
| Python AST / actual WSL runner --list | PASS infrastructure only | Six changed Python sources parse; runner-list.log exits0 but shows no M5 entry. |
| FAI cocotb / long stress / primary60 / real production3windows | NOT_RUN | No M5 summary/result directory exists. |
| Current post-M5 common/FCFS/RR full regression / final func-verifier | NOT_RUN | Old accepted-source results retained, no new full acceptance inferred. |
| Synthesis / STA / power / FastX scheduler | NOT_RUN | No remote invocation. |

Failures preserved: native simulation-build elaboration initially reported a structural combinational-cycle warning when eff_low shared an always_comb with fire-dependent expressions. Splitting candidate-state computation from fire-dependent terms fixed it; final strict lint/elaboration passed with no suppression. Default Verible style exits1 on project convention differences (including preexisting L_ naming); it is not claimed PASS or a new waiver. Initial Main pytest100PASS/3FAIL missed a random relinquished-visit event. Claude doubled randomized windows (400 atW64,120 atW256), retained the event assertions and all deterministic cases; final103PASS. Mutation helper search-pattern bug was repaired before final14/14 model-only result.

No skipped/xfail/suppressed requirement or RTL-functional PASS is claimed. The model magnitude/width tests are arithmetic-only, not production-cycle evidence. Partial runner helpers are not a completed milestone. Existing100k primary traces under W5million would remain allH and therefore match FCFS, so separate real three-window tests are mandatory.

## Independent review and resume

Codex bounded static/model review found no new correctness-critical Spec contradiction; it is not M5 hardware acceptance. See reviews/phase-4-rtl/codex-fai-main-review.md. Finish existing TB/runner via native Opus5.5/high after account availability, then meaningful cocotb/unit/stress, applicable regressions, primary60 exact hashes and >=15million real non-reset cycles perN. No time skip/preload/smaller-W production substitute. Preserve logs and independent review before acceptance. No new owner architecture decision is needed.

Evidence root: `.setup-logs/implementation/resume-20261016/m5-fai-main/`. Original prompts/settings/stream/stderr/native transcripts/quota text/full patch/source hashes preserved in checkpoint/. Independent partial code/source review artifacts are in codex-review/. Approved M1-M4 remains intact in Git; global setup/spec/credentials untouched. Current matrix120/180; all nine PPA measurements NOT_RUN.
