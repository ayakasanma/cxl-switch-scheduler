"""Generate the v7 evidence figures and compact LaTeX data from pinned records.

This generator reads accepted local evidence only. It does not run RTL, models,
synthesis, or STA, and it never rewrites historical v2--v6 products.
"""
from __future__ import annotations

import hashlib
import json
from pathlib import Path
from statistics import mean

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from generate_update_20261102 import collect as collect_followups

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
OUT = HERE / "generated" / "figures" / "v7"
TEX = HERE / "generated" / "v7_results.tex"
MANIFEST = HERE / "generated" / "v7_figure_manifest.json"

PINS = {
    "docs/reviews/v7-literature-controls-20261118.json":
        "ca99bf256a84310596c83b16fe76f756d130bfd6eded1fc55ae9a1c52804592b",
    "docs/reviews/dynamic-role-switch-v2-cgof-7401-acceptance-20261118.json":
        "0cc77d6d7388c284d0f881173aabf218a2da366261fb08e9b69d373536f46aa6",
    "docs/reviews/dynamic-role-switch-v2-confirmation-analysis-20261106.json":
        "6302ab044b1cca635c271a0445756bc4627ea8cc39d79cea0789c9b563c76b3e",
    "docs/reviews/dynamic-role-switch-v2-a4-acceptance-20261105.json":
        "2f7a06a26ec1e320ec30ab953306afe229736501edc1fbb7ce023aaf9260e611",
    "artifacts/implementation/v7-literature-controls-20261118-v2/manifest.json":
        "797afbec68790723d62a821132129dd9735fa6625cca0fdee63e3205112ab439",
    "artifacts/implementation/cgof-rtl-diagnosis/confirmation-finite-heavy-fixed-20261029/aggregate.json":
        "0f39a3c5e8342c44d6d05bcfd46cfd249f69f1e7ef5ef15615b63a95aa98226d",
    "docs/reviews/capacity-absorption-acceptance-20261107.json":
        "a7e76cb5e6fbbc7e26dc37971c639b789057c752b81410b0bec4a066cbf4d818",
    "artifacts/implementation/cgof-dynamic-20261030/aggregate.json":
        "e8a398b18348a99a3a20fc89e1d0086b5c75b31db093b9e1e9ebecbd76d649e8",
    "artifacts/implementation/evidence-review-arrival-20261101T072532Z/summary.json":
        "9f2d897545437ef16048d61c43d1161ae520e439898c2741c631aac5b1cfc788",
    "docs/final-report/generated/figures/v7/switch-datapath-v7.pdf":
        "0c019bac2d78a3f9969bfb54fe30d56a47aed8b0669be2902c214853322251c5",
}

TRAINED_POLICIES = {
    "FCFS": "FCFS", "RR1": "RR1", "RR10": "RR10", "MAIN": "Main",
    "ALG2": "FAI-ImmBuf", "BLISS": "BLISS-inspired", "INSIGHT_WINNER": "CGOF (2:1)",
}
P1_LABELS = {
    "Main_10_10": "Main 10/10", "Class_6_1": "Class 6/1",
    "WRR_1_2_2_2": "WRR", "IWRR_1_2_2_2": "IWRR",
    "CGOF_1_2_2_2_OF": "1:2:2:2 OF", "CGOF_1_2_2_2_RR": "1:2:2:2 RR",
    "CGOF_2_4_4_4_OF": "2:4:4:4", "CGOF_5_10_10_10_OF": "5:10:10:10",
}
TRAINED_ROOT = ROOT / ".setup-logs/implementation/revision-20261024/queue-recovery/prepared-20261024T0108Z/runs"
TRAINED_SET = "e471246171f286ca4970dbf80cecc88d48de66ce9747332a3dbcf125a27ef217"
DYNAMIC_SET = "10525f95236f079f24c8804308223adfff426c8f2faa057f321e22c9e9aad48d"
DELAY_STAGES = ("generation_to_acceptance", "acceptance_to_fire", "generation_to_fire")

POLICY_STYLE = {
    "Main": ("#4D4D4D", "o"),
    "FAI-ImmBuf": ("#997000", "s"),
    "FCFS": ("#999999", "s"),
    "RR1": ("#009E73", "D"),
    "RR10": ("#56B4E9", "^"),
    "BLISS-inspired": ("#CC79A7", "v"),
    "CGOF (1:1)": ("#0072B2", "o"),
    "CGOF (2:1)": ("#D55E00", "^"),
    "Main 10/10": ("#4D4D4D", "o"),
    "1:2:2:2 OF": ("#D55E00", "o"),
    "1:2:2:2 RR": ("#997000", "D"),
    "2:4:4:4": ("#CC79A7", "s"),
    "5:10:10:10": ("#7A5195", "^"),
    "Class 6/1": ("#4D4D4D", "v"),
    "WRR": ("#56B4E9", "s"),
    "IWRR": ("#009E73", "D"),
}


