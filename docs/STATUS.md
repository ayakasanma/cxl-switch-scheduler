# Project Status

**Specification:** Specification Review v0.1, UNDER_REVIEW

**Architecture approval:** PENDING

**RTL implementation gate:** CLOSED

## RTL implementation

Every implementation item begins as NOT_STARTED. Support items below are candidates whose need and boundaries depend on the approved architecture; listing them does not approve an architecture.

| Item | Status | Evidence / blocker |
| --- | --- | --- |
| FCFS scheduler RTL | NOT_STARTED | Specification and ordering semantics pending. |
| RR scheduler RTL | NOT_STARTED | Specification and rotation semantics pending. |
| FAI scheduler RTL | NOT_STARTED | FAI definition and algorithm pending. |
| Switch RTL and scheduler integration | NOT_STARTED | Topology, interfaces, timing, and flow control pending. |
| Shared types/interfaces, if required | NOT_STARTED | Signal contract and parameterization pending. |
| Queue/buffer RTL, if required | NOT_STARTED | Queue architecture and capacity policy pending. |
| Arbitration/support control RTL, if required | NOT_STARTED | Grant/conflict and state-update behavior pending. |
| Instrumentation RTL, if required | NOT_STARTED | Observability requirements pending. |

## Verification and evaluation

| Item | Status | Evidence / blocker |
| --- | --- | --- |
| Scheduler reference model | NOT_STARTED | Approved scheduling semantics required. |
| Directed and randomized testbenches | NOT_STARTED | Approved interfaces and verification plan required. |
| Scheduler simulation regression | NOT_RUN | No scheduler RTL or testbench exists. |
| Project lint/compile checks | NOT_RUN | No project RTL exists. |
| Formal verification, if required | NOT_RUN | Scope and tool availability pending. |
| CDC verification, if required | NOT_RUN | Clock domains and dependency approval pending. |
| Project synthesis | NOT_RUN | Approved RTL, constraints, and verified FastX access required. |
| Project static timing analysis | NOT_RUN | Synthesis output, constraints, and verified FastX access required. |
| Scheduler policy comparison and PPA | NOT_RUN | Approved workloads/metrics and successful project runs required. |

No project performance, correctness, synthesis, STA, power, or area results have been produced.

## Documentation and setup record

| Artifact | State |
| --- | --- |
| `specs/CXL_SPEC.md` | DRAFT — Specification Review v0.1 prepared for review. |
| `specs/DECISIONS.md` | DRAFT — open decisions recorded; none approved. |
| `docs/STATUS.md` | Initial status record; implementation remains NOT_STARTED. |
| RTL Agent Team plugin | Installed and enabled, version 0.14.6; verified during environment preparation. |
| `/rtl-agent-team:rat-setup` | AUDIT_COMPLETED — invoked through Claude Code after reauthentication; verdict NOT READY because required tools are missing. No dependencies/global conventions/ready marker installed. |
| `/rtl-agent-team:rat-init-project` | SCAFFOLD_DEPLOYED — invoked through Claude Code; directories, local coding/verification rules, guides, filelist/Makefiles and wrappers deployed. Generic SV module intentionally omitted. One optional diagram-rule write was denied as sensitive; see `docs/SETUP.md`. |
| Repository, plugin, and tool setup | See environment setup documentation and the setup completion report for observed evidence and missing prerequisites. |

The user reports that a standalone registered-adder synthesis/STA smoke test passed on FastX using the known Synopsys/SAED32 environment. That result is external environment evidence supplied by the user; it is not project verification, a local tool check, or a new run of the remote scripts.

## Infrastructure verification

The read-only environment audit ran on Windows and Ubuntu WSL. Remote orchestration passed nine local unit tests, Python syntax checks, and Bash syntax validation; Tcl checks used mocks rather than DC/PT. These are setup checks, not scheduler verification. No SSH, synthesis, or STA command was executed. All scheduler checks above remain NOT_RUN.

## Next gate

Review `specs/CXL_SPEC.md` and resolve the blocking items in `specs/DECISIONS.md`. Record explicit approval of an exact specification revision before changing any RTL item from NOT_STARTED or invoking an implementation workflow. Record future checks only after they execute, including failures and limitations.
