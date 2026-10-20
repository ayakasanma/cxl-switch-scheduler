# FastX synthesis / STA execution record

Updated2026-10-20 (Asia/Taipei). **PILOTS_EXECUTED; PRIMARY_NINE_NOT_RUN.** This is actual commercial-tool evidence, separate from functional acceptance. The approved Spec remains `1af80967`; accepted functional RTL remains `cefbbb0` with acceptance `3006b23`. No RTL, reference model, testbench or frozen specification was changed for these experiments.

## Access and source

The owner authorized SSH execution and confirmed the observed host-key fingerprint. Strict verification is enabled with a task-specific pinned key; authentication succeeded. No password is saved in the repository, task files, prompts or logs. The existing remote `~/cxl` was empty before import; no existing project was overwritten. Source snapshot `83cec17c56c84d9442bb95c7e7332cb8e254129c` was uploaded into a new directory under `~/cxl/imports/`. All150 exported checksum entries were verified remotely. All148 original local tracked-file hashes were independently checked unchanged before preparing the sweep.

Actual module `Synopsys_x86-64/2024` loads. DC and PT both identify as W-2024.09 and have executed real linked scheduler commands. VCS, ICC2, Fusion Compiler and Formality executable paths resolve, which does not establish their licenses or completed project runs. The existing SAED32 RVT library is readable on the host; SHA256 `844d4474c02f771189fef1f57130f1fa9115760b1bb5cd235feedce86f434094`. The library itself, licenses and proprietary executables remain on FastX.

## Observed library and pilot methodology

Library `saed32rvt_tt0p78v25c`, operating condition `tt0p78v25c` (0.78V,25C). Linked DC and PT unit reports establish1ns time and1fF capacitance units. The measured reference `INVX1_RVT/A` capacitance is0.664207fF, giving a pilot FO4 output load of2.656828fF.

Both initial pilots use the library-supplied `ForQA` wire-load model in `top` mode, with DC automatic model selection disabled. This is a QA wire-load estimate, not extracted layout parasitics. Same setup/hold uncertainty0.1/0.05ns, I/O min/max delays0/2ns, input and clock transition0.1ns, FO4 output load, standard `compile`, one DC core, complete switch boundary and normally timed synchronous reset. No false/multicycle paths or case-analysis exceptions. Only the pilot clock and requested N/policy differ; these two pilots are **not** a common-profile comparison.

## Actual initial results

| Pilot | Clock ns | Total cell area (library units) | FF cells | DC worst setup slack ns | PT setup/hold | PT electrical-rule violations |
| --- | ---: | ---: | ---: | ---: | --- | --- |
| FCFS N4 | 10 | 104530.954213 | 8856 | See raw timing report; no negative paths | No negative paths |1196 max-capacitance;31 max-transition |
| Main N16, production W5,000,000 | 20 | 443608.615210 |35773 |+0.62 rounded in QOR | No negative paths |4634 max-capacitance;0 max-transition |

Mapped storage, policy logic and common hold controller are included; macro/black-box area is zero. Cell area is combinational plus noncombinational area. The separate net-estimated area is excluded from the cell-area comparison. `report_area` cell-instance totals can include hierarchical instances; QOR leaf and hierarchy counts must be reconciled instead of equating them blindly. Logical storage bits are not asserted to equal optimized/duplicated mapped FF counts.

FCFS31 slew violations are real, not report rounding: worst required0.107692ns versus actual0.109245ns. DC did not flag the additional PT capacitance violations; both tool reports are retained. There is no electrical-rule closure or signoff acceptance. An actual incremental `compile -incremental_mapping -only_design_rule` trial did not remove the31 slew violations. A separate0.09ns global-transition trial was rejected because its0.1ns input-transition assumption is inconsistent and it increased violations; it is not the selected methodology. A legacy DC lookup-table-capacitance variable probe did not resolve the discrepancy. No policy-specific RTL optimization was made.