def require(ok: bool, msg: str) -> None:
    if not ok:
        raise ValueError(msg)


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def load_pinned() -> dict:
    loaded = {}
    for rel, want in PINS.items():
        path = ROOT / rel
        got = sha(path)
        require(got == want, f"hash mismatch {rel}: {got}")
        loaded[rel] = path
    return loaded


def load_set(files, expected):
    paths = sorted(files)
    content = "".join(f"{path.relative_to(ROOT).as_posix()} {sha(path)}\n" for path in paths)
    require(hashlib.sha256(content.encode()).hexdigest() == expected, "raw evidence set hash mismatch")
    return [json.loads(path.read_bytes()) for path in paths]


def collect() -> dict:
    paths = load_pinned()
    records = {name: json.loads(path.read_bytes()) for name, path in paths.items() if path.suffix == ".json"}
    v7 = records["docs/reviews/v7-literature-controls-20261118.json"]
    anchor = records["docs/reviews/dynamic-role-switch-v2-cgof-7401-acceptance-20261118.json"]
    main_anchor = records["docs/reviews/dynamic-role-switch-v2-a4-acceptance-20261105.json"]
    dynamic = records["docs/reviews/dynamic-role-switch-v2-confirmation-analysis-20261106.json"]
    probe = records["artifacts/implementation/cgof-dynamic-20261030/aggregate.json"]
    lag = records["artifacts/implementation/evidence-review-arrival-20261101T072532Z/summary.json"]
    capacity = records["docs/reviews/capacity-absorption-acceptance-20261107.json"]["summary"]
    followups = collect_followups()

    require(v7["status"] == "PASS" and v7["model_evidence_kind"] == "MODEL_ONLY"
            and v7["model_jobs"] == 5331, "v7 model cohort mismatch")
    require(anchor["status"] == "P5_PASS_GEQ_PASS" and anchor["g_eq"]["status"] == "4/4 EQUAL"
            and anchor["g_eq"]["passed"] == 4, "seed 7401 anchors incomplete")
    require(main_anchor["g_eq"]["passed"] == 2, "Main anchors incomplete")
    anchors = {}
    for row in main_anchor["results"] + anchor["results"]:
        require(row["g_eq"] == "EQUAL" and row["active_cycles"] == 21874605
                and row["drain_cycles"] == 0, "anchor evidence differs")
        require(sha(ROOT / row["rtl"]) == row["rtl_sha256"]
                and sha(ROOT / row["model"]) == row["model_sha256"], "anchor input drift")
        if row["lane"] == "mixed":
            policy = f"CGOF ({row['policy']})" if "policy" in row else "Main"
            anchors[policy] = (row["sparse_p99"], json.loads((ROOT / row["model"]).read_bytes())["heavy"]["max_wall_gap"])
    require(dynamic["status"] == "COMPLETE" and len(dynamic["contrasts"]) == 3, "dynamic contrasts incomplete")
    require([c["id"] for c in dynamic["contrasts"]] == ["P1", "P2", "P3"], "dynamic contrast order")
    require(all(c["successes"] == 20 for c in dynamic["contrasts"]), "dynamic sign-test cohort")

    dirs = dynamic["campaign"]["per_seed_dirs"]
    dynamic_rows = load_set((path for folder in dirs.values()
                             for path in (ROOT / folder).glob("role-switch-mixed-*.json")), DYNAMIC_SET)
    dynamic_names = {"FAI-inspired": "Main", "CGOF(1:1)": "CGOF (1:1)", "CGOF(2:1)": "CGOF (2:1)"}
    dynamic_points = {}
    for key, policy in dynamic_names.items():
        rows = [row for row in dynamic_rows if row["policy"] == key]
        require(sorted(row["job"]["seed"] for row in rows) == list(range(7401, 7421))
                and all(row["evidence_kind"] == "MODEL_ONLY" for row in rows), f"invalid dynamic cohort {key}")
        dynamic_points[policy] = (
            mean(row["generation_roles"]["latency"]["sparse"]["generation_to_fire"]["p99_nearest_rank"] for row in rows),
            mean(row["heavy"]["max_wall_gap"] for row in rows),
        )
    arm = v7["p0"]["arm_means"]
    trained_rows = load_set(
        [*TRAINED_ROOT.glob("core/00-n4-confirmation/attempt001/results/*__revision_performance.json"),
         *TRAINED_ROOT.glob("dac/01-insight-confirmation/attempt001/results/*__dac_performance.json")],
        TRAINED_SET,
    )
    trained = {}
    request_delays = {}
    for key, policy in TRAINED_POLICIES.items():
        rows = [row for row in trained_rows if row["job"]["policy"] == key]
        require(sorted(row["job"]["seed"] for row in rows) == list(range(529, 549))
                and all(row["status"] == "PASS" and row["evidence_kind"] == "RTL" for row in rows),
                f"invalid trained cohort {policy}")
        trained[policy] = (arm[policy]["B"]["mean"], mean(
            row["metrics"]["phases"]["B"]["gaps"][0]["samples"]["inter_service"]["wall_cycles"]["max"]
            for row in rows))
        request_delays[policy] = {}
        for profile in ("A", "B"):
            cohorts = [row["metrics"]["cohorts"][profile] for row in rows]
            distributions = [cohort["pooled_sparse"]["generation_to_fire"] for cohort in cohorts]
            for cohort, distribution in zip(cohorts, distributions):
                require(cohort["generated"] == cohort["completed"], f"incomplete {policy} cohort")
                require(distribution["count"] == sum(cohort["completed"][1:]),
                        f"unexpected {policy} Sparse population")
            p99 = mean(distribution["p99"] for distribution in distributions)
            require(p99 == arm[policy][profile]["mean"], f"{policy} P99 differs from accepted result")
            host_means = tuple(mean(cohort["per_source"][host]["generation_to_fire"]["mean"]
                                    for cohort in cohorts) for host in range(4))
            request_delays[policy][profile] = (host_means, p99, max(
                distribution["max"] for distribution in distributions))
    example = next(row for row in trained_rows
                   if row["job"]["policy"] == "INSIGHT_WINNER" and row["job"]["seed"] == 529)
    require(example["selected_policy"] == "DAC2" and example["job"]["ready"] == "always",
            "latency example configuration")
    latency_example = example["metrics"]["cohorts"]["B"]["pooled_sparse"]
    require(all(latency_example[stage]["count"] == 2400 for stage in DELAY_STAGES),
            "latency example Sparse request count")

    require("MODEL_ONLY" in lag["scope"] and lag["jobs_completed"] == 120
            and lag["input_pairing"]["valid"] is True, "P0 lag cohort mismatch")
    lag_groups = {}
    for row in lag["runs"]:
        if row["config_id"] not in ("CGOF_w1_oldest-first", "CGOF_w2_oldest-first"):
            continue
        policy = "CGOF (1:1)" if "w1" in row["config_id"] else "CGOF (2:1)"
        lag_groups.setdefault((row["profile"], policy), []).append(row["heavy_fire_lag"])
    require(all(len(v) == 20 for v in lag_groups.values()), "P0 lag group size")
    lag_mean = {k: float(np.mean([x["max_lag"] for x in v])) for k, v in lag_groups.items()}
    require(lag_mean[("under", "CGOF (1:1)")] == 1.25
            and lag_mean[("near", "CGOF (2:1)")] == 4.95
            and lag_mean[("over", "CGOF (1:1)")] == 75.6, "P0 lag mean mismatch")

    near_agg = records["artifacts/implementation/cgof-rtl-diagnosis/confirmation-finite-heavy-fixed-20261029/aggregate.json"]
    groups = near_agg["finite_heavy"]["groups"]
    near = {f'CGOF ({group["high_weight"]}:1)':
            (group["sparse_p99"]["mean"], group["heavy_wall_gap_max"]["mean"]) for group in groups}

    sparse_rows = [r for r in v7["p1"]["rows"] if r["study"] == "p1-sparse"]
    require(len(sparse_rows) == 8 and all("mixed_sparse_p99" in r for r in sparse_rows), "P1 sparse control incomplete")
    p1_sparse = {r["policy"]: (r["mixed_sparse_p99"]["g2f"]["mean"], r["mixed_heavy_gaps"]["wall_max"]["mean"])
                 for r in sparse_rows}
    require(p1_sparse["Main_10_10"] == (13.0, 13.5), "P1 Main mismatch")
    require(p1_sparse["CGOF_1_2_2_2_OF"] == (3.45, 9.2), "P1 CGOF mismatch")

    p2 = [r for r in v7["p2"]["rows"] if r["seed_group"] == "confirmation" and r["panel"] == "fixed-lhhh"]
    require(len(p2) == 30, "P2 confirmation incomplete")
    p2_map = {(r["rho"], r["policy"]): r for r in p2}
    require(p2_map[(1.1, "CGOF (2:1)")]["mixed_sparse_p99"]["g2f"]["mean"] == 3.05, "P2 knee P99")
    require(p2_map[(0.95, "CGOF (1:1)")]["delta_completion_cycles"]["mean"] == 3.65, "P2 pre-knee delta")

    p4 = v7["p4"]
    require(p4["bliss_cadence"]["anchor_rtl_arm_b_p99"] == 33.0, "BLISS RTL anchor")
    cadence = {r["clear_interval"]: r["arm_b_g2f_p99"]["mean"] for r in p4["bliss_cadence"]["rows"]}
    require(cadence[10_000] == 33.0 and cadence[100_000_000] == 33.4, "BLISS cadence falsification")
    bliss = next(r for r in p4["bliss_cadence"]["rows"] if r["clear_interval"] == 10_000)
    all_black = bliss["arm_b_blacklist_observations"]["all_blacklisted_cycles"]["mean"]
    require(all_black == 91420.55, "BLISS blacklist duration")
    require(abs(all_black / 102400 - 0.893) < 0.001, "BLISS 89.3% derivation")

    roles = {}
    for r in p4["role_switch"]["rows"]:
        if r["window"] == 25000:
            roles[r["policy"]] = [r["sparse_g2f_p99_by_generation_window"][w]["mean"] for w in ("W0", "W1", "W2", "W3")]
    require(roles["Main"] == [18.3, 19.1, 17.55, 18.1], "role W25k Main")
    require(roles["FAI-ImmBuf"] == [18.3, 13.0, 17.55, 13.15], "role W25k FAI")
    require(roles["CGOF (1:1)"] == [3.2, 3.2, 3.35, 3.05], "role W25k CGOF1")
    require(roles["CGOF (2:1)"] == [4.05, 4.0, 4.3, 4.2], "role W25k CGOF2")

    seed509 = v7["p0"]["seed509_main_sq"]
    require(seed509["high_turns_expired_with_high_pending"] == 7
            and seed509["ready_low_while_high_wait"] == 1437, "seed 509 diagnostic mismatch")
    return dict(v7=v7, anchors=anchors, dynamic=dynamic, dynamic_points=dynamic_points,
                probe=probe, lag=lag_mean, capacity=capacity, trained=trained, near=near,
                followups=followups, p1_sparse=p1_sparse, p2=p2_map, roles=roles, cadence=cadence,
                latency_example=latency_example, request_delays=request_delays)


