"""Generate all V11 publication figures (Figs. 1-9, PDF+300-DPI PNG), LaTeX tables, and manifest.

Reuses and verifies all 13 pinned V10 evidence records via generate_v10_figures.collect()
plus the 4 pinned V11 Stage A N=16 Verilator RTL & reference-model records under
artifacts/implementation/v11-n16-rtl-20261129/. Never edits V7-V10 artifacts.
"""
from __future__ import annotations

from collections import Counter
import hashlib
import json
from pathlib import Path
from statistics import mean
import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))

import generate_v10_figures as v10  # noqa: E402

OUT = HERE / "generated" / "figures" / "v11"
TEX = HERE / "generated" / "v11_results.tex"
MANIFEST = HERE / "generated" / "v11_figure_manifest.json"

V11_PINS = {
    "artifacts/implementation/v11-n16-rtl-20261129/rtl-20seeds-manifest.json":
        "b61afb6caf12664c27cd8a6114b96d367ae6ad13a36725abfdc5ca5ed3b14093",
    "artifacts/implementation/v11-n16-rtl-20261129/rtl-summary.json":
        "bfec1d8a585687c707c15992f3264f817e84124a21f725fa91660f2561123ed7",
    "artifacts/implementation/v11-n16-rtl-20261129/rtl-traces.json":
        "45f15d773371cfefc578e8b4c20c4235ce4e909dbf06a3daa5b35280c0d921b1",
    "artifacts/implementation/v11-n16-rtl-20261129/model-summary.json":
        "1fda5cc847576989e5112a100c828def40e33f672d05f4b17821f82ffc559484",
}

# Unified Okabe-Ito colorblind-safe policy styling across Figs. 3-9
CGOF2_OF_COLOR = "#0072B2"
STAGE2_RR_COLOR = "#D55E00"
RR1_COLOR = "#009E73"
RR10_COLOR = "#56B4E9"
MAIN_COLOR = "#4D4D4D"
CGOF1_OF_COLOR = "#CC79A7"
DARK = "#1F2328"
MUTED = "#4D555E"
GRID = "#E3E7EA"

POLICY_STYLES = {
    "CGOF (2:1, OF)": dict(color=CGOF2_OF_COLOR, marker="o", ls="-", lw=1.9, ms=4.8, mfc=CGOF2_OF_COLOR, label="CGOF (2:1, OF)", zorder=6),
    "CGOF (2:1, RR)": dict(color=STAGE2_RR_COLOR, marker="^", ls="--", lw=1.7, ms=4.9, mfc="white", mew=1.35, label="Stage 2 CGOF (2:1, RR)", zorder=5),
    "RR1": dict(color=RR1_COLOR, marker="D", ls=":", lw=1.6, ms=4.1, mfc=RR1_COLOR, label="RR1", zorder=4),
    "RR10": dict(color=RR10_COLOR, marker="v", ls="-.", lw=1.5, ms=4.6, mfc=RR10_COLOR, label="RR10", zorder=3),
    "Main": dict(color=MAIN_COLOR, marker="s", ls="-", lw=1.45, ms=4.1, mfc=MAIN_COLOR, label="Main FAI", zorder=2),
    "CGOF (1:1, OF)": dict(color=CGOF1_OF_COLOR, marker="p", ls="--", lw=1.4, ms=4.8, mfc="white", mew=1.2, label="CGOF (1:1, OF)", zorder=3),
}


def style() -> None:
    """Configure uniform readable typography and vector-safe PDF export."""
    plt.rcParams.update({
        "font.family": "DejaVu Sans",
        "font.size": 8.0,
        "axes.spines.top": False,
        "axes.spines.right": False,
        "pdf.fonttype": 42,
        "svg.fonttype": "none",
        "axes.titlesize": 8.6,
        "axes.labelsize": 8.0,
        "xtick.labelsize": 7.5,
        "ytick.labelsize": 7.5,
        "legend.fontsize": 7.2,
    })


def save(fig: plt.Figure, stem: str) -> None:
    """Save vector PDF and 300-DPI PNG outputs cleanly."""
    OUT.mkdir(parents=True, exist_ok=True)
    fig.savefig(
        OUT / f"{stem}.pdf",
        metadata={"Creator": "CXL report v11", "CreationDate": None, "ModDate": None},
    )
    fig.savefig(OUT / f"{stem}.png", dpi=300)
    plt.close(fig)


def collect() -> dict:
    """Verify all 17 pinned upstream files (13 V10 + 4 V11 Stage A) and assemble figure data."""
    v10_data = v10.collect()
    for rel, want in V11_PINS.items():
        path = ROOT / rel
        v10.require(path.is_file(), f"missing V11 pinned input: {rel}")
        got = v10.sha(path)
        v10.require(got == want, f"V11 hash mismatch {rel}: {got} != {want}")

    rtl_manifest = json.loads((ROOT / "artifacts/implementation/v11-n16-rtl-20261129/rtl-20seeds-manifest.json").read_bytes())
    v10.require(
        rtl_manifest.get("status") == "PASS"
        and rtl_manifest.get("evidence_kind") == "RTL_SIM"
        and rtl_manifest["summary"]["runs_passed"] == 2100
        and rtl_manifest["summary"]["bit_exact_holdout_matches"] == 2100
        and rtl_manifest["summary"]["stage2_runs_passed"] == 420
        and rtl_manifest["summary"]["trace_exact_matches"] == 11,
        "V11 N16 RTL manifest summary validation failed",
    )

    rtl_summary_raw = json.loads((ROOT / "artifacts/implementation/v11-n16-rtl-20261129/rtl-summary.json").read_bytes())
    model_summary_raw = json.loads((ROOT / "artifacts/implementation/v11-n16-rtl-20261129/model-summary.json").read_bytes())
    rtl_traces_raw = json.loads((ROOT / "artifacts/implementation/v11-n16-rtl-20261129/rtl-traces.json").read_bytes())

    rtl_by_id = {(r["config_id"], r["policy"]): r for r in rtl_summary_raw["summary"]}
    model_by_id = {(r["config_id"], r["policy"]): r for r in model_summary_raw["summary"]}
    v10.require(len(rtl_by_id) == 105, f"expected 105 RTL summary rows, got {len(rtl_by_id)}")

    for key, r_row in rtl_by_id.items():
        m_row = model_by_id[key]
        for metric in ("sp_p99", "fct_mean", "fct_p99", "hv_gap_max"):
            v10.require(abs(float(r_row[metric]) - float(m_row[metric])) <= 1e-12, f"RTL/model diff on {key} {metric}")

    return {
        **v10_data,
        "v11_manifest": rtl_manifest,
        "v11_rtl_by_id": rtl_by_id,
        "v11_model_by_id": model_by_id,
        "v11_traces": {(t["config_id"], t["policy"], t["seed"]): t["events"] for t in rtl_traces_raw["traces"]},
    }


def _box(ax: plt.Axes, x: float, y: float, w: float, h: float, text: str, *,
         fc: str = "#FFFFFF", ec: str = DARK, lw: float = 1.0, fs: float = 6.7,
         bold: bool = False, ls: str = "-", text_color: str = DARK, rad: float = 0.015) -> None:
    patch = FancyBboxPatch(
        (x, y), w, h,
        boxstyle=f"round,pad=0.004,rounding_size={rad}",
        facecolor=fc, edgecolor=ec, linewidth=lw, linestyle=ls, zorder=3,
    )
    ax.add_patch(patch)
    ax.text(
        x + w / 2.0, y + h / 2.0, text,
        ha="center", va="center", fontsize=fs,
        fontweight="bold" if bold else "normal",
        color=text_color, linespacing=1.18, zorder=4,
    )


def _arrow(ax: plt.Axes, p0: tuple[float, float], p1: tuple[float, float], *,
           color: str = DARK, lw: float = 1.05, ls: str = "-", rad: float = 0.0) -> None:
    arr = FancyArrowPatch(
        p0, p1,
        arrowstyle="-|>,head_length=4.0,head_width=2.5",
        connectionstyle=f"arc3,rad={rad}",
        color=color, linewidth=lw, linestyle=ls, zorder=3,
    )
    ax.add_patch(arr)


