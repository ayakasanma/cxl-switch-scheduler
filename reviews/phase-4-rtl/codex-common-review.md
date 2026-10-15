# Codex independent common-framework review

Reviewer: Codex,2026-10-13 (Asia/Taipei). Authority: approved v1.0 at 1af80967bbc2fb83224f4725c4fb450889e69c62. Scope: completed Claude-authored M1/M2 and October15 partial M3 RTL/model; no review of unimplemented RR/FAI.

## M1 verdict: PASS_M1

Reviewed package packing, FIFO descriptor/pointer/occupancy and optional timestamp generate branches, abstract Python deque model, independent pin-handshake scoreboard, directed/random tests and fail-fast runner. FIFO ready uses beginning occupancy, simultaneous updates conserve count/order, empty push cannot pop/bypass, sync reset clears control, all105 bits are preserved. TS-disabled elaboration contains no timestamp memory; TS-enabled control contains it. No unused RR bank is asserted as a complete-policy result.

Observed independent strict FIFO lint and complete M1 rerun20261013T004258Z_375:110 tests,13 steps, no failure/error/skip. Failures in earlier runner trials were repaired and retained. No unresolved M1 correctness finding; broader integration/production-policy acceptance remains pending.

## M2 verdict: PASS_M2 (common control only)

Reviewed the final shared hold controller, switch shell and fixture wiring, abstract model, pin-level invariants/scoreboard, directed/random tests and runner. Codex independently ran full M2 at artifacts/implementation/M2/20261013T063859Z_367:367 tests (37 Python +330 cocotb), zero failures/errors/skips; six strict lint configurations pass, no relaxation. Twelve intentional unsupported-policy rejections are separate XREJECT checks with zero simulation tests. Test seeds509..513; N4/8/16, context widths1..6 and FIFO metadata option exercised as documented in docs/phase-5-verification/M2-results.md. M2 source checkpoint: 7febabbb67584c0d5df65e8e77394127abfd8422.

The controller explicitly retains held validity until fire/reset, latches source/context on the first stalled offer and takes data directly from the existing head. Real FIFO integration tests assert the held head stays valid/stable, allow continuing pushes during stalls and verify full-plus-pop refusal, no bypass, next-cycle eligibility and back-to-back transfers. The sim-only fixture reproduces common top wiring without a scheduling policy or new stage. The Python model is deque-based with an optional grant record; additional model-free pin/scoreboard checks prevent agreement alone from hiding a bug.

Correction to prior review: the claimed missing fifo_count_t/ts_t aliases were already present at M1 commit d0f2989 (package lines30-31). That earlier finding was erroneous and is retracted; no alias code or Spec change was needed. The actual held-release/comment follow-ups are now implemented/tested. Non-fire reset/window/counter-clear/empty-visit updates remain allowed as specified; no extra window quota reset is authorized.

## Remaining gate

M3 is now COMPLETE_M3 and C1 CLOSED after October16 correction/independent reruns (see codex-fcfs-review.md). M4 RR RTL is PARTIAL_RTL_LINT at e727eba, with no model/cocotb yet. switch_top supports FCFS/RR at elaboration and rejects FAI; FCFS simulation accepted, RR functional verification pending. Common-framework acceptance before FAI remains NOT_COMPLETE until FCFS/RR independent models, N4/8/16 integration and required directed/random checks pass. No new correctness-critical Spec contradiction or owner architecture decision found.

M3 must complete actual FCFS functional verification while retaining common timing/storage and update the M2 rejection registry so the supported FCFS branch receives strict positive lint instead of an obsolete rejection expectation. RR/FAl remain explicitly unsupported until their own milestones. M4 must omit all unused timestamp storage/counter/selector, preserve post-edge occupancy and held actual-fire accounting, and verify quantum10/quantum1. No synthesis/STA/power result is implied by M2.

## Historical October15 M3 static review: LINT_ONLY, functional gate open

Partial Claude-authored source99124df75bf28532760601414c62f4f376fc6b6c reviewed by Codex after the repaired-proxy run. Balanced comparator tree has valid-mask propagation and contiguous source ranges; right wins only when valid and left absent or right strictly older by unsigned width-limited subtraction. Ties retain the left, hence smallest source ID. Under the approved outstanding-age half-range bound this matches absolute arrival order. Invalid timestamps do not defeat eligible heads. This reasoning is static review, not a simulated wrap result.

The optional counter resets0 and advances every non-reset edge, including idle/stalls; FIFOs capture its pre-edge value. The same existing FIFO and common hold controller serve FCFS; their files/ports/behavior are unchanged. No extra storage stage, bypass or debug port. The added descriptor-vector type alias has no hardware state and enables standalone-selector strict lint without warning suppression. Independent strict selector/top lint at N4/8/16 passes six configurations; logs/audit artifacts/independent/m3/lint/.

No correctness-critical source contradiction was found in this bounded static review. Functional acceptance is NOT_COMPLETE: no independent FCFS model, producer/response scoreboard, cocotb/real-wrap/random test or primary60-run regression exists. Testbench-dev was interrupted before writing by HTTP429 weekly quota, reported reset2026-10-15 at15:00 Asia/Taipei. func-verifier was not invoked. No marker waiver or failed-test bypass.

