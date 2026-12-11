"""Generate all figures and final-report PDF crops for the ECE 509 presentation (gemini-neon).

Run from the repository root:
    python docs/final-presentation/gemini-neon/assets/make_figures.py

Every plotted number is declared in the DATA block below with its exact page and
table/figure location in the submitted ECE509_Final_Report.pdf.
"""
from __future__ import annotations

import os
from pathlib import Path
import fitz
import matplotlib as mpl

mpl.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, Circle, FancyArrowPatch, Rectangle

# =============================================================================
# VERIFIED DATA BLOCK (Source of truth: submitted ECE509_Final_Report.pdf)
# =============================================================================
REPORT_PDF = Path(os.environ.get("ECE509_REPORT_PDF", str(Path.home() / "Downloads" / "ECE509_Final_Report.pdf")))

# Slide 7: Multi-host mean Burst FCT (cycles) at N = 16 hosts, 20 matched RTL seeds.
# - RR-1 values (17.94, 26.08, 41.98, 72.56): PDF p.5, Section 8.3 text & Table 3 (H=8) & Fig. 2(a).
# - CGRR H=8 value (38.50) and 46.9% reduction: PDF p.1 Abstract, p.5 Section 8.3 text & Table 3.
# - CGRR intermediate points (H=1, 2, 4): plotted in PDF p.5 Fig. 2(a); exact values confirmed from
#   artifacts/implementation/v11-n16-rtl-20261129/rtl-summary.json ("CGOF (2:1, RR)"), all within
#   <= 0.35 cycles of CGOF (13.30, 16.92, 24.09, 38.16) as stated on PDF p.5 Section 8.3.
BURST_FCT_H = [1, 2, 4, 8]
BURST_FCT_RR1 = [17.94, 26.08, 41.98, 72.56]   # PDF p.5 Sec. 8.3, Table 3, Fig. 2(a)
BURST_FCT_CGRR = [13.48, 17.15, 24.37, 38.50]  # H=8 PDF p.5 Table 3; H=1,2,4 Fig. 2(a) + rtl-summary.json
BURST_FCT_REDUCTION_H8_PCT = 46.9              # PDF p.5 Sec. 8.3 (72.56 -> 38.50)

# Slide 8: Pre-layout 32 nm SAED32 hardware results at N = 16 hosts, whole switch incl. FIFOs
# (25 ns relaxed clock, zero-delay SAIF 100k-cycle activity power): PDF p.5 Table 2 & p.4 Sec. 8.2.
HW_POLICIES = ["RR-1", "FAI-10", "CGOF", "CGRR"]
HW_AREA_KAU = [316.55, 437.62, 436.77, 336.31]  # PDF p.5 Table 2
HW_POWER_MW = [10.33, 13.76, 13.75, 10.68]      # PDF p.5 Table 2
HW_PATH_NS = [6.24, 23.84, 23.75, 12.35]        # PDF p.5 Table 2
HW_CGRR_VS_RR1_AREA_PCT = "+6.24%"              # PDF p.1 Abstract, p.4 Sec. 8.2, p.6 Table 4 (Table 2 rounds to +6.2%)
HW_CGRR_VS_RR1_POWER_PCT = "+3.4%"              # PDF p.1 Abstract, p.4 Sec. 8.2
HW_CGRR_VS_CGOF_PATH_PCT = "-48%"               # PDF p.1 Sec. 1, p.4 Sec. 8.2

# =============================================================================
# UNIFIED PALETTE (Colorblind-safe; no red-green reliance; white canvas)
# Reuses report's exact CGRR (#D55E00) and CGOF (#0072B2), with neutral grey for
# RR-1 and deep plum for FAI-10 so every policy is unmistakable on projectors.
# =============================================================================
COL_CGRR = "#D55E00"      # Strong burnt orange (our design — matches report v12)
COL_CGRR_DARK = "#9A3F00"
COL_CGRR_TINT = "#FFF3EB"
COL_CGOF = "#0072B2"      # Deep ocean blue (matches report v12)
COL_CGOF_TINT = "#EAF4FB"
COL_RR1 = "#748290"       # Neutral slate grey (baseline round-robin)
COL_RR1_LIGHT = "#DFE5EC"
COL_FAI10 = "#6A4C8B"     # Distinct muted plum (FAI-10 baseline)
COL_INK = "#1B2430"       # Primary dark text
COL_MUTED = "#4B5866"     # Secondary text
COL_GRID = "#E5EAF0"
COL_BORDER = "#CBD5E1"
COL_CARD = "#F8FAFC"

