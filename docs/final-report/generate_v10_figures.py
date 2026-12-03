"""Generate the v10 evidence figures, LaTeX result tables, and manifest from pinned records.

This script reads accepted local Track 1 (v9) and Track 2 (E3a, E3b Stage 1/2, E4b)
evidence only. It verifies all upstream SHA-256 hashes before rendering and never edits
v7, v8, or v9 artifacts.
"""
from __future__ import annotations

from collections import Counter
import hashlib
import json
from pathlib import Path
import re
from statistics import mean

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
OUT = HERE / "generated" / "figures" / "v10"
TEX = HERE / "generated" / "v10_results.tex"
MANIFEST = HERE / "generated" / "v10_figure_manifest.json"

PINS = {
    "docs/reviews/v7-literature-controls-20261118.json":
        "ca99bf256a84310596c83b16fe76f756d130bfd6eded1fc55ae9a1c52804592b",
    ".setup-logs/implementation/cgof-n-screen-20261119/holdout-results.json":
        "956ce95f07a151fc8e6e1c3b55d18f0610a9ccec411146362e74cc1785a8d1fd",
    "artifacts/implementation/v9-model-controls-20261128/manifest.json":
        "130b936a41b281b679b3d226113e9fef302b997af9a2bf9b175c185ec3d2f0c2",
    "artifacts/implementation/v9-model-controls-20261128/summary.json":
        "2a505968c298df08e7ab786f4b2d5294fc39751e7a46973e4930ebf1948d1e01",
    "artifacts/implementation/v9-model-controls-20261128/e1-drain-holdout.json":
        "16a5131fcb695cc0d117b81b2b5d8756aa281a4743e9dcf7a367b229c57d437e",
    "artifacts/implementation/v9-model-controls-20261128/e2-burst-matched-share.json":
        "f63ca736acad257bdd2437c70b350c7681f1c66e918cc0b9de5e9bd812835d7d",
    "artifacts/implementation/v9-e4b-n16-rtl-20261128/full/manifest.json":
        "0c13e363edcf87402630377e88763d6db5a3187f3dd4737254a46f4dbc0ffc59",
    "artifacts/implementation/v9-e3b-stage2-burst-20261128/manifest.json":
        "c573349994c640b3cd869eca21a5b3036aad962dec9d3baa20f206d5723a3990",
    "artifacts/fastx/track2-fastx-results-20261128.json":
        "3009f2369e7ef5a6af5a033c309af869e78669eef9a2e0f2fffdc3846e09a264",
    "artifacts/fastx/track2-e3b-stage2-results-20261128.json":
        "b8a96027399d5c6efb5f6429d16579b486e499e4ecb13ffd76a981f97a2ada0f",
    "docs/final-report/generated/figures/plot-data.json":
        "eacbb284a36c8ca5f93af8d28a4b661a51d43465c4167fe38045af3cac98fc2d",
    "docs/final-report/generated/results.tex":
        "843bcd750f319977f6e4ffd98f4711edbe73043c786c49e6c1c4d8d151ad9fa5",
    "docs/CGOF_POWER_RESULTS_2026-11-07.md":
        "79070274f37c43e34c18787ec3328c13cade49c4fe10790b3ff1dcfa27d7322c",
}

TRAINED_ROOT = ROOT / ".setup-logs/implementation/revision-20261024/queue-recovery/prepared-20261024T0108Z/runs"
TRAINED_SET = "e471246171f286ca4970dbf80cecc88d48de66ce9747332a3dbcf125a27ef217"
TRAINED_KEY_MAP = {
    "MAIN": "Main",
    "RR10": "RR10",
    "RR1": "RR1",
    "INSIGHT_WINNER": "CGOF (2:1)",
}
TRAINED_POLICIES = ("Main", "RR10", "RR1", "CGOF (2:1)")
DELAY_STAGES = ("generation_to_acceptance", "acceptance_to_fire", "generation_to_fire")

CALIBRATED_POLICIES = (
    "Class_6_1",
    "Class_12_2",
    "WRR_1_2_2_2",
    "IWRR_1_2_2_2",
    "CGOF_1_2_2_2_OF",
    "CGOF_1_2_2_2_RR",
    "CGOF_2_4_4_4_OF",
)

SHARE_ROWS = (
    ("Class turns (10:10)", "Main_10_10"),
    ("Class turns (6:1)", "Class_6_1"),
    ("Weighted RR (1,2,2,2)", "WRR_1_2_2_2"),
    ("Interleaved WRR (1,2,2,2)", "IWRR_1_2_2_2"),
    ("CGOF 2:1, oldest first", "CGOF_1_2_2_2_OF"),
    ("CGOF 2:1, eligible RR", "CGOF_1_2_2_2_RR"),
)
ROUND_ROWS = (
    ("1x\n(1,2,2,2)", "CGOF_1_2_2_2_OF"),
    ("2x\n(2,4,4,4)", "CGOF_2_4_4_4_OF"),
    ("5x\n(5,10,10,10)", "CGOF_5_10_10_10_OF"),
)

E1A_WORKLOADS = (
    ("per-host", "random", "8/host, indep."),
    ("per-host", "synchronized", "8/host, same-cycle"),
    ("fixed-total", "random", "24 total, indep."),
)
E1B_POLICIES = ("Main", "RR10", "RR1", "CGOF (1:1)", "CGOF (2:1)")
E2_TABLE_ROWS = (
    ("Main (10:10)", "Main_10_10"),
    ("RR10", "RR10"),
    ("RR1", "RR1"),
    ("WRR (1,2,2,2)", "WRR_1_2_2_2"),
    ("IWRR (1,2,2,2)", "IWRR_1_2_2_2"),
    ("CGOF (2:1, OF)", "CGOF_1_2_2_2_OF"),
    ("CGOF (2:1, RR)", "CGOF_1_2_2_2_RR"),
    ("Class (6:1)", "Class_6_1"),
)
MULTIHOST_TABLE_ROWS = (
    ("Eight per Sparse host, independent starts", "per-host", "random"),
    ("Eight per Sparse host, same-cycle start", "per-host", "synchronized"),
    ("24 total Sparse requests, independent starts", "fixed-total", "random"),
)

HW_TABLE_ORDER = (
    "RR1 (E3a)",
    "RR10",
    "FCFS",
    "Main",
    "FAI-ImmBuf",
    "CGOF (1:1, OF)",
    "CGOF (2:1, OF)",
    "CGOF (2:1, RR) Stg. 1",
    "CGOF (2:1, RR) Stg. 2",
)

# Okabe-Ito colorblind-safe palette
BLUE = "#0072B2"
SKY_BLUE = "#56B4E9"
DARK_BLUE = "#005F91"
ORANGE = "#D55E00"
DARK_ORANGE = "#A34300"
GRAY = "#626f77"
DARK_GRAY = "#4D4D4D"
GREEN = "#009E73"
PURPLE = "#CC79A7"
AMBER = "#997000"
DARK = "#252525"
MUTED = "#464646"
GRID = "#e0e4e6"


def require(ok: bool, msg: str) -> None:
    """Raise ValueError if a data or pin invariant fails."""
    if not ok:
        raise ValueError(msg)


def sha(path: Path) -> str:
    """Compute SHA-256 hex digest of a file."""
    return hashlib.sha256(path.read_bytes()).hexdigest()


def load_pinned() -> dict[str, Path]:
    """Verify all pinned upstream SHA-256 hashes and v9 manifest output hashes."""
    loaded: dict[str, Path] = {}
    for rel, want in PINS.items():
        path = ROOT / rel
        require(path.is_file(), f"missing pinned input: {rel}")
        got = sha(path)
        require(got == want, f"hash mismatch {rel}: {got} != {want}")
        loaded[rel] = path

    v9_manifest = json.loads(loaded["artifacts/implementation/v9-model-controls-20261128/manifest.json"].read_bytes())
    require(v9_manifest.get("evidence_kind") == "MODEL_ONLY", "v9 manifest evidence_kind mismatch")
    out_hashes = v9_manifest.get("output_sha256", {})
    require(len(out_hashes) == 3, "unexpected v9 manifest output_sha256 count")
    for rel, expected in out_hashes.items():
        require(rel in PINS and PINS[rel] == expected, f"v9 manifest pin mismatch: {rel}")
        require(sha(ROOT / rel) == expected, f"v9 manifest output hash mismatch: {rel}")
    return loaded


