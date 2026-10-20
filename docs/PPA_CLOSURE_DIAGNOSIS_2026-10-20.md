# Timing / electrical closure diagnosis —2026-10-20

**DIAGNOSIS_COMPLETE; CLOSURE_OPEN.** This follows the [nine measured configurations](PPA_RESULTS_2026-10-20.md), not a replacement result set. Main N16 still fails setup; all nine retain electrical findings. Frozen Spec, RTL, models, testbench and the original25ns/medium profile remain unchanged. No timing exception, disabled library rule or additional stage is adopted.

## Same-net DC/PT capacitance diagnosis

Codex reconnected with the already owner-approved pinned SSH key and successfully ran DC/PT W-2024.09 on FastX. This login landed on a different backend than the primary sweep; the module/library identity and existing shared-home run files were used. A new probe directory reloaded the **same original FCFS N4 mapped netlist and SDC**, applied the original TT/ForQA/top settings, and ran reports only. Both tool processes exited0, exact completion markers were present, and before/after netlist/SDC SHA256 checks passed. No compile or netlist write occurred in these probes.

The discrepancy is reproduced at the **same driver pins**, with identical library limits. In the reloaded DC check, `actual_max_net_capacitance` / `total_capacitance_max` values are lower than its named CCS receiver-capacitance values; PT's checked load agrees with DC's larger CCS values. This identifies the observed check/report difference, not the original compiler's internal optimization cost model or a complete CCS waveform timing mode:

| Driver pin | Driver | DC checked load fF | DC CCS maximum fF | PT checked load fF | Library limit fF |
| --- | --- | ---: | ---: | ---: | ---: |
| `gen_fifo_2__u_fifo/U2427/Y` | INVX2_RVT | 15.717124 | 17.801981 | 17.801979 | 16 |
| `gen_fifo_2__u_fifo/U2469/Y` | NBUFFX2_RVT | 15.884809 | 17.594511 | 17.594509 | 16 |
| `gen_arrival_ts_arrival_cnt_q_reg_12_/Q` | DFFSSRX1_RVT | 7.758416 | 8.549581 | 8.549581 | 8 |

For U2427, both tools' detailed net reports give17 loads, wire capacitance7.48563fF and maximum receiver-pin capacitance10.3163fF, totaling about17.802fF. This rules out a different fanout/wire-load or16fF limit as the explanation at that pin. The smaller DC checked value is below16; the CCS/PT value exceeds it. The pin-load accounting difference explains these sampled disagreements. This is direct evidence for three pins in one configuration, not a proof that every pin in all nine cases has the same cause or that a particular synthesis switch repairs it.

The baseline re-read reproduces **DC0 vs PT1118 capacitance violations**. Separate diagnostic sensitivity reports temporarily toggled each available variable and restored its original value:

- `timing_library_max_cap_from_lookup_table`: DC and PT.
- `timing_enable_library_max_cap_lookup_table`, `timing_enable_max_cap_precedence`, `timing_max_capacitance_limit_from_library_only`: PT only; not visible in DC.
- `report_capacitance_use_ccs_receiver_model`: both tools.
- `lib_pin_using_cap_from_ccs`, `timing_use_enhanced_capacitance_modeling`: DC only; not visible in PT.

None of these individual trials changes the DC0/PT1118 violation counts. Disabling DC enhanced-capacitance modeling changes its displayed net total to15.7171fF; that is a diagnostic display/model sensitivity, **not a repair or permission to suppress PT checks**. The exact internal control needed to make synthesis optimize against the PT load model is not established. No trial setting was propagated to the primary flow/profile.

Evidence is in local ignored `artifacts/fastx/closure-cap-20261020e/` and `closure-cap-20261020f/`, each with a validated download manifest, tool logs, reports, source hash checks and exact exits. Their remote originals are under `~/cxl/probes/` with matching names. The first attempt, `closure-cap-20261020d`, failed because the probe passed numeric0/1 to a variable requiring literal true/false; its failure/logs are preserved. The repaired fresh probes both succeeded. Attribute-enumeration warnings for unset/unavailable values are retained; no clean-warning claim is made. No library, license or executable was downloaded.

## Main N16 critical path

The owner-authorized **GPT6.1 Sol/high** fallback independently inspected the actual PT/DC paths, mapped connectivity and corresponding RTL. The worst path is FIFO9 read pointer to Main source13 class state: PT arrival25.729298ns, required24.858589ns, slack−0.870709ns. There are32 violated setup checks. No RTL bug follows merely from this timing failure.

| Section of the first PT path | Increment ns |
| --- | ---: |
| FIFO clock-to-Q and timestamp-head read | 0.932283 |
| Shared FCFS oldest-head selector | 20.249199 |
| Common held/unheld grant, head-valid and fire control | 0.776995 |
| Closing S increment | 0.441790 |
| `3*S_close` arithmetic | 2.367185 |
| UP comparison and class/reset/window-closing control | 0.961846 |
| Total arrival | 25.729298 |

The shared selector is **already a balanced four-level tree**. Each level maps a32-bit timestamp subtraction to a ripple chain; the observed first path traverses120 full-adder carry cells across four subtractors. The subtract sections account for18.095890ns, about70.33% of arrival; the complete selector accounts for about78.70%. This is stronger evidence than a generic claim that FAI classification alone is too slow.