mpl.rcParams.update({
    "font.family": "sans-serif",
    "font.sans-serif": ["Arial", "DejaVu Sans"],
    "axes.edgecolor": "#64748B",
    "axes.linewidth": 1.1,
    "text.color": COL_INK,
    "axes.labelcolor": COL_INK,
    "xtick.color": COL_INK,
    "ytick.color": COL_INK,
    "figure.facecolor": "white",
    "savefig.facecolor": "white",
})

OUT_DIR = Path(__file__).resolve().parent
CROP_DIR = OUT_DIR / "report"
CROP_DIR.mkdir(parents=True, exist_ok=True)


def _rounded_box(ax, x, y, w, h, facecolor, edgecolor, lw=1.6, radius=0.018, zorder=2):
    patch = FancyBboxPatch(
        (x, y), w, h,
        boxstyle=f"round,pad=0,rounding_size={radius}",
        facecolor=facecolor, edgecolor=edgecolor, linewidth=lw, zorder=zorder,
    )
    ax.add_patch(patch)
    return patch


# =============================================================================
# 1. SLIDE 2: port-analogy (2 build steps)
# =============================================================================
def make_port_analogy():
    for step in (1, 2):
        fig = plt.figure(figsize=(12.0, 5.2), dpi=300)
        ax = fig.add_axes([0.0, 0.0, 1.0, 1.0])
        ax.set_xlim(0, 12.0)
        ax.set_ylim(0, 5.2)
        ax.axis("off")

        # --- LEFT PANEL: Grocery Checkout Analogy ---
        _rounded_box(ax, 0.15, 0.18, 5.25, 4.84, COL_CARD, COL_BORDER, lw=1.4, radius=0.14, zorder=1)
        ax.text(2.775, 4.72, "Grocery Checkout", ha="center", va="center",
                fontsize=20, fontweight="bold", color=COL_INK)

        row_ys = [3.85, 3.05, 2.25, 1.25]
        # 3 busy lines (always full)
        for idx, y in enumerate(row_ys[:3]):
            ax.text(0.32, y, f"Busy {idx + 1}", ha="left", va="center",
                    fontsize=16, fontweight="bold", color=COL_MUTED)
            # 6 customers as flat circles
            for k in range(6):
                cx = 1.50 + k * 0.28
                ax.add_patch(Circle((cx, y), 0.105, facecolor=COL_RR1, edgecolor="white", lw=1.0, zorder=3))
            ax.text(3.26, y, "...", ha="left", va="center", fontsize=17, fontweight="bold", color=COL_MUTED)
            # Arrow to cashier
            ax.annotate("", xy=(3.82, 2.68 + (1 - idx) * 0.18), xytext=(3.52, y),
                        arrowprops=dict(arrowstyle="-|>", color=COL_MUTED, lw=1.4, shrinkA=0, shrinkB=2))

        ax.text(2.30, 4.26, "Always full", ha="center", va="center",
                fontsize=16, style="italic", color=COL_MUTED)

        # Light line: group of 8 friends
        y_light = row_ys[3]
        _rounded_box(ax, 0.26, y_light - 0.34, 3.24, 0.68, COL_CGRR_TINT, COL_CGRR, lw=1.5, radius=0.08, zorder=2)
        ax.text(0.35, y_light, "Light", ha="left", va="center",
                fontsize=16, fontweight="bold", color=COL_CGRR_DARK)
        for k in range(8):
            cx = 1.18 + k * 0.275
            ax.add_patch(Circle((cx, y_light), 0.105, facecolor=COL_CGRR, edgecolor="white", lw=1.0, zorder=4))
        ax.annotate("", xy=(3.82, 2.38), xytext=(3.52, y_light),
                    arrowprops=dict(arrowstyle="-|>", color=COL_CGRR, lw=2.0, shrinkA=0, shrinkB=2))
        ax.text(2.12, 0.67, "Group of 8 (leave together)", ha="center", va="center",
                fontsize=16, fontweight="bold", color=COL_CGRR_DARK)
        ax.text(2.775, 0.34, "... 16 lines in total", ha="center", va="center",
                fontsize=16, fontweight="bold", color=COL_MUTED)

        # Cashier box
        _rounded_box(ax, 3.84, 2.02, 1.38, 1.16, "#1E293B", "#1E293B", lw=1.5, radius=0.10, zorder=3)
        ax.text(4.53, 2.75, "Cashier", ha="center", va="center",
                fontsize=17, fontweight="bold", color="white", zorder=4)
        ax.text(4.53, 2.33, "1 / tick", ha="center", va="center",
                fontsize=16, color="#E2E8F0", zorder=4)

        # --- STEP 2: Mapping Arrow + Hardware Panel ---
        if step == 2:
            # Center bridge arrow
            arrow = FancyArrowPatch((5.48, 2.60), (6.22, 2.60),
                                    arrowstyle="Simple,tail_width=10,head_width=24,head_length=16",
                                    facecolor=COL_CGOF, edgecolor="none", zorder=5)
            ax.add_patch(arrow)
            ax.text(5.85, 3.10, "Same\nshape", ha="center", va="center",
                    fontsize=16, fontweight="bold", color=COL_CGOF)

            # Right panel
            _rounded_box(ax, 6.32, 0.18, 5.53, 4.84, "#FFFFFF", COL_CGOF, lw=1.8, radius=0.14, zorder=1)
            ax.text(9.085, 4.72, "CXL Switch Output Port", ha="center", va="center",
                    fontsize=20, fontweight="bold", color=COL_CGOF)

            ax.text(7.90, 4.26, "Per-host queues (FIFOs)", ha="center", va="center",
                    fontsize=16, style="italic", color=COL_MUTED)

            for idx, y in enumerate(row_ys[:3]):
                ax.text(6.48, y, f"Busy {idx + 1}", ha="left", va="center",
                        fontsize=16, fontweight="bold", color=COL_MUTED)
                # Queue slot bar
                _rounded_box(ax, 7.52, y - 0.14, 1.56, 0.28, COL_RR1_LIGHT, COL_RR1, lw=1.2, radius=0.04, zorder=2)
                for k in range(5):
                    ax.add_patch(Rectangle((7.57 + k * 0.295, y - 0.10), 0.24, 0.20,
                                           facecolor=COL_RR1, edgecolor="white", lw=0.8, zorder=3))
                ax.annotate("", xy=(9.36, 2.68 + (1 - idx) * 0.18), xytext=(9.12, y),
                            arrowprops=dict(arrowstyle="-|>", color=COL_MUTED, lw=1.4, shrinkA=0, shrinkB=2))

            # Light host queue with 8-request burst
            _rounded_box(ax, 6.43, y_light - 0.34, 2.70, 0.68, COL_CGRR_TINT, COL_CGRR, lw=1.5, radius=0.08, zorder=2)
            ax.text(6.51, y_light, "Light", ha="left", va="center",
                    fontsize=16, fontweight="bold", color=COL_CGRR_DARK)
            for k in range(8):
                ax.add_patch(Rectangle((7.24 + k * 0.225, y_light - 0.12), 0.185, 0.24,
                                       facecolor=COL_CGRR, edgecolor="white", lw=0.7, zorder=4))
            ax.annotate("", xy=(9.36, 2.38), xytext=(9.15, y_light),
                        arrowprops=dict(arrowstyle="-|>", color=COL_CGRR, lw=2.0, shrinkA=0, shrinkB=2))
            ax.text(7.78, 0.67, "8-request burst", ha="center", va="center",
                    fontsize=16, fontweight="bold", color=COL_CGRR_DARK)
            ax.text(9.085, 0.34, "... 16 hosts in total", ha="center", va="center",
                    fontsize=16, fontweight="bold", color=COL_MUTED)

            # Arbiter box
            _rounded_box(ax, 9.38, 1.98, 1.24, 1.24, COL_CGOF, COL_CGOF, lw=1.5, radius=0.10, zorder=3)
            ax.text(10.00, 2.78, "Arbiter", ha="center", va="center",
                    fontsize=17, fontweight="bold", color="white", zorder=4)
            ax.text(10.00, 2.32, "1 req /\ncycle", ha="center", va="center",
                    fontsize=16, color="#E0F2FE", linespacing=1.05, zorder=4)

            # Arrow to Shared Memory
            ax.annotate("", xy=(10.92, 2.60), xytext=(10.64, 2.60),
                        arrowprops=dict(arrowstyle="-|>", color=COL_INK, lw=2.2))
            _rounded_box(ax, 10.94, 1.98, 0.78, 1.24, "#E2E8F0", COL_INK, lw=1.4, radius=0.08, zorder=3)
            ax.text(11.33, 2.60, "CXL\nMem", ha="center", va="center",
                    fontsize=16, fontweight="bold", color=COL_INK, linespacing=1.15, zorder=4)

        fig.savefig(OUT_DIR / f"port-analogy-{step}.png", dpi=300)
        plt.close(fig)


