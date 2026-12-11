"""Build the complete editable ECE 509 presentation deck (gemini-neon).

Run from the repository root:
    python docs/final-presentation/gemini-neon/deck/build_deck.py

Reads:
    - docs/final-presentation/gemini-neon/assets/*.png
    - docs/final-presentation/gemini-neon/assets/report/*.png
    - docs/final-presentation/gemini-neon/script.md (embedded directly into slide notes)

Writes:
    - docs/final-presentation/gemini-neon/deck/ECE509_Final_Presentation.pptx
"""
from __future__ import annotations

from pathlib import Path
import re
from PIL import Image
from pptx import Presentation
from pptx.chart.data import CategoryChartData, XyChartData
from pptx.dml.color import RGBColor
from pptx.enum.chart import XL_CHART_TYPE, XL_DATA_LABEL_POSITION, XL_LEGEND_POSITION, XL_MARKER_STYLE
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.oxml.ns import qn
from pptx.oxml.xmlchemy import OxmlElement
from pptx.util import Inches, Pt

# =============================================================================
# PATHS & DESIGN TOKENS (16:9 widescreen, Arial only, white canvas)
# =============================================================================
BASE_DIR = Path(__file__).resolve().parent.parent
ASSETS_DIR = BASE_DIR / "assets"
REPORT_DIR = ASSETS_DIR / "report"
SCRIPT_PATH = BASE_DIR / "script.md"
OUT_PPTX = Path(__file__).resolve().parent / "ECE509_Final_Presentation.pptx"

FONT_NAME = "Arial"

# Unified colorblind-safe palette (matches assets/make_figures.py)
C_WHITE = RGBColor(0xFF, 0xFF, 0xFF)
C_INK = RGBColor(0x1B, 0x24, 0x30)
C_MUTED = RGBColor(0x4B, 0x58, 0x66)
C_LIGHT_TXT = RGBColor(0x64, 0x74, 0x8B)
C_BORDER = RGBColor(0xCB, 0xD5, 0xE1)
C_GRID = RGBColor(0xE5, 0xEA, 0xF0)
C_CARD = RGBColor(0xF8, 0xFA, 0xFC)

C_CGRR = RGBColor(0xD5, 0x5E, 0x00)       # Burnt orange (hero design, matches report)
C_CGRR_DARK = RGBColor(0x9A, 0x3F, 0x00)
C_CGRR_TINT = RGBColor(0xFF, 0xF3, 0xEB)

C_CGOF = RGBColor(0x00, 0x72, 0xB2)       # Ocean blue (matches report)
C_CGOF_TINT = RGBColor(0xEA, 0xF4, 0xFB)

C_RR1 = RGBColor(0x74, 0x82, 0x90)        # Neutral slate grey
C_RR1_TINT = RGBColor(0xF1, 0xF5, 0xF9)

C_FAI10 = RGBColor(0x6A, 0x4C, 0x8B)      # Distinct plum
C_FAI10_TINT = RGBColor(0xF5, 0xF0, 0xFA)


# =============================================================================
# PARSE SPOKEN NOTES FROM script.md (keeps deck notes 100% synced with script.md)
# =============================================================================
def parse_script_notes(path: Path) -> dict[int, dict]:
    """Return {slide_num: {'speaker': 'Speaker A'|'Speaker B', 'steps': [str, ...]}}."""
    raw = path.read_text(encoding="utf-8").split("## Timing Summary")[0]
    blocks = re.split(r"^## Slide ", raw, flags=re.M)[1:]
    parsed: dict[int, dict] = {}
    for idx, block in enumerate(blocks, start=1):
        header = block.splitlines()[0]
        m = re.search(r"(Speaker [AB])", header)
        speaker = m.group(1) if m else ("Speaker A" if idx <= 6 else "Speaker B")
        steps: list[list[str]] = [[]]
        for line in block.splitlines()[1:]:
            s = line.strip()
            if not s or s.startswith("**Title:") or s.startswith("---") or s.startswith("- **Spoken"):
                continue
            if s == "[CLICK]":
                steps.append([])
                continue
            steps[-1].append(s)
        parsed[idx] = {
            "speaker": speaker,
            "steps": ["\n".join(part) for part in steps],
        }
    return parsed


# =============================================================================
# LOW-LEVEL HELPERS
# =============================================================================
def set_notes(slide, text: str) -> None:
    notes_slide = slide.notes_slide
    tf = notes_slide.notes_text_frame
    tf.clear()
    tf.text = text


def new_slide(prs: Presentation):
    slide = prs.slides.add_slide(prs.slide_layouts[6])  # Blank layout
    bg = slide.background
    fill = bg.fill
    fill.solid()
    fill.fore_color.rgb = C_WHITE
    return slide


def add_rect(slide, left, top, width, height, fill_rgb, line_rgb=None, line_pt=1.25, rounded=True):
    shape_type = MSO_SHAPE.ROUNDED_RECTANGLE if rounded else MSO_SHAPE.RECTANGLE
    shp = slide.shapes.add_shape(shape_type, Inches(left), Inches(top), Inches(width), Inches(height))
    if rounded and shp.adjustments:
        shp.adjustments[0] = 0.06
    shp.fill.solid()
    shp.fill.fore_color.rgb = fill_rgb
    if line_rgb is None:
        shp.line.fill.background()
    else:
        shp.line.color.rgb = line_rgb
        shp.line.width = Pt(line_pt)
    shp.shadow.inherit = False
    return shp


def add_textbox(slide, left, top, width, height, text="", size=20, bold=False, italic=False,
                color=C_INK, align=PP_ALIGN.LEFT, valign=MSO_ANCHOR.TOP, margin=0.04):
    tb = slide.shapes.add_textbox(Inches(left), Inches(top), Inches(width), Inches(height))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.vertical_anchor = valign
    tf.margin_left = Inches(margin)
    tf.margin_right = Inches(margin)
    tf.margin_top = Inches(margin * 0.6)
    tf.margin_bottom = Inches(margin * 0.6)
    p = tf.paragraphs[0]
    p.alignment = align
    run = p.add_run()
    run.text = text
    run.font.name = FONT_NAME
    run.font.size = Pt(size)
    run.font.bold = bold
    run.font.italic = italic
    run.font.color.rgb = color
    return tb


