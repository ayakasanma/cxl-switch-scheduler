"""Render v8 comparisons from the accepted RTL and fixed-class model records."""
from collections import Counter
from itertools import groupby
import json
from statistics import mean

from generate_v7_figures import (
    HERE, PINS, ROOT, TRAINED_POLICIES, TRAINED_ROOT, TRAINED_SET,
    load_set, plt, require, sha,
)


OUT = HERE / "generated" / "figures" / "v8"
TABLE = HERE / "generated" / "v8_results.tex"
MODEL = ROOT / ".setup-logs/implementation/cgof-n-screen-20261119/holdout-results.json"
CONTROL = ROOT / "docs/reviews/v7-literature-controls-20261118.json"
MODEL_HASH = "956ce95f07a151fc8e6e1c3b55d18f0610a9ccec411146362e74cc1785a8d1fd"
POLICIES = ("Main", "RR10", "RR1", "CGOF (2:1)")
CASES = {
    ("per-host", "random"): ("Eight per Sparse host\nIndependent starts", "Eight per Sparse host, independent starts"),
    ("per-host", "synchronized"): ("Eight per Sparse host\nSame-cycle start", "Eight per Sparse host, same-cycle start"),
    ("fixed-total", "random"): ("24 total Sparse requests\nIndependent starts", "24 total Sparse requests, independent starts"),
}
BLUE = "#165b82"
ORANGE = "#a3481c"
GRAY = "#626f77"


def trained_bursts():
    records = load_set(
        [*TRAINED_ROOT.glob("core/00-n4-confirmation/attempt001/results/*__revision_performance.json"),
         *TRAINED_ROOT.glob("dac/01-insight-confirmation/attempt001/results/*__dac_performance.json")],
        TRAINED_SET,
    )
    groups = {policy: {} for policy in POLICIES}
    require(len(records) == 140, "expected 140 trained RTL records")
    for record in records:
        policy = TRAINED_POLICIES[record["job"]["policy"]]
        if policy not in groups:
            continue
        repetition = record["job"]["seed"]
        cohort = record["metrics"]["cohorts"]["B"]
        phase = record["metrics"]["phases"]["B"]
        require(record["status"] == "PASS" and record["evidence_kind"] == "RTL"
                and cohort["generated"] == cohort["completed"]
                and repetition not in groups[policy], f"incomplete trained record: {policy}")
        groups[policy][repetition] = (
            cohort["pooled_sparse"]["generation_to_fire"]["p99"],
            phase["gaps"][0]["samples"]["inter_service"]["wall_cycles"]["max"],
        )
    require(all(sorted(group) == list(range(529, 549)) for group in groups.values()),
            "unpaired trained RTL records")
    comparison = [scores[0] - groups["CGOF (2:1)"][repetition][0]
                  for repetition, scores in groups["RR10"].items()]
    require((min(comparison), max(comparison)) == (4, 8), "trained paired contrast differs")
    return {policy: list(group.values()) for policy, group in groups.items()}


def matched_share():
    require(sha(CONTROL) == PINS[CONTROL.relative_to(ROOT).as_posix()], "control evidence drift")
    data = json.loads(CONTROL.read_bytes())
    require(data["status"] == "PASS" and data["model_evidence_kind"] == "MODEL_ONLY",
            "invalid fixed-class control evidence")
    rows = {row["policy"]: (row["mixed_sparse_p99"]["g2f"]["mean"], row["mixed_heavy_gaps"]["wall_max"]["mean"])
            for row in data["p1"]["rows"] if row["study"] == "p1-sparse"}
    require(len(rows) == 8, "incomplete matched-share control")
    return rows


def multihost():
    require(sha(MODEL) == MODEL_HASH, "16-host model evidence drift")
    data = json.loads(MODEL.read_bytes())
    require(data["status"] == "MODEL_ONLY_EXPLORATORY" and data["phase"] == "holdout"
            and len(data["rows"]) == 300, "invalid model cohort")
    cohorts = {}
    for case in CASES:
        rows = sorted((row for row in data["rows"] if (row["demand"], row["timing"]) == case),
                      key=lambda row: row["seed"])
        pairs = [list(group) for _, group in groupby(rows, key=lambda row: row["seed"])]
        require(len(pairs) == 20, f"expected 20 paired workloads: {case}")
        per_policy = {policy: [] for policy in POLICIES}
        for pair in pairs:
            by_policy = {row["policy"]: row for row in pair}
            require(len(pair) == len(by_policy) == 5 and len({row["trace"] for row in pair}) == 1
                    and all(row["n"] == 16 for row in pair), f"unpaired 16-host model record: {case}")
            for policy, scores in per_policy.items():
                scores.append(by_policy[policy]["sparse_p99"])
        summary = next(row for row in data["summary"] if (row["demand"], row["timing"]) == case)
        deltas = [cgof - rr10 for cgof, rr10 in zip(per_policy["CGOF (2:1)"], per_policy["RR10"])]
        require(deltas == summary["CGOF (2:1)"]["p99_delta_vs_rr10"]
                and all(mean(scores) == summary[policy]["sparse_p99"] for policy, scores in per_policy.items()),
                f"16-host summary differs from paired records: {case}")
        cohorts[case] = (per_policy, deltas)
    return cohorts


def dot_axis(axis, labels, title, xlabel):
    axis.set(yticks=range(len(labels)), yticklabels=labels,
             ylim=(len(labels) - 0.42, -0.58), xlabel=xlabel)
    axis.set_title(title, loc="left", fontweight="bold")
    axis.tick_params(axis="y", length=0, pad=6)
    axis.spines[["top", "right", "left"]].set_visible(False)
    axis.grid(axis="x", color="#e0e4e6", linewidth=0.7)
    axis.set_axisbelow(True)


