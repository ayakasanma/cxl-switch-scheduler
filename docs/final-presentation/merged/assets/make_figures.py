"""Generate clean 300-DPI Matplotlib backup figures for the merged ECE 509 deck.

Reads verified 20-seed RTL data directly from:
    artifacts/implementation/v11-n16-rtl-20261129/rtl-summary.json

Writes to:
    docs/final-presentation/merged/assets/
        - b1_w_tradeoff.png
        - b4_closed_loop.png
        - b6_load_sweep.png
"""
from __future__ import annotations

import json
from pathlib import Path
import numpy as np
import matplotlib as mpl
mpl.use("Agg")
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parents[4]
RTL_SUMMARY = ROOT / "artifacts/implementation/v11-n16-rtl-20261129/rtl-summary.json"
OUT_DIR = Path(__file__).resolve().parent

# Unified course presentation palette (colorblind-safe, matches build_deck.py)
NAVY = "#13294B"
INK = "#1E293B"
MUTED = "#475569"
GRID = "#E2E8F0"
BORDER = "#CBD5E1"
C_CGRR = "#D55E00"
C_CGOF = "#0072B2"
C_FAI = "#6D4C8C"
C_RR1 = "#64748B"
C_RR10 = "#94A3B8"
C_LIMIT = "#B91C1C"
C_SHADE = "#FEF2F2"

plt.rcParams.update({
    "font.family": "Arial",
    "font.size": 10.5,
    "axes.titlesize": 11.5,
    "axes.titleweight": "bold",
    "axes.labelsize": 10.5,
    "axes.spines.top": False,
    "axes.spines.right": False,
    "axes.edgecolor": "#94A3B8",
    "axes.linewidth": 0.9,
    "axes.labelcolor": INK,
    "text.color": INK,
    "xtick.color": INK,
    "ytick.color": INK,
    "figure.facecolor": "white",
    "savefig.facecolor": "white",
})


def load_rtl():
    data = json.loads(RTL_SUMMARY.read_text(encoding="utf-8"))
    rows = data["summary"]
    pol_map = {
        "RR1": "RR-1",
        "RR10": "RR-10",
        "Main": "FAI-10",
        "CGOF (2:1, OF)": "CGOF",
        "CGOF (2:1, RR)": "CGRR",
    }
    b2, b3 = {}, {}
    for r in rows:
        p = pol_map[r["policy"]]
        if r["benchmark"] == "B2":
            b2.setdefault((r["n_heavy"], r["t_comp"]), {})[p] = r
        elif r["benchmark"] == "B3":
            b3.setdefault(r["total_heavy_p"], {})[p] = r
    return b2, b3


def make_b1_w_tradeoff():
    """Analytical E[Tw] = (B/w - 0.5)*H + B + 0.5 for B=8 across H=1..8."""
    fig, ax = plt.subplots(figsize=(6.4, 3.85), dpi=300)
    hs = np.array([1, 2, 4, 8])
    B = 8.0
    specs = [
        (1, "w = 1 (RR-1, slope 7.5)", C_RR1, "--", "D"),
        (2, "w = 2 (CGRR / CGOF, slope 3.5)", C_CGRR, "-", "o"),
        (4, "w = 4 (model only, slope 1.5)", C_CGOF, "-.", "s"),
        (8, "w = 8 (model only, slope 0.5)", C_FAI, ":", "^"),
    ]
    for w, label, col, ls, mk in specs:
        ys = (B / w - 0.5) * hs + B + 0.5
        lw = 2.6 if w == 2 else 1.8
        ax.plot(hs, ys, color=col, linestyle=ls, marker=mk, markersize=6.5, linewidth=lw, label=label)
        ax.annotate(
            f"{ys[-1]:.1f}",
            xy=(8, ys[-1]),
            xytext=(8.18, ys[-1]),
            va="center",
            fontsize=9.5,
            fontweight="bold" if w == 2 else "normal",
            color=col,
        )
    ax.set_xlim(0.7, 9.0)
    ax.set_ylim(0, 76)
    ax.set_xticks([1, 2, 4, 8])
    ax.set_xlabel("Active Bulk Hosts (H)")
    ax.set_ylabel("Expected Burst Completion (cycles)")
    ax.set_title("Analytical Burst Completion vs. Credit Ratio (w:1, B = 8)", loc="left", color=NAVY, pad=10)
    ax.grid(axis="y", color=GRID, linewidth=0.8)
    ax.set_axisbelow(True)
    ax.legend(frameon=False, loc="upper left", fontsize=9.2)
    fig.tight_layout()
    fig.savefig(OUT_DIR / "b1_w_tradeoff.png", dpi=300)
    plt.close(fig)


