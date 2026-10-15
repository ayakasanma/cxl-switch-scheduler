# M4 RR checkpoint — PARTIAL_MODEL_UNIT

## Current model checkpoint2026-10-16

Sourced09db3330ff8d59f4a1735d905ac3243b9e0efca adds Claude-authored RrSwitchModel/turn-record oracle, model export and39 pytest cases. RR RTL e727ebaae310a2a039ee2592f564f894f9668c2a unchanged. Model derives polling from abstract open turn/source/fire count, reviewed common deques/hold and post-edge queue occupancy; it uses no timestamp representation. Tests include manually specified sequences, held actual-source mismatch, replacement/expiry boundaries, closed-form preloaded queue drains and model-free randomized service bounds/conservation. Generic model quanta3 are additional unit checks; approved RTL/top configurations remain10/1.

Native CLI2.1.301/plugin0.14.6 session24a5679a-23ab-420d-925a-85573a8b1d61 actually invoked rtl-p5s-func-verify and serial testbench-dev. Spec/read-write/WSL preflight passed. Claude ran39 RR pytest PASS (exit0); Codex independently ran all refc/tests with JUnit:93 =54existing +39RR, zero failure/error/skip. This is pure Python unit evidence, not RTL/reference comparison or new FIFO coverage. Codex's bounded model review found no new correctness-critical Spec contradiction; M4 acceptance remains pending actual simulation.

The native API then returned HTTP429 session limit, CLI exit1; reported reset2026-10-16T06:30:00+08:00. No current safeguards/authentication error or permission denial. Actual completed files/tests survive orchestration interruption. No RR cocotb/harness/runner/primary60 or final func-verifier exists yet. Global settings/RTL/spec/common tests unchanged; no waiver or fallback author. The runner's reference-test expected counts also need93 instead of54 when extending M4, alongside the previously recorded stale RR rejection registry.

Evidence: .setup-logs/implementation/resume-20261016/m4-verify-1/checkpoint/ and m4-verify-resume/testbench-dev/01-pytest-rr-model.log; independent artifacts/independent/m4/model-review/pytest.{xml,log}. Next task: preserve this model, finish RR cocotb/runner and real60-run primary matrix on unchanged intended traces; then independent common/FCFS/RR review before FAI. No new architecture decision, timing/area/power or measured RTL performance claim.

## Historical RTL-only checkpoint

Date2026-10-16 (Asia/Taipei). Frozen Spec v1.0:1af80967bbc2fb83224f4725c4fb450889e69c62. Partial RR source:e727ebaae310a2a039ee2592f564f894f9668c2a. M3/C1 is accepted at07d12ca/6bbc4bf; M4 is not functionally accepted.

## Actual native workflow

Native CLI2.1.299/plugin0.14.6 invoked rat-p4p5-impl-verify in fresh sessions bd7aa1c9-1b09-414b-adb6-2d33cdbbc476 and eff8d1e2-84d7-4f02-b864-a2b60de09c70. The first orchestrator stopped before rtl-coder delegation, with safety_stops=1. The fresh shorter retry delegated serial rtl-coder, which finished RR RTL and lint. The orchestrator then stopped with API safeguards reasoning_extraction before testbench-dev. No RR oracle, cocotb, runner extension,60-run campaign or final func-verifier was created/invoked. Global model/auth/routing settings unchanged. There is no current quota reset estimate for this error.

The root summary incorrectly said no lint ran. Child tool logs and independent Codex execution prove the actual strict lint/structural work below; that summary is corrected here. A CLI exit0 does not mean M4 completion.

## Source and bounded review

New rtl/common/cxl_rr_sched.sv; changed top and common/switch filelists. The shared descriptor FIFO, output hold controller and FCFS selector are unchanged. switch_top adds RR_QUANTUM default10, with supplementary1; external ports/timing/storage boundaries unchanged. The RR branch instantiates the scheduler; FAI variants remain explicitly unsupported.

Polling uses the beginning head-valid mask, circularly rotated from ptr_q, without bubbles. Only actual fire changes turn state, using actual grant_source rather than a candidate that may differ under hold. Used quota is preserved for the pointer's current source and starts0 for a skipped-to source. Post-edge occupancy includes accepted push and pop; quantum expiry or emptiness advances regardless of replacement on expiry. Reset clears pointer/usage. Candidate selection does not depend on ready/pop/push of that cycle. These are Codex static review observations, not verified RR behavior in simulation.

## Observed checks

| Check | Actual result |
| --- | --- |
| Claude standalone RR and integrated top strict lint | PASS N4/8/16,Q10/Q1, plus FCFS positive and explicit FAI/invalid-param checks; logs retained. |
| Codex independent strict Verilator lint | PASS15 configurations:6 RR standalone +6 RR top +3 FCFS top;0 warning/error. |
| Claude structural elaboration | Q10 N4/8/16 and Q1 N4/16: arrival counter/timestamp bank/FCFS selector absent; RR ptr/used and common descriptor/hold state present. |
| Positive FCFS control | Arrival metadata/selector present. Generated FCFS C++ models N4/8/16 byte-identical to pre-M4 source, per retained comparison log. |
| Existing M3 lint-only check | Positive FCFS lint and FAI rejection evidence only; now-obsolete RR rejection fails as expected after RR support, not a full regression. |
| RR model / cocotb / primary matrix | NOT_STARTED / NOT_RUN. |
| M4 final functional verification / synthesis / STA / power | NOT_RUN. |

Strict command: `verilator --lint-only -Wall -Wpedantic -Werror-IMPLICIT -f rtl/filelist_switch.f --top-module switch_top -GN_SRC=N -GPOLICY=1 -GRR_QUANTUM=Q`. Standalone uses common filelist,cxl_rr_sched top and QUANTUM; FCFS control POLICY0. No warning suppression or verification waiver.

Verible's unconfigured default style checker exits1 for naming/style conventions, including preexisting project L_ constants. This is recorded, not claimed PASS. Approved project naming overrides plugin/default style; no global config/RTL-style rewrite or new waiver was introduced. Required strict Verilator checks pass; actual hardware tests remain absent.

## Remaining gate

Runner currently still expects RR unsupported in M2/M3 and declares M4 implemented=false. Claude must update supported FCFS/RR to positive lint and retain six FAI XREJECT checks before current full suites can pass. Previous accepted M3 evidence refers to its recorded source, not a new post-M4 functional run. Preserve the accepted C1 input-hold/drain population semantics when generalizing the harness.

Next is focused Claude testbench-dev/func-verifier: independent abstract RR model, N4/8/16,Q10/Q1 directed/random/reference tests including held actual grant, exact quota and replacement boundaries, no metadata structural checks with FCFS controls, full60 RR primary runs with tracked identical intended hashes, and applicable FCFS regression. Codex independently reviews common/FCFS/RR before FAI. No new architecture decision needed; no fallback Codex RTL implementation.

Native logs/agent prompts, copies of sessions/children, complete task patch/hashes and manifest:.setup-logs/implementation/resume-20261016/m4-rr-2/checkpoint/. Claude lint/structural logs:../rtl-coder/. Independent strict lint:artifacts/independent/m4/lint/. Interactive continuation command is in docs/RESUME_CLAUDE.md. No FastX scheduler/PPA result.
