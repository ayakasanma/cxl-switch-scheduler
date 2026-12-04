"""Render the CXL scheduler's seven publication figures and booktabs tables.

The preceding report's read-only collector checks its pinned inputs and
validates RTL/model agreement. This report also pins the unified hardware
audit, complete-drain control results, and full trained cohort.
"""
from __future__ import annotations

from collections import Counter, defaultdict
import hashlib
import json
from pathlib import Path
from statistics import mean

import matplotlib as mpl

mpl.use("Agg")
import matplotlib.patheffects as effects
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
from matplotlib.patches import FancyBboxPatch, Patch
from matplotlib.text import Text

import generate_v11_1_figures as evidence


GENERATED = Path(__file__).resolve().parent / "generated"
OUT = GENERATED / "figures" / "v12"
CORE = ("RR-1", "RR-10", "FAI-10", "CGOF", "CGRR")
TRAINED = ("FCFS", "RR-1", "RR-10", "FAI-10", "CGOF")
SINGLE_BULK = ("FAI-10", "RR-10", "RR-1", "CGOF (1:1)", "CGOF")
HARDWARE = ("RR-1", "RR-10", "FCFS", "FAI-10", "CGOF", "CGRR (w/ TS)", "CGRR")
HOSTS = (4, 8, 16)
BULK_COUNTS = (1, 2, 4, 8)
P99 = "Bursty P99 Latency (cycles)"
STALL = "Bulk Max Stall (cycles)"
INK = "#20262D"
MUTED = "#47535D"
GRID = "#E4E8EB"
EDGE = "#CFD7DE"
ROSE = "#FBECEF"
LIMIT = "#9D3150"
STYLE = {
    "font.family": "DejaVu Sans",
    "font.size": 8,
    "axes.titlesize": 9,
    "axes.titleweight": "bold",
    "axes.labelsize": 8,
    "axes.spines.top": False,
    "axes.spines.right": False,
    "axes.edgecolor": "#69747D",
    "axes.linewidth": 0.65,
    "axes.labelcolor": INK,
    "text.color": INK,
    "xtick.color": INK,
    "ytick.color": INK,
    "xtick.labelsize": 7.5,
    "ytick.labelsize": 7.5,
    "legend.fontsize": 7.5,
    "figure.facecolor": "white",
    "savefig.facecolor": "white",
    "savefig.bbox": None,
    "pdf.fonttype": 42,
    "mathtext.fontset": "dejavusans",
}
COLORS = {
    "RR-1": ("#009E73", "#00694D", "D", (0, (2, 1.5)), ""),
    "RR-10": ("#56B4E9", "#245F7F", "v", "-.", "///"),
    "FCFS": ("#CC79A7", "#763956", "P", "--", ""),
    "FAI-10": ("#4D4D4D", "#4D4D4D", "s", (0, (5, 2)), "xx"),
    "CGOF (1:1)": ("#CC79A7", "#763956", "p", "--", ""),
    "CGOF": ("#0072B2", "#004C79", "o", "-", ""),
    "CGRR (w/ TS)": ("#A66E00", "#704A00", "X", (0, (1, 1)), ""),
    "CGRR": ("#D55E00", "#903E00", "^", (0, (4, 1.5, 1, 1.5)), "\\\\\\"),
}


