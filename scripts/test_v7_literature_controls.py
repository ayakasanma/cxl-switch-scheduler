from concurrent.futures import ProcessPoolExecutor
from statistics import fmean

import pytest

import run_v7_literature_controls as run


@pytest.mark.parametrize("policy", run.KNEE + ("BLISS-inspired",))
def test_conservation_and_determinism(policy):
    options = dict(heavy_work=100, initial=run.LHHH, heavy_p=0.84)
    result = run.simulate(policy, 6201, "p2", **options)
    assert result == run.simulate(policy, 6201, "p2", **options)
    assert result["generated"] == result["accepted"] == result["fired"]
    assert all(result["sparse_generated"][source] > 0 for source in (1, 2, 3))
    assert result["sparse"]["g2f"]["count"] == sum(result["sparse_generated"])
    assert result["heavy_gaps"][0]["wall"]["max"] >= result["heavy_gaps"][0]["ready"]["max"]


@pytest.mark.parametrize("initial", (run.ALL_HIGH, run.LHHH))
def test_finite_heavy_pair(initial):
    options = dict(heavy_p=0.84, sparse_p=0.02, heavy_work=1500, initial=initial)
    mixed = run.simulate("CGOF (2:1)", 6201, "p2", **options)
    isolated = run.simulate("CGOF (2:1)", 6201, "p2", isolated=True, **options)
    assert mixed["fired"][0] == isolated["fired"][0] == 1500
    assert all(mixed["generated"][source] > 0 for source in (1, 2, 3))
    assert isolated["generated"][1:] == [0, 0, 0]
    assert run.paired_rows([mixed, isolated]) == ({6201: mixed}, {6201: isolated})


def test_paired_bootstrap_uses_seed_alignment():
    assert run.paired_ci({1: 2, 2: 10_001}, {2: 10_000, 1: 1}) == {
        "mean": 1, "ci95": [1, 1], "n": 2}
    assert run.mean_ci([1, 2, 6, 11]) == run.mean_ci([1, 2, 6, 11])
    with pytest.raises(AssertionError):
        run.paired_ci({1: 1}, {2: 1})


@pytest.mark.parametrize("policy, order", (
    ("WRR_1_2_2_2", [0, 1, 1, 2, 2, 3, 3]),
    ("IWRR_1_2_2_2", [0, 1, 2, 3, 1, 2, 3]),
    ("WRR_1_1_1_1", [0, 1, 2, 3]),
    ("RR1", [0, 1, 2, 3]),
))
def test_saturated_grant_order(policy, order):
    model = run.new_model(policy, initial=run.LHHH)
    observed = []
    for cycle in range(2 * len(order) + 1):
        view = model.view(True)
        model.commit(True, [True] * 4, [cycle * 4 + source for source in run.SOURCES])
        if view.fire:
            observed.append(view.out_source)
    assert observed == order * 2


def test_scaled_credit_uses_live_classes_and_keeps_held_choice():
    model = run.new_model("CGOF_5_10_10_10_OF", initial=run.LHHH)
    model.commit(True, [True] * 4, [0, 1, 2, 3])
    assert model.choice().credits == (5, 10, 10, 10)
    model.commit(False)
    held = model.choice()
    model.cls = ["H", "L", "H", "B_L"]
    assert model.choice() == held
    model.commit(True)
    model.credits = [0] * 4
    assert model.choice().credits == (10, 5, 10, 5)


def test_class_quota_matches_target_under_backlog():
    result = run.simulate("Class_6_1", 6201, "p1-saturated", initial=run.LHHH,
                          horizon=701, saturated=True)
    assert result["active_grants"] == [100, 200, 200, 200]


def test_synchronized_bursts_hold_rate_and_finish_all_descriptors():
    mixed = run.simulate("RR1", 529, "p3", initial=run.LHHH, burst=32, phase="synchronized")
    assert mixed["generated"] == mixed["accepted"] == mixed["fired"] == [102_400, 800, 800, 800]
    assert mixed["sparse"]["g2f"]["count"] == 2400
    assert mixed["active_grants"][0] < mixed["generated"][0]


def test_role_switch_boundaries_and_latency_cohorts():
    options = dict(window=25_000, roles=(0, 0, 1, 1), heavy_work=87_500, heavy_p=0.8, sparse_p=0.02)
    results = {name: run.simulate(name, 7401, "p4a", **options)
               for name in ("Main", "FAI-ImmBuf", "CGOF (2:1)")}
    main, alg2, cgof = (results[name] for name in ("Main", "FAI-ImmBuf", "CGOF (2:1)"))
    main_states = [("B_H", "H"), ("L", "H"), ("B_L", "B_H"), ("H", "L")]
    alg2_states = [("BUFFER_P_LOW", "STABLE_HIGH"), ("STABLE_LOW", "STABLE_HIGH"),
                   ("BUFFER_P_HIGH", "BUFFER_P_LOW"), ("STABLE_HIGH", "STABLE_LOW")]
    for result, states in ((main, main_states), (alg2, alg2_states), (cgof, main_states)):
        assert [row["closing_cycle"] for row in result["boundaries"]] == [24999, 49999, 74999, 99999]
        assert [tuple(row["classes"][:2]) for row in result["boundaries"]] == states
        assert all(result["windows"][index]["count"] > 0 for index in range(4))
        assert sum(value["count"] for value in result["windows"].values()) == result["sparse"]["g2f"]["count"]
    assert main["windows"] != alg2["windows"]


def test_clear_counts_idle_and_stalled_clocks():
    model = run.new_model("BLISS-inspired", clear_interval=4)
    for ready in (True, False, False):
        model.commit(ready)
    assert model.clears == 0 and model.since_clear == 3
    model.commit(False)
    assert model.clears == 1 and model.since_clear == 0


def test_burst_streaks_apply_blacklists_with_no_clear():
    row = run.simulate("BLISS-inspired", 529, "p4b-observe",
                       interval=100_000_000, observe_blacklist=True)
    observed = row["blacklist_observations"]
    assert observed["clear_edges"] == 0
    assert observed["activations_by_source"][1:] == [1, 1, 1]
    assert observed["all_blacklisted_sparse_fires"] > 0


def replay_bliss(seed):
    row = run.simulate("BLISS-inspired", seed, "p4b", interval=10_000)
    assert row["windows"]["B"]["count"] == 2400
    return row["windows"]["B"]["p99_nearest_rank"]


def test_bliss_reproduces_20_seed_rtl_arm_b_anchor():
    with ProcessPoolExecutor(max_workers=8) as pool:
        observed = list(pool.map(replay_bliss, run.TRAINED))
    assert fmean(observed) == 33.00
    evidence = run.mine_p0()["raw"]["trained_rtl"]["BLISS-inspired"]
    assert observed == [evidence[seed]["B"] for seed in run.TRAINED]


def test_rtl_mining_recovers_all_rr1_seeds_and_quota_expiries():
    evidence = run.mine_p0()["summary"]
    assert evidence["arm_means"]["RR1"]["A"]["mean"] == 2
    assert evidence["arm_means"]["RR1"]["B"]["mean"] == 16.65
    assert evidence["arm_means"]["RR1"]["B"]["n"] == 20
    assert evidence["rr_status"]["RR1"]["area"] is None
    assert evidence["paired_deltas_by_baseline"]["RR10"]["RR1"]["B"]["ci95"] == [-1.5, -0.6]
    assert evidence["seed509_main_sq"]["queued_high_distribution"] == {2: 1, 4: 1, 6: 5}
    assert evidence["seed509_main_sq"]["ready_low_while_high_wait"] == 1437
