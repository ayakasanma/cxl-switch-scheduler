# Codex independent common-framework review

Reviewer: Codex,2026-10-13 (Asia/Taipei). Authority: approved v1.0 at 1af80967bbc2fb83224f4725c4fb450889e69c62. Scope: completed Claude-authored M1/M2 and October15 partial M3 RTL; no review of unimplemented RR/FAI.

## M1 verdict: PASS_M1

Reviewed package packing, FIFO descriptor/pointer/occupancy and optional timestamp generate branches, abstract Python deque model, independent pin-handshake scoreboard, directed/random tests and fail-fast runner. FIFO ready uses beginning occupancy, simultaneous updates conserve count/order, empty push cannot pop/bypass, sync reset clears control, all105 bits are preserved. TS-disabled elaboration contains no timestamp memory; TS-enabled control contains it. No unused RR bank is asserted as a complete-policy result.

Observed independent strict FIFO lint and complete M1 rerun20261013T004258Z_375:110 tests,13 steps, no failure/error/skip. Failures in earlier runner trials were repaired and retained. No unresolved M1 correctness finding; broader integration/production-policy acceptance remains pending.

## M2 verdict: PASS_M2 (common control only)

Reviewed the final shared hold controller, switch shell and fixture wiring, abstract model, pin-level invariants/scoreboard, directed/random tests and runner. Codex independently ran full M2 at artifacts/implementation/M2/20261013T063859Z_367:367 tests (37 Python +330 cocotb), zero failures/errors/skips; six strict lint configurations pass, no relaxation. Twelve intentional unsupported-policy rejections are separate XREJECT checks with zero simulation tests. Test seeds509..513; N4/8/16, context widths1..6 and FIFO metadata option exercised as documented in docs/phase-5-verification/M2-results.md. M2 source checkpoint: 7febabbb67584c0d5df65e8e77394127abfd8422.

The controller explicitly retains held validity until fire/reset, latches source/context on the first stalled offer and takes data directly from the existing head. Real FIFO integration tests assert the held head stays valid/stable, allow continuing pushes during stalls and verify full-plus-pop refusal, no bypass, next-cycle eligibility and back-to-back transfers. The sim-only fixture reproduces common top wiring without a scheduling policy or new stage. The Python model is deque-based with an optional grant record; additional model-free pin/scoreboard checks prevent agreement alone from hiding a bug.

Correction to prior review: the claimed missing fifo_count_t/ts_t aliases were already present at M1 commit d0f2989 (package lines30-31). That earlier finding was erroneous and is retracted; no alias code or Spec change was needed. The actual held-release/comment follow-ups are now implemented/tested. Non-fire reset/window/counter-clear/empty-visit updates remain allowed as specified; no extra window quota reset is authorized.

## Remaining gate

M3 FCFS RTL is now PARTIAL_RTL_LINT; its independent model/cocotb/runner remain NOT_STARTED. M4 RR/model is NOT_STARTED. switch_top supports FCFS0 at elaboration and still refuses RR/FAI; no baseline switch simulation is claimed. Common-framework acceptance before FAI remains NOT_COMPLETE until FCFS/RR independent models, N4/8/16 integration and required directed/random checks pass. No new correctness-critical Spec contradiction or owner architecture decision found.

M3 must complete actual FCFS functional verification while retaining common timing/storage and update the M2 rejection registry so the supported FCFS branch receives strict positive lint instead of an obsolete rejection expectation. RR/FAl remain explicitly unsupported until their own milestones. M4 must omit all unused timestamp storage/counter/selector, preserve post-edge occupancy and held actual-fire accounting, and verify quantum10/quantum1. No synthesis/STA/power result is implied by M2.

## October15 M3 static review: LINT_ONLY, functional gate open

Partial Claude-authored source99124df75bf28532760601414c62f4f376fc6b6c reviewed by Codex after the repaired-proxy run. Balanced comparator tree has valid-mask propagation and contiguous source ranges; right wins only when valid and left absent or right strictly older by unsigned width-limited subtraction. Ties retain the left, hence smallest source ID. Under the approved outstanding-age half-range bound this matches absolute arrival order. Invalid timestamps do not defeat eligible heads. This reasoning is static review, not a simulated wrap result.

The optional counter resets0 and advances every non-reset edge, including idle/stalls; FIFOs capture its pre-edge value. The same existing FIFO and common hold controller serve FCFS; their files/ports/behavior are unchanged. No extra storage stage, bypass or debug port. The added descriptor-vector type alias has no hardware state and enables standalone-selector strict lint without warning suppression. Independent strict selector/top lint at N4/8/16 passes six configurations; logs/audit artifacts/independent/m3/lint/.

No correctness-critical source contradiction was found in this bounded static review. Functional acceptance is NOT_COMPLETE: no independent FCFS model, producer/response scoreboard, cocotb/real-wrap/random test or primary60-run regression exists. Testbench-dev was interrupted before writing by HTTP429 weekly quota, reported reset2026-10-15 at15:00 Asia/Taipei. func-verifier was not invoked. No marker waiver or failed-test bypass.

Known integration bookkeeping issue: M2 runner still expects FCFS rejection despite its now-supported branch; the next Claude testbench task must update this to positive lint and preserve actual common-control cases and RR/FAI rejection diagnostics. M3's runner entry still correctly refuses unimplemented verification. Historical M1/M2 test counts are not new M3 evidence. Resume verification before RR; common-framework acceptance before FAI remains NOT_COMPLETE. See docs/phase-5-verification/M3-results.md and docs/RESUME_CLAUDE.md.