def collect():
    """Translate source identifiers once and retain the pinned estimators."""
    raw = evidence.collect()
    baseline = evidence.v10
    trained_keys = {
        "FCFS": "FCFS", "RR-1": "RR1", "RR-10": "RR10",
        "FAI-10": "MAIN", "CGOF": "INSIGHT_WINNER",
    }
    trained_rows = baseline.load_set(
        [
            *baseline.TRAINED_ROOT.glob("core/00-n4-confirmation/attempt001/results/*__revision_performance.json"),
            *baseline.TRAINED_ROOT.glob("dac/01-insight-confirmation/attempt001/results/*__dac_performance.json"),
        ],
        baseline.TRAINED_SET,
    )
    training = {}
    for policy, key in trained_keys.items():
        rows = sorted(
            (row for row in trained_rows if row["job"]["policy"] == key),
            key=lambda row: row["job"]["seed"],
        )
        rounds = {row["job"]["training_cycles"] for row in rows}
        baseline.require(
            len(rows) == 20 and len({row["job"]["seed"] for row in rows}) == 20
            and len(rounds) == 1 and all(
                row["status"] == "PASS" and row["evidence_kind"] == "RTL"
                and all(row["metrics"]["cohorts"][phase]["generated"]
                        == row["metrics"]["cohorts"][phase]["completed"] for phase in ("A", "B"))
                for row in rows
            ),
            f"incomplete trained cohort for {policy}",
        )
        training[policy] = {
            "seeds": tuple(row["job"]["seed"] for row in rows),
            "cycles": rounds.pop(),
            "single": [row["metrics"]["cohorts"]["A"]["pooled_sparse"]["generation_to_fire"] for row in rows],
            "burst": [row["metrics"]["cohorts"]["B"]["pooled_sparse"]["generation_to_fire"] for row in rows],
            "stall": [row["metrics"]["phases"]["B"]["gaps"][0]["samples"]["inter_service"]["wall_cycles"]["max"]
                      for row in rows],
        }
        if key in baseline.TRAINED_KEY_MAP:
            reference = raw["trained"][baseline.TRAINED_KEY_MAP[key]]
            baseline.require(list(zip([row["p99"] for row in training[policy]["burst"]],
                                      training[policy]["stall"])) == reference,
                             f"trained plot cross-check failed for {policy}")
    baseline.require(len({row["seeds"] for row in training.values()}) == 1, "unmatched training seeds")
    baseline.require(len({row["cycles"] for row in training.values()}) == 1, "different training lengths")

    sync_keys = dict(zip(SINGLE_BULK, baseline.E1B_POLICIES, strict=True))
    sync = {
        int(size): {policy: values["policies"][key]["sparse_p99"]["mean"]
                    for policy, key in sync_keys.items()}
        for size, values in raw["e1b_sweep"].items()
    }
    independent = {
        policy: tuple(mean(row[metric] for row in raw["e4b_groups"][("per-host", "random", key)])
                      for metric in ("sparse_p99", "heavy_max_gap"))
        for policy, key in sync_keys.items()
    }
    rtl_endpoints = {
        1: {policy: independent[policy][0] for policy in SINGLE_BULK},
        15: {policy: mean(row["sparse_p99"] for row in raw["e4b_groups"][("per-host", "synchronized", key)])
             for policy, key in sync_keys.items()},
    }
    for size, values in rtl_endpoints.items():
        baseline.require(sync[size] == values, f"synchrony summary disagrees with RTL at s={size}")
    sync.update(rtl_endpoints)

    hw_keys = dict(zip(HARDWARE, (baseline.HW_TABLE_ORDER[index] for index in (0, 1, 2, 3, 6, 7, 8)), strict=True))
    hardware = {
        policy: raw["hw"][hw_keys[policy]].copy()
        for policy in ("RR-10", "FCFS", "FAI-10")
    }
    unified = raw["unified_fastx"]
    cases = unified["cases"]
    for policy, variant in (("RR-1", "rr1"), ("CGRR", "stage2")):
        hardware[policy] = {
            "area": {size: cases[f"{variant}-n{size}"]["area"]["total_cell_um2"] for size in HOSTS},
            "setup": {size: cases[f"{variant}-n{size}"]["timing"]["setup"]["worst_slack_ns"] for size in HOSTS},
        }
    audited = read_pinned(
        "artifacts/fastx/v12-unified-switch-results-20261130.json",
        "ac97f124cc3549dd8220b5a6923074af8b12e5c2807b00fb2675449251087e5d",
    )["cases"]
    by_case = {row["case"]: row for row in audited}
    variants = {"CGOF": "cgof", "CGRR (w/ TS)": "cgrr-ts"}
    expected_cases = {f"{variant}-n{size}" for variant in variants.values() for size in HOSTS}
    baseline.require(len(audited) == len(expected_cases) and by_case.keys() == expected_cases
                     and all(row["state"] == "AUDITED" for row in audited),
                     "expected six audited CGOF and CGRR timestamp hardware cases")
    for policy, variant in variants.items():
        rows = {size: by_case[f"{variant}-n{size}"] for size in HOSTS}
        hardware[policy] = {
            "area": {size: row["area_um2"] for size, row in rows.items()},
            "setup": {size: row["setup"]["worst_slack_ns"] for size, row in rows.items()},
        }
    primary = read_pinned("docs/ppa/primary-20261021-v2.json",
                          "168e4bd6f44c3e850948ff1f4942d571a46e91a9272c940170c99e988b892a1d")
    fcfs = {row["N"]: row for row in primary["cases"] if row["policy"] == "fcfs"}
    for size, row in fcfs.items():
        baseline.require(abs(hardware["FCFS"]["area"][size] - row["cell_area"]) < 1e-8
                         and hardware["FCFS"]["setup"][size] == row["setup_slack_ns"],
                         f"FCFS hardware evidence disagrees at N={size}")
        hardware["FCFS"]["area"][size] = row["cell_area"]
        hardware["FCFS"]["setup"][size] = row["setup_slack_ns"]
    clock = cases["rr1-n4"]["timing"]["clock_period_ns"]
    for row in hardware.values():
        row["critical_path"] = {size: clock - row["setup"][size] for size in HOSTS}
    comparison = unified["comparison_by_n"]["n16"]
    relative_rr = comparison["unified_stage2_vs_unified_rr1"]
    area_cut = 100 * (1 - hardware["CGRR"]["area"][16] / hardware["CGOF"]["area"][16])
    step_two_area_cut = 100 * (1 - hardware["CGRR"]["area"][16] / hardware["CGRR (w/ TS)"]["area"][16])
    slack_gain = hardware["CGRR"]["setup"][16] - hardware["CGOF"]["setup"][16]
    scalars = {
        "CgrrAreaCutPctVsCgof": f"{area_cut:.1f}",
        "CgrrSlackNs": f"{hardware['CGRR']['setup'][16]:.2f}",
        "CgrrSlackExactNs": f"{hardware['CGRR']['setup'][16]:.3f}",
        "CgrrSlackGainNs": f"{slack_gain:.2f}",
        "CgrrAreaOverRrOnePct": f"{relative_rr['area_pct']:.2f}",
        "CgrrAreaKau": f"{hardware['CGRR']['area'][16] / 1000:.2f}",
        "CgrrFfCount": f"{comparison['unified_stage2']['ff_bits']:,}",
        "CgrrFfOverRrOne": f"{relative_rr['ff_delta']:,}",
        "CgrrCritPathNs": f"{hardware['CGRR']['critical_path'][16]:.2f}",
        "CgofCritPathNs": f"{hardware['CGOF']['critical_path'][16]:.2f}",
        "RrOneCritPathNs": f"{hardware['RR-1']['critical_path'][16]:.2f}",
        "FaiCritPathNs": f"{hardware['FAI-10']['critical_path'][16]:.2f}",
        "CgrrStepTwoAreaCutPct": f"{step_two_area_cut:.1f}",
    }

    core_keys = dict(zip(CORE, ("RR1", hw_keys["RR-10"], hw_keys["FAI-10"],
                               hw_keys["CGOF"], "CGOF (2:1, RR)"), strict=True))
    labels = {key: policy for policy, key in core_keys.items()}
    scaling, closed, sweep = defaultdict(dict), defaultdict(dict), defaultdict(dict)
    for (_, key), row in raw["v11_rtl_by_id"].items():
        policy = labels[key]
        load, compute, bulk = (row[field] for field in ("total_heavy_p", "t_comp", "n_heavy"))
        if load is not None:
            sweep[load][policy] = row
        elif compute is not None:
            closed[(bulk, compute)][policy] = row
        else:
            scaling[bulk][policy] = row
    control_data = read_pinned(
        "artifacts/implementation/v12-b1-ctrl-drain-20261130/b1-ctrl-drain-rtl-summary.json",
        "8a717c61d5bf069626e05e700a5e5b97c12fa1f87937a401a3dc9038c7459ea0",
    )
    summary = control_data["summary"]
    groups = {(row["policy"], row["n_heavy"]): row["fct_mean"] for row in summary}
    expected_groups = {(key, bulk) for key in core_keys.values() for bulk in BULK_COUNTS}
    baseline.require(len(summary) == len(expected_groups) and groups.keys() == expected_groups
                     and all(row["total_bursts"] == 320 for row in summary),
                     "expected 320 completed bursts in each of the 20 control groups")
    controls = {policy: control_data["fits"][key] for policy, key in core_keys.items()}
    for policy, key in core_keys.items():
        baseline.require(controls[policy]["fct_by_h"] == {str(bulk): groups[key, bulk] for bulk in BULK_COUNTS},
                         f"control fit and group means disagree for {policy}")
    baseline.require(controls["CGOF"] == controls["CGRR"], "credit-policy control fits disagree")
    for suffix, fit in (("RrOne", controls["RR-1"]), ("Cg", controls["CGOF"])):
        scalars.update({
            f"CtrlSlope{suffix}": f"{fit['slope']:.2f}",
            f"CtrlSlope{suffix}Ci": f"{fit['slope_ci95_low']:.2f}--{fit['slope_ci95_high']:.2f}",
            f"CtrlIntercept{suffix}": f"{fit['intercept']:.2f}",
            f"CtrlRsq{suffix}": f"{fit['r2']:.3f}",
        })
    credit_fit = controls["CGOF"]
    scalars["CtrlSlopeCutPct"] = f"{credit_fit['slope_reduction_vs_rr1_pct']:.1f}"
    scalars["CtrlSlopeCutCi"] = (
        rf"{credit_fit['slope_reduction_vs_rr1_pct_ci95_low']:.1f}\%--"
        rf"{credit_fit['slope_reduction_vs_rr1_pct_ci95_high']:.1f}\%"
    )
    accounting = next(iter(raw["b3_acct_rtl_by_id"].values()))
    burst_load = accounting["sparse_generated"] / (accounting["cycles_executed"] - accounting["drain_cycles"])
    return (training, independent, sync, hardware, scalars, scaling, controls, closed, sweep,
            burst_load, fcfs[4]["D"], fcfs[4]["descriptor_bits"], clock)


