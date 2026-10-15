# Resume the controlled Claude RTL workflow

Current checkpoint2026-10-15 (Asia/Taipei): after the owner's continuation, the native Phase4/5 and focused functional-verification workflows each ran in a fresh session, then stopped mid-authoring with API safeguards `[reasoning_extraction]`. This is the current blocker; the earlier15:00 weekly-quota reset is historical, not a new availability estimate. Global proxy/auth/model settings are preserved. Two fresh attempts were made; no repeated further probes or Codex replacement author. Interactive Claude execution or repair of the API-side blocker is needed before remaining delegated work.

Approved frozen Spec v1.0:1af80967bbc2fb83224f4725c4fb450889e69c62. Verified M1:d0f2989f20ead8e1866e94e67dfc0ca4d3a0acdb. Verified M2:7febabbb67584c0d5df65e8e77394127abfd8422. FCFS RTL99124df75bf28532760601414c62f4f376fc6b6c is lint-clean but not simulated. FCFS oracle/model checkpoint:7014a1e2ffa87f88050c68351aa6c63fc50ea2df. Preserve this existing repository/toolchain; no new architecture approval is needed.

## Actual M3 checkpoint: PARTIAL_MODEL_UNIT

Claude authored the absolute-time/deque FCFS oracle,17 FCFS unit cases and draft policy-independent traffic generator. Pure pytest scope54 =37 preexisting +17 FCFS; Claude and Codex independent runs each PASS54 with zero failures/errors/skips. These are Python tests, not RTL simulation. Codex found/reproduced a valid-age boundary bug in the first draft (view accepted2^31-1 but commit prematurely advanced/check-failed); Claude fixed the check order and added six cases. Codex's original reproducer now passes. RTL/spec are unchanged by this continuation.

The traffic generator is a partial draft; its producer holds, hashes, reset/measurement/drain behavior and metrics still need integrated tests. Selector/top cocotb, true hardware timestamp-wrap test, TB response scoreboard, M3/M3-primary runner entries, full60 FCFS random runs and final func-verifier acceptance remain NOT_STARTED/NOT_RUN. Existing M2 runner still expects FCFS rejection and must be repaired. M3 remains implemented=false in the runner, so it cannot silently pass. No marker reset or waiver.

## Next assignment: finish M3 cocotb/runner, then independent review

Use this same repository, e.g. interactive Claude Code from its root, and invoke:

```text
/rtl-agent-team:rtl-p5s-func-verify M3-cocotb-resume

Read AGENTS.md, frozen Spec v1.0 and docs/RESUME_CLAUDE.md. Preserve FCFS RTL99124df and tested Python oracle7014a1e. The model age-boundary finding is fixed;54 pure pytest passed. Finish saved verification assignment blocks B-F in .setup-logs/implementation/resume-20261015/repaired-proxy/orchestrator/step2-testbench-dev-prompt.md: review draft traffic_trace.py; build selector/top cocotb N4/8/16, true internal timestamp wrap without new ports, shared hold/no-bypass/full-plus-pop behavior, descriptor/source conservation and TB-only tagged responses; extend strict fail-fast runner M3/M3-primary and update M2 FCFS rejection to positive lint. Reuse intended generation/ready traces across policies, record hashes and actual acceptance separately; distinguish measurement/drain/censored samples. Delegate serial foreground testbench-dev then func-verifier; one writer. Real WSL lint/cocotb and primary20seeds509..528 x100000cycles x3N are required. No skip/warning suppression/waiver/marker reset. Preserve actual XML/logs/config/seeds/diff. Return for Codex independent functional review before RR. Do not rewrite RTL absent a failing reproducer, alter frozen spec/global settings/project status, commit, install heavy dependencies, start RR/FAI, or run PPA.
```

Use invocation-local CLAUDE_CODE_PRINT_BG_WAIT_CEILING_MS=0 for programmatic foreground Agent calls. WSL source scripts/wsl_env.sh and bash scripts/run_verify.sh. Build M3 entries first; current runner deliberately refuses that unimplemented milestone. Do not label seed overrides, lint-only or partial matrices as full acceptance. Complete actual validation before setting plugin verification markers. If the same API safeguard also blocks interactive execution, report the provider error and repair the route/service; do not silently change the approved implementation-agent arrangement.

M4 follows independent FCFS acceptance: pointer0, quantum10/fire-only quota, post-edge occupancy, expiry advances regardless of replacement, held actual-grant context, skip-empty/no bubbles, quantum1 supplement. RR must contain no timestamp storage/counter/selector, and must share the FIFO/output/timing framework and intended traces. Review common/FCFS/RR before FAI. No nine-configuration PPA before integrated functional verification.

## Evidence

Actual native sessions:52c2ef03-8d99-4839-8919-18949e074ccd (rat-p4p5-impl-verify) and d439ab3c-9569-456d-8cf7-4c347a073733 (rtl-p5s-func-verify). Logs/prompts: .setup-logs/implementation/resume-20261015/verify-resume-1/ and verify-focused-1/. Agent-created records: m3-verify-resume/ and m3-verify-resume2/. Consolidated transcripts/patch/hashes/JUnit audit: model-checkpoint/ under the same date directory.

Independent evidence: artifacts/independent/m3/model-review/ contains original48-test JUnit, failing age-boundary reproducer, final54-test JUnit and passing original reproducer. Claude final54-test XML is under m3-verify-resume2/testbench-dev/step1-pytest/. No new synthesis/STA/power or scheduler performance results. No scheduled task or new authentication request.
