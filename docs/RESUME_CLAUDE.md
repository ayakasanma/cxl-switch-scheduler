# Continue after accepted M4 RR verification

Current 2026-10-16 (Asia/Taipei): **M1-M4 complete; C1 closed; independent common/FCFS/RR review accepted.** Verification source `75270b8808946e880ca039a2fa06b629dff32cd8`; frozen Spec v1.0 `1af80967bbc2fb83224f4725c4fb450889e69c62`. No new repository, install, specification freeze or repeated architecture approval is needed.

## Completed evidence

- RR RTL `e727eba`, abstract oracle `d09db33`, new cocotb/runner source75270b8.
- Full M4: Claude311 / independent Codex311 PASS. Supplement Q1: Claude195 / independent Codex195 PASS.
- RR primary `M4-primary/20261016T013811Z_371`:60PASS, N4/8/16 x seeds509..528 x100000cycles,6million measured cycles; tracked FCFS hashes60/60;516 drain-only requests separately complete.
- FCFS primary `M3-primary/20261016T014224Z_3877`:60PASS, allmetrics equal accepted C1 run `20261015T175309Z_4038` except walltime.
- Current M1/M2/M3 PASS183/423/431. No failure/error/skip in final scopes; six FAI XREJECT are negative checks, not tests.
- Reports: docs/phase-5-verification/M4-results.md, reviews/phase-5-verify/M4-functional-verification.md, reviews/phase-4-rtl/codex-common-review.md; complete current statuses in docs/STATUS.md.
- Logs/prompt/stream/transcripts/diff/source hashes and independent raw audit: ignored .setup-logs/implementation/resume-20261016/m4-verify-opus-high-2/.

## Required model and delegation

Owner requires **Claude Opus5.5, high effort**, including every implementation/verification agent. Use native Claude Code with installed RTL Agent Team (observed CLI2.1.301/plugin0.14.6). Specify exact model route and `--effort high`; verify actual assistant response-model fields in root AND each native subagent transcript. A startup banner alone is insufficient. Preserve global auth/model/routing settings; do not silently substitute another model or another author.

During this continuation the global default/aliases pointed elsewhere. Two calls were stopped before tracked edits when the returned model was DeepSeek. A read-only query to the existing proxy's model catalog located the supported full route; the invocation-local model/settings used `claude/claude-opus-5-5`, with ANTHROPIC_DEFAULT_OPUS_MODEL set to that route and CLAUDE_CODE_EFFORT_LEVEL=high. The succeeding root/orchestrator/testbench-dev/func-verifier transcripts all report `claude-opus-5-5`. No global setting was edited or service switched. Re-check the currently configured service/catalog rather than assuming a route forever. The final session completed exit0 with no current API/OAuth/quota blocker.

## Next planned development

The owner-requested RR+cocotb+60-run+common-review scope is complete. Main FAI is the next controlled development milestone under approved Spec v1.0. It has not started in this continuation. Use a focused installed RTL Agent Team implementation/verification skill, serial rtl-coder -> testbench-dev -> func-verifier, then Codex independent review. Read AGENTS/spec/STATUS and retain one shared switch_top/FIFO/output-hold/timing; no pipeline/bypass changes. Main uses the approved four-state previous-effective-class hysteresis, window-local closing-fire counts, quotas preserved across windows and held class/quota context. Independent Python model; real WSL lint/cocotb after milestones. W64/256 stress then production W5million over at least3windows perN. Repair failures before advancing. No full architecture restart or rat-auto-design.

Keep Algorithm-2 as the distinct approved supplement; comparisons follow primary nine completion. FAI60 primary runs remain, so the functional matrix is120/180; all nine synthesis configurations remain NOT_RUN. FastX access/library path and pilot-derived common PPA profile remain later prerequisites. No mutation/formal/coverage/PPA claim, generic gate-marker reset or waived test.