def read_pinned(relative_path, expected):
    path = evidence.ROOT / relative_path
    payload = path.read_bytes()
    evidence.v10.require(hashlib.sha256(payload).hexdigest() == expected, f"input hash mismatch: {relative_path}")
    return json.loads(payload)


def page(title, subtitle, rows, footer):
    fig = plt.figure(figsize=(7.2, 0.51 + sum(rows) + footer), layout="constrained")
    fig.get_layout_engine().set(h_pad=0.075, w_pad=0.16, hspace=0.07)
    grid = fig.add_gridspec(len(rows) + 2, 1, height_ratios=(0.51, *rows, footer))
    header = fig.add_subplot(grid[0])
    header.set_axis_off()
    header.text(0, 0.90, title, fontsize=13, weight="bold", va="top")
    header.text(0, 0.30, subtitle, fontsize=8, color=MUTED, va="top")
    foot = fig.add_subplot(grid[-1])
    foot.set_axis_off()
    return fig, list(grid)[1:-1], foot


def panel(ax, title, **labels):
    ax.set_title(title, loc="left", pad=8)
    ax.set(**labels)
    ax.grid(axis="y", color=GRID, linewidth=0.65)
    ax.set_axisbelow(True)
    ax.tick_params(length=2.8, width=0.65, pad=3)


def series(ax, xs, ys, policy, *, linestyle=None, hollow=False, markers=True, size=5, zorder=3):
    fill, edge, marker, dash, _ = COLORS[policy]
    style = {
        "color": fill, "linewidth": 1.45, "linestyle": dash if linestyle is None else linestyle,
        "marker": marker if markers else None, "markersize": size, "markeredgecolor": edge,
        "markeredgewidth": 0.8, "markerfacecolor": "white" if hollow else fill,
        "label": policy, "zorder": zorder,
    }
    if policy == "RR-10" and style["linestyle"] != "None":
        style["path_effects"] = [effects.Stroke(linewidth=2.35, foreground=edge), effects.Normal()]
    return ax.plot(xs, ys, **style)[0]


def policy_key(foot, handles, y, columns):
    previous = foot.get_legend()
    if previous is not None:
        foot.add_artist(previous)
    foot.legend(handles=handles, ncols=columns, loc="center left",
                bbox_to_anchor=(0, y), borderaxespad=0, frameon=False,
                handlelength=2.35, columnspacing=1.6)


def note(ax, x, y, heading, body):
    ax.text(x, y, heading, va="top", weight="bold", fontsize=8.5)
    ax.text(x, y - 0.28, body, va="top", color=MUTED, linespacing=1.45)


def save(fig, name):
    fig.canvas.draw()
    renderer = fig.canvas.get_renderer()
    bounds = fig.bbox.padded(-1)
    hidden_ticks = set()
    for ax in fig.axes:
        for axis in (ax.xaxis, ax.yaxis):
            low, high = sorted(axis.get_view_interval())
            for tick in (*axis.get_major_ticks(), *axis.get_minor_ticks()):
                if not ax.axison or not low - 1e-8 <= tick.get_loc() <= high + 1e-8:
                    hidden_ticks.update((tick.label1, tick.label2))
    text_bounds = []
    for artist in fig.findobj(Text):
        if artist in hidden_ticks or not artist.get_visible() or not artist.get_text():
            continue
        box = artist.get_window_extent(renderer)
        if not bounds.contains(*box.p0) or not bounds.contains(*box.p1):
            raise ValueError(f"{name}: text outside page: {artist.get_text()!r}")
        for previous, other in text_bounds:
            if box.padded(-0.5).overlaps(other.padded(-0.5)):
                raise ValueError(f"{name}: overlapping text: {previous!r}, {artist.get_text()!r}")
        text_bounds.append((artist.get_text(), box))
    fig.savefig(OUT / f"{name}.pdf", metadata={
        "Creator": "CXL Switch Scheduler figure generator", "CreationDate": None, "ModDate": None,
    })
    fig.savefig(OUT / f"{name}.png", dpi=300)
    plt.close(fig)