def add_paragraphs(slide, left, top, width, height, items, valign=MSO_ANCHOR.TOP, margin=0.05, space_after=6):
    """items: list of (segments, align) where segments is [(text, size, bold, color), ...]."""
    tb = slide.shapes.add_textbox(Inches(left), Inches(top), Inches(width), Inches(height))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.vertical_anchor = valign
    tf.margin_left = Inches(margin)
    tf.margin_right = Inches(margin)
    tf.margin_top = Inches(margin * 0.5)
    tf.margin_bottom = Inches(margin * 0.5)
    for idx, (segments, align) in enumerate(items):
        p = tf.paragraphs[0] if idx == 0 else tf.add_paragraph()
        p.alignment = align
        p.space_after = Pt(space_after)
        for seg_text, size, bold, color in segments:
            r = p.add_run()
            r.text = seg_text
            r.font.name = FONT_NAME
            r.font.size = Pt(size)
            r.font.bold = bold
            r.font.color.rgb = color
    return tb


def add_title_and_num(slide, title: str, num_label: str = "", title_size: int = 34):
    add_textbox(slide, 0.58, 0.30, 11.95, 0.92, title, size=title_size, bold=True, color=C_INK, margin=0.0)
    if num_label:
        add_textbox(slide, 11.95, 6.98, 0.85, 0.36, num_label, size=16, bold=True,
                    color=C_LIGHT_TXT, align=PP_ALIGN.RIGHT, margin=0.0)


def add_picture_fit(slide, img_path: Path, left, top, max_w, max_h):
    with Image.open(img_path) as im:
        iw, ih = im.size
    aspect = iw / ih
    box_aspect = max_w / max_h
    if aspect >= box_aspect:
        w = max_w
        h = w / aspect
    else:
        h = max_h
        w = h * aspect
    x = left + (max_w - w) / 2.0
    y = top + (max_h - h) / 2.0
    return slide.shapes.add_picture(str(img_path), Inches(x), Inches(y), width=Inches(w), height=Inches(h))


def style_axis(axis, font_pt=16, grid_rgb=None):
    axis.tick_labels.font.name = FONT_NAME
    axis.tick_labels.font.size = Pt(font_pt)
    axis.tick_labels.font.color.rgb = C_INK
    if grid_rgb is not None:
        axis.has_major_gridlines = True
        gl = axis.major_gridlines
        gl.format.line.color.rgb = grid_rgb
        gl.format.line.width = Pt(0.75)


def set_chart_plot_border_none(chart):
    """Remove default grey outer border on chart frame for clean white-canvas look."""
    chart_space = chart._chartSpace
    spPr = chart_space.find(qn("c:spPr"))
    if spPr is None:
        spPr = OxmlElement("c:spPr")
        chart_space.append(spPr)
    ln = spPr.find(qn("a:ln"))
    if ln is None:
        ln = OxmlElement("a:ln")
        spPr.append(ln)
    for child in list(ln):
        ln.remove(child)
    ln.append(OxmlElement("a:noFill"))


def make_note_header(script_data: dict, logical_slide: int, step_idx: int, total_steps: int) -> str:
    info = script_data[logical_slide]
    speaker = info["speaker"]
    step_tag = f" (Step {step_idx}/{total_steps})" if total_steps > 1 else ""
    body = info["steps"][step_idx - 1]
    return f"{speaker} — Slide {logical_slide}{step_tag}\n\n{body}"


# =============================================================================
# BUILD INDIVIDUAL SLIDES
# =============================================================================
def build_slide_1_cover(prs, script_data):
    s = new_slide(prs)
    # Course tag pill
    add_rect(s, 0.72, 0.95, 5.10, 0.56, C_CGOF_TINT, C_CGOF, line_pt=1.0, rounded=True)
    add_textbox(s, 0.72, 0.98, 5.10, 0.50, "ECE 509 / CS 598 HPN   |   Fall 2026",
                size=18, bold=True, color=C_CGOF, align=PP_ALIGN.CENTER, valign=MSO_ANCHOR.MIDDLE, margin=0.0)

    # Main title & subtitle (100% editable)
    add_textbox(s, 0.72, 1.85, 11.80, 1.75,
                "When Does Per-Host Credit Scheduling Help\nat a CXL-Inspired Switch Port?",
                size=40, bold=True, color=C_INK, margin=0.0)
    add_textbox(s, 0.72, 3.68, 11.20, 0.70,
                "An RTL Study of Scheduling and Its Hardware Cost",
                size=24, bold=False, color=C_MUTED, margin=0.0)

    # Clean info card at bottom
    add_rect(s, 0.72, 4.88, 11.88, 1.68, C_CARD, C_BORDER, line_pt=1.2, rounded=True)
    add_paragraphs(s, 1.02, 5.10, 11.30, 1.30, [
        ([("Jay Chiang   &   Daniel Chou", 24, True, C_INK)], PP_ALIGN.LEFT),
        ([("University of Illinois Urbana-Champaign   |   Prof. Radhika Mittal   |   Wednesday, December 9, 2026",
           18, False, C_MUTED)], PP_ALIGN.LEFT),
    ], space_after=10)

    set_notes(s, make_note_header(script_data, 1, 1, 1))


def build_slide_2_analogy(prs, script_data):
    captions = [
        "16 checkout lines, 1 cashier — a group of 8 friends waits until all 8 finish paying.",
        "Same shape in hardware: an arbiter picks 1 request every clock cycle, so a complex rule costs silicon.",
    ]
    for step in (1, 2):
        s = new_slide(prs)
        add_title_and_num(s, "One exit, many lines: who goes next?", "2")
        add_picture_fit(s, ASSETS_DIR / f"port-analogy-{step}.png", 0.66, 1.28, 12.00, 5.20)
        add_textbox(s, 0.66, 6.56, 11.20, 0.56, captions[step - 1],
                    size=20, bold=True, color=C_INK, margin=0.0)
        set_notes(s, make_note_header(script_data, 2, step, 2))


def build_slide_3_motivation(prs, script_data):
    s = new_slide(prs)
    add_title_and_num(s, "Shared memory only pays off if this wait stays short", "3")
    add_picture_fit(s, ASSETS_DIR / "time-scales-1.png", 0.66, 1.28, 12.00, 5.20)
    add_textbox(s, 0.66, 6.60, 11.30, 0.50,
                "Refs: [2] Pond (ASPLOS '23), [3] Levis et al. (HotNets '23), [6] TPP (ASPLOS '23), [7] MemChannel (NSDI '26), [9] CXL-CCL (ICS '26).",
                size=16, bold=False, color=C_MUTED, margin=0.0)
    set_notes(s, make_note_header(script_data, 3, 1, 1))


