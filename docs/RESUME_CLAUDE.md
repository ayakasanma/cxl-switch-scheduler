# Resume M5 long regressions after verified unit checkpoint

Updated2026-10-17 Asia/Taipei. Source `db96961935060fe4ccac686fc9c0fe1b277e38f0`, based on91bf36f/7f8410d. **PARTIAL_UNIT_VERIFIED_LONG_REGRESSIONS_PENDING**. Approved Spec v1.0 remains frozen at1af80967bbc2fb83224f4725c4fb450889e69c62. Existing M1-M4/C1 acceptance preserved. Continue this sole repository; do not recreate setup or completed RTL/model/TB/runner.

## Current state and blocker

Actual native Claude Code2.1.301/plugin0.14.6 invoked `/rtl-agent-team:rtl-p5s-func-verify M5-verify-resume`, root1b78e4d1-9fc8-4c5d-a586-7d28154d2dca -> orchestrator aa9d31f17ce1c4513 -> serial testbench-dev a1c2a5a886e3ed6ef. Actual returned models all claude-opus-5-5, explicit high effort. Preflight read/write/frozen-spec/WSL succeeded. No final func-verifier launched.

After completed unit/smoke jobs the child returned HTTP429/session limit: **resets2026-10-17 08:00 Asia/Taipei** (CLI estimate, not guaranteed availability). Codex stopped only matching task CLI after that error, wrapper4294967295 (Windows -1), not natural success. No current OAuth failure/global service switch/fallback author. No scheduled automation or repeated API quota probe. Resume after the owner requests continuation with account availability.

Actually completed:

- Main unit scope: native M5/20261016T193753Z_5024 and stable-source independent Codex M5/20261016T194435Z_363 each775PASS =196reference+39helper pytest+540cocotb,0failure/error/skip.27strictlint,9probes,3ALG2 expected rejections separate. New source8files; RTL/refc/specs/common helpers unchanged.
- M5 runner registered; earlier M2-M4 Main positive controls/actual collection pins updated; only Algorithm-2 remains rejected. Current M2/M3/M4 lint-only passes, not their full current regressions.
- New stress/primary/production tests and streaming helper implemented; smoke runs labelled INFRA_SMOKE_PASS and never full-scope acceptance. Production N16 smoke300k/2million real cycles passed with0closedwindows;2million measured2856.3cycles/s,49184KiB peak RSS. Other harness speed samples in testbench-dev logs.
- Offline model-only stress planning all16 transitions for30cases; no RTL stress evidence. Initial NameError/import and unjustified per-seed short-profile UP-bin failures preserved with diagnoses. Mandatory directed transitions and all-cycle assertions retained; full stress still requires all16 in every run.

## Next focused native Claude task

Use the installed verification workflow after availability:

```text
/rtl-agent-team:rtl-p5s-func-verify M5-long-regression-resume

PROJECT_ROOT=C:/Users/jay92/Documents/Coding Space/CXL/cxl-scheduler
Read AGENTS.md, frozen specs/CXL_SPEC.md v1.0/APPROVAL/DECISIONS, docs/RESUME_CLAUDE.md, docs/phase-3-uarch/fai_main.md, docs/phase-5-verification/M5-results.md and reviews/phase-4-rtl/codex-fai-main-review.md. Preserve source db96961. M5 UNIT is verified, complete M5 integration is not accepted. Do not regenerate completed RTL/model/TB/runner or repeat architecture setup. Owner authorizes Main POLICY2 only; Algorithm2/FastX/PPA remain out of scope.

Root and ALL agents must be Opus5.5/high. Explicit model:"opus",run_in_background:false on every Agent/Task; no fallback. Native invocation uses route claude/claude-opus-5-5, --effort high and session-local default-Opus/high variables. Codex verifies actual assistant response fields. Preserve global auth/routing/settings. Stop/report actual API/model/quota blockers; do not retry-loop or substitute another implementation author.

Invoke serial final func-verifier on the existing implemented long-regression scopes, not a new testbench authoring task. Recheck preflight/tools/source hashes and registered scopes, then run full M5-stress, M5-primary and M5-production plus relevant full M1/M2/M3/M4/M4-q1 current regressions (the shared runner and full helper collection changed). Preserve original commands/exits/logs/XML/config/seeds/hashes/metrics/diff. Full M5 unit final775PASS already has independent stable-source evidence; repeat only if code/requirements change or a concrete concern needs it. No silently deleted checks, skips/xfail/suppressions/partial-as-full claims. If an actual failing reproducer requires a repair, delegate testbench-dev or rtl-coder serially, then rerun affected scopes and request Codex review. Do not change models to fit incorrect RTL.

Registered scope contracts:
- M5-stress: N4/8/16 x W64/256 x seeds509..513 =30runs; W64 400000/W256 800000 trace cycles each (resets inside explicitly counted); generator cxl-fai-stress-trace-v2. Every-cycle oracle/pin-history/hold/order/105bit/response checks, all16 Main transitions REQUIRED in each run.2hour per-process timeout. Offline oracle planning is not RTL acceptance.
- M5-primary: N4/8/16 x seeds509..528 x100000 measured cycles =60runs, W5million RTL default, exact tracked reviews/evidence/M3-primary-v2-trace-hashes.tsv intended traffic/ready traces. Keep actual acceptance and measured/drain-only populations distinct. AllH before first closing should match FCFS; independent FCFS mirror runs every cycle. No classification/adaptation conclusion from100k.2hour timeout per process.
- M5-production: N4/8/16 x seed509,20000000 REAL non-reset cycles perN =4 complete W5million windows (>=3required). No time skip/internal FAI state deposit/preload/smallerW substitute. Every-cycle oracle+independent checks, streaming/bounded memory, real closing edges/classes/thresholds recorded. Traffic drives H->B_H->L->B_L->H, opposing/KEEP cancellation, held-across and closing-fire boundaries.8hour timeout per process. Production generator v1 remains distinct from primary traffic and smoke.

Plan bounded concurrency from actual resources:16cores/~14GiB available at prior snapshot. Production N16 smoke observed~2856cycles/s under concurrent work, peak~48MiB; a20million run is likely on the order of hours, so plan/preserve long-lived local WSL jobs. Initial recommendation: three production jobs (-j3, --make-jobs2), stress/primary -j8 or another resource-justified bound. Do not run unlimited parallel builds or count shortened smoke as acceptance. Keep source writers serial. Ensure no launched long process is left unreported.

Avoid repeated API-driven polling and overlapping Monitor watches: use one bounded foreground Bash wait / TaskOutput(block=true,timeout up to300000ms) for active jobs, or a single monitor and event wait. Preserve process/exit files; do not repeatedly issue Monitor + status calls while nothing changes. A timeout or partial run is not a PASS.

No commits/reset/stash/newrepo/worktree/heavy installs/global settings/Spec/AGENTS/CLAUDE/project STATUS/PROGRESS/RESUME/IMPLEMENTATION_RESULTS/Codex-review edits. Focused final functional report/traceability under reviews/phase-5-verify and docs/phase-5-verification permitted. Return actual full-scope results for Codex independent acceptance. Current primary matrix120/180; full FAI60 pending, allPPA NOT_RUN.
```

## Model, environment and evidence

Invocation-local settings from .setup-logs/implementation/resume-20261017/m5-verify-resume/session-settings.json select claude/claude-opus-5-5 and high. Set ANTHROPIC_DEFAULT_OPUS_MODEL to that route, CLAUDE_CODE_EFFORT_LEVEL=high, CLAUDE_CODE_PRINT_BG_WAIT_CEILING_MS=0. Do not rely on startup banners. Native CLI has the plugin; WSL's older Claude launcher is not the implementation agent.

EDA runs in Ubuntu WSL using source scripts/wsl_env.sh: Python3.12.3, Verilator5.052, cocotb2.1.0, pytest9.1.1. For native Git Bash use MSYS_NO_PATHCONV=1 with /mnt/c paths and LF wrappers. No reinstall needed. Current tools/source preflight logs, child task prompt, native transcripts, command logs, full patch and hash manifest: .setup-logs/implementation/resume-20261017/m5-verify-resume/; checkpoint/manifest.json and codex-review/independent-m5-final-verdict.json. Detailed failed-run evidence is preserved in testbench-dev/initial-failures/.

Accepted M4 source75270b8/review23f8032 and historical60FCFS/60RR primary remain recorded in STATUS.md. Post-change old full regressions are pending, not inferred from those passes. Algorithm2 supplementary comparisons follow primary nine completion. FastX still needs verified host/account/auth/path/library and pilot constraints; no remote run or proprietary asset copy. No new owner architecture decision is needed.