def load_set(files, expected: str) -> list[dict]:
    """Verify directory set SHA-256 and parse all JSON files."""
    paths = sorted(files)
    content = "".join(f"{path.relative_to(ROOT).as_posix()} {sha(path)}\n" for path in paths)
    got = hashlib.sha256(content.encode()).hexdigest()
    require(got == expected, f"raw evidence set hash mismatch: {got} != {expected}")
    return [json.loads(path.read_bytes()) for path in paths]


def _collect_trained_rtl() -> tuple[dict, dict]:
    trained_rows = load_set(
        [
            *TRAINED_ROOT.glob("core/00-n4-confirmation/attempt001/results/*__revision_performance.json"),
            *TRAINED_ROOT.glob("dac/01-insight-confirmation/attempt001/results/*__dac_performance.json"),
        ],
        TRAINED_SET,
    )
    require(len(trained_rows) == 140, "expected 140 trained RTL records")

    groups: dict[str, dict[int, tuple[int, int]]] = {policy: {} for policy in TRAINED_POLICIES}
    for row in trained_rows:
        policy = TRAINED_KEY_MAP.get(row["job"]["policy"])
        if policy is None:
            continue
        seed = row["job"]["seed"]
        cohort = row["metrics"]["cohorts"]["B"]
        phase = row["metrics"]["phases"]["B"]
        require(
            row["status"] == "PASS"
            and row["evidence_kind"] == "RTL"
            and cohort["generated"] == cohort["completed"]
            and seed not in groups[policy],
            f"invalid trained RTL record: {policy} seed {seed}",
        )
        groups[policy][seed] = (
            cohort["pooled_sparse"]["generation_to_fire"]["p99"],
            phase["gaps"][0]["samples"]["inter_service"]["wall_cycles"]["max"],
        )

    require(
        all(sorted(group) == list(range(529, 549)) for group in groups.values()),
        "unpaired trained RTL cohort",
    )
    paired_diff = [
        groups["RR10"][seed][0] - groups["CGOF (2:1)"][seed][0]
        for seed in range(529, 549)
    ]
    require((min(paired_diff), max(paired_diff)) == (4, 8), "trained paired RR10-CGOF contrast mismatch")
    trained = {policy: [groups[policy][seed] for seed in range(529, 549)] for policy in TRAINED_POLICIES}

    example = next(
        row for row in trained_rows
        if row["job"]["policy"] == "INSIGHT_WINNER" and row["job"]["seed"] == 529
    )
    require(
        example["selected_policy"] == "DAC2" and example["job"]["ready"] == "always",
        "seed 529 latency example configuration mismatch",
    )
    latency_example = example["metrics"]["cohorts"]["B"]["pooled_sparse"]
    require(
        all(latency_example[stage]["count"] == 2400 for stage in DELAY_STAGES),
        "seed 529 latency example count mismatch",
    )
    return trained, latency_example


def _collect_e1_and_e2(
    records: dict[str, dict],
    e4b_manifest: dict,
    s2b_manifest: dict,
) -> tuple[dict, dict, dict, dict, dict]:
    summary = records["artifacts/implementation/v9-model-controls-20261128/summary.json"]
    e1 = records["artifacts/implementation/v9-model-controls-20261128/e1-drain-holdout.json"]
    e2 = records["artifacts/implementation/v9-model-controls-20261128/e2-burst-matched-share.json"]
    holdout = records[".setup-logs/implementation/cgof-n-screen-20261119/holdout-results.json"]

    require(summary["evidence_kind"] == "MODEL_ONLY", "v9 summary evidence_kind mismatch")
    require(e1["evidence_kind"] == "MODEL_ONLY" and e2["evidence_kind"] == "MODEL_ONLY", "e1/e2 evidence mismatch")
    require(
        holdout["status"] == "MODEL_ONLY_EXPLORATORY"
        and holdout["phase"] == "holdout"
        and len(holdout["rows"]) == 300,
        "holdout cohort mismatch",
    )
    holdout_match = summary["e1"]["holdout_match"]
    require(
        holdout_match["matched_rows"] == 300
        and holdout_match["sha256"] == PINS[".setup-logs/implementation/cgof-n-screen-20261119/holdout-results.json"],
        "e1 holdout_match verification failed",
    )

    calibration = summary["e2"]["saturated_calibration"]
    require(set(calibration) == set(CALIBRATED_POLICIES), "calibrated policy set mismatch")
    for pol in CALIBRATED_POLICIES:
        cal = calibration[pol]
        require(
            cal["active_fires"] == [3000, 6000, 6000, 6000] and cal["total"] == 21000,
            f"saturated calibration mismatch for {pol}",
        )

    require(len(e1["e1a_rows"]) == 600 and len(e1["e1b_rows"]) == 200, "e1 row count mismatch")

    # Verify E4b N16 RTL manifest (300/300 BIT_EXACT with continued_p090)
    require(
        e4b_manifest.get("evidence_kind") == "RTL_SIM"
        and e4b_manifest.get("status") == "PASS"
        and e4b_manifest["summary"]["lint_passed"] == 5
        and e4b_manifest["summary"]["builds_passed"] == 5
        and e4b_manifest["summary"]["runs_passed"] == 300
        and e4b_manifest["summary"]["bit_exact_holdout_matches"] == 300
        and e4b_manifest["summary"]["pin_checks_total"] == 23720630
        and len(e4b_manifest["rows"]) == 300,
        "E4b RTL manifest validation failed",
    )
    e1a_lookup = {
        (r["demand"], r["timing"], r["seed"], r["policy"]): r
        for r in e1["e1a_rows"]
        if r["drain_mode"] == "continued_p090"
    }
    e4b_groups: dict[tuple[str, str, str], list[dict]] = {}
    for row in e4b_manifest["rows"]:
        key = (row["demand"], row["timing"], row["seed"], row["policy"])
        model_row = e1a_lookup.get(key)
        require(model_row is not None, f"missing E1a model pair for {key}")
        require(
            row.get("evidence_kind") == "RTL_SIM"
            and row.get("holdout_parity") == "BIT_EXACT"
            and row.get("runner_holdout_parity") == "BIT_EXACT",
            f"E4b row parity/kind invalid: {key}",
        )
        for field in ("sparse_p99", "heavy_max_gap", "drain_cycles", "heavy_done", "total_cycles"):
            require(row[field] == model_row[field], f"E4b vs E1a mismatch on {key} {field}")
        e4b_groups.setdefault((row["demand"], row["timing"], row["policy"]), []).append(row)

    e4b_deltas: dict[tuple[str, str], list[int]] = {}
    for demand, timing, _ in E1A_WORKLOADS:
        by_seed: dict[int, dict[str, dict]] = {}
        for pol in E1B_POLICIES:
            rows = e4b_groups[(demand, timing, pol)]
            require(sorted(r["seed"] for r in rows) == list(range(18501, 18521)), f"missing E4b seeds {demand}/{timing}/{pol}")
            for r in rows:
                by_seed.setdefault(r["seed"], {})[pol] = r
        deltas = []
        for seed in range(18501, 18521):
            pair = by_seed[seed]
            require(len({r["trace"] for r in pair.values()}) == 1, f"unpaired E4b seed {seed}")
            deltas.append(pair["CGOF (2:1)"]["sparse_p99"] - pair["RR10"]["sparse_p99"])
        want_mean = (
            summary["e1"]["e1a_drain_sensitivity"][f"{demand}/{timing}"]["continued_p090"]
            ["paired_contrasts"]["CGOF (2:1) minus RR10"]["sparse_p99"]["mean"]
        )
        require(mean(deltas) == want_mean, f"E4b delta mean mismatch for {demand}/{timing}")
        e4b_deltas[(demand, timing)] = deltas

    # Verify E3b Stage 2 N4 burst RTL (20/20 BIT_EXACT with E2a CGOF_1_2_2_2_RR)
    require(
        s2b_manifest.get("evidence_kind") == "RTL_SIM"
        and s2b_manifest.get("status") == "PASS"
        and s2b_manifest["summary"]["runs_passed"] == 20
        and s2b_manifest["summary"]["bit_exact_holdout_matches"] == 20
        and s2b_manifest["summary"]["pin_checks_total"] == 29692280
        and len(s2b_manifest["rows"]) == 20,
        "E3b Stage 2 burst RTL manifest validation failed",
    )
    e2a_rr_lookup = {
        r["seed"]: r
        for r in e2["rows"]
        if r["arm"] == "independent_bursts" and r["policy"] == "CGOF_1_2_2_2_RR"
    }
    for row in s2b_manifest["rows"]:
        m_row = e2a_rr_lookup[row["seed"]]
        require(
            row.get("evidence_kind") == "RTL_SIM"
            and row.get("holdout_parity") == "BIT_EXACT"
            and row["sparse_p99"] == m_row["sparse_p99"]
            and row["heavy_max_wall_gap"] == m_row["heavy_max_wall_gap"]
            and row["heavy_max_ready_gap"] == m_row["heavy_max_ready_gap"]
            and abs(row["sparse_g2f_mean"] - m_row["sparse_g2f_mean"]) < 1e-12,
            f"Stage 2 burst RTL vs E2a mismatch on seed {row['seed']}",
        )

    e1b_sweep = summary["e1"]["e1b_synchrony_sweep"]
    require(set(e1b_sweep) == {"1", "4", "8", "15"}, "E1b sync_hosts keys mismatch")
    for key in ("1", "4", "8", "15"):
        require(set(e1b_sweep[key]["policies"]) == set(E1B_POLICIES), f"E1b policies missing at sync={key}")
    for sync in (4, 8):
        rows = [r for r in e1["e1b_rows"] if r["sync_hosts"] == sync and r["drain_mode"] == "continued_p090"]
        require(len(rows) == 100, f"E1b row count mismatch at sync={sync}")
        for pol in E1B_POLICIES:
            prows = [r for r in rows if r["policy"] == pol]
            require(sorted(r["seed"] for r in prows) == list(range(18501, 18521)), f"E1b seeds mismatch {sync}/{pol}")
            require(
                mean(r["sparse_p99"] for r in prows) == e1b_sweep[str(sync)]["policies"][pol]["sparse_p99"]["mean"],
                f"E1b summary mismatch at {sync}/{pol}",
            )

    require(len(e2["rows"]) == 600, "E2 raw row count mismatch")
    e2_arms = summary["e2"]["arms"]
    for arm_key, arm_summary in e2_arms.items():
        arm_rows = [r for r in e2["rows"] if r["arm"] == arm_key]
        for pol, metrics in arm_summary["policies"].items():
            prows = [r for r in arm_rows if r["policy"] == pol]
            require(sorted(r["seed"] for r in prows) == list(range(529, 549)), f"E2 seeds mismatch {arm_key}/{pol}")
            require(
                abs(mean(r["sparse_p99"] for r in prows) - metrics["sparse_p99"]["mean"]) < 1e-12
                and abs(mean(r["heavy_max_wall_gap"] for r in prows) - metrics["heavy_max_wall_gap"]["mean"]) < 1e-12,
                f"E2 summary cross-check mismatch {arm_key}/{pol}",
            )

    return summary, e4b_deltas, e4b_groups, e1b_sweep, e2_arms


