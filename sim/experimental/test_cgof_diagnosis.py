"""SCHEDULER_RTL fairness and finite-Heavy diagnosis through the native CGOF harness."""
from __future__ import annotations

import json
import os
from pathlib import Path
import time

import cocotb

from cgof_diagnosis_traffic import DiagnosisTraffic
from revision_traffic import Metrics, StreamProducers
from test_cgof_sched import Harness, P, POLICY_NAME

ROOT = Path(__file__).resolve().parents[2]
import sys

sys.path.insert(0, str(ROOT / "refc"))
from cxl_model.diagnosis import RoleBook, fairness_summary  # noqa: E402


def _write_result(path: Path, data: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, indent=2, sort_keys=True) + "\n", encoding="utf-8")


def _gaps(row: dict, source: int) -> dict:
    samples = row["gaps"][source].get("samples", {})
    inter = samples.get("inter_service", {})
    return {
        "wall_cycles": inter.get("wall_cycles", {}),
        "eligible_ready": inter.get("eligible_ready_opportunities", {}),
    }


@cocotb.test()
async def cgof_diagnosis_rtl(dut):
    job = json.loads(os.environ["CXL_DIAGNOSIS_JOB"])
    mode, lane = job["mode"], job.get("lane", "mixed")
    assert mode in DiagnosisTraffic.MODES and lane in DiagnosisTraffic.LANES
    assert job["n_src"] == P["N_SRC"] and job["depth"] == P["DEPTH"]
    assert job["window"] == P["FAI_W"] and job["high_weight"] == P["HIGH_WEIGHT"]
    expected_ordering_code = {
        "oldest-first": 0,
        "eligible-round-robin": 1,
    }[job["ordering"]]
    assert P["ELIGIBLE_RR"] == expected_ordering_code, (
        "diagnosis job ordering does not match ELIGIBLE_RR"
    )

    traffic = DiagnosisTraffic(
        mode,
        job["seed"],
        n_src=job["n_src"],
        window=job["window"],
        depth=job["depth"],
        windows=job.get("windows", 3),
        heavy_work=job.get("heavy_work"),
        profile=job.get("profile"),
        include_sparse=lane == "mixed",
        heavy_sources=job.get("heavy_sources"),
        ready_pattern=job.get("ready_pattern", "bernoulli"),
        ready_period=job.get("ready_period", 100),
    )
    metrics, producers = Metrics(traffic), StreamProducers(traffic.n)
    roles = RoleBook(traffic.scenario)
    harness = Harness(dut, f"diagnosis-{mode}-{lane}", job["seed"])
    blocked = {}
    window_generated = [0] * traffic.n
    window_accepted = [0] * traffic.n
    window_fired = [0] * traffic.n
    classifier = []
    input_hold_checks = 0
    active_end = None
    k = -1
    t0 = time.monotonic()

    async def edge(cycle: int, events, ready):
        nonlocal blocked, input_hold_checks
        nonlocal window_generated, window_accepted, window_fired
        producers.generate(cycle, events)
        push = {source: value[1] for source, value in producers.offers().items()}
        before_windows = harness.model.windows_closed
        before_classes = harness.model.classes()
        sample = await harness.cycle(push, ready=ready)
        fired_record = None
        if sample["fire"]:
            generation, acceptance, _ = metrics.fifo[sample["out_source"]][0]
            fired_record = (generation, acceptance, sample["out_source"])
        accepted_records = [(producers.pending[source][0][0], source) for source in push
                            if sample["in_ready"] >> source & 1]
        roles.observe(cycle, events, accepted_records, fired_record, ready,
                      traffic.phase(cycle) != "drain")
        metrics.observe(
            cycle, events, producers, ready,
            sample["in_ready"], sample["out_valid"],
            sample["out_source"], sample["out_desc"],
        )
        for source, desc in blocked.items():
            assert push.get(source) == desc, (cycle, "producer input hold")
            input_hold_checks += 1
        blocked = {
            source: desc for source, desc in push.items()
            if not (sample["in_ready"] >> source & 1)
        }
        for source, _desc in events:
            window_generated[source] += 1
        for source in push:
            if sample["in_ready"] >> source & 1:
                window_accepted[source] += 1
                traffic.note_accept(source)
        if sample["fire"]:
            window_fired[sample["out_source"]] += 1
        if harness.model.windows_closed != before_windows:
            classifier.append({
                "window": before_windows,
                "closing_cycle": cycle,
                "phase": traffic.phase(cycle),
                "heavy_source_at_close": traffic.heavy(cycle),
                "next_heavy_source": traffic.heavy(cycle + 1),
                "generated": list(window_generated),
                "accepted": list(window_accepted),
                "fired": list(window_fired),
                "old_classes": list(before_classes or []),
                "classes": list(harness.model.classes() or []),
                "credits": list(harness.model.credits),
                "generation_role_counts": {
                    role: {key: list(value) for key, value in counts.items()}
                    for role, counts in roles.counts.items()
                },
                "producer_backlog": [len(q) for q in producers.pending],
                "fifo_occupancy": [len(q) for q in metrics.fifo],
            })
            window_generated = [0] * traffic.n
            window_accepted = [0] * traffic.n
            window_fired = [0] * traffic.n
        traffic.note_fire(cycle, sample["out_source"] if sample["fire"] else None,
                          fired_record[0] if fired_record is not None else None)
        return sample

    try:
        await harness.start()
        if mode == "common-demand":
            for k in range(traffic.measurement_end):
                events, ready = traffic.step(k)
                await edge(k, events, ready)
            active_end = traffic.measurement_end
        else:
            max_active = job.get("max_active_cycles", traffic.heavy_work + 4 * traffic.window)
            for k in range(max_active):
                events, ready = traffic.step(k)
                await edge(k, events, ready)
                if traffic.heavy_complete:
                    break
            assert traffic.heavy_complete, "finite Heavy burst did not complete"
            active_end = traffic.active_cycles

        roles.snapshot_cut()
        drain_start = active_end
        k = active_end
        drain_bound = 2 * (producers.backlog() + sum(len(q) for q in metrics.fifo)) + 128
        while producers.backlog() or any(metrics.fifo) or metrics.held is not None:
            assert k - drain_start < drain_bound, "generated-population drain timeout"
            await edge(k, [], 1)
            k += 1
        metrics.complete(producers)
        for counts in roles.counts.values():
            assert counts["generated"] == counts["accepted"] == counts["fired"], "role conservation"
        assert not any(harness.sb) and not blocked

        metrics_data = metrics.as_dict()
        active_name = "measurement" if mode == "common-demand" else "active"
        active = metrics_data["phases"][active_name]
        fairness = fairness_summary(active["fired"], active["generated"])
        active_total = sum(active["fired"])
        role_data = roles.as_dict()
        role_gaps = role_data["heavy_gaps"]["samples"].get("inter_service", {})
        heavy_gaps = {
            "wall_cycles": role_gaps.get("wall_cycles", {}),
            "eligible_ready": role_gaps.get("eligible_ready_opportunities", {}),
        }
        shares = {
            str(source): (active["fired"][source] / active_total if active_total else None)
            for source in range(traffic.n)
        }
        result = {
            "schema": "cxl-cgof-diagnosis-rtl-v1",
            "evidence_kind": "SCHEDULER_RTL",
            "status": "PASS",
            "mode": mode,
            "lane": lane,
            "job": job,
            "params": P,
            "policy": POLICY_NAME,
            "trace_config": traffic.config(),
            "trace_sha256": traffic.sha256,
            "active_cycles": active_end,
            "drain_cycles": k - drain_start,
            "generated": traffic.generated,
            "ready_cycles": traffic.ready_count,
            "accepted": sum(sum(row["accepted"]) for row in metrics.rows.values()),
            "fired": sum(sum(row["fired"]) for row in metrics.rows.values()),
            "fairness": fairness,
            "service_shares": shares,
            "classifier": classifier,
            "heavy": {
                "burst_id": 0,
                "work": traffic.heavy_work,
                "generated": traffic.heavy_released,
                "fired": traffic.heavy_fired,
                "completed": traffic.heavy_complete if mode == "finite-heavy" else None,
                "completion_cycle": traffic.cut_cycle,
                "first_release_to_last_fire": (
                    traffic.cut_cycle - traffic.first_heavy_release_cycle
                    if traffic.cut_cycle is not None
                    and traffic.first_heavy_release_cycle is not None
                    else None
                ),
                "first_release_cycle": traffic.first_heavy_release_cycle,
                "last_release_cycle": traffic.last_heavy_release_cycle,
                "max_wall_gap": heavy_gaps["wall_cycles"].get("max"),
                "gaps": heavy_gaps,
            },
            "generation_roles": role_data,
            "metrics": metrics_data,
            "native_coverage": harness.cov,
            "native_cgof": harness.cgof,
            "input_hold_checks": input_hold_checks,
            "wall_s": time.monotonic() - t0,
            "limitations": (
                "scheduler-boundary RTL only; fire/cycle is not memory bandwidth; "
                "generation-to-fire is not CXL response latency; no application slowdown"
            ),
        }
        _write_result(Path(os.environ.get("CXL_DIAGNOSIS_OUTPUT", "cgof_diagnosis.json")), result)
    except BaseException as exc:
        failure = dict(
            schema="cxl-cgof-diagnosis-rtl-v1",
            status="FAIL",
            mode=mode,
            lane=lane,
            job=job,
            cycle=k,
            error=repr(exc),
            trace_sha256=traffic.sha256,
            wall_s=time.monotonic() - t0,
        )
        _write_result(
            Path(os.environ.get("CXL_DIAGNOSIS_FAILURE", "cgof_diagnosis_failure.json")),
            failure,
        )
        raise

