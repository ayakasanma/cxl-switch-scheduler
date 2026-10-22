"""Hand-derived metric checks and rejected/incomplete evidence controls; no simulator needed."""
import copy
from pathlib import Path
import sys
import time
from types import SimpleNamespace

import pytest

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT/"common"))
sys.path.insert(0,str(ROOT/"performance"))
from followup import Gaps, Metrics, SCHEMA, StreamProducers, StreamStats, Traffic, check_result, check_drain_budget, stats


def drive(m,p,k,events=(),push=(),fire=None,ready=1):
    p.generate(k,events)
    m.generate(k,events)
    offers = p.offers()
    occ = [len(q) for q in m.fifo]
    o = SimpleNamespace(in_ready=sum((c<16)<<h for h,c in enumerate(occ)),
                        out_valid=int(any(occ)),out_ready=ready,fire=int(fire is not None),
                        out_source=fire,out_desc=m.fifo[fire][0][2] if fire is not None else 0,
                        push=sum(1<<h for h in push),in_desc=[offers[h][1] if h in offers else 0 for h in range(4)])
    m.observe(k,o,p)


def hand_result():
    m,p = Metrics(2,3),StreamProducers(4)
    drive(m,p,0,[(0,100)],(0,))
    drive(m,p,1,[(0,101)],(0,),0)
    m.snapshot("measurement_start",2,p)
    drive(m,p,2,ready=0)
    drive(m,p,3,[(0,102)],(0,),0)
    drive(m,p,4,ready=0)
    m.snapshot("measurement_end",5,p)
    drive(m,p,5,fire=0)
    drive(m,p,6)
    m.assert_complete(p,3,3)
    return m,p


def test_hand_cohorts_carryover_and_drain():
    m,p = hand_result()
    d = m.as_dict()
    assert d["phases"]["measurement"]["fired"] == [1,0,0,0]
    assert d["phases"]["drain"]["fired"] == [1,0,0,0]
    assert d["completion_cohorts"]["warmup"]["warmup"]["measurement"] == [1,0,0,0]
    assert d["completion_cohorts"]["measurement"]["measurement"]["drain"] == [1,0,0,0]
    assert d["latency_by_cohort"]["generation"]["warmup"][0]["generation_to_fire"]["mean"] == 1.5
    measured = d["latency_by_cohort"]["acceptance"]["measurement"][0]
    assert measured["acceptance_to_fire"]["histogram"] == {2:1}
    assert measured["generation_to_fire"]["count"] == 1
    snap = d["snapshots"]["measurement_end"]["per_source"][0]
    assert snap["fifo_pending_by_acceptance"]["measurement"]["histogram"] == {2:1}
    assert d["phases"]["measurement"]["successful_slot_utilization"] == 1/3
    assert d["phases"]["measurement"]["ready_opportunity_utilization"] == 1


def test_hand_gaps_ready_stalls_and_boundary_censoring():
    m,_ = hand_result()
    gap = m.as_dict()["phases"]["measurement"]["gaps"][0]["samples"]
    assert gap["left_censored_completed"]["wall_cycles"]["histogram"] == {2:1}
    assert gap["left_censored_completed"]["eligible_ready_opportunities"]["histogram"] == {1:1}
    assert gap["right_censored"]["wall_cycles"]["histogram"] == {1:1}
    assert gap["right_censored"]["eligible_ready_opportunities"]["histogram"] == {0:1}


def test_full_initial_interservice_and_empty_termination():
    g = Gaps()
    g.observe(True,False,0,True)
    g.observe(True,True,1,True)
    g.observe(True,False,0,True)
    g.observe(True,False,1,True)
    g.observe(True,True,1,False)
    d = g.as_dict()
    assert d["empty_terminated_episodes"] == 1
    assert d["samples"]["initial"]["wall_cycles"]["mean"] == 2
    assert d["samples"]["inter_service"]["wall_cycles"]["mean"] == 3
    assert d["samples"]["inter_service"]["eligible_ready_opportunities"]["mean"] == 2
    assert d["samples"]["terminated_by_empty"]["wall_cycles"]["mean"] == 0