def _parse_power_ranges(power_md_text: str) -> dict[str, tuple[float, float]]:
    """Parse N4 total power ranges (mW) across matched seeds 509-511 A/B from CGOF_POWER_RESULTS."""
    values: dict[str, list[float]] = {
        "FCFS": [],
        "RR10": [],
        "Main": [],
        "CGOF (1:1, OF)": [],
        "CGOF (2:1, OF)": [],
    }
    pat = re.compile(r"^\|\s*5(?:09|10|11)/[AB]\s*\|\s*([0-9.]+)\s*\|\s*([0-9.]+)\s*\|\s*([0-9.]+)\s*\|\s*([0-9.]+)\s*\|\s*([0-9.]+)\s*\|")
    for line in power_md_text.splitlines():
        m = pat.match(line.strip())
        if m:
            values["FCFS"].append(float(m.group(1)))
            values["RR10"].append(float(m.group(2)))
            values["Main"].append(float(m.group(3)))
            values["CGOF (1:1, OF)"].append(float(m.group(4)))
            values["CGOF (2:1, OF)"].append(float(m.group(5)))
    for pol, vals in values.items():
        require(len(vals) == 6, f"expected 6 power rows for {pol}, got {len(vals)}")
    return {pol: (min(vals), max(vals)) for pol, vals in values.items()}