def plot_arch_3panel() -> None:
    """Fig. 1: Clean 3-panel architecture overview without area/bit-budget clutter."""
    fig, axes = plt.subplots(
        1, 3, figsize=(7.20, 3.10),
        gridspec_kw={"width_ratios": [1.22, 0.96, 1.08], "wspace": 0.05},
    )
    fig.subplots_adjust(left=0.008, right=0.992, top=0.94, bottom=0.02, wspace=0.05)

    for ax in axes:
        ax.set(xlim=(0, 1), ylim=(0, 1))
        ax.axis("off")

    # Panel containers
    panel_titles = [
        "(a) Shared Switch Datapath",
        "(b) Shared Classifier",
        "(c) Grant Policies (Main vs. CGOF)",
    ]
    for ax, ttl in zip(axes, panel_titles):
        bg = FancyBboxPatch(
            (0.01, 0.02), 0.98, 0.96,
            boxstyle="round,pad=0.0,rounding_size=0.02",
            facecolor="#FAFBFB", edgecolor="#CFD6DC", linewidth=0.9, zorder=0,
        )
        ax.add_patch(bg)
        ax.text(0.04, 0.95, ttl, ha="left", va="top", fontsize=7.4, fontweight="bold", color=DARK)

    # Panel (a): Datapath
    ax = axes[0]
    _box(ax, 0.035, 0.63, 0.215, 0.19, "Host 0..N-1\n105b desc.\nvalid / ready", fc="#EEF4F8", ec=CGOF2_OF_COLOR, fs=5.4, bold=True)
    _box(ax, 0.035, 0.25, 0.215, 0.24, "Admission\nDeny if FIFO\nfull (16 deep)\nNo bypass", fc="#F5F7F8", ec=MUTED, fs=5.3)
    _arrow(ax, (0.142, 0.63), (0.142, 0.49), color=MUTED, lw=0.9)

    _box(ax, 0.295, 0.46, 0.235, 0.36, "Per-Host FIFOs\n16 deep each\n(1 FIFO/host)\n\nHead + opt.\n32b ts bank", fc="#FFFFFF", ec=CGOF2_OF_COLOR, lw=1.1, fs=5.4)
    _arrow(ax, (0.25, 0.72), (0.295, 0.72), color=CGOF2_OF_COLOR)
    _box(ax, 0.295, 0.16, 0.235, 0.20, "TS Gate\nOF: kept\nStg.2/RR:\n0 TS FFs", fc="#FFF4ED", ec=STAGE2_RR_COLOR, ls="--", fs=5.2)
    _arrow(ax, (0.412, 0.36), (0.412, 0.46), color=STAGE2_RR_COLOR, ls="--", lw=0.9)

    _box(ax, 0.575, 0.49, 0.19, 0.33, "Active\nArbiter\nMain / RR\n/ CGOF", fc="#EEF6F2", ec=RR1_COLOR, lw=1.1, fs=5.4, bold=True)
    _arrow(ax, (0.53, 0.65), (0.575, 0.65), color=DARK)

    _box(ax, 0.805, 0.49, 0.16, 0.33, "Output\nHold\nFreeze on\nstall; pop\non fire", fc="#FFFFFF", ec=DARK, lw=1.0, fs=5.1)
    _arrow(ax, (0.765, 0.65), (0.805, 0.65), color=DARK)
    _box(ax, 0.575, 0.13, 0.39, 0.22, "Single Egress Port\n1 transfer/cycle on\nout_valid & out_ready", fc="#EEF4F8", ec=CGOF2_OF_COLOR, fs=5.4, bold=True)
    _arrow(ax, (0.885, 0.49), (0.885, 0.35), color=CGOF2_OF_COLOR, lw=1.1)
    _arrow(ax, (0.67, 0.35), (0.67, 0.49), color=RR1_COLOR, lw=0.95)
    ax.text(0.69, 0.415, "fire", fontsize=5.4, color=RR1_COLOR, fontweight="bold")

    # Panel (b): Classifier
    ax = axes[1]
    _box(ax, 0.05, 0.70, 0.90, 0.15, "Window Counters (W = 5M)\n23b B[h] fires, S total", fc="#EEF4F8", ec=CGOF2_OF_COLOR, fs=5.7, bold=True)
    _box(ax, 0.05, 0.49, 0.90, 0.16, "Window-Close Eq. (1)\nUP: 10NB<3S | DOWN: NB>S\n(else KEEP; S=0: idle)", fc="#FFFFFF", ec=DARK, fs=5.4)
    _arrow(ax, (0.50, 0.70), (0.50, 0.65), color=DARK)

    _box(ax, 0.04, 0.22, 0.24, 0.18, "High (H)\n2 cred /\nHi turn", fc="#EEF6F2", ec=RR1_COLOR, fs=5.3, bold=True)
    _box(ax, 0.36, 0.24, 0.28, 0.14, "Buffer\nBH / BL", fc="#FFF9EA", ec="#997000", fs=5.3)
    _box(ax, 0.72, 0.22, 0.24, 0.18, "Low (L)\n1 cred /\nLo turn", fc="#FFF4ED", ec=STAGE2_RR_COLOR, fs=5.3, bold=True)
    _arrow(ax, (0.28, 0.34), (0.36, 0.34), color=STAGE2_RR_COLOR, lw=0.9)
    _arrow(ax, (0.64, 0.34), (0.72, 0.34), color=STAGE2_RR_COLOR, lw=0.9)
    _arrow(ax, (0.72, 0.27), (0.64, 0.27), color=RR1_COLOR, lw=0.9)
    _arrow(ax, (0.36, 0.27), (0.28, 0.27), color=RR1_COLOR, lw=0.9)
    _arrow(ax, (0.50, 0.49), (0.50, 0.38), color=DARK, lw=0.9)
    ax.text(0.50, 0.10, "Heavy/Sparse = offered load;\nHigh/Low = classifier state.",
            ha="center", va="center", fontsize=5.5, color=MUTED, linespacing=1.2)

    # Panel (c): Grant Policies
    ax = axes[2]
    _box(ax, 0.045, 0.64, 0.91, 0.21, "Main FAI (Class Turns)\n10-fire High <-> 10-fire Low\nYields if class empty; bursts\nwait full Low turn if straddled.", fc="#F4F5F6", ec=MAIN_COLOR, fs=5.3)
    _box(ax, 0.045, 0.34, 0.91, 0.25, "CGOF (2:1) Grant Credits\nArbiter budget (not CXL link):\nHigh = 2 credits | Low = 1 credit\nFire: -1; none eligible -> refill.", fc="#EEF4F8", ec=CGOF2_OF_COLOR, lw=1.1, fs=5.4, bold=True)
    _box(ax, 0.045, 0.06, 0.43, 0.21, "Oldest-First (OF)\nEarliest 32b TS\n(1.249 ns N16)", fc="#FFFFFF", ec=CGOF2_OF_COLOR, fs=5.3)
    _box(ax, 0.525, 0.06, 0.43, 0.21, "Stage 2 Elig. RR\nCircular pointer;\n-23% area vs. OF", fc="#FFF4ED", ec=STAGE2_RR_COLOR, ls="--", fs=5.3)
    _arrow(ax, (0.33, 0.34), (0.26, 0.27), color=CGOF2_OF_COLOR, lw=0.9)
    _arrow(ax, (0.67, 0.34), (0.74, 0.27), color=STAGE2_RR_COLOR, lw=0.9, ls="--")

    save(fig, "arch-3panel-v11")