def architecture(depth, descriptor_bits):
    fig, rows, foot = page("CXL switch scheduler architecture",
                           "A shared switch datapath with selectable arbitration", (1.15, 1.18, 1.40), 0.30)
    for row, title in zip(rows[:2], ("(a) Shared lossless switch datapath",
                                    "(b) Rate-based priority classifier"), strict=True):
        ax = fig.add_subplot(row)
        ax.set_axis_off()
        ax.set(xlim=(0, 1), ylim=(0, 1))
        ax.text(0, 1, title, va="top", fontsize=9, weight="bold")
        if row == rows[0]:
            boxes = [
                (0, .155, "$N$ hosts\nBulk and Bursty", "#EDF5FA"),
                (.195, .195, f"Per-host FIFO\n{depth} entries\n{descriptor_bits}-bit descriptors", "#EDF5FA"),
                (.43, .16, "Policy Arbiter", "#F4F6F7"),
                (.63, .135, "Output Hold", "#F4F6F7"),
                (.805, .195, "Shared Egress Port", "#EDF5FA"),
            ]
        else:
            boxes = [
                (0, .205, "Per-host window\nfire counters", "#EDF5FA"),
                (.245, .16, "Eq. (1)\nthresholds", "#F4F6F7"),
                (.445, .20, "2-window\nhysteresis", "#F4F6F7"),
                (.685, .315, "High-Priority (HP)  |  2 credits/round\nLow-Priority (LP)  |  1 credit/round", "#EDF5FA"),
            ]
        for left, width, label, fill in boxes:
            ax.add_patch(FancyBboxPatch((left + 0.003, 0.05), width - 0.006, 0.60,
                                        boxstyle="round,pad=0.003,rounding_size=0.009",
                                        facecolor=fill, edgecolor=EDGE, linewidth=0.85))
            ax.text(left + width / 2, 0.35, label, ha="center", va="center", linespacing=1.45)
        for (left, width, *_), (right, *_) in zip(boxes, boxes[1:]):
            ax.annotate("", (right, 0.35), (left + width, 0.35),
                        arrowprops={"arrowstyle": "-|>", "color": MUTED, "lw": 0.9})

    timeline = fig.add_subplot(rows[2])
    timeline.set_axis_off()
    timeline.set(xlim=(0, 1), ylim=(0, 1))
    timeline.text(0, 1, "(c) Cycle-by-cycle grants", va="top", fontsize=9, weight="bold")
    timeline.text(0, 0.80, "$H=3$ Bulk hosts (B0–B2) and one Bursty host (S) with an 8-request burst",
                  va="top", color=MUTED)
    for y, label, burst_grants, outcome in (
        (0.48, "RR-1 (1:1)", ("S",), "1 beat/round → 8 rounds (fragmented)"),
        (0.17, "CGOF / CGRR (2:1)", ("S", "S"), "2 beats/round → 4 rounds (slope halved)"),
    ):
        timeline.text(0, y, label, va="center", weight="bold")
        grants = ("B0", "B1", "B2", *burst_grants) * 2
        positions = [0.195 + 0.048 * index for index in range(len(grants))]
        timeline.scatter(positions, [y] * len(grants), marker="s", s=19**2, linewidths=0,
                         c=[COLORS["CGOF"][0] if host == "S" else "#DFE5EB" for host in grants])
        for x, host in zip(positions, grants, strict=True):
            timeline.text(x, y, host, ha="center", va="center", fontsize=7.5, weight="bold",
                          color="white" if host == "S" else INK)
        timeline.text(positions[-1] + 0.045, y, "…", ha="center", va="center", color=MUTED)
        timeline.text(0.705, y, outcome, va="center", fontsize=7.5)
    foot.text(0, 0.65, "FAI-10 alternates 10-transfer HP/LP class turns. "
              "RR-1, RR-10, and CGRR omit arrival timestamps.", color=MUTED)
    save(fig, "fig1-architecture")


def trained_bursts(training):
    sample = training["CGOF"]
    fig, rows, foot = page("4-host trained bursts",
                           f"{len(sample['seeds'])} matched RTL seeds  |  "
                           f"{sample['cycles'] / 1e6:g} million cycles of classifier training", (2.75,), 0.36)
    grid = rows[0].subgridspec(1, 2, wspace=0.10)
    policies = ("FCFS", "FAI-10", "RR-10", "RR-1", "CGOF")
    for slot, title, values in (
        (grid[0], "(a) Bursty P99 Latency (cycles)", lambda row: [item["p99"] for item in row["burst"]]),
        (grid[1], "(b) Bulk Max Stall (cycles)", lambda row: row["stall"]),
    ):
        ax = fig.add_subplot(slot)
        panel(ax, title, yticks=range(len(policies)), yticklabels=policies, ylim=(4.55, -0.56),
              xlim=(0, 1.20 * max(max(values(training[policy])) for policy in policies)))
        for index, policy in enumerate(policies):
            fill, edge, *_ = COLORS[policy]
            runs = values(training[policy])
            for run, count in Counter(runs).items():
                offsets = [(rank - (count - 1) / 2) * 0.56 / max(7, count - 1) for rank in range(count)]
                ax.scatter([run] * count, [index + offset - 0.10 for offset in offsets], s=6,
                           facecolors="white", edgecolors=edge, linewidths=0.65, zorder=3)
            average = mean(runs)
            ax.scatter(average, index + 0.32, marker="D", s=24, color=fill,
                       edgecolor=edge, linewidth=0.75, zorder=4)
            ax.annotate(f"{average:.2f}", (average, index + 0.32), xytext=(6, 0),
                        textcoords="offset points", va="center",
                        weight="bold" if (policy == "CGOF" or policy == "RR-1" and slot == grid[1]) else "normal")
        ax.spines["left"].set_visible(False)
        ax.tick_params(axis="y", length=0)
    policy_key(foot, [
        Line2D([], [], marker="o", mfc="white", mec=MUTED, ls="None", ms=4, label="Individual RTL seed"),
        Line2D([], [], marker="D", color=INK, ls="None", ms=4, label=f"Mean across {len(sample['seeds'])} seeds"),
    ], 0.55, 2)
    save(fig, "fig2-n4-trained")