def _collect_hardware(
    track2_s1: dict,
    track2_s2: dict,
    results_tex: str,
    plot_data: dict,
    power_md_text: str,
) -> dict[str, dict]:
    """Validate and assemble the complete 9-row SAED32 hardware matrix across N=4, 8, 16."""
    require(track2_s1.get("campaign_status") == "AUDITED", "Track 2 Stage 1 not AUDITED")
    require(track2_s2.get("campaign_status") == "AUDITED" and track2_s2.get("power") == "NOT_RUN", "Track 2 Stage 2 status invalid")

    s2_by_n = {c["n_src"]: c for c in track2_s2["cases"]}
    s1_by_n = {c["n_src"]: c for c in track2_s1["cases"] if c["track"] == "e3b"}
    e3a_by_n = {c["n_src"]: c for c in track2_s1["cases"] if c["track"] == "e3a"}
    require(set(s2_by_n) == {4, 8, 16} and set(s1_by_n) == {4, 8, 16} and set(e3a_by_n) == {4, 8, 16}, "incomplete N matrix")

    expected_ff_drop = {4: -2080, 8: -4128, 16: -8224}
    for n in (4, 8, 16):
        c2 = s2_by_n[n]
        c1 = s1_by_n[n]
        ca = e3a_by_n[n]
        for label, case in (("E3b Stage 2", c2), ("E3b Stage 1", c1), ("E3a RR1", ca)):
            require(
                case["state"] == "AUDITED"
                and all(case["audit_gates"].values())
                and case["exits"]["dc_exit"] == 0
                and case["exits"]["pt_exit"] == 0
                and case["exits"]["fm_exit"] == 0
                and case["formal"]["verify_return"] == 1
                and case["formal"]["failing"] == 0
                and case["timing"]["unconstrained_endpoints"] == 0
                and case["timing"]["setup"]["tns_ns"] == 0.0
                and case["timing"]["hold"]["tns_ns"] == 0.0,
                f"FastX gate failure on N={n} {label}",
            )
        require(
            c2["area"]["sequential_cells"] - c1["area"]["sequential_cells"] == expected_ff_drop[n]
            and c2["timestamp_storage"]["netlist_ts_mem_ff_instances"] == 0
            and c2["timestamp_storage"]["netlist_arrival_counter_ff_instances"] == 0
            and c2["formal"]["unread_registers_not_compared"] == 0
            and c2["timestamp_storage"]["netlist_policy_i_head_ts_occurrences"] == 3
            and c2["timestamp_storage"]["i_head_ts_only_unused_tied_zero_interface"] is True,
            f"Stage 2 elimination invariant mismatch at N={n}",
        )

    # Parse FCFS (N=4,8,16) and FAI-ImmBuf (N=4) from results.tex
    fcfs_area_m = re.search(r"\\newcommand\{\\AreaFCFS\}\{\(4,([0-9.]+)\)\s*\(8,([0-9.]+)\)\s*\(16,([0-9.]+)\)\}", results_tex)
    fcfs_setup_m = re.search(r"\\newcommand\{\\SetupFCFS\}\{\(4,([0-9.]+)\)\s*\(8,([0-9.]+)\)\s*\(16,([0-9.]+)\)\}", results_tex)
    immbuf_area_m = re.search(r"Total area \(library units\)\s*&\s*110089\.846\s*&\s*([0-9.]+)\s*\\\\", results_tex)
    immbuf_setup_m = re.search(r"Setup slack \(ns\)\s*&\s*10\.496409\s*&\s*([0-9.]+)\s*\\\\", results_tex)
    require(all([fcfs_area_m, fcfs_setup_m, immbuf_area_m, immbuf_setup_m]), "failed to parse FCFS/FAI-ImmBuf from results.tex")

    fcfs_area_k = {4: float(fcfs_area_m.group(1)), 8: float(fcfs_area_m.group(2)), 16: float(fcfs_area_m.group(3))}
    fcfs_area = {n: v * 1000.0 for n, v in fcfs_area_k.items()}
    fcfs_setup = {4: float(fcfs_setup_m.group(1)), 8: float(fcfs_setup_m.group(2)), 16: float(fcfs_setup_m.group(3))}
    # Cross-check N4 FCFS and Main/RR10/CGOF2 against plot-data.json
    p_area_map = {item["policy"]: float(item["whole_cell_area"]) for item in plot_data["primary_area"]}
    require(abs(fcfs_area[4] - p_area_map["fcfs"]) < 1e-4, "FCFS N4 area mismatch vs plot-data.json")

    sb_by_n = {entry["n_src"]: entry for entry in track2_s2["side_by_side"]}
    require(abs(sb_by_n[4]["references"]["CGOF (2:1, OF)"]["area_um2"]["total_cell"] - float(plot_data["dac_area"])) < 1e-4, "CGOF2 N4 area mismatch vs plot-data.json")
    require(abs(sb_by_n[4]["references"]["Main"]["area_um2"]["total_cell"] - p_area_map["fai-main"]) < 1e-4, "Main N4 area mismatch vs plot-data.json")
    require(abs(sb_by_n[4]["references"]["RR10"]["area_um2"]["total_cell"] - p_area_map["rr"]) < 1e-4, "RR10 N4 area mismatch vs plot-data.json")

    power_ranges = _parse_power_ranges(power_md_text)

    hw: dict[str, dict] = {pol: {"area": {}, "setup": {}, "power": power_ranges.get(pol)} for pol in HW_TABLE_ORDER}
    for n in (4, 8, 16):
        sb = sb_by_n[n]
        refs = sb["references"]
        for dst, src in (
            ("RR1 (E3a)", "E3a RR1"),
            ("RR10", "RR10"),
            ("Main", "Main"),
            ("CGOF (1:1, OF)", "CGOF (1:1, OF)"),
            ("CGOF (2:1, OF)", "CGOF (2:1, OF)"),
            ("CGOF (2:1, RR) Stg. 1", "E3b Stage 1"),
        ):
            hw[dst]["area"][n] = refs[src]["area_um2"]["total_cell"]
            hw[dst]["setup"][n] = refs[src]["setup"]["worst_slack_ns"]
        hw["CGOF (2:1, RR) Stg. 2"]["area"][n] = sb["E3b Stage 2"]["area_um2"]["total_cell"]
        hw["CGOF (2:1, RR) Stg. 2"]["setup"][n] = sb["E3b Stage 2"]["setup"]["worst_slack_ns"]
        hw["FCFS"]["area"][n] = fcfs_area[n]
        hw["FCFS"]["setup"][n] = fcfs_setup[n]

    hw["FAI-ImmBuf"]["area"][4] = float(immbuf_area_m.group(1))
    hw["FAI-ImmBuf"]["setup"][4] = float(immbuf_setup_m.group(1))
    return hw


def collect() -> dict:
    """Load, verify, and return all pinned data needed for v10 figures and tables."""
    paths = load_pinned()
    records = {
        rel: json.loads(path.read_bytes())
        for rel, path in paths.items()
        if rel.endswith(".json")
    }
    results_tex = paths["docs/final-report/generated/results.tex"].read_text(encoding="utf-8")
    power_md_text = paths["docs/CGOF_POWER_RESULTS_2026-11-07.md"].read_text(encoding="utf-8")

    v7 = records["docs/reviews/v7-literature-controls-20261118.json"]
    require(v7["status"] == "PASS" and v7["model_evidence_kind"] == "MODEL_ONLY", "v7 control record invalid")
    sparse_rows = [r for r in v7["p1"]["rows"] if r["study"] == "p1-sparse"]
    require(len(sparse_rows) == 8, "p1-sparse row count mismatch")
    p1_sparse = {
        r["policy"]: (r["mixed_sparse_p99"]["g2f"]["mean"], r["mixed_heavy_gaps"]["wall_max"]["mean"])
        for r in sparse_rows
    }

    trained, latency_example = _collect_trained_rtl()
    summary, e4b_deltas, e4b_groups, e1b_sweep, e2_arms = _collect_e1_and_e2(
        records,
        records["artifacts/implementation/v9-e4b-n16-rtl-20261128/full/manifest.json"],
        records["artifacts/implementation/v9-e3b-stage2-burst-20261128/manifest.json"],
    )
    hw = _collect_hardware(
        records["artifacts/fastx/track2-fastx-results-20261128.json"],
        records["artifacts/fastx/track2-e3b-stage2-results-20261128.json"],
        results_tex,
        records["docs/final-report/generated/figures/plot-data.json"],
        power_md_text,
    )
    return {
        "latency_example": latency_example,
        "trained": trained,
        "p1_sparse": p1_sparse,
        "summary": summary,
        "e4b_deltas": e4b_deltas,
        "e4b_groups": e4b_groups,
        "e1b_sweep": e1b_sweep,
        "e2_arms": e2_arms,
        "hw": hw,
    }


def style() -> None:
    """Configure consistent typography and vector-safe PDF export."""
    plt.rcParams.update({
        "font.family": "DejaVu Sans",
        "font.size": 8.2,
        "axes.spines.top": False,
        "axes.spines.right": False,
        "pdf.fonttype": 42,
        "svg.fonttype": "none",
        "axes.titlesize": 8.6,
        "axes.labelsize": 8.2,
        "xtick.labelsize": 7.8,
        "ytick.labelsize": 7.8,
        "legend.fontsize": 7.6,
    })


def save(fig: plt.Figure, stem: str) -> None:
    """Save deterministic PDF and 220-dpi PNG outputs."""
    OUT.mkdir(parents=True, exist_ok=True)
    fig.savefig(
        OUT / f"{stem}.pdf",
        metadata={"Creator": "CXL report v10", "CreationDate": None, "ModDate": None},
    )
    fig.savefig(OUT / f"{stem}.png", dpi=220)
    plt.close(fig)


def _setup_dot_axis(axis: plt.Axes, labels: list[str] | tuple[str, ...], title: str, xlabel: str) -> None:
    axis.set(
        yticks=range(len(labels)),
        yticklabels=labels,
        ylim=(len(labels) - 0.45, -0.62),
        xlabel=xlabel,
    )
    axis.set_title(title, loc="left", fontweight="bold", pad=6)
    axis.tick_params(axis="y", length=0, pad=5)
    axis.spines["left"].set_visible(False)
    axis.grid(axis="x", color=GRID, linewidth=0.7)
    axis.set_axisbelow(True)


def _plot_count_row(
    axis: plt.Axes,
    values: list[int] | list[float],
    position: int,
    color: str,
    label_side: str = "right",
    diamond_offset: float = -0.29,
) -> None:
    frequencies = Counter(values)
    axis.scatter(
        list(frequencies),
        [position] * len(frequencies),
        s=[6 * count for count in frequencies.values()],
        marker="o",
        facecolors="white",
        edgecolors=color,
        linewidths=0.9,
        zorder=3,
    )
    average = mean(values)
    axis.scatter(average, position + diamond_offset, s=22, c=color, marker="D", zorder=4)
    dx = 5.5 if label_side == "right" else -5.5
    ha = "left" if label_side == "right" else "right"
    axis.annotate(
        f"{average:.2f}",
        (average, position + diamond_offset),
        xytext=(dx, 0),
        textcoords="offset points",
        va="center",
        ha=ha,
        color=color,
        fontsize=7.8,
    )


