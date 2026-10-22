# Controlled N4 descriptor performance follow-up —2026-10-22

Status: **FORMAL TRAINED RUNS IN PROGRESS; no aggregate acceptance yet.** Controls36/36 and
finite3/3 have actual runner PASS/exit0; independent final audit waits for the three trained cases.
The owner approved the
review recommendations; [scope and measurement plan](FOLLOWUP_PLAN_2026-10-22.md).
Final report, its existing dirty manuscript/literature edits and PDF remain untouched/unbuilt.

## What these tests add

The previous180 primary cases measure100k cycles, before Main's W5M classifier changes class.
They establish cold all-High behavior and queueing under shared traffic, not adaptive benefits.
The existing Main production tests cover real classification under predictable low offered load.
This follow-up connects the two with actual trained-state competition, controls that separate
offered load from sink readiness, complete generated-request cohorts, and per-source service gaps.
It does not change the architecture or imply application IPC/slowdown, DRAM bandwidth, full CXL
utilization, a general fairness theorem, worst-case execution time or physical PPA results.

## Implementation and independent review

Existing CLI Claude Code2.1.306 / RTL Agent Team0.14.6 were verified and the focused workflow
`/rtl-agent-team:rtl-p5s-func-verify descriptor-performance-controlled-followup` actually invoked,
requested Opus5.5/medium. Sessionb257b3e2-ae45-498c-a0db-d6edee42dba3 retried429 and exited1
after195.141s with weekly quota exhausted (reset15:00 Asia/Taipei). No native code/PASS claim.
Owner-authorized GPT6.1Sol/high fallback wrote five isolated verification files, froze them, and
Codex independently reviewed actual inputs/outputs, instrument logic, raw evidence and schemas.

Frozen implementation files: `scripts/run_descriptor_followup.py`, `sim/performance/followup.py`,
`sim/performance/test_descriptor_followup.py`, `sim/performance/tests/test_followup.py`,
`sim/performance/README.md`. The thin launcher extends the existing strict run_verify engine;
it does not replace the compile/simulation subprocess flow or alter existing milestone entries.
Existing independent policy oracles, model-free pin/history rules, full105 descriptor scoreboards,
input hold, FIFO/response conservation and state accounting remain active on every real RTL edge.
Performance timestamps/counters come from observed pins and reconstructed history, not model exports.

Parent added `scripts/audit_descriptor_followup.py` and hand-derived statistics tests before
formal scope startup. It independently recomputes histogram statistics without importing the new
instrument or its streaming-statistics helper, and checks whole-population/cohort conservation,
direct latency sum identities, completion-phase matrix, snapshots, eligibility and exact matrices.
All source files were frozen before formal execution; report updates do not change the source manifest.

## Pilot and rejection controls actually executed

Final pilot: **DF-pilot/20261022T012452Z_282**, INFRA_SMOKE_PASS, captured outer processexit0;
43 unit tests and21 actual cocotb simulations, nine strict lint parameter sets, no failure/error/skip.
The21 consist of12 short controls,3 finite4096 batches,6 reduced-W64/256 training cases.
Reduced-window cases are infrastructure-only and production_evidence=false; they are not W5M
evidence or independent new seeds in the final matrix. Source hash manifest matches the final pilot.

Parent reran **73 tests and16 subtests PASS** (43 new verification tests,27 prior recorder/audit
tests,3 independent histogram tests); this is not73 RTL simulation runs. Hand and negative cases
exercise phase carryover/censoring, ready versus wall gap, direct P99 versus stage-P99 sum,
missing population/response, drain timeout, wrong policy/hash/length/schema, nonzero exit,
missing/duplicate/empty matrix, failed-run acceptance and pilot/production mislabeling.

All earlier pilot attempts remain archived. First attempt raw simulations/units passed but its
summary incorrectly advertised milestone acceptance; it is excluded and treated as infrastructure
only by this review. Early attempts1/2 wrote empty outer-exit files: numeric launcher exit NOT_RECORDED,
not assumed0. Attempts3/4 capture actual process0 with JSON. No failed simulation is hidden by
these reporting repairs, and duplicate pilots are not additional independent performance samples.

