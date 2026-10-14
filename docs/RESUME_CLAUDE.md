# Resume the controlled Claude RTL workflow

Current checkpoint2026-10-15 (Asia/Taipei): the owner repaired the localhost proxy and authorized retry without changing global routing. The next real native RTL Agent Team session succeeded in RTL authoring, then stopped with HTTP429 weekly limit during testbench-dev preparation. Reported reset:2026-10-15 at15:00 Asia/Taipei (resetsAt1792047600). This is the CLI's reported estimate, not independently confirmed future availability. No recurring task is scheduled; the owner's earlier preference is to ask Codex to resume when available.

Approved frozen Spec v1.0:1af80967bbc2fb83224f4725c4fb450889e69c62. Verified M1:d0f2989f20ead8e1866e94e67dfc0ca4d3a0acdb. Verified M2:7febabbb67584c0d5df65e8e77394127abfd8422. Partial M3 RTL source:99124df75bf28532760601414c62f4f376fc6b6c. Existing repository/toolchain/global routing preserved. No new architecture approval is needed.

## Actual M3 checkpoint

Claude implemented the reusable cxl_fcfs_sel balanced oldest-head selector, conditional32-bit arrival counter and FCFS POLICY0 in the existing switch_top. Strict selector/top lint N4/8/16 passed, including independent Codex execution. Common FIFO and output hold files are unchanged. The package adds only the flat descriptor type alias desc_vec_t for standalone selector strict lint. No added stage, bypass, buffering or debug port.

M3 is PARTIAL_RTL_LINT, not functionally accepted. Independent model: NOT_STARTED; selector/top simulation and primary regression: NOT_RUN. No FCFS model, traffic generator, cocotb tests, runner extension or 60-run primary regression was written/run. func-verifier was not invoked. RR/FAI remain explicit unsupported policies. Existing M2 runner still incorrectly expects FCFS rejection and MUST be updated before a current M2 full run can pass; old M2 PASS367 evidence is historical and remains valid for its recorded source.

## Next controlled assignment: finish M3 verification, then M4

Read AGENTS.md, approved Spec/APPROVAL, docs/STATUS.md, docs/phase-5-verification/M3-results.md and reviews/phase-4-rtl/codex-common-review.md. Native CLI2.1.299/plugin0.14.6 are installed; verify current availability and spec/tool permissions. Prefer a fresh bounded session that reuses the saved testbench assignment rather than repeating completed RTL authoring:

```text
/rtl-agent-team:rat-p4p5-impl-verify M3-verify-resume

Continue this existing cxl-scheduler repository. Spec v1.0 is frozen at1af8096; M1/M2 passed; M3 RTL at99124df passed strict lint but has NO model/cocotb/primary regression. Read docs/RESUME_CLAUDE.md and reuse .setup-logs/implementation/resume-20261015/repaired-proxy/orchestrator/step2-testbench-dev-prompt.md as the testbench-dev assignment. Delegate serial foreground testbench-dev then func-verifier. Do not rewrite passed RTL unless a failing reproducer reveals a bug; then return a focused fix to rtl-coder. Implement the independent absolute-time/queue Python oracle, reusable intended traffic/ready traces and hashes, TB-only tag responses, real selector/top cocotb N4/8/16 including timestamp wrap, and fail-fast M3/primary runner. Update obsolete M2 FCFS rejection expectations to positive lint. Run actual checks, repair failures and preserve logs/XML/seed/metrics/diff. No warning suppression, skip, waiver or gate-marker reset. Return for Codex independent review before M4. Do not change frozen spec/status/global configuration, commit, install heavy tools, start RR/FAI or run PPA.
```

The saved testbench prompt contains complete directed coverage, metrics, 20seeds509..528 x100000cycles x3N primary scope and foreground/background shell limits. Partial runs must not claim full regression. Use native foreground Agent tasks with invocation-local CLAUDE_CODE_PRINT_BG_WAIT_CEILING_MS=0; WSL source scripts/wsl_env.sh and bash scripts/run_verify.sh. The currently unimplemented M3 runner must fail rather than silently pass.

M4 follows independent FCFS acceptance: RR pointer0, quantum10/fire-only quota, post-edge push/pop occupancy, expiration advance regardless of replacement, stalls retaining actual granted source/context, skip-empty/no bubbles, quantum1 supplement. RR has no timestamp bank/counter/selector. Reuse the same common framework and intended traffic traces; actual acceptance may differ. Review M1-M4 before FAI. Full180-run integrated matrix and all FastX PPA remain pending.

## Evidence and historical blockers

Latest session:c4cabc42-6d6e-4e17-9262-ff68d7de6eaa. Logs, saved agent prompts, lint evidence, archived child transcripts, file hashes and Git patch: .setup-logs/implementation/resume-20261015/repaired-proxy/ and quota-checkpoint/. Actual partial result: docs/phase-5-verification/M3-results.md.

The two earlier October15 reasoning_extraction API stops are superseded by the owner's repair and the successful RTL authoring. Historical October13 quota times are not current estimates. No credentials/global configuration were changed. Plugin verification-marker bookkeeping remains pending actual successful functional verification; no waiver/reset bypass was used.
