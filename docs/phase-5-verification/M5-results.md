# M5 Main FAI checkpoint — PARTIAL_RTL_MODEL_TB_DRAFT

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
