# cxl-scheduler

UIUC ECE509 CXL-inspired Switch Scheduler development environment.

**Specification Review v0.2 is under review. FCFS, RR, FAI-inspired, and switch RTL are NOT_STARTED.** The confirmed baseline uses full105-bit descriptors, M=1, and TB-only response tracking. Compare the three policies at N=4,8,16: nine synthesis experiments, all NOT_RUN. No scheduler RTL, reference algorithm, or scheduler testbench is included. Environment setup does not authorize implementation.

Start with [the specification](specs/CXL_SPEC.md), [decisions](specs/DECISIONS.md), [progress tracker](docs/PROGRESS_TRACKER.md), and [project status](docs/STATUS.md). [Architecture review](docs/phase-2-architecture/architecture.md) records confirmed scope and open boundaries. Agent instructions are in [AGENTS.md](AGENTS.md).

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

Before implementation, approve an exact specification revision and resolve the interfaces, queue organization, FCFS/RR/FAI behavior, flow control, clock/reset, metrics, verification plan, and timing constraints. No design pipeline is run as part of environment setup.