PT FCFS coverage has64 untested checks: setup and hold at the32 timestamp FF D pins, all explicitly `constant_disabled`. The mapped cells' constant D pins coexist with timed synchronous control pins; the raw disable-timing report identifies the affected arcs. Main N16 has zero untested checks. Neither a rounded100percent label nor the process exit alone establishes complete coverage. A supplementary pilot diagnostic initially requested a nonexistent cell and produced a captured SEL-005 error; a corrected fresh PT run without that incorrect diagnostic completed for both original netlists. That original failed diagnostic is preserved, not counted as a clean run.

## Runner preparation and review

The installed native RTL Agent Team `testbench-dev` agent actually ran with requested `claude/claude-opus-5-5`, high effort; inspected inference records are `claude-opus-5-5`. It authored the local export/preparation flow and DC/PT templates, with fake-tool/stub tests on Windows and WSL. Those local tests are infrastructure evidence only. Codex owns authentication, remote execution and independent report review. No conflicting file writers or global service-setting changes.

The first generated runner failed at its over-strict `dc_shell -version` preflight: this installation prints a valid version but returns1. Native revision2 repaired version handling, units and precision. Its actual probe completed DC but the wrapper found an initialization string echoed by `dc_shell -f` as a false-positive failure. Native revision3 prevents that echoed result, preserves strict error scans and requires real timing-path records; it also fixes PT's implicit negative-slack-only report filter. Original failures remain preserved. All three native invocations exited0, with263 actual inference records exclusively `claude-opus-5-5` and explicit high effort. Codex then added an explicit common DC single-core limit in the orchestration Tcl and reran36 infrastructure tests: Windows28PASS/8 platform skips, WSL28PASS/8 platform skips. An independent union audit confirms all36 unique tests actually executed in at least one environment.

The complete final `run.sh` wrapper then executed a25ns FCFS N4 pilot: DC/PT exit0, all markers/mandatory reports/result hashes checked, cell area103009.393996, sequential8856, PT worst setup+9.860374ns/hold+0.049066ns, exact coverage0violated/64constant-disabled-untested. Its PT electrical-rule findings are1118 max-capacitance and31 max-transition violations. This validates execution, not electrical-rule closure. Evidence: `artifacts/fastx/runner-syn-fcfs-n4-wrapper-c/`.

The25ns common measurement profile is now frozen in `syn/profiles/saed32-rvt-tt-25ns-forqa-v1.json`, derived from the successful20ns Main N16 pilot with margin and the complete25ns FCFS wrapper run. It fixes the same TT library/hash, uncertainties, normally timed I/O/reset, transitions, observed FO4 load, ForQA/top wire-load estimate and compile-medium/single-core method for all nine. This is a reproducible comparative synthesis measurement profile with **OPEN electrical-rule findings**, not accepted timing/electrical signoff. The nine-case sweep has not yet started at this checkpoint. Power is NOT_RUN: no actual workload activity-annotation/capability flow has been established. Algorithm-2, formal equivalence and physical implementation are not completed by these pilots.

An additional zero-interconnect sensitivity trial executed DC but its PT counterpart rejected the unsupported `set_zero_interconnect_delay_mode` command. That attempted alternate methodology was not adopted or mixed into the primary comparison; ForQA remains the common fixed methodology. No constraints were disabled to hide reported violations.

## Evidence locations

Raw own reports/netlists/SDCs and validated transfer/hash manifests are in ignored `artifacts/fastx/`: `pilot-fcfs-n4-20261020a`, `pilot-main-n16-dc-20261020a`, `pilot-fcfs-pt-reviewed`, `pilot-main-pt-reviewed`, the original diagnostic attempts and `design-rule-20261020a/b`. Native prompts, response streams, model records, commands/exits, test failures/repairs and full diffs are under ignored `.setup-logs/fastx-20261020/native/`. Task-only remote command/exit manifests and source-upload checks are under `.setup-logs/fastx-20261020/remote/`. Remote experiment directories are new children of `~/cxl/experiments/` or `~/cxl/probes/`; the original uploaded source stays intact.

No primary-nine area/STA/power acceptance is claimed until the common flow has run and its reports have been independently reviewed.