Evidence root: ignored `.setup-logs/implementation/descriptor-followup-20261022/` contains native
prompt/settings/stream/stderr/exit, fallback prompt/diff/frozen-source manifest, all attempts,
unit JUnit, process commands/exits, parent audits and before/after protected-file snapshots.
No credentials or proprietary libraries/tools are added to Git.

## Metric and timing boundaries

N4, D16, M1, full105; FCFS/POLICY0, RR/POLICY1 quantum10, Main/POLICY2, real production W5M.
Initial3 reset cycles are excluded. Warmup/measurement/drain use a single trace-relative cycle
axis with half-open boundaries. Simulation clock10ns is separate from the25ns synthesis constraint;
report latency in scheduler cycles without silently substituting either for application time.

Counter phases count **events in the phase**. Generation and acceptance cohorts each hold exact
per-source histograms for generation→acceptance, acceptance→fire and directly generation→fire,
including their later drain completions. The3D completion matrix records generation/acceptance/fire
phase crossings. P99 is exact nearest-rank; stage P99s are never added. Cohort mean sums can be
checked because they refer to the same complete request population.

Unlike the old primary boundary-only drain, these new tests stop generation and keep **all**
producer-pending requests active, continue the specified absolute-cycle ready trace, and complete
all FIFOs/responses under a checked timeout. This removes final generated-population censoring
for these finite runs. The measurement-end pending counts/ages remain frozen cut snapshots;
later completion/drain does not turn the measured interval into a steady-state run. Drain-only
acceptance cohorts and warmup carryover remain separate from measurement acceptance cohorts.

FIFO occupancy is accepted−fired pin history sampled pre-edge. Producer backlog is after current
generation/before current acceptance. Mean/max state and nonempty eligible cycles are recorded
per source. Output cycles partition into fire, idle-ready, valid/not-ready sink stall and idle/not-ready.
An eligible FIFO with ready but no fire is an avoidable bubble and fails the test. Successful
slot utilization=fire/cycle; ready-opportunity utilization=fire/ready, with undefined zero denominator.

Service gaps require continuously nonempty FIFO work, not merely producer backlog. Count both
wall slots and sink-ready opportunities. Initial eligible wait and inter-service intervals are
separate; phase boundaries split left-/right-censored intervals, excluded from full-gap statistics.
An observed largest gap is not a proven starvation bound. Warmup logs are periodically trimmed,
unique descriptors use bounded outstanding-tag checking, and completed warmup requests are not
retained as an ever-growing list/set. Finite overload pending queues/histograms still consume memory.

## Formal run identities (not acceptance by their existence)

| Scope | Run ID | Declared runs | Configuration |
| --- | --- | ---: | --- |
| DF-controls |20261022T012724Z_281|36|four cases×seeds509..511×three policies,10k warmup+100k measurement|
| DF-finite |20261022T012724Z_283|3|seed509,4096 requests total,1024 generation cycles,complete drain|
| DF-trained |20261022T012724Z_287|3|seed509,10M real training+100k contention measurement,complete drain|

The three scopes run concurrently, each `-j3 --make-jobs2`; preserve per-job timing and source hashes.
Partial PASS records are not an accepted aggregate. Full scope requires actual strict compilation,
unit/lint/simulation/JUnit, exact cases/params, regenerated intended trace hashes, whole-population
completion and unchanged source manifests. No failed/skipped/incomplete scope is waived.

## Reproduction

```sh
source scripts/wsl_env.sh
PYTHONDONTWRITEBYTECODE=1 python scripts/run_descriptor_followup.py DF-controls -j 3 --make-jobs 2
PYTHONDONTWRITEBYTECODE=1 python scripts/run_descriptor_followup.py DF-finite -j 3 --make-jobs 2
PYTHONDONTWRITEBYTECODE=1 python scripts/run_descriptor_followup.py DF-trained -j 3 --make-jobs 2
python scripts/audit_descriptor_followup.py --runs CONTROLS_RUN_ID FINITE_RUN_ID TRAINED_RUN_ID --output artifacts/performance/FRESH_FOLLOWUP_AUDIT
```

Keep raw histograms/JUnit/logs/versions/configurations in each artifact run. No old primary run
is overwritten or rerun for this task. No SSH, synthesis/STA/power rerun, external workload,
Algorithm-2 expansion, application/gem5 work or Final-report update is performed.
