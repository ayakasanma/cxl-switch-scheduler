# CXL Scheduler agent instructions

## Current scope and approval gate

This UIUC ECE509 project is a CXL-inspired switch scheduler study. The architecture is under review. Read `specs/CXL_SPEC.md`, `specs/DECISIONS.md`, and `docs/STATUS.md` before making project changes.

- Work is currently limited to environment setup, specification scaffolding, and reproducible tool orchestration.
- Do not implement FCFS, RR, FAI, switch RTL, reference algorithms, scheduler testbenches, or architecture-specific constraints before explicit human specification approval.
- Do not invoke `rat-auto-design` or implementation skills during this setup task.
- Do not infer approval from installed tools, project templates, a setup marker, or an unrelated smoke test.
- Record explicit approval in `specs/APPROVAL.md` only after the user approves the architecture; use the format in `docs/FASTX.md`. Never fabricate the approver or date.
- Keep every RTL implementation item `NOT_STARTED` until implementation is explicitly authorized. Unknown design choices remain `TBD` or `PENDING`.

## Repository and tool boundaries

- Preserve existing files and user configuration. Never reset another repository or overwrite user templates.
- Keep RTL Agent Team directory conventions. `scripts/` holds reproducible regression/PPA orchestration; `sta/` holds PrimeTime scripts.
- Use the installed Claude Code plugin for `/rtl-agent-team:rat-setup` and `/rtl-agent-team:rat-init-project`. Do not silently recreate a skill invocation outside Claude Code.
- Read `docs/ENVIRONMENT.md` for the observed host/tool split. Windows, Git Bash, WSL, and FastX are distinct execution environments.
- Missing dependencies require an explicit installation choice. No system-wide installs, heavy SystemC/CDC dependencies, Docker images, cloud services, or unrelated EDA packages without permission.
- Keep absolute machine paths and connection details in ignored local configuration. Do not place private credentials in tracked files.
- Never copy university cell libraries, PDKs, license files, or proprietary EDA executables into this repository. Library paths point to files already present on FastX.
- Do not guess SSH hosts/users, disable host-key verification, or claim FastX access without a successful invocation.

## Verification and evidence

- For this setup, validate script syntax, missing-config errors, dry runs, Git exclusions, and the absence of implemented RTL. These checks are infrastructure checks, not functional RTL verification.
- After future approved RTL changes, require lint, a meaningful unit/reference-model test, simulation regression, and applicable assertions/formal/CDC checks. Document missing tools and waivers; do not mark unrun checks PASS.
- For synthesis/STA, preserve command, source revision, configuration, tool/module versions, selected library corner, logs, exit status, timing constraints, and reports. Check tool-reported errors as well as process status.
- State whether results are observed locally, verified remotely, provided by the user, or pending. The user reports a standalone registered-adder DC/PT smoke test on FastX; it is not a scheduler result.
- Do not report area, delay, power, fairness, throughput, coverage, or completed milestones without inspectable evidence from this project.

## Collaboration

Keep changes focused and reproducible. Use project-local virtual environments for Python dependencies when approved. Keep generated reports and temporary session logs out of Git. Stop after the scaffolding is ready and await specification approval.