def test_four_way_cycle_partition_distinguishes_sink_stall():
    m,p = Metrics(0,5),StreamProducers(4)
    drive(m,p,0,ready=0)  # empty, sink not ready
    drive(m,p,1,[(0,99)],(0,))  # empty, sink ready; no bypass
    drive(m,p,2,ready=0)  # eligible, sink stalls
    drive(m,p,3,fire=0)  # fire
    drive(m,p,4)  # empty, ready
    r = m.as_dict()["phases"]["measurement"]
    assert [r[k] for k in ("fires","idle_ready","output_stall_cycles","idle_not_ready")] == [1,2,1,1]
    assert sum(r[k] for k in ("fires","idle_ready","output_stall_cycles","idle_not_ready")) == r["cycles"]


def test_drain_timeout_rejected_at_bound():
    check_drain_budget(9,10)
    with pytest.raises(AssertionError,match="drain timeout"):
        check_drain_budget(10,10)


def test_direct_p99_is_not_sum_of_stage_p99():
    m,p = Metrics(0,13),StreamProducers(4)
    for k in range(13):
        events = [(0,100)] if k == 0 else [(1,101)] if k == 1 else []
        push = (0,) if k == 10 else (1,) if k == 2 else ()
        fire = 0 if k == 11 else 1 if k == 12 else None
        drive(m,p,k,events,push,fire,ready=int(fire is not None))
    m.assert_complete(p,2,2)
    hist = [StreamStats() for _ in range(3)]
    for src in m.latencies["generation"]["measurement"]:
        for i,key in enumerate(("generation_to_acceptance","acceptance_to_fire","generation_to_fire")):
            for value,count in src[key].hist.items():
                for _ in range(count): hist[i].add(value)
    assert [s.p99() for s in hist] == [10,10,11]


@pytest.mark.parametrize("bad",["missing_completion","response_missing","pending_producer"])
def test_missing_population_rejected(bad):
    m,p = Metrics(0,1),StreamProducers(4)
    drive(m,p,0,[(0,123)],() if bad == "pending_producer" else (0,))
    if bad == "response_missing": drive(m,p,1,fire=0)
    with pytest.raises(AssertionError):
        m.assert_complete(p,1,0 if bad == "response_missing" else 1)