# =============================================================================
# 2. SLIDE 3: time-scales (1 build step)
# =============================================================================
def make_time_scales():
    fig = plt.figure(figsize=(12.0, 5.2), dpi=300)
    ax = fig.add_axes([0.0, 0.0, 1.0, 1.0])
    ax.set_xlim(0, 12.0)
    ax.set_ylim(0, 5.2)
    ax.axis("off")

    # Top strip: Shared CXL Memory Pool architecture
    _rounded_box(ax, 0.20, 3.84, 11.60, 1.20, COL_CARD, COL_BORDER, lw=1.4, radius=0.12, zorder=1)
    # Hosts
    for i, lbl in enumerate(("Host 1", "Host 2", "Host 16")):
        y_box = 4.66 - i * 0.33
        _rounded_box(ax, 0.42, y_box - 0.09, 1.28, 0.25, "white", COL_RR1, lw=1.2, radius=0.04, zorder=3)
        ax.text(1.06, y_box + 0.035, lbl, ha="center", va="center", fontsize=16, fontweight="bold", color=COL_INK)
        ax.annotate("", xy=(2.28, 4.44), xytext=(1.72, y_box + 0.035),
                    arrowprops=dict(arrowstyle="-|>", color=COL_MUTED, lw=1.4))

    # Switch
    _rounded_box(ax, 2.22, 4.02, 2.02, 0.84, COL_CGRR_TINT, COL_CGRR, lw=2.0, radius=0.08, zorder=3)
    ax.text(3.23, 4.58, "CXL Switch", ha="center", va="center", fontsize=17, fontweight="bold", color=COL_CGRR_DARK)
    ax.text(3.23, 4.22, "Port Arbiter", ha="center", va="center", fontsize=16, fontweight="bold", color=COL_CGRR)

    ax.annotate("", xy=(4.70, 4.44), xytext=(4.26, 4.44),
                arrowprops=dict(arrowstyle="-|>", color=COL_CGRR, lw=2.4))

    # Shared Memory Pool
    _rounded_box(ax, 4.72, 4.02, 2.04, 0.84, COL_CGOF_TINT, COL_CGOF, lw=1.8, radius=0.08, zorder=3)
    ax.text(5.74, 4.44, "Shared CXL\nMemory Pool", ha="center", va="center",
            fontsize=16, fontweight="bold", color=COL_CGOF, linespacing=1.12)

    # Motivation text on top right (aligned with docs/final-presentation/related-work-notes.md)
    ax.text(7.02, 4.70, "CXL-CCL [9] shares one switched pool", ha="left", va="center",
            fontsize=17, fontweight="bold", color=COL_INK)
    ax.text(7.02, 4.24, "Pond [2] recovers spare memory; Levis et al. [3]\nquestion cost, complexity, and utility.",
            ha="left", va="center", fontsize=16, color=COL_MUTED, linespacing=1.18)

    # Left vertical timescale guide arrow
    ax.annotate("", xy=(0.68, 0.34), xytext=(0.68, 3.48),
                arrowprops=dict(arrowstyle="-|>", color=COL_INK, lw=2.6))
    ax.text(0.42, 3.36, "Coarse", ha="center", va="top", fontsize=16, fontweight="bold", color=COL_MUTED, rotation=90)
    ax.text(0.42, 0.44, "Fine", ha="center", va="bottom", fontsize=16, fontweight="bold", color=COL_CGRR, rotation=90)

    # Three layers (verified against related-work-notes.md and report Secs. 1, 3, 4)
    layers = [
        (2.60, 0.94, COL_CARD, COL_BORDER, COL_INK,
         "Software Page Placement", "OS places hot and cold pages across memory tiers  (Pond [2], TPP [6])",
         "Pages / OS", COL_RR1_LIGHT, COL_INK),
        (1.48, 0.94, COL_CGOF_TINT, "#93C5FD", COL_INK,
         "Host Transport Pacing", "MemChannel [7] paces host apps over a 100 \u00b5s scheduling window",
         "100 \u00b5s window", "#DBEAFE", COL_CGOF),
        (0.18, 1.12, COL_CGRR_TINT, COL_CGRR, COL_CGRR_DARK,
         "Switch Port Arbiter  (This Work)",
         "Admitted requests stay queued until accepted — arbiter picks who waits",
         "Every clock cycle", COL_CGRR, "white"),
    ]
    for y, h, bg, ec, title_col, title, desc, pill_txt, pill_bg, pill_fg in layers:
        lw = 2.4 if "This Work" in title else 1.4
        _rounded_box(ax, 1.05, y, 10.75, h, bg, ec, lw=lw, radius=0.10, zorder=2)
        ax.text(1.30, y + h * 0.68, title, ha="left", va="center",
                fontsize=18, fontweight="bold", color=title_col, zorder=3)
        ax.text(1.30, y + h * 0.28, desc, ha="left", va="center",
                fontsize=16, color=COL_INK if "This Work" in title else COL_MUTED, zorder=3)
        # Right timescale pill
        _rounded_box(ax, 9.15, y + (h - 0.54) / 2, 2.42, 0.54, pill_bg, "none", lw=0, radius=0.08, zorder=3)
        ax.text(10.36, y + h / 2, pill_txt, ha="center", va="center",
                fontsize=16, fontweight="bold", color=pill_fg, zorder=4)

    fig.savefig(OUT_DIR / "time-scales-1.png", dpi=300)
    plt.close(fig)