def single_bulk(independent, sync):
    fig, rows, foot = page("16-host single-Bulk bursts",
                           "1 Bulk host + 15 Bursty hosts  |  90% egress readiness", (2.75,), 1.00)
    grid = rows[0].subgridspec(1, 2, wspace=0.12, width_ratios=(1.05, 1))
    left, right = (fig.add_subplot(slot) for slot in grid)
    panel(left, "(a) Independent 8-request bursts", xlabel="Clock cycles",
          yticks=range(len(SINGLE_BULK)), yticklabels=SINGLE_BULK, ylim=(4.55, -0.55), xlim=(0, 51))
    left.spines["left"].set_visible(False)
    left.tick_params(axis="y", length=0)
    left.grid(False, axis="y")
    left.grid(True, axis="x", color=GRID, linewidth=0.65)
    stall_style = {"facecolor": "#E4E8EB", "edgecolor": MUTED, "linewidth": 0.65, "hatch": "///"}
    sizes = sorted(sync)
    handles = []
    for index, policy in enumerate(SINGLE_BULK):
        fill, edge, *_ = COLORS[policy]
        tail, stall = independent[policy]
        tail_bar = left.barh(index - 0.19, tail, height=0.34, color=fill, edgecolor=edge, linewidth=0.65)
        stall_bar = left.barh(index + 0.19, stall, height=0.34, **stall_style)
        for bar in (tail_bar, stall_bar):
            left.bar_label(bar, fmt="%.2f", padding=3, fontsize=7.5)
        ys = [sync[size][policy] for size in sizes]
        handles.append(series(right, sizes, ys, policy, markers=False, zorder=2))
        for subset, hollow in (((sizes[0], sizes[-1]), False), (sizes[1:-1], True)):
            series(right, subset, [sync[size][policy] for size in subset], policy,
                   linestyle="None", hollow=hollow, size=6 if policy in ("RR-10", "CGOF (1:1)") else 4.5)
    panel(right, "(b) Synchronized burst stress test", ylabel=P99, xticks=sizes,
          xlabel="Bursty hosts starting in the same cycle ($s$)", ylim=(0, 300))
    policy_key(foot, handles, 0.85, 5)
    foot.add_artist(foot.get_legend())
    foot.add_artist(foot.legend(handles=[
        Patch(facecolor=INK, label="Bursty P99 Latency"),
        Patch(**stall_style, label="Bulk Max Stall"),
    ], ncols=2, loc="center left", bbox_to_anchor=(0, 0.49), borderaxespad=0, frameon=False))
    foot.legend(handles=[
        Line2D([], [], marker="o", color=INK, ls="None", ms=4.5, label="Filled = RTL"),
        Line2D([], [], marker="o", mfc="white", mec=INK, ls="None", ms=4.5, label="Hollow = Python model"),
    ], ncols=2, loc="center left", bbox_to_anchor=(0.56, 0.49), borderaxespad=0, frameon=False)
    gain = independent["CGOF (1:1)"][0] - independent["CGOF"][0]
    foot.text(0, 0.01, f"At the same oldest-first ordering, 2:1 credits reduce Bursty P99 Latency by {gain:.1f} cycles.",
              weight="bold", va="bottom")
    save(fig, "fig3-n16-single-bulk")


def hardware_cost(hardware, clock, depth, scalars):
    fig, rows, foot = page("Pre-layout hardware cost and critical path",
                           f"SAED32 | {clock:g} ns clock | Unified switch_top | Full {depth}-entry per-host FIFOs",
                           (2.55,), 1.63)
    grid = rows[0].subgridspec(1, 2, wspace=0.14)
    left, right = (fig.add_subplot(slot) for slot in grid)
    handles = {}
    for policy in ("FAI-10", "RR-10", "FCFS", "CGRR (w/ TS)", "CGRR", "RR-1", "CGOF"):
        hollow = policy in ("FAI-10", "RR-10", "CGRR (w/ TS)")
        size = 8 if hollow else 4.4
        row = hardware[policy]
        handles[policy] = series(left, HOSTS, [row["area"][size] / 1000 for size in HOSTS],
                                 policy, hollow=hollow, size=size)
        series(right, HOSTS, [row["critical_path"][size] for size in HOSTS], policy, hollow=hollow, size=size)
    for ax, title, ylabel, upper in ((left, "(a) Cell area", "Cell Area (kAU)", 475),
                                     (right, "(b) Critical path delay", "Critical Path Delay (ns)", clock + 4)):
        panel(ax, title, xlabel="Host count ($N$)", ylabel=ylabel,
              xticks=HOSTS, xlim=(3, 18), ylim=(0, upper))
    right.axhline(clock, color="#8A949D", linestyle="--", lw=0.8)
    right.annotate(f"{clock:g} ns clock target ({1000 / clock:g} MHz)", (3.45, clock),
                   xytext=(0, 4), textcoords="offset points", va="bottom", color=MUTED, fontsize=7.5)
    of_delay = hardware["CGOF"]["critical_path"][16]
    ts_delay = hardware["CGRR (w/ TS)"]["critical_path"][16]
    of_slack = hardware["CGOF"]["setup"][16]
    ts_slack = hardware["CGRR (w/ TS)"]["setup"][16]
    ts_area = hardware["CGRR (w/ TS)"]["area"][16] / 1000
    rr_area = hardware["CGRR"]["area"][16] / 1000
    for ax, step, start, end in (
        (right, "1", of_delay, ts_delay),
        (left, "2", ts_area, rr_area),
    ):
        ax.annotate("", (16.85, end), (16.85, start), arrowprops={"arrowstyle": "->", "color": INK, "lw": 1.1})
        ax.hlines([start, end], 16.30, 16.82, color=MUTED, linewidth=0.65)
        ax.text(17.03, (start + end) / 2, step, weight="bold", va="center")
    policy_key(foot, [handles[policy] for policy in HARDWARE], 0.89, 7)
    foot.axhline(0.74, color=EDGE, linewidth=0.8)
    note(foot, 0.00, 0.65, "1 Replace age comparator at N=16",
         f"CGOF → CGRR (w/ TS)\n"
         f"{of_delay:.2f} → {ts_delay:.2f} ns critical path (−{100 * (1 - ts_delay / of_delay):.0f}%)\n"
         f"{of_slack:.2f} → {ts_slack:.2f} ns slack")
    note(foot, 0.52, 0.65, "2 Remove timestamp FFs at N=16",
         f"CGRR (w/ TS) → CGRR\n"
         f"{ts_area:.2f} → {rr_area:.2f} kAU (−{scalars['CgrrStepTwoAreaCutPct']}% step)\n"
         f"−{scalars['CgrrAreaCutPctVsCgof']}% vs. CGOF, +{scalars['CgrrAreaOverRrOnePct']}% full-switch vs. RR-1")
    save(fig, "fig4-hardware-cost")


