# Resume Main FAI verification after quota checkpoint

Current2026-10-16 (Asia/Taipei): **M5 PARTIAL_RTL_MODEL_TB_DRAFT**, source `91bf36f84bff7ad5251a8414509191c3f39f26ab`. Do not recreate the repository or redo completed RTL/model authoring. Approved Spec v1.0 remains `1af80967bbc2fb83224f4725c4fb450889e69c62`. M1-M4/C1 acceptance at23f8032 is preserved; current Main integration is unaccepted.

## Current blocker and actual completed work

Native Claude Code2.1.301/plugin0.14.6 sessionf9056d2a-3e38-41e7-814f-31cb921d35c3 actually invoked rat-p4p5-impl-verify, serial orchestrator -> rtl-coder -> testbench-dev(model) -> testbench-dev(cocotb/runner). Actual response fields for root and every agent are claude-opus-5-5; high effort was explicitly configured. No func-verifier yet. A child API returned HTTP429 session limit, reporting **2026-10-16 19:20 Asia/Taipei** reset (estimate, not guaranteed availability). Codex terminated only this task CLI after that error, exit-1, to avoid retries. No current OAuth failure, global settings/service switch or fallback author. No scheduled automation.

- Main RTL: rtl/common/cxl_fai_main_sched.sv, switch_top policy2/FAI_W/context integration and filelists. Native final lint/elaboration clean; Codex independent27 strict Verilator configs,0diagnostics.
- Derivation: docs/phase-3-uarch/fai_main.md (post-edge class-live, closing-cycle map, retained class/used context). No frozen-spec edit.
- Oracle +103 pytest: refc/cxl_model/fai_main_model.py, refc/tests/test_fai_main_model.py, __init__ exports. Claude103 / full196 and independent Codex196 PASS,0failure/error/skip. Python-only evidence.
- Drafts: sim/common/switch_fai_tb.py and sim/switch_top_fai/test_switch_fai.py (18 cases, W64/256,N4/8/16). AST parses, **no cocotb execution**.
- Partial scripts/run_verify.py: reference count196, ALG2-only unsupported list, M5 helper/probe functions. **No registered M5 entry**, no M5-stress/primary/production entry; --list succeeds but omits M5. Earlier milestones' Main positive lint/probe wiring and descriptions still need finishing. No current full M1-M4 rerun is claimed.

## Next native Claude task

The owner explicitly requested saving the checkpoint and waiting for quota recovery. Do not call Claude again during this save-only continuation. No automatic retry is scheduled; resume when the owner requests continuation after availability.

After account availability, use the installed focused workflow, e.g.:

```text
/rtl-agent-team:rtl-p5s-func-verify M5-verify-resume

Read AGENTS.md, frozen specs/CXL_SPEC.md v1.0, docs/RESUME_CLAUDE.md, docs/phase-3-uarch/fai_main.md and saved full requirements .setup-logs/implementation/resume-20261016/m5-fai-main/m5-prompt.txt. Preserve source91bf36f and accepted common/FCFS/RR. Finish the existing18-case Main TB and runner; do not regenerate completed RTL/model. Delegate serial foreground testbench-dev then func-verifier, every Agent model:"opus". If a real failing reproducer needs RTL repair, delegate rtl-coder serially. Codex independently reviews; no parallel writers.

Finish M5 registration, Main strict positive lint/probes and actual196 reference count pins in applicable older scopes, only3 ALG2 XREJECT, preserving all existing checks. Run WSL strict lint/pytest/cocotb N4/8/16,W64/256, diagnose/repair failures without suppressions/skips/xfail/waivers or partial-as-full labels. Reuse unchanged C1 input hold/drain/TB responses. Verify all16 transitions, exact inequalities/widths, closing fire/next-cycle classifications, reset, 10/10 visits, empty classes/no banking, held class/quota through boundaries, within-class FCFS ties/true wrap, full-plus-pop/no bypass/105-bit integrity and measured/drain populations.

Then finish separate long stress, primary60 and production scopes. Primary uses production W5million,N4/8/16,seeds509..528 x100000measuredcycles and exact tracked reviews/evidence/M3-primary-v2-trace-hashes.tsv intended traffic/ready traces. At100k no classification occurs, so matching FCFS is expected and does not prove adaptation. Production requires >=15000000 REAL non-reset cycles (3 complete W5million windows) per N; no time skip/preload/smallerW substitute. Plan bounded memory/timeouts/resources while retaining per-cycle checks. Rerun applicable common/FCFS/RR regressions when shared source/runner changes. Preserve all logs/XML/config/seeds/hashes/metrics/diff and focused M5 report; return for Codex independent review.

No frozen Spec/AGENTS/CLAUDE/global settings/project STATUS/PROGRESS/RESUME/IMPLEMENTATION_RESULTS/Codex review edits, commits/reset/stash/newrepo/heavy installs/Algorithm-2/PPA. Stop and preserve actual partial results on API/quota/model block. No alternate author fallback or retry loop.
```

## Model and tool invocation requirements

Owner requires **Opus5.5/high**, including every agent. Explicitly select the supported route for the existing configured service and --effort high; check ACTUAL assistant response models in root and subagent transcripts. The current supported route was claude/claude-opus-5-5, confirmed by read-only preflight, with invocation-local ANTHROPIC_DEFAULT_OPUS_MODEL set to that route and CLAUDE_CODE_EFFORT_LEVEL=high. Session settings JSON is in the ignored log directory. Do not trust an init banner alone or silently use a default alias mapped elsewhere. Preserve global auth/routing settings. Source scripts/wsl_env.sh for WSL; MSYS_NO_PATHCONV=1 for Git-Bash-launched /mnt/c paths, LF shell wrappers. Long CLI wait ceiling previously used invocation-local CLAUDE_CODE_PRINT_BG_WAIT_CEILING_MS=0.

WSL resource snapshot:14GiB memory available and939GiB build disk free; this is a snapshot, not a long-run PASS. Code AST and runner listing are infrastructure checks only. No FAI cocotb, primary60, production/stress or final verifier ran before quota.

## Evidence and preserved acceptance

- Current logs: .setup-logs/implementation/resume-20261016/m5-fai-main/ (model-preflight, orchestrator, rtl-coder, testbench-dev, codex-review, checkpoint).
- Claude103/196 JUnit: testbench-dev/02.xml /05.xml. Model-only14 selected mutants killed in04-fai-model-mutation-check.log (not RTL mutations or numerical coverage).
- Codex reference JUnit: artifacts/independent/m5/model-review/pytest.xml (196). Strict lint: codex-review/lint/audit.json (27). Complete source hashes/native transcripts/quota text/patch: checkpoint/manifest.json and task-git-diff.patch.
- Prior accepted RR source75270b8; review23f8032. RR60 primary M4-primary/20261016T013811Z_371, FCFS60 primary M3-primary/20261016T014224Z_3877; M4 Codex311 and Q1 Codex195. Those are historical recorded-source passes, not post-M5 full regressions.
- Current functional matrix120/180; Main FAI60 pending. All nine synthesis configurations remain NOT_RUN. Algorithm-2 stays separate; later comparisons follow primary nine. FastX access/library path/pilot profile still pending, no proprietary asset copied.

No new owner architecture decision was discovered. Resume requires account availability, not a new Spec approval.
