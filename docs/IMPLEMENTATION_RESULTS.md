# Controlled RTL execution results

Date2026-10-13 (Asia/Taipei). Frozen approved v1.0: 1af80967bbc2fb83224f4725c4fb450889e69c62. Verified M1 source commit: d0f2989f20ead8e1866e94e67dfc0ca4d3a0acdb. This reports actual bounded work, not completion of the full four-milestone assignment.

## Agent execution

Native Claude Code2.1.289, installed/enabled RTL Agent Team0.14.6. A real preflight read frozen Spec/APPROVAL/AGENTS, confirmed revision, wrote an ignored probe and ran WSL setup_wsl.sh --check, exit0/no permission denial. Skills and plugin agents were present in the runtime.

Actually invoked /rtl-agent-team:rat-p4p5-impl-verify. The uarch-to-verify-orchestrator delegated serial rtl-coder and testbench-dev work, adapting generic C/SystemC/CDC requirements to approved Python/cocotb/synchronous-reset/full-FIFO scope. No rat-auto-design, architecture restart, concurrent conflicting writers or remote run. Codex authored approval/contract/review/checkpoint documents, independently read RTL/models/evidence and ran checks; Claude authored RTL, models, tests and runner.

The first background run hit the native CLI600s wait ceiling during M1-test authoring, leaving partial work. Logs were archived and continuation used supported session-local CLAUDE_CODE_PRINT_BG_WAIT_CEILING_MS=0 plus foreground agent calls. No global settings or permission bypass was used. Later M2 rtl-coder was terminated by API HTTP429: session limit, reset11:20am Asia/Taipei. CLI exit1. Implementation stopped; Codex did not replace Claude RTL authorship.

## M1 completed

- Exact105-bit descriptor package, opaque per-source D16 FIFO, synchronous active-low control reset, beginning-occupancy readiness, full-plus-pop refuses input, no bypass, correct simultaneous push/pop.
- Optional timestamp storage is generate-controlled; disabled bank absent and enabled bank present in the generated simulator model. This verifies the FIFO option; a complete RR design is not implemented yet.
- Independent abstract deque model and separate DUT-pin conservation/order scoreboard, directed reset/full/wrap/integrity cases and randomized FIFO traffic.
- Fail-fast WSL verification runner checks tool exits, lint diagnostics, nonempty JUnit, expected test counts, errors/failures/skips and requested base seed. Undefined/unimplemented milestones fail, lint-only/seed-override runs do not count as full acceptance. Generated builds live on Linux cache; logs/XML/config/commands persist in ignored artifacts.

Full verified scope: two strict lint configurations,20 pure-Python tests,9 cocotb cases x two metadata settings x five seeds509..513 =90 cocotb tests.13 steps,110 tests per full run; zero failures/errors/skips, no lint/simulation-warning relaxation.

| Full run | Executor | Result |
| --- | --- | --- |
| M1/20261013T003227Z_1378 | Claude testbench-dev, final strengthened tests | PASS110 |
| M1/20261013T003337Z_385 | Claude orchestrator separate rerun | PASS110 |
| M1/20261013T004258Z_375 | Codex independent rerun | PASS110 |

Paths above are under artifacts/implementation/. Each run preserves config.json, versions.txt, commands.txt, summary.json, JUnit and logs. These are repeated checks of the same110-test scope, not330 distinct tests. Codex also directly passed TS_EN0/1 strict lint under artifacts/independent/m1.

## Trial failures and deliberate negative checks

First trial M1/20261013T002704Z_372 failed strict lint: overriding already-default DEPTH/DESC_W/TS_W left package constants unused. Claude removed redundant overrides while preserving/exporting baseline values; no warning suppression or RTL semantic change.

Second trial M1/20261013T002733Z_352 reached cocotb but all9 cases per setting failed before simulation activity on a seed assertion. Cocotb derives per-test seeds from the base seed; the harness incorrectly equated them. Claude uses the configured base for reproducible local RNG and records the framework-derived test seed separately; XML verifies the requested base seed. Final tests exercise actual hardware cycles.

A deliberately failing temporary pytest fixture proved fail-fast propagation: one failure, downstream steps NOT_RUN, exit1. The fixture was removed. Invalid/unimplemented/invalid-seed invocations were rejected. Mutated RTL copies outside rtl/ were used to verify sensitivity; a descriptor-MSB-dropping mutation initially survived the random subtest because a small serial filled Tag, leaving its upper bits untoggled. Claude randomized the full descriptor while reserving only Tag[23:0] for the serial, reran sensitivity, then reran the original full M1 successfully. Actual mutation logs/commands remain under artifacts/implementation/M1. The isolated manual mutation builds used warnings-nonfatal (-Wno-fatal) to exercise deliberate defects; they are diagnostics, not acceptance evidence. Required full M1 builds remain strict with no relaxation. No mutation was copied into project RTL, no required failure was waived.

## M2 partial only

Preserved cxl_out_hold.sv, switch_top.sv, filelist_switch.f and the common-filelist append. Codex strict lint of hold controller N4/8/16 exits0 without warnings; logs artifacts/independent/m2/lint-hold-n4.log, lint-hold-n8.log, lint-hold-n16.log. No M2 cocotb run exists. The switch shell references missing fifo_count_t/ts_t aliases and all policy branches explicitly fail until implemented. It is incomplete and intentionally not in the verified M1 commit. Review findings/next tests are in reviews/phase-4-rtl/codex-common-review.md.

M3 FCFS/model, M4 RR/model, FAI variants, integrated responses, full120 FCFS/RR random runs, all180 primary runs and FAI stress/production windows are NOT_STARTED/NOT_RUN. No full common-framework acceptance before FAI is claimed. No synthesis/STA/power/area/fairness/throughput result exists.

## Evidence preservation and reproduction

.setup-logs/implementation contains preflight and implementation/resume prompts, CLI streams/stderr/exits and archived child transcripts. rate-limit-checkpoint contains complete changed-file inventory/hashes and tracked/untracked Git patch. m1-evidence is a live capture near the milestone transition and includes an early M2 hold file; it is not treated as a pure M1 source checkpoint. The authoritative pure M1 checkpoint is Git commit above, with original Claude-authored common filelist staged separately while leaving partial M2 unchanged in the working tree.

Reproduce on installed WSL: source scripts/wsl_env.sh, then bash scripts/run_verify.sh M1. Acceptance runs without seed/lint-only overrides. Current partial common-filelist adds the uninstantiated hold module; the FIFO test scope remains identical. Preserve actual output/exit/JUnit before reporting.

Next required milestone is Claude M2 completion and real hold/top verification, then serial FCFS and RR. Account availability and future FastX connection/library inputs are execution prerequisites; no new owner architecture decision is required by current review.

The cocotb wheel prints its compile-time Python3.12.12 banner; the installed/selected WSL interpreter and shared runtime remain3.12.3. The prior embedded-runtime check and explanation are preserved in docs/WSL_SETUP.md; no Python upgrade was installed or inferred from the banner.