def plot_request_delay(data: dict) -> None:
    """Fig. 2: Request generation-to-output delay decomposition (seed 529, RTL_SIM)."""
    stats = data["latency_example"]
    s0 = stats["generation_to_acceptance"]
    s1 = stats["acceptance_to_fire"]
    total = stats["generation_to_fire"]

    fig = plt.figure(figsize=(3.55, 2.22))
    ax = fig.add_axes((0, 0, 1, 1), xlim=(0, 1), ylim=(0, 1))
    ax.axis("off")

    ax.text(0.03, 0.96, "CGOF (2:1, OF) -- 8-req bursts -- seed 529 (N4 RTL)", va="top", fontweight="bold", fontsize=7.6, color=DARK)
    ax.text(0.03, 0.87, f"{total['count']:,} Sparse requests; delays in cycles (Lower is better)", va="top", fontsize=6.9, color=MUTED)

    start, admit, finish = 0.13, 0.50, 0.87
    timeline = 0.52
    ax.plot([start, finish], [timeline, timeline], color=DARK, lw=1.2)
    for x, lbl in ((start, "Generated"), (admit, "Admitted\nto FIFO"), (finish, "Output\nfire")):
        ax.plot([x, x], [timeline - 0.045, timeline + 0.045], color=DARK, lw=1.2)
        ax.text(x, timeline - 0.065, lbl, ha="center", va="top", fontsize=7.0, color=DARK)

    for xa, xb, col, ttl, sub in (
        (start, admit, CGOF2_OF_COLOR, "Pre-admission wait", f"Mean {s0['mean']:.2f}, P99 {s0['p99']}"),
        (admit, finish, STAGE2_RR_COLOR, "In-switch wait + hold", f"Mean {s1['mean']:.2f}, P99 {s1['p99']}"),
    ):
        xm = (xa + xb) / 2.0
        ax.annotate("", xy=(xb, 0.625), xytext=(xa, 0.625), arrowprops=dict(arrowstyle="<->", color=col, lw=1.3))
        ax.text(xm, 0.72, ttl, ha="center", va="bottom", fontweight="bold", fontsize=7.2, color=col)
        ax.text(xm, 0.655, sub, ha="center", va="bottom", fontsize=7.0, color=DARK)

    ax.annotate("", xy=(finish, 0.26), xytext=(start, 0.26), arrowprops=dict(arrowstyle="<->", color=DARK, lw=1.3))
    ax.text(0.50, 0.28, f"Total delay (Sparse P99): Mean {total['mean']:.2f}, P99 {total['p99']} cycles",
            ha="center", va="bottom", fontweight="bold", fontsize=7.2, color=DARK)
    ax.text(0.50, 0.03, "Pre-FIFO floor (8-req burst): (0+...+7)/8 = 3.50 mean, 7 max.\nHeavy Gap = max cycles between Heavy fires (not request delay).",
            ha="center", va="bottom", fontsize=6.4, color=MUTED, linespacing=1.2)
    save(fig, "request-delay-v11")


def _setup_dot_axis(axis: plt.Axes, labels: list[str] | tuple[str, ...], title: str, xlabel: str) -> None:
    axis.set(
        yticks=range(len(labels)),
        yticklabels=labels,
        ylim=(len(labels) - 0.45, -0.65),
        xlabel=xlabel,
    )
    axis.set_title(title, loc="left", fontweight="bold", pad=6, fontsize=7.5)
    axis.tick_params(axis="y", length=0, pad=5)
    axis.spines["left"].set_visible(False)
    axis.grid(axis="x", color=GRID, linewidth=0.7)
    axis.set_axisbelow(True)


def _plot_count_row(axis: plt.Axes, values: list[int] | list[float], position: int, color: str,
                    label_side: str = "right", diamond_offset: float = -0.29, highlight: bool = False) -> None:
    frequencies = Counter(values)
    axis.scatter(
        list(frequencies), [position] * len(frequencies),
        s=[6 * count for count in frequencies.values()],
        marker="o", facecolors="white", edgecolors=color, linewidths=1.0 if highlight else 0.85, zorder=3,
    )
    average = mean(values)
    axis.scatter(average, position + diamond_offset, s=24, c=color, marker="D", zorder=4)
    dx = 5.5 if label_side == "right" else -5.5
    ha = "left" if label_side == "right" else "right"
    axis.annotate(
        f"{average:.2f}", (average, position + diamond_offset),
        xytext=(dx, 0), textcoords="offset points", va="center", ha=ha,
        color=color, fontsize=7.6, fontweight="bold" if highlight else "normal",
    )


def plot_trained_bursts(data: dict) -> None:
    """Fig. 3: N4 trained RTL burst comparison highlighting CGOF 12.35 P99 and RR1 3.05 Heavy gap."""
    groups = data["trained"]
    display_labels = ["Main FAI", "RR10", "RR1", "CGOF (2:1, OF)"]
    keys = v10.TRAINED_POLICIES
    fig, axes = plt.subplots(1, 2, figsize=(7.05, 2.48), layout="constrained", gridspec_kw={"wspace": 0.12})

    titles = ("(a) Sparse P99 (Lower is better)", "(b) Heavy Service Gap (Lower is better)")
    for idx, (ax, ttl) in enumerate(zip(axes, titles)):
        _setup_dot_axis(ax, display_labels, ttl, "Clock cycles (Lower is better)")
        ax.set(xlim=(0, 29.0), xticks=(0, 5, 10, 15, 20, 25), ylim=(3.48, -0.72))
        for pos, key in enumerate(keys):
            color = CGOF2_OF_COLOR if key == "CGOF (2:1)" else (RR1_COLOR if key == "RR1" else MAIN_COLOR)
            is_best = (idx == 0 and key == "CGOF (2:1)") or (idx == 1 and key == "RR1")
            _plot_count_row(ax, [row[idx] for row in groups[key]], pos, color, highlight=is_best)

    axes[0].text(27.8, 3.05, "Best Sparse P99\n12.35 cycles", ha="right", va="center", fontsize=6.8, color=CGOF2_OF_COLOR, fontweight="bold")
    axes[1].text(27.8, 2.00, "Shortest Heavy Gap\n3.05 cycles", ha="right", va="center", fontsize=6.8, color=RR1_COLOR, fontweight="bold")

    handles = [
        axes[0].scatter([], [], s=24, c=DARK, marker="D", label="Mean (20 RTL seeds)"),
        axes[0].scatter([], [], s=6, facecolors="white", edgecolors=DARK, linewidths=0.9, label="1 run"),
        axes[0].scatter([], [], s=30, facecolors="white", edgecolors=DARK, linewidths=0.9, label="5 runs"),
        axes[0].scatter([], [], s=60, facecolors="white", edgecolors=DARK, linewidths=0.9, label="10 runs"),
    ]
    fig.legend(handles=handles, loc="outside upper center", frameon=False, ncol=4, columnspacing=1.5, handletextpad=0.35, fontsize=7.5)
    save(fig, "trained-bursts-v11")


def _annotate_pair(axis: plt.Axes, x: float, y: float, side: str, color: str, pad_pts: float = 3.5, fontsize: float = 6.9) -> None:
    dx = pad_pts if side == "right" else -pad_pts
    ha = "left" if side == "right" else "right"
    axis.annotate(f"{x:.2f}", (x, y), xytext=(dx, 0), textcoords="offset points", va="center", ha=ha, fontsize=fontsize, color=color)


