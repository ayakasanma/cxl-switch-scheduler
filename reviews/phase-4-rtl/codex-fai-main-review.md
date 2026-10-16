# Codex Main FAI review — bounded unit acceptance, complete M5 pending

Date:2026-10-17 Asia/Taipei. Source `db96961935060fe4ccac686fc9c0fe1b277e38f0`. **UNIT_VERIFIED; FULL_M5_NOT_ACCEPTED**. Native Claude primary author and Codex independent reviewer each executed M5 with775PASS (196reference+39helpers+540cocotb),0failure/error/skip,27strictlint/9probes/3separateALG2 rejections. Stable final independent source hashes and raw JUnit audited; evidence artifacts/implementation/M5/20261016T194435Z_363 and .setup-logs/implementation/resume-20261017/m5-verify-resume/codex-review/independent-m5-final-verdict.json.

All RTL/refc/frozen specs and accepted common FIFO/hold/FCFS/RR helpers unchanged. The FAI-specific harness retains three independent checking layers, observed producer hold and TB-only responses; its opt-in FCFS mirror and informational-log trimming do not change synthesized design or oracle decisions. Runner correctly separates full scopes from smoke/N/seed overrides and pins actual collections. The18directed/random cases ran for allN/windows/five seeds. No new architecture contradiction found in this bounded review.

Initial NameError repaired. The removed short-random per-seed UP assertion was a coverage assumption unsupported by that unchanged saturation-heavy profile, with actual45window evidence UP0/DOWN58/KEEP118/S04. It is explicitly documented, not silently waived; mandatory directed all16/threshold assertions remain and every full stress run must reach all16. Complete acceptance still requires actual long stress coverage; offline prediction is not a replacement. The stress-only helper changed during the first Codex rerun, so a stable-source final rerun was required and passed.

New long scopes/streaming production harness reviewed statically and via labelled smokes only. N16 2million-cycle smoke passed with0windows and~48MiB peak RSS; no production boundary behavior or full matrix conclusion follows. Full stress30, exact-hash primary60,20million real cycles perN (four windows), relevant old full regressions and final native func-verifier remain unrun. Do not mark complete M5/common integration gate accepted or launch PPA.

Actual native Opus5.5/high root/orchestrator/testbench-dev hit HTTP429 session limit after completed jobs, reported2026-10-17 08:00 reset. Codex stopped only this CLI; no natural completion, no final verifier, no substitute author. Source/diff/native transcripts/quota evidence: .setup-logs/implementation/resume-20261017/m5-verify-resume/checkpoint/. Resume after account availability. No new owner design decision.

## Historical bounded static/model review (2026-10-16)

# Codex independent Main FAI review â€” partial checkpoint

Date2026-10-16 (Asia/Taipei). Source `91bf36f84bff7ad5251a8414509191c3f39f26ab`, approved v1.0 unchanged at1af80967bbc2fb83224f4725c4fb450889e69c62. **PARTIAL_RTL_MODEL_TB_DRAFT; no hardware acceptance.** Current blocker is actual native Claude HTTP429 session limit, estimated19:20 reset; the task CLI was stopped after the error, exit-1.

Read-only checks completed:

- Main table and effective classes match Option A: buffers preserve previous class; KEEP/opposing/S0 cancel pending transitions. No Algorithm-2 target-class semantics mixed into Main.
- B/S/index widths are23 in production; unsigned32-bit operands are zero-extended before exact thresholds. Independent arithmetic boundary facts include N16,S5m,B93750 and312500 equality KEEP and maximum10*N*B=800million.
- Counters count actual granted-source fire; closing counts include its fire then classify/clear. Visit/quota uses retained class/used context, with windows not independently resetting it. Post-edge class-live uses closing-cycle map consistently with Spec8.4 transfer-before-classification derivation.
- Candidate is isolated from same-edge fire/push/ready; a single shared FCFS selector filters eligible heads by effective class. Shared FIFO/hold/selector/RR/package unchanged, Main context5bits and FCFS/RR1bit; no added stage/bypass/buffer/debug port.
- Abstract model uses class names, unbounded counters, absolute arrival order and opaque context conversion. It was authored by the model agent without reading FAI RTL; manually specified tests constrain the shared interpretation. Codex independently PASS196 reference pytest (103new) and27 strict Verilator configs,0diagnostics.
- Draft TB retains oracle plus independent pin-history class/window/visit accounting, S=sum(B), full105/source/order/conservation, C1 input hold/drain and TB-only responses.18 directed/random cases are present. AST parsing succeeds; **none has run**. Partial runner has196 expected reference count and ALG2-only rejection helpers, but no registered M5 and no finished Main-positive wiring in older scopes.

Failures were retained/repaired at their proper level: structural simulation-build warning fixed by splitting combinational blocks; random model event misses fixed by longer runs with mandatory assertions retained; mutation helper pattern error fixed. Fourteen selected Python model mutants were killed; no RTL mutation or numerical coverage is claimed. Verible default-style conflicts are recorded separately from required strict Verilator passes.

Native root/orchestrator/rtl-coder/two testbench-dev agents all actually returned claude-opus-5-5, with explicit high effort; no fallback implementation by Codex. Original logs, task patch and hashes: .setup-logs/implementation/resume-20261016/m5-fai-main/checkpoint/. Independent lint/model/static evidence: codex-review/ and artifacts/independent/m5/model-review/.

Remaining required evidence: actual M5 cocotb, W64/256 stress, post-change common/FCFS/RR regression, exact-hash primary60, productionW5million over>=3real windows perN, native final func-verifier and Codex independent acceptance. Current functional matrix remains120/180; FAI60 and all PPA NOT_RUN. Prior M1-M4 acceptance is for its recorded source, not this new unverified integration. No new correctness-critical conflict or owner architecture choice identified. Resume task and exact incomplete registry details are in docs/RESUME_CLAUDE.md and docs/phase-5-verification/M5-results.md.
