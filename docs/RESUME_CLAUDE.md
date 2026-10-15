# Resume the controlled Claude RTL workflow

Current2026-10-16 (Asia/Taipei): C1 CLOSED and M3 COMPLETE at07d12ca5b8e997d93a49c20c54c08b2bb55e9f9e. Owner reauthenticated after the initial failed OAuth attempt. Native session65bc0850-526f-4996-bcac-e271a535cb2e completed rtl-p5s-func-verify with serial testbench-dev/func-verifier, exit0. No current auth/quota blocker inferred; historical logs retained. Existing repo and global routing/toolchain preserved.

Frozen approved Spec v1.0:1af80967bbc2fb83224f4725c4fb450889e69c62. M1 d0f2989, M2 7febabb, FCFS RTL99124df, oracle7014a1e. C1 corrected testbench07d12ca now preserves pending input across drain and separately accounts drain-only accepts. Codex independently reran M3 PASS392 and unchanged original diagnostic PASS1, audited all60 primary hashes/measurement stats and516 separately completed drain-only requests. Detailed accepted review: reviews/phase-4-rtl/codex-fcfs-review.md.

## Next assignment M4 RR

Invoke /rtl-agent-team:rat-p4p5-impl-verify M4-rr in this same repository. Verify current CLI/plugin/frozen-spec/tool access. Use serial foreground rtl-coder, testbench-dev, func-verifier; one writer. Implement only RR in shared switch_top, no duplicated common FIFO/hold/timing/storage and no new pipeline/bypass/buffering. RR has no timestamp bank/counter/oldest selector. Pointer0, primary quantum10 successful fires; circular skip-empty/no bubbles, post-edge push/pop occupancy, expiration advance regardless replacement, stalls retain actual granted source/turn context without consuming quota. Quantum1 separately verified. Independent abstract Python RR oracle, actual N4/8/16 WSL strict lint/cocotb and full20seed x100000cycle matrix, same intended traffic/ready hashes as reviews/evidence/M3-primary-v2-trace-hashes.tsv, correct measured/drain populations and TB tag responses. Maintain C1 input hold checker in all policy harness use.

Update negative policy registry when RR supported: FCFS/RR strict positive lint; only FAI variants remain explicit unsupported. Preserve FCFS meaningful checks; do not silently suppress warnings, skip, waive or label partial runs full. Save prompts/logs/config/seeds/XML/metrics/diff and focused M4 reports; no Spec/global setup edits, commits/reset/stash/newrepo/heavy installs/FAI/PPA. Actual failures gate advancement. Return for Codex independent common/FCFS/RR review before FAI. M4 authorized; no new Spec approval needed.

Use native foreground Agent calls, invocation-local CLAUDE_CODE_PRINT_BG_WAIT_CEILING_MS=0 and existing WSL source scripts/wsl_env.sh / bash scripts/run_verify.sh. Preserve actual evidence and report new blockers. Do not replace blocked Claude with Codex-authored RTL. FastX scheduler/PPA remains NOT_RUN with connection/library inputs pending.

## Current evidence

Codex M3/20261015T175123Z_363 PASS392; original diagnostic M3-review-boundary/20261015T175123Z_362 PASS1. Claude verifier M3/20261015T175152Z_1799 PASS392 and primary/20261015T175309Z_4038 PASS60, testbench primary/20261015T174542Z_2220 PASS60. Run IDs are UTC; execution date locally October16. Native transcripts/diff/hash manifest and independent audit: .setup-logs/implementation/resume-20261016/c1-repair-2/. Prior failures retained; no new PPA or measured coverage/mutation claim.