def plot_matched_share(data: dict) -> None:
    """Fig. 4: N4 fixed-class matched-share & credit round-size controls."""
    p1 = data["p1_sparse"]
    e2a = data["e2_arms"]["independent_bursts"]["policies"]

    fig = plt.figure(figsize=(7.10, 2.82), layout="constrained")
    gs = fig.add_gridspec(1, 3, width_ratios=[1.18, 1.12, 1.35], wspace=0.12)
    ax_a = fig.add_subplot(gs[0, 0])
    ax_b = fig.add_subplot(gs[0, 1], sharey=ax_a)
    ax_c = fig.add_subplot(gs[0, 2])

    labels_ab = [
        "Main FAI (10:10)",
        "Class turns (6:1)",
        "WRR (1,2,2,2)",
        "IWRR (1,2,2,2)",
        "CGOF (2:1, OF)",
        "Stage 2 CGOF (2:1, RR)",
    ]
    keys_ab = [k for _, k in v10.SHARE_ROWS]
    _setup_dot_axis(ax_a, labels_ab, "(a) Overload Bernoulli\n(MODEL_ONLY, Lower better)", "Clock cycles")
    ax_a.set_title("(a) Overload Bernoulli\n(MODEL_ONLY, Lower better)", loc="left", fontweight="bold", fontsize=7.5, pad=6)
    ax_a.set(xlim=(0, 17.8), xticks=(0, 4, 8, 12, 16), ylim=(len(labels_ab) - 0.45, -0.58))

    _setup_dot_axis(ax_b, labels_ab, "(b) N4 8-req Bursts (E2a;\nStg. 2 RR confirmed RTL)", "Clock cycles")
    ax_b.set_title("(b) N4 8-req Bursts (E2a;\nStg. 2 RR confirmed RTL)", loc="left", fontweight="bold", fontsize=7.5, pad=6)
    ax_b.set(xlim=(0, 25.5), xticks=(0, 5, 10, 15, 20, 25), ylim=(len(labels_ab) - 0.45, -0.58))
    ax_b.tick_params(axis="y", labelleft=False)

    for axis in (ax_a, ax_b):
        for i in range(len(labels_ab) - 1):
            axis.axhline(i + 0.5, color="#EEF1F3", linewidth=0.6, zorder=1)

    sides_a = {
        "Main_10_10": ("left", "right"), "Class_6_1": ("right", "right"),
        "WRR_1_2_2_2": ("left", "right"), "IWRR_1_2_2_2": ("left", "right"),
        "CGOF_1_2_2_2_OF": ("right", "right"), "CGOF_1_2_2_2_RR": ("right", "right"),
    }
    sides_b = {
        "Main_10_10": ("left", "right"), "Class_6_1": ("right", "left"),
        "WRR_1_2_2_2": ("right", "right"), "IWRR_1_2_2_2": ("right", "right"),
        "CGOF_1_2_2_2_OF": ("right", "right"), "CGOF_1_2_2_2_RR": ("right", "right"),
    }
    for pos, key in enumerate(keys_ab):
        p99_a, gap_a = p1[key]
        ax_a.scatter(p99_a, pos - 0.14, s=22, c=CGOF2_OF_COLOR, marker="o", zorder=3)
        ax_a.scatter(gap_a, pos + 0.14, s=20, c=STAGE2_RR_COLOR, marker="D", zorder=3)
        _annotate_pair(ax_a, p99_a, pos - 0.14, sides_a[key][0], CGOF2_OF_COLOR)
        _annotate_pair(ax_a, gap_a, pos + 0.14, sides_a[key][1], STAGE2_RR_COLOR)

        p99_b = e2a[key]["sparse_p99"]["mean"]
        gap_b = e2a[key]["heavy_max_wall_gap"]["mean"]
        ax_b.scatter(p99_b, pos - 0.14, s=22, c=CGOF2_OF_COLOR, marker="o", zorder=3)
        ax_b.scatter(gap_b, pos + 0.14, s=20, c=STAGE2_RR_COLOR, marker="D", zorder=3)
        _annotate_pair(ax_b, p99_b, pos - 0.14, sides_b[key][0], CGOF2_OF_COLOR)
        _annotate_pair(ax_b, gap_b, pos + 0.14, sides_b[key][1], STAGE2_RR_COLOR)

    labels_c = [label for label, _ in v10.ROUND_ROWS]
    _setup_dot_axis(ax_c, labels_c, "(c) Round-Size Scaling\n(p1-sparse, MODEL_ONLY)", "Clock cycles")
    ax_c.set_title("(c) Round-Size Scaling\n(p1-sparse, MODEL_ONLY)", loc="left", fontweight="bold", fontsize=7.5, pad=6)
    ax_c.tick_params(axis="y", length=0, pad=3)
    ax_c.set(xlim=(0, 15.8), xticks=(0, 5, 10, 15), ylim=(len(labels_c) - 0.45, -0.58))
    for i in range(len(labels_c) - 1):
        ax_c.axhline(i + 0.5, color="#EEF1F3", linewidth=0.6, zorder=1)

    sides_c = {"CGOF_1_2_2_2_OF": ("right", "right"), "CGOF_2_4_4_4_OF": ("right", "left"), "CGOF_5_10_10_10_OF": ("left", "left")}
    for pos, (_, key) in enumerate(v10.ROUND_ROWS):
        p99_c, gap_c = p1[key]
        ax_c.scatter(p99_c, pos - 0.14, s=22, c=CGOF2_OF_COLOR, marker="o", zorder=3)
        ax_c.scatter(gap_c, pos + 0.14, s=20, c=STAGE2_RR_COLOR, marker="D", zorder=3)
        _annotate_pair(ax_c, p99_c, pos - 0.14, sides_c[key][0], CGOF2_OF_COLOR)
        _annotate_pair(ax_c, gap_c, pos + 0.14, sides_c[key][1], STAGE2_RR_COLOR)

    handles = [
        ax_a.scatter([], [], s=24, c=CGOF2_OF_COLOR, marker="o", label="Sparse P99 (Lower is better)"),
        ax_a.scatter([], [], s=22, c=STAGE2_RR_COLOR, marker="D", label="Longest Heavy gap (Lower is better)"),
    ]
    fig.legend(handles=handles, loc="outside upper center", frameon=False, ncol=2, columnspacing=1.8, handletextpad=0.35, fontsize=7.5)
    save(fig, "matched-share-v11")


def plot_multihost(data: dict) -> None:
    """Fig. 5: N16 E4b RTL paired difference and synchrony sweep (RTL endpoints vs modeled interior)."""
    fig, (ax_a, ax_b) = plt.subplots(
        1, 2, figsize=(7.15, 2.65), layout="constrained",
        gridspec_kw={"width_ratios": [0.95, 1.30], "wspace": 0.20},
    )

    labels_a = [label for _, _, label in v10.E1A_WORKLOADS]
    _setup_dot_axis(ax_a, labels_a, "(a) E4b N16 Paired P99 Diff\n(<0 favors CGOF 2:1 OF, RTL_SIM)", "CGOF (2:1, OF) - RR10 P99 (cycles)")
    ax_a.set_title("(a) E4b N16 Paired P99 Diff\n(<0 favors CGOF 2:1 OF, RTL_SIM)", loc="left", fontweight="bold", fontsize=7.5, pad=6)
    ax_a.set(xlim=(-16.5, 3.8), xticks=(-15, -10, -5, 0), ylim=(2.48, -1.16))
    ax_a.plot([0, 0], [2.48, -0.54], color="#49535A", linestyle="--", linewidth=0.9, zorder=2)
    for pos, (demand, timing, _) in enumerate(v10.E1A_WORKLOADS):
        deltas = data["e4b_deltas"][(demand, timing)]
        side = "left" if (demand, timing) == ("per-host", "synchronized") else "right"
        _plot_count_row(ax_a, deltas, pos, CGOF2_OF_COLOR, label_side=side, diamond_offset=-0.27, highlight=True)

    handles_a = [
        ax_a.scatter([], [], s=22, c=CGOF2_OF_COLOR, marker="D", label="Mean"),
        ax_a.scatter([], [], s=6, facecolors="white", edgecolors=CGOF2_OF_COLOR, linewidths=0.9, label="1"),
        ax_a.scatter([], [], s=30, facecolors="white", edgecolors=CGOF2_OF_COLOR, linewidths=0.9, label="5"),
        ax_a.scatter([], [], s=60, facecolors="white", edgecolors=CGOF2_OF_COLOR, linewidths=0.9, label="10 pairs"),
    ]
    ax_a.legend(handles=handles_a, loc="upper center", frameon=True, facecolor="white", edgecolor="none",
                framealpha=1.0, borderpad=0.2, ncol=4, columnspacing=0.6, handletextpad=0.2, fontsize=7.0)

    sync_hosts = [1, 4, 8, 15]
    sweep = data["e1b_sweep"]
    map_e1b = [
        ("Main", MAIN_COLOR, "s", "-", 1.4, "Main FAI"),
        ("RR10", RR10_COLOR, "v", "-.", 1.4, "RR10"),
        ("RR1", RR1_COLOR, "D", ":", 1.5, "RR1"),
        ("CGOF (1:1)", CGOF1_OF_COLOR, "p", "--", 1.4, "CGOF (1:1, OF)"),
        ("CGOF (2:1)", CGOF2_OF_COLOR, "o", "-", 1.9, "CGOF (2:1, OF)"),
    ]
    for pol, color, marker, ls, lw, lbl in map_e1b:
        ys = [sweep[str(s)]["policies"][pol]["sparse_p99"]["mean"] for s in sync_hosts]
        ax_b.plot(sync_hosts, ys, color=color, linestyle=ls, linewidth=lw, label=lbl, zorder=4 if pol == "CGOF (2:1)" else 3)
        # Filled markers on s=1,15 RTL_SIM; hollow markers on s=4,8 MODEL_ONLY
        for s_val, y_val in zip(sync_hosts, ys):
            is_rtl = s_val in (1, 15)
            ax_b.plot(s_val, y_val, color=color, marker=marker, markersize=4.8 if pol == "CGOF (2:1)" else 4.3,
                      markerfacecolor=color if is_rtl else "white", markeredgewidth=1.25, zorder=5 if pol == "CGOF (2:1)" else 4)

    floor_ys = [8 * s / 0.90 for s in sync_hosts]
    ax_b.plot(sync_hosts, floor_ys, color=DARK, linestyle="--", linewidth=1.0, alpha=0.85, label="8s/0.90 batch scale", zorder=2)
    ax_b.axvspan(3.0, 9.0, color="#F2F5F8", zorder=0)
    ax_b.text(24.1, 12.0, "Hollow = MODEL_ONLY\nFilled = RTL_SIM", ha="right", va="bottom", fontsize=6.0, color=MUTED,
              bbox=dict(boxstyle="round,pad=0.22", fc="white", ec="#D5DCE0", lw=0.6))
    ax_b.annotate("s=1 RTL", xy=(1.0, 21.0), xytext=(2.8, 12.0), ha="left", va="center", fontsize=6.1, color=DARK, fontweight="bold",
                  arrowprops=dict(arrowstyle="->", color=DARK, lw=0.75))
    ax_b.text(15.0, 6.0, "s=15 RTL", ha="center", va="bottom", fontsize=6.2, color=DARK, fontweight="bold")

    ax_b.set_title("(b) N16 Burst Synchrony Sweep\n(Sparse P99, Lower is better)", loc="left", fontweight="bold", fontsize=7.5, pad=6)
    ax_b.set(xlim=(0.2, 24.5), xticks=sync_hosts, ylim=(0, 310), yticks=(0, 50, 100, 150, 200, 250),
             xlabel="Synchronized Sparse hosts (8 reqs/host)", ylabel="Sparse P99 (cycles)")
    ax_b.grid(alpha=0.24, linewidth=0.6)
    ax_b.set_axisbelow(True)
    ax_b.legend(loc="upper left", frameon=False, fontsize=6.0, handlelength=1.4, labelspacing=0.18, borderaxespad=0.35)

    end_15 = {pol: sweep["15"]["policies"][pol]["sparse_p99"]["mean"] for pol, *_ in map_e1b}
    ax_b.text(15.45, end_15["Main"], f"Main: {end_15['Main']:.2f}", ha="left", va="center", fontsize=6.1, color=MAIN_COLOR)
    for y_pt, y_lbl, txt, col, bold in (
        (end_15["RR1"], 192.0, f"RR1: {end_15['RR1']:.2f} / OF(1:1): {end_15['CGOF (1:1)']:.2f}", RR1_COLOR, False),
        (end_15["RR10"], 162.0, f"RR10: {end_15['RR10']:.2f}", RR10_COLOR, False),
        (end_15["CGOF (2:1)"], 132.0, f"OF(2:1): {end_15['CGOF (2:1)']:.2f}", CGOF2_OF_COLOR, True),
        (floor_ys[-1], 100.0, f"8s/0.90: {floor_ys[-1]:.2f}", DARK, False),
    ):
        ax_b.plot([15.1, 15.65], [y_pt, y_lbl], color=col, lw=0.7, alpha=0.85)
        ax_b.text(15.72, y_lbl, txt, ha="left", va="center", fontsize=6.0, color=col, fontweight="bold" if bold else "normal")

    save(fig, "multihost-v11")