def style() -> None:
    plt.rcParams.update({
        "font.family": "DejaVu Sans",
        "font.size": 8.0,
        "axes.spines.top": False,
        "axes.spines.right": False,
        "pdf.fonttype": 42,
        "svg.fonttype": "none",
        "axes.titlesize": 8.5,
        "axes.labelsize": 8.0,
        "xtick.labelsize": 7.5,
        "ytick.labelsize": 7.5,
        "legend.fontsize": 7.5,
    })


def save(fig: plt.Figure, stem: str) -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    fig.savefig(OUT / f"{stem}.pdf", metadata={"Creator": "CXL report v7", "CreationDate": None})
    plt.close(fig)


def make_latency(data: dict) -> None:
    stats = data["latency_example"]
    fig = plt.figure(figsize=(3.35, 1.90))
    ax = fig.add_axes((0, 0, 1, 1), xlim=(0, 1), ylim=(0, 1))
    ax.axis("off")
    ax.text(0.03, 0.97, "CGOF (2:1) · burst arrivals · one RTL run", va="top", weight="bold")
    ax.text(0.03, 0.86, f"{stats['generation_to_fire']['count']:,} Sparse requests · clock cycles", va="top")

    start, admit, finish = 0.15, 0.50, 0.85
    timeline = 0.49
    for position, label, detail in (
        (start, "Request\ngenerated", "Producer"),
        (admit, "Accepted into\ninput FIFO", "Valid + ready"),
        (finish, "Switch output\ntransfer", "Valid + ready"),
    ):
        ax.text(position, 0.75, label, ha="center", va="top", weight="bold")
        ax.text(position, 0.56, detail, ha="center", va="center", fontsize=7.4, color="#464646")
    for left, right, name, stage, color in (
        (start, admit, "Before FIFO entry", DELAY_STAGES[0], "#005F91"),
        (admit, finish, "Inside the switch", DELAY_STAGES[1], "#A34300"),
    ):
        center = (left + right) / 2
        ax.plot([left, right], [timeline, timeline], color=color, lw=1.8)
        ax.text(center, 0.423, name, ha="center", va="center", color=color, weight="bold")
        ax.text(center, 0.343, f"Mean {stats[stage]['mean']:.2f} · P99 {stats[stage]['p99']}",
                ha="center", va="center", fontsize=7.8)
    ax.scatter([start, admit, finish], [timeline] * 3, s=17, facecolor="white",
               edgecolor="#252525", linewidth=1, zorder=3)

    ax.plot([start, start, finish, finish], [0.265, 0.216, 0.216, 0.265],
            color="#252525", lw=0.9)
    total = stats["generation_to_fire"]
    ax.text(0.50, 0.165, "Request generation to switch output", ha="center", va="center", weight="bold")
    ax.text(0.50, 0.105, f"Mean {total['mean']:.2f} · P99 {total['p99']}",
            ha="center", va="center")
    ax.text(0.50, 0.025, "Each interval has its own 99th percentile (P99)", ha="center", va="bottom",
            fontsize=7.4, color="#464646")
    OUT.mkdir(parents=True, exist_ok=True)
    fig.savefig(OUT / "v7-request-delay.svg")
    fig.savefig(OUT / "v7-request-delay.png", dpi=300)
    save(fig, "v7-request-delay")