The tail uses the closing-cycle `fire` to update S before classifying, exactly as approved Q3 requires. This path does **not** traverse the105-bit descriptor payload mux; it does traverse common grant/valid/fire control. The constant multiply is already strength-reduced in the mapped circuit, so rewriting `3*S` as shifts/adds alone is not evidence of improvement. Existing reports do not establish high fanout as the dominant cause; that requires actual pin transition/load/fanout evidence.

Detailed stage boundaries, mapped port/net connections, raw first path and read hashes are preserved in ignored `.setup-logs/fastx-20261020/closure-sol/`. The independent review made no tracked changes and did not run synthesis. Parent Codex owns the new remote electrical diagnostics.

## Actual isolated high-effort pilot

Codex then used the existing preparation/transfer/`run.sh` flow for one **FCFS N4 PILOT** with `compile -map_effort high`. Every external/library/clock/ForQA/reset condition and DC single-core limit remained the same. Clean export/source commit is `d5d5a2b92a2e345db3e9c1044c81920b56c8b03e`; its RTL/flow hashes match the original baseline. The candidate profile is `saed32-rvt-tt-25ns-forqa-high-pilot-20261020`, canonical SHA256 `cc0eb4afd8c80b9478da9274327e5faff873f46d3f62824737a7dabeb406897c`, status PILOT, not FROZEN.

Both actual DC/PT batches and their wrapper exited0 with exact markers, strict error scans, all mandatory reports and source/result/transfer hashes checked. The applied profile and echoed actual compile command confirm high effort was used. Results:

| FCFS N4 | Cell area, library units | FF | PT setup ns | PT hold ns | PT cap / slew violations |
| --- | ---: | ---: | ---: | ---: | ---: |
| Frozen medium baseline | 103009.393996 | 8856 | +9.860374 | +0.049066 | 1118 /31 |
| High-effort pilot | 103009.393996 | 8856 | +9.860374 | +0.049066 | 1118 /31 |

The emitted mapped Verilog module bodies are byte-identical after excluding generated header comments. Coverage is likewise35712 met /35776 total /0 violated /64 constant-disabled untested. This pilot demonstrates **no measured improvement at FCFS N4**, particularly no electrical repair. It does not prove high effort would have no effect at Main N16; that experiment was not run. High is not adopted and no replacement nine-case sweep is launched on the strength of this unsuccessful electrical pilot.

Raw evidence: ignored `artifacts/fastx/closure-high-pilot-fcfs-n4-20261020/` (83 validated own files) and the matching new FastX `~/cxl/experiments/` directory. Audit: `.setup-logs/fastx-20261020/closure-high-pilot-independent-audit.json`. The reused primary audit has exactly two profile-expectation substitutions for this separate run (PILOT/high instead of FROZEN/medium); its expectation diff is retained alongside it, with all hash/error/structure/area/SDC/coverage checks preserved. No scheduler functional tests were rerun because no RTL/model/TB changed; these EDA checks are not new functional coverage.

Sol/high independently checked the new diagnostic transfers/source hashes, three pin-load samples, sensitivity reports and high-pilot actual High-effort mapping banner, all77 result hashes and83 transfer hashes, mapped module bodies and SDC commands. No review blocker was found; this accepts the evidence and bounded diagnosis, not electrical closure. Its check records are in `.setup-logs/fastx-20261020/closure-sol/`. The task-specific SSH master was closed after collection (`ssh -O exit` returned0; the interactive wrapper ended1, separately from successful EDA commands).

## Common closure sequence and acceptance gates

1. **Completed common-effort experiment:** the isolated FCFS N4 high-effort pilot above did not improve its mapped circuit or electrical results. Retain it as a measured negative result; do not present it as a new accepted common methodology or extrapolate it into an unrun Main N16 result.
2. **Electrical repair candidate:** establish a supported synthesis-side way to optimize against the load model PT actually checks, or conservatively tighten synthesis-only limits with measured justification. Keep the original PT/library limits and common external assumptions. Check representative FIFO/control/arrival nets and every final cap/slew violation; do not lower reporting fidelity or call a setting toggle closure. Any constraint/optimization addition becomes an explicit new common methodology with a new profile/hash and equal treatment of all nine.
3. **If mapping effort is insufficient, target the shared comparator:** preserve the balanced tree,32-bit modular ordering, strict ties and ascending source ID. An equivalent low-bit borrow/MSB comparison or grouped carry implementation is a candidate shared by FCFS and Main at all N. It requires an actual delegated implementation, bitvector equivalence checks, wrap/tie/eligibility tests, lint and the accepted regressions before synthesis. No comparator rewrite has been made here.
4. **Only if still needed, consider Main closing-threshold precomputation:** compute no-fire/fire-to-self/fire-to-other threshold cases from beginning state, then select using the actual fire/grant. Preserve closing-fire inclusion,32-bit unsigned intermediates, S=sum(B), parallel class updates, hold context and next-cycle visibility. This can increase area and synthesis may re-share it; it is a candidate, not a measured improvement. No extra register or altered timing contract is included.
5. **Adopt only after evidence:** evaluate actual area, setup/hold and cap/slew under the proposed common flow, retain all previous failures, then rerun the same nine configurations if the method is selected. No mixed medium/high policy comparison, policy-specific clocks/stages, false/multicycle paths, shortened timestamps, omitted metadata or serialized classification. RTL changes additionally require the project-mandated functional/structural verification before the sweep.

No new correctness-critical Spec contradiction or architecture decision was found. The next choices above are engineering experiments within the existing scope; a policy-specific pipeline or changed cycle contract would need explicit owner architectural approval. Power, supplementary Algorithm-2, equivalence and physical/multicorner signoff remain separate uncompleted work.
