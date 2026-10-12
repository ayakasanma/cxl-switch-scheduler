# CXL Scheduler project hold

Read `AGENTS.md`, `specs/CXL_SPEC.md`, `specs/DECISIONS.md`, `docs/PROGRESS_TRACKER.md`, and `docs/STATUS.md`.

The complete architecture is NOT_APPROVED. The user has confirmed the 105-bit descriptor, M=1 baseline with response tracking in the testbench, three policies by three N values, WSL toolchain, and FastX DC/PT/SAED32. Synchronize those decisions and install the explicitly approved WSL Verilator/cocotb/minimal verification tools. Do not implement FCFS, RR, FAI-inspired, switch RTL, reference algorithms, scheduler testbenches, or architecture-specific SDC before major ambiguities are resolved and specification approval is recorded. Do not invoke rat-auto-design or a design/implementation pipeline. Omit sample RTL during rat-init-project. Generic isolated toolchain fixtures are allowed only for environment verification, as specified in AGENTS.md. No global Claude convention deployment or unapproved heavy dependencies. Retain NOT_STARTED for every RTL implementation item.

Project initialization may deploy directory guides, rules, filelist/Makefile templates, and tool wrappers. Generic wrapper defaults and plugin coverage thresholds are examples, not approved project requirements. Preserve user content outside the RAT-managed section.

Project precedence: SAED32 on FastX is the commercial target. TSMC28/NanGate45 proxy instructions, active-low asynchronous reset defaults, mandatory SRAM wrappers/blackboxing, C11/DPI-C requirements, and video-codec domain examples in imported guides must not override the CXL spec or settle pending choices. No queue/memory may be omitted from PPA without an explicitly reported and approved boundary.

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