def pareto_panel(ax: plt.Axes, points: dict, title: str, xlim, ylim, offsets=None) -> None:
    frontier = []
    for x, y in sorted(points.values()):
        if not frontier or y < frontier[-1][1]:
            frontier.append((x, y))
    if len(frontier) > 1:
        ax.plot(*zip(*frontier), ls="--", color="#888888", lw=0.8, zorder=2)
    for label, (x, y) in points.items():
        color, marker = POLICY_STYLE[label]
        ax.scatter(x, y, s=38, color=color, marker=marker, edgecolor="white",
                   linewidth=0.6, zorder=3, label=label)
        dx, dy = (offsets or {}).get(label, (5, 5))
        ax.annotate(label, (x, y), xytext=(dx, dy), textcoords="offset points",
                    ha="right" if dx < 0 else "left", fontsize=8,
                    **({"arrowprops": {"arrowstyle": "-", "color": "#666666", "lw": 0.55,
                                       "shrinkA": 2, "shrinkB": 4}}
                       if abs(dx) > 10 or abs(dy) > 11 else {}))
    ax.set_xlabel("Sparse generation-to-output P99 (cycles)\nMean of run-level P99s")
    ax.set_ylabel("Mean max Heavy wall gap (cycles)")
    ax.set_title(title, loc="left", fontweight="bold", pad=5)
    ax.grid(alpha=0.18, linewidth=0.5)
    ax.set_axisbelow(True)
    ax.set(xlim=xlim, ylim=ylim)


