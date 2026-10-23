# Main-SQ experimental extension

## Material Passport

- Origin: owner Main-SQ optimization task, 2026-10-23 (Asia/Taipei).
- Baseline HEAD: `bb7f407623812c1866bafe2352a0433ffad263c8`.
- Development branch: `experiment/main-sq`, in the sole existing repository.
- Verification status: baseline archive independently re-audited PASS; new causal replay pending.
- Research question: can source sub-quotas improve sparse-burst tails while retaining isolated-request protection, capacity and hardware efficiency?

This is a separate experimental extension. The accepted Main, frozen Spec v1.0, prior
performance/PPA evidence and existing Final manuscript are preserved. No adoption is implied.

## Execution gates

1. Recompute the accepted five-seed results from original raw artifacts.
2. Reproduce a paired representative case on actual RTL with passive grant/request traces.
3. Attribute tail delay to class visits, other High sources, admission and adaptation.
4. Implement SQ1/SQ2 only if the evidence supports a plausible within-class benefit.
5. If implemented, verify correctness before controlled performance and N4 DC/PT/Formality.
6. Main-HQ and Main-AGE require a separate evidence-backed design decision.

The owner explicitly permits stopping at gate 4 with a narrower recommendation if SQ
does not address the measured bottleneck. Unexecuted phases will remain NOT_RUN.

## Evidence preservation

Ignored execution root: `.setup-logs/implementation/main-sq-20261023/`. It contains the
entry dirty-file hashes, protected-file hashes, original dirty development-report snapshot,
native CLI prompt/settings/stream/stderr/numeric exit and new audits/replays. No credentials
or proprietary assets belong in tracked records.

The first preservation attempt encountered an inaccessible WSL `lit-review/.venv/lib64`
symlink from Windows and stopped before native invocation. The repaired inventory enumerates
Git-tracked and nonignored report files without traversing that environment; it does not
remove or modify the link. The original failure is retained in the session tool record.

Independent archive audit, executed 2026-10-23:

```sh
python scripts/audit_hog_sparse.py --run 20261022T034507Z_311 \
  --output .setup-logs/implementation/main-sq-20261023/accepted-baseline-audit
```

Actual exit 0: 15 accepted RTL records, five matched stimulus groups, 156,657,531 recorded
nonreset cycles rechecked. This archive audit adds **zero new RTL simulation cycles**.

New reports and raw indexes are stored here; the Final manuscript is outside this task.