def build_slide_4_problem(prs, script_data):
    s = new_slide(prs)
    add_title_and_num(s, "Today's two answers fail in opposite ways", "4")

    # Left card: RR-1
    add_rect(s, 0.60, 1.38, 5.82, 4.05, C_CARD, C_RR1, line_pt=1.8, rounded=True)
    add_textbox(s, 0.88, 1.56, 5.30, 0.50, "Round-Robin (RR-1)", size=23, bold=True, color=C_INK, margin=0.0)
    add_textbox(s, 0.88, 2.26, 5.30, 0.70, "17.94 \u2192 72.56 cycles", size=33, bold=True, color=C_RR1, margin=0.0)
    add_paragraphs(s, 0.88, 3.12, 5.25, 2.15, [
        ([("8-request burst as busy servers rise 1 \u2192 8", 20, True, C_INK)], PP_ALIGN.LEFT),
        ([("Smallest, fastest circuit (316.55 kAU, 6.24 ns).", 20, False, C_MUTED)], PP_ALIGN.LEFT),
        ([("Gives each burst only 1 turn per lap.", 20, False, C_MUTED)], PP_ALIGN.LEFT),
    ], space_after=10)

    # Right card: FAI-10 (our reconstruction of FAI-CXL class quotas)
    add_rect(s, 6.90, 1.38, 5.82, 4.05, C_FAI10_TINT, C_FAI10, line_pt=1.8, rounded=True)
    add_textbox(s, 7.18, 1.56, 5.35, 0.50, "FAI-Inspired Baseline (FAI-10)", size=23, bold=True, color=C_FAI10, margin=0.0)
    add_textbox(s, 7.18, 2.26, 5.35, 0.70, "+38.2% area  |  23.84 ns", size=31, bold=True, color=C_FAI10, margin=0.0)
    add_paragraphs(s, 7.18, 3.12, 5.30, 2.15, [
        ([("Follows FAI-CXL [12] 10-turn class quotas.", 20, True, C_INK)], PP_ALIGN.LEFT),
        ([("Our oldest-first design adds 32-bit time stamps.", 20, False, C_MUTED)], PP_ALIGN.LEFT),
        ([("Nearly 4\u00d7 RR-1's slowest path (6.24 \u2192 23.84 ns).", 20, False, C_MUTED)], PP_ALIGN.LEFT),
    ], space_after=10)

    # Bottom driving question
    add_rect(s, 0.60, 5.68, 12.12, 1.06, C_CGRR_TINT, C_CGRR, line_pt=2.0, rounded=True)
    add_textbox(s, 0.85, 5.74, 11.62, 0.94,
                "Our Question: Keep FAI's classifier, divide turns per host — fast bursts near round-robin cost?",
                size=22, bold=True, color=C_CGRR_DARK, align=PP_ALIGN.CENTER, valign=MSO_ANCHOR.MIDDLE, margin=0.0)

    set_notes(s, make_note_header(script_data, 4, 1, 1))


def build_slide_5_credits(prs, script_data):
    captions = [
        "Credits = turns per round (not link flow-control credits). Round-robin needs 8 rounds.",
        "Classifier counts window requests -> 2 credits (light), 1 (busy); trained at 4 hosts, preset at 16.",
        "8 rounds drop to 4 — like weighted round-robin (DRR [16]) with weights set by the classifier.",
    ]
    for step in (1, 2, 3):
        s = new_slide(prs)
        add_title_and_num(s, "Our idea: a small budget of turns per host", "5")
        add_picture_fit(s, ASSETS_DIR / f"grant-timeline-{step}.png", 0.66, 1.28, 12.00, 5.20)
        add_textbox(s, 0.66, 6.56, 11.20, 0.56, captions[step - 1],
                    size=20, bold=True, color=C_INK, margin=0.0)
        set_notes(s, make_note_header(script_data, 5, step, 3))


def build_slide_6_drop_timestamps(prs, script_data):
    for step in (1, 2):
        s = new_slide(prs)
        add_title_and_num(s, "Make it cheap: drop the time stamps", "6")

        # Step 1 card: CGOF (always shown)
        add_rect(s, 0.60, 1.48, 5.55, 3.38, C_CGOF_TINT, C_CGOF, line_pt=1.8, rounded=True)
        add_textbox(s, 0.86, 1.66, 5.10, 0.48, "Step 1: Add 2:1 Credits (CGOF)",
                    size=22, bold=True, color=C_CGOF, margin=0.0)
        add_paragraphs(s, 0.86, 2.34, 5.05, 2.35, [
            ([("2 credits for light hosts, 1 for busy hosts", 20, True, C_INK)], PP_ALIGN.LEFT),
            ([("Still picks oldest waiting request", 20, False, C_MUTED)], PP_ALIGN.LEFT),
            ([("Still needs 32-bit time stamps + 16-way compare", 20, False, C_MUTED)], PP_ALIGN.LEFT),
        ], space_after=12)

        if step == 2:
            # Transition arrow
            arr = s.shapes.add_shape(MSO_SHAPE.RIGHT_ARROW, Inches(6.32), Inches(2.90), Inches(0.68), Inches(0.55))
            arr.fill.solid()
            arr.fill.fore_color.rgb = C_CGRR
            arr.line.fill.background()

            # Step 2 card: CGRR
            add_rect(s, 7.18, 1.48, 5.55, 3.38, C_CGRR_TINT, C_CGRR, line_pt=2.2, rounded=True)
            add_textbox(s, 7.42, 1.66, 5.15, 0.48, "Step 2: Drop Time Stamps (CGRR)",
                        size=22, bold=True, color=C_CGRR_DARK, margin=0.0)
            add_paragraphs(s, 7.42, 2.34, 5.10, 2.35, [
                ([("Keep 2:1 credits + same-cycle refill", 20, True, C_INK)], PP_ALIGN.LEFT),
                ([("Round-robin pointer among credited hosts", 20, False, C_INK)], PP_ALIGN.LEFT),
                ([("Zero time stamps \u2014 cashier walks in order", 20, True, C_CGRR_DARK)], PP_ALIGN.LEFT),
            ], space_after=12)

            # Simple formula box at bottom
            add_rect(s, 0.60, 5.20, 12.13, 1.50, C_CARD, C_BORDER, line_pt=1.6, rounded=True)
            add_paragraphs(s, 0.85, 5.36, 11.63, 1.25, [
                ([("Round-robin:  ~8(H + 1) cycles", 26, True, C_RR1),
                  ("     \u2192     ", 26, True, C_MUTED),
                  ("2:1 Credits:  ~4(H + 2) cycles", 26, True, C_CGRR)], PP_ALIGN.CENTER),
                ([("H = busy servers  |  8 rounds of (H + 1) become 4 rounds of (H + 2): each extra busy server costs half as much.",
                   18, False, C_MUTED)], PP_ALIGN.CENTER),
            ], space_after=8)

        set_notes(s, make_note_header(script_data, 6, step, 2))