def plot_request_delay(data: dict) -> None:
    """Fig. 2: Single-run request delay decomposition with pre-FIFO serialization note."""
    stats = data["latency_example"]
    s0 = stats[DELAY_STAGES[0]]
    s1 = stats[DELAY_STAGES[1]]
    total = stats[DELAY_STAGES[2]]

    fig = plt.figure(figsize=(3.35, 2.10))
    ax = fig.add_axes((0, 0, 1, 1), xlim=(0, 1), ylim=(0, 1))
    ax.axis("off")

    ax.text(
        0.03,
        0.965,
        "CGOF (2:1) -- 8-req bursts -- seed 529 (1 RTL run)",
        va="top",
        weight="bold",
        fontsize=7.9,
        color=DARK,
    )
    ax.text(
        0.03,
        0.875,
        f"{total['count']:,} Sparse requests; delays in cycles",
        va="top",
        fontsize=7.7,
        color=MUTED,
    )

    start, admit, finish = 0.15, 0.50, 0.85
    timeline = 0.505
    for pos, title, detail in (
        (start, "Request\ngenerated", "Producer"),
        (admit, "Accepted into\ninput FIFO", "Valid + ready"),
        (finish, "Switch output\ntransfer", "Valid + ready"),
    ):
        ax.text(pos, 0.775, title, ha="center", va="top", weight="bold", fontsize=7.8, color=DARK)
        ax.text(pos, 0.585, detail, ha="center", va="center", fontsize=7.4, color=MUTED)

    for left, right, name, stage_stats, color in (
        (start, admit, "Before FIFO entry", s0, DARK_BLUE),
        (admit, finish, "Inside the switch", s1, DARK_ORANGE),
    ):
        center = (left + right) / 2
        ax.plot([left, right], [timeline, timeline], color=color, lw=2.0)
        ax.text(center, 0.435, name, ha="center", va="center", color=color, weight="bold", fontsize=7.8)
        ax.text(
            center,
            0.358,
            f"Mean {stage_stats['mean']:.2f}, P99 {stage_stats['p99']}",
            ha="center",
            va="center",
            fontsize=7.6,
            color=DARK,
        )

    ax.scatter(
        [start, admit, finish],
        [timeline] * 3,
        s=22,
        facecolor="white",
        edgecolor=DARK,
        linewidth=1.1,
        zorder=3,
    )

    ax.plot([start, start, finish, finish], [0.295, 0.256, 0.256, 0.295], color=DARK, lw=0.9)
    ax.text(
        0.50,
        0.214,
        "Request generation to switch output",
        ha="center",
        va="center",
        weight="bold",
        fontsize=7.8,
        color=DARK,
    )
    ax.text(
        0.50,
        0.154,
        f"Mean {total['mean']:.2f}, P99 {total['p99']}",
        ha="center",
        va="center",
        fontsize=7.7,
        color=DARK,
    )
    ax.text(
        0.50,
        0.014,
        "Pre-FIFO bound (8-req batch): (0+...+7)/8 = 3.50 mean, 7 max.\nEach stage has its own 99th percentile (P99).",
        ha="center",
        va="bottom",
        fontsize=7.1,
        color=MUTED,
        linespacing=1.18,
    )
    save(fig, "request-delay-v10")


def plot_trained_bursts(data: dict) -> None:
    """Fig. 3: Four-host trained RTL burst comparison with explicit count-area legend."""
    groups = data["trained"]
    fig, axes = plt.subplots(
        1,
        2,
        figsize=(6.95, 2.40),
        layout="constrained",
        gridspec_kw={"wspace": 0.10},
    )
    for index, (axis, title) in enumerate(
        zip(axes, ("(a) Sparse request delay (P99)", "(b) Longest Heavy service gap"))
    ):
        _setup_dot_axis(axis, TRAINED_POLICIES, title, "Clock cycles")
        axis.set(xlim=(0, 27.5), xticks=(0, 5, 10, 15, 20, 25), ylim=(3.48, -0.68))
        for position, policy in enumerate(TRAINED_POLICIES):
            rows = groups[policy]
            color = ORANGE if policy == "CGOF (2:1)" else GRAY
            _plot_count_row(axis, [row[index] for row in rows], position, color)

    handles = [
        axes[0].scatter([], [], s=24, c=DARK, marker="D", label="Mean across 20 runs"),
        axes[0].scatter([], [], s=6, facecolors="white", edgecolors=DARK, linewidths=0.9, label="1 run"),
        axes[0].scatter([], [], s=30, facecolors="white", edgecolors=DARK, linewidths=0.9, label="5 runs"),
        axes[0].scatter([], [], s=60, facecolors="white", edgecolors=DARK, linewidths=0.9, label="10 runs"),
    ]
    fig.legend(
        handles=handles,
        loc="outside upper center",
        frameon=False,
        ncol=4,
        columnspacing=1.5,
        handletextpad=0.35,
        fontsize=7.8,
    )
    save(fig, "trained-bursts-v10")


def _annotate_pair(
    axis: plt.Axes,
    x: float,
    y: float,
    side: str,
    color: str,
    pad_pts: float = 3.5,
    fontsize: float = 7.1,
) -> None:
    dx = pad_pts if side == "right" else -pad_pts
    ha = "left" if side == "right" else "right"
    axis.annotate(
        f"{x:.2f}",
        (x, y),
        xytext=(dx, 0),
        textcoords="offset points",
        va="center",
        ha=ha,
        fontsize=fontsize,
        color=color,
    )