# =============================================================================
# 3. SLIDE 5: grant-timeline (3 build steps)
# Exact grant order from PDF p.3 Fig. 1(c):
#   3 busy servers (B0, B1, B2) + 1 light server (X) with an 8-request burst
#   Row 1 (RR-1, 1:1): B0 B1 B2 X repeated -> 8 rounds (32 cycles)
#   Row 2 (Credits 2:1): B0 B1 B2 X X repeated -> 4 rounds (20 cycles)
# =============================================================================
def make_grant_timeline():
    # Tile geometry: aligned cycle-by-cycle for cycles 1..20, then compact break + Round 8 for RR-1
    x_start = 2.08
    slot_w = 0.335
    gap = 0.022
    step_x = slot_w + gap
    tile_h = 0.62

    rr1_first20 = ["B0", "B1", "B2", "X"] * 5  # 20 cycles = 5 rounds (only 5 of 8 served)
    rr1_last4 = ["B0", "B1", "B2", "X"]        # Round 8 (burst completes: 8 of 8)
    cred_20 = ["B0", "B1", "B2", "X", "X"] * 4 # 20 cycles = 4 rounds (all 8 served!)

    y_rr1 = 3.50
    y_cred = 1.92
    x_break_center = x_start + 20 * step_x + 0.34
    x_last_start = x_start + 20 * step_x + 0.72

    for step in (1, 2, 3):
        fig = plt.figure(figsize=(12.0, 5.2), dpi=300)
        ax = fig.add_axes([0.0, 0.0, 1.0, 1.0])
        ax.set_xlim(0, 12.0)
        ax.set_ylim(0, 5.2)
        ax.axis("off")

        # Subtitle header
        ax.text(0.20, 4.86, "3 busy servers (B0, B1, B2)  +  1 light server (X) sending an 8-request burst",
                ha="left", va="center", fontsize=18, fontweight="bold", color=COL_INK)

        # --- ROW 1: RR-1 (1:1) ---
        ax.text(0.20, y_rr1 + 0.14, "Round-Robin", ha="left", va="center",
                fontsize=18, fontweight="bold", color=COL_INK)
        ax.text(0.20, y_rr1 - 0.19, "1 turn each (1:1)", ha="left", va="center",
                fontsize=16, color=COL_MUTED)

        for i, host in enumerate(rr1_first20):
            x = x_start + i * step_x
            is_x = (host == "X")
            fc = COL_CGRR if is_x else COL_RR1_LIGHT
            tc = "white" if is_x else COL_INK
            _rounded_box(ax, x, y_rr1 - tile_h / 2, slot_w, tile_h, fc, "white", lw=0.8, radius=0.05, zorder=3)
            ax.text(x + slot_w / 2, y_rr1, host, ha="center", va="center",
                    fontsize=16, fontweight="bold", color=tc, zorder=4)

        # Round labels above Row 1 (R1..R5)
        for r in range(5):
            rx0 = x_start + (r * 4) * step_x
            rx1 = x_start + (r * 4 + 4) * step_x - gap
            ax.plot([rx0 + 0.03, rx1 - 0.03], [y_rr1 + 0.42, y_rr1 + 0.42], color=COL_BORDER, lw=1.4)
            ax.text((rx0 + rx1) / 2, y_rr1 + 0.56, f"R{r + 1}", ha="center", va="center",
                    fontsize=16, color=COL_MUTED)

        # Ellipsis R6-R7
        ax.text(x_break_center, y_rr1, "...", ha="center", va="center",
                fontsize=20, fontweight="bold", color=COL_MUTED)
        ax.text(x_break_center, y_rr1 + 0.56, "R6–7", ha="center", va="center",
                fontsize=16, color=COL_MUTED)

        # Round 8 tiles
        for i, host in enumerate(rr1_last4):
            x = x_last_start + i * step_x
            is_x = (host == "X")
            fc = COL_CGRR if is_x else COL_RR1_LIGHT
            tc = "white" if is_x else COL_INK
            _rounded_box(ax, x, y_rr1 - tile_h / 2, slot_w, tile_h, fc, "white", lw=0.8, radius=0.05, zorder=3)
            ax.text(x + slot_w / 2, y_rr1, host, ha="center", va="center",
                    fontsize=16, fontweight="bold", color=tc, zorder=4)
        rx0 = x_last_start
        rx1 = x_last_start + 4 * step_x - gap
        ax.plot([rx0 + 0.03, rx1 - 0.03], [y_rr1 + 0.42, y_rr1 + 0.42], color=COL_INK, lw=1.6)
        ax.text((rx0 + rx1) / 2, y_rr1 + 0.56, "R8", ha="center", va="center",
                fontsize=16, fontweight="bold", color=COL_INK)

        # Finish badge for RR-1
        x_rr1_end = x_last_start + 3 * step_x + slot_w / 2
        ax.annotate("Done: 8 rounds", xy=(x_rr1_end, y_rr1 - tile_h / 2 - 0.03),
                    xytext=(x_rr1_end - 0.68, y_rr1 - 0.72),
                    ha="center", va="center", fontsize=16, fontweight="bold", color=COL_MUTED,
                    arrowprops=dict(arrowstyle="-|>", color=COL_MUTED, lw=1.6))

        # --- STEP 2+: ROW 2 (2:1 Credits) ---
        if step >= 2:
            ax.text(0.20, y_cred + 0.14, "2:1 Credits", ha="left", va="center",
                    fontsize=18, fontweight="bold", color=COL_CGRR_DARK)
            ax.text(0.20, y_cred - 0.19, "2 for X, 1 for B", ha="left", va="center",
                    fontsize=16, color=COL_CGRR)

            for i, host in enumerate(cred_20):
                x = x_start + i * step_x
                is_x = (host == "X")
                fc = COL_CGRR if is_x else COL_RR1_LIGHT
                tc = "white" if is_x else COL_INK
                _rounded_box(ax, x, y_cred - tile_h / 2, slot_w, tile_h, fc, "white", lw=0.8, radius=0.05, zorder=3)
                ax.text(x + slot_w / 2, y_cred, host, ha="center", va="center",
                        fontsize=16, fontweight="bold", color=tc, zorder=4)

            # Round brackets below Row 2 (R1..R4)
            for r in range(4):
                rx0 = x_start + (r * 5) * step_x
                rx1 = x_start + (r * 5 + 5) * step_x - gap
                ax.plot([rx0 + 0.03, rx1 - 0.03], [y_cred - 0.44, y_cred - 0.44], color=COL_CGRR, lw=1.6)
                ax.text((rx0 + rx1) / 2, y_cred - 0.62, f"Round {r + 1}", ha="center", va="center",
                        fontsize=16, fontweight="bold", color=COL_CGRR_DARK)

            # Vertical aligned finish line at cycle 20
            x_fin = x_start + 20 * step_x - gap / 2
            ax.plot([x_fin, x_fin], [y_cred - 0.42, y_rr1 + 0.40], color=COL_CGRR, ls="--", lw=2.0, zorder=2)

            # Finish badge for 2:1 credits
            _rounded_box(ax, x_fin + 0.18, y_cred - 0.34, 1.88, 0.68, COL_CGRR, COL_CGRR, lw=0, radius=0.08, zorder=4)
            ax.text(x_fin + 1.12, y_cred, "Done: 4 rounds!", ha="center", va="center",
                    fontsize=17, fontweight="bold", color="white", zorder=5)

            # Note on RR-1 status at same cycle
            ax.text(x_fin - 0.10, y_rr1 - 0.58, "RR-1 only 5 / 8 done here", ha="right", va="center",
                    fontsize=16, style="italic", color=COL_CGRR_DARK)

        # --- STEP 3: Callout banner ---
        if step == 3:
            _rounded_box(ax, 1.35, 0.22, 9.30, 0.80, COL_CGRR_TINT, COL_CGRR, lw=2.2, radius=0.10, zorder=4)
            ax.text(6.00, 0.62, "8 rounds  ->  4 rounds     (each extra busy server costs half as much)",
                    ha="center", va="center", fontsize=19, fontweight="bold", color=COL_CGRR_DARK, zorder=5)

        fig.savefig(OUT_DIR / f"grant-timeline-{step}.png", dpi=300)
        plt.close(fig)