def build_slide_7_burst_fct(prs, script_data):
    """Native editable XY scatter-line chart with identical axes across both build frames."""
    h_vals = [1, 2, 4, 8]
    rr1_vals = [17.94, 26.08, 41.98, 72.56]
    cgrr_vals = [13.48, 17.15, 24.37, 38.50]

    for step in (1, 2):
        s = new_slide(prs)
        add_title_and_num(s, "Bursts finish about 2x faster, as predicted", "7")

        # Native editable XY chart on left
        chart_data = XyChartData()
        s_rr1 = chart_data.add_series("RR-1")
        for x, y in zip(h_vals, rr1_vals):
            s_rr1.add_data_point(x, y)
        if step == 2:
            s_cgrr = chart_data.add_series("CGRR")
            for x, y in zip(h_vals, cgrr_vals):
                s_cgrr.add_data_point(x, y)

        chart_shape = s.shapes.add_chart(
            XL_CHART_TYPE.XY_SCATTER_LINES,
            Inches(0.55), Inches(1.42), Inches(8.10), Inches(5.12),
            chart_data,
        )
        chart = chart_shape.chart
        set_chart_plot_border_none(chart)
        chart.has_legend = True
        chart.legend.position = XL_LEGEND_POSITION.TOP
        chart.legend.include_in_layout = False
        chart.legend.font.name = FONT_NAME
        chart.legend.font.size = Pt(17)
        chart.legend.font.bold = True

        # Fixed identical axis bounds across both steps so nothing jumps
        xa = chart.category_axis
        xa.minimum_scale = 0.0
        xa.maximum_scale = 9.0
        xa.major_unit = 1.0
        xa.has_title = True
        xa.axis_title.text_frame.text = "Number of busy servers (H) — 16 hosts, 20 seeds"
        xa.axis_title.text_frame.paragraphs[0].font.name = FONT_NAME
        xa.axis_title.text_frame.paragraphs[0].font.size = Pt(16)
        xa.axis_title.text_frame.paragraphs[0].font.bold = True
        xa.axis_title.text_frame.paragraphs[0].font.color.rgb = C_INK
        style_axis(xa, font_pt=16)

        ya = chart.value_axis
        ya.minimum_scale = 0.0
        ya.maximum_scale = 85.0
        ya.major_unit = 20.0
        ya.has_title = True
        ya.axis_title.text_frame.text = "Mean burst completion time (cycles)"
        ya.axis_title.text_frame.paragraphs[0].font.name = FONT_NAME
        ya.axis_title.text_frame.paragraphs[0].font.size = Pt(16)
        ya.axis_title.text_frame.paragraphs[0].font.bold = True
        ya.axis_title.text_frame.paragraphs[0].font.color.rgb = C_INK
        style_axis(ya, font_pt=16, grid_rgb=C_GRID)

        # Style RR-1 series
        ser0 = chart.series[0]
        ser0.format.line.color.rgb = C_RR1
        ser0.format.line.width = Pt(3.5)
        ser0.marker.style = XL_MARKER_STYLE.DIAMOND
        ser0.marker.size = 10
        ser0.marker.format.fill.solid()
        ser0.marker.format.fill.fore_color.rgb = C_RR1
        ser0.marker.format.line.color.rgb = C_INK
        for pt in ser0.points:
            dl = pt.data_label
            dl.show_value = True
            dl.position = XL_DATA_LABEL_POSITION.ABOVE
            dl.number_format_is_linked = False
            dl.number_format = "0.00"
            dl.font.name = FONT_NAME
            dl.font.size = Pt(16)
            dl.font.bold = True
            dl.font.color.rgb = C_MUTED

        # Style CGRR series on step 2
        if step == 2:
            ser1 = chart.series[1]
            ser1.format.line.color.rgb = C_CGRR
            ser1.format.line.width = Pt(4.0)
            ser1.marker.style = XL_MARKER_STYLE.TRIANGLE
            ser1.marker.size = 11
            ser1.marker.format.fill.solid()
            ser1.marker.format.fill.fore_color.rgb = C_CGRR
            ser1.marker.format.line.color.rgb = C_CGRR_DARK
            for pt in ser1.points:
                dl = pt.data_label
                dl.show_value = True
                dl.position = XL_DATA_LABEL_POSITION.BELOW
                dl.number_format_is_linked = False
                dl.number_format = "0.00"
                dl.font.name = FONT_NAME
                dl.font.size = Pt(16)
                dl.font.bold = True
                dl.font.color.rgb = C_CGRR_DARK

        # Right side callout column (cleanly separates multi-host vs isolated control!)
        if step == 1:
            add_rect(s, 8.85, 1.55, 3.92, 2.20, C_CARD, C_RR1, line_pt=1.8, rounded=True)
            add_paragraphs(s, 9.08, 1.72, 3.48, 1.90, [
                ([("Multi-Host Experiment", 18, True, C_MUTED)], PP_ALIGN.LEFT),
                ([("72.56 cycles", 34, True, C_INK)], PP_ALIGN.LEFT),
                ([("RR-1 at H = 8 busy servers\n(up from 17.94 at H = 1)", 17, False, C_MUTED)], PP_ALIGN.LEFT),
            ], space_after=6)
        else:
            add_rect(s, 8.85, 1.40, 3.92, 2.26, C_CGRR_TINT, C_CGRR, line_pt=2.2, rounded=True)
            add_paragraphs(s, 9.08, 1.54, 3.50, 2.00, [
                ([("Multi-Host (H = 8)", 18, True, C_CGRR_DARK)], PP_ALIGN.LEFT),
                ([("46.9% lower", 34, True, C_CGRR)], PP_ALIGN.LEFT),
                ([("72.56 \u2192 38.50 cycles\n(1.88\u00d7 faster than RR-1)", 18, True, C_INK)], PP_ALIGN.LEFT),
            ], space_after=4)

            add_rect(s, 8.85, 3.86, 3.92, 2.58, C_CGOF_TINT, C_CGOF, line_pt=1.8, rounded=True)
            add_paragraphs(s, 9.08, 4.00, 3.52, 2.34, [
                ([("Isolated Control: Slope Drop", 18, True, C_CGOF)], PP_ALIGN.LEFT),
                ([("53.3% predicted", 22, True, C_INK)], PP_ALIGN.LEFT),
                ([("53.2% measured", 22, True, C_CGOF)], PP_ALIGN.LEFT),
                ([("Extra cycles per busy server", 16, True, C_INK)], PP_ALIGN.LEFT),
                ([("1 light host; 95% CI 52.8\u201353.6%", 16, False, C_MUTED)], PP_ALIGN.LEFT),
            ], space_after=4)

        add_textbox(s, 0.60, 6.66, 11.20, 0.42,
                    "16 hosts, 8-request bursts, 20 matched RTL seeds (classes preset). Source: Report Fig. 2(a), Table 3, Sec. 8.3.",
                    size=16, color=C_MUTED, margin=0.0)
        set_notes(s, make_note_header(script_data, 7, step, 2))


