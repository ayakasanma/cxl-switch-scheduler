# Experiment backlog

What is still unrun, why it matters, and what it costs. Ordered so that each step
either unlocks the next one or closes a gap a reviewer already raised.

Measured basis for every estimate below: one W5M model job with full accounting takes
2.27 h alone and about 0.45 h per job at seven parallel processes; one Main W5M RTL job
takes 1.76–2.1 h and two run concurrently. Both were measured on 2026-11-03/04.

## P0 — required before any confirmation claim

### 1. Re-freeze the campaign cost model

The frozen plan still says 600 confirmation jobs cost 26 h. The process-parallel pilot
measured 45 h. Rewrite the cost table and the hard caps from the measured numbers, then
create a new freeze receipt. Nothing downstream should start before this, because the
old budget would be breached mid-campaign.

Steps: update the cost section with measured per-job and per-wave times → state the new
caps → issue a receipt that pins the plan hash → record it in `docs/DEVELOPMENT_REPORT.md`.

### 2. Re-run A3 with a clean source freeze

The four Main W5M anchors passed and matched the model, but three files were edited while
the run was in flight, so its source-stability gate failed. Re-run the same four jobs
with no concurrent edits and no source changes.

Cost: 4.3 h wall at two concurrent jobs. Acceptance: source hash identical before and
after, all four jobs PASS, G-EQ against the model at the same job specification.

### 3. Confirmation campaign, seeds 7401–7420

Question: does CGOF beat Main on the role-switch and multi-window tails across twenty
held-out seeds, with the frozen three-contrast Holm procedure?

600 model jobs at seven processes ≈ 45 h, plus the two A4 Main RTL anchors for seed 7401
(3.5 h) and the per-seed audit (0.5 h each). `scripts/analyze_dynamic_role_switch.py`
produces the verdicts; it already refuses incomplete cohorts and excluded seeds.

Steps: freeze → run seed 7401 model plus A4 RTL → G-EQ → release the remaining nineteen
seeds one at a time → audit each → aggregate → report.

## P1 — closes a reviewer gap

### 4. Under- and over-load pairs on W5M RTL

The capacity-absorption argument currently rests on a twenty-seed model result: zero
completion penalty under load, about +834 cycles when overloaded. Only the near-load
point has RTL evidence.

Design: mixed/isolated pairs at `profile=under` and `profile=over`, W5M, N4, D16, three
policies, five seeds. Cost: 60 model jobs at five processes ≈ 6 h, then 20 RTL anchors
≈ 18 h. Acceptance: the mixed-minus-isolated completion gap keeps the same sign and
magnitude bucket as the model result.

### 5. CGOF gate-level power

FCFS, RR10 and Main have SAIF-based power; CGOF has none. Without it the area argument
is complete but the power argument is empty.

Design: three seeds at N4, CGOF 1:1 and 2:1, PrimePower with the same activity harness
used for the existing three policies. Also emit the `1:1` netlist with the unused
classifier registers pruned so the area claim can quote both numbers.

Cost: roughly one day of EDA time on the FastX machine, plus half a day to wire the SAIF
flow. Acceptance: power per policy with the activity file and its hash recorded.

### 6. Latency recovery and larger N

`latency_recovery` was never defined for the closed-loop buffer experiments, and N8/N16
have PPA data but no finite-Heavy latency runs.

Design: define recovery as the cycle count from a role switch until the switched-in
source's P99 returns to its steady-state band, then measure it at W5M for Main and CGOF.
For N8/N16, run the multi-window case at five seeds. Cost: about 8 h model plus 20 h RTL.

### 7. RTL drain evidence

Every RTL anchor so far ends with an empty queue at the cut, so the cleanup path has
never been exercised in hardware. Two pilot model jobs did show a two-cycle cleanup.

Design: one W5M anchor per policy configured so requests remain queued at the cut, then
assert the cleanup drains them and that the accounting still balances. Cost: 3 jobs,
about 6 h. Acceptance: `drain_cycles > 0` with conservation intact.

## P2 — system level, keep as a stated limitation

### 8. End-to-end memory and application impact

Everything here measures the switch boundary: cycles from generation to fire. CXL.mem
round-trip latency, DRAM bank conflicts and application slowdown need a different
simulator. Doing it properly means porting the scheduler into CXL-DMSim or gem5 and
re-running a workload suite; that is a separate project, and the current report should
keep saying so.

## Order of execution

1. Re-freeze the cost model (step 1) — half a day, unblocks everything.
2. Clean A3 re-run (step 2) — 4.3 h, can run overnight.
3. Confirmation campaign (step 3) — two days of wall time at seven processes.
4. Under/over RTL (step 4) and drain anchors (step 7) — one day each, independent.
5. Power (step 5) and latency recovery (step 6) — need the FastX machine.
6. System level (step 8) — only if the report needs it.

## How to run each item today

These are the commands that exist right now. Where a step needs a flag this repository
does not have yet, that is stated instead of a command that would fail.

### Ready to run

Clean A3 re-run (P0-2). Start it and leave the tree alone until it finishes; the run
fails its own source-stability check if anything in `scripts/`, `sim/` or `rtl/` changes
while it is in flight.

```bash
source scripts/wsl_env.sh
python -B scripts/run_dynamic_role_switch_a3.py --production --jobs 2
```

Model side of the under/over comparison (P1-4) reuses the diagnosis model directly, one
job per call:

```bash
python -B scripts/cgof_diagnosis_model.py --job job.json --output result.json --policy "CGOF(2:1)"
```

Statistics and seed audit (P0-3), once a cohort of 60 result files exists:

```bash
python -B scripts/analyze_dynamic_role_switch.py --results results/*.json --output report.json
```

Field-by-field comparison of any two result sets (used by G-EQ):

```bash
python -B scripts/compare_diagnosis_results.py --pairs pairs.json \
    --exclude wall_s=runtime --output compare.json
```

### Needs a small change first

Confirmation cohort (P0-3). `run_dynamic_role_switch_pilot.py` deliberately refuses any
seed other than 7301, so the campaign needs a `--seeds` path that accepts the frozen
7401–7420 list while still rejecting 7291, 7301 and 9901. Add the flag, run one seed,
audit it, then continue.

Under/over RTL (P1-4). `run_rtl_diagnosis.py` already takes `--profile under|over`, so
the RTL half runs today:

```bash
python -B scripts/run_rtl_diagnosis.py --production-reviewed --mode finite-heavy \
  --policy both --seed 7301 --window 5000000 --windows 4 --heavy-work 17500000 \
  --profile over --heavy-sources 0 --jobs 2 --make-jobs 1
```

The model half does not: the pilot runner hardcodes `profile="near"` in its matrix. Add
a profile argument before starting, otherwise the two halves will not describe the same
load point.

Drain anchor (P1-7). No configuration today leaves work queued at the cut, because the
active loop stops exactly when the Heavy burst completes and the queue has drained.
Reaching `drain_cycles > 0` needs either a larger `heavy_work` with the same active cap
or an explicit cut-with-backlog mode in the accounting generator.

Power (P1-5). `scripts/export_power_vectors.py` and `syn/` hold the existing FastX flow
for FCFS, RR10 and Main. CGOF needs its own vector export and a PrimePower run; nothing
in the current scripts does that, so this item starts with wiring, not running.

Latency recovery and N8/N16 (P1-6). `latency_recovery` has no definition in code yet.
Defining it means adding a post-switch window comparison to the accounting module; N8
and N16 need the diagnosis harness parameterised beyond its current N4 assumption.