def plot_hardware_pareto(data: dict) -> None:
    """Fig. 6: SAED32 area and setup slack scaling highlighting Stage 2 pruning and slack recovery."""
    hw = data["hw"]
    ns = [4, 8, 16]
    fig, (ax_a, ax_b) = plt.subplots(1, 2, figsize=(7.15, 2.78), layout="constrained", gridspec_kw={"wspace": 0.16})

    series_specs = [
        ("Main", "Main FAI", MAIN_COLOR, "s", "-", 1.35, 4.0, True, 3),
        ("CGOF (2:1, OF)", "CGOF (2:1, OF)", CGOF2_OF_COLOR, "o", "-", 1.75, 4.6, True, 5),
        ("CGOF (2:1, RR) Stg. 1", "Stage 1 CGOF (2:1, RR)", "#8C9AA6", "o", "--", 1.3, 4.5, False, 4),
        ("CGOF (2:1, RR) Stg. 2", "Stage 2 CGOF (2:1, RR)", STAGE2_RR_COLOR, "^", "-", 2.0, 5.0, True, 6),
        ("CGOF (1:1, OF)", "CGOF (1:1, OF)", CGOF1_OF_COLOR, "p", "-.", 1.25, 4.4, False, 4),
        ("FCFS", "FCFS", "#7B8A94", "P", ":", 1.25, 4.2, True, 3),
        ("RR10", "RR10", RR10_COLOR, "v", "-.", 1.35, 4.3, True, 4),
        ("RR1 (E3a)", "RR1 (E3a)", RR1_COLOR, "D", ":", 1.55, 4.1, True, 5),
    ]
    legend_handles = []
    for key, label, color, marker, ls, lw, ms, filled, z in series_specs:
        ys_area = [hw[key]["area"][n] / 1000.0 for n in ns]
        ys_slack = [hw[key]["setup"][n] for n in ns]
        ax_a.plot(ns, ys_area, color=color, marker=marker, linestyle=ls, linewidth=lw, markersize=ms,
                  markerfacecolor=color if filled else "white", zorder=z)
        ln, = ax_b.plot(ns, ys_slack, color=color, marker=marker, linestyle=ls, linewidth=lw, markersize=ms,
                        markerfacecolor=color if filled else "white", zorder=z, label=label)
        legend_handles.append(ln)

    ax_a.set_title("(a) Pre-layout cell area (SAED32, Lower better)", loc="left", fontweight="bold", fontsize=7.3, pad=6)
    ax_a.set(xlim=(2.8, 27.8), xticks=ns, xticklabels=("N4", "N8", "N16"), ylim=(40, 515), yticks=(100, 200, 300, 400),
             ylabel="Total cell area (k AU)", xlabel="Request sources (N)")
    ax_a.grid(alpha=0.22, linewidth=0.6)
    ax_a.set_axisbelow(True)

    of2_16 = hw["CGOF (2:1, OF)"]["area"][16] / 1000.0
    s2_16 = hw["CGOF (2:1, RR) Stg. 2"]["area"][16] / 1000.0
    rr1_16 = hw["RR1 (E3a)"]["area"][16] / 1000.0
    ax_a.text(17.15, 468.0, f"Main 437.62 / OF(2:1) {of2_16:.2f}\nStage 1 {hw['CGOF (2:1, RR) Stg. 1']['area'][16]/1000.0:.2f} k AU",
              ha="left", va="center", fontsize=6.0, color=MAIN_COLOR, linespacing=1.18)
    ax_a.plot([16.20, 16.82], [of2_16, of2_16], color=STAGE2_RR_COLOR, lw=0.75, alpha=0.8)
    ax_a.plot([16.20, 16.82], [s2_16, s2_16], color=STAGE2_RR_COLOR, lw=0.75, alpha=0.8)
    ax_a.annotate("", xy=(16.75, s2_16 + 2), xytext=(16.75, of2_16 - 2), arrowprops=dict(arrowstyle="->", color=STAGE2_RR_COLOR, lw=1.2))
    ax_a.text(17.15, 386.0, f"-23.0% area vs. OF\n(-8,224 dead FFs)\nStg. 2: {s2_16:.2f} k AU",
              ha="left", va="center", fontsize=6.1, color=STAGE2_RR_COLOR, fontweight="bold", linespacing=1.15)
    ax_a.text(17.15, 295.0, f"RR1 {rr1_16:.2f} k AU\n(Stg. 2 +6.24% vs. RR1)",
              ha="left", va="center", fontsize=6.0, color=RR1_COLOR, fontweight="bold", linespacing=1.15)

    ax_b.set_title("(b) Setup slack at 25 ns (Higher better)", loc="left", fontweight="bold", fontsize=7.3, pad=6)
    ax_b.set(xlim=(2.8, 27.8), xticks=ns, xticklabels=("N4", "N8", "N16"), ylim=(0, 22.8), yticks=(0, 5, 10, 15, 20),
             ylabel="Worst setup slack (ns)", xlabel="Request sources (N)")
    ax_b.grid(alpha=0.22, linewidth=0.6)
    ax_b.set_axisbelow(True)

    rr1_wns = hw["RR1 (E3a)"]["setup"][16]
    s2_wns = hw["CGOF (2:1, RR) Stg. 2"]["setup"][16]
    of2_wns = hw["CGOF (2:1, OF)"]["setup"][16]
    ax_b.text(17.15, rr1_wns + 0.55, f"RR1 {rr1_wns:.3f} ns", ha="left", va="center", fontsize=6.0, color=RR1_COLOR, fontweight="bold")
    ax_b.text(17.15, rr1_wns - 0.65, f"RR10 {hw['RR10']['setup'][16]:.3f} ns", ha="left", va="center", fontsize=6.0, color=RR10_COLOR, fontweight="bold")
    ax_b.text(17.15, s2_wns + 0.4, f"Stage 2: {s2_wns:.3f} ns", ha="left", va="center", fontsize=6.1, color=STAGE2_RR_COLOR, fontweight="bold")
    ax_b.plot([16.20, 16.82], [of2_wns, of2_wns], color=STAGE2_RR_COLOR, lw=0.75, alpha=0.8)
    ax_b.plot([16.20, 16.82], [s2_wns, s2_wns], color=STAGE2_RR_COLOR, lw=0.75, alpha=0.8)
    ax_b.annotate("", xy=(16.75, s2_wns - 0.15), xytext=(16.75, of2_wns + 0.15), arrowprops=dict(arrowstyle="->", color=STAGE2_RR_COLOR, lw=1.2))
    ax_b.text(17.15, 7.2, f"+{s2_wns - of2_wns:.3f} ns recovery\n({of2_wns:.3f} -> {s2_wns:.3f} ns)",
              ha="left", va="center", fontsize=6.1, color=STAGE2_RR_COLOR, fontweight="bold", linespacing=1.15)
    ax_b.text(17.15, 2.2, f"OF(2:1) {of2_wns:.3f} / Main {hw['Main']['setup'][16]:.3f}", ha="left", va="center", fontsize=5.8, color=MAIN_COLOR)

    fig.legend(handles=legend_handles, loc="outside upper center", frameon=False, ncol=4, columnspacing=1.0, handletextpad=0.35, fontsize=6.8)
    save(fig, "hardware-pareto-v11")