def make_b4_closed_loop(b2):
    """5-setting closed-loop weighted speedup change (%) vs RR-1."""
    settings = [(1, 40), (4, 60), (8, 80), (4, 300), (8, 300)]
    labels = ["H=1\nTcomp=40", "H=4\nTcomp=60", "H=8\nTcomp=80", "H=4\nTcomp=300", "H=8\nTcomp=300"]
    policies = [
        ("RR-10", C_RR10),
        ("FAI-10", C_FAI),
        ("CGOF", C_CGOF),
        ("CGRR", C_CGRR),
    ]
    fig, ax = plt.subplots(figsize=(7.6, 4.1), dpi=300)
    x = np.arange(len(settings))
    width = 0.19

    # Subtle shading for compute-dominated region
    ax.axvspan(2.5, 4.5, color="#F8FAFC", zorder=0)
    ax.text(3.5, 34.5, "Compute-dominated (Tcomp = 300)", ha="center", va="top",
            fontsize=9, color=MUTED, style="italic")

    ax.axhline(0, color=INK, linewidth=0.9, zorder=2)

    for idx, (pol, col) in enumerate(policies):
        vals = []
        yerr_lo, yerr_hi = [], []
        for s in settings:
            rr = b2[s]["RR-1"]["ws"]
            r = b2[s][pol]
            pct = 100.0 * (r["ws"] / rr - 1.0)
            lo = pct - 100.0 * (r["ws_ci95_low"] / rr - 1.0)
            hi = 100.0 * (r["ws_ci95_high"] / rr - 1.0) - pct
            vals.append(pct)
            yerr_lo.append(max(0.0, lo))
            yerr_hi.append(max(0.0, hi))
        offset = (idx - 1.5) * width
        bars = ax.bar(
            x + offset, vals, width=width * 0.92, color=col, label=pol, zorder=3,
            yerr=[yerr_lo, yerr_hi], capsize=2.2, error_kw={"elinewidth": 0.9, "ecolor": INK}
        )
        # Annotate key callouts cleanly
        if pol == "FAI-10":
            ax.text(x[0] + offset, vals[0] - 2.3, f"{vals[0]:.1f}%", ha="center", va="top",
                    fontsize=8.5, fontweight="bold", color=C_FAI)
        if pol == "CGRR":
            ax.text(x[0] + offset + 0.04, vals[0] - 2.3, f"{vals[0]:.1f}%", ha="center", va="top",
                    fontsize=8.8, fontweight="bold", color=C_CGRR)
            ax.text(x[2] + offset + 0.03, vals[2] + yerr_hi[2] + 1.2, f"+{vals[2]:.1f}%", ha="left", va="bottom",
                    fontsize=8.5, fontweight="bold", color=C_CGRR)
        if pol == "CGOF":
            ax.text(x[2] + offset + 0.04, vals[2] + yerr_hi[2] + 1.6, f"+{vals[2]:.1f}%", ha="left", va="bottom",
                    fontsize=8.5, fontweight="bold", color=C_CGOF)

    ax.set_xticks(x)
    ax.set_xticklabels(labels, fontsize=9.5)
    ax.set_ylim(-46, 39)
    ax.set_ylabel("Weighted Speedup Change vs. RR-1 (%)")
    ax.set_title("16-Host Closed-Loop Weighted Speedup (20 Seeds, 95% CI)", loc="left", color=NAVY, pad=10)
    ax.grid(axis="y", color=GRID, linewidth=0.8)
    ax.set_axisbelow(True)
    ax.legend(frameon=False, ncol=4, loc="lower right", fontsize=9.5)
    fig.tight_layout()
    fig.savefig(OUT_DIR / "b4_closed_loop.png", dpi=300)
    plt.close(fig)


def make_b6_load_sweep(b3):
    """Dual-panel load sweep curves: Bursty P99 (<=40) and Burst FCT P99 (<=48)."""
    loads = sorted(b3.keys())
    policies = [
        ("RR-1", C_RR1, "--", "D"),
        ("RR-10", C_RR10, "-.", "v"),
        ("FAI-10", C_FAI, ":", "s"),
        ("CGOF", C_CGOF, "-", "o"),
        ("CGRR", C_CGRR, "-", "^"),
    ]
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(11.2, 4.05), dpi=300, sharex=True)

    panels = [
        (ax1, "sp_p99", 40.0, "Bursty Request P99 (cycles)", "Request Latency Target (40 cycles)", 74),
        (ax2, "fct_p99", 48.0, "Burst Completion P99 (cycles)", "Burst Completion Target (48 cycles)", 108),
    ]
    for ax, field, slo, ylabel, title, ymax in panels:
        ax.axhspan(slo, ymax, color=C_SHADE, zorder=0)
        ax.axhline(slo, color=C_LIMIT, linestyle="--", linewidth=1.2, zorder=2)
        ax.text(0.21, slo + (ymax * 0.025), f"Target: {int(slo)} cycles", color=C_LIMIT, fontsize=8.8, fontweight="bold")
        ax.axvline(0.806, color=MUTED, linestyle=":", linewidth=1.2, zorder=2)
        ax.text(0.795, ymax * 0.94, "Port capacity\n(0.806)", ha="right", va="top", fontsize=8.3, color=MUTED)

        for pol, col, ls, mk in policies:
            ys = [b3[ld][pol][field] for ld in loads]
            lw = 2.4 if pol in ("CGRR", "CGOF") else 1.7
            ms = 5.5 if pol in ("CGRR", "CGOF") else 4.6
            ax.plot(loads, ys, color=col, linestyle=ls, marker=mk, markersize=ms, linewidth=lw, label=pol, zorder=4 if pol == "CGRR" else 3)

        ax.set_xlim(0.18, 0.87)
        ax.set_ylim(0, ymax)
        ax.set_xticks([0.20, 0.30, 0.40, 0.50, 0.60, 0.70, 0.85])
        ax.set_xlabel("Aggregate Bulk Offered Load (req/cycle)")
        ax.set_ylabel(ylabel)
        ax.set_title(title, loc="left", color=NAVY, pad=8)
        ax.grid(axis="y", color=GRID, linewidth=0.8)
        ax.set_axisbelow(True)

    handles, labels = ax1.get_legend_handles_labels()
    fig.legend(handles, labels, loc="lower center", ncol=5, frameon=False, fontsize=10, bbox_to_anchor=(0.5, 0.01))
    fig.tight_layout(rect=(0, 0.08, 1, 1))
    fig.savefig(OUT_DIR / "b6_load_sweep.png", dpi=300)
    plt.close(fig)


def main():
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    b2, b3 = load_rtl()
    make_b1_w_tradeoff()
    make_b4_closed_loop(b2)
    make_b6_load_sweep(b3)
    print("Generated backup figures in:", OUT_DIR)


if __name__ == "__main__":
    main()
