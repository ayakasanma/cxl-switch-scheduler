# Resume the controlled Claude RTL workflow

Current blocker: Claude Code API HTTP429 account session limit, reported reset2026-10-13 at11:20am Asia/Taipei. Both programmatic and interactive work need an available Claude account. Reauthentication succeeded earlier; this is not an authentication failure. No automatic recurring task has been scheduled.

Frozen approved Spec v1.0: 1af80967bbc2fb83224f4725c4fb450889e69c62. Verified M1 source: d0f2989f20ead8e1866e94e67dfc0ca4d3a0acdb. Working tree intentionally retains incomplete M2 files; preserve them. No additional Spec approval is needed for the existing bounded implementation scope.

## Interactive continuation after account availability

Open a terminal in C:\Users\jay92\Documents\Coding Space\CXL\cxl-scheduler and start claude (or resume session7c5ab510-95cc-42e3-8e4c-d7681740377a). Enter:

```text
/rtl-agent-team:rat-p4p5-impl-verify resume controlled-common-fcfs-rr

Read docs/RESUME_CLAUDE.md, docs/IMPLEMENTATION_RESULTS.md, reviews/phase-4-rtl/codex-common-review.md and the original .setup-logs/implementation/m1-m4-prompt.txt. Approved frozen Spec v1.0 is 1af80967bbc2fb83224f4725c4fb450889e69c62. M1 is verified/committed; preserve existing partial M2. Complete M2 aliases/shared output/top and real WSL Verilator lint+cocotb before proceeding. Then serial FCFS/model and RR/model, N4/8/16, exact approved105/D16/M1 timing and common framework. One writer at a time, foreground/blocking agents, preserve commands/config/seed/logs/JUnit/Git diff, stop and repair failures. No frozen-spec edits, reinitialization, rat-auto-design, heavy dependencies, commits or PPA sweep. Stop before FAI integration so Codex independently reviews actual common/FCFS/RR evidence. No verification waiver or marker before actual checks pass.
```

Use installed WSL profile via scripts/wsl_env.sh; fail-fast runner is scripts/run_verify.sh. Do not silently use generic make lint, which ignores errors. A programmatic continuation may set supported invocation-local CLAUDE_CODE_PRINT_BG_WAIT_CEILING_MS=0 and wait for foreground completion; the initial default600s background ceiling already caused an interruption. No global settings need changing.

Return to Codex with the actual task completion/log path for independent review. FCFS/RR/FAI/PPA remain unrun until that work executes. FastX SSH/account/authentication/library paths remain later execution inputs; common clock/profile values are derived from real pilots, not a new arbitrary Spec question.
