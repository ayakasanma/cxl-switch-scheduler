# Resume the controlled Claude RTL workflow

Current checkpoint: resumed2026-10-15 (Asia/Taipei). Native Claude Code2.1.299 and RTL Agent Team0.14.6 are installed; frozen-spec access, ignored artifact write permission and WSL checks passed. Two fresh native Phase4/5 sessions stopped with API `invalid_request` / `[reasoning_extraction]` before implementation. No RTL/model/test change or new scheduler test resulted. This is not a newly observed quota or login failure; the2026-10-13 reset time is historical.

The user settings currently route Claude requests through a localhost proxy, with custom model mapping and authentication configuration. `claude auth status` reports a logged-in OAuth account, but the invocation also warns that another authentication source takes precedence. No credential values were printed or changed. Codex asked which route to use next: an invocation-only official OAuth route, retain the proxy after the owner repairs it, or interactive Claude execution. Global configuration is preserved. Do not silently reroute, waive verification, or replace Claude with Codex-authored RTL. Logs and clean source/hash/diff evidence: `.setup-logs/implementation/resume-20261015/blocked-checkpoint/`.

M2 remains complete despite the earlier final orchestration API interruption. No recurring/automatic task is scheduled. Reauthentication is not requested absent a real authentication error.

Approved frozen Spec v1.0:1af80967bbc2fb83224f4725c4fb450889e69c62. M1 source:d0f2989f20ead8e1866e94e67dfc0ca4d3a0acdb. Completed M2 source:7febabbb67584c0d5df65e8e77394127abfd8422. Preserve this existing repo and installed WSL/toolchain. No new Spec approval is needed.

## Next controlled assignment: M3 then M4

Read AGENTS.md, approved Spec/APPROVAL, docs/STATUS.md, docs/phase-5-verification/M2-results.md and reviews/phase-4-rtl/codex-common-review.md. The old missing-alias finding is retracted: aliases were already in M1. M2 common control has367-test full verification and independent Codex rerun; all scheduler policies remain unsupported in switch_top.

After Claude availability, invoke installed native workflow:

```text
/rtl-agent-team:rat-p4p5-impl-verify M3-fcfs

Continue in C:\Users\jay92\Documents\Coding Space\CXL\cxl-scheduler. Read docs/RESUME_CLAUDE.md and approved v1.0. Implement M3 only: reusable modular oldest-head selector, conditional32-bit arrival cycle counter, FCFS policy in existing switch_top, independent Python model and actual WSL lint/cocotb tests N4/8/16. Preserve identical common FIFO/output/hold/timing/sink, full105, D16, M1; no extra pipeline/bypass/buffering/debug ports. Verify same-cycle source-ID ties, older-head order, true timestamp wrap by simulation-only internal initialization, reset/stalls/integrity/conservation and TB responses. Use reproducible intended traffic/ready traces for future RR comparison, record backpressure acceptance variation. Update M2's rejection registry: supported FCFS needs strict positive lint, RR/FAI still explicit unsupported until implemented; retain M2 common-control tests. Run milestone checks, repair failures before advancement. One writer, foreground plugin agents, preserve logs/JUnit/config/seed/hash/diff. No spec edits, rat-auto-design, reinitialization, heavy dependencies, commits or PPA. Return after actual M3 tests so Codex reviews before delegating M4.
```

M4 then implements RR with independent model, pointer0, quantum10/fire-only quota, post-edge push/pop occupancy, mandatory expiration advance, stalls preserving actual granted source/context, skip-empty/no bubbles and supplemental quantum1. RR must contain no timestamp bank/cycle counter/oldest selector. Actual N4/8/16 tests gate completion. Full20-seed100000-cycle primary regressions remain required; partial milestone runs must not claim those complete. Review M1-M4 before FAI integration.

Use native CLI foreground/blocking tasks and supported session-local CLAUDE_CODE_PRINT_BG_WAIT_CEILING_MS=0 for programmatic runs; no global permission bypass/settings changes. Actual Linux checks source scripts/wsl_env.sh and use bash scripts/run_verify.sh in WSL. Pure lint, XREJECT, seed override or skipped runs do not count as full functional acceptance. Marker only after actual required checks; no waivers.

Interactive Claude is an available fallback after account availability, from this same repo, using the prompt above. FastX SSH/account/library paths and pilot timing numbers remain later execution prerequisites; no remote/PPA result is claimed.