def plot_multiheavy_scaling(data: dict) -> None:
    """Fig. 7: B1 Multi-Heavy Scaling RTL_SIM (20 seeds, N=16, H in {1,2,4,8})."""
    by_id = data["v11_rtl_by_id"]
    hs = [1, 2, 4, 8]
    cids = [f"B1_H{h}" for h in hs]

    fig, (ax_a, ax_b) = plt.subplots(1, 2, figsize=(7.15, 2.48), layout="constrained", gridspec_kw={"wspace": 0.16})

    pols = ("RR1", "CGOF (2:1, OF)", "CGOF (2:1, RR)", "RR10", "Main")
    legend_handles = []
    for pol in pols:
        st = dict(POLICY_STYLES[pol])
        ys_mean = [by_id[(c, pol)]["fct_mean"] for c in cids]
        ys_p99 = [by_id[(c, pol)]["fct_p99"] for c in cids]
        ys_sp = [by_id[(c, pol)]["sp_p99"] for c in cids]

        ln, = ax_a.plot(hs, ys_mean, **st)
        ax_a.plot(hs, ys_p99, color=st["color"], linestyle=":", linewidth=0.62, alpha=0.20, zorder=1)
        ax_b.plot(hs, ys_sp, **{k: v for k, v in st.items() if k != "label"})
        legend_handles.append(ln)

    # Idealized burst fragmentation reference curves
    ref_rr1 = [8.0 * (h + 1) for h in hs]
    ref_cgof = [4.0 * (h + 2) for h in hs]
    ln_t1, = ax_a.plot(hs, ref_rr1, color="#5A6570", linestyle=(0, (5, 2)), linewidth=0.90, alpha=0.72, zorder=2, label="Theory 8(H+1)")
    ln_t2, = ax_a.plot(hs, ref_cgof, color="#1F618D", linestyle=(0, (3, 1.5, 1, 1.5)), linewidth=0.90, alpha=0.72, zorder=2, label="Theory 4(H+2)")
    legend_handles.extend([ln_t1, ln_t2])

    rr1_h8 = by_id[("B1_H8", "RR1")]["fct_mean"]
    rr10_h8 = by_id[("B1_H8", "RR10")]["fct_mean"]
    of_h8 = by_id[("B1_H8", "CGOF (2:1, OF)")]["fct_mean"]
    st2_h8 = by_id[("B1_H8", "CGOF (2:1, RR)")]["fct_mean"]
    main_h8 = by_id[("B1_H8", "Main")]["fct_mean"]
    ax_a.text(
        3.85, 92.5,
        f"H=8 vs. RR1:\n-47.4% (1.90x)\n72.56 \u2192 {of_h8:.2f}\nStg.2: {st2_h8:.2f} (1.88x)",
        ha="center", va="center", fontsize=5.8, color=CGOF2_OF_COLOR, fontweight="bold",
        bbox=dict(boxstyle="round,pad=0.22", fc="white", ec=CGOF2_OF_COLOR, lw=0.65, alpha=0.96), zorder=8,
    )
    ax_a.plot([8.08, 8.34], [rr1_h8, 74.5], color=RR1_COLOR, lw=0.7, alpha=0.85)
    ax_a.text(8.40, 74.5, f"RR1: {rr1_h8:.2f}", ha="left", va="center", fontsize=6.0, color=RR1_COLOR, fontweight="bold")
    ax_a.plot([8.08, 8.34], [rr10_h8, 51.5], color=RR10_COLOR, lw=0.7, alpha=0.85)
    ax_a.text(8.40, 51.5, f"RR10: {rr10_h8:.2f}", ha="left", va="center", fontsize=6.0, color=RR10_COLOR)
    ax_a.plot([8.08, 8.34], [of_h8, 36.5], color=CGOF2_OF_COLOR, lw=0.7, alpha=0.85)
    ax_a.text(8.40, 36.5, f"CGOF OF: {of_h8:.2f}\nStg.2: {st2_h8:.2f}", ha="left", va="center", fontsize=5.9, color=CGOF2_OF_COLOR, fontweight="bold", linespacing=1.12)
    ax_a.plot([8.08, 8.34], [main_h8, 15.0], color=MAIN_COLOR, lw=0.7, alpha=0.85)
    ax_a.text(8.40, 15.0, f"Main: {main_h8:.2f}", ha="left", va="center", fontsize=6.0, color=MAIN_COLOR)

    ax_a.set_title("(a) Burst FCT Mean (solid) & P99 (faint dot)", loc="left", fontweight="bold", fontsize=7.4, pad=5)
    ax_a.set(xlim=(0.5, 13.6), xticks=hs, ylim=(0, 112), xlabel="Saturated Heavy hosts (H of 16)", ylabel="8-req Burst FCT (cycles)")
    ax_a.grid(alpha=0.22, linewidth=0.6)
    ax_a.set_axisbelow(True)

    # Panel (b): Pooled Sparse P99 + Heavy Gap callouts at H=8
    gap_y_map = [
        ("RR10", 99.5, f"RR10: 99.55 (Gap {by_id[('B1_H8', 'RR10')]['hv_gap_max']:.1f})", RR10_COLOR),
        ("RR1", 79.3, f"RR1: 79.30 (Gap {by_id[('B1_H8', 'RR1')]['hv_gap_max']:.2f})", RR1_COLOR),
        ("CGOF (2:1, OF)", 51.0, f"CGOF OF: 44.05 (Gap {by_id[('B1_H8', 'CGOF (2:1, OF)')]['hv_gap_max']:.2f})", CGOF2_OF_COLOR),
        ("CGOF (2:1, RR)", 38.0, f"Stg.2 RR: 44.55 (Gap {by_id[('B1_H8', 'CGOF (2:1, RR)')]['hv_gap_max']:.2f})", STAGE2_RR_COLOR),
        ("Main", 24.5, f"Main: 26.30 (Gap {by_id[('B1_H8', 'Main')]['hv_gap_max']:.2f})", MAIN_COLOR),
    ]
    for pol, y_lbl, txt, col in gap_y_map:
        y_pt = by_id[("B1_H8", pol)]["sp_p99"]
        ax_b.plot([8.08, 8.35], [y_pt, y_lbl], color=col, lw=0.7, alpha=0.85)
        ax_b.text(8.40, y_lbl, txt, ha="left", va="center", fontsize=5.9, color=col, fontweight="bold" if pol in ("CGOF (2:1, OF)", "RR1") else "normal")

    ax_b.set_title("(b) Pooled Sparse P99 & H=8 Heavy Gap", loc="left", fontweight="bold", fontsize=7.4, pad=5)
    ax_b.set(xlim=(0.5, 13.0), xticks=hs, ylim=(0, 112), xlabel="Saturated Heavy hosts (H of 16)", ylabel="Pooled Sparse P99 (cycles)")
    ax_b.grid(alpha=0.22, linewidth=0.6)
    ax_b.set_axisbelow(True)

    fig.legend(handles=legend_handles, loc="outside upper center", frameon=False, ncol=4, columnspacing=1.0, handletextpad=0.35, fontsize=6.8)
    save(fig, "multiheavy-scaling-v11")


