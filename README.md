# cxl-scheduler

UIUC ECE509 CXL-inspired Switch Scheduler development environment.

階段交接：[目前小結](docs/STAGE_SUMMARY_2026-10-17.md) · [自行執行 FastX DC/PT 的中文手冊](docs/FASTX_HANDOFF.md) · [量測／診斷證據](docs/experiments/diagnosis-20261027/DIAGNOSIS_SUMMARY.md)。

**Spec v1.0 is APPROVED by Project owner on 2026-10-13 (Asia/Taipei)**, frozen at `1af80967bbc2fb83224f4725c4fb450889e69c62`. Baseline: N4/8/16, D16, one output, full105-bit descriptors, equal-cost atomic service and TB-only responses. Shared descriptor/FIFO/hold, FCFS, RR10 and FAI-inspired are functionally accepted as of2026-10-17 at source `cefbbb0`. Primary functional matrix180/180; FAI-inspired 805 unit tests, stress30, primary60 and production3 passed, including20million real measured cycles/four production windows per N. CGOF configurations are evaluated in the measurement/diagnosis evidence; see [DIAGNOSIS_SUMMARY.md](docs/experiments/diagnosis-20261027/DIAGNOSIS_SUMMARY.md). As of 2026-10-28, the complete CGOF correctness matrix passed 463 tests, and CGOF (2:1) N4/D16/W5M completed FastX DC/PT and mapped equivalence with 9126 passing compare points; see [CGOF synthesis/STA](docs/experiments/diagnosis-20261027/CGOF_RTL_PPA.md). These are pre-layout results; real-CXL/application measurements remain NOT_RUN. See [actual results](docs/IMPLEMENTATION_RESULTS.md), [status](docs/STATUS.md) and [continuation](docs/RESUME_CLAUDE.md).

Start with [specification](specs/CXL_SPEC.md), [approval](specs/APPROVAL.md), [decisions](specs/DECISIONS.md), [source review](docs/SPEC_REVIEW.md), [progress](docs/PROGRESS_TRACKER.md) and [status](docs/STATUS.md). [Architecture](docs/phase-2-architecture/architecture.md) records the common contract. Claude RTL Agent Team implements and verifies; Codex independently reviews. Completed common/FCFS/RR review preceded FAI-inspired integration; each milestone has actual WSL lint/cocotb evidence. No rat-auto-design or unverified PPA claims.


## Reproduce the setup

1. Use this existing checkout for ongoing work; clone only when reproducing on another machine. Do not initialize another project repository during this task.
2. Check the host with `python scripts/check_environment.py --json`. On this Windows machine, `--wsl` also probes the installed Ubuntu distribution. The script does not install software.
3. Install the Claude Code plugin using the official commands in [SETUP.md](docs/SETUP.md). Run the setup and project-init skills through Claude Code, preserving the original setup record; do not reinitialize this checkout.
4. WSL Verilator/cocotb and necessary open-source verification tools are now authorized. Follow [WSL_SETUP.md](docs/WSL_SETUP.md) for pinned installation, environment activation and toolchain-only smoke checks. Scheduler verification uses the approved specification.
5. Configure university access separately using [FASTX.md](docs/FASTX.md). The remote runner defaults to a plan; `--execute` is required to contact the host.

[ENVIRONMENT.md](docs/ENVIRONMENT.md) preserves the initial host audit and later updates. [WSL_SETUP.md](docs/WSL_SETUP.md) records the current installation and observed smoke results. These environment records do not imply local Synopsys availability or a scheduler PPA result; current functional results are recorded separately.

## Directory roles

| Directory | Purpose |
| --- | --- |
| `specs/` | Specification review, decisions, approved specification record. |
| `rtl/` | One shared switch_top with FCFS/RR/FAI-inspired; CGOF configurations are evaluated separately. |
| `sim/` | Verified FIFO/common/policy cocotb and primary/stress/production regressions. |
| `refc/` | Independent Python FIFO/FCFS/RR/FAI-inspired/CGOF models and tests. |
| `bfm/` | Reserved bus-functional model space. |
| `syn/` | Synthesis orchestration/templates. |
| `sta/` | PrimeTime analysis templates. |
| `lint/`, `formal/` | Reserved lint/formal verification flows. |
| `scripts/` | Reproducible environment audit and regression/PPA orchestration. |
| `docs/`, `reviews/` | Specification, execution records and independent/native reviews. |

University standard-cell libraries, PDKs, license files, and proprietary executables must stay outside the repository. Remote library paths refer to the university installation; assets are never copied here.

Q1-Q3/Option A are approved; no fresh blanket architecture approval is needed. The current measurement/diagnosis work proceeds from the completed CGOF correctness matrix and matched N4 synthesis/STA to replicated RTL performance confirmation. The [next-stage gate](docs/experiments/diagnosis-20261027/DIAGNOSIS_SUMMARY.md#next-stage-gate) keeps calibrated CXL/application measurements separate from scheduler results.

## Reproduce functional verification

From Ubuntu WSL in this checkout:

```bash
source scripts/wsl_env.sh
scripts/run_verify.sh --list
scripts/run_verify.sh M5 -j 8 --make-jobs 2
scripts/run_verify.sh M5-stress -j 8 --make-jobs 2
scripts/run_verify.sh M5-primary -j 8 --make-jobs 2
scripts/run_verify.sh M5-production -j 3 --make-jobs 2
```

M1, M2, M3, M4 and M4-q1 are also registered full scopes. Outputs are preserved under ignored `artifacts/implementation/<scope>/<run-id>/`. Production runs20million real non-reset measured cycles for each N and can take hours. Filtered/shortened smoke runs do not satisfy full matrix gates. Do not rerun completed scopes unless changes or a concrete concern justify it. Raw counts/run IDs and limits are in [M5 results](docs/phase-5-verification/M5-results.md); repeated pytest collections are not unique hardware coverage.