def multi_bulk(scaling, controls):
    fig, rows, foot = page("16-host multi-Bulk contention scaling",
                           "8-request bursts  |  Means across matched RTL seeds  |  $H$ = active Bulk hosts",
                           (2.8,), 1.24)
    grid = rows[0].subgridspec(1, 2, wspace=0.13, width_ratios=(1.25, 1))
    left, right = (fig.add_subplot(slot) for slot in grid)
    panel(left, "(a) Burst completion time by load", xlabel="Active Bulk hosts ($H$)",
          ylabel="Mean Burst FCT (cycles)", xticks=BULK_COUNTS, ylim=(0, 80))
    panel(right, "(b) Latency and stall at $H=8$", xlabel=STALL, ylabel=P99,
          ylim=(0, 115), xlim=(0, 108))
    theory = [
        left.plot(BULK_COUNTS, [8 * (bulk + 1) for bulk in BULK_COUNTS], ls="--", lw=1.15,
                  color="#69747D", label="$8(H+1)$")[0],
        left.plot(BULK_COUNTS, [4 * (bulk + 2) for bulk in BULK_COUNTS], ls=(0, (5, 2.5)), lw=1.15,
                  color="#8A6A51", label="$4(H+2)$")[0],
    ]
    handles = {}
    for policy in ("RR-1", "RR-10", "FAI-10", "CGRR", "CGOF"):
        size = {"CGRR": 7.5, "CGOF": 4}.get(policy, 5.5)
        handles[policy] = series(left, BULK_COUNTS, [scaling[bulk][policy]["fct_mean"] for bulk in BULK_COUNTS],
                                 policy, linestyle="-", size=size)
        row = scaling[8][policy]
        point = (row["hv_gap_max"], row["sp_p99"])
        series(right, [point[0]], [point[1]], policy, linestyle="None", size=size + 1)
        offsets = {"CGOF": (8, 8), "CGRR": (8, -8), "RR-10": (-7, 0)}
        offset = offsets.get(policy, (7, 0))
        right.annotate(policy, point, xytext=offset, textcoords="offset points", va="center",
                       ha="left" if offset[0] > 0 else "right", fontsize=7.5)
    for policy in ("RR-1", "CGOF"):
        series(left, BULK_COUNTS, [controls[policy]["fct_by_h"][str(bulk)] for bulk in BULK_COUNTS],
               policy, linestyle=":", hollow=True, zorder=4)
    left.text(5.10, 7.5, "FAI-10: 10-transfer HP turn drains isolated bursts\n"
              "(higher Bulk stall; collapses on tight closed-loop)", ha="center", va="center",
              fontsize=7, color=MUTED, linespacing=1.15, in_layout=False,
              bbox={"facecolor": "white", "edgecolor": "none", "pad": 1.5})
    policy_key(foot, [handles[policy] for policy in CORE], 0.91, 5)
    policy_key(foot, [
        Line2D([], [], marker="o", color=INK, ms=4.2, label="Multi-tenant"),
        Line2D([], [], marker="o", mfc="white", color=INK, ls=":", ms=4.2,
               label="Single-Bursty control, complete drain (RR-1, CGOF/CGRR)"),
        *theory,
    ], 0.64, 4)
    rr = scaling[8]["RR-1"]["fct_mean"]
    cgof = scaling[8]["CGOF"]["fct_mean"]
    cgrr = scaling[8]["CGRR"]["fct_mean"]
    rr_fit, credit_fit = (controls[policy] for policy in ("RR-1", "CGOF"))
    cut_low = credit_fit["slope_reduction_vs_rr1_pct_ci95_low"]
    cut_high = credit_fit["slope_reduction_vs_rr1_pct_ci95_high"]
    foot.axhline(0.46, color=EDGE, lw=0.8)
    note(foot, 0, 0.37, f"CGOF cuts mean FCT by {100 * (1 - cgof / rr):.1f}% at $H=8$",
         f"{cgof:.2f} CGOF  /  {cgrr:.2f} CGRR  /  {rr:.2f} RR-1 cycles")
    note(foot, 0.47, 0.37, f"Isolated slope falls {credit_fit['slope_reduction_vs_rr1_pct']:.1f}% vs. RR-1",
         f"{rr_fit['slope']:.2f} → {credit_fit['slope']:.2f} cycles/Bulk host "
         f"(R² = {credit_fit['r2']:.3f}, 95% CI {cut_low:.1f}%-{cut_high:.1f}%)")
    save(fig, "fig5-multi-bulk-scaling")


def closed_loop_speedup(closed):
    import numpy as np

    records = read_pinned(
        "artifacts/implementation/v11-n16-rtl-20261129/rtl-20seeds.json",
        "cd793388d0baad1486877adf67be76cddeaf3b760cc8153c338852e4806507ca",
    )["records"]
    groups = defaultdict(list)
    for record in records:
        groups[record["config_id"], record["policy"]].append(record)

    speedup = {}
    rng = np.random.default_rng(20261129)
    for scenario, policies in closed.items():
        samples = {}
        reference_seeds = None
        for policy, summary in policies.items():
            group = sorted(groups[summary["config_id"], summary["policy"]], key=lambda record: record["seed"])
            seeds = tuple(record["seed"] for record in group)
            if reference_seeds is None:
                reference_seeds = seeds
            evidence.v10.require(
                len(set(seeds)) == len(seeds) == summary["n_seeds"] == 20
                and seeds == reference_seeds and all(
                    record["evidence_kind"] == "RTL_SIM" and record["holdout_parity"] == "BIT_EXACT"
                    and record["ws"] > 0 for record in group
                )
                and abs(mean(record["ws"] for record in group) - summary["ws"]) < 1e-12,
                f"unmatched weighted speedup evidence for {scenario}, {policy}",
            )
            samples[policy] = np.array([record["ws"] for record in group])
        indices = rng.integers(0, len(reference_seeds), size=(10_000, len(reference_seeds)))
        baseline = samples["RR-1"][indices].mean(axis=1)
        speedup[scenario] = {}
        for policy in CORE[1:]:
            value = 100 * (policies[policy]["ws"] / policies["RR-1"]["ws"] - 1)
            resamples = 100 * (samples[policy][indices].mean(axis=1) / baseline - 1)
            low, high = np.quantile(resamples, (0.025, 0.975))
            speedup[scenario][policy] = (value, low, high)
    return speedup


