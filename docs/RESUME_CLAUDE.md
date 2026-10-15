# Resume the controlled Claude RTL workflow

Current2026-10-16 (Asia/Taipei): M3 COMPLETE, C1 CLOSED. M4 status PARTIAL_RTL_LINT: RR RTL drafted/lint-clean ate727ebaae310a2a039ee2592f564f894f9668c2a, not functionally verified. Two native M4 orchestrator sessions stopped on API safeguards; the second stopped AFTER rtl-coder completed, BEFORE testbench-dev. No current quota estimate or login failure is inferred. Owner already reauthenticated successfully earlier this turn. Global model/auth/routing configuration preserved. Interactive Claude execution was requested for the remaining focused task; no Codex replacement author or automated retry loop.

Frozen Spec v1.0:1af80967bbc2fb83224f4725c4fb450889e69c62. Accepted M3 C1 correction07d12ca5b8e997d93a49c20c54c08b2bb55e9f9e, accepted review6bbc4bf8594f1c3d91419193a66b8f8c90b6082c. Independent M3 PASS392 and unchanged original C1 diagnostic PASS1; corrected60 FCFS runs/hash/accounting accepted. M4 partial details: docs/phase-5-verification/M4-results.md.

## Next: M4 model/cocotb/runner verification, preserve completed RTL

From this same existing repository in interactive Claude Code:

```text
/rtl-agent-team:rtl-p5s-func-verify M4-verify-resume

Read AGENTS.md, approved Spec v1.0 and docs/RESUME_CLAUDE.md. M3/C1 accepted. Preserve partial RR RTLe727eba and common FIFO/output/timing/FCFS. RR pointer0/quantum10/post-edge occupancy and actual held-fire accounting are implemented and lint-clean, but no RR oracle/tests/runner exist. Delegate serial foreground testbench-dev then func-verifier; one writer. Use the saved M4 assignment .setup-logs/implementation/resume-20261016/m4-rr-1/m4-prompt.txt for full requirements, adapting the now-completed RTL step.

Build an independent abstract Python RR oracle, actual N4/8/16,Q10/Q1 cocotb and model-free conservation/order/descriptor/source checks. Cover reset0, exact successful-fire quota, empty skipping/no bubbles, full-plus-pop refusal, post-edge replacement retention versus expiry, candidate changes during stalls charged to actual held source, one/all active/empty cases and single-source quota renewal. Keep always-active C1 input pin hold and separate drain-only accounting/TB responses. Use shared switch_top/FIFO/hold framework, no unused RR timestamps/counter/oldest selector; structural absence checks need FCFS-present controls.

Update existing runner: FCFS/RR strict positive lint, only six FAI XREJECT, add fail-fast M4/M4-primary (and explicit Q1 supplement). Keep M1/M2/M3 valid. Run real WSL lint/pytest/cocotb and relevant FCFS regression, then60 RR primary runs (20seeds509..528x100000cyclesxN4/8/16) with EXACT tracked reviews/evidence/M3-primary-v2-trace-hashes.tsv intended traces. Actual acceptance may differ; record measured/drain populations, waits, generation delay, source service and hash separately. No profile retuning/suppression/skip/xfail/waiver/marker reset or partial-as-full reporting. Preserve all logs/XML/config/seeds/metrics/diff; actual failures must be fixed before advancement. Source scripts/wsl_env.sh and bash scripts/run_verify.sh.

Return focused M4 results/review for Codex independent common/FCFS/RR review before FAI. Do not rewrite RTL absent a failing reproducer, edit frozen Spec/global settings/status/Codex reviews, commit/reset/stash/newrepo/install heavy dependencies/start FAI/PPA. No Codex replacement author if blocked. No new architecture approval required.
```

Current runner is stale: M2/M3 still expect RR rejection and M4 is implemented=false. The lint-only M3 trial after adding RR consequently FAILed at RR-rejection entries; it is not a scheduler simulation failure and must not be waived. Fix registry as above before current full suites. Previous accepted FCFS evidence is for its recorded source. Claude's structural comparison found generated FCFS models byte-identical at N4/8/16; no post-M4 functional regression yet.

## Evidence and tool limits

Native M4 sessions bd7aa1c9-1b09-414b-adb6-2d33cdbbc476 (no worker) and eff8d1e2-84d7-4f02-b864-a2b60de09c70 (rtl-coder completed, then API reasoning_extraction). Copies/transcripts/patch/hashes: .setup-logs/implementation/resume-20261016/m4-rr-2/checkpoint/. Child lint/structural logs: m4-rr-2/rtl-coder/. Parent summary claiming no lint was inaccurate; actual child logs/Codex15 strict Verilator configs pass. Verible default style exits1 on project naming conflicts including preexisting L_ conventions; not claimed PASS.

Codex lint: artifacts/independent/m4/lint/. RR structure logs cover Q10N4/8/16 and Q1N4/16, absent arrival counter/ts bank/FCFS selector, present RR/descriptor/hold; FCFS metadata control present. Model/cocotb/60-run RR/final func-verifier NOT_STARTED/NOT_RUN. FAI stress/production/PPA/FastX scheduler NOT_RUN; later remote access inputs pending. No scheduled automation, credential workaround or new approval question.