def counts(axis, values, position, color):
    frequencies = Counter(values)
    axis.scatter(list(frequencies), [position] * len(frequencies),
                 s=[6 * count for count in frequencies.values()], marker="o",
                 facecolors="white", edgecolors=color, linewidths=0.9, zorder=3)
    average = mean(values)
    axis.scatter(average, position - 0.29, s=22, c=color, marker="D", zorder=4)
    axis.annotate(f"{average:.2f}", (average, position - 0.29), xytext=(6, 0),
                  textcoords="offset points", va="center", color=color)


def save(figure, stem):
    figure.savefig(OUT / f"{stem}.pdf", metadata={"CreationDate": None, "ModDate": None})
    figure.savefig(OUT / f"{stem}.png", dpi=220)
    plt.close(figure)


def plot_trained(groups):
    figure, axes = plt.subplots(1, 2, figsize=(6.95, 2.05), layout="constrained",
                                gridspec_kw={"wspace": 0.09})
    for index, (axis, title) in enumerate(zip(
            axes, ("(a) Sparse request delay (P99)", "(b) Longest Heavy service gap"))):
        dot_axis(axis, POLICIES, title, "Clock cycles")
        axis.set(xlim=(0, 27), xticks=(0, 5, 10, 15, 20, 25))
        for position, (policy, rows) in enumerate(groups.items()):
            counts(axis, [row[index] for row in rows], position, ORANGE if policy == "CGOF (2:1)" else GRAY)
    save(figure, "trained-bursts")


def plot_share(rows):
    figure, (share, size) = plt.subplots(1, 2, figsize=(6.95, 2.45), layout="constrained",
                                      gridspec_kw={"wspace": 0.12})
    policies = {
        "Class turns (10:10)": "Main_10_10",
        "Class turns (6:1)": "Class_6_1",
        "Weighted RR": "WRR_1_2_2_2",
        "Interleaved weighted RR": "IWRR_1_2_2_2",
        "CGOF, oldest first": "CGOF_1_2_2_2_OF",
        "CGOF, eligible RR": "CGOF_1_2_2_2_RR",
    }
    dot_axis(share, list(policies), "(a) Service allocation", "Sparse P99 (cycles)")
    share.set(xlim=(0, 15), xticks=(0, 3, 6, 9, 12, 15))
    for position, key in enumerate(policies.values()):
        score = rows[key][0]
        color = GRAY if position == 0 else BLUE
        share.scatter(score, position, s=26, c=color, marker="s" if position == 0 else "o", zorder=3)
        share.annotate(f"{score:.2f}", (score, position), xytext=(5, 0),
                       textcoords="offset points", va="center")

    dot_axis(size, ["1×  (1, 2, 2, 2)", "2×  (2, 4, 4, 4)", "5×  (5, 10, 10, 10)"],
             "(b) Credit round size", "Clock cycles")
    size.set(xlim=(0, 15), xticks=(0, 3, 6, 9, 12, 15), ylim=(2.58, -0.95))
    variants = ("CGOF_1_2_2_2_OF", "CGOF_2_4_4_4_OF", "CGOF_5_10_10_10_OF")
    for metric, offset, label, color, marker in (
            (0, -0.12, "Sparse P99", BLUE, "o"),
            (1, 0.12, "Longest Heavy gap", ORANGE, "D")):
        for position, key in enumerate(variants):
            score = rows[key][metric]
            size.scatter(score, position + offset, s=26, c=color, marker=marker, zorder=3,
                         label=label if position == 0 else None)
            size.annotate(f"{score:.2f}", (score, position + offset), xytext=(5, 0),
                          textcoords="offset points", va="center")
    handles, labels = size.get_legend_handles_labels()
    size.legend(handles, labels, loc="upper center", frameon=False, fontsize=7.6,
                ncol=2, columnspacing=1.0, handletextpad=0.25)
    save(figure, "matched-share")


def plot_multihost(cohorts):
    figure, axis = plt.subplots(figsize=(6.95, 1.85), layout="constrained")
    dot_axis(axis, [labels[0] for labels in CASES.values()], "16-host fixed-class model",
             "Sparse P99 difference: CGOF (2:1) minus RR10 (cycles)")
    deltas = [delta for _, values in cohorts.values() for delta in values]
    axis.set_xlim(min(deltas) - 1, max(deltas) + 2)
    axis.axvline(0, color="#49535a", linestyle="--", linewidth=0.9)
    for position, (_, differences) in enumerate(cohorts.values()):
        counts(axis, differences, position, BLUE)
    save(figure, "multihost-paired")


def write_table(cohorts):
    lines = [
        r"% Generated by generate_v8_figures.py from paired model records.",
        r"\newcommand{\VEightMultihostTable}{%",
        r"\begin{tabular}{@{}lrrrr@{}}\toprule",
        r"Arrival pattern per 1{,}024-cycle block & Main & RR10 & RR1 & CGOF (2:1) \\\midrule",
    ]
    for case, (groups, _) in cohorts.items():
        lines.append(" & ".join([CASES[case][1], *(f"{mean(groups[policy]):.2f}" for policy in POLICIES)]) + r" \\")
    lines.append(r"\bottomrule\end{tabular}}")
    TABLE.write_text("\n".join(lines) + "\n", encoding="utf-8")


def main():
    trained = trained_bursts()
    control = matched_share()
    cohorts = multihost()
    OUT.mkdir(parents=True, exist_ok=True)
    with plt.rc_context({"font.size": 9, "axes.titlesize": 10, "axes.labelsize": 9,
                         "xtick.labelsize": 8.5, "pdf.fonttype": 42}):
        plot_trained(trained)
        plot_share(control)
        plot_multihost(cohorts)
    write_table(cohorts)


if __name__ == "__main__":
    main()
