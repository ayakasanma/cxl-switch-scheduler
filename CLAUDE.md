# CXL Scheduler project hold

Read `AGENTS.md`, `specs/CXL_SPEC.md`, `specs/DECISIONS.md`, `docs/SPEC_REVIEW.md`, `docs/PROGRESS_TRACKER.md`, and `docs/STATUS.md`.

Spec v1.0 RC1 is NOT_APPROVED. Current work is source/spec reconciliation only. N=request sources4/8/16, D16, M1, full105 descriptor, equal-cost atomic service and TB-only responses are confirmed. Cycle-level FIFO/reset/FCFS/RR/FAI, independent Python-model, verification and complete-switch PPA requirements are restored in the RC; do not reopen them as unspecified merely because old templates differ. Q1–Q3 and proposed defaults await review. Do not generate RTL, reference algorithms, scheduler testbenches or SDC; do not run rat-auto-design or an implementation pipeline. Do not mark full approval without the user's explicit Spec v1.0 approval. Keep all scheduler implementation NOT_STARTED and checks/PPA NOT_RUN.

Project initialization may deploy directory guides, rules, filelist/Makefile templates, and tool wrappers. Generic wrapper defaults and plugin coverage thresholds are examples, not approved project requirements. Preserve user content outside the RAT-managed section.

Project precedence: SAED32 on FastX is the commercial target; reset is synchronous active-low, reference models are independent Python, and complete per-source descriptor FIFOs/policy state are included in primary PPA. TSMC28/NanGate45 proxies, async reset, mandatory SRAM/blackboxes, C11/DPI-C and codec examples are not this project's baseline. No omitted FIFO area/timing or unneeded RR timestamp storage. Preserve the explicit distinction between main FAI and a separately reported literal-buffer interpretation check.

<!-- RAT:START -->
## RTL Project (managed by rtl-agent-team plugin)

### Directory Map

```
specs/          Input specifications and datasheets
refc/           C reference model (DPI-C compatible, C11)
bfm/            Bus Functional Models (C++17 SystemC TLM-2.0)
rtl/            Synthesizable SystemVerilog (IEEE 1800-2009)
  common/       Shared utilities (ICG, synchronizer, CDC primitives)
  include/      Packages, defines
  top/          Top-level integration
sim/            Simulation & testbenches
  formal/       SVA formal verification (.sby configs)
  cdc/          CDC analysis
lint/           Lint flow (scripts/ + reports/)
syn/            Synthesis flow (scripts/ + reports/)
docs/           Design documentation (phase-1 ~ phase-7)
reviews/        Phase gate review verdicts
```

### Build System

```
make sim TOP=<module>        Simulate (verilator)
make lint                    Lint (verilator + verible + slang)
make syn TOP=<module>        Synthesize (yosys)
make formal TOP=<module>     Formal verify (SymbiYosys)
make help                    All targets + commercial EDA options (_xrun, _vcs, _dc, ...)
```

### Phase Pipeline → Directory Mapping

| Phase | Primary Artifacts | Reviews |
|-------|-------------------|---------|
| P1 Research | `docs/phase-1-research/` | `reviews/phase-1-research/` |
| P2 Architecture | `docs/phase-2-architecture/` + `refc/` | `reviews/phase-2-architecture/` |
| P3 μArch/BFM | `docs/phase-3-uarch/` + `bfm/` | `reviews/phase-3-uarch/` |
| P4 RTL+Unit | `rtl/` + `sim/` + `docs/phase-4-rtl/` | `reviews/phase-4-rtl/` |
| P5 Verify | `formal/` + `docs/phase-5-verify/` | `reviews/phase-5-verify/` |
| P6 Design Note | — | `reviews/phase-6-review/` |
| P7 Exploration | `docs/phase-7-exploration/` (optional) | — |

### Rules & Conventions

- Coding conventions: `.claude/rules/rtl-coding-conventions.md`
- Verification gate: `.claude/rules/rtl-verification-gate.md`
- Per-directory details: see `CLAUDE.md` in each subdirectory
<!-- RAT:END -->