def build_slide_8_hardware(prs, script_data):
    """Three side-by-side native editable bar charts (Area, Power, Slowest Path)."""
    policies = ["RR-1", "FAI-10", "CGOF", "CGRR"]
    bar_colors = [C_RR1, C_FAI10, C_CGOF, C_CGRR]
    panels = [
        ("Area (kAU)", "How much silicon", [316.55, 437.62, 436.77, 336.31], 560.0, 100.0,
         "+6.24% vs. RR-1", "-23.0% vs. CGOF", C_CGRR_TINT, C_CGRR, C_CGRR_DARK),
        ("Power (mW)", "Energy per second", [10.33, 13.76, 13.75, 10.68], 18.0, 4.0,
         "+3.4% vs. RR-1", "-22.3% vs. CGOF", C_CGRR_TINT, C_CGRR, C_CGRR_DARK),
        ("Slowest Path (ns)", "Limits clock speed", [6.24, 23.84, 23.75, 12.35], 30.0, 5.0,
         "-48% vs. CGOF", "Still ~2\u00d7 RR-1 (6.24 ns)", C_CGOF_TINT, C_CGOF, C_CGOF),
    ]

    for step in (1, 2):
        s = new_slide(prs)
        add_title_and_num(s, "...at close to round-robin cost", "8")

        for idx, (title, sub, vals, ymax, ystep, badge1, badge2, b_bg, b_ec, b_fg) in enumerate(panels):
            x_left = 0.50 + idx * 4.18
            w_col = 3.98

            # Panel title + plain-word subtitle
            add_textbox(s, x_left, 1.24, w_col, 0.42, title, size=22, bold=True,
                        color=C_INK, align=PP_ALIGN.CENTER, margin=0.0)
            add_textbox(s, x_left, 1.62, w_col, 0.34, sub, size=16, bold=False,
                        color=C_MUTED, align=PP_ALIGN.CENTER, margin=0.0)

            # Native editable column chart
            cdata = CategoryChartData()
            cdata.categories = policies
            series_vals = vals if step == 2 else [vals[0], vals[1], vals[2], None]
            cdata.add_series(title, series_vals)

            cshape = s.shapes.add_chart(
                XL_CHART_TYPE.COLUMN_CLUSTERED,
                Inches(x_left), Inches(1.98), Inches(w_col), Inches(3.75),
                cdata,
            )
            chart = cshape.chart
            set_chart_plot_border_none(chart)
            chart.has_title = False
            chart.has_legend = False
            chart.plots[0].gap_width = 45

            xa = chart.category_axis
            style_axis(xa, font_pt=16)
            xa.tick_labels.font.bold = True

            ya = chart.value_axis
            ya.minimum_scale = 0.0
            ya.maximum_scale = ymax
            ya.major_unit = ystep
            style_axis(ya, font_pt=16, grid_rgb=C_GRID)

            ser = chart.series[0]
            ser.has_data_labels = True
            ser.data_labels.show_value = True
            ser.data_labels.position = XL_DATA_LABEL_POSITION.OUTSIDE_END
            ser.data_labels.number_format_is_linked = False
            ser.data_labels.number_format = "0.00"
            ser.data_labels.font.name = FONT_NAME
            ser.data_labels.font.size = Pt(16)
            ser.data_labels.font.bold = True
            ser.data_labels.font.color.rgb = C_INK

            n_bars = 4 if step == 2 else 3
            for b_i in range(n_bars):
                pt = ser.points[b_i]
                pt.format.fill.solid()
                pt.format.fill.fore_color.rgb = bar_colors[b_i]
                pt.format.line.fill.background()
                if b_i == 3:
                    pt.data_label.font.name = FONT_NAME
                    pt.data_label.font.size = Pt(16)
                    pt.data_label.font.bold = True
                    pt.data_label.font.color.rgb = C_CGRR_DARK

            # Step 2 callout pill below each chart
            if step == 2:
                add_rect(s, x_left + 0.08, 5.78, w_col - 0.16, 0.78, b_bg, b_ec, line_pt=1.6, rounded=True)
                add_paragraphs(s, x_left + 0.12, 5.82, w_col - 0.24, 0.70, [
                    ([(badge1, 18, True, b_fg)], PP_ALIGN.CENTER),
                    ([(badge2, 16, False, C_INK)], PP_ALIGN.CENTER),
                ], valign=MSO_ANCHOR.MIDDLE, margin=0.0, space_after=2)

        add_textbox(s, 0.58, 6.66, 11.40, 0.42,
                    "16 hosts, whole switch incl. 16-entry FIFOs, 32 nm SAED32 pre-layout (25 ns clock; zero-delay activity power). Source: Report Table 2.",
                    size=16, color=C_MUTED, margin=0.0)
        set_notes(s, make_note_header(script_data, 8, step, 2))


