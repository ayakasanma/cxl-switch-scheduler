"""Generate all V11.1 publication figures (Figs. 1-9, PDF+300-DPI PNG), LaTeX tables, and manifest.

Reuses and verifies all 13 pinned V10 evidence records via generate_v10_figures.collect(),
4 pinned V11 Stage A N=16 Verilator RTL & reference-model records, and 6 pinned V11.1
validation & unified-switch FastX SAED32 records. Never edits V7-V11 artifacts.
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

OUT = HERE / "generated" / "figures" / "v11_1"
TEX = HERE / "generated" / "v11_1_results.tex"
MANIFEST = HERE / "generated" / "v11_1_figure_manifest.json"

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

V11_1_PINS = {
    "artifacts/implementation/v11.1-validation-20261129/rtl-manifest.json":
        "d65aa28978a3c56fc5476ff4b14943c1bf28342a20c02b06359cd38a69335136",
    "artifacts/implementation/v11.1-validation-20261129/b1-ctrl-rtl-summary.json":
        "6eb09a4a1b3ec2885923756dc3e73399d351a7d4f9f88e7c0959a211ae09ceb3",
    "artifacts/implementation/v11.1-validation-20261129/b3-acct-rtl-summary.json":
        "ac0f8017bbb92f91214e26ea80d65a8641eaf0320c55571f8b7672e2dcfa9b12",
    "artifacts/implementation/v11.1-validation-20261129/b3-acct-model.json":
        "65665ddc513d10b743e1e7b48e258c7673b107ffd997e4baae46b0dc289158e0",
    "artifacts/implementation/v11.1-unified-switch-rtl-20261129/manifest.json":
        "9b27c4bc81d41b87b0d334c85cd15722946b0733013ece6030e1d4daee5e2d7c",
    "artifacts/fastx/v11.1-unified-switch-results-20261129.json":
        "ec607e756c162a1e939b78f438af6816e6d3f1415ae63bfaf9466ff761700f6d",
}
UNIFIED_FASTX_PATH = ROOT / "artifacts/fastx/v11.1-unified-switch-results-20261129.json"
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
        metadata={"Creator": "CXL report v11.1", "CreationDate": None, "ModDate": None},
    )
    fig.savefig(OUT / f"{stem}.png", dpi=300)
    plt.close(fig)


def collect() -> dict:
    """Verify all 23 pinned upstream files (13 V10 + 4 V11 + 6 V11.1) and assemble figure data."""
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

    for rel, want in V11_1_PINS.items():
        path = ROOT / rel
        v10.require(path.is_file(), f"missing V11.1 pinned input: {rel}")
        got = v10.sha(path)
        v10.require(got == want, f"V11.1 hash mismatch {rel}: {got} != {want}")

    val_manifest = json.loads((ROOT / "artifacts/implementation/v11.1-validation-20261129/rtl-manifest.json").read_bytes())
    v10.require(
        val_manifest.get("status") == "PASS"
        and val_manifest["summary"]["runs_passed"] == 804
        and val_manifest["summary"]["bit_exact_holdout_matches"] == 804
        and val_manifest["summary"]["trace_exact_matches"] == 18,
        "V11.1 validation manifest check failed",
    )
    b1_ctrl_raw = json.loads((ROOT / "artifacts/implementation/v11.1-validation-20261129/b1-ctrl-rtl-summary.json").read_bytes())
    b3_acct_rtl_raw = json.loads((ROOT / "artifacts/implementation/v11.1-validation-20261129/b3-acct-rtl-summary.json").read_bytes())
    b3_acct_mod_raw = json.loads((ROOT / "artifacts/implementation/v11.1-validation-20261129/b3-acct-model.json").read_bytes())

    v10.require(UNIFIED_FASTX_PATH.is_file(), f"missing FastX unified results: {UNIFIED_FASTX_PATH}")
    unified_fastx = json.loads(UNIFIED_FASTX_PATH.read_bytes())
    v10.require(unified_fastx.get("campaign_status") == "AUDITED", "FastX unified campaign not AUDITED")

    return {
        **v10_data,
        "v11_manifest": rtl_manifest,
        "v11_rtl_by_id": rtl_by_id,
        "v11_model_by_id": model_by_id,
        "v11_traces": {(t["config_id"], t["policy"], t["seed"]): t["events"] for t in rtl_traces_raw["traces"]},
        "b1_ctrl_fits": b1_ctrl_raw["fits"],
        "b1_ctrl_by_id": {(r["config_id"], r["policy"]): r for r in b1_ctrl_raw["summary"]},
        "b3_acct_rtl_by_id": {(r["config_id"], r["policy"]): r for r in b3_acct_rtl_raw["summary"]},
        "b3_acct_mod_by_id": {(r["config_id"], r["policy"]): r for r in b3_acct_mod_raw["summary"]},
        "unified_fastx": unified_fastx,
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
    """Fig. 1: Spacious 2-row 3-panel architecture overview (>=7.0pt internal typography)."""
    fig = plt.figure(figsize=(7.25, 4.30))
    gs = fig.add_gridspec(2, 2, height_ratios=[0.95, 1.15], hspace=0.075, wspace=0.045)
    fig.subplots_adjust(left=0.006, right=0.994, top=0.97, bottom=0.015)

    ax_a = fig.add_subplot(gs[0, :])
    ax_b = fig.add_subplot(gs[1, 0])
    ax_c = fig.add_subplot(gs[1, 1])

    for ax in (ax_a, ax_b, ax_c):
        ax.set(xlim=(0, 1), ylim=(0, 1))
        ax.axis("off")

    for ax, ttl in (
        (ax_a, "(a) Shared Switch Datapath (Common Contract Across All Policies)"),
        (ax_b, "(b) Shared Classifier (Eq. 1)"),
        (ax_c, "(c) Grant Policies (Main FAI vs. CGOF)"),
    ):
        bg = FancyBboxPatch(
            (0.008, 0.025), 0.984, 0.950,
            boxstyle="round,pad=0.0,rounding_size=0.018",
            facecolor="#FAFBFB", edgecolor="#CFD6DC", linewidth=0.95, zorder=0,
        )
        ax.add_patch(bg)
        ax.text(0.022 if ax is ax_a else 0.036, 0.945, ttl, ha="left", va="top", fontsize=8.0, fontweight="bold", color=DARK)

    # Panel (a): Full-width Datapath (generous padding, >=7.1pt fonts)
    _box(ax_a, 0.020, 0.44, 0.148, 0.34, "Hosts 0..N-1\n105b desc.\nvalid / ready", fc="#EEF4F8", ec=CGOF2_OF_COLOR, fs=7.3, bold=True)
    _box(ax_a, 0.020, 0.08, 0.148, 0.26, "Admission\nDeny if full\n16 deep;\nno bypass", fc="#F5F7F8", ec=MUTED, fs=7.0)
    _arrow(ax_a, (0.094, 0.44), (0.094, 0.34), color=MUTED, lw=1.0)

    _box(ax_a, 0.205, 0.42, 0.175, 0.36, "Per-Host FIFOs\n16 deep / host\nOpt. 32b TS bank", fc="#FFFFFF", ec=CGOF2_OF_COLOR, lw=1.15, fs=7.3)
    _arrow(ax_a, (0.164, 0.61), (0.205, 0.61), color=CGOF2_OF_COLOR, lw=1.15)
    _box(ax_a, 0.205, 0.09, 0.175, 0.23, "TS Elab. Gate\nOF: kept | Stg.2/RR: 0 FF", fc="#FFF4ED", ec=STAGE2_RR_COLOR, ls="--", fs=7.0)
    _arrow(ax_a, (0.292, 0.32), (0.292, 0.42), color=STAGE2_RR_COLOR, ls="--", lw=1.0)

    _box(ax_a, 0.425, 0.42, 0.165, 0.36, "Active Arbiter\nMain FAI / RR\n/ CGOF", fc="#EEF6F2", ec=RR1_COLOR, lw=1.15, fs=7.3, bold=True)
    _arrow(ax_a, (0.380, 0.61), (0.425, 0.61), color=DARK, lw=1.15)

    _box(ax_a, 0.635, 0.42, 0.145, 0.36, "Output Hold\nFreeze on stall;\npop only on fire", fc="#FFFFFF", ec=DARK, lw=1.0, fs=7.1)
    _arrow(ax_a, (0.590, 0.61), (0.635, 0.61), color=DARK, lw=1.15)

    _box(ax_a, 0.818, 0.20, 0.158, 0.56, "Shared Egress\nPort\n\n1 fire / cyc\n(valid & ready)", fc="#EEF4F8", ec=CGOF2_OF_COLOR, lw=1.15, fs=7.3, bold=True)
    _arrow(ax_a, (0.780, 0.60), (0.818, 0.60), color=CGOF2_OF_COLOR, lw=1.2)
    _arrow(ax_a, (0.818, 0.27), (0.508, 0.27), color=RR1_COLOR, lw=1.1)
    _arrow(ax_a, (0.508, 0.27), (0.508, 0.42), color=RR1_COLOR, lw=1.1)
    ax_a.text(0.665, 0.225, "fire feedback updates credits / turns", ha="center", va="top", fontsize=7.0, color=RR1_COLOR, fontweight="bold")

    # Panel (b): Shared Classifier
    _box(ax_b, 0.045, 0.68, 0.910, 0.165, "Window Counters (W = 5M cycles)\n23-bit B[h] fires per host, S total fires", fc="#EEF4F8", ec=CGOF2_OF_COLOR, fs=7.1, bold=True)
    _box(ax_b, 0.045, 0.45, 0.910, 0.180, "Window Close Evaluation (Eq. 1)\nUP: 10NB < 3S  |  DOWN: NB > S\n(else KEEP; no change if S = 0)", fc="#FFFFFF", ec=DARK, fs=7.0)
    _arrow(ax_b, (0.50, 0.68), (0.50, 0.63), color=DARK)

    _box(ax_b, 0.045, 0.19, 0.255, 0.195, "High (H)\n2 cred /\nHi turn", fc="#EEF6F2", ec=RR1_COLOR, fs=7.0, bold=True)
    _box(ax_b, 0.365, 0.20, 0.270, 0.175, "Buffer\nBH / BL", fc="#FFF9EA", ec="#997000", fs=7.0)
    _box(ax_b, 0.700, 0.19, 0.255, 0.195, "Low (L)\n1 cred /\nLo turn", fc="#FFF4ED", ec=STAGE2_RR_COLOR, fs=7.0, bold=True)
    _arrow(ax_b, (0.300, 0.325), (0.365, 0.325), color=STAGE2_RR_COLOR, lw=1.0)
    _arrow(ax_b, (0.635, 0.325), (0.700, 0.325), color=STAGE2_RR_COLOR, lw=1.0)
    _arrow(ax_b, (0.700, 0.245), (0.635, 0.245), color=RR1_COLOR, lw=1.0)
    _arrow(ax_b, (0.365, 0.245), (0.300, 0.245), color=RR1_COLOR, lw=1.0)
    _arrow(ax_b, (0.50, 0.45), (0.50, 0.375), color=DARK, lw=1.0)
    ax_b.text(0.50, 0.095, "Heavy / Sparse = offered role; High / Low = classifier state.",
              ha="center", va="center", fontsize=7.0, color="#2D3339", fontweight="bold")

    # Panel (c): Grant Policies
    _box(ax_c, 0.042, 0.63, 0.916, 0.215, "Main FAI (10-Transfer Class Turns)\nAlternates 10-fire High <-> 10-fire Low turns;\nyields if class empty; straddled bursts wait a full Low turn.", fc="#F4F5F6", ec=MAIN_COLOR, fs=7.0)
    _box(ax_c, 0.042, 0.34, 0.916, 0.240, "CGOF (2:1) Per-Host Grant Credits\nLocal arbiter budget (not CXL link flow credits):\nHigh = 2 credits | Low = 1 credit | On fire: -1; refill if 0.", fc="#EEF4F8", ec=CGOF2_OF_COLOR, lw=1.15, fs=7.0, bold=True)
    _box(ax_c, 0.042, 0.065, 0.438, 0.215, "Oldest-First (OF)\nEarliest 32b TS\n(1.249 ns N=16)", fc="#FFFFFF", ec=CGOF2_OF_COLOR, fs=7.0)
    _box(ax_c, 0.520, 0.065, 0.438, 0.215, "Stage 2 Elig. RR\nUnified switch_top;\n0 timestamp FFs", fc="#FFF4ED", ec=STAGE2_RR_COLOR, ls="--", fs=7.0)
    _arrow(ax_c, (0.32, 0.34), (0.26, 0.28), color=CGOF2_OF_COLOR, lw=1.0)
    _arrow(ax_c, (0.68, 0.34), (0.74, 0.28), color=STAGE2_RR_COLOR, lw=1.0, ls="--")

    save(fig, "arch-3panel-v11_1")


def plot_request_delay(data: dict) -> None:
    """Fig. 2: Request generation-to-output delay decomposition (seed 529, RTL_SIM)."""
    stats = data["latency_example"]
    s0 = stats["generation_to_acceptance"]
    s1 = stats["acceptance_to_fire"]
    total = stats["generation_to_fire"]

    fig = plt.figure(figsize=(3.55, 2.22))
    ax = fig.add_axes((0, 0, 1, 1), xlim=(0, 1), ylim=(0, 1))
    ax.axis("off")

    ax.text(0.03, 0.96, "CGOF (2:1, OF) \u2013 8-req bursts \u2013 seed 529 (N4 RTL)", va="top", fontweight="bold", fontsize=7.6, color=DARK)
    ax.text(0.03, 0.87, f"{total['count']:,} Sparse requests; delays in cycles (Lower is better)", va="top", fontsize=7.0, color=DARK)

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
            ha="center", va="bottom", fontsize=6.9, color=DARK, linespacing=1.2)
    save(fig, "request-delay-v11_1")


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
        ax.set(xlim=(0, 30.8 if idx == 0 else 29.0), xticks=(0, 5, 10, 15, 20, 25), ylim=(3.48, -0.72))
        for pos, key in enumerate(keys):
            color = CGOF2_OF_COLOR if key == "CGOF (2:1)" else (RR1_COLOR if key == "RR1" else MAIN_COLOR)
            is_best = (idx == 0 and key == "CGOF (2:1)") or (idx == 1 and key == "RR1")
            _plot_count_row(ax, [row[idx] for row in groups[key]], pos, color, highlight=is_best)

    axes[0].annotate(
        "Best Sparse P99\n12.35 cycles",
        xy=(18.2, 2.71), xytext=(30.3, 2.86), ha="right", va="center",
        fontsize=6.8, color=CGOF2_OF_COLOR, fontweight="bold",
        arrowprops=dict(arrowstyle="->", color=CGOF2_OF_COLOR, lw=0.85, shrinkA=3, shrinkB=2),
    )
    axes[1].annotate(
        "Shortest Heavy Gap\n3.05 cycles",
        xy=(7.6, 1.71), xytext=(12.2, 1.84), ha="left", va="center",
        fontsize=6.8, color=RR1_COLOR, fontweight="bold",
        arrowprops=dict(arrowstyle="->", color=RR1_COLOR, lw=0.85, shrinkA=3, shrinkB=2),
    )

    handles = [
        axes[0].scatter([], [], s=24, c=DARK, marker="D", label="Mean (20 RTL seeds)"),
        axes[0].scatter([], [], s=6, facecolors="white", edgecolors=DARK, linewidths=0.9, label="1 run"),
        axes[0].scatter([], [], s=30, facecolors="white", edgecolors=DARK, linewidths=0.9, label="5 runs"),
        axes[0].scatter([], [], s=60, facecolors="white", edgecolors=DARK, linewidths=0.9, label="10 runs"),
    ]
    fig.legend(handles=handles, loc="outside upper center", frameon=False, ncol=4, columnspacing=1.5, handletextpad=0.35, fontsize=7.5)
    save(fig, "trained-bursts-v11_1")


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
        dy = 0.19 if key == "Main_10_10" else 0.15
        pad_a = 4.6 if key == "Main_10_10" else 3.8
        p99_a, gap_a = p1[key]
        ax_a.scatter(p99_a, pos - dy, s=22, c=CGOF2_OF_COLOR, marker="o", zorder=3)
        ax_a.scatter(gap_a, pos + dy, s=20, c=STAGE2_RR_COLOR, marker="D", zorder=3)
        _annotate_pair(ax_a, p99_a, pos - dy, sides_a[key][0], CGOF2_OF_COLOR, pad_pts=pad_a)
        _annotate_pair(ax_a, gap_a, pos + dy, sides_a[key][1], STAGE2_RR_COLOR, pad_pts=pad_a)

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
    save(fig, "matched-share-v11_1")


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
    ax_b.text(24.3, 9.0, "Hollow = MODEL_ONLY\nFilled = RTL_SIM", ha="right", va="bottom", fontsize=6.0, color=MUTED,
              bbox=dict(boxstyle="round,pad=0.22", fc="white", ec="#D5DCE0", lw=0.6))
    ax_b.annotate("s=1 RTL", xy=(1.0, 21.0), xytext=(2.8, 12.0), ha="left", va="center", fontsize=6.1, color=DARK, fontweight="bold",
                  arrowprops=dict(arrowstyle="->", color=DARK, lw=0.75))
    ax_b.text(14.5, 6.0, "s=15 RTL", ha="right", va="bottom", fontsize=6.2, color=DARK, fontweight="bold")

    ax_b.set_title("(b) N16 Burst Synchrony Sweep\n(Sparse P99, Lower is better)", loc="left", fontweight="bold", fontsize=7.5, pad=6)
    ax_b.set(xlim=(0.2, 24.8), xticks=sync_hosts, ylim=(0, 310), yticks=(0, 50, 100, 150, 200, 250),
             xlabel="Synchronized Sparse hosts (8 reqs/host)", ylabel="Sparse P99 (cycles)")
    ax_b.grid(alpha=0.24, linewidth=0.6)
    ax_b.set_axisbelow(True)
    ax_b.legend(loc="upper left", frameon=False, fontsize=6.0, handlelength=1.4, labelspacing=0.18, borderaxespad=0.35)

    end_15 = {pol: sweep["15"]["policies"][pol]["sparse_p99"]["mean"] for pol, *_ in map_e1b}
    ax_b.text(15.50, end_15["Main"], f"Main: {end_15['Main']:.2f}", ha="left", va="center", fontsize=6.1, color=MAIN_COLOR)
    for y_pt, y_lbl, txt, col, bold in (
        (end_15["RR1"], 214.0, f"RR1: {end_15['RR1']:.2f} / OF(1:1): {end_15['CGOF (1:1)']:.2f}", RR1_COLOR, False),
        (end_15["RR10"], 173.0, f"RR10: {end_15['RR10']:.2f}", RR10_COLOR, False),
        (end_15["CGOF (2:1)"], 134.0, f"OF(2:1): {end_15['CGOF (2:1)']:.2f}", CGOF2_OF_COLOR, True),
        (floor_ys[-1], 95.0, f"8s/0.90: {floor_ys[-1]:.2f}", DARK, False),
    ):
        ax_b.plot([15.1, 15.65], [y_pt, y_lbl], color=col, lw=0.7, alpha=0.85)
        ax_b.text(15.72, y_lbl, txt, ha="left", va="center", fontsize=6.0, color=col, fontweight="bold" if bold else "normal")

    save(fig, "multihost-v11_1")


def plot_hardware_pareto(data: dict) -> None:
    """Fig. 6: SAED32 area and setup slack distinguishing Unified switch_top vs. Standalone cgof_unit_top."""
    hw = data["hw"]
    ucases = data["unified_fastx"]["cases"]
    ns = [4, 8, 16]
    fig, (ax_a, ax_b) = plt.subplots(1, 2, figsize=(7.15, 2.86), layout="constrained", gridspec_kw={"wspace": 0.16})

    def u_area(variant: str) -> list[float]:
        return [ucases[f"{variant}-n{n}"]["area"]["total_cell_um2"] / 1000.0 for n in ns]

    def u_slack(variant: str) -> list[float]:
        return [ucases[f"{variant}-n{n}"]["timing"]["setup"]["worst_slack_ns"] for n in ns]

    series_specs = [
        ("Main [unified]", "Main FAI (v10 switch_top)", [hw["Main"]["area"][n] / 1000.0 for n in ns], [hw["Main"]["setup"][n] for n in ns], MAIN_COLOR, "s", "-", 1.35, 4.0, True, 3),
        ("OF (2:1) [standalone]", "CGOF (2:1, OF) [standalone]", [hw["CGOF (2:1, OF)"]["area"][n] / 1000.0 for n in ns], [hw["CGOF (2:1, OF)"]["setup"][n] for n in ns], CGOF2_OF_COLOR, "o", "-", 1.70, 4.5, True, 5),
        ("Stg.1 [standalone]", "Stage 1 (2:1, RR) [standalone]", [hw["CGOF (2:1, RR) Stg. 1"]["area"][n] / 1000.0 for n in ns], [hw["CGOF (2:1, RR) Stg. 1"]["setup"][n] for n in ns], "#8C9AA6", "o", "--", 1.25, 4.3, False, 3),
        ("Stg.2 [standalone]", "Stage 2 [standalone]", [hw["CGOF (2:1, RR) Stg. 2"]["area"][n] / 1000.0 for n in ns], [hw["CGOF (2:1, RR) Stg. 2"]["setup"][n] for n in ns], "#B86B35", "^", ":", 1.30, 4.2, False, 4),
        ("Stg.2 [unified]", "Stage 2 (2:1, RR) [v11.1 switch_top]", u_area("stage2"), u_slack("stage2"), STAGE2_RR_COLOR, "^", "-", 2.05, 5.2, True, 6),
        ("OF (1:1) [standalone]", "CGOF (1:1, OF) [standalone]", [hw["CGOF (1:1, OF)"]["area"][n] / 1000.0 for n in ns], [hw["CGOF (1:1, OF)"]["setup"][n] for n in ns], CGOF1_OF_COLOR, "p", "-.", 1.20, 4.1, False, 3),
        ("FCFS [unified]", "FCFS (v10 switch_top)", [hw["FCFS"]["area"][n] / 1000.0 for n in ns], [hw["FCFS"]["setup"][n] for n in ns], "#7B8A94", "P", ":", 1.20, 4.1, True, 3),
        ("RR10 [unified]", "RR10 (v10 switch_top)", [hw["RR10"]["area"][n] / 1000.0 for n in ns], [hw["RR10"]["setup"][n] for n in ns], RR10_COLOR, "v", "-.", 1.30, 4.2, True, 4),
        ("RR1 [unified]", "RR1 (v11.1 switch_top)", u_area("rr1"), u_slack("rr1"), RR1_COLOR, "D", ":", 1.65, 4.2, True, 5),
    ]
    legend_handles = []
    for _k, label, ys_area, ys_slack, color, marker, ls, lw, ms, filled, z in series_specs:
        ax_a.plot(ns, ys_area, color=color, marker=marker, linestyle=ls, linewidth=lw, markersize=ms,
                  markerfacecolor=color if filled else "white", zorder=z)
        ln, = ax_b.plot(ns, ys_slack, color=color, marker=marker, linestyle=ls, linewidth=lw, markersize=ms,
                        markerfacecolor=color if filled else "white", zorder=z, label=label)
        legend_handles.append(ln)

    ax_a.set_title("(a) Cell area: Unified switch_top vs. Standalone", loc="left", fontweight="bold", fontsize=7.1, pad=6)
    ax_a.set(xlim=(2.8, 29.8), xticks=ns, xticklabels=("N4", "N8", "N16"), ylim=(40, 515), yticks=(100, 200, 300, 400),
             ylabel="Total cell area (k AU)", xlabel="Request sources (N)")
    ax_a.grid(alpha=0.22, linewidth=0.6)
    ax_a.set_axisbelow(True)

    of2_16 = hw["CGOF (2:1, OF)"]["area"][16] / 1000.0
    us2_16 = ucases["stage2-n16"]["area"]["total_cell_um2"] / 1000.0
    urr1_16 = ucases["rr1-n16"]["area"]["total_cell_um2"] / 1000.0
    area_cut_pct = 100.0 * (of2_16 - us2_16) / of2_16
    area_over_rr1 = 100.0 * (us2_16 - urr1_16) / urr1_16
    ax_a.text(17.55, 472.0, f"Main 437.62 / OF(2:1) {of2_16:.2f}\nStg.1 standalone {hw['CGOF (2:1, RR) Stg. 1']['area'][16]/1000.0:.2f} k AU",
              ha="left", va="center", fontsize=6.4, color="#1F2937", linespacing=1.18)
    ax_a.plot([16.25, 16.95], [of2_16, of2_16], color=STAGE2_RR_COLOR, lw=0.8, alpha=0.85)
    ax_a.plot([16.25, 16.95], [us2_16, us2_16], color=STAGE2_RR_COLOR, lw=0.8, alpha=0.85)
    ax_a.annotate("", xy=(16.85, us2_16 + 2), xytext=(16.85, of2_16 - 2), arrowprops=dict(arrowstyle="->", color=STAGE2_RR_COLOR, lw=1.25))
    ax_a.text(17.55, 386.0, f"-{area_cut_pct:.2f}% area vs. OF\n(-8,224 dead FFs)\nUnified Stg.2: {us2_16:.2f} k AU",
              ha="left", va="center", fontsize=6.2, color=STAGE2_RR_COLOR, fontweight="bold", linespacing=1.15)
    ax_a.text(17.55, 290.0, f"Unified RR1: {urr1_16:.2f} k AU\n(Unified Stg.2 +{area_over_rr1:.2f}%)",
              ha="left", va="center", fontsize=6.1, color=RR1_COLOR, fontweight="bold", linespacing=1.15)

    ax_b.set_title("(b) Setup slack at 25 ns (Unified vs. Standalone)", loc="left", fontweight="bold", fontsize=7.1, pad=6)
    ax_b.set(xlim=(2.8, 29.8), xticks=ns, xticklabels=("N4", "N8", "N16"), ylim=(0, 22.8), yticks=(0, 5, 10, 15, 20),
             ylabel="Worst setup slack (ns)", xlabel="Request sources (N)")
    ax_b.grid(alpha=0.22, linewidth=0.6)
    ax_b.set_axisbelow(True)

    rr1_wns = ucases["rr1-n16"]["timing"]["setup"]["worst_slack_ns"]
    us2_wns = ucases["stage2-n16"]["timing"]["setup"]["worst_slack_ns"]
    of2_wns = hw["CGOF (2:1, OF)"]["setup"][16]
    ax_b.text(17.55, rr1_wns + 0.65, f"Unified RR1 {rr1_wns:.3f} ns", ha="left", va="center", fontsize=6.1, color=RR1_COLOR, fontweight="bold")
    ax_b.text(17.55, rr1_wns - 0.70, f"RR10 {hw['RR10']['setup'][16]:.3f} ns", ha="left", va="center", fontsize=6.1, color=RR10_COLOR, fontweight="bold")
    ax_b.text(17.55, us2_wns + 0.45, f"Unified Stg.2: {us2_wns:.3f} ns", ha="left", va="center", fontsize=6.2, color=STAGE2_RR_COLOR, fontweight="bold")
    ax_b.plot([16.25, 16.95], [of2_wns, of2_wns], color=STAGE2_RR_COLOR, lw=0.8, alpha=0.85)
    ax_b.plot([16.25, 16.95], [us2_wns, us2_wns], color=STAGE2_RR_COLOR, lw=0.8, alpha=0.85)
    ax_b.annotate("", xy=(16.85, us2_wns - 0.15), xytext=(16.85, of2_wns + 0.15), arrowprops=dict(arrowstyle="->", color=STAGE2_RR_COLOR, lw=1.25))
    ax_b.text(17.55, 7.2, f"+{us2_wns - of2_wns:.3f} ns recovery\n({of2_wns:.3f} -> {us2_wns:.3f} ns)",
              ha="left", va="center", fontsize=6.1, color=STAGE2_RR_COLOR, fontweight="bold", linespacing=1.15)
    ax_b.text(17.55, 2.2, f"OF(2:1) {of2_wns:.3f} / Main {hw['Main']['setup'][16]:.3f}", ha="left", va="center", fontsize=6.4, color="#1F2937")

    fig.legend(handles=legend_handles, loc="outside upper center", frameon=False, ncol=3, columnspacing=0.85, handletextpad=0.35, fontsize=6.3)
    save(fig, "hardware-pareto-v11_1")


def plot_multiheavy_scaling(data: dict) -> None:
    """Fig. 7: B1 Multi-Heavy & B1_CTRL Fixed-1-Sparse RTL scaling vs. idealized linear theory."""
    by_id = data["v11_rtl_by_id"]
    b1c_by_id = data["b1_ctrl_by_id"]
    hs = [1, 2, 4, 8]
    cids = [f"B1_H{h}" for h in hs]
    ccids = [f"B1_CTRL_H{h}" for h in hs]

    fig, (ax_a, ax_b) = plt.subplots(1, 2, figsize=(7.15, 2.65), layout="constrained", gridspec_kw={"wspace": 0.16})

    pols = ("RR1", "CGOF (2:1, OF)", "CGOF (2:1, RR)", "RR10", "Main")
    legend_handles = []
    for pol in pols:
        st = dict(POLICY_STYLES[pol])
        st["label"] = f"{st['label']} (B1 RTL)"
        ys_mean = [by_id[(c, pol)]["fct_mean"] for c in cids]
        ys_sp = [by_id[(c, pol)]["sp_p99"] for c in cids]

        ln, = ax_a.plot(hs, ys_mean, **st)
        ax_b.plot(hs, ys_sp, **{k: v for k, v in st.items() if k != "label"})
        legend_handles.append(ln)

    # Mechanism-isolation B1_CTRL RTL (hollow markers, thin dotted-dash lines; distinct from theory & B1)
    ctrl_rr1 = [b1c_by_id[(c, "RR1")]["fct_mean"] for c in ccids]
    ctrl_of = [b1c_by_id[(c, "CGOF (2:1, OF)")]["fct_mean"] for c in ccids]
    ln_c1, = ax_a.plot(hs, ctrl_rr1, color=RR1_COLOR, marker="D", markersize=3.8, mfc="white", mew=1.05,
                       linestyle=":", linewidth=1.15, zorder=4, label="B1_CTRL RTL (RR1 slope 7.48)")
    ln_c2, = ax_a.plot(hs, ctrl_of, color=CGOF2_OF_COLOR, marker="o", markersize=4.0, mfc="white", mew=1.05,
                       linestyle=":", linewidth=1.15, zorder=5, label="B1_CTRL RTL (CGOF slope 3.50)")
    legend_handles.extend([ln_c1, ln_c2])

    # Idealized linear theory curves (crisp short dashes readable in both 90-DPI legend & plot)
    ref_rr1 = [8.0 * (h + 1) for h in hs]
    ref_cgof = [4.0 * (h + 2) for h in hs]
    ln_t1, = ax_a.plot(hs, ref_rr1, color="#7B1FA2", linestyle=(0, (4.0, 2.5)), linewidth=2.0, alpha=0.92, zorder=8,
                       label="Theory 8(H+1) [no markers]")
    ln_t2, = ax_a.plot(hs, ref_cgof, color="#D32F2F", linestyle=(0, (4.0, 2.5)), linewidth=2.0, alpha=0.92, zorder=8,
                       label="Theory 4(H+2) [no markers]")
    legend_handles.extend([ln_t1, ln_t2])

    rr1_h8 = by_id[("B1_H8", "RR1")]["fct_mean"]
    rr10_h8 = by_id[("B1_H8", "RR10")]["fct_mean"]
    of_h8 = by_id[("B1_H8", "CGOF (2:1, OF)")]["fct_mean"]
    st2_h8 = by_id[("B1_H8", "CGOF (2:1, RR)")]["fct_mean"]
    main_h8 = by_id[("B1_H8", "Main")]["fct_mean"]
    ax_a.annotate("Theory 8(H+1)", xy=(4.5, 44.0), xytext=(3.8, 63.0), ha="center", va="bottom",
                  fontsize=6.3, color="#6A1B9A", fontweight="bold",
                  arrowprops=dict(arrowstyle="->", color="#7B1FA2", lw=0.75, shrinkA=2, shrinkB=2), zorder=8)
    ax_a.annotate("Theory 4(H+2)", xy=(7.0, 36.0), xytext=(6.4, 21.5), ha="center", va="center",
                  fontsize=6.3, color="#B71C1C", fontweight="bold",
                  arrowprops=dict(arrowstyle="->", color="#D32F2F", lw=0.75, shrinkA=2, shrinkB=2), zorder=8)
    ax_a.text(
        4.5, 97.0,
        f"Slopes vs. RR1:\nB1 H=8: -47.4% (1.90x)\nctrl: 7.48\u21923.50 (-53.2%)",
        ha="center", va="center", fontsize=6.0, color=CGOF2_OF_COLOR, fontweight="bold",
        bbox=dict(boxstyle="round,pad=0.24", fc="white", ec=CGOF2_OF_COLOR, lw=0.65, alpha=0.96), zorder=8,
    )
    ax_a.plot([8.12, 8.58], [rr1_h8, 78.0], color=RR1_COLOR, lw=0.75, alpha=0.85)
    ax_a.text(8.65, 78.0, f"RR1 B1: {rr1_h8:.2f}\n(ctrl: {ctrl_rr1[-1]:.2f} / th: 72.0)", ha="left", va="center", fontsize=6.2, color=RR1_COLOR, fontweight="bold")
    ax_a.plot([8.12, 8.58], [rr10_h8, 54.0], color="#1565A6", lw=0.75, alpha=0.85)
    ax_a.text(8.65, 54.0, f"RR10 B1: {rr10_h8:.2f}", ha="left", va="center", fontsize=6.2, color="#1565A6")
    ax_a.plot([8.12, 8.58], [of_h8, 36.0], color=CGOF2_OF_COLOR, lw=0.75, alpha=0.85)
    ax_a.text(8.65, 36.0, f"OF: {of_h8:.2f} / Stg.2: {st2_h8:.2f}\n(ctrl: {ctrl_of[-1]:.2f} / th: 40.0)", ha="left", va="center", fontsize=6.1, color=CGOF2_OF_COLOR, fontweight="bold", linespacing=1.12)
    ax_a.plot([8.12, 8.58], [main_h8, 15.0], color="#374151", lw=0.75, alpha=0.85)
    ax_a.text(8.65, 15.0, f"Main B1: {main_h8:.2f}", ha="left", va="center", fontsize=6.2, color="#374151")

    ax_a.set_title("(a) Burst FCT Mean: RTL vs. Idealized Linear Theory", loc="left", fontweight="bold", fontsize=7.2, pad=5)
    ax_a.set(xlim=(0.5, 15.2), xticks=hs, ylim=(0, 114), xlabel="Saturated Heavy hosts (H of 16)", ylabel="8-req Burst FCT (cycles)")
    ax_a.grid(alpha=0.22, linewidth=0.6)
    ax_a.set_axisbelow(True)

    # Panel (b): Pooled Sparse P99 + Heavy Gap callouts at H=8
    gap_y_map = [
        ("RR10", 99.5, f"RR10: 99.55 (Gap {by_id[('B1_H8', 'RR10')]['hv_gap_max']:.1f})", RR10_COLOR),
        ("RR1", 79.3, f"RR1: 79.30 (Gap {by_id[('B1_H8', 'RR1')]['hv_gap_max']:.2f})", RR1_COLOR),
        ("CGOF (2:1, OF)", 54.5, f"CGOF OF: 44.05 (Gap {by_id[('B1_H8', 'CGOF (2:1, OF)')]['hv_gap_max']:.2f})", CGOF2_OF_COLOR),
        ("CGOF (2:1, RR)", 35.0, f"Stg.2 RR: 44.55 (Gap {by_id[('B1_H8', 'CGOF (2:1, RR)')]['hv_gap_max']:.2f})", STAGE2_RR_COLOR),
        ("Main", 21.5, f"Main: 26.30 (Gap {by_id[('B1_H8', 'Main')]['hv_gap_max']:.2f})", MAIN_COLOR),
    ]
    for pol, y_lbl, txt, col in gap_y_map:
        y_pt = by_id[("B1_H8", pol)]["sp_p99"]
        ax_b.plot([8.08, 8.44], [y_pt, y_lbl], color=col, lw=0.75, alpha=0.85)
        ax_b.text(8.50, y_lbl, txt, ha="left", va="center", fontsize=6.3, color=col, fontweight="bold" if pol in ("CGOF (2:1, OF)", "RR1") else "normal")

    ax_b.set_title("(b) B1 Pooled Sparse P99 & H=8 Heavy Gap", loc="left", fontweight="bold", fontsize=7.2, pad=5)
    ax_b.set(xlim=(0.5, 14.3), xticks=hs, ylim=(0, 114), xlabel="Saturated Heavy hosts (H of 16)", ylabel="Pooled Sparse P99 (cycles)")
    ax_b.grid(alpha=0.22, linewidth=0.6)
    ax_b.set_axisbelow(True)

    fig.legend(handles=legend_handles, loc="outside upper center", frameon=False, ncol=3, columnspacing=0.9, handlelength=3.4, handletextpad=0.35, fontsize=6.4)
    save(fig, "multiheavy-scaling-v11_1")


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
        ax_a.errorbar(xs, batches, yerr=batches_err, fmt="none", ecolor="#000000", elinewidth=1.45, capsize=3.0, capthick=1.15, zorder=6)
        ax_b.bar(xs, ws_vals, width=width * 0.90, color=col, edgecolor=edge, linewidth=0.5, hatch=hatch, zorder=3)
        ax_b.errorbar(xs, ws_vals, yerr=ws_err, fmt="none", ecolor="#000000", elinewidth=1.45, capsize=3.0, capthick=1.15, zorder=6)
        legend_handles.append(bars)

    # Gains over RR1 callouts (clean centered placement above bar tops, zero stray marks)
    for idx, (cid, _) in enumerate(scenarios):
        rr1_b = by_id[(cid, "RR1")]["sp_bursts"]
        of_b = by_id[(cid, "CGOF (2:1, OF)")]["sp_bursts"]
        gain = 100.0 * (of_b - rr1_b) / rr1_b
        y_top = max(by_id[(cid, p)]["sp_bursts_ci95_high"] for p in pols)
        if cid == "B2_H1_T40":
            st2_b = by_id[(cid, "CGOF (2:1, RR)")]["sp_bursts"]
            st2_loss = 100.0 * (st2_b - rr1_b) / rr1_b
            lbl_a = f"OF/RR1: +{gain:.1f}%\n(Stg.2: {st2_loss:.1f}%)"
            ax_a.text(x_base[idx] + 0.10, y_top + 45.0, lbl_a, ha="center", va="bottom", fontsize=5.8, color=CGOF2_OF_COLOR, fontweight="bold")
        else:
            lbl_a = f"OF/RR1:\n+{gain:.1f}%"
            ax_a.text(x_base[idx], y_top + 35.0, lbl_a, ha="center", va="bottom", fontsize=5.8, color=CGOF2_OF_COLOR, fontweight="bold")

        of_w = by_id[(cid, "CGOF (2:1, OF)")]["ws"]
        rr1_w = by_id[(cid, "RR1")]["ws"]
        w_top = max(by_id[(cid, p)]["ws_ci95_high"] for p in pols)
        ax_b.text(x_base[idx], w_top + 0.25, f"+{100.0*(of_w-rr1_w)/rr1_w:.1f}%", ha="center", va="bottom", fontsize=5.8, color=CGOF2_OF_COLOR, fontweight="bold")

    ax_a.set_title("(a) Completed Sparse Batches (Higher better)", loc="left", fontweight="bold", fontsize=7.3, pad=5)
    ax_a.set(xticks=x_base, xticklabels=[lbl for _, lbl in scenarios], ylim=(0, 1980), ylabel="Completed 8-req batches")
    ax_a.tick_params(axis="x", labelsize=6.5)
    ax_a.grid(axis="y", alpha=0.22, linewidth=0.6)
    ax_a.set_axisbelow(True)

    # Zoom inset on B2_H4_T300 above H=1..H=4 clear of left y-ticks & H=4,T=60 +17.8% label (inset bottom y = 0.56*16.2 = 9.07)
    axins = ax_b.inset_axes([0.14, 0.56, 0.35, 0.34])
    z_xs = [i - 2 for i in range(len(pols))]
    z_pols = ("Main", "RR10", "RR1", "CGOF (2:1, OF)", "CGOF (2:1, RR)")
    for i, pol in enumerate(z_pols):
        col = POLICY_STYLES[pol]["color"]
        hatch = "///" if pol == "CGOF (2:1, RR)" else None
        edge = DARK if pol == "CGOF (2:1, RR)" else "white"
        r = by_id[("B2_H4_T300", pol)]
        axins.bar(z_xs[i], r["ws"], width=0.72, color=col, edgecolor=edge, linewidth=0.5, hatch=hatch, zorder=3)
        axins.errorbar(
            [z_xs[i]], [r["ws"]],
            yerr=[[max(0.0, r["ws"] - r["ws_ci95_low"])], [max(0.0, r["ws_ci95_high"] - r["ws"])]],
            fmt="none", ecolor="#000000", elinewidth=1.45, capsize=2.8, capthick=1.15, zorder=6,
        )
    axins.set(xlim=(-2.65, 2.65), ylim=(11.10, 12.48), xticks=[], yticks=(11.2, 11.8, 12.4))
    axins.set_title("H=4, T=300 CIs (max +/-0.16)", fontsize=6.2, fontweight="bold", pad=4, color=DARK)
    axins.tick_params(axis="y", labelsize=6.9, length=2.5, pad=2.0)
    axins.grid(axis="y", alpha=0.25, linewidth=0.5)
    axins.set_facecolor("#FFFFFF")

    ax_b.set_title("(b) Weighted Speedup (95% bootstrap CIs)", loc="left", fontweight="bold", fontsize=7.3, pad=5)
    ax_b.set(xticks=x_base, xticklabels=[lbl for _, lbl in scenarios], ylim=(0, 16.2), ylabel="Weighted Speedup")
    ax_b.tick_params(axis="x", labelsize=6.5)
    ax_b.grid(axis="y", alpha=0.22, linewidth=0.6)
    ax_b.set_axisbelow(True)

    fig.legend(handles=legend_handles, loc="outside upper center", frameon=False, ncol=5, columnspacing=0.9, handletextpad=0.35, fontsize=6.8)
    save(fig, "closedloop-apps-v11_1")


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

    slo_a = ax_a.axhline(40.0, color="#B3261E", linestyle="--", linewidth=1.35, zorder=2, label="Joint SLO thresholds (Sp<=40, FCT<=48)")
    ax_a.axvline(0.806, color="#6B7280", linestyle=":", linewidth=0.95, zorder=1)
    ax_a.text(0.800, 16.5, "tot=0.90", ha="right", va="bottom", fontsize=5.6, color="#4B5563")
    ax_a.axhspan(15.0, 40.0, color="#F3FAF6", alpha=0.35, zorder=0)
    ax_a.axhspan(40.0, 74.0, color="#FDECEC", alpha=0.58, zorder=0)
    ax_b.axhline(48.0, color="#B3261E", linestyle="--", linewidth=1.35, zorder=2)
    ax_b.axvline(0.806, color="#6B7280", linestyle=":", linewidth=0.95, zorder=1)
    ax_b.axhspan(2.0, 48.0, color="#F3FAF6", alpha=0.35, zorder=0)
    ax_b.axhspan(48.0, 84.0, color="#FDECEC", alpha=0.58, zorder=0)
    legend_handles.append(slo_a)

    # Compact threshold labels in clean left region where all curves remain well below threshold
    ax_a.text(0.19, 41.2, "SLO <= 40", ha="left", va="bottom", fontsize=6.0, color="#B3261E", fontweight="bold")
    ax_b.text(0.19, 49.4, "SLO <= 48", ha="left", va="bottom", fontsize=6.0, color="#B3261E", fontweight="bold")

    ax_a.text(
        0.195, 70.5,
        "Criterion 1 (>=90% seeds):\nRR1 <= 0.30 (19/20; fails 0.40)\nCGOF 0.85 (19/20): 2.83x grid",
        ha="left", va="top", fontsize=5.7, color=DARK, fontweight="bold",
        bbox=dict(boxstyle="round,pad=0.22", fc="#FFFFFF", ec="#8C9AA6", lw=0.65),
    )
    ax_b.text(
        0.195, 81.5,
        "Criterion 2 (20-seed mean):\nRR1 <= 0.40 (fails 0.45)\nMain/CGOF 0.85: 2.125x grid",
        ha="left", va="top", fontsize=5.7, color=RR1_COLOR, fontweight="bold",
        bbox=dict(boxstyle="round,pad=0.22", fc="#FFFFFF", ec=RR1_COLOR, lw=0.65),
    )
    # Entire y in [3.5, 22] strip below RR10(0.20)=23.9 is open white space: split left & right cleanly
    ax_b.text(
        0.200, 2.5,
        "RR10 limits:\n0.45 (>=90%) | 0.60 (mean)",
        ha="left", va="bottom", fontsize=5.7, color="#1D70A2", fontweight="bold",
        bbox=dict(boxstyle="round,pad=0.20", fc="#F2F9FD", ec=RR10_COLOR, lw=0.65),
    )
    ax_b.text(
        0.870, 2.5,
        "Cap 0.85 (0.8985 GP):\nOF 34.65/40.95 (95%)\nStg.2 34.95/42.95 (95%)\nMain 65% | RR1/10 0%",
        ha="right", va="bottom", fontsize=5.7, color=CGOF2_OF_COLOR, fontweight="bold",
        bbox=dict(boxstyle="round,pad=0.20", fc="#F5F9FC", ec=CGOF2_OF_COLOR, lw=0.65),
    )

    ax_a.set_title("(a) Sparse P99 vs. SLO <= 40 cyc (H=4, ready=0.90)", loc="left", fontweight="bold", fontsize=7.1, pad=5)
    ax_a.set(xlim=(0.18, 0.88), xticks=(0.20, 0.30, 0.40, 0.50, 0.60, 0.70, 0.85), ylim=(15, 74),
             xlabel="Total Heavy offered load", ylabel="Sparse P99 (cycles)")
    ax_a.grid(alpha=0.22, linewidth=0.6)
    ax_a.set_axisbelow(True)

    ax_b.set_title("(b) Burst FCT P99 vs. SLO <= 48 cyc (2 Criteria)", loc="left", fontweight="bold", fontsize=7.1, pad=5)
    ax_b.set(xlim=(0.18, 0.88), xticks=(0.20, 0.30, 0.40, 0.50, 0.60, 0.70, 0.85), ylim=(0.5, 85),
             xlabel="Total Heavy offered load", ylabel="Burst FCT P99 (cycles)")
    ax_b.grid(alpha=0.22, linewidth=0.6)
    ax_b.set_axisbelow(True)

    fig.legend(handles=legend_handles, loc="outside upper center", frameon=False, ncol=3, columnspacing=1.2, handletextpad=0.35, fontsize=6.8)
    save(fig, "slo-goodput-v11_1")


def _fmt_area_k(val_au: float | None) -> str:
    return "--" if val_au is None else f"{val_au / 1000.0:.2f}"


def _fmt_slack(val_ns: float | None) -> str:
    return "--" if val_ns is None else f"{val_ns:.3f}"


def make_tex(data: dict) -> str:
    """Emit v11_1_results.tex strictly from pinned V10, V11, and V11.1 RTL & FastX records."""
    v10_lines = v10.make_tex(data)
    v10_renamed = (
        v10_lines
        .replace(
            "% Generated from pinned v10 evidence by generate_v10_figures.py. Do not edit.",
            "% Generated from pinned v10, v11, and v11.1 evidence by generate_v11_1_figures.py. Do not edit.",
        )
        .replace(r"\VTenEtwoTable", r"\VElevenEtwoTable")
        .replace(r"\VTenMultihostTable", r"\VElevenMultihostTable")
        .replace(r"\VTenHardwareTable", r"\VElevenHardwareTable")
    )

    by_id = data["v11_rtl_by_id"]
    b1c_by_id = data["b1_ctrl_by_id"]
    b1c_fits = data["b1_ctrl_fits"]
    b3a_rtl_by_id = data["b3_acct_rtl_by_id"]
    b3a_mod_by_id = data["b3_acct_mod_by_id"]
    ucases = data["unified_fastx"]["cases"]
    comp16 = data["unified_fastx"]["comparison_by_n"]["n16"]
    hw = data["hw"]

    u_rr1_16 = ucases["rr1-n16"]
    u_s2_16 = ucases["stage2-n16"]
    of2_16_area = hw["CGOF (2:1, OF)"]["area"][16]
    of2_16_wns = hw["CGOF (2:1, OF)"]["setup"][16]
    sa_s2_16_area = hw["CGOF (2:1, RR) Stg. 2"]["area"][16]
    s2_area = u_s2_16["area"]["total_cell_um2"]
    s2_wns = u_s2_16["timing"]["setup"]["worst_slack_ns"]
    s2_ff = u_s2_16["timestamp_storage"]["netlist_ff_instances"]
    rr1_area = u_rr1_16["area"]["total_cell_um2"]
    rr1_ff = u_rr1_16["timestamp_storage"]["netlist_ff_instances"]

    cut_pct_vs_of = 100.0 * (of2_16_area - s2_area) / of2_16_area
    slack_rec_vs_of = s2_wns - of2_16_wns
    over_rr1_pct = 100.0 * (s2_area - rr1_area) / rr1_area
    ff_over_rr1 = s2_ff - rr1_ff
    diff_standalone_k = abs(s2_area - sa_s2_16_area) / 1000.0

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

    # B1_CTRL compact Table (Main/RR10/RR1/CGOF OF/Stg.2 RR)
    b1c_rows = []
    for h in (1, 2, 4, 8):
        cid = f"B1_CTRL_H{h}"
        for idx, pol in enumerate(pol_order):
            r = b1c_by_id[(cid, pol)]
            h_lbl = f"$H={h}$" if idx == 0 else ""
            pct = f"{r['fct_pct_vs_rr1']:+.1f}\\%" if pol != "RR1" else "--"
            b1c_rows.append(
                f"{h_lbl} & {pol_tex[pol]} & {r['fct_mean']:.2f} & {r['fct_p99']:.2f} & "
                f"{r['sp_p99']:.2f} & {r['hv_gap_max']:.2f} & {pct} \\\\"
            )
        b1c_rows.append(r"\midrule")
    b1c_rows.append(
        f"\\multicolumn{{2}}{{@{{}}l}}{{Linear fit OLS slope (cyc/$H$)}} & "
        f"\\multicolumn{{5}}{{l@{{}}}}{{RR1: {b1c_fits['RR1']['slope']:.3f} ($7.5H+8.5$) \\quad "
        f"CGOF OF/RR: {b1c_fits['CGOF (2:1, OF)']['slope']:.3f} ($3.5H+8.5$) \\quad "
        f"RR10: {b1c_fits['RR10']['slope']:.3f} \\quad Main: {b1c_fits['Main']['slope']:.3f}}} \\\\"
    )

    # B2 Table (includes 95% bootstrap CIs for weighted speedup separation transparency)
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
                f"{s_cell} & {pol_tex[pol]} & {r['sp_bursts']:.1f} [{r['sp_bursts_ci95_low']:.1f}, {r['sp_bursts_ci95_high']:.1f}] & "
                f"{r['ws']:.3f} [{r['ws_ci95_low']:.3f}, {r['ws_ci95_high']:.3f}] & "
                f"{r['fct_mean']:.2f} & {r['hv_gap_max']:.2f} \\\\"
            )
        if cid != "B2_H8_T300":
            b2_rows.append(r"\midrule")

    # B3_ACCT Boundary RTL Table (11 metrics across B3_L030, L040, L060, L085)
    b3a_rows = []
    for load in (0.30, 0.40, 0.60, 0.85):
        cid = f"B3_L{int(round(load * 100)):03d}"
        for idx, pol in enumerate(("RR1", "RR10", "Main", "CGOF (2:1, OF)", "CGOF (2:1, RR)")):
            r = b3a_rtl_by_id[(cid, pol)]
            lcell = f"{load:.2f}" if idx == 0 else ""
            pct = int(round(100 * r["slo_pass_rate"]))
            b3a_rows.append(
                f"{lcell} & {pol_tex[pol]} & {r['heavy_generated']:.1f} & {r['sparse_generated']:.0f} & "
                f"{r['total_fired']:.1f} & {r['drain_cycles']:.1f} & {r['thr']:.4f} & "
                f"{r['heavy_delivered_thr']:.4f} & {r['heavy_bp_cycles']:.1f} & "
                f"{r['max_fifo_occupancy_peak']} / {r['max_outstanding_peak']} & {pct}\\% \\\\"
            )
        if load != 0.85:
            b3a_rows.append(r"\midrule")

    # B3 Full 12-point SLO Table (split cleanly from accounting table for legible 8pt typography)
    b3_rows = []
    b3_acct_full_rows = []
    for load in (0.20, 0.30, 0.40, 0.45, 0.50, 0.55, 0.60, 0.65, 0.70, 0.75, 0.80, 0.85):
        cid = f"B3_L{int(round(load * 100)):03d}"
        ra = b3a_mod_by_id[(cid, "CGOF (2:1, OF)")]
        b3_acct_full_rows.append(
            f"{load:.2f} & {ra['heavy_generated']:.1f} & {ra['sparse_generated']:.0f} & "
            f"{ra['total_fired']:.1f} & {ra['drain_cycles']:.1f} & {ra['thr']:.4f} & "
            f"{ra['heavy_delivered_thr']:.4f} & {ra['heavy_bp_cycles']:.1f} & "
            f"{ra['max_fifo_occupancy_peak']} / {ra['max_outstanding_peak']} \\\\"
        )
        cells = [f"{load:.2f}", f"{ra['thr']:.4f}"]
        for pol in ("RR1", "RR10", "Main", "CGOF (2:1, OF)", "CGOF (2:1, RR)"):
            r = by_id[(cid, pol)]
            pct = int(round(100 * r["slo_pass_rate"]))
            cells.append(f"\\begin{{tabular}}[c]{{@{{}}c@{{}}}}{r['sp_p99']:.2f} / {r['fct_p99']:.2f}\\\\({pct}\\%)\\end{{tabular}}")
        b3_rows.append(" & ".join(cells) + r" \\")

    # Table 7: Unified switch_top vs Standalone cgof_unit_top Hardware Comparison
    def hw_row(label: str, areas: dict[int, float | None], slacks: dict[int, float | None], power_str: str) -> str:
        return (
            f"{label} & {_fmt_area_k(areas.get(4))} & {_fmt_area_k(areas.get(8))} & {_fmt_area_k(areas.get(16))} & "
            f"{_fmt_slack(slacks.get(4))} & {_fmt_slack(slacks.get(8))} & {_fmt_slack(slacks.get(16))} & {power_str} \\\\"
        )

    def _u_maps(variant: str) -> tuple[dict[int, float], dict[int, float]]:
        return (
            {n: ucases[f"{variant}-n{n}"]["area"]["total_cell_um2"] for n in (4, 8, 16)},
            {n: ucases[f"{variant}-n{n}"]["timing"]["setup"]["worst_slack_ns"] for n in (4, 8, 16)},
        )

    u_rr1_a, u_rr1_s = _u_maps("rr1")
    u_s2_a, u_s2_s = _u_maps("stage2")

    def _p_str(pol_key: str) -> str:
        pr = hw[pol_key].get("power")
        if pr is None:
            return "--"
        s0, s1 = f"{pr[0]:.2f}", f"{pr[1]:.2f}"
        return s0 if s0 == s1 else f"{s0}--{s1}"

    hw_rows = [
        r"\multicolumn{8}{@{}l}{\textbf{\texttt{switch\_top} family (V11.1 RR1/Stage~2 same-revision; V10 RR10/FCFS/Main/ImmBuf prior revision)}} \\",
        hw_row("RR1 (unified, v11.1)", u_rr1_a, u_rr1_s, "--"),
        hw_row("RR10 (v10)", hw["RR10"]["area"], hw["RR10"]["setup"], _p_str("RR10")),
        hw_row("FCFS (v10)", hw["FCFS"]["area"], hw["FCFS"]["setup"], _p_str("FCFS")),
        hw_row("Main FAI (v10)", hw["Main"]["area"], hw["Main"]["setup"], _p_str("Main")),
        hw_row("FAI-ImmBuf (v10, N4 opt.)", {4: hw["FAI-ImmBuf"]["area"][4]}, {4: hw["FAI-ImmBuf"]["setup"][4]}, "--"),
        hw_row(r"\textbf{Stage~2 CGOF (2:1, RR) [unified, v11.1]}", u_s2_a, u_s2_s, "--"),
        r"\midrule",
        r"\multicolumn{8}{@{}l}{\textbf{Standalone \texttt{cgof\_unit\_top} original baselines (v10, preserved unmodified)}} \\",
        hw_row("CGOF (1:1, OF)", hw["CGOF (1:1, OF)"]["area"], hw["CGOF (1:1, OF)"]["setup"], _p_str("CGOF (1:1, OF)")),
        hw_row("CGOF (2:1, OF)", hw["CGOF (2:1, OF)"]["area"], hw["CGOF (2:1, OF)"]["setup"], _p_str("CGOF (2:1, OF)")),
        hw_row("Stage~1 CGOF (2:1, RR)", hw["CGOF (2:1, RR) Stg. 1"]["area"], hw["CGOF (2:1, RR) Stg. 1"]["setup"], "--"),
        hw_row("Stage~2 CGOF (2:1, RR) [standalone]", hw["CGOF (2:1, RR) Stg. 2"]["area"], hw["CGOF (2:1, RR) Stg. 2"]["setup"], "--"),
    ]

    # SHA table (single-line full 64-char hex in one-column/table* Appendix A, including sealed unified RTL sources.zip)
    sha_entries = [
        ("V11 N16 RTL manifest (\\texttt{rtl-20seeds-manifest.json})", "artifacts/implementation/v11-n16-rtl-20261129/rtl-20seeds-manifest.json"),
        ("V11 N16 RTL summary (\\texttt{rtl-summary.json})", "artifacts/implementation/v11-n16-rtl-20261129/rtl-summary.json"),
        ("V11.1 Validation manifest (\\texttt{rtl-manifest.json})", "artifacts/implementation/v11.1-validation-20261129/rtl-manifest.json"),
        ("V11.1 Control summary (\\texttt{b1-ctrl-rtl-summary.json})", "artifacts/implementation/v11.1-validation-20261129/b1-ctrl-rtl-summary.json"),
        ("V11.1 Accounting summary (\\texttt{b3-acct-rtl-summary.json})", "artifacts/implementation/v11.1-validation-20261129/b3-acct-rtl-summary.json"),
        ("Unified \\texttt{switch\\_top} RTL bundle (\\texttt{sources.zip})", "artifacts/implementation/v11.1-unified-switch-rtl-20261129/sources.zip"),
        ("Unified \\texttt{switch\\_top} RTL manifest (\\texttt{manifest.json})", "artifacts/implementation/v11.1-unified-switch-rtl-20261129/manifest.json"),
        ("Unified FastX (\\texttt{v11.1-unified-switch-results-20261129.json})", "artifacts/fastx/v11.1-unified-switch-results-20261129.json"),
    ]
    sha_rows = []
    for lbl, rel in sha_entries:
        hx = v10.sha(ROOT / rel)
        sha_rows.append(f"{lbl} & \\texttt{{{hx}}} \\\\")

    v7_trained_lines = (HERE / "generated" / "v7_results.tex").read_text(encoding="utf-8").splitlines()
    trained_renamed = [
        ln.replace(r"\VSevenTrainedTable", r"\VElevenOneTrainedTable").replace("CGOF (2:1) &", "CGOF (2:1, OF) &")
        for ln in v7_trained_lines[1:]
    ]

    extra = [
        "",
        "% V11.1 Harmonized Trained Table (CGOF (2:1, OF) label parity with Fig. 3 & body)",
        *trained_renamed,
        "",
        "% V11.1 Scalar FastX Unified Macros",
        f"\\newcommand{{\\StageTwoAreaCutPctVsOf}}{{{cut_pct_vs_of:.2f}}}",
        f"\\newcommand{{\\StageTwoSlackUnifiedNs}}{{{s2_wns:.3f}}}",
        f"\\newcommand{{\\StageTwoSlackRecoveryUnifiedNs}}{{{slack_rec_vs_of:.3f}}}",
        f"\\newcommand{{\\StageTwoAreaOverRrOneUnifiedPct}}{{{over_rr1_pct:.2f}}}",
        f"\\newcommand{{\\StageTwoAreaUnifiedKau}}{{{s2_area / 1000.0:.2f}}}",
        f"\\newcommand{{\\StageTwoFfUnified}}{{{s2_ff:,}}}",
        f"\\newcommand{{\\StageTwoFfOverRrOneUnified}}{{{ff_over_rr1:,}}}",
        f"\\newcommand{{\\StageTwoUnifiedVsStandaloneAreaDiffKau}}{{{diff_standalone_k:.2f}}}",
        "",
        "% V11.1 Updated Table 7: Unified switch_top vs Standalone cgof_unit_top",
        r"\newcommand{\VElevenOneHardwareTable}{%",
        r"\begin{tabular}{@{}l rrr rrr r@{}}\toprule",
        r" & \multicolumn{3}{c}{Cell Area (k\,AU)} & \multicolumn{3}{c}{Setup Slack (ns)} & N4 Power \\",
        r"\cmidrule(lr){2-4}\cmidrule(lr){5-7}",
        r"Policy & $N=4$ & $N=8$ & $N=16$ & $N=4$ & $N=8$ & $N=16$ & (mW) \\\midrule",
        *hw_rows,
        r"\bottomrule\end{tabular}}",
        "",
        "% V11.1 B1_CTRL & B3_ACCT Validation Tables",
        r"\newcommand{\VElevenOneBCtrlTable}{%",
        r"\begin{tabular*}{\textwidth}{@{\extracolsep{\fill}}llccccc@{}}\toprule",
        r"Active $H$ & Policy & FCT Mean & FCT P99 & Sp.\ P99 & Hv.\ Gap & vs.\ RR1 \\\midrule",
        *b1c_rows,
        r"\bottomrule\end{tabular*}}",
        "",
        r"\newcommand{\VElevenOneBAcctTable}{%",
        r"\begin{tabular}{@{}clrrrrrrrrrr@{}}\toprule",
        r"$\rho_H$ & Policy & HvGen & SpGen & TotFire & Drain & Goodput & HvDel & HvBP & Pk(F/O) & SLO \\\midrule",
        *b3a_rows,
        r"\bottomrule\end{tabular}}",
        "",
        r"\newcommand{\VElevenOneShaTable}{%",
        r"\begin{tabular}{@{}l@{\hspace{10pt}}l@{}}\toprule",
        r"Artifact / Manifest & SHA-256 Digest \\\midrule",
        *sha_rows,
        r"\bottomrule\end{tabular}}",
        "",
        "% V11 Stage A 20-seed N=16 RTL_SIM tables (preserving V11 macros + B3 accounting totals)",
        r"\newcommand{\VElevenBOneTable}{%",
        r"\begin{tabular}{@{}llccccc@{}}\toprule",
        r"Active $H$ & Policy & Sparse P99 & Burst FCT Mean [95\% CI] & Burst FCT P99 & Heavy Gap & FCT Speedup vs.\ RR1 \\\midrule",
        *b1_rows,
        r"\bottomrule\end{tabular}}",
        "",
        r"\newcommand{\VElevenBTwoTable}{%",
        r"\begin{tabular}{@{}llcccc@{}}\toprule",
        r"Scenario & Policy & Sp.\ Batches [95\% CI] & Weighted Speedup [95\% CI] & Burst FCT Mean & Heavy Gap \\\midrule",
        *b2_rows,
        r"\bottomrule\end{tabular}}",
        "",
        r"\newcommand{\VElevenBThreeTable}{%",
        r"\begin{tabular}{@{}cr ccccc@{}}\toprule",
        r"\begin{tabular}[c]{@{}c@{}}Hv.\\Load\end{tabular} & \begin{tabular}[c]{@{}c@{}}Mean\\Goodput\end{tabular} & \begin{tabular}[c]{@{}c@{}}RR1\\(P1)\end{tabular} & \begin{tabular}[c]{@{}c@{}}RR10\\(P2)\end{tabular} & \begin{tabular}[c]{@{}c@{}}Main\\FAI\end{tabular} & \begin{tabular}[c]{@{}c@{}}CGOF\\(2:1, OF)\end{tabular} & \begin{tabular}[c]{@{}c@{}}Stage~2\\(2:1, RR)\end{tabular} \\\midrule",
        *[row + r"\addlinespace[2pt]" for row in b3_rows],
        r"\bottomrule\end{tabular}}",
        "",
        r"\newcommand{\VElevenBThreeAcctTable}{%",
        r"\begin{tabular}{@{}crrrrrrrr@{}}\toprule",
        r"$\rho_H$ & HvGen & SpGen & TotFire & Drain & Goodput & HvDel & HvBP (cyc) & Pk(F/O) \\\midrule",
        *b3_acct_full_rows,
        r"\bottomrule\end{tabular}}",
        "",
    ]
    return v10_renamed + "\n".join(extra)


def write_manifest() -> dict:
    """Write v11_1_figure_manifest.json with generator, pinned inputs, and output hashes."""
    stems = (
        "arch-3panel-v11_1",
        "request-delay-v11_1",
        "trained-bursts-v11_1",
        "matched-share-v11_1",
        "multihost-v11_1",
        "hardware-pareto-v11_1",
        "multiheavy-scaling-v11_1",
        "closedloop-apps-v11_1",
        "slo-goodput-v11_1",
    )
    output_paths = [
        *[OUT / f"{stem}.{ext}" for stem in stems for ext in ("pdf", "png")],
        TEX,
    ]
    outputs = {path.relative_to(ROOT).as_posix(): v10.sha(path) for path in output_paths}
    manifest = {
        "schema": "cxl-v11.1-figures/1",
        "status": "PASS",
        "generator": {
            "path": "docs/final-report/generate_v11_1_figures.py",
            "sha256": v10.sha(Path(__file__)),
        },
        "inputs": {
            **v10.PINS,
            **V11_PINS,
            **V11_1_PINS,
            "artifacts/fastx/v11.1-unified-switch-results-20261129.json": v10.sha(UNIFIED_FASTX_PATH),
        },
        "raw_set_sha256": {"trained_rtl_140_files": v10.TRAINED_SET},
        "outputs": outputs,
    }
    MANIFEST.write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8", newline="\n")
    return manifest


def main() -> None:
    """Verify all pinned files, render Figs. 1-9, and write v11_1_results.tex + manifest."""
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
    print(f"Generated 9 v11.1 figures (PDF+PNG), {TEX.name}, and {MANIFEST.name}")


if __name__ == "__main__":
    main()