def plot_matched_share(data: dict) -> None:
    """Fig. 4: Shared-row matched-share comparison across Bernoulli, E2a burst, and round size."""
    p1 = data["p1_sparse"]
    e2a = data["e2_arms"]["independent_bursts"]["policies"]

    fig = plt.figure(figsize=(7.05, 2.75), layout="constrained")
    gs = fig.add_gridspec(1, 3, width_ratios=[1.18, 1.12, 1.35], wspace=0.12)
    ax_a = fig.add_subplot(gs[0, 0])
    ax_b = fig.add_subplot(gs[0, 1], sharey=ax_a)
    ax_c = fig.add_subplot(gs[0, 2])

    labels_ab = [label for label, _ in SHARE_ROWS]
    _setup_dot_axis(ax_a, labels_ab, "(a) Overload Bernoulli\n(p1-sparse, MODEL_ONLY)", "Clock cycles")
    ax_a.set_title("(a) Overload Bernoulli\n(p1-sparse, MODEL_ONLY)", loc="left", fontweight="bold", fontsize=7.6, pad=6)
    ax_a.set(xlim=(0, 17.4), xticks=(0, 4, 8, 12, 16), ylim=(len(SHARE_ROWS) - 0.45, -0.58))

    _setup_dot_axis(ax_b, labels_ab, "(b) N4 8-req bursts\n(E2a; elig.-RR matches RTL)", "Clock cycles")
    ax_b.set_title("(b) N4 8-req bursts\n(E2a; elig.-RR matches RTL)", loc="left", fontweight="bold", fontsize=7.6, pad=6)
    ax_b.set(xlim=(0, 25.0), xticks=(0, 5, 10, 15, 20, 25), ylim=(len(SHARE_ROWS) - 0.45, -0.58))
    ax_b.tick_params(axis="y", labelleft=False)

    for axis in (ax_a, ax_b):
        for i in range(len(SHARE_ROWS) - 1):
            axis.axhline(i + 0.5, color="#eef1f3", linewidth=0.6, zorder=1)

    sides_a = {
        "Main_10_10": ("left", "right"),
        "Class_6_1": ("right", "right"),
        "WRR_1_2_2_2": ("left", "right"),
        "IWRR_1_2_2_2": ("left", "right"),
        "CGOF_1_2_2_2_OF": ("right", "right"),
        "CGOF_1_2_2_2_RR": ("right", "right"),
    }
    sides_b = {
        "Main_10_10": ("left", "right"),
        "Class_6_1": ("right", "left"),
        "WRR_1_2_2_2": ("right", "right"),
        "IWRR_1_2_2_2": ("right", "right"),
        "CGOF_1_2_2_2_OF": ("right", "right"),
        "CGOF_1_2_2_2_RR": ("right", "right"),
    }

    for pos, (_, key) in enumerate(SHARE_ROWS):
        p99_a, gap_a = p1[key]
        ax_a.scatter(p99_a, pos - 0.14, s=22, c=BLUE, marker="o", zorder=3)
        ax_a.scatter(gap_a, pos + 0.14, s=20, c=ORANGE, marker="D", zorder=3)
        sa_p99, sa_gap = sides_a[key]
        _annotate_pair(ax_a, p99_a, pos - 0.14, sa_p99, DARK_BLUE)
        _annotate_pair(ax_a, gap_a, pos + 0.14, sa_gap, DARK_ORANGE)

        p99_b = e2a[key]["sparse_p99"]["mean"]
        gap_b = e2a[key]["heavy_max_wall_gap"]["mean"]
        ax_b.scatter(p99_b, pos - 0.14, s=22, c=BLUE, marker="o", zorder=3)
        ax_b.scatter(gap_b, pos + 0.14, s=20, c=ORANGE, marker="D", zorder=3)
        sb_p99, sb_gap = sides_b[key]
        _annotate_pair(ax_b, p99_b, pos - 0.14, sb_p99, DARK_BLUE)
        _annotate_pair(ax_b, gap_b, pos + 0.14, sb_gap, DARK_ORANGE)

    labels_c = [label for label, _ in ROUND_ROWS]
    _setup_dot_axis(ax_c, labels_c, "(c) Credit round size\n(p1-sparse, MODEL_ONLY)", "Clock cycles")
    ax_c.set_title("(c) Credit round size\n(p1-sparse, MODEL_ONLY)", loc="left", fontweight="bold", fontsize=7.6, pad=6)
    ax_c.tick_params(axis="y", length=0, pad=3)
    ax_c.set(xlim=(0, 15.5), xticks=(0, 5, 10, 15), ylim=(len(ROUND_ROWS) - 0.45, -0.58))
    for i in range(len(ROUND_ROWS) - 1):
        ax_c.axhline(i + 0.5, color="#eef1f3", linewidth=0.6, zorder=1)

    sides_c = {
        "CGOF_1_2_2_2_OF": ("right", "right"),
        "CGOF_2_4_4_4_OF": ("right", "left"),
        "CGOF_5_10_10_10_OF": ("left", "left"),
    }
    for pos, (_, key) in enumerate(ROUND_ROWS):
        p99_c, gap_c = p1[key]
        ax_c.scatter(p99_c, pos - 0.14, s=22, c=BLUE, marker="o", zorder=3)
        ax_c.scatter(gap_c, pos + 0.14, s=20, c=ORANGE, marker="D", zorder=3)
        sc_p99, sc_gap = sides_c[key]
        _annotate_pair(ax_c, p99_c, pos - 0.14, sc_p99, DARK_BLUE)
        _annotate_pair(ax_c, gap_c, pos + 0.14, sc_gap, DARK_ORANGE)

    legend_handles = [
        ax_a.scatter([], [], s=26, c=BLUE, marker="o", label="Sparse P99"),
        ax_a.scatter([], [], s=24, c=ORANGE, marker="D", label="Longest Heavy gap"),
    ]
    fig.legend(
        handles=legend_handles,
        loc="outside upper center",
        frameon=False,
        ncol=2,
        columnspacing=1.8,
        handletextpad=0.35,
        fontsize=7.8,
    )
    save(fig, "matched-share-v10")


def plot_multihost(data: dict) -> None:
    """Fig. 5: N16 paired E4b RTL P99 differences and E1b synchrony sweep."""
    fig, (ax_a, ax_b) = plt.subplots(
        1,
        2,
        figsize=(7.05, 2.55),
        layout="constrained",
        gridspec_kw={"width_ratios": [0.95, 1.25], "wspace": 0.20},
    )

    labels_a = [label for _, _, label in E1A_WORKLOADS]
    _setup_dot_axis(
        ax_a,
        labels_a,
        "(a) Paired P99 diff (E4b, RTL_SIM)",
        "Sparse P99 diff (cycles; <0 favors CGOF)",
    )
    ax_a.set_title("(a) Paired diff: CGOF(2:1)-RR10 (E4b RTL)", loc="left", fontweight="bold", fontsize=7.8, pad=6)
    ax_a.set(xlim=(-16.5, 3.8), xticks=(-15, -10, -5, 0), ylim=(2.48, -1.14))
    ax_a.plot([0, 0], [2.48, -0.54], color="#49535a", linestyle="--", linewidth=0.9, zorder=2)

    for pos, (demand, timing, _) in enumerate(E1A_WORKLOADS):
        deltas = data["e4b_deltas"][(demand, timing)]
        side = "left" if (demand, timing) == ("per-host", "synchronized") else "right"
        _plot_count_row(ax_a, deltas, pos, BLUE, label_side=side, diamond_offset=-0.27)

    handles_a = [
        ax_a.scatter([], [], s=22, c=BLUE, marker="D", label="Mean"),
        ax_a.scatter([], [], s=6, facecolors="white", edgecolors=BLUE, linewidths=0.9, label="1"),
        ax_a.scatter([], [], s=30, facecolors="white", edgecolors=BLUE, linewidths=0.9, label="5"),
        ax_a.scatter([], [], s=60, facecolors="white", edgecolors=BLUE, linewidths=0.9, label="10 pairs"),
    ]
    ax_a.legend(
        handles=handles_a,
        loc="upper center",
        frameon=True,
        facecolor="white",
        edgecolor="none",
        framealpha=1.0,
        borderpad=0.25,
        ncol=4,
        columnspacing=0.65,
        handletextpad=0.2,
        fontsize=7.2,
    )

    sync_hosts = [1, 4, 8, 15]
    sweep = data["e1b_sweep"]
    styles = {
        "Main": (DARK_GRAY, "s", "-", 1.4, 4.2, "Main", True, 3),
        "RR10": (PURPLE, "^", "-.", 1.3, 4.5, "RR10", True, 3),
        "RR1": (GREEN, "D", ":", 1.4, 3.8, "RR1", True, 4),
        "CGOF (1:1)": (BLUE, "o", "--", 1.3, 5.0, "CGOF (1:1)", False, 4),
        "CGOF (2:1)": (ORANGE, "o", "-", 1.8, 4.4, "CGOF (2:1)", True, 5),
    }
    for pol, (color, marker, ls, lw, ms, label, filled, zorder) in styles.items():
        ys = [sweep[str(s)]["policies"][pol]["sparse_p99"]["mean"] for s in sync_hosts]
        ax_b.plot(
            sync_hosts,
            ys,
            color=color,
            marker=marker,
            linestyle=ls,
            linewidth=lw,
            markersize=ms,
            markerfacecolor=color if filled else "none",
            label=label,
            zorder=zorder,
        )

    floor_ys = [8 * s / 0.90 for s in sync_hosts]
    ax_b.plot(
        sync_hosts,
        floor_ys,
        color=DARK,
        linestyle="--",
        linewidth=1.0,
        alpha=0.85,
        label="8s/0.90 scale",
        zorder=2,
    )
    ax_b.axvspan(3.1, 8.9, color="#f2f5f8", zorder=0)
    ax_b.text(6.6, 5.5, "s=4,8\nMODEL_ONLY", ha="center", va="bottom", fontsize=5.8, color=MUTED)
    ax_b.annotate(
        "s=1\nRTL",
        xy=(1.0, 47.0),
        xytext=(0.75, 118.0),
        ha="left",
        va="bottom",
        fontsize=6.0,
        color=DARK,
        fontweight="bold",
        arrowprops=dict(arrowstyle="-", color="#6c757d", lw=0.6, alpha=0.8),
    )
    ax_b.text(15.0, 7.0, "s=15\nRTL", ha="center", va="bottom", fontsize=6.0, color=DARK, fontweight="bold")

    ax_b.set_title("(b) Synchrony sweep (s=1,15 RTL, s=4,8 model)", loc="left", fontweight="bold", fontsize=7.1, pad=6)
    ax_b.set(
        xlim=(0.3, 25.4),
        xticks=sync_hosts,
        ylim=(0, 312),
        yticks=(0, 50, 100, 150, 200, 250),
        xlabel="Synchronized Sparse hosts (8 reqs/host)",
        ylabel="Sparse P99 (cycles)",
    )
    ax_b.grid(alpha=0.22, linewidth=0.6)
    ax_b.set_axisbelow(True)
    ax_b.legend(
        loc="upper left",
        frameon=False,
        fontsize=6.0,
        handlelength=1.2,
        handletextpad=0.32,
        labelspacing=0.16,
        borderaxespad=0.35,
    )

    # Endpoint callouts at s=15 so overlapping curves remain legible in grayscale
    end_15 = {pol: sweep["15"]["policies"][pol]["sparse_p99"]["mean"] for pol in styles}
    ax_b.text(15.45, end_15["Main"], f"Main: {end_15['Main']:.2f}", ha="left", va="center", fontsize=6.1, color=DARK_GRAY)
    callouts = [
        (end_15["RR1"], 186.0, f"RR1: {end_15['RR1']:.2f} / OF(1:1): {end_15['CGOF (1:1)']:.2f}", GREEN, False),
        (end_15["RR10"], 158.0, f"RR10: {end_15['RR10']:.2f}", PURPLE, False),
        (end_15["CGOF (2:1)"], 130.0, f"OF(2:1): {end_15['CGOF (2:1)']:.2f}", DARK_ORANGE, True),
        (floor_ys[-1], 98.0, f"8s/0.90: {floor_ys[-1]:.2f}", DARK, False),
    ]
    for y_pt, y_lbl, txt, col, bold in callouts:
        ax_b.plot([15.1, 15.65], [y_pt, y_lbl], color=col, lw=0.65, alpha=0.8)
        ax_b.text(
            15.72,
            y_lbl,
            txt,
            ha="left",
            va="center",
            fontsize=6.0,
            color=col,
            fontweight="bold" if bold else "normal",
        )

    save(fig, "multihost-v10")


