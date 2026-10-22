# Heavy-host/sparse-host RTL experiment — execution record

## Material Passport

- Origin Skill: experiment-agent; execution of the owner-approved saved plan.
- Origin Date:2026-10-22, Asia/Taipei.
- Verification Status: **PILOT ACCEPTED; formal15 RUNNING, no aggregate acceptance yet**.
- Design: [hog_sparse_plan_v1](HOG_SPARSE_PLAN_2026-10-22.md), commit906ac86.
- Existing evidence is retained, including all losing/negative or incomplete prior attempts.
- Final report remains untouched/unbuilt; no RTL/refc/Spec/PPA changes or SSH.

## Native workflow and authorized fallback

Actual Claude Code2.1.306, enabled RTL Agent Team0.14.6, focused invocation
`/rtl-agent-team:rtl-p5s-func-verify hog-sparse-latency-experiment`, requested
Opus5.5/medium. Sessionba43dac0-d728-4c88-9e91-25be271a795b returned weekly quota429,
child exit1 after248.676s before code changes. Invocation-local model/effort settings were
used; routing/global settings unchanged. No native implementation/PASS is claimed.

Owner-authorized GPT6.1Sol/high fallback /root/sol_hog_sparse was the sole verification-tool
implementation writer and has frozen all five files. Codex owns this record and independent review. Additions are
one strict-runner launcher and four new performance/helper/test/readme files; existing test
code, RTL/models, approved architecture and accepted PPA are protected.

Ignored evidence root `.setup-logs/implementation/hog-sparse-20261022/` preserves prompt,
settings/stream/stderr/numeric exit, plugin/tool versions and source/protection snapshots.
The entry preservation manifest covers348 files, including188 pre-existing dirty Final
manuscript/literature files. Pilot, full runs and independent audit will get separate actual
IDs/exits/results; none are filled in before they execute.

## Planned execution gates

Three-policy W256 seed509 pilot first, then review/freeze; only after that the full N4
productionW5M/three policies/five seeds matrix of15 runs. Every formal run performs10M
real training cycles, two measured sparse profiles and background-on completion guards,
then complete producer/FIFO/response drain. Sparse direct generation-to-fire P99 is the
primary endpoint, with per-source tails, heavy service/backlog and total throughput retained.
Main-versus-FCFS and Main-versus-RR10 are distinct comparisons. No favorable performance
threshold is a correctness PASS condition.

## Actual pilot and formal startup

Focused units26PASS; strict pilot `HS-pilot/20261022T034155Z_369` outerexit0, three strict
lint sets,26 units and three actual RTL simulations PASS, scope gate PASS, identical source
hashes before/after. Independent raw audit3/3PASS and13 intentionally corrupted actual-metric
records rejected; parent pooled-tail unit checks3PASS. Pilot actual nonresetcycles629,217:
training1536,measurement607200,guards6144,drain14337; initial9 resetedges excluded. Repeated
pilot attempts are not extra independent performance samples or production evidence.

Retained first attempt `20261022T033946Z_567` has real simulator PASS and independent raw
audit, but outer shell-exit capture is unreliable because Windows/WSL expanded shell variables.
Its blank outer-exit file means NOT_RECORDED, never assumed0. Corrected Python subprocess
capture saved actual numeric exit0 for units02/pilot02; no RTL/stimulus changes were needed.

Full `HS-main/20261022T034507Z_311` launched2026-10-22 UTC03:45:02, **15 declared runs RUNNING**,
not accepted by partial completion. Concurrent jobs6/each build jobs2, a routine resource
adjustment from the plan's initial three-job estimate: WSL16 logical CPUs/~14GiB available,
pilot~50MiB RSS/process. Stimulus, matrix, virtual clocks and verification unchanged.
All three strict lint sets and26 unit checks pass before simulations. Every production run
must perform full10M training with progress/RSS monitoring; no shortened/preloaded substitute.
Full scope/actual outer exit/raw15 metrics will be audited only after actual completion.

Pilot sensitivity A/B sparse direct P99 cycles: FCFS18/34, RR10 11/18, Main10/23.
This preliminary result is recorded without extrapolating to W5M: Main is faster than FCFS,
while its burst P99 exceeds RR10 here. All policies full measured capacity; negative/mixed
findings are retained. Formal comparison remains pending and may differ.