def make_pareto(data: dict) -> None:
    fig, axes = plt.subplots(2, 2, figsize=(7.15, 5.15), constrained_layout=True)
    fig.get_layout_engine().set(w_pad=0.05, h_pad=0.08, wspace=0.08)

    pareto_panel(axes[0, 0], data["trained"], "(a) Trained RTL · burst arrivals", (8, 37), (0, 19), {
        "FCFS": (-5, -10), "BLISS-inspired": (-5, 6), "Main": (-12, 5), "FAI-ImmBuf": (13, 9),
        "RR1": (-5, 4),
    })
    pareto_panel(axes[0, 1], data["near"], "(b) Near-load finite-Heavy RTL", (2, 5.4), (8, 12), {
        "CGOF (1:1)": (5, -12),
    })
    p1 = {P1_LABELS[key]: point for key, point in data["p1_sparse"].items()}
    pareto_panel(axes[1, 0], p1, "(c) Matched service targets · model", (1.0, 15), (7.4, 14.5), {
        "Main 10/10": (-5, 5), "WRR": (17, -6), "IWRR": (-14, -6),
        "1:2:2:2 OF": (13, -11), "1:2:2:2 RR": (13, 7), "Class 6/1": (6, 12),
    })
    ax = axes[1, 1]
    pareto_panel(ax, data["dynamic_points"], "(d) Four-window role switch", (0, 22), (7.3, 15.8), {
        "Main": (-5, -13), "CGOF (1:1)": (7, -7), "CGOF (2:1)": (7, -3),
    })
    for index, (policy, (x, y)) in enumerate(data["anchors"].items()):
        ax.scatter(x, y, marker="*", s=65, facecolor="none", linewidth=0.85,
                   edgecolor=POLICY_STYLE[policy][0], zorder=4,
                   label="Mixed RTL, one held-out scenario" if index == 0 else None)
    ax.legend(loc="upper left", frameon=False)
    save(fig, "v7-pareto-frontier")