def plot_hardware_pareto(data: dict) -> None:
    """Fig. 6: Complete SAED32 cell area and pre-layout worst setup slack across N=4, 8, 16."""
    hw = data["hw"]
    ns = [4, 8, 16]

    fig, (ax_a, ax_b) = plt.subplots(
        1,
        2,
        figsize=(7.05, 2.70),
        layout="constrained",
        gridspec_kw={"wspace": 0.16},
    )

    # Series specification: (key, label, color, marker, linestyle, lw, ms, filled, zorder)
    series_specs = [
        ("Main", "Main", DARK_GRAY, "s", "-", 1.3, 4.0, True, 3),
        ("CGOF (2:1, OF)", "CGOF (2:1, OF)", PURPLE, "v", ":", 1.4, 4.3, True, 4),
        ("CGOF (2:1, RR) Stg. 1", "CGOF (2:1, RR) Stg. 1", BLUE, "o", "--", 1.3, 4.8, False, 5),
        ("CGOF (2:1, RR) Stg. 2", "CGOF (2:1, RR) Stg. 2", ORANGE, "o", "-", 2.0, 4.8, True, 6),
        ("CGOF (1:1, OF)", "CGOF (1:1, OF)", AMBER, "^", "-.", 1.2, 4.0, False, 4),
        ("FCFS", "FCFS", SKY_BLUE, "P", ":", 1.3, 4.4, True, 3),
        ("RR10", "RR10", GRAY, "^", "-.", 1.3, 4.2, True, 4),
        ("RR1 (E3a)", "RR1 (E3a)", GREEN, "D", ":", 1.5, 4.0, True, 5),
    ]

    legend_handles = []
    for key, label, color, marker, ls, lw, ms, filled, z in series_specs:
        ys_area = [hw[key]["area"][n] / 1000.0 for n in ns]
        ax_a.plot(
            ns,
            ys_area,
            color=color,
            marker=marker,
            linestyle=ls,
            linewidth=lw,
            markersize=ms,
            markerfacecolor=color if filled else "none",
            zorder=z,
            label=label,
        )
        ys_slack = [hw[key]["setup"][n] for n in ns]
        line, = ax_b.plot(
            ns,
            ys_slack,
            color=color,
            marker=marker,
            linestyle=ls,
            linewidth=lw,
            markersize=ms,
            markerfacecolor=color if filled else "none",
            zorder=z,
            label=label,
        )
        legend_handles.append(line)

    ax_a.set_title("(a) Pre-layout cell area (SAED32)", loc="left", fontweight="bold", fontsize=7.8, pad=6)
    ax_a.set(
        xlim=(2.8, 25.8),
        xticks=ns,
        xticklabels=("N4", "N8", "N16"),
        ylim=(40, 515),
        yticks=(100, 200, 300, 400),
        ylabel="Total cell area (k AU)",
        xlabel="Request sources (N)",
    )
    ax_a.grid(alpha=0.22, linewidth=0.6)
    ax_a.set_axisbelow(True)

    s1_16 = hw["CGOF (2:1, RR) Stg. 1"]["area"][16] / 1000.0
    s2_16 = hw["CGOF (2:1, RR) Stg. 2"]["area"][16] / 1000.0
    rr1_16 = hw["RR1 (E3a)"]["area"][16] / 1000.0
    ax_a.text(
        16.5,
        466.0,
        "Main 437.6 / OF(2:1) 436.8k\nStg. 1: 431.8k\nOF(1:1) 423.5 / FCFS 416.9k",
        ha="left",
        va="center",
        fontsize=5.8,
        color=DARK_GRAY,
        linespacing=1.18,
    )
    ax_a.annotate(
        "",
        xy=(16.0, s2_16 + 7),
        xytext=(16.0, s1_16 - 7),
        arrowprops=dict(arrowstyle="<->", color=DARK_ORANGE, lw=1.0),
    )
    ax_a.text(
        16.5,
        (s1_16 + s2_16) / 2.0,
        "-22.12% vs Stg. 1\n(-95.5k AU)",
        ha="left",
        va="center",
        fontsize=6.2,
        color=DARK_ORANGE,
        fontweight="bold",
        linespacing=1.15,
    )
    ax_a.text(
        16.5,
        336.0,
        f"Stg. 2: {s2_16:.1f}k (+6.24%)\nRR1/RR10: {rr1_16:.1f}k",
        ha="left",
        va="top",
        fontsize=6.1,
        color=GREEN,
        linespacing=1.18,
    )

    ax_b.set_title("(b) Worst setup slack (25 ns clock)", loc="left", fontweight="bold", fontsize=7.8, pad=6)
    ax_b.set(
        xlim=(2.8, 25.8),
        xticks=ns,
        xticklabels=("N4", "N8", "N16"),
        ylim=(-0.5, 22.8),
        yticks=(0, 5, 10, 15, 20),
        ylabel="Worst setup slack (ns)",
        xlabel="Request sources (N)",
    )
    ax_b.grid(alpha=0.22, linewidth=0.6)
    ax_b.set_axisbelow(True)

    of2_16 = hw["CGOF (2:1, OF)"]["setup"][16]
    s2_wns_16 = hw["CGOF (2:1, RR) Stg. 2"]["setup"][16]
    rr1_wns_16 = hw["RR1 (E3a)"]["setup"][16]
    rr10_wns_16 = hw["RR10"]["setup"][16]
    ax_b.text(
        16.5,
        (rr1_wns_16 + rr10_wns_16) / 2.0,
        f"RR1 / RR10:\n{rr1_wns_16:.2f} / {rr10_wns_16:.2f} ns",
        ha="left",
        va="center",
        fontsize=6.1,
        color=GREEN,
        linespacing=1.15,
    )
    ax_b.text(
        16.5,
        s2_wns_16 + 0.3,
        f"Stg. 1 / Stg. 2: {s2_wns_16:.2f} ns",
        ha="left",
        va="center",
        fontsize=6.1,
        color=DARK_ORANGE,
        fontweight="bold",
    )
    ax_b.annotate(
        "",
        xy=(16.0, s2_wns_16 - 0.5),
        xytext=(16.0, of2_16 + 0.5),
        arrowprops=dict(arrowstyle="->", color=DARK_ORANGE, lw=1.1),
    )
    ax_b.text(
        16.5,
        7.5,
        f"+{s2_wns_16 - of2_16:.2f} ns\n({of2_16:.2f}->{s2_wns_16:.2f} ns)",
        ha="left",
        va="center",
        fontsize=6.2,
        color=DARK_ORANGE,
        fontweight="bold",
        linespacing=1.15,
    )
    ax_b.text(
        16.5,
        2.1,
        "FCFS 3.89 / OF(1:1) 3.16\nOF(2:1) 1.25 / Main 1.16",
        ha="left",
        va="center",
        fontsize=5.8,
        color=DARK_GRAY,
        linespacing=1.18,
    )

    fig.legend(
        handles=legend_handles,
        loc="outside upper center",
        frameon=False,
        ncol=4,
        columnspacing=1.0,
        handletextpad=0.35,
        fontsize=6.9,
    )
    save(fig, "hardware-pareto-v10")


