"""Export model-checked gate pin replay; no simulator, RTL or profile changes."""
from __future__ import annotations

import argparse
import gzip
import hashlib
import json
import platform
from pathlib import Path
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / "refc"), str(ROOT / "sim/common")]
from cxl_model.fcfs_model import FcfsSwitchModel
from cxl_model.rr_model import RrSwitchModel
from cxl_model.fai_main_model import FaiMainSwitchModel
from input_hold import InputHoldChecker
from traffic_trace import GENERATOR_VERSION, Producers, make_trace

POLICIES = {"fcfs": (0, FcfsSwitchModel), "rr": (1, RrSwitchModel),
            "fai-main": (2, FaiMainSwitchModel)}
CYCLES, SEED, PERIOD_PS, RESET_EDGES = 100_000, 509, 25_000, 3
PROFILE_SHA = "6f4777f001fba4e80c28ebda22bd071bc316d6ff3b2b267ff688145d8aa9774d"


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def replay(trace, policy, stats):
    """Yield pre-edge pins, checking producer hold and independent queue conservation."""
    if policy not in POLICIES or trace.n_src not in (4, 8, 16):
        raise ValueError("only the primary nine configurations are supported")
    if trace.profile != "primary" or any(trace.reset):
        raise ValueError("power measurement requires the reset-free primary trace")
    n = trace.n_src
    model = POLICIES[policy][1](n)
    for _ in range(RESET_EDGES):
        model.commit(rst_n=False)
    producer, hold = Producers(n), InputHoldChecker(n)
    accepted, fired = [0] * n, [0] * n
    full_refused = stalls = 0
    for k in range(trace.cycles):
        producer.generate(k, trace.gen[k])
        offers = producer.offers()
        valid = sum(1 << h for h in offers)
        desc = [offers[h][1] if h in offers else 0 for h in range(n)]
        ready = int(trace.ready[k])
        view = model.view(out_ready=bool(ready))
        in_ready = sum(int(v) << h for h, v in enumerate(view.in_ready))
        hold.step(k, 1, valid, in_ready, desc)
        packed = sum(d << (105 * h) for h, d in enumerate(desc))
        yield (k, valid, packed, ready, in_ready, int(view.out_valid),
               view.out_source or 0, view.out_desc or 0)
        edge = model.commit(out_ready=bool(ready),
                            in_valid=[bool(valid & (1 << h)) for h in range(n)], in_desc=desc)
        for h in range(n):
            pushed = bool(valid & in_ready & (1 << h))
            assert (edge.pushed[h] is not None) == pushed
            if pushed:
                record = producer.accept(h, k)
                assert record.desc == desc[h]
                accepted[h] += 1
            full_refused += int(bool(valid & (1 << h)) and view.count[h] == 16)
        assert (edge.fired is not None) == view.fire
        if view.fire:
            fired[view.out_source] += 1
        stalls += int(view.out_valid and not ready)
        assert all(accepted[h] - fired[h] == model.occupancy(h) for h in range(n))
    stats.update(accepted_per_source=accepted, fires_per_source=fired,
                 accepted=sum(accepted), fires=sum(fired),
                 outstanding_at_cut=[model.occupancy(h) for h in range(n)],
                 generated_but_unaccepted=producer.backlog(),
                 input_hold_checks=hold.checked, full_refused_source_cycles=full_refused,
                 stalled_output_cycles=stalls, drain_cycles=0)
    assert producer.generated == sum(accepted) + producer.backlog()
    if policy == "fai-main":
        assert not model.window_log and set(model.classes()) == {"H"}
        stats["fai_state_scope"] = "untrained all-H; zero W=5000000 classification boundaries"


def export(policy, n, destination):
    if policy not in POLICIES or n not in (4, 8, 16):
        raise ValueError("only the primary nine configurations are supported")
    destination = Path(destination)
    destination.mkdir(parents=True, exist_ok=False)
    trace = make_trace(SEED, n, CYCLES, "primary")
    stats = {}
    # Gzip mtime and filename are fixed so compressed bytes are reproducible too.
    vector = destination / "vectors.txt.gz"
    digest = hashlib.sha256()
    with vector.open("xb") as raw, gzip.GzipFile(filename="", fileobj=raw, mode="wb", mtime=0) as zipped:
        def line(text):
            data = (text + "\n").encode("ascii")
            digest.update(data)
            zipped.write(data)
        line(f"43585031 {n} {CYCLES} {SEED} {POLICIES[policy][0]} {PERIOD_PS} {RESET_EDGES}")
        for row in replay(trace, policy, stats):
            k, valid, packed, ready, in_ready, out_valid, source, out_desc = row
            line(f"{k} {valid:x} {packed:x} {ready:x} {in_ready:x} {out_valid:x} {source:x} {out_desc:027x}")
    sources = ["scripts/export_power_vectors.py", "scripts/check_power_replay.py", "scripts/run_power_pilot.sh",
               "sim/power/tb_power.sv", "sta/power_pt.tcl",
               "sim/common/traffic_trace.py", "sim/common/input_hold.py"]
    sources += [str(p.relative_to(ROOT)).replace("\\", "/") for p in sorted((ROOT / "refc/cxl_model").glob("*.py"))]
    metadata = {"schema": "cxl-power-replay-v1", "status": "MODEL_CHECKED_GATE_NOT_RUN",
                "policy": policy, "policy_id": POLICIES[policy][0], "n_src": n,
                "depth": 16, "descriptor_bits": 105, "rr_quantum": 10, "fai_window": 5_000_000,
                "measured_cycles": CYCLES, "period_ps": PERIOD_PS,
                "duration_ns": CYCLES * PERIOD_PS // 1000, "reset_edges_outside_window": RESET_EDGES,
                "generator": GENERATOR_VERSION, "seed": SEED, "trace": trace.summary(),
                "trace_sha256": trace.sha256, "vectors_text_sha256": digest.hexdigest(),
                "vectors_gzip_sha256": sha(vector), "profile_canonical_sha256": PROFILE_SHA,
                "source_revision": subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=ROOT, text=True).strip(),
                "python": sys.version, "platform": platform.platform(),
                "source_sha256": {p: sha(ROOT / p) for p in sources}, **stats}
    accepted_case = ROOT / f"artifacts/fastx/primary-20261021-v2-{policy}-n{n}"
    accepted_manifest = json.loads((accepted_case / "manifest.json").read_text())
    if (accepted_manifest["source"]["head"] != "759f86b24f13ed5984c19034eeeea2ca43b0e971" or
            not accepted_manifest["source"]["worktree_clean"]):
        raise ValueError("accepted case must be the clean primary-v2 source revision")
    metadata["accepted_source_revision"] = accepted_manifest["source"]["head"]
    metadata["accepted_case_sha256"] = {
        p: sha(accepted_case / p) for p in
        ("run_config.tcl", "output/switch_top.syn.v", "output/switch_top.syn.sdc", "manifest.json")}
    (destination / "metadata.json").write_text(json.dumps(metadata, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    return metadata


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--policy", required=True, choices=POLICIES)
    parser.add_argument("--n", type=int, required=True, choices=(4, 8, 16))
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    print(json.dumps(export(args.policy, args.n, args.out), indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
