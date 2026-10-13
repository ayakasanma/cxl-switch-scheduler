# cxl-scheduler

UIUC ECE509 CXL-inspired Switch Scheduler development environment.

**Spec v1.0 is APPROVED by Project owner on 2026-10-13 (Asia/Taipei).** Baseline: N=4/8/16, D16, M1, full105, equal-cost atomic service and TB-only responses. Main FAI retains previous-class hysteresis; Algorithm-2 is a separate approved supplement. At freeze all RTL/models/tests were NOT_STARTED. Shared descriptor/FIFO M1 and output/hold-control M2 are now verified. FCFS M3 is next after Claude account quota availability. FCFS/RR/FAI and all PPA remain unrun; see [actual results](docs/IMPLEMENTATION_RESULTS.md) and [continuation](docs/RESUME_CLAUDE.md).

Start with [specification](specs/CXL_SPEC.md), [approval](specs/APPROVAL.md), [decisions](specs/DECISIONS.md), [source review](docs/SPEC_REVIEW.md), [progress](docs/PROGRESS_TRACKER.md) and [status](docs/STATUS.md). [Architecture](docs/phase-2-architecture/architecture.md) records the common contract. Claude RTL Agent Team implements and verifies; Codex independently reviews. First common blocks, FCFS and RR, with WSL lint/cocotb after each milestone and review before FAI integration. No rat-auto-design or unverified PPA claims.


## Reproduce the setup

1. Use this existing checkout for ongoing work; clone only when reproducing on another machine. Do not initialize another project repository during this task.
2. Check the host with `python scripts/check_environment.py --json`. On this Windows machine, `--wsl` also probes the installed Ubuntu distribution. The script does not install software.
3. Install the Claude Code plugin using the official commands in [SETUP.md](docs/SETUP.md). Run the setup and project-init skills through Claude Code, preserving the original setup record; do not reinitialize this checkout.
4. WSL Verilator/cocotb and necessary open-source verification tools are now authorized. Follow [WSL_SETUP.md](docs/WSL_SETUP.md) for pinned installation, environment activation and toolchain-only smoke checks. Scheduler verification uses the approved specification.
5. Configure university access separately using [FASTX.md](docs/FASTX.md). The remote runner defaults to a plan; `--execute` is required to contact the host.

[ENVIRONMENT.md](docs/ENVIRONMENT.md) preserves the initial host audit and later updates. [WSL_SETUP.md](docs/WSL_SETUP.md) records the current installation and observed smoke results. Neither claims FastX tools are installed locally or that scheduler verification is complete.

## Directory roles

| Directory | Purpose |
| --- | --- |
| `specs/` | Specification review, decisions, approved specification record. |
| `rtl/` | Shared FIFO/hold verified; top shell intentionally rejects pending policies. |
| `sim/` | Verified FIFO cocotb; integrated/policy regression pending. |
| `refc/` | Independent Python FIFO model; policy models pending. |
| `bfm/` | Reserved bus-functional model space. |
| `syn/` | Synthesis orchestration/templates. |
| `sta/` | PrimeTime analysis templates. |
| `lint/`, `formal/` | Reserved lint/formal verification flows. |
| `scripts/` | Reproducible environment audit and regression/PPA orchestration. |
| `docs/`, `reviews/` | Documentation and future phase review evidence. |

University standard-cell libraries, PDKs, license files, and proprietary executables must stay outside the repository. Remote library paths refer to the university installation; assets are never copied here.

Before implementation, review/resolve Q1–Q3 and proposed RC defaults, then explicitly approve Spec v1.0. Do not reopen the restored cycle-level interface, FIFO/reset, policy or verification requirements as blanket TBDs. Numeric common timing settings follow actual pilots after implementation authorization. No design pipeline is run for this RC task.