def plot_closedloop_apps(data: dict) -> None:
    """Fig. 8: B2 Closed-Loop Sparse Applications RTL_SIM across all 5 scenarios (20 seeds, N=16)."""
    by_id = data["v11_rtl_by_id"]
    scenarios = [
        ("B2_H1_T40", "H=1\nT=40"),
        ("B2_H4_T60", "H=4\nT=60"),
        ("B2_H8_T80", "H=8\nT=80"),
        ("B2_H4_T300", "H=4\nT=300"),
        ("B2_H8_T300", "H=8\nT=300"),
    ]
    pols = ("Main", "RR10", "RR1", "CGOF (2:1, OF)", "CGOF (2:1, RR)")
    fig, (ax_a, ax_b) = plt.subplots(1, 2, figsize=(7.15, 2.55), layout="constrained", gridspec_kw={"wspace": 0.17})

    x_base = list(range(len(scenarios)))
    width = 0.15
    offsets = [(i - 2) * width for i in range(len(pols))]
    legend_handles = []

    for i, pol in enumerate(pols):
        col = POLICY_STYLES[pol]["color"]
        lbl = POLICY_STYLES[pol]["label"]
        hatch = "///" if pol == "CGOF (2:1, RR)" else None
        edge = DARK if pol == "CGOF (2:1, RR)" else "white"

        xs = [x + offsets[i] for x in x_base]
        batches = [by_id[(cid, pol)]["sp_bursts"] for cid, _ in scenarios]
        batches_err = [
            [max(0.0, by_id[(cid, pol)]["sp_bursts"] - by_id[(cid, pol)]["sp_bursts_ci95_low"]) for cid, _ in scenarios],
            [max(0.0, by_id[(cid, pol)]["sp_bursts_ci95_high"] - by_id[(cid, pol)]["sp_bursts"]) for cid, _ in scenarios],
        ]
        ws_vals = [by_id[(cid, pol)]["ws"] for cid, _ in scenarios]
        ws_err = [
            [max(0.0, by_id[(cid, pol)]["ws"] - by_id[(cid, pol)]["ws_ci95_low"]) for cid, _ in scenarios],
            [max(0.0, by_id[(cid, pol)]["ws_ci95_high"] - by_id[(cid, pol)]["ws"]) for cid, _ in scenarios],
        ]

        bars = ax_a.bar(xs, batches, width=width * 0.90, color=col, edgecolor=edge, linewidth=0.5, hatch=hatch, label=lbl, zorder=3)
        ax_a.errorbar(xs, batches, yerr=batches_err, fmt="none", ecolor=DARK, elinewidth=0.65, capsize=1.3, zorder=4)
        ax_b.bar(xs, ws_vals, width=width * 0.90, color=col, edgecolor=edge, linewidth=0.5, hatch=hatch, zorder=3)
        ax_b.errorbar(xs, ws_vals, yerr=ws_err, fmt="none", ecolor=DARK, elinewidth=0.65, capsize=1.3, zorder=4)
        legend_handles.append(bars)

    # Gains over RR1 callouts (disclose Stg.2 -9.4% on H=1,T=40 cleanly in header)
    for idx, (cid, _) in enumerate(scenarios):
        rr1_b = by_id[(cid, "RR1")]["sp_bursts"]
        of_b = by_id[(cid, "CGOF (2:1, OF)")]["sp_bursts"]
        gain = 100.0 * (of_b - rr1_b) / rr1_b
        y_top = max(by_id[(cid, p)]["sp_bursts_ci95_high"] for p in pols)
        if cid == "B2_H1_T40":
            st2_b = by_id[(cid, "CGOF (2:1, RR)")]["sp_bursts"]
            st2_loss = 100.0 * (st2_b - rr1_b) / rr1_b
            lbl_a = f"OF/RR1: +{gain:.1f}%\n(Stg.2: {st2_loss:.1f}%)"
        else:
            lbl_a = f"OF/RR1:\n+{gain:.1f}%"
        ax_a.text(x_base[idx], y_top + 28.0, lbl_a, ha="center", va="bottom", fontsize=5.7, color=CGOF2_OF_COLOR, fontweight="bold")

        of_w = by_id[(cid, "CGOF (2:1, OF)")]["ws"]
        rr1_w = by_id[(cid, "RR1")]["ws"]
        w_top = max(by_id[(cid, p)]["ws_ci95_high"] for p in pols)
        ax_b.text(x_base[idx], w_top + 0.35, f"+{100.0*(of_w-rr1_w)/rr1_w:.1f}%", ha="center", va="bottom", fontsize=5.7, color=CGOF2_OF_COLOR, fontweight="bold")

    ax_a.set_title("(a) Completed Sparse Batches (Higher better)", loc="left", fontweight="bold", fontsize=7.4, pad=5)
    ax_a.set(xticks=x_base, xticklabels=[lbl for _, lbl in scenarios], ylim=(0, 1790), ylabel="Completed 8-req batches")
    ax_a.tick_params(axis="x", labelsize=6.5)
    ax_a.grid(axis="y", alpha=0.22, linewidth=0.6)
    ax_a.set_axisbelow(True)

    ax_b.set_title("(b) Weighted Speedup (OF vs. RR1 gains)", loc="left", fontweight="bold", fontsize=7.4, pad=5)
    ax_b.set(xticks=x_base, xticklabels=[lbl for _, lbl in scenarios], ylim=(0, 14.5), ylabel="Weighted Speedup")
    ax_b.tick_params(axis="x", labelsize=6.5)
    ax_b.grid(axis="y", alpha=0.22, linewidth=0.6)
    ax_b.set_axisbelow(True)

    fig.legend(handles=legend_handles, loc="outside upper center", frameon=False, ncol=5, columnspacing=0.9, handletextpad=0.35, fontsize=6.8)
    save(fig, "closedloop-apps-v11")


def plot_slo_goodput(data: dict) -> None:
    """Fig. 9: B3 Joint SLO-Constrained Goodput Sweep RTL_SIM (20 seeds, N=16, H=4, ready=0.90)."""
    by_id = data["v11_rtl_by_id"]
    loads = [round(0.05 * i, 2) for i in range(4, 18) if round(0.05 * i, 2) in {0.20, 0.30, 0.40, 0.45, 0.50, 0.55, 0.60, 0.65, 0.70, 0.75, 0.80, 0.85}]
    cids = [f"B3_L{int(round(ld * 100)):03d}" for ld in loads]

    fig, (ax_a, ax_b) = plt.subplots(1, 2, figsize=(7.15, 2.50), layout="constrained", gridspec_kw={"wspace": 0.16})
    pols = ("RR1", "RR10", "Main", "CGOF (2:1, OF)", "CGOF (2:1, RR)")
    legend_handles = []
    for pol in pols:
        st = dict(POLICY_STYLES[pol])
        sp_ys = [by_id[(c, pol)]["sp_p99"] for c in cids]
        fct_ys = [by_id[(c, pol)]["fct_p99"] for c in cids]
        ln, = ax_a.plot(loads, sp_ys, **st)
        ax_b.plot(loads, fct_ys, **{k: v for k, v in st.items() if k != "label"})
        legend_handles.append(ln)

    slo_a = ax_a.axhline(40.0, color="#B3261E", linestyle="--", linewidth=1.2, zorder=2, label="SLO threshold")
    ax_b.axhline(48.0, color="#B3261E", linestyle="--", linewidth=1.2, zorder=2)
    legend_handles.append(slo_a)

    # Place threshold labels cleanly on empty left margin above lines
    ax_a.text(0.19, 41.2, "SLO <= 40 cyc", ha="left", va="bottom", fontsize=6.2, color="#B3261E", fontweight="bold")
    ax_b.text(0.19, 49.3, "SLO <= 48 cyc", ha="left", va="bottom", fontsize=6.2, color="#B3261E", fontweight="bold")

    ax_b.text(
        0.195, 78.0,
        "RR1 limits:\n>=90% to 0.30 (95%)\nmean<=SLO to 0.40 (0% >=0.65)",
        ha="left", va="top", fontsize=5.2, color=RR1_COLOR, fontweight="bold",
        bbox=dict(boxstyle="round,pad=0.18", fc="#F3FAF6", ec=RR1_COLOR, lw=0.65),
    )
    ax_b.text(
        0.195, 7.6,
        "RR10 limits:\n>=90% to 0.45 (95%)\nmean<=SLO to 0.60",
        ha="left", va="bottom", fontsize=5.1, color="#1D70A2", fontweight="bold",
        bbox=dict(boxstyle="round,pad=0.18", fc="#F2F9FD", ec=RR10_COLOR, lw=0.65),
    )
    ax_b.text(0.868, 7.6, "At sweep cap 0.85:\nOF 40.95 (95%) | Stg.2 42.95 (95%)\nMain 46.60 (65%) | RR1/RR10 0%\n>=90% seeds: CGOF >=0.85 vs RR1 0.30",
              ha="right", va="bottom", fontsize=5.1, color=CGOF2_OF_COLOR, fontweight="bold",
              bbox=dict(boxstyle="round,pad=0.18", fc="#F5F9FC", ec=CGOF2_OF_COLOR, lw=0.65))

    ax_a.set_title("(a) Sparse P99 vs. Heavy Load (H=4, ready=0.90)", loc="left", fontweight="bold", fontsize=7.2, pad=5)
    ax_a.set(xlim=(0.18, 0.88), xticks=(0.20, 0.30, 0.40, 0.50, 0.60, 0.70, 0.85), ylim=(15, 72),
             xlabel="Total Heavy offered load", ylabel="Sparse P99 (cycles)")
    ax_a.grid(alpha=0.22, linewidth=0.6)
    ax_a.set_axisbelow(True)

    ax_b.set_title("(b) Burst FCT P99 & SLO Compliance (20 seeds)", loc="left", fontweight="bold", fontsize=7.2, pad=5)
    ax_b.set(xlim=(0.18, 0.88), xticks=(0.20, 0.30, 0.40, 0.50, 0.60, 0.70, 0.85), ylim=(6, 82),
             xlabel="Total Heavy offered load", ylabel="Burst FCT P99 (cycles)")
    ax_b.grid(alpha=0.22, linewidth=0.6)
    ax_b.set_axisbelow(True)

    fig.legend(handles=legend_handles, loc="outside upper center", frameon=False, ncol=3, columnspacing=1.2, handletextpad=0.35, fontsize=6.8)
    save(fig, "slo-goodput-v11")


