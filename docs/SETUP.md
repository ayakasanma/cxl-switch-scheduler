# RTL Agent Team setup and reproduction

The official source is [babyworm/rtl-agent-team](https://github.com/babyworm/rtl-agent-team). This setup uses the documented Claude Code CLI installation path:

```powershell
claude plugin marketplace add babyworm/rtl-agent-team
claude plugin install rtl-agent-team
claude plugin list --json
```

Observed installation on 2026-10-13 (Asia/Taipei): `rtl-agent-team@rtl-agent-marketplace`, version `0.14.6`, user scope, enabled. Marketplace source revision: `56c02875d77bd7b6d44fe9c5acd27d7d03f34b12`. Claude Code version: `2.1.289`. Verify the installed version on reproduction; the marketplace's latest release may differ. Do not silently claim that a newer plugin has the same behavior.

The source/cache lives in the user's Claude plugin directories, outside this repository. The plugin is not vendored. No optional SystemVerilog LSP plugin or other marketplace plugin was installed by this task.

## Run the required skills through Claude Code

From the repository root:

```powershell
claude
```

In the Claude Code session:

```text
/rtl-agent-team:rat-setup
/rtl-agent-team:rat-init-project
```

Retain the constraints in `AGENTS.md` and project `CLAUDE.md`: audit first, defer dependency installation, no global rule deployment in this setup run, no design/implementation workflow, and omit the generic `rtl/include/template_module.sv` that the initializer normally offers. The directories, guides, rules, generic filelist/Makefile templates, and EDA wrappers are environment scaffolding. Their example top-module names, tool preferences, and coverage thresholds are not approved scheduler requirements.

Initial print-mode attempts for both skills failed before execution because Claude's OAuth session was expired. The user reauthenticated, and the attempts were retried. `docs/ENVIRONMENT.md` and `docs/STATUS.md` record the final observed outcomes. Raw session logs are local and ignored under `.setup-logs/`; they are not portable configuration or project verification.

If authentication expires in a future run, use `claude auth login --claudeai` and complete the browser sign-in. `claude auth status` alone was insufficient evidence of a usable session in the initial attempt.

The final `rat-setup` audit completed with verdict NOT READY and no installs. Project initialization deployed its scaffolding, but its optional diagram fallback was blocked: Claude's automatic approval review classified `.claude/rules/diagram-rules.md` as sensitive, and the noninteractive session had no approval surface. The blocked write was not retried or bypassed. The exact proposed file is [diagram-rules.pending.md](diagram-rules.pending.md). To finish that optional step, run `claude` interactively in the repository, request deployment of those exact contents to `.claude/rules/diagram-rules.md`, and approve the sensitive-file write there. The scope is docs/reviews diagram guidance only; no global convention change or RTL generation is needed. The initial skill's empty result and exit 0 do not establish full initialization completion.

## Installation and configuration choices

No dependency installation was authorized by the audit. The official [rat-setup skill](https://github.com/babyworm/rtl-agent-team/blob/56c02875d77bd7b6d44fe9c5acd27d7d03f34b12/skills/rat-setup/SKILL.md) requires an opt-in before installs or configuration changes. Its exact policy says: "ask the user before installing anything or changing configuration".

The choices to resolve before any installation are:

| Prompt | Choice required |
| --- | --- |
| Q1: required tools | Local install, user-run system install, Docker, or skip. Missing required tools leave the full pipeline NOT READY. |
| Q2: recommended/optional tools | Select individual tools or none: jq, Yosys/SymbiYosys, slang-server, Icarus, GTKWave, and other audit findings. |
| Q2b: commercial environment | Confirm detected local tools or supply a valid local setup command; FastX's module must not be treated as a local command. |
| Q2c: target library | Existing `.lib` path or skip for plugin Liberty configuration. FastX's `.db` is a separate DC/PT setting; no `.lib` path is known. |
| Q3: global conventions | Yes/no to writing global Claude rules and a diagram block. Project-local rules suffice for this repository. |
| Q4: test dependencies | Yes/no to a managed venv containing pytest, cocotb, cocotb-bus, numpy, and hjson. |

SystemC and a CDC tool are required by the plugin's full pipeline audit but their relevance to this scheduler's approved scope remains unresolved. Heavy SystemC/CDC, Docker, cloud, and unrelated EDA installations remain deferred. Choose and validate a supported runtime/simulator/cocotb combination before pinning working dependencies. Do not install into the machine's Anaconda environment automatically.

## Reproduction checks

- `python scripts/check_environment.py --json`
- `python scripts/check_environment.py --json --wsl` on this Windows host.
- `claude plugin list --json`
- `python scripts/remote_eda.py preflight --config scripts/fastx.config.local.json` after local configuration exists: plan only.
- `git status --short --branch`

These are environment checks. They do not establish scheduler correctness, PPA, or successful university synthesis/STA.

The generated `rat_config.json` and `config.mk` currently contain no local EDA executable or library paths. `cdc: structural` is the plugin's built-in wrapper preference, not an installed CDC signoff tool. Re-run official configuration generation after an approved toolchain change; keep connection credentials/private machine overrides in ignored local configuration.
