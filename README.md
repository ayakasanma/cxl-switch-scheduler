# cxl-scheduler

UIUC ECE509 CXL-inspired Switch Scheduler development environment.

**Spec v1.0 RC1 is ready for review, NOT_APPROVED. FCFS, RR, FAI-inspired and switch RTL remain NOT_STARTED.** Baseline: N=request sources4/8/16, D16 per source, M1, full105 descriptors, equal-cost atomic service and TB-only responses. Nine primary synthesis experiments are NOT_RUN. No scheduler RTL/model/testbench is included. Source reconciliation and earlier report completion claims do not authorize implementation or constitute verification.

Start with [the specification](specs/CXL_SPEC.md), [decisions](specs/DECISIONS.md), [progress tracker](docs/PROGRESS_TRACKER.md), and [project status](docs/STATUS.md). [Architecture review](docs/phase-2-architecture/architecture.md) records confirmed scope and open boundaries. Agent instructions are in [AGENTS.md](AGENTS.md).

[SPEC_REVIEW.md](docs/SPEC_REVIEW.md) maps the user-supplied prior design to RC requirements and separates source provenance, proposed defaults and the remaining Q1–Q3. Original Proposal/Progress Report files are not available locally; the supplied reconciliation request is retained as the source account. Explicit Spec v1.0 approval is still required.

## Reproduce the setup

1. Use this existing checkout for ongoing work; clone only when reproducing on another machine. Do not initialize another project repository during this task.
2. Check the host with `python scripts/check_environment.py --json`. On this Windows machine, `--wsl` also probes the installed Ubuntu distribution. The script does not install software.
3. Install the Claude Code plugin using the official commands in [SETUP.md](docs/SETUP.md). Run the setup and project-init skills through Claude Code, retaining the architecture hold and omitting the sample RTL module.
4. WSL Verilator/cocotb and necessary open-source verification tools are now authorized. Follow [WSL_SETUP.md](docs/WSL_SETUP.md) for pinned installation, environment activation and toolchain-only smoke checks. Scheduler regression still needs approved design inputs.
5. Configure university access separately using [FASTX.md](docs/FASTX.md). The remote runner defaults to a plan; `--execute` is required to contact the host.

[ENVIRONMENT.md](docs/ENVIRONMENT.md) preserves the initial host audit and later updates. [WSL_SETUP.md](docs/WSL_SETUP.md) records the current installation and observed smoke results. Neither claims FastX tools are installed locally or that scheduler verification is complete.

## Directory roles

| Directory | Purpose |
| --- | --- |
| `specs/` | Specification review, decisions, future explicit approval record. |
| `rtl/` | Future approved RTL; currently documentation/templates only. |
| `sim/` | Future simulation/regression artifacts. |
| `refc/` | Future approved reference model. |
| `bfm/` | Reserved bus-functional model space. |
| `syn/` | Synthesis orchestration/templates. |
| `sta/` | PrimeTime analysis templates. |
| `lint/`, `formal/` | Reserved lint/formal verification flows. |
| `scripts/` | Reproducible environment audit and regression/PPA orchestration. |
| `docs/`, `reviews/` | Documentation and future phase review evidence. |

University standard-cell libraries, PDKs, license files, and proprietary executables must stay outside the repository. Remote library paths refer to the university installation; assets are never copied here.

Before implementation, review/resolve Q1–Q3 and proposed RC defaults, then explicitly approve Spec v1.0. Do not reopen the restored cycle-level interface, FIFO/reset, policy or verification requirements as blanket TBDs. Numeric common timing settings follow actual pilots after implementation authorization. No design pipeline is run for this RC task.