Known integration bookkeeping issue: M2 runner still expects FCFS rejection despite its now-supported branch; the next Claude testbench task must update this to positive lint and preserve actual common-control cases and RR/FAI rejection diagnostics. M3's runner entry still correctly refuses unimplemented verification. Historical M1/M2 test counts are not new M3 evidence. Resume verification before RR; common-framework acceptance before FAI remains NOT_COMPLETE. See docs/phase-5-verification/M3-results.md and docs/RESUME_CLAUDE.md.

## Current M3 model review: PARTIAL_MODEL_UNIT, RTL acceptance pending

Claude model checkpoint7014a1e2ffa87f88050c68351aa6c63fc50ea2df reviewed by Codex. FCFS order comes from unbounded absolute push-edge times and source ID in deque heads; modular timestamps are separate storage observations and do not determine oracle selection. The model composes reviewed common queue/hold behavior. Reset/deposit controls and held grant rules are explicit. No RTL/spec or common FIFO/output change in this continuation.

Found/repaired model bug: commit initially advanced edge_index before the environment check. At allowed age2^31-1, view permitted a fire while commit incorrectly raised at2^31. Codex reproduced this failure independently. Claude moved the check before incrementing and added six regression cases. Claude and independent Codex final JUnit each contain54 tests (37 existing +17 FCFS),0 failure/error/skip; the original failing diagnostic now passes. Failure/fix evidence is retained in artifacts/independent/m3/model-review/ and archived native sessions. No unresolved version of this model finding remains.

Traffic generator is a draft with policy-independent seed/config inputs and a canonical hash; no integration acceptance is claimed for its producer/reset/drain behavior, tag responses or metrics. No cocotb selector/top/wrap/random run, primary60 FCFS matrix, M3 runner extension, M2 registry fix or final func-verifier acceptance exists. Two fresh native plugin workflows stopped in API safeguards reasoning_extraction after partial authoring; global settings unchanged and no Codex replacement RTL. The prior agent's no-pytest summary was inaccurate:48 tests ran before the model fix,54 after it. Current documentation corrects that distinction.

Common-framework gate before FAI remains NOT_COMPLETE. Next task is actual Claude cocotb/runner development and execution, then Codex independent functional review before RR. No new architecture decision, hardware performance/PPA result or verification waiver.

## Current M3 functional checkpoint: REVIEW_CHANGES_REQUIRED

Source7a81dc0182aef4df59ca5449688c38b45828e893 includes Claude M3 cocotb/runner work. Native func-verifier actually ran; raw372-test rerun and60 FCFS primary runs pass, independently audited by Codex. However independent diagnostic M3-review-boundary/20261015T101752Z_358 fails the Spec4 producer-hold assertion at measurement/drain transition. This is open C1 in reviews/phase-4-rtl/codex-fcfs-review.md. Fix pending input preservation, unconditional input pin hold checks and drain-only accept accounting, then rerun before RR. No RTL/spec/common-control change or demonstrated RTL mismatch. Raw passes are provisional and do not close the common-framework gate before FAI. Reported Claude session-limit reset2026-10-15 at21:40 Asia/Taipei; no waiver/fallback author. No owner architecture decision needed.

## 2026-10-16 M3 acceptance

C1 CLOSED at source07d12ca5b8e997d93a49c20c54c08b2bb55e9f9e: Codex full M3 PASS392, original boundary diagnostic PASS1, all60 corrected primary traces/measurement/accounting audited. Detailed verdict in codex-fcfs-review.md. M3 COMPLETE; M4 RR is next, and the full common-framework gate before FAI remains pending M4. No RTL/spec/model/generator change in the C1 repair.

## 2026-10-16 M4 RTL static review: PARTIAL_RTL_LINT

Reviewed partial RR sourcee727ebaae310a2a039ee2592f564f894f9668c2a. Shared FIFO/hold/FCFS selector unchanged. RR candidate is circular first valid from pointer and independent of same-edge handshake; only actualfire updates ptr/used, post-edge occupancy includes accepted replacement, expiry always advances. Actual held source accounting is used even when candidate changes. Q10/Q1 widths and power-of-two wrap reviewed. No new correctness-critical Spec contradiction found; this is static reasoning, not RR functional acceptance.

Codex independently PASS15 strict Verilator configs (RR standalone/top,N4/8/16,Q10/Q1 andFCFS controls), logs artifacts/independent/m4/lint/. Claude structural logs show absent RR timestamp bank/counter/oldest selector with FCFS-present control, and generated FCFS C++ equality vs preceding source. Scope/Verible style limitations in M4-results.md. The API stopped after rtl-coder and before model/testbench; root summary saying no lint was wrong. RR model/cocotb/primary60/final func-verifier NOT_RUN, current rejection registry stale. Common-framework gate before FAI remains NOT_COMPLETE; next task focused Claude M4 verification.

## 2026-10-16 RR model checkpoint: PARTIAL_MODEL_UNIT

Claude sourced09db3330ff8d59f4a1735d905ac3243b9e0efca adds independent abstract Turn/poll oracle +39model pytest. Codex read it and independently PASS93total reference pytest,0failure/error/skip; Claude RR-only PASS39. Closed-form preloaded drain and randomized service/conservation tests supplement directed turn/quota/replacement/held cases. No timestamp logic in RR model. RTL e727eba unchanged; no RR cocotb/runner/primary60 yet. This is model-unit acceptance only, not hardware signoff. HTTP429 session limit interrupted the actual testbench-dev workflow after these tests (reported2026-10-16 06:30 Asia/Taipei). Preserve current model and complete RR verification before the full common gate/FAI; no new architecture decision. Detailed evidence in M4-results.md.