# =============================================================================
# 4. SLIDE 7: burst-fct (2 build steps)
# =============================================================================
def make_burst_fct():
    for step in (1, 2):
        fig, ax = plt.subplots(figsize=(12.0, 5.2), dpi=300)
        fig.subplots_adjust(left=0.10, right=0.80, top=0.92, bottom=0.17)

        ax.spines["top"].set_visible(False)
        ax.spines["right"].set_visible(False)
        ax.grid(axis="y", color=COL_GRID, linewidth=1.1)
        ax.set_axisbelow(True)

        ax.set_xlim(0.5, 9.2)
        ax.set_ylim(0, 84)
        ax.set_xticks(BURST_FCT_H)
        ax.set_xticklabels([str(h) for h in BURST_FCT_H], fontsize=17, fontweight="bold")
        ax.set_yticks([0, 20, 40, 60, 80])
        ax.set_yticklabels(["0", "20", "40", "60", "80"], fontsize=17)
        ax.set_xlabel("Number of busy servers (H)  —  16 hosts total, 20 RTL seeds", fontsize=18, fontweight="bold", labelpad=10)
        ax.set_ylabel("Mean burst completion\ntime (cycles)", fontsize=18, fontweight="bold", labelpad=10)

        # RR-1 line (always shown)
        ax.plot(BURST_FCT_H, BURST_FCT_RR1, color=COL_RR1, lw=3.6, marker="D", markersize=11,
                markeredgecolor="#334155", markeredgewidth=1.4, zorder=4)
        for h, y in zip(BURST_FCT_H[:-1], BURST_FCT_RR1[:-1]):
            ax.annotate(f"{y:.1f}", (h, y), xytext=(0, 12), textcoords="offset points",
                        ha="center", fontsize=16, fontweight="bold", color=COL_MUTED)
        ax.annotate("RR-1:  72.56 cycles", (8, 72.56), xytext=(14, 2), textcoords="offset points",
                    ha="left", va="center", fontsize=18, fontweight="bold", color="#334155",
                    annotation_clip=False)

        # CGRR line (step 2)
        if step == 2:
            ax.plot(BURST_FCT_H, BURST_FCT_CGRR, color=COL_CGRR, lw=4.2, marker="^", markersize=13,
                    markeredgecolor=COL_CGRR_DARK, markeredgewidth=1.4, zorder=5)
            for h, y in zip(BURST_FCT_H[:-1], BURST_FCT_CGRR[:-1]):
                ax.annotate(f"{y:.1f}", (h, y), xytext=(0, -24), textcoords="offset points",
                            ha="center", fontsize=16, fontweight="bold", color=COL_CGRR_DARK)
            ax.annotate("CGRR:  38.50 cycles", (8, 38.50), xytext=(14, 0), textcoords="offset points",
                        ha="left", va="center", fontsize=18, fontweight="bold", color=COL_CGRR,
                        annotation_clip=False)

            # Vertical gap arrow at H=8
            ax.annotate("", xy=(8.0, 40.8), xytext=(8.0, 70.2),
                        arrowprops=dict(arrowstyle="<->", color=COL_CGRR, lw=2.8))
            ax.text(8.22, 55.5, f"{BURST_FCT_REDUCTION_H8_PCT:.1f}% lower\n(1.88x faster)",
                    ha="left", va="center", fontsize=18, fontweight="bold", color=COL_CGRR_DARK,
                    bbox=dict(boxstyle="round,pad=0.35", facecolor=COL_CGRR_TINT, edgecolor=COL_CGRR, lw=1.6),
                    clip_on=False)

        fig.savefig(OUT_DIR / f"burst-fct-{step}.png", dpi=300)
        plt.close(fig)