def make_tex(data: dict) -> str:
    """Generate \\VTenEtwoTable, \\VTenMultihostTable, and \\VTenHardwareTable from pinned data."""
    e2_arms = data["e2_arms"]
    e2a = e2_arms["independent_bursts"]["policies"]
    e2b = e2_arms["synchronized_bursts"]["policies"]
    e2c = e2_arms["independent_bursts_ready090"]["policies"]

    e2_rows = []
    for label, key in E2_TABLE_ROWS:
        cells = [label]
        for arm in (e2a, e2b, e2c):
            if key not in arm:
                cells.append("--")
            else:
                m = arm[key]
                suffix = r"$^\dagger$" if (arm is e2a and key == "CGOF_1_2_2_2_RR") else ""
                cells.append(f"{m['sparse_p99']['mean']:.2f} / {m['heavy_max_wall_gap']['mean']:.2f}{suffix}")
        e2_rows.append(" & ".join(cells) + r" \\")

    e4b_groups = data["e4b_groups"]
    mh_rows = []
    for label, demand, timing in MULTIHOST_TABLE_ROWS:
        cells = [label]
        for pol in E1B_POLICIES:
            rows = e4b_groups[(demand, timing, pol)]
            p99_m = mean(r["sparse_p99"] for r in rows)
            gap_m = mean(r["heavy_max_gap"] for r in rows)
            cells.append(f"{p99_m:.2f} / {gap_m:.2f}")
        mh_rows.append(" & ".join(cells) + r" \\")

    hw = data["hw"]
    hw_rows = []
    for pol in HW_TABLE_ORDER:
        entry = hw[pol]
        area_cells = [
            f"{entry['area'][n]:,.3f}" if n in entry["area"] else "--"
            for n in (4, 8, 16)
        ]
        setup_cells = [
            f"{entry['setup'][n]:.3f}" if n in entry["setup"] else "--"
            for n in (4, 8, 16)
        ]
        pwr = entry["power"]
        pwr_cell = f"{pwr[0]:.3f}--{pwr[1]:.3f}" if pwr is not None else "--"
        hw_rows.append(" & ".join([pol, *area_cells, *setup_cells, pwr_cell]) + r" \\")

    lines = [
        "% Generated from pinned v10 evidence by generate_v10_figures.py. Do not edit.",
        r"\newcommand{\VTenEtwoTable}{%",
        r"\begin{tabular}{@{}lccc@{}}\toprule",
        r"Policy & Indep.\ P99 / Gap & Sync.\ P99 / Gap & Ready 0.90 P99 / Gap \\\midrule",
        *e2_rows,
        r"\bottomrule\end{tabular}}",
        "",
        r"\newcommand{\VTenMultihostTable}{%",
        r"\begin{tabular}{@{}lccccc@{}}\toprule",
        r"Arrival pattern per 1{,}024-cycle block & Main & RR10 & RR1 & CGOF (1:1, OF) & CGOF (2:1, OF) \\\midrule",
        *mh_rows,
        r"\bottomrule\end{tabular}}",
        "",
        r"\newcommand{\VTenHardwareTable}{%",
        r"\begin{tabular}{@{}lrrrccc r@{}}\toprule",
        r" & \multicolumn{3}{c}{Cell area (AU)} & \multicolumn{3}{c}{Worst setup slack (ns)} & N4 power \\",
        r"Policy & N4 & N8 & N16 & N4 & N8 & N16 & (mW) \\\midrule",
        *hw_rows,
        r"\bottomrule\end{tabular}}",
        "",
    ]
    return "\n".join(lines)


def write_manifest() -> dict:
    """Write v10_figure_manifest.json with generator, inputs, and output SHA-256 hashes."""
    stems = (
        "switch-datapath-v10",
        "request-delay-v10",
        "trained-bursts-v10",
        "matched-share-v10",
        "multihost-v10",
        "hardware-pareto-v10",
    )
    output_paths = [
        *[OUT / f"{stem}.{ext}" for stem in stems for ext in ("pdf", "png")],
        TEX,
    ]
    outputs = {path.relative_to(ROOT).as_posix(): sha(path) for path in output_paths}
    manifest = {
        "schema": "cxl-v10-figures/1",
        "status": "PASS",
        "generator": {
            "path": "docs/final-report/generate_v10_figures.py",
            "sha256": sha(Path(__file__)),
        },
        "inputs": PINS,
        "raw_set_sha256": {
            "trained_rtl_140_files": TRAINED_SET,
        },
        "outputs": outputs,
        "evidence": {
            "request_delay_seed529": "SCHEDULER_RTL seed 529",
            "trained_bursts_n4": "SCHEDULER_RTL 529-548",
            "matched_share_p1_sparse": "MODEL_ONLY v7-literature-controls-20261118",
            "matched_share_e2_bursts": "MODEL_ONLY v9-model-controls-20261128 529-548; E2a CGOF(2:1,RR) Stage 2 confirmed RTL_SIM BIT_EXACT (20/20)",
            "multihost_n16_e4b": "RTL_SIM v9-e4b-n16-rtl-20261128 18501-18520 (300/300 BIT_EXACT); E1b s=4,8 MODEL_ONLY",
            "hardware_saed32": "SAED32_DC_PT_FM primary9 + cgof + E3a(RR1) + E3b(Stage1/Stage2); N4 SAIF power for 5 OF/primary policies, NOT_RUN for E3a/E3b/ImmBuf",
        },
    }
    MANIFEST.write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8", newline="\n")
    return manifest


def main() -> None:
    """Verify pinned evidence, render all 5 v10 figures, and write LaTeX + manifest."""
    style()
    data = collect()
    plot_request_delay(data)
    plot_trained_bursts(data)
    plot_matched_share(data)
    plot_multihost(data)
    plot_hardware_pareto(data)
    TEX.parent.mkdir(parents=True, exist_ok=True)
    TEX.write_text(make_tex(data), encoding="utf-8", newline="\n")
    write_manifest()
    print(f"Generated 5 v10 figures (PDF+PNG), {TEX.name}, and {MANIFEST.name}")


if __name__ == "__main__":
    main()
