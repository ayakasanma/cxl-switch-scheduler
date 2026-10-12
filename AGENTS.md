# CXL Scheduler agent instructions

## Current scope and approval gate

This UIUC ECE509 project is a CXL-inspired switch scheduler study. Read `specs/CXL_SPEC.md` v1.0 RC1, `specs/DECISIONS.md`, `docs/SPEC_REVIEW.md`, `docs/PROGRESS_TRACKER.md`, and `docs/STATUS.md`. Baseline confirmations and prior cycle-level requirements are reconciled into a release candidate; the full specification and implementation remain unapproved.

- Current work is documentation reconciliation and preparation/review of Spec v1.0 RC in this existing repository. No new project repository or implementation is authorized.
- Do not implement FCFS, RR, FAI, switch RTL, reference algorithms, scheduler testbenches, or architecture-specific constraints before explicit human specification approval.
- Do not invoke `rat-auto-design` or implementation skills during this setup task.
- Do not infer approval from installed tools, project templates, a setup marker, or an unrelated smoke test.
- Record explicit approval in `specs/APPROVAL.md` only after the user approves the architecture; use the format in `docs/FASTX.md`. Never fabricate the approver or date.
- Keep every RTL implementation item `NOT_STARTED` until implementation is explicitly authorized. Use the five provenance/review categories in `specs/DECISIONS.md`; do not restore blanket TBDs for N/D/M, FIFO handshakes, reset kind, timestamp rules, quotas, FAI thresholds, Python reference models or specified experiments.
- The primary baseline is N=request sources4/8/16, D16, M1, full105 descriptor, equal-cost atomic service, RR quantum10 and main FAI W5,000,000 with10/10 class quotas. Responses/tag matching are TB-only. Q1–Q3 and proposed defaults remain for explicit RC review.
- Prior report completion claims are not project evidence; local FCFS/RR/FAI/switch implementation and verification/PPA remain unstarted/unrun. Original reports are unavailable locally; distinguish their user-supplied summary from independent primary-source inspection.

## Repository and tool boundaries

- Preserve existing files and user configuration. Never reset another repository or overwrite user templates.
- Keep RTL Agent Team directory conventions. `scripts/` holds reproducible regression/PPA orchestration; `sta/` holds PrimeTime scripts.
- Use the installed Claude Code plugin for `/rtl-agent-team:rat-setup` and `/rtl-agent-team:rat-init-project`. Do not silently recreate a skill invocation outside Claude Code.
- Read `docs/ENVIRONMENT.md` for the observed host/tool split. Windows, Git Bash, WSL, and FastX are distinct execution environments.
- The user explicitly approved installing Verilator, cocotb, and necessary open-source verification/build tools in Ubuntu WSL on 2026-10-13. Proceed with compatible pinned versions, essential WSL package prerequisites, lint tooling, and isolated Python dependencies without asking again. This does not authorize Windows system-wide changes, heavy SystemC/CDC dependencies, Docker images, cloud services, or unrelated EDA packages.
- Keep absolute machine paths and connection details in ignored local configuration. Do not place private credentials in tracked files.
- Never copy university cell libraries, PDKs, license files, or proprietary EDA executables into this repository. Library paths point to files already present on FastX.
- Primary synthesis/STA is FastX Design Compiler/PrimeTime with SAED32, not a NanGate45/TSMC28 proxy. Do not apply the plugin's hardcoded NAND2 area conversion as a project metric.
- RC requirements override plugin defaults: single clock/synchronous active-low reset, independent Python reference models, complete common FIFO storage and policy state in PPA. Do not impose mandatory extra output staging, SRAM macros, C11/DPI-C or numerical coverage defaults. Never blackbox FIFOs or include unused RR timestamps in a claimed primary comparison.
- Do not guess SSH hosts/users, disable host-key verification, or claim FastX access without a successful invocation.

## Verification and evidence

- For this setup, validate script syntax, missing-config errors, dry runs, Git exclusions, and the absence of implemented RTL. These checks are infrastructure checks, not functional RTL verification.
- A generic temporary toolchain-only HDL/cocotb fixture may validate lint, compilation, and simulator/VPI operation. Keep it outside project RTL/scheduler testbench directories, with generated files in ignored artifacts or a WSL cache. It must implement no scheduler features and must not change scheduler verification/PPA status to complete.
- After future approved RTL changes, require lint, a meaningful unit/reference-model test, simulation regression, and applicable assertions/formal/CDC checks. Document missing tools and waivers; do not mark unrun checks PASS.
- For synthesis/STA, preserve command, source revision, configuration, tool/module versions, selected library corner, logs, exit status, timing constraints, and reports. Check tool-reported errors as well as process status.
- State whether results are observed locally, verified remotely, provided by the user, or pending. The user reports a standalone registered-adder DC/PT smoke test on FastX; it is not a scheduler result.
- Do not report area, delay, power, fairness, throughput, coverage, or completed milestones without inspectable evidence from this project.

## Collaboration

Keep changes focused and reproducible. Use a project-dedicated isolated Python environment; under WSL it may live in the user's Linux home for Linux filesystem performance. Tool release sources and caches remain outside the repository; use release archives instead of creating another project checkout. Keep generated reports and temporary session logs out of Git. Stop after the requested specification synchronization and environment work, and await resolution of major ambiguities plus explicit specification approval.