# =============================================================================
# 5. SLIDE 8: hardware-cost (2 build steps)
# =============================================================================
def make_hardware_cost():
    bar_colors = [COL_RR1, COL_FAI10, COL_CGOF, COL_CGRR]
    panels = [
        ("Area (kAU)", "How much silicon", HW_AREA_KAU, 620,
         f"{HW_CGRR_VS_RR1_AREA_PCT}\nvs. RR-1", COL_CGRR_DARK, 490),
        ("Power (mW)", "Energy per second", HW_POWER_MW, 19.6,
         f"{HW_CGRR_VS_RR1_POWER_PCT}\nvs. RR-1", COL_CGRR_DARK, 15.5),
        ("Slowest Path (ns)", "Limits clock speed", HW_PATH_NS, 31.0,
         f"{HW_CGRR_VS_CGOF_PATH_PCT}\nvs. CGOF", COL_CGOF, 16.5),
    ]

    for step in (1, 2):
        fig, axes = plt.subplots(1, 3, figsize=(12.0, 5.2), dpi=300)
        fig.subplots_adjust(left=0.06, right=0.985, top=0.83, bottom=0.14, wspace=0.28)

        n_show = 3 if step == 1 else 4
        xs = [0, 1, 2, 3]

        for ax, (title, subtitle, vals, ymax, badge, badge_col, y_pill) in zip(axes, panels):
            ax.spines["top"].set_visible(False)
            ax.spines["right"].set_visible(False)
            ax.grid(axis="y", color=COL_GRID, linewidth=1.0)
            ax.set_axisbelow(True)
            ax.set_xlim(-0.55, 3.65)
            ax.set_ylim(0, ymax)
            ax.set_xticks(xs)
            ax.set_xticklabels(HW_POLICIES, fontsize=16, fontweight="bold")
            ax.tick_params(axis="y", labelsize=16)

            ax.text(0.5, 1.13, title, transform=ax.transAxes, ha="center", va="bottom",
                    fontsize=19, fontweight="bold", color=COL_INK)
            ax.text(0.5, 1.03, subtitle, transform=ax.transAxes, ha="center", va="bottom",
                    fontsize=16, color=COL_MUTED)

            bars = ax.bar(xs[:n_show], vals[:n_show], width=0.60,
                          color=bar_colors[:n_show], edgecolor="white", linewidth=1.2, zorder=3)
            for idx, (bar, v) in enumerate(zip(bars, vals[:n_show])):
                col = COL_CGRR_DARK if idx == 3 else COL_INK
                ax.text(bar.get_x() + bar.get_width() / 2, v + ymax * 0.018, f"{v:.2f}",
                        ha="center", va="bottom", fontsize=16, fontweight="bold", color=col)

            if step == 2:
                ax.text(3.0, y_pill, badge, ha="center", va="bottom",
                        fontsize=16, fontweight="bold", color=badge_col,
                        bbox=dict(boxstyle="round,pad=0.22", facecolor=COL_CGRR_TINT,
                                  edgecolor=COL_CGRR, lw=1.4))

        fig.savefig(OUT_DIR / f"hardware-cost-{step}.png", dpi=300)
        plt.close(fig)