def make_ordering(data: dict) -> None:
    fig, axes = plt.subplots(1, 2, figsize=(7.15, 2.85), constrained_layout=True)
    fig.get_layout_engine().set(w_pad=0.05, wspace=0.10)

    ax = axes[0]
    labels = ["1:1 credits", "2:1 credits"]
    seeds = data["followups"]["w5m_ordering"]["seeds"]
    sparse = [mean(row[key] for row in seeds) for key in ("d1", "d2")]
    gap = [mean(row[key] for row in seeds) for key in ("Hmax_delta_Q1", "Hmax_delta_Q2")]
    x = np.arange(2)
    b1 = ax.bar(x - 0.18, sparse, 0.34, color="#0072B2", label="Δ Sparse generation-to-output P99")
    b2 = ax.bar(x + 0.18, gap, 0.34, color="#D55E00", edgecolor="#713700", hatch="//",
                label="Δ Heavy max gap")
    ax.axhline(0, color="#555555", linewidth=0.8)
    ax.bar_label(b1, labels=[f"{v:+.2f}" for v in sparse], padding=2, fontsize=7.4)
    ax.bar_label(b2, labels=[f"{v:+.2f}" for v in gap], padding=2, fontsize=7.4)
    ax.set_xticks(x, labels, fontsize=8)
    ax.set_ylim(-1.75, 2.5)
    ax.set_ylabel("RR − OF (cycles)")
    ax.set_title("(a) RTL · 5 pairs per credit ratio", loc="left", fontweight="bold")
    ax.legend(frameon=False, loc="upper left")
    ax.grid(axis="y", alpha=0.2)
    ax.set_axisbelow(True)
    ax.text(0.02, 0.04, "Short-window 2:1: ≥1-cycle gain in 7/20 pairs",
            transform=ax.transAxes, fontsize=7.5)

    ax = axes[1]
    keys = list(P1_LABELS)[:6]
    positions = np.arange(len(keys))
    for metric, offset, color, label in ((0, -0.17, "#0072B2", "Sparse generation-to-output P99"),
                                         (1, 0.17, "#D55E00", "Heavy max gap")):
        values = [data["p1_sparse"][key][metric] for key in keys]
        bars = ax.barh(positions + offset, values, 0.31, color=color, label=label,
                       edgecolor="#713700" if metric == 1 else color, hatch="//" if metric == 1 else None)
        ax.bar_label(bars, fmt="%g", padding=2, fontsize=7.5)
    ax.set(yticks=positions, yticklabels=[P1_LABELS[key] for key in keys],
           xlabel="Mean cycles", xlim=(0, 16))
    ax.invert_yaxis()
    ax.set_title("(b) Matched service targets · model", loc="left", fontweight="bold")
    save(fig, "v7-ordering-panel")


def make_knee(data: dict) -> None:
    fig, axes = plt.subplots(2, 2, figsize=(7.15, 4.15), constrained_layout=True)
    fig.get_layout_engine().set(w_pad=0.05, wspace=0.12)

    rho = [0.5, 0.8, 0.95, 1.0, 1.1]
    policies = ["FCFS", "Main", "RR10", "RR1", "CGOF (1:1)", "CGOF (2:1)"]
    styles = {"FCFS": ("#676767", "s", "-"), "Main": ("#252525", "o", "--"),
              "RR10": ("#287A9E", "^", "-."), "RR1": ("#007C5B", "D", ":"),
              "CGOF (1:1)": ("#005F99", "v", "--"), "CGOF (2:1)": ("#A34300", "x", "-.")}
    ax = axes[0, 0]
    for policy in policies:
        ys = [data["p2"][(r, policy)]["mixed_sparse_p99"]["g2f"]["mean"] for r in rho]
        color, marker, linestyle = styles[policy]
        ax.plot(rho, ys, marker=marker, color=color, linestyle=linestyle,
                label=policy, linewidth=1.2, markersize=4, markerfacecolor="none")
    ax.axvline(1.0, color="#666666", linestyle="--", linewidth=0.8)
    ax.set_ylabel("Sparse generation-to-output\nP99 (cycles, mean across runs)")
    ax.set_title("(a) Offered-load sweep · fixed-class model", loc="left", fontweight="bold")
    ax.set_xticks(rho)
    ax.tick_params(labelbottom=False)
    ax.legend(frameon=False, ncol=2, loc="upper left")
    ax.grid(alpha=0.2)
    ax.set_axisbelow(True)

    ax = axes[1, 0]
    for policy, marker, linestyle, size in (("Main", "o", "-", 8),
                                           ("CGOF (1:1)", "v", "--", 6),
                                           ("CGOF (2:1)", "x", "-.", 4)):
        values = [data["p2"][(load, policy)]["delta_completion_cycles"]["mean"] for load in rho]
        ax.plot(rho, values, marker=marker, color=styles[policy][0], linestyle=linestyle,
                linewidth=1.1, markersize=size, markerfacecolor="none", label=policy)
    ax.legend(frameon=False, loc="upper left")
    ax.axvline(1.0, color="#666666", linestyle="--", linewidth=0.8)
    ax.set_yscale("symlog", linthresh=10)
    ax.set_xlabel("Offered load ρ (λ / 0.90)")
    ax.set_ylabel("Heavy ΔC (cycles)")
    ax.set_ylim(-1, 2400)
    ax.set_xticks(rho)
    ax.tick_params(axis="x", labelrotation=30)
    ax.grid(alpha=0.2, which="both")
    ax.set_axisbelow(True)
    ax = axes[0, 1]
    profiles = ["under", "near", "over"]
    for policy, marker, linestyle, size in (("CGOF (1:1)", "o", "-", 6), ("CGOF (2:1)", "x", "--", 4)):
        ax.plot(profiles, [data["lag"][(profile, policy)] for profile in profiles],
                color=styles[policy][0], marker=marker, linestyle=linestyle, markersize=size,
                label=policy, fillstyle="none")
    ax.set_title("(b) Transient lag and terminal completion", loc="left", fontweight="bold")
    ax.set_ylabel("Max lag (descriptors)")
    ax.set_xlabel("256-cycle window · model")
    ax.legend(frameon=False, loc="upper left")
    ax.grid(axis="y", alpha=0.2)
    ax = axes[1, 1]
    for policy, key, offset in (("Main", "FAI-inspired", -0.2), ("CGOF (1:1)", "CGOF(1:1)", 0),
                                ("CGOF (2:1)", "CGOF(2:1)", 0.2)):
        values = [data["capacity"][profile]["policies"][key]["gap_cycles_mean"] / 1e6 for profile in ("under", "over")]
        color, marker, _ = styles[policy]
        ax.scatter(np.arange(2) + offset, values, color=color, marker=marker, zorder=3, label=policy)
    ax.set(xticks=[0, 1], xticklabels=["Under", "Over"], xlim=(-0.45, 1.47),
           ylim=(-0.2, 4.55), ylabel="Heavy ΔC (million cycles)", xlabel="Four 5-million-cycle windows")
    ax.legend(frameon=False, loc="upper left", fontsize=7)
    ax.grid(axis="y", alpha=0.2)
    save(fig, "v7-knee-capacity-panel")