def build_slide_9_map(prs, script_data):
    s = new_slide(prs)
    add_title_and_num(s, "When does it help, and when doesn't it?", "9")

    rows = [
        ("CGRR", C_CGRR, C_CGRR_TINT,
         "Several busy servers\n+ latency targets",
         "4-busy-host sweep: meets both latency targets to port capacity (0.806).",
         "2.0x RR-1 allowable busy load (20-seed mean); 2.7x at >=18/20 seeds passing."),
        ("RR-1", C_RR1, C_CARD,
         "One busy server\nor tightest clock",
         "Smallest, fastest circuit (316.55 kAU, 6.24 ns) and shortest busy-server stalls.",
         "Where CGRR loses: -7.7% weighted speedup vs. RR-1 at (H = 1, Tcomp = 40)."),
        ("FAI-10", C_FAI10, C_FAI10_TINT,
         "Rare, isolated bursts\nonly",
         "Fastest lone bursts (15.01 cycles at H = 8) and top speedup at long compute (Tcomp = 300).",
         "Drops 37.0% weighted speedup on quick bursts; only 50–70% of seeds pass at high load."),
    ]

    for i, (pol, col, tint, sit, line1, line2) in enumerate(rows):
        y = 1.40 + i * 1.66
        add_rect(s, 0.60, y, 12.12, 1.48, tint, col, line_pt=1.8, rounded=True)
        # Policy pill
        add_rect(s, 0.80, y + 0.34, 1.75, 0.80, col, None, rounded=True)
        add_textbox(s, 0.80, y + 0.36, 1.75, 0.76, pol, size=24, bold=True,
                    color=C_WHITE, align=PP_ALIGN.CENTER, valign=MSO_ANCHOR.MIDDLE, margin=0.0)
        # Situation column
        add_textbox(s, 2.74, y + 0.16, 2.85, 1.16, sit, size=20, bold=True,
                    color=C_INK, valign=MSO_ANCHOR.MIDDLE, margin=0.04)
        # Evidence & caveats column
        add_paragraphs(s, 5.75, y + 0.12, 6.80, 1.24, [
            ([(line1, 18, True, C_INK)], PP_ALIGN.LEFT),
            ([(line2, 17, False, C_MUTED)], PP_ALIGN.LEFT),
        ], valign=MSO_ANCHOR.MIDDLE, margin=0.02, space_after=6)

    add_textbox(s, 0.60, 6.50, 11.30, 0.50,
                "Note: CGOF beats RR-1 across all 5 closed-loop settings (+4.3% to +24.5%) but pays +38.0% area and 23.75 ns path (Report Table 4).",
                size=16, color=C_MUTED, margin=0.0)
    set_notes(s, make_note_header(script_data, 9, 1, 1))


def build_slide_10_takeaway(prs, script_data):
    s = new_slide(prs)
    add_title_and_num(s, "Takeaway", "10")

    # Main answer sentence
    add_rect(s, 0.60, 1.32, 12.12, 1.72, C_CGRR_TINT, C_CGRR, line_pt=2.2, rounded=True)
    add_textbox(s, 0.88, 1.44, 11.56, 1.48,
                "Per-host 2:1 credits pay off when multiple busy servers compete under latency targets; "
                "round-robin suffices with one busy server; FAI-10's long turns win only on rare, isolated bursts.",
                size=22, bold=True, color=C_INK, valign=MSO_ANCHOR.MIDDLE, margin=0.0)

    # 3 Headline numbers
    cards = [
        ("~2\u00d7 faster", "72.56 \u2192 38.50 cycles", "8 busy servers (multi-host)", C_CGRR, C_CGRR_TINT),
        ("+6.24% area", "+3.4% power vs. RR-1", "16-host whole switch", C_INK, C_CARD),
        ("~1/2 path", "23.75 \u2192 12.35 ns (-48%)", "vs. CGOF (still ~2\u00d7 RR-1)", C_CGOF, C_CGOF_TINT),
    ]
    for i, (big, mid, sub, col, tint) in enumerate(cards):
        x = 0.60 + i * 4.12
        add_rect(s, x, 3.32, 3.88, 2.02, tint, col, line_pt=1.8, rounded=True)
        add_paragraphs(s, x + 0.16, 3.46, 3.56, 1.76, [
            ([(big, 34, True, col)], PP_ALIGN.CENTER),
            ([(mid, 19, True, C_INK)], PP_ALIGN.CENTER),
            ([(sub, 16, False, C_MUTED)], PP_ALIGN.CENTER),
        ], valign=MSO_ANCHOR.MIDDLE, margin=0.0, space_after=6)

    # Honest limits bar
    add_rect(s, 0.60, 5.62, 12.12, 1.08, C_CARD, C_BORDER, line_pt=1.4, rounded=True)
    add_paragraphs(s, 0.84, 5.72, 11.64, 0.90, [
        ([("Key limits: ", 18, True, C_INK),
          ("16-host tests used preset server classes (dynamic classifier training shown at 4 hosts); "
           "hardware metrics are pre-layout; omits CXL framing and DRAM timing.", 18, False, C_MUTED)], PP_ALIGN.LEFT),
    ], valign=MSO_ANCHOR.MIDDLE, margin=0.0, space_after=0)

    set_notes(s, make_note_header(script_data, 10, 1, 1))


