import pytest

import generate_v7_figures as figures


@pytest.fixture(scope="module")
def evidence():
    return figures.collect()


def test_trained_and_near_rtl_coordinates(evidence):
    assert evidence["trained"] == {
        "FCFS": (33.45, 3.5), "RR1": (16.65, 3.05), "RR10": (17.70, 17),
        "Main": (21.05, 11), "FAI-ImmBuf": (21.35, 11),
        "BLISS-inspired": (33, 8.85), "CGOF (2:1)": (12.35, 5.10),
    }
    assert evidence["near"] == {"CGOF (1:1)": (3, 9.45), "CGOF (2:1)": (4, 10.85)}
    assert "RR1 & 1.03 & 1.03 & 1.03 & 2.00 & 4 & 8.13 & 8.13 & 8.13 & 16.65 & 26" in figures.make_tex(evidence)


def test_trained_request_delay_metrics(evidence):
    delays = evidence["request_delays"]
    assert delays["Main"]["B"] == (pytest.approx((239102.55, 9.20, 9.32, 9.20), abs=0.005), 21.05, 34)
    assert delays["CGOF (2:1)"]["B"] == (pytest.approx((239102.55, 6.09, 6.10, 6.09), abs=0.005), 12.35, 19)
    assert all(result[0][0] == 239102.55 for profiles in delays.values() for result in profiles.values())
    table = figures.make_tex(evidence)
    assert "Independent arrivals" in table and "Eight-request bursts" in table
    assert "Arm " not in table


def test_matched_ordering_and_capacity(evidence):
    assert evidence["p1_sparse"]["Class_6_1"] == (3.25, 9.65)
    assert evidence["p1_sparse"]["IWRR_1_2_2_2"] == (5.45, 8.20)
    assert evidence["p1_sparse"]["CGOF_5_10_10_10_OF"] == (7.90, 12.00)
    assert [evidence["p2"][(rho, "CGOF (2:1)")]["delta_completion_cycles"]["mean"]
            for rho in (0.5, 0.8, 0.95, 1.0, 1.1)] == [0.4, 0.25, 3.65, 84.95, 1587.7]
    assert evidence["lag"][("near", "CGOF (2:1)")] == 4.95
    assert evidence["capacity"]["over"]["policies"]["CGOF(2:1)"]["completion_delta_vs_main_cycles"] == [0, 0, 1, 1, 0]


def test_dynamic_cohorts_keep_separate_coordinates(evidence):
    assert evidence["anchors"] == {"Main": (19, 14), "CGOF (1:1)": (3, 9), "CGOF (2:1)": (4, 11)}
    assert evidence["dynamic_points"] == {"Main": (19, 12.35), "CGOF (1:1)": (3, 9.45), "CGOF (2:1)": (4, 10.8)}
    assert evidence["dynamic"]["seed_audit"]["seeds"] == list(range(7401, 7421))
    assert [row["mean_delta"] for row in evidence["dynamic"]["contrasts"]] == [15, 1, 13.9]
    assert evidence["roles"]["FAI-ImmBuf"] == [18.3, 13, 17.55, 13.15]
    assert evidence["cadence"][100_000_000] == 33.4


def test_latency_example_uses_separate_distributions(evidence):
    for stage, expected in zip(figures.DELAY_STAGES, ((3.50, 7), (2.54, 4), (6.04, 11))):
        stats = evidence["latency_example"][stage]
        assert stats["count"] == sum(stats["histogram"].values()) == 2400
        delays = sorted(int(delay) for delay, count in stats["histogram"].items() for _ in range(count))
        assert (sum(delays) / 2400, delays[2375]) == (stats["mean"], stats["p99"]) == expected


def test_figures_write_expected_stems(evidence, tmp_path, monkeypatch):
    monkeypatch.setattr(figures, "OUT", tmp_path)
    figures.style()
    for render in (figures.make_latency, figures.make_pareto, figures.make_ordering,
                   figures.make_knee, figures.make_dynamic):
        render(evidence)
    paths = sorted(tmp_path.glob("*.pdf"))
    assert [path.stem for path in paths] == [
        "v7-dynamic-recovery-panel", "v7-knee-capacity-panel", "v7-ordering-panel", "v7-pareto-frontier",
        "v7-request-delay",
    ]
    assert all(path.read_bytes().startswith(b"%PDF-") for path in paths)
    assert (tmp_path / "v7-request-delay.png").read_bytes().startswith(b"\x89PNG\r\n\x1a\n")
    svg = (tmp_path / "v7-request-delay.svg").read_text(encoding="utf-8")
    assert "Before FIFO entry" in svg and "Switch output" in svg and "P99 11" in svg