def make_dynamic(data: dict) -> None:
    fig = plt.figure(figsize=(7, 3.9), layout="constrained")
    fig.get_layout_engine().set(w_pad=0.05, wspace=0.12)
    grid = fig.add_gridspec(2, 2, height_ratios=[1.35, 1])

    ax = fig.add_subplot(grid[0, 0])
    windows = ["Initial", "Next", "Role switch", "Next"]
    styles = {"Main": ("#4D4D4D", "o", "-"), "FAI-ImmBuf": ("#E69F00", "s", "--"),
              "CGOF (1:1)": ("#0072B2", "D", "-"), "CGOF (2:1)": ("#D55E00", "^", "-")}
    for policy, (color, marker, ls) in styles.items():
        ys = data["roles"][policy]
        ax.plot(range(len(windows)), ys, marker=marker, color=color, linestyle=ls, label=policy,
                linewidth=1.4, markersize=4.5)
    ax.set_xticks(range(len(windows)), windows)
    ax.set_ylabel("Sparse generation-to-output\nP99 (cycles, mean across runs)")
    ax.set_title("(a) Role switch · 25,000-cycle windows", loc="left", fontweight="bold")
    ax.set_ylim(0, 25)
    ax.legend(frameon=False, fontsize=7.5, ncol=2, loc="upper right")
    ax.grid(axis="y", alpha=0.2)
    ax.set_axisbelow(True)

    ax = fig.add_subplot(grid[1, 0])
    probe = {(r["case"], r["policy"]): r for r in data["probe"]["rows"]}
    for y, stage in enumerate(DELAY_STAGES):
        limits = [probe[(case, "CGOF (2:1)")]["latency"]["heavy"][stage]["p99_nearest_rank"]
                  for case in ("ready-bursty", "depth8-bursty")]
        ax.plot(limits, [y, y], color="#999999", zorder=1)
        for index, (value, color, marker, label) in enumerate(zip(limits, ("#0072B2", "#D55E00"), ("o", "D"), ("16 entries", "8 entries"))):
            ax.scatter(value, y, color=color, marker=marker, s=28 if index == 0 else 65,
                       zorder=4-index, label=label if y == 0 else None, facecolor="none" if index else color)
            if index == 0 or value != limits[0]:
                offset = (5 if value == max(limits) else -5)
                ax.annotate("20 (both)" if limits[0] == limits[1] == 20 else str(value),
                            (value, y), xytext=(offset, 5 if index else -8),
                            textcoords="offset points", ha="left" if offset > 0 else "right", fontsize=7.5)
    ax.set(xlim=(0, 25), ylim=(2.55, -0.55), yticks=[0, 1, 2],
           yticklabels=["Before FIFO\nadmission", "Inside the\nswitch", "Generation to\nswitch output"],
           xlabel="Heavy request P99 (cycles)")
    ax.set_title("Bursty readiness · FIFO-depth RTL probe", loc="left", fontweight="bold")
    ax.legend(frameon=False, loc="lower left", ncol=2, fontsize=7.5)
    ax.grid(axis="x", alpha=0.2)

    ax = fig.add_subplot(grid[:, 1])
    contrast_labels = [
        "Role switch: Main − CGOF 2:1",
        "Role switch: CGOF 2:1 − 1:1",
        "Fixed roles: Main − CGOF 2:1",
    ]
    for index, (contrast, label) in enumerate(zip(data["dynamic"]["contrasts"], contrast_labels)):
        values = contrast["deltas"]
        ax.text(0.03, index - 0.31, label, transform=ax.get_yaxis_transform(), fontsize=7.5)
        ax.scatter(values, index + np.linspace(-0.18, 0.18, len(values)), s=12, color="#0072B2", alpha=0.8)
        ax.annotate(f"mean {contrast['mean_delta']:g} · 20/20", (max(values), index),
                    xytext=(7, 0), textcoords="offset points", va="center", fontsize=7.5)
    ax.axvline(1, ls="--", color="#999999", lw=0.8)
    ax.set(xlim=(0, 23), ylim=(3.05, -0.55), yticks=[],
           xlabel="Paired Sparse generation-to-output\nP99 difference (cycles)")
    ax.set_title("(b) Held-out model · 20 pairs", loc="left", fontweight="bold")
    ax.grid(axis="x", alpha=0.2)
    ax.text(0.04, 0.05, "One held-out scenario: 6/6 RTL runs match\nMixed Sparse P99: Main 19 · CGOF 1:1 3 · 2:1 4",
            transform=ax.transAxes, fontsize=7.5)
    save(fig, "v7-dynamic-recovery-panel")