def build_slide_11_ai_use(prs, script_data):
    s = new_slide(prs)
    add_title_and_num(s, "AI Use Acknowledgment", "11")

    # Left card: Project & Final Report
    add_rect(s, 0.60, 1.40, 5.88, 3.92, C_CARD, C_BORDER, line_pt=1.6, rounded=True)
    add_textbox(s, 0.88, 1.60, 5.32, 0.48, "Project & Submitted Report", size=24, bold=True, color=C_INK, margin=0.0)
    add_paragraphs(s, 0.88, 2.22, 5.32, 2.95, [
        ([("Claude Code (RTL Agent Team): ", 18, True, C_INK),
          ("assisted RTL implementation and verification scripts.", 18, False, C_MUTED)], PP_ALIGN.LEFT),
        ([("Codex: ", 18, True, C_INK),
          ("assisted orchestration, experiment organization, independent review, and report edits.", 18, False, C_MUTED)], PP_ALIGN.LEFT),
        ([("All results come from our own RTL simulations and synthesis runs, verified against raw outputs.", 17, True, C_CGOF)], PP_ALIGN.LEFT),
    ], space_after=12)

    # Right card: This Presentation
    add_rect(s, 6.84, 1.40, 5.88, 3.92, C_CGOF_TINT, C_CGOF, line_pt=1.6, rounded=True)
    add_textbox(s, 7.12, 1.60, 5.32, 0.48, "This Presentation (gemini-neon)", size=24, bold=True, color=C_CGOF, margin=0.0)
    add_paragraphs(s, 7.12, 2.22, 5.32, 2.95, [
        ([("Grok: ", 18, True, C_INK),
          ("assisted the presentation outline.", 18, False, C_MUTED)], PP_ALIGN.LEFT),
        ([("Antigravity (Gemini 4 Neon): ", 18, True, C_INK),
          ("implemented this edition's figures, script, Q&A notes, and slides.", 18, False, C_MUTED)], PP_ALIGN.LEFT),
        ([("Codex (coordinator): ", 18, True, C_INK),
          ("checked paper citations, data consistency, and deliverables.", 18, False, C_MUTED)], PP_ALIGN.LEFT),
    ], space_after=12)

    # Bottom ownership bar (present tense; no false rehearsal/check claim)
    add_rect(s, 0.60, 5.60, 12.12, 1.12, C_CGRR_TINT, C_CGRR, line_pt=2.0, rounded=True)
    add_paragraphs(s, 0.86, 5.70, 11.60, 0.92, [
        ([("Team Ownership: ", 19, True, C_CGRR_DARK),
          ("Jay Chiang and Daniel Chou own all results, accuracy, and final personal review before delivery. "
           "Prompts and AI outputs are archived in the repository.", 18, False, C_INK)], PP_ALIGN.LEFT),
    ], valign=MSO_ANCHOR.MIDDLE, margin=0.0, space_after=0)

    full_record = (
        "\n\n--- Full AI Attribution Record (Reference for Q&A / Course Log) ---\n"
        "• Project RTL & Verification (docs/DEVELOPMENT_REPORT.md): Claude Code with RTL Agent Team "
        "assisted RTL implementation and verification scripts; Codex assisted orchestration, independent review, "
        "experiment organization, and report editing.\n"
        "• Submitted Final Report (p. 6): Acknowledged AI assistance on verification scripts, experiment organization, "
        "and report editing; all numbers came from the team's own RTL simulations and synthesis runs.\n"
        "• Presentation: Grok assisted the outline; Antigravity (Gemini 4 Neon) implemented this independent edition "
        "(figures, timed script, Q&A crib sheet, editable PPTX); coordinating Codex checked sources and deliverables.\n"
        "• Team status: Jay Chiang and Daniel Chou own all results and accuracy; live rehearsal and final personal "
        "review of these slides are still to come."
    )
    set_notes(s, make_note_header(script_data, 11, 1, 1) + full_record)


def build_closing_qa_slide(prs):
    """Closing hold slide left on screen during Q&A — NO spoken text (actual pause before backups)."""
    s = new_slide(prs)
    add_textbox(s, 0.60, 0.62, 12.12, 0.90, "Questions?", size=44, bold=True,
                color=C_INK, align=PP_ALIGN.CENTER, margin=0.0)
    add_rect(s, 0.60, 1.72, 12.12, 1.48, C_CARD, C_BORDER, line_pt=1.5, rounded=True)
    add_textbox(s, 0.90, 1.84, 11.52, 1.24,
                "Per-host 2:1 credits pay off when multiple busy servers compete under latency targets; "
                "round-robin suffices with one busy server; FAI-10's long turns win only on rare, isolated bursts.",
                size=21, bold=True, color=C_INK, align=PP_ALIGN.CENTER, valign=MSO_ANCHOR.MIDDLE, margin=0.0)

    cards = [
        ("~2\u00d7 faster bursts", "72.56 \u2192 38.50 cycles", "at H = 8 busy servers (-46.9%)", C_CGRR, C_CGRR_TINT),
        ("+6.24% silicon area", "+3.4% power vs. RR-1", "16-host full switch (pre-layout)", C_INK, C_CARD),
        ("~1/2 slowest path", "23.75 \u2192 12.35 ns (-48%)", "vs. CGOF (still ~2\u00d7 RR-1)", C_CGOF, C_CGOF_TINT),
    ]
    for i, (big, mid, sub, col, tint) in enumerate(cards):
        x = 0.60 + i * 4.12
        add_rect(s, x, 3.55, 3.88, 2.25, tint, col, line_pt=2.0, rounded=True)
        add_paragraphs(s, x + 0.14, 3.72, 3.60, 1.92, [
            ([(big, 28, True, col)], PP_ALIGN.CENTER),
            ([(mid, 20, True, C_INK)], PP_ALIGN.CENTER),
            ([(sub, 16, False, C_MUTED)], PP_ALIGN.CENTER),
        ], valign=MSO_ANCHOR.MIDDLE, margin=0.0, space_after=8)

    add_textbox(s, 0.60, 6.42, 12.12, 0.45,
                "Jay Chiang & Daniel Chou   |   ECE 509 / CS 598 HPN   |   December 9, 2026",
                size=18, color=C_MUTED, align=PP_ALIGN.CENTER, margin=0.0)
    set_notes(s, "PAUSE — Leave this slide on screen during the 3-minute Q&A period. Backup slides B1–B7 follow the divider.")


def build_backup_divider(prs):
    s = new_slide(prs)
    add_textbox(s, 0.72, 0.68, 11.88, 0.82, "Backup Slides (Q&A Reference)", size=38, bold=True, color=C_INK, margin=0.0)
    index_items = [
        ("B1", "Why 2:1 and not a larger ratio?  (Equation 2 & trade-off)"),
        ("B2", "FAI-10 is faster at H = 8. Why not use it?  (Table 3 & reliability)"),
        ("B3", "Classes were preset at 16 hosts. Would the real classifier agree?  (Table 1 & share audit)"),
        ("B4", "Why does CGRR lose at (1, 40)?  (Figure 4 closed-loop analysis)"),
        ("B5", "Is 40 MHz too slow? Was it laid out?  (Table 2 & synthesis scope)"),
        ("B6", "Where is the latency-target data?  (Figure 3 load sweep, both criteria)"),
        ("B7", "Isn't this just weighted round-robin?  (Figure 2 & DRR comparison)"),
    ]
    add_rect(s, 0.72, 1.72, 11.88, 5.10, C_CARD, C_BORDER, line_pt=1.4, rounded=True)
    paras = []
    for code, desc in index_items:
        paras.append(([(f"{code}   ", 20, True, C_CGRR), (desc, 20, False, C_INK)], PP_ALIGN.LEFT))
    add_paragraphs(s, 1.05, 1.98, 11.20, 4.60, paras, space_after=14)
    set_notes(s, "Backup divider — jump to B1–B7 during Q&A as needed.")


