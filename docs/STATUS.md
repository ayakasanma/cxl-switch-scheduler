# Project Status

**Specification:** Spec v1.0 RC1, RELEASE_CANDIDATE / NOT_APPROVED. Prior cycle-level design requirements restored and provenance classified.

**Architecture approval:** PENDING

**RTL implementation gate:** CLOSED

## RTL implementation

Every implementation item remains NOT_STARTED. The RC now specifies the common FIFO/switch boundary and core control requirements; listing those items does not authorize their implementation or approve the release.

| Item | Status | Evidence / blocker |
| --- | --- | --- |
| FCFS scheduler RTL | NOT_STARTED | Timestamp/head/tie/modular semantics restored; full RC approval required. |
| RR scheduler RTL | NOT_STARTED | Quantum10/fire semantics restored; Q1/Q2 edge/init defaults and full approval pending. |
| FAI-inspired scheduler RTL | NOT_STARTED | Main state/threshold/window contract restored; Q1–Q3 and full approval pending. |
| Switch RTL and scheduler integration | NOT_STARTED | N4/8/16,D16,M1,full105/common FIFO/handshake specified; full approval pending. |
| Shared types/interfaces | NOT_STARTED | Logical105-bit descriptor fixed; proposed packing/names reviewed with RC. |
| Queue/buffer RTL | NOT_STARTED | Common per-source D16 FIFO, no bypass, occupancy-based readiness; approval pending. |
| Arbitration/support control RTL | NOT_STARTED | Fire/stall/cycle contract specified; no implementation authorized. |
| Extra instrumentation RTL, if required | NOT_STARTED | No additional telemetry required or implemented; TB measurement separate. |

## Verification and evaluation

| Item | Status | Evidence / blocker |
| --- | --- | --- |
| Independent Python policy models | NOT_STARTED | Required by RC; await explicit approval before coding. |
| Directed and randomized testbenches | NOT_STARTED | RC restores directed cases,20 seeds/config and FAI stress/production windows; none implemented. |
| Scheduler simulation regression | NOT_RUN | No scheduler RTL or testbench exists. |
| Project lint/compile checks | NOT_RUN | No project RTL exists. |
| Formal verification, if required | NOT_RUN | Scope and tool availability pending. |
| CDC verification, if later required | NOT_RUN | OPTIONAL_OR_DEFERRED; the specified baseline is single-clock, with no CDC boundary. |
| Project synthesis | NOT_RUN | Approved RTL, constraints, and verified FastX access required. |
| Project static timing analysis | NOT_RUN | Synthesis output, constraints, and verified FastX access required. |
| Scheduler policy comparison and PPA | NOT_RUN | Approved workloads/metrics and successful project runs required. |

No project performance, correctness, synthesis, STA, power, or area results have been produced.

## Documentation and setup record

| Artifact | State |
| --- | --- |
| `specs/CXL_SPEC.md` | RELEASE_CANDIDATE — v1.0 RC1 restores supplied cycle-level policy, verification and complete-switch PPA requirements. NOT_APPROVED. |
| `specs/DECISIONS.md` | Five required provenance/review categories; Q1–Q3 isolate real missing details. Final explicit approval pending. |
| `docs/SPEC_REVIEW.md` | Source reconciliation, limitations, document-level checks and recommended defaults; not an RTL test/report. |
| `docs/PROGRESS_TRACKER.md` | Created from local evidence/STATUS; prior file did not exist. No scheduler milestone completed. |
| `docs/phase-2-architecture/architecture.md` | RC architecture summary; no implementation or full approval. |
| `docs/STATUS.md` | Initial status record; implementation remains NOT_STARTED. |
| RTL Agent Team plugin | Installed and enabled, version 0.14.6; verified during environment preparation. |
| `/rtl-agent-team:rat-setup` | INITIAL_AUDIT_COMPLETED — invoked through Claude Code after reauthentication, pre-install verdict NOT READY. No ready marker/global deployment. The later authorized WSL installation is recorded separately below. |
| `/rtl-agent-team:rat-init-project` | SCAFFOLD_DEPLOYED — invoked through Claude Code; directories, local coding/verification rules, guides, filelist/Makefiles and wrappers deployed. Generic SV module intentionally omitted. One optional diagram-rule write was denied as sensitive; see `docs/SETUP.md`. |
| Repository, plugin, and tool setup | See environment setup documentation and the setup completion report for observed evidence and missing prerequisites. |
| WSL open-source toolchain | INSTALLED_AND_CHECKED — Verilator5.052, cocotb2.1.0, pytest9.1.1, Verible and required build/runtime tools; see `docs/WSL_SETUP.md`. |

The user reports that a standalone registered-adder synthesis/STA smoke test passed on FastX using the known Synopsys/SAED32 environment. That result is external environment evidence supplied by the user; it is not project verification, a local tool check, or a new run of the remote scripts.

## Infrastructure verification

The read-only environment audit ran on Windows and Ubuntu WSL. Remote orchestration passed nine local unit tests, Python syntax checks, and Bash syntax validation; Tcl checks used mocks rather than DC/PT. These are setup checks, not scheduler verification. No SSH, synthesis, or STA command was executed. All scheduler checks above remain NOT_RUN.

The authorized lightweight WSL profile now passed version/pip/venv/runtime checks, Verilator lint, Verible lint, and real Verilator/cocotb VPI compilation and execution. One generic temporary eight-bit wire testcase passed with six data patterns, seed509, and no skipped tests. The actual embedded Python3.12.3 used the dedicated venv. The fixture and build were removed automatically. These infrastructure results do not complete scheduler verification; full RAT SystemC/CDC/formal dependencies remain outside the selected profile.

## Next gate

Review `specs/CXL_SPEC.md` and resolve the blocking items in `specs/DECISIONS.md`. Record explicit approval of an exact specification revision before changing any RTL item from NOT_STARTED or invoking an implementation workflow. Record future checks only after they execute, including failures and limitations.

The current review is Spec v1.0 RC1, including Q1 initial policy state, Q2 turn/empty boundaries and Q3 B/S accounting interval, plus the labeled proposed defaults. Earlier report claims that FCFS/RR were complete are not evidence and have not changed any project status. No approval file is created.