def tex_escape(s: str) -> str:
    return s.replace("_", r"\_").replace("%", r"\%").replace("&", r"\&")


def make_tex(data: dict) -> str:
    rows = []
    for policy, profiles in data["request_delays"].items():
        cells = [tex_escape(policy)]
        for host_means, p99, maximum in profiles.values():
            cells.extend(f"{value:.2f}" for value in host_means[1:])
            cells.extend((f"{p99:.2f}", str(maximum)))
        rows.append(" & ".join(cells) + r" \\")
    macro = "\n".join([
        "% Generated from pinned v7 evidence by generate_v7_figures.py. Do not edit.",
        r"\newcommand{\VSevenTrainedTable}{%",
        r"\begin{tabular}{@{}lrrrrr@{\qquad}rrrrr@{}}\toprule",
        r"& \multicolumn{5}{c}{Independent arrivals} & \multicolumn{5}{c}{Eight-request bursts} \\",
        r"\cmidrule(lr){2-6}\cmidrule(lr){7-11}",
        r"& \multicolumn{3}{c}{Mean by host} & \multicolumn{2}{c}{Pooled tail} & \multicolumn{3}{c}{Mean by host} & \multicolumn{2}{c}{Pooled tail} \\",
        r"Policy & Host 1 & Host 2 & Host 3 & P99 & Max & Host 1 & Host 2 & Host 3 & P99 & Max \\\midrule",
        *rows,
        r"\bottomrule\end{tabular}}",
        "",
    ])
    return macro


def main() -> None:
    style()
    data = collect()
    make_latency(data)
    make_pareto(data)
    make_ordering(data)
    make_knee(data)
    make_dynamic(data)
    TEX.write_text(make_tex(data), encoding="utf-8", newline="\n")
    figure_paths = (OUT / "switch-datapath-v7.pdf", *sorted(OUT.glob("v7-*.pdf")),
                    OUT / "v7-request-delay.svg", OUT / "v7-request-delay.png")
    outputs = {path.relative_to(ROOT).as_posix(): sha(path) for path in figure_paths}
    outputs[TEX.relative_to(ROOT).as_posix()] = sha(TEX)
    manifest = {
        "schema": "cxl-v7-figures/1",
        "status": "PASS",
        "generator": {"path": "docs/final-report/generate_v7_figures.py", "sha256": sha(Path(__file__))},
        "inputs": PINS | data["followups"]["inputs"],
        "raw_set_sha256": {"trained_rtl_140_files": TRAINED_SET, "role_switch_model_60_files": DYNAMIC_SET},
        "outputs": outputs,
        "evidence": {
            "trained_rtl": "SCHEDULER_RTL 529-548",
            "near_rtl": "SCHEDULER_RTL 529-548",
            "p1_p4": "MODEL_ONLY 5331 jobs",
            "dynamic": "MODEL_ONLY 7401-7420 + SCHEDULER_RTL seed 7401",
        },
    }
    MANIFEST.write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8", newline="\n")
    print(f"Generated 5 v7 figures and {TEX.name}")


if __name__ == "__main__":
    main()