def build_backup_slides(prs):
    backups = [
        ("B1", "Why 2:1 and not a larger ratio?", "eq2_formula.png",
         "Larger w lowers burst slope further, but busy servers wait up to w times longer per active light server.",
         "We kept small 2:1 rounds (scaling 2:1 -> 4:2 -> 10:5 worsened P99 and stall). w > 2 was not built in RTL. (Report p. 3, Sec. 6.2 & 6.4)",
         None),
        ("B2", "FAI-10 is faster at H = 8. Why not use it?", "table3_h8_metrics.png",
         "FAI-10's 10-turn HP class drains rare isolated bursts fast (15.01 cyc), but stalls bursts when they return quickly (-37.0% at (1, 40)).",
         "In the separate high-load sweep, only 50–70% of seeds meet both targets at >= 0.70 load; circuit is +38.2% larger with 23.84 ns path. (Report pp. 5–6)",
         None),
        ("B3", "Classes were preset at 16 hosts. Would the real classifier agree?", "table1_n4_trained.png",
         "Dynamic 10M-cycle training was verified at 4 hosts (Table 1); 16-host runs (8k–20k cycles) preset classes to isolate grant rules.",
         "At 16 hosts (limits 1.875% / 6.25%): CGRR light shares stay 2.30–5.63% (below 6.25%), but exceed 1.875% in closed-loop; CGOF busy shares dip to 3.70%/5.38%. (Report p. 6, Sec. 9)",
         None),
        ("B4", "Why does CGRR lose at (H = 1, Tcomp = 40)?", "fig4_closed_loop.png",
         "Focus on the orange CGRR bar at (1, 40): -7.7% weighted speedup vs. RR-1 (separate from FAI-10's much larger -37.0% drop).",
         "15 light apps wake with 2 credits and postpone refills for draining bursts, doubling the lone busy host's share (17.2% vs. 8.5%). CGOF's age order avoids this. (Report p. 6, Sec. 8.5)",
         "CGRR = -7.7% (orange bar at H=1, Tcomp=40)"),
        ("B5", "Is 40 MHz too slow? Was it laid out?", "table2_hardware.png",
         "We synthesized all designs at a relaxed 25 ns clock (40 MHz) in 32 nm SAED32 so slow time-stamped designs meet timing for clean path comparison.",
         "All results are pre-layout (no placement, clock-tree synthesis, or routing parasitics; zero-delay SAIF power). Pipelining helps production clock rates. (Report pp. 4–6, Sec. 7 & 9)",
         None),
        ("B6", "Where is the latency-target (SLO) load sweep data?", "fig3_load_sweep.png",
         "4 busy + 12 light hosts (90% ready), joint targets P99 <= 40 & FCT P99 <= 48 cycles; port capacity = 0.806 busy offered load.",
         "Both criteria met to capacity by CGRR: 2.0x RR-1 allowable load on 20-seed mean (0.806 vs. 0.40) and 2.7x at >=18/20 seeds passing (0.806 vs. 0.30). (Report p. 5, Sec. 8.4)",
         None),
        ("B7", "Isn't this just weighted round-robin?", "fig2_multi_bulk.png",
         "Yes — CGRR is close to weighted round-robin (and DRR's per-queue quantum [16]), simplified by equal cache-line sizes (no byte/deficit counters).",
         "Weights come dynamically from the rate classifier; our contribution is the apples-to-apples cycle-level RTL + full-switch silicon cost comparison. (Report p. 2 Sec. 4, p. 5 Fig. 2)",
         None),
    ]

    for code, q_title, crop_name, ans1, ans2, highlight_badge in backups:
        s = new_slide(prs)
        add_title_and_num(s, q_title, code, title_size=28)
        # Report crop cleanly framed in middle
        add_picture_fit(s, REPORT_DIR / crop_name, 0.58, 1.15, 12.16, 4.05)

        if highlight_badge:
            # Explicit pointer badge on B4 aligned under (H=1, Tcomp=40) so audience sees CGRR's -7.7% vs FAI-10's -37.0%
            add_rect(s, 2.20, 4.78, 5.50, 0.44, C_CGRR_TINT, C_CGRR, line_pt=1.8, rounded=True)
            add_textbox(s, 2.28, 4.80, 5.34, 0.40, highlight_badge, size=16, bold=True,
                        color=C_CGRR_DARK, align=PP_ALIGN.CENTER, valign=MSO_ANCHOR.MIDDLE, margin=0.0)

        # Crisp 2-line editable answer box at bottom
        add_rect(s, 0.58, 5.34, 12.16, 1.56, C_CARD, C_BORDER, line_pt=1.4, rounded=True)
        add_paragraphs(s, 0.80, 5.44, 11.72, 1.38, [
            ([(ans1, 17, True, C_INK)], PP_ALIGN.LEFT),
            ([(ans2, 16, False, C_MUTED)], PP_ALIGN.LEFT),
        ], valign=MSO_ANCHOR.MIDDLE, margin=0.0, space_after=6)

        set_notes(s, f"Backup {code} — {q_title}\n\n{ans1}\n{ans2}")


def main():
    script_data = parse_script_notes(SCRIPT_PATH)
    assert len(script_data) == 11, f"Expected 11 slides in script.md, got {len(script_data)}"

    prs = Presentation()
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)

    build_slide_1_cover(prs, script_data)
    build_slide_2_analogy(prs, script_data)
    build_slide_3_motivation(prs, script_data)
    build_slide_4_problem(prs, script_data)
    build_slide_5_credits(prs, script_data)
    build_slide_6_drop_timestamps(prs, script_data)
    build_slide_7_burst_fct(prs, script_data)
    build_slide_8_hardware(prs, script_data)
    build_slide_9_map(prs, script_data)
    build_slide_10_takeaway(prs, script_data)
    build_slide_11_ai_use(prs, script_data)
    build_closing_qa_slide(prs)
    build_backup_divider(prs)
    build_backup_slides(prs)

    OUT_PPTX.parent.mkdir(parents=True, exist_ok=True)
    prs.save(str(OUT_PPTX))
    print(f"Saved {len(prs.slides)} physical slides to {OUT_PPTX}")


if __name__ == "__main__":
    main()