def closed_loop(closed):
    scenarios = sorted(closed, key=lambda pair: (pair[1], pair[0]))
    speedup = closed_loop_speedup({scenario: closed[scenario] for scenario in scenarios})
    seeds = next(iter(closed.values()))["CGOF"]["n_seeds"]
    fig, rows, foot = page("16-host closed-loop applications",
                           f"{seeds} matched RTL seeds  |  95% bootstrap CIs  |  $T_{{\\mathrm{{comp}}}}$ = compute cycles",
                           (2.10, 2.15), 0.66)
    top = fig.add_subplot(rows[0])
    bottom = fig.add_subplot(rows[1], sharex=top)
    batches = {
        scenario: {policy: (record["sp_bursts"], record["sp_bursts_ci95_low"], record["sp_bursts_ci95_high"])
                   for policy, record in policies.items()}
        for scenario, policies in closed.items()
    }
    upper = max(high for group in batches.values() for _, _, high in group.values())
    handles = {top: {}, bottom: {}}
    for ax, data, policies, width, title, limits in (
        (top, batches, CORE, 0.145, "(a) Completed Bursty Batches", (0, upper * 1.20)),
        (bottom, speedup, CORE[1:], 0.18, "(b) Weighted Speedup Change vs. RR-1 (%)", (-50, 50)),
    ):
        panel(ax, title, xticks=range(len(scenarios)), ylim=limits,
              xlim=(-0.58, len(scenarios) - 0.42))
        for index, policy in enumerate(policies):
            fill, edge, _, _, hatch = COLORS[policy]
            intervals = [data[scenario][policy] for scenario in scenarios]
            values = [value for value, _, _ in intervals]
            lower = [value - low for value, low, _ in intervals]
            upper_error = [high - value for value, _, high in intervals]
            centers = [position + (index - (len(policies) - 1) / 2) * width for position in range(len(scenarios))]
            handles[ax][policy] = ax.bar(centers, values, width * 0.89, color=fill,
                                         edgecolor="#A5ABB0" if policy == "FAI-10" else edge,
                                         linewidth=0.7, hatch=hatch, label=policy)
            ax.errorbar(centers, values, yerr=[lower, upper_error], ls="None", ecolor=INK,
                        elinewidth=0.8, capsize=2, capthick=0.75, zorder=4)
        ax.axvspan(2.5, 4.58, zorder=0, facecolor="#F1F4F6")
    top.tick_params(axis="x", labelbottom=False)
    top.text(3.54, 0.96, "Compute-dominated ($T_{\\mathrm{comp}} = 300$): FAI-10 leads",
             transform=top.get_xaxis_transform(), fontsize=7.5, weight="bold", ha="center", va="top")
    bottom.set_xticklabels([f"$H={bulk},\\ T_{{\\mathrm{{comp}}}}={compute}$" for bulk, compute in scenarios])
    bottom.set_yticks(range(-40, 41, 20), [f"{value:+d}%" if value else "0%" for value in range(-40, 41, 20)])
    bottom.axhline(0, color=INK, lw=0.9, zorder=0.9)
    bottom.set_title("RR-1 baseline = 0%", loc="right", pad=8, fontsize=7.5, color=MUTED, weight="normal")

    for scenario in ((4, 60), (8, 80)):
        index = scenarios.index(scenario)
        value, _, high = batches[scenario]["CGOF"]
        gain = 100 * (value / batches[scenario]["RR-1"][0] - 1)
        bar = handles[top]["CGOF"][index]
        top.annotate(f"CGOF +{gain:.1f}%\nvs. RR-1", (bar.get_x() + bar.get_width() / 2, high),
                     xytext=(0, 11), textcoords="offset points", ha="center", va="bottom",
                     color=COLORS["CGOF"][1], weight="bold",
                     arrowprops={"arrowstyle": "-", "lw": 0.7, "color": COLORS["CGOF"][1]})
    for scenario, policy, offset in (
        ((1, 40), "FAI-10", (0, -5)), ((4, 60), "CGOF", (0, 5)),
        ((8, 80), "CGOF", (2, 10)), ((8, 80), "CGRR", (5, 5)),
    ):
        value, low, high = speedup[scenario][policy]
        prefix = f"{policy} " if value < 0 else ""
        bar = handles[bottom][policy][scenarios.index(scenario)]
        center = bar.get_x() + bar.get_width() / 2
        bottom.annotate(f"{prefix}{value:+.1f}%", (center, low if value < 0 else high),
                        xytext=offset, textcoords="offset points", ha="center",
                        va="top" if value < 0 else "bottom", fontsize=7.5, weight="bold",
                        color=COLORS[policy][1])

    policy_key(foot, list(handles[top].values()), 0.88, 5)
    foot.text(0, 0.53, "(b) Paired-seed bootstrap of the ratio of mean weighted speedups (10,000 resamples).",
              fontsize=7.5, color=MUTED, va="center")
    foot.axhline(0.35, color=EDGE, lw=0.8)
    gains = [group["CGOF"][0] for group in speedup.values()]
    rr_stalls = [group["RR-10"]["hv_gap_max"] for group in closed.values()]
    credit_stalls = [group[policy]["hv_gap_max"] for group in closed.values() for policy in ("CGOF", "CGRR")]
    foot.text(0, 0.14, f"CGOF alone beats RR-1 in all five regimes ({min(gains):+.1f}% to {max(gains):+.1f}%). "
              f"Mean Bulk Max Stall: RR-10 {min(rr_stalls):.0f}-{max(rr_stalls):.0f} cycles, "
              f"CGOF/CGRR {min(credit_stalls):.0f}-{max(credit_stalls):.0f}.",
              fontsize=7, va="center")
    save(fig, "fig6-closed-loop")