# =============================================================================
# 6. REPORT CROPS (350 dpi straight from submitted ECE509_Final_Report.pdf)
# =============================================================================
def make_report_crops():
    doc = fitz.open(REPORT_PDF)
    # Coordinates in PDF points (72 pt = 1 inch) measured directly from the 7-page final PDF.
    crops = [
        # (filename, 0-based page, rect(x0, y0, x1, y1))
        ("eq2_formula.png", 2, (312, 407.5, 563, 601)),       # p.3 Eq. (2) + surrounding explanation
        ("table1_n4_trained.png", 3, (313, 60, 563, 180)),   # p.4 Table 1 + caption
        ("fig2_multi_bulk.png", 4, (50, 56, 562, 215)),      # p.5 Fig. 2 (both panels) + caption
        ("fig3_load_sweep.png", 4, (50, 216, 562, 358)),     # p.5 Fig. 3 (both panels) + caption
        ("table2_hardware.png", 4, (50, 358, 298, 486)),     # p.5 Table 2 + caption
        ("table3_h8_metrics.png", 4, (50, 486, 298, 594)),   # p.5 Table 3 + caption
        ("table4_policy_guide.png", 5, (50, 60, 562, 195)),  # p.6 Table 4 + caption
        ("fig4_closed_loop.png", 5, (50, 195, 562, 321)),    # p.6 Fig. 4 + caption
    ]
    for filename, pno, rect in crops:
        page = doc[pno]
        pix = page.get_pixmap(dpi=350, clip=fitz.Rect(*rect))
        pix.save(str(CROP_DIR / filename))
    doc.close()


def main():
    make_port_analogy()
    make_time_scales()
    make_grant_timeline()
    make_burst_fct()
    make_hardware_cost()
    make_report_crops()
    print(f"Generated all figures and report crops under {OUT_DIR}")


if __name__ == "__main__":
    main()