def make_tex(data: dict) -> str:
    """Emit v11_results.tex strictly from pinned V10 and V11 RTL_SIM records."""
    v10_lines = v10.make_tex(data)
    v10_renamed = (
        v10_lines
        .replace(r"\VTenEtwoTable", r"\VElevenEtwoTable")
        .replace(r"\VTenMultihostTable", r"\VElevenMultihostTable")
        .replace(r"\VTenHardwareTable", r"\VElevenHardwareTable")
    )

    by_id = data["v11_rtl_by_id"]

    # B1 Table
    b1_rows = []
    pol_order = ("Main", "RR10", "RR1", "CGOF (2:1, OF)", "CGOF (2:1, RR)")
    pol_tex = {
        "Main": "Main FAI",
        "RR10": "RR10",
        "RR1": "RR1",
        "CGOF (2:1, OF)": "CGOF (2:1, OF)",
        "CGOF (2:1, RR)": "Stg. 2 CGOF (2:1, RR)",
    }
    for h in (1, 2, 4, 8):
        cid = f"B1_H{h}"
        for idx, pol in enumerate(pol_order):
            r = by_id[(cid, pol)]
            h_lbl = f"$H={h}$" if idx == 0 else ""
            sp = f"{r['fct_speedup_vs_rr1']:.2f}$\\times$" if pol != "RR1" else "1.00$\\times$"
            b1_rows.append(
                f"{h_lbl} & {pol_tex[pol]} & {r['sp_p99']:.2f} & {r['fct_mean']:.2f} [{r['fct_mean_ci95_low']:.2f}, {r['fct_mean_ci95_high']:.2f}] & "
                f"{r['fct_p99']:.2f} & {r['hv_gap_max']:.2f} & {sp} \\\\"
            )
        if h != 8:
            b1_rows.append(r"\midrule")

    # B2 Table
    b2_rows = []
    b2_scenarios = (
        ("B2_H1_T40", "$H=1, T=40$"),
        ("B2_H4_T60", "$H=4, T=60$"),
        ("B2_H8_T80", "$H=8, T=80$"),
        ("B2_H4_T300", "$H=4, T=300$"),
        ("B2_H8_T300", "$H=8, T=300$"),
    )
    for cid, slbl in b2_scenarios:
        for idx, pol in enumerate(pol_order):
            r = by_id[(cid, pol)]
            s_cell = slbl if idx == 0 else ""
            b2_rows.append(
                f"{s_cell} & {pol_tex[pol]} & {r['sp_bursts']:.1f} & {r['ws']:.3f} & "
                f"{r['fct_mean']:.2f} & {r['hv_gap_max']:.2f} \\\\"
            )
        if cid != "B2_H8_T300":
            b2_rows.append(r"\midrule")

    # B3 Table (all 12 sweep points)
    b3_rows = []
    for load in (0.20, 0.30, 0.40, 0.45, 0.50, 0.55, 0.60, 0.65, 0.70, 0.75, 0.80, 0.85):
        cid = f"B3_L{int(round(load * 100)):03d}"
        thr = by_id[(cid, "CGOF (2:1, OF)")]["thr"]
        cells = [f"{load:.2f}", f"{thr:.4f}"]
        for pol in ("RR1", "RR10", "Main", "CGOF (2:1, OF)", "CGOF (2:1, RR)"):
            r = by_id[(cid, pol)]
            pct = int(round(100 * r["slo_pass_rate"]))
            cells.append(f"{r['sp_p99']:.2f} / {r['fct_p99']:.2f} ({pct}\\%)")
        b3_rows.append(" & ".join(cells) + r" \\")

    extra = [
        "",
        "% V11 Stage A 20-seed N=16 RTL_SIM tables",
        r"\newcommand{\VElevenBOneTable}{%",
        r"\begin{tabular}{@{}llccccc@{}}\toprule",
        r"Active $H$ & Policy & Sparse P99 & Burst FCT Mean [95\% CI] & Burst FCT P99 & Heavy Gap & FCT Speedup vs.\ RR1 \\\midrule",
        *b1_rows,
        r"\bottomrule\end{tabular}}",
        "",
        r"\newcommand{\VElevenBTwoTable}{%",
        r"\begin{tabular}{@{}llcccc@{}}\toprule",
        r"Scenario & Policy & Sp.\ Batches & Weighted Speedup & Burst FCT Mean & Heavy Gap \\\midrule",
        *b2_rows,
        r"\bottomrule\end{tabular}}",
        "",
        r"\newcommand{\VElevenBThreeTable}{%",
        r"\begin{tabular}{@{}cc ccccc@{}}\toprule",
        r"Hv.\ Load & Goodput & RR1 & RR10 & Main FAI & CGOF (2:1, OF) & Stg.\ 2 CGOF (2:1, RR) \\\midrule",
        *b3_rows,
        r"\bottomrule\end{tabular}}",
        "",
    ]
    return v10_renamed + "\n".join(extra)


def write_manifest() -> dict:
    """Write v11_figure_manifest.json with generator, 17 pinned inputs, and 19 output hashes."""
    stems = (
        "arch-3panel-v11",
        "request-delay-v11",
        "trained-bursts-v11",
        "matched-share-v11",
        "multihost-v11",
        "hardware-pareto-v11",
        "multiheavy-scaling-v11",
        "closedloop-apps-v11",
        "slo-goodput-v11",
    )
    output_paths = [
        *[OUT / f"{stem}.{ext}" for stem in stems for ext in ("pdf", "png")],
        TEX,
    ]
    outputs = {path.relative_to(ROOT).as_posix(): v10.sha(path) for path in output_paths}
    manifest = {
        "schema": "cxl-v11-figures/1",
        "status": "PASS",
        "generator": {
            "path": "docs/final-report/generate_v11_figures.py",
            "sha256": v10.sha(Path(__file__)),
        },
        "inputs": {**v10.PINS, **V11_PINS},
        "raw_set_sha256": {"trained_rtl_140_files": v10.TRAINED_SET},
        "outputs": outputs,
    }
    MANIFEST.write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8", newline="\n")
    return manifest


def main() -> None:
    """Verify all 17 pinned files, render Figs. 1-9, and write v11_results.tex + manifest."""
    style()
    data = collect()
    plot_arch_3panel()
    plot_request_delay(data)
    plot_trained_bursts(data)
    plot_matched_share(data)
    plot_multihost(data)
    plot_hardware_pareto(data)
    plot_multiheavy_scaling(data)
    plot_closedloop_apps(data)
    plot_slo_goodput(data)
    TEX.parent.mkdir(parents=True, exist_ok=True)
    TEX.write_text(make_tex(data), encoding="utf-8", newline="\n")
    write_manifest()
    print(f"Generated 9 v11 figures (PDF+PNG), {TEX.name}, and {MANIFEST.name}")


if __name__ == "__main__":
    main()
