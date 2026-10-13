# Codex independent common-framework review

Reviewer: Codex,2026-10-13 (Asia/Taipei). Authority: approved v1.0 at 1af80967bbc2fb83224f4725c4fb450889e69c62. Scope: actual Claude-authored M1 and partial M2; not a review of unimplemented FCFS/RR/FAI.

## M1 verdict: PASS_M1

Reviewed package packing, FIFO descriptor/pointer/occupancy and optional timestamp generate branches, abstract Python deque model, independent pin-handshake scoreboard, directed/random tests and fail-fast runner. FIFO ready uses beginning occupancy, simultaneous updates conserve count/order, empty push cannot pop/bypass, sync reset clears control, all105 bits are preserved. TS-disabled elaboration contains no timestamp memory; TS-enabled control contains it. No unused RR bank is asserted as a complete-policy result.

Observed independent strict FIFO lint and complete M1 rerun20261013T004258Z_375:110 tests,13 steps, no failure/error/skip. Failures in earlier runner trials were repaired and retained. No unresolved M1 correctness finding; broader integration/production-policy acceptance remains pending.

## M2 verdict: INCOMPLETE / NOT_FUNCTIONALLY_VERIFIED

One common hold controller and one switch shell preserve common FIFO/output organization without a new output stage. Held source/context selects the existing head, so data stability relies on the invariant that the selected FIFO cannot pop until common fire. Strict hold lint N4/8/16 PASS; no hold functional tests or policy integration exist.

Required follow-ups for Claude:

1. switch_top references fifo_count_t and ts_t but cxl_sched_pkg currently defines neither. Finish those aliases/width bindings or use approved explicit widths, then verify top elaboration and explicit unsupported-policy rejection. This is partial code caused by the quota interruption, not a conflicting Spec decision.
2. Add directed/independent cocotb tests for candidate source/context changes during stalls, ongoing input pushes, fire-only pops, reset, no extra selection delay and multi-cycle hold across future classification boundaries. Validate the selected-head-valid invariant and release only on fire/reset. Current held_d=stall relies on that invariant; tests/documentation must make it explicit before M2 acceptance.
3. Clarify the policy-slot comments: fire-only quota consumption/count increment does not forbid approved reset, window classification/counter clear or empty-visit renewal. The current 'updates happen only on fire' wording is too broad for Q1-Q3/FAI, even though no FAI policy code exists.
4. Complete FCFS/RR with independent models and N4/8/16 tests, including wrap/quotas/replacement stalls, before claiming a common architecture is ready for FAI.

Full common-framework review before FAI: NOT_COMPLETE. No new correctness-critical Spec contradiction or owner architecture choice found. Retained age<2^31/reset/packing/measurement defaults still apply; any future pipeline/bypass/buffering change needs explicit approval.