@pytest.mark.parametrize("window",[64,256,5_000_000])
def test_training_integer_design_counts_and_evidence(window):
    span = window-4
    counts = [2*window//5,window//20,window//20,window//20]
    assert all(3*sum(counts) <= 40*b <= 10*sum(counts) for b in counts[1:])
    assert 4*counts[0] > sum(counts)
    if window < 1000:
        t = Traffic("trained",509,2*window,16,window)
        generated = [[0]*4 for _ in range(2)]
        for k in range(2*window):
            events,ready = t.step(k)
            assert ready == 1
            for h,_ in events: generated[k//window][h] += 1
            if k%window >= span: assert not events
        assert generated == [counts,counts]


def test_finite_same_unique_generated_population_and_ready():
    t = Traffic("finite",509,0,1024)
    tags = set()
    for k in range(1024):
        events,ready = t.step(k)
        assert ready == int(k%4 != 3)
        for _,d in events:
            assert d>>73 not in tags
            tags.add(d>>73)
    assert t.generated == [1024]*4 and len(tags) == 4096


@pytest.mark.parametrize("case",["load030","load090","load120","ready075","trained"])
def test_stream_reproducibility_and_hash(case):
    warmup,w = (128,64) if case == "trained" else (32,5_000_000)
    a,b = [Traffic(case,509,warmup,32,w) for _ in range(2)]
    for k in range(a.end): assert a.step(k) == b.step(k)
    assert a.sha256 == b.sha256 and len(a.sha256) == 64
    c = Traffic(case,510,warmup,32,w)
    for k in range(c.end): c.step(k)
    assert c.sha256 != a.sha256


def result_fixture():
    m,_ = hand_result()
    return dict(schema=SCHEMA,case="load030",policy="FCFS",policy_param=0,seed=509,
                trace_sha256="a"*64,outstanding_after_drain=0,generated_unaccepted_after_drain=0,
                warmup_cycles=2,measurement_cycles=3,responses=dict(issued=3,completed=3),metrics=m.as_dict())


@pytest.mark.parametrize("bad",[None,"policy","hash","short","outstanding","population","response","bubble","schema"])
def test_evidence_rejection_controls(bad):
    d = result_fixture()
    if bad == "policy": d["policy"] = "RR"
    if bad == "hash": d["trace_sha256"] = "b"*64
    if bad == "short": d["measurement_cycles"] = 2
    if bad == "outstanding": d["outstanding_after_drain"] = 1
    if bad == "population": d["metrics"]["phases"]["warmup"]["generated"][0] += 1
    if bad == "response": d["responses"]["completed"] -= 1
    if bad == "bubble": d["metrics"]["phases"]["measurement"]["avoidable_bubbles"] = 1
    if bad == "schema": d["schema"] = "wrong"
    if bad:
        with pytest.raises(AssertionError): check_result(d,{"policy":"FCFS"},"a"*64)
    else:
        check_result(d,{"policy":"FCFS"},"a"*64)


def test_registry_exact_matrix_and_unmodified_engine():
    sys.path.insert(0,str(ROOT.parent/"scripts"))
    import run_descriptor_followup as launcher
    launcher.register()
    assert [sum(len(c["seeds"]) for c in launcher.rv.MILESTONES[s]["cocotb"])
            for s in ("DF-pilot","DF-controls","DF-finite","DF-trained")] == [21,36,3,3]
    for c in launcher.rv.MILESTONES["DF-trained"]["cocotb"]:
        assert c["default_params"]["FAI_W"] == 5_000_000 and "FAI_W" not in c["params"]
        assert c["env"]["CXL_FOLLOWUP_WARMUP"] == 10_000_000
        assert c["env"]["CXL_FOLLOWUP_MEASURE"] == 100_000
        assert c["env"]["CXL_FOLLOWUP_INFRA"] == 0


@pytest.mark.parametrize("bad",[None,"missing","duplicate","wrong_seed","failed","nonzero_exit","empty"])
def test_exact_job_matrix_rejection(bad):
    sys.path.insert(0,str(ROOT.parent/"scripts"))
    from run_descriptor_followup import check_job_matrix
    configs = [dict(name="finite",seeds=[509])]
    steps = [dict(kind="cocotb",name="cocotb:finite_seed509",seed=509,status="PASS",
                  exit_codes=dict(verilator=0,make=0,sim=0))]
    if bad == "missing": steps = []
    if bad == "duplicate": steps += copy.deepcopy(steps)
    if bad == "wrong_seed": steps[0]["seed"] = 510
    if bad == "failed": steps[0]["status"] = "FAIL"
    if bad == "nonzero_exit": steps[0]["exit_codes"]["make"] = 1
    if bad == "empty": configs,steps = [],[]
    if bad:
        with pytest.raises(AssertionError): check_job_matrix(configs,steps)
    else:
        check_job_matrix(configs,steps)


@pytest.mark.parametrize("milestone",["DF-pilot","DF-trained"])
@pytest.mark.parametrize("gate",[False,True])
@pytest.mark.parametrize("failed",[False,True])
def test_summary_never_adopts_pilot_as_production(tmp_path,milestone,gate,failed):
    sys.path.insert(0,str(ROOT.parent/"scripts"))
    from run_descriptor_followup import FollowupRun, register
    import run_verify
    register()
    run = object.__new__(FollowupRun)
    run.out,run.milestone,run.run_id,run.t0 = tmp_path,milestone,"unit",time.time()
    run.args = SimpleNamespace(lint_only=False)
    run.smoke,run.n_filter,run.seeds_override = False,None,None
    run.entry = run_verify.MILESTONES[milestone]
    run.steps = [dict(kind="lint",status="FAIL" if failed else "PASS",order=1)]
    if gate: run.steps.append(dict(kind="scope",status="PASS",order=2))
    result = run.write_summary(final=True)
    import json
    summary = json.loads((tmp_path/"summary.json").read_text())
    assert summary["production_evidence"] == (gate and milestone == "DF-trained" and not failed)
    assert summary["milestone_acceptance_scope"] == (gate and milestone != "DF-pilot" and not failed)
    assert result == ("INFRA_SMOKE_" if milestone == "DF-pilot" else "") + ("FAIL" if failed else "PASS")