def slo_sweep(sweep, burst_load):
    loads = sorted(sweep)
    caps = {"sp_p99": 40, "fct_p99": 48}
    seed_floor = 0.90
    ready = 0.90
    rate_limit = ready - burst_load
    fig, rows, foot = page("Meeting latency targets (SLOs) under increasing Bulk load",
                           f"4 Bulk + 12 Bursty hosts | {ready:.0%} egress readiness | Finite 8,192-cycle episodes + drain",
                           (2.68,), 1.42)
    grid = rows[0].subgridspec(1, 2, wspace=0.12)
    for slot, (metric, cap), title, ylabel in zip(
        grid, caps.items(), ("(a) Request latency SLO", "(b) Burst completion SLO"),
        (P99, "Burst FCT P99 (cycles)"), strict=True,
    ):
        ax = fig.add_subplot(slot)
        upper = max(record[metric] for group in sweep.values() for record in group.values()) + 8
        panel(ax, title, xlabel="Aggregate Bulk Offered Load (requests/cycle)", ylabel=ylabel,
              xticks=(0.20, 0.30, 0.40, 0.50, 0.60, 0.70, 0.85),
              xlim=(0.17, 0.88), ylim=(15, upper))
        ax.axhspan(cap, upper, color=ROSE, zorder=0)
        ax.axhline(cap, color=LIMIT, linestyle="--", lw=1)
        ax.axvline(rate_limit, color=MUTED, linestyle=":", lw=1)
        handles = [series(ax, loads, [sweep[load][policy][metric] for load in loads], policy, size=4.4)
                   for policy in CORE]
        ax.annotate(f"{cap}-cycle SLO", (0.18, cap), xytext=(0, 4),
                    textcoords="offset points", va="bottom", color=LIMIT)
        ax.annotate(f"Egress rate limit\n{rate_limit:.3f}", (rate_limit, 16.0), xytext=(-4, 0),
                    textcoords="offset points", ha="right", va="bottom", color=MUTED, linespacing=1.1)
    policy_key(foot, handles, 0.88, 5)
    foot.axhline(0.72, color=EDGE, linewidth=0.8)
    for group in sweep.values():
        for record in group.values():
            evidence.v10.require(all(record[metric] <= cap for metric, cap in caps.items()) == record["slo_mean_pass"],
                                 "joint mean SLO disagrees with the pinned result")
    credit_limits = {}
    for mode, passes in (
        ("mean", lambda row: all(row[metric] <= cap for metric, cap in caps.items())),
        ("seed", lambda row: row["slo_pass_rate"] >= seed_floor),
    ):
        rr_limit = max(load for load in loads if passes(sweep[load]["RR-1"]))
        maximum = max(load for load in loads if all(passes(sweep[load][policy]) for policy in ("CGOF", "CGRR")))
        credit_limits[mode] = maximum
        evidence.v10.require(all(passes(sweep[load][policy]) for load in loads if load <= maximum
                                 for policy in ("CGOF", "CGRR")), f"credit-policy {mode} compliance is not continuous on grid")
        criterion = "Mean across seeds" if mode == "mean" else f"≥{seed_floor:.0%} of seeds"
        lower_bound = "≥" if maximum == loads[-1] else ""
        foot.text(0, 0.35 if mode == "mean" else 0.13,
                  f"{criterion}: {rate_limit / rr_limit:.1f}× at egress limit ({rate_limit:.3f}) and "
                  f"{lower_bound}{maximum / rr_limit:.1f}× at finite cap ({maximum:.2f} vs. {rr_limit:.2f}).", color=MUTED)
    foot.text(0, 0.57, f"CGOF and CGRR meet both SLO criteria through {min(credit_limits.values()):.2f} Bulk offered load",
              weight="bold")
    save(fig, "fig7-slo-sweep")


def make_tex(training, hardware, scalars, scaling):
    def line(cells):
        return " & ".join(cells) + r" \\"

    def table(name, columns, headers, rows):
        return [
            rf"\newcommand{{\{name}}}{{%",
            rf"\begin{{tabular}}{{@{{}}{columns}@{{}}}}\toprule",
            *headers, r"\midrule", *rows, r"\bottomrule", r"\end{tabular}}", "",
        ]

    trained_rows = []
    for policy in TRAINED:
        values = []
        for phase in ("single", "burst"):
            records = training[policy][phase]
            values.extend((f"{mean(row['mean'] for row in records):.2f}",
                           f"{mean(row['p99'] for row in records):.2f}",
                           str(max(row["max"] for row in records))))
        trained_rows.append(line([policy, *values, f"{mean(training[policy]['stall']):.2f}"]))
    hardware_rows = []
    for policy in HARDWARE:
        row = hardware[policy]
        hardware_rows.append(line([policy, *(f"{row['area'][size] / 1000:.2f}" for size in HOSTS),
                                   *(f"{row['critical_path'][size]:.2f}" for size in HOSTS),
                                   f"{row['setup'][16]:.2f}"]))
    scaling_rows = []
    for bulk in BULK_COUNTS:
        if scaling_rows:
            scaling_rows.append(r"\addlinespace[3pt]")
        for index, policy in enumerate(CORE):
            row = scaling[bulk][policy]
            scaling_rows.append(line([
                str(bulk) if index == 0 else "", policy, f"{row['sp_p99']:.2f}", f"{row['fct_mean']:.2f}",
                f"{row['fct_p99']:.2f}", f"{row['hv_gap_max']:.2f}", rf"${row['fct_speedup_vs_rr1']:.2f}\times$",
            ]))

    return "\n".join([
        "% Generated by generate_v12_figures.py. Requires booktabs.",
        "% Across seeds: mean of per-run means, P99s and max stalls, and maximum of per-run latency maxima.",
        *(rf"\newcommand{{\{name}}}{{{value}}}" for name, value in scalars.items()), "",
        *table("VTwelveTrainedTable", "lrrrrrrr", [
            r" & \multicolumn{3}{c}{Single Arrivals (cycles)} & \multicolumn{4}{c}{8-Request Bursts (cycles)} \\",
            r"\cmidrule(lr){2-4}\cmidrule(lr){5-8}",
            line(["Policy", "Mean", "P99", "Max", "Mean", "P99", "Max", "Bulk Max Stall"]),
        ], trained_rows),
        *table("VTwelveHardwareTable", "lrrrrrrr", [
            r" & \multicolumn{3}{c}{Cell Area (kAU)} & \multicolumn{3}{c}{Critical Path (ns)} & Slack (ns) \\",
            r"\cmidrule(lr){2-4}\cmidrule(lr){5-7}",
            line(["Policy", *(f"$N={size}$" for size in HOSTS * 2), "$N=16$"]),
        ], hardware_rows),
        *table("VTwelveMultiBulkTable", "llrrrrr", [
            r" & & \multicolumn{4}{c}{Clock cycles} & \\",
            r"\cmidrule(lr){3-6}",
            line(["$H$", "Policy", r"\shortstack{Bursty P99\\Latency}", r"\shortstack{Burst FCT\\Mean}",
                  r"\shortstack{Burst FCT\\P99}", r"\shortstack{Bulk Max\\Stall}",
                  r"\shortstack{FCT Speedup\\vs.\ RR-1}"]),
        ], scaling_rows),
    ])


def main():
    (training, independent, sync, hardware, scalars, scaling, controls, closed, sweep,
     burst_load, depth, descriptor_bits, clock) = collect()
    OUT.mkdir(parents=True, exist_ok=True)
    with mpl.rc_context(STYLE):
        architecture(depth, descriptor_bits)
        trained_bursts(training)
        single_bulk(independent, sync)
        hardware_cost(hardware, clock, depth, scalars)
        multi_bulk(scaling, controls)
        closed_loop(closed)
        slo_sweep(sweep, burst_load)
    (GENERATED / "v12_results.tex").write_text(make_tex(training, hardware, scalars, scaling),
                                               encoding="utf-8", newline="\n")
    print(f"Generated seven PDF/PNG figure pairs in {OUT} and v12_results.tex")


if __name__ == "__main__":
    main()
