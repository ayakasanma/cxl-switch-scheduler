"""Build the merged ECE 509 / CS 598 HPN final presentation deck (.pptx).

Run from repository root:
    python docs/final-presentation/merged/build_deck.py

Outputs:
    docs/final-presentation/merged/ECE509_Final_Presentation_Merged.pptx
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
# PATHS & DESIGN SYSTEM (16:9 widescreen, UIUC ECE academic styling, Arial)
# =============================================================================
HERE = Path(__file__).resolve().parent
ASSETS_DIR = HERE / "assets"
SCRIPT_PATH = HERE.parent / "merged-script.md"
OUT_PPTX = HERE / "ECE509_Final_Presentation_Merged.pptx"

FONT = "Arial"

# Core Palette — Deep Navy academic anchor + colorblind-safe policy semantics
C_NAVY = RGBColor(0x13, 0x29, 0x4B)
C_NAVY_CARD = RGBColor(0x1C, 0x3A, 0x63)
C_NAVY_LINE = RGBColor(0x3B, 0x5B, 0x8C)
C_ICE = RGBColor(0xCB, 0xD5, 0xE1)
C_ON_DARK = RGBColor(0xF1, 0xF5, 0xF9)

C_WHITE = RGBColor(0xFF, 0xFF, 0xFF)
C_INK = RGBColor(0x1E, 0x29, 0x3B)
C_MUTED = RGBColor(0x47, 0x55, 0x69)
C_SUBTLE = RGBColor(0x64, 0x74, 0x8B)
C_CARD = RGBColor(0xF8, 0xFA, 0xFC)
C_BORDER = RGBColor(0xCB, 0xD5, 0xE1)
C_GRID = RGBColor(0xE2, 0xE8, 0xF0)

# Semantic policy colors (consistent across every chart, table, and diagram)
C_CGRR = RGBColor(0xD5, 0x5E, 0x00)       # Burnt orange (hero design)
C_CGRR_DARK = RGBColor(0x9A, 0x3F, 0x00)
C_CGRR_TINT = RGBColor(0xFF, 0xF4, 0xEC)

C_CGOF = RGBColor(0x00, 0x72, 0xB2)       # Ocean blue
C_CGOF_TINT = RGBColor(0xED, 0xF5, 0xFA)

C_RR1 = RGBColor(0x64, 0x74, 0x8B)        # Slate gray
C_RR10 = RGBColor(0x94, 0xA3, 0xB8)       # Light slate
C_RR_TINT = RGBColor(0xF1, 0xF5, 0xF9)

C_FAI = RGBColor(0x6D, 0x4C, 0x8C)        # Muted plum
C_FAI_TINT = RGBColor(0xF5, 0xF1, 0xFA)

C_FCFS = RGBColor(0x9E, 0x5A, 0x7B)       # Muted mauve (4-host baseline only)
C_BLISS = RGBColor(0xB4, 0x8A, 0x3E)      # Muted ochre (4-host baseline only)
C_CGRR_TS = RGBColor(0xE0, 0x8E, 0x45)    # Light orange (ablation intermediate)


# =============================================================================
# SCRIPT LOADER
# =============================================================================
def load_speaker_notes() -> dict[int, tuple[str, str]]:
    """Parse slide speaker & blockquote text from merged-script.md."""
    text = SCRIPT_PATH.read_text(encoding="utf-8")
    notes: dict[int, tuple[str, str]] = {}
    for block in re.split(r"(?=^### \d+\.)", text, flags=re.M)[1:]:
        m = re.search(r"^### (\d+)\..+? \| ([AB]) \|", block, re.M)
        if not m:
            continue
        num = int(m.group(1))
        who = "Speaker A (Yun-Chi)" if m.group(2) == "A" else "Speaker B (Jay)"
        q = re.findall(r"^> (.+)$", block, re.M)
        if q:
            notes[num] = (who, q[0])
    return notes


# =============================================================================
# LOW-LEVEL PPTX HELPERS
# =============================================================================
def set_slide_bg(slide, color: RGBColor) -> None:
    bg = slide.background
    fill = bg.fill
    fill.solid()
    fill.fore_color.rgb = color


def set_notes(slide, text: str) -> None:
    ns = slide.notes_slide
    tf = ns.notes_text_frame
    tf.text = text


def add_box(
    slide, x: float, y: float, w: float, h: float,
    fill: RGBColor | None = None,
    border: RGBColor | None = None,
    border_pt: float = 0.85,
    rounded: bool = False,
    radius: float = 0.06,
):
    stype = MSO_SHAPE.ROUNDED_RECTANGLE if rounded else MSO_SHAPE.RECTANGLE
    shp = slide.shapes.add_shape(stype, Inches(x), Inches(y), Inches(w), Inches(h))
    if rounded:
        shp.adjustments[0] = radius
    if fill is not None:
        shp.fill.solid()
        shp.fill.fore_color.rgb = fill
    else:
        shp.fill.background()
    if border is not None:
        shp.line.color.rgb = border
        shp.line.width = Pt(border_pt)
    else:
        shp.line.fill.background()
    shp.shadow.inherit = False
    return shp


def add_text(
    slide, x: float, y: float, w: float, h: float,
    text: str,
    size: float = 14,
    bold: bool = False,
    italic: bool = False,
    color: RGBColor = C_INK,
    align=PP_ALIGN.LEFT,
    valign=MSO_ANCHOR.TOP,
    margin: float = 0.0,
    line_spacing: float | None = None,
):
    tb = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.vertical_anchor = valign
    tf.margin_left = Inches(margin)
    tf.margin_right = Inches(margin)
    tf.margin_top = Inches(margin)
    tf.margin_bottom = Inches(margin)
    lines = text.split("\n")
    for idx, ln in enumerate(lines):
        p = tf.paragraphs[0] if idx == 0 else tf.add_paragraph()
        p.alignment = align
        if line_spacing is not None:
            p.line_spacing = line_spacing
        r = p.add_run()
        r.text = ln
        r.font.name = FONT
        r.font.size = Pt(size)
        r.font.bold = bold
        r.font.italic = italic
        r.font.color.rgb = color
    return tb


def add_rich_bullets(
    slide, x: float, y: float, w: float, h: float,
    items: list[tuple[str, str]],
    size: float = 13.0,
    lead_color: RGBColor = C_NAVY,
    body_color: RGBColor = C_INK,
    space_after: float = 6,
    line_spacing: float = 1.16,
    valign=MSO_ANCHOR.TOP,
):
    tb = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.vertical_anchor = valign
    tf.margin_left = Inches(0)
    tf.margin_right = Inches(0)
    tf.margin_top = Inches(0)
    tf.margin_bottom = Inches(0)
    for idx, (lead, body) in enumerate(items):
        p = tf.paragraphs[0] if idx == 0 else tf.add_paragraph()
        p.space_after = Pt(space_after if idx < len(items) - 1 else 0)
        p.line_spacing = line_spacing
        if lead:
            r1 = p.add_run()
            r1.text = lead + " "
            r1.font.name = FONT
            r1.font.size = Pt(size)
            r1.font.bold = True
            r1.font.color.rgb = lead_color
        r2 = p.add_run()
        r2.text = body
        r2.font.name = FONT
        r2.font.size = Pt(size)
        r2.font.bold = False
        r2.font.color.rgb = body_color
    return tb


def add_arrow_right(slide, x: float, y: float, w: float, h: float, color: RGBColor = C_MUTED):
    shp = slide.shapes.add_shape(MSO_SHAPE.RIGHT_ARROW, Inches(x), Inches(y), Inches(w), Inches(h))
    shp.fill.solid()
    shp.fill.fore_color.rgb = color
    shp.line.fill.background()
    shp.shadow.inherit = False
    return shp


def add_arrow_left(slide, x: float, y: float, w: float, h: float, color: RGBColor = C_SUBTLE):
    shp = slide.shapes.add_shape(MSO_SHAPE.LEFT_ARROW, Inches(x), Inches(y), Inches(w), Inches(h))
    shp.fill.solid()
    shp.fill.fore_color.rgb = color
    shp.line.fill.background()
    shp.shadow.inherit = False
    return shp


def add_line(slide, x1: float, y1: float, x2: float, y2: float, color: RGBColor = C_BORDER, width_pt: float = 1.0):
    connector = slide.shapes.add_connector(1, Inches(x1), Inches(y1), Inches(x2), Inches(y2))
    connector.line.color.rgb = color
    connector.line.width = Pt(width_pt)
    return connector


def add_image_fit(slide, path: Path, x: float, y: float, max_w: float, max_h: float, center_x: bool = True):
    with Image.open(path) as im:
        iw, ih = im.size
    ratio = min(max_w / iw, max_h / ih)
    w = iw * ratio
    h = ih * ratio
    px = x + (max_w - w) / 2.0 if center_x else x
    py = y + (max_h - h) / 2.0
    return slide.shapes.add_picture(str(path), Inches(px), Inches(py), width=Inches(w), height=Inches(h))


def set_cell_margins(cell, l=0.10, r=0.10, t=0.06, b=0.06):
    cell.margin_left = Inches(l)
    cell.margin_right = Inches(r)
    cell.margin_top = Inches(t)
    cell.margin_bottom = Inches(b)
    cell.vertical_anchor = MSO_ANCHOR.MIDDLE


def set_cell_border(cell, color_hex: str = "CBD5E1", sz: str = "6350", sides=("lnB",)):
    tcPr = cell._tc.get_or_add_tcPr()
    for tag in ("lnL", "lnR", "lnT", "lnB"):
        old = tcPr.find(qn(f"a:{tag}"))
        if old is not None:
            tcPr.remove(old)
        ln = OxmlElement(f"a:{tag}")
        if tag in sides:
            ln.set("w", sz)
            sf = OxmlElement("a:solidFill")
            srgb = OxmlElement("a:srgbClr")
            srgb.set("val", color_hex)
            sf.append(srgb)
            ln.append(sf)
        else:
            ln.append(OxmlElement("a:noFill"))
        tcPr.append(ln)


def style_cell(
    cell, text: str, size: float = 12.5, bold: bool = False,
    color: RGBColor = C_INK, fill: RGBColor | None = None,
    align=PP_ALIGN.LEFT, border_sides=("lnB",), border_hex: str = "CBD5E1",
):
    set_cell_margins(cell)
    if fill is not None:
        cell.fill.solid()
        cell.fill.fore_color.rgb = fill
    else:
        cell.fill.background()
    set_cell_border(cell, color_hex=border_hex, sides=border_sides)
    tf = cell.text_frame
    tf.word_wrap = True
    lines = text.split("\n")
    for idx, line in enumerate(lines):
        p = tf.paragraphs[0] if idx == 0 else tf.add_paragraph()
        p.alignment = align
        p.space_after = Pt(1 if idx < len(lines) - 1 else 0)
        r = p.add_run()
        r.text = line
        r.font.name = FONT
        r.font.size = Pt(size)
        r.font.bold = bold
        r.font.color.rgb = color


def style_chart_common(chart, show_legend: bool = False):
    chart.has_title = False
    chart.has_legend = show_legend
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


def style_axis(axis, font_size: float = 11, color: RGBColor = C_MUTED, grid: bool = False, line_color: RGBColor = C_BORDER):
    axis.tick_labels.font.name = FONT
    axis.tick_labels.font.size = Pt(font_size)
    axis.tick_labels.font.color.rgb = color
    axis.format.line.color.rgb = line_color
    axis.format.line.width = Pt(0.75)
    axis.has_major_gridlines = grid
    if grid:
        axis.major_gridlines.format.line.color.rgb = C_GRID
        axis.major_gridlines.format.line.width = Pt(0.75)


def enable_bar_labels(ser, num_fmt: str = "0.0", size_pt: float = 11.5, color: RGBColor = C_INK) -> None:
    """Enable visible outside-end value labels on PowerPoint bar/column series."""
    ser.has_data_labels = True
    dl = ser.data_labels
    dl.show_value = True
    dl.show_category_name = False
    dl.show_series_name = False
    dl.show_legend_key = False
    dl.position = XL_DATA_LABEL_POSITION.OUTSIDE_END
    dl.number_format = num_fmt
    dl.font.name = FONT
    dl.font.size = Pt(size_pt)
    dl.font.bold = True
    dl.font.color.rgb = color


def set_xy_data_labels(ser, pos: str, color_hex: str, size_pt: float = 11.5, num_fmt: str = "0.0") -> None:
    """Attach clean PowerPoint-valid <c:dLbls> to an XySeries element."""
    ser_el = ser._element
    old = ser_el.find(qn("c:dLbls"))
    if old is not None:
        ser_el.remove(old)
    dLbls = OxmlElement("c:dLbls")
    nf = OxmlElement("c:numFmt")
    nf.set("formatCode", num_fmt)
    nf.set("sourceLinked", "0")
    dLbls.append(nf)
    txPr = OxmlElement("c:txPr")
    txPr.append(OxmlElement("a:bodyPr"))
    txPr.append(OxmlElement("a:lstStyle"))
    p = OxmlElement("a:p")
    pPr = OxmlElement("a:pPr")
    defRPr = OxmlElement("a:defRPr")
    defRPr.set("sz", str(int(size_pt * 100)))
    defRPr.set("b", "1")
    sf = OxmlElement("a:solidFill")
    srgb = OxmlElement("a:srgbClr")
    srgb.set("val", color_hex)
    sf.append(srgb)
    defRPr.append(sf)
    latin = OxmlElement("a:latin")
    latin.set("typeface", FONT)
    defRPr.append(latin)
    pPr.append(defRPr)
    p.append(pPr)
    txPr.append(p)
    dLbls.append(txPr)
    dLblPos = OxmlElement("c:dLblPos")
    dLblPos.set("val", pos)
    dLbls.append(dLblPos)
    for tag, val in (("c:showLegendKey", "0"), ("c:showVal", "1"), ("c:showCatName", "0"), ("c:showSerName", "0"), ("c:showPercent", "0")):
        el = OxmlElement(tag)
        el.set("val", val)
        dLbls.append(el)
    # Insert before c:xVal so OOXML schema child order is strictly respected!
    xval = ser_el.find(qn("c:xVal"))
    if xval is not None:
        xval.addprevious(dLbls)
    else:
        ser_el.append(dLbls)


def add_header(slide, section: str, title: str, page_label: str, footnote: str | None = None) -> None:
    set_slide_bg(slide, C_WHITE)
    add_text(slide, 0.60, 0.28, 10.6, 0.26, section.upper(), size=10.5, bold=True, color=C_SUBTLE)
    add_text(slide, 11.40, 0.28, 1.33, 0.26, page_label, size=10.5, color=C_SUBTLE, align=PP_ALIGN.RIGHT)
    add_text(slide, 0.60, 0.56, 12.13, 0.58, title, size=25.0, bold=True, color=C_NAVY, valign=MSO_ANCHOR.MIDDLE)
    if footnote:
        add_text(slide, 0.60, 7.02, 12.13, 0.28, footnote, size=9.6, color=C_SUBTLE, valign=MSO_ANCHOR.MIDDLE)


# =============================================================================
# MAIN DECK SLIDES (1–14)
# =============================================================================
def build_slide_01(prs, notes):
    """Slide 1: Deep Navy Title Slide with Part 1 / Part 2 roadmap."""
    s = prs.slides.add_slide(prs.slide_layouts[6])
    set_slide_bg(s, C_NAVY)

    add_text(s, 0.78, 0.72, 11.7, 0.34, "ECE 509 / CS 598 HPN   |   Final Presentation", size=13, bold=True, color=C_ICE)
    add_text(
        s, 0.78, 1.28, 11.7, 1.55,
        "When Does Per-Host Credit Scheduling Help\nat a CXL-Inspired Switch Port?",
        size=35, bold=True, color=C_WHITE, line_spacing=1.12,
    )
    add_text(
        s, 0.78, 2.98, 11.2, 0.64,
        "Hardware Cost Study and Per-Host Credit Arbiters (CGOF & CGRR)",
        size=19, color=RGBColor(0xF8, 0xB8, 0x8B),
    )
    add_text(
        s, 0.78, 3.78, 11.2, 0.40,
        "Jay Chiang   &   Yun-Chi Chou     |     December 9, 2026",
        size=15, color=C_ON_DARK,
    )

    add_line(s, 0.78, 4.54, 12.55, 4.54, color=C_NAVY_LINE, width_pt=1.0)

    # Part 1 & Part 2 roadmap cards
    add_box(s, 0.78, 4.88, 5.65, 1.78, fill=C_NAVY_CARD, border=C_NAVY_LINE, border_pt=0.9, rounded=True, radius=0.06)
    add_text(s, 1.04, 5.06, 5.15, 0.30, "PART 1   |   YUN-CHI CHOU", size=11, bold=True, color=C_ICE)
    add_text(s, 1.04, 5.40, 5.15, 0.38, "Hardware Cost Study of Existing Schedulers", size=16.5, bold=True, color=C_WHITE)
    add_text(s, 1.04, 5.84, 5.15, 0.66, "Unified RTL switch port, 4-host baseline latency, 32 nm synthesis overhead, and why per-class quotas struggled.", size=12.5, color=C_ICE, line_spacing=1.18)

    add_box(s, 6.88, 4.88, 5.67, 1.78, fill=C_NAVY_CARD, border=C_CGRR, border_pt=1.1, rounded=True, radius=0.06)
    add_text(s, 7.14, 5.06, 5.15, 0.30, "PART 2   |   JAY CHIANG", size=11, bold=True, color=RGBColor(0xFD, 0xBA, 0x74))
    add_text(s, 7.14, 5.40, 5.15, 0.38, "Per-Host Credit Arbiters (CGOF & CGRR)", size=16.5, bold=True, color=C_WHITE)
    add_text(s, 7.14, 5.84, 5.15, 0.66, "2:1 per-host budgets without time stamps: 47% shorter bursts at 16 hosts for +6.2% area over round-robin.", size=12.5, color=C_ICE, line_spacing=1.18)

    who, txt = notes[1]
    set_notes(s, f"{who}\n\n{txt}")


def build_slide_02(prs, notes):
    """Slide 2: Motivation — Shared CXL Memory Pools and Switch Contention."""
    s = prs.slides.add_slide(prs.slide_layouts[6])
    add_header(s, "Motivation", "Shared CXL Memory Pools and Switch Contention", "2 / 13")

    # Top-left: CXL switch-to-pool schematic
    add_box(s, 0.60, 1.34, 6.75, 3.24, fill=C_CARD, border=C_BORDER, border_pt=0.85, rounded=True, radius=0.04)

    host_labels = ["Host 0", "Host 1", "Host N-1"]
    host_ys = [1.58, 2.34, 3.66]
    for lbl, hy in zip(host_labels, host_ys):
        add_box(s, 0.84, hy, 1.28, 0.56, fill=C_WHITE, border=C_NAVY, border_pt=1.0, rounded=True, radius=0.10)
        add_text(s, 0.84, hy, 1.28, 0.56, lbl, size=12.5, bold=True, color=C_NAVY, align=PP_ALIGN.CENTER, valign=MSO_ANCHOR.MIDDLE)
        add_arrow_right(s, 2.18, hy + 0.19, 0.46, 0.18, color=C_SUBTLE)
    add_text(s, 0.84, 3.00, 1.28, 0.52, "...", size=20, bold=True, color=C_SUBTLE, align=PP_ALIGN.CENTER, valign=MSO_ANCHOR.MIDDLE)

    add_box(s, 2.70, 1.52, 2.10, 2.82, fill=C_WHITE, border=C_NAVY, border_pt=1.3, rounded=True, radius=0.06)
    add_text(s, 2.76, 1.62, 1.98, 0.34, "CXL Switch", size=13.5, bold=True, color=C_NAVY, align=PP_ALIGN.CENTER)
    add_box(s, 2.94, 2.12, 1.62, 1.20, fill=C_NAVY, border=C_NAVY, rounded=True, radius=0.08)
    add_text(s, 2.94, 2.28, 1.62, 0.40, "Arbiter", size=15.5, bold=True, color=C_WHITE, align=PP_ALIGN.CENTER, valign=MSO_ANCHOR.MIDDLE)
    add_text(s, 2.94, 2.70, 1.62, 0.44, "1 request / cycle", size=11, color=C_ICE, align=PP_ALIGN.CENTER, valign=MSO_ANCHOR.MIDDLE)
    add_text(s, 2.76, 3.60, 1.98, 0.52, "One shared\noutput port", size=11.5, color=C_MUTED, align=PP_ALIGN.CENTER, valign=MSO_ANCHOR.MIDDLE)

    add_arrow_right(s, 4.88, 2.44, 0.80, 0.22, color=C_CGOF)
    add_text(s, 4.80, 2.14, 0.96, 0.26, "requests", size=10.5, bold=True, color=C_CGOF, align=PP_ALIGN.CENTER)
    add_arrow_left(s, 4.88, 3.10, 0.80, 0.22, color=C_CGRR)
    add_text(s, 4.76, 3.36, 1.06, 0.26, "backpressure", size=10, color=C_CGRR_DARK, align=PP_ALIGN.CENTER)

    add_box(s, 5.74, 1.98, 1.38, 1.84, fill=C_CGOF_TINT, border=C_CGOF, border_pt=1.1, rounded=True, radius=0.08)
    add_text(s, 5.78, 2.42, 1.30, 0.96, "Pooled\nCXL\nMemory", size=14, bold=True, color=C_NAVY, align=PP_ALIGN.CENTER, valign=MSO_ANCHOR.MIDDLE)

    # Top-right: 3 numbered points
    points = [
        ("1. CXL over PCIe", "CPUs access device memory with normal loads and stores over lossless links."),
        ("2. Shared Memory Pools", "A CXL switch lets multiple servers share one DRAM pool so less memory sits idle (e.g., Pond, CXL-CCL)."),
        ("3. Shared Output Contention", "Admitted requests stay queued instead of dropping. Every cycle, an arbiter chooses which host advances."),
    ]
    py = 1.36
    for head, body in points:
        add_text(s, 7.62, py, 5.11, 0.30, head, size=14.5, bold=True, color=C_NAVY)
        add_text(s, 7.62, py + 0.30, 5.11, 0.66, body, size=12.6, color=C_INK, line_spacing=1.16)
        py += 1.08

    # Bottom: 3-tier system timescale context
    add_text(s, 0.60, 4.78, 12.13, 0.28, "Where switch arbitration sits across memory-pooling control layers", size=12.5, bold=True, color=C_MUTED)

    tiers = [
        ("OS Page Placement", "Pond, TPP", "Places hot and cold pages across local and pooled memory tiers.", "Pages / OS", C_CARD, C_BORDER, C_NAVY),
        ("Host Transport Pacing", "MemChannel", "Paces host application issue rates over a scheduling window.", "~100 µs window", C_CARD, C_BORDER, C_NAVY),
        ("Switch Port Arbitration", "This Work", "Selects one queued request when hosts contend at one output.", "Every clock cycle", C_CGRR_TINT, C_CGRR, C_CGRR_DARK),
    ]
    ty = 5.14
    for layer, sys_name, desc, scale, bg, bd, accent in tiers:
        add_box(s, 0.60, ty, 12.13, 0.56, fill=bg, border=bd, border_pt=1.05 if bg == C_CGRR_TINT else 0.75, rounded=True, radius=0.10)
        add_text(s, 0.80, ty, 2.75, 0.56, layer, size=13, bold=True, color=accent, valign=MSO_ANCHOR.MIDDLE)
        add_text(s, 3.60, ty, 1.85, 0.56, sys_name, size=12.5, bold=(bg == C_CGRR_TINT), color=C_MUTED if bg != C_CGRR_TINT else accent, valign=MSO_ANCHOR.MIDDLE)
        add_text(s, 5.50, ty, 5.10, 0.56, desc, size=12.2, color=C_INK, valign=MSO_ANCHOR.MIDDLE)
        add_text(s, 10.65, ty, 1.90, 0.56, scale, size=12, bold=True, color=accent, align=PP_ALIGN.RIGHT, valign=MSO_ANCHOR.MIDDLE)
        ty += 0.64

    who, txt = notes[2]
    set_notes(s, f"{who}\n\n{txt}")


def build_slide_03(prs, notes):
    """Slide 3: Unified Switch Port Architecture and Setup."""
    s = prs.slides.add_slide(prs.slide_layouts[6])
    add_header(s, "Experimental Platform", "Unified Switch Port Architecture and Setup", "3 / 13")

    # Top full-width RTL datapath box
    add_box(s, 0.60, 1.38, 12.13, 2.74, fill=C_CARD, border=C_BORDER, border_pt=0.85, rounded=True, radius=0.04)

    add_box(s, 0.92, 1.84, 1.80, 1.44, fill=C_WHITE, border=C_NAVY, border_pt=1.1, rounded=True, radius=0.08)
    add_text(s, 0.96, 2.04, 1.72, 0.42, "N Hosts", size=15.5, bold=True, color=C_NAVY, align=PP_ALIGN.CENTER, valign=MSO_ANCHOR.MIDDLE)
    add_text(s, 0.96, 2.50, 1.72, 0.60, "Bulk + Bursty\n(N = 4, 8, 16)", size=12, color=C_MUTED, align=PP_ALIGN.CENTER, valign=MSO_ANCHOR.MIDDLE)

    add_arrow_right(s, 2.80, 2.45, 0.42, 0.22, color=C_NAVY)

    add_box(s, 3.30, 1.78, 2.28, 1.56, fill=C_WHITE, border=C_NAVY, border_pt=1.1, rounded=True, radius=0.08)
    add_text(s, 3.36, 1.86, 2.16, 0.34, "Per-Host FIFOs", size=14, bold=True, color=C_NAVY, align=PP_ALIGN.CENTER)
    for r in range(3):
        for c in range(5):
            fill_c = C_CGRR if (r == 2 and c >= 2) else (C_RR10 if c < 4 else C_GRID)
            add_box(s, 3.68 + c * 0.31, 2.26 + r * 0.22, 0.25, 0.16, fill=fill_c, border=None)
    add_text(s, 3.36, 2.98, 2.16, 0.30, "16 entries × 105b / host", size=11, color=C_MUTED, align=PP_ALIGN.CENTER)

    add_arrow_right(s, 5.66, 2.45, 0.42, 0.22, color=C_NAVY)

    add_box(s, 6.16, 1.78, 2.08, 1.56, fill=C_NAVY, border=C_NAVY, rounded=True, radius=0.08)
    add_text(s, 6.22, 2.12, 1.96, 0.44, "Policy Arbiter", size=15.5, bold=True, color=C_WHITE, align=PP_ALIGN.CENTER, valign=MSO_ANCHOR.MIDDLE)
    add_text(s, 6.22, 2.62, 1.96, 0.48, "1 grant / ready cycle", size=11.5, color=C_ICE, align=PP_ALIGN.CENTER, valign=MSO_ANCHOR.MIDDLE)
    add_text(s, 5.90, 3.44, 2.60, 0.34, "Only this module changes", size=12, bold=True, color=C_CGRR_DARK, align=PP_ALIGN.CENTER)

    add_arrow_right(s, 8.32, 2.45, 0.42, 0.22, color=C_NAVY)

    add_box(s, 8.82, 1.90, 1.56, 1.32, fill=C_WHITE, border=C_NAVY, border_pt=1.0, rounded=True, radius=0.08)
    add_text(s, 8.86, 2.14, 1.48, 0.84, "Output\nHold\nRegister", size=13, bold=True, color=C_NAVY, align=PP_ALIGN.CENTER, valign=MSO_ANCHOR.MIDDLE)

    add_arrow_right(s, 10.46, 2.45, 0.42, 0.22, color=C_NAVY)

    add_box(s, 10.96, 1.90, 1.48, 1.32, fill=C_CGOF_TINT, border=C_CGOF, border_pt=1.1, rounded=True, radius=0.08)
    add_text(s, 11.00, 2.18, 1.40, 0.76, "Memory\nSide", size=14.5, bold=True, color=C_NAVY, align=PP_ALIGN.CENTER, valign=MSO_ANCHOR.MIDDLE)

    add_text(s, 2.55, 3.46, 1.25, 0.28, "← in_ready", size=11, color=C_MUTED, align=PP_ALIGN.CENTER)
    add_text(s, 10.05, 3.46, 1.38, 0.28, "← out_ready", size=11, color=C_MUTED, align=PP_ALIGN.CENTER)

    # Bottom: 3 clean columns
    cols = [
        (
            "Host Workloads",
            [
                ("Bulk hosts:", "continuously have queued requests and need steady service without long gaps."),
                ("Bursty hosts:", "stay quiet, then inject 8 requests together and wait for the 8th to complete."),
            ],
        ),
        (
            "Evaluation Metrics",
            [
                ("Bursty P99:", "99th-percentile individual request latency from generation to egress."),
                ("Burst FCT:", "cycles from burst release until its 8th request leaves."),
                ("Bulk Max Stall:", "longest gap between consecutive Bulk grants while queued."),
            ],
        ),
        (
            "Controlled Comparison",
            [
                ("RTL simulation:", "Verilator + cocotb verified cycle-by-cycle against Python models over 20 matched seeds."),
                ("Synthesis flow:", "Synopsys Design Compiler, PrimeTime, and Formality in 32 nm SAED32 (25 ns target)."),
            ],
        ),
    ]
    cx = 0.60
    cw = 3.84
    for title, items in cols:
        add_box(s, cx, 4.42, cw, 2.42, fill=C_WHITE, border=C_BORDER, border_pt=0.8, rounded=True, radius=0.04)
        add_text(s, cx + 0.20, 4.58, cw - 0.40, 0.34, title, size=14.5, bold=True, color=C_NAVY)
        add_rich_bullets(s, cx + 0.20, 4.98, cw - 0.40, 1.76, items, size=12.0, lead_color=C_INK, body_color=C_MUTED, space_after=6, line_spacing=1.15)
        cx += cw + 0.305

    who, txt = notes[3]
    set_notes(s, f"{who}\n\n{txt}")


def build_slide_04(prs, notes):
    """Slide 4: Part 1 — Baseline Schedulers and 4-Host Latency."""
    s = prs.slides.add_slide(prs.slide_layouts[6])
    add_header(
        s, "Part 1 — Hardware Cost Study",
        "Baseline Schedulers and 4-Host Burst Latency",
        "4 / 13",
        footnote="4 hosts (1 Bulk + 3 Bursty), 10M-cycle dynamic training, 20 matched seeds. Lower latency is better.",
    )

    cards = [
        ("1. FCFS", "Serve the oldest queued request globally.", "Simple age-ordered baseline.", C_CARD, C_BORDER, C_FCFS),
        ("2. Round-Robin", "Visit hosts in circular order (1 or 10 per visit).", "Cheapest circuit; baseline to beat.", C_RR_TINT, C_RR1, C_RR1),
        ("3. FAI-Inspired", "Track service over 5M cycles; alternate 10-request turns per class.", "Designed for CXL pools; RTL cost unknown.", C_FAI_TINT, C_FAI, C_FAI),
        ("4. BLISS-Inspired", "Throttle a host served 6 consecutive times.", "Short-history alternative from DRAM.", C_CARD, C_BORDER, C_BLISS),
    ]
    for idx, (name, desc, role, bg, bd, title_col) in enumerate(cards):
        col_i = idx % 2
        row_i = idx // 2
        bx = 0.60 + col_i * 2.86
        by = 1.40 + row_i * 2.22
        add_box(s, bx, by, 2.70, 2.04, fill=bg, border=bd, border_pt=0.9, rounded=True, radius=0.05)
        add_text(s, bx + 0.16, by + 0.14, 2.38, 0.34, name, size=14.5, bold=True, color=title_col)
        add_text(s, bx + 0.16, by + 0.50, 2.38, 0.84, desc, size=12.0, color=C_INK, line_spacing=1.15)
        add_text(s, bx + 0.16, by + 1.40, 2.38, 0.50, role, size=11.0, italic=True, color=C_MUTED, line_spacing=1.14)

    add_box(s, 0.60, 5.88, 5.56, 0.94, fill=C_CARD, border=C_BORDER, border_pt=0.75, rounded=True, radius=0.06)
    add_rich_bullets(
        s, 0.78, 6.00, 5.20, 0.72,
        [("Single-request bursts (P99):", "BLISS (1.15) and RR-1 (2.00) were fastest; FAI-10 took 10.00 cycles and FCFS took 18.10 cycles.")],
        size=11.8, lead_color=C_NAVY, body_color=C_MUTED, space_after=0, line_spacing=1.16,
    )

    add_text(s, 6.54, 1.38, 6.20, 0.34, "8-Request Burst Latency: Bursty P99 (cycles)", size=14.8, bold=True, color=C_NAVY)

    chart_data = CategoryChartData()
    cats = ["FCFS", "BLISS-inspired", "FAI-inspired", "RR-10", "RR-1"]
    vals = [33.45, 33.00, 21.05, 17.70, 16.65]
    colors = [C_FCFS, C_BLISS, C_FAI, C_RR10, C_RR1]
    chart_data.categories = cats
    chart_data.add_series("Bursty P99", vals)

    chart_shape = s.shapes.add_chart(
        XL_CHART_TYPE.BAR_CLUSTERED, Inches(6.48), Inches(1.76), Inches(6.25), Inches(3.86), chart_data
    )
    chart = chart_shape.chart
    style_chart_common(chart, show_legend=False)
    plot = chart.plots[0]
    plot.gap_width = 75
    ser = plot.series[0]
    for i, col in enumerate(colors):
        pt = ser.points[i]
        pt.format.fill.solid()
        pt.format.fill.fore_color.rgb = col
        pt.format.line.fill.background()
    enable_bar_labels(ser, num_fmt="0.00", size_pt=12.0, color=C_INK)

    style_axis(chart.category_axis, font_size=12, color=C_INK, grid=False)
    style_axis(chart.value_axis, font_size=11, color=C_MUTED, grid=True)
    chart.value_axis.minimum_scale = 0.0
    chart.value_axis.maximum_scale = 40.0
    chart.value_axis.major_unit = 10.0

    add_box(s, 6.54, 5.76, 6.19, 1.06, fill=C_RR_TINT, border=C_RR1, border_pt=0.9, rounded=True, radius=0.06)
    add_rich_bullets(
        s, 6.72, 5.90, 5.84, 0.80,
        [
            ("FAI improved on FCFS", "(33.45 → 21.05 cycles), while BLISS reverted to FCFS behavior (33.00) on 8-request bursts."),
            ("Key observation:", "Plain RR-1 (16.65 cycles) still outperformed FAI-10."),
        ],
        size=11.8, lead_color=C_NAVY, body_color=C_INK, space_after=5, line_spacing=1.15,
    )

    who, txt = notes[4]
    set_notes(s, f"{who}\n\n{txt}")


def build_slide_05(prs, notes):
    """Slide 5: Part 1 — Hardware Cost Breakdown (4–16 Hosts)."""
    s = prs.slides.add_slide(prs.slide_layouts[6])
    add_header(
        s, "Part 1 — Hardware Cost Study",
        "Hardware Cost Breakdown: Time Stamps Dominate Overhead",
        "5 / 13",
        footnote="32 nm SAED32 pre-layout synthesis (25 ns clock), whole switch including FIFOs. RR-10 at 4 hosts, RR-1 at 16 hosts; BLISS not synthesized.",
    )

    tbl_shape = s.shapes.add_table(4, 5, Inches(0.60), Inches(1.48), Inches(12.13), Inches(3.22))
    tbl = tbl_shape.table
    for ci, cw in enumerate([2.33, 2.85, 2.35, 2.30, 2.30]):
        tbl.columns[ci].width = Inches(cw)

    headers = [
        "Scheduler",
        "Total Area (4 hosts)\nkAU (silicon size)",
        "Time-Stamp Area\n(4 hosts, kAU)",
        "Power (4 hosts)\nmW (energy / sec)",
        "Critical Path (16 hosts)\nns (limits clock)",
    ]
    for ci, htxt in enumerate(headers):
        style_cell(
            tbl.cell(0, ci), htxt, size=12.5, bold=True, color=C_WHITE,
            fill=C_NAVY, align=PP_ALIGN.LEFT if ci == 0 else PP_ALIGN.CENTER, border_sides=(),
        )

    body_rows = [
        ("Round-Robin", "79.1k  (baseline)", "0", "2.56 mW", "6.24 ns", C_WHITE, C_INK, False),
        ("FCFS", "104.0k  (+31.5%)", "13.5k", "3.36 mW  (+31%)", "21.11 ns", C_CARD, C_INK, False),
        ("FAI-Inspired", "110.1k  (+39.3%)", "13.5k", "3.47 mW  (+35%)", "23.84 ns", C_FAI_TINT, C_FAI, True),
    ]
    for ri, (name, area, ts, pwr, path, bg, accent, is_hi) in enumerate(body_rows, 1):
        for ci, val in enumerate([name, area, ts, pwr, path]):
            style_cell(
                tbl.cell(ri, ci), val, size=13.5, bold=(ci == 0 or is_hi),
                color=accent if (ci in (0, 1, 4) and is_hi) else C_INK,
                fill=bg, align=PP_ALIGN.LEFT if ci == 0 else PP_ALIGN.CENTER,
                border_sides=("lnB",), border_hex="CBD5E1",
            )

    add_box(s, 0.60, 5.04, 6.20, 1.70, fill=C_CARD, border=C_BORDER, border_pt=0.85, rounded=True, radius=0.05)
    add_text(s, 0.84, 5.20, 5.72, 0.34, "Source of the hardware overhead", size=14.5, bold=True, color=C_NAVY)
    add_rich_bullets(
        s, 0.84, 5.60, 5.72, 1.04,
        [
            ("Identical FIFOs:", "request descriptor storage is the same across every policy."),
            ("Time-stamp logic:", "FCFS and FAI store a 32-bit arrival time per queued entry and compare all queue heads every cycle."),
        ],
        size=12.5, lead_color=C_INK, body_color=C_MUTED, space_after=6,
    )

    add_box(s, 7.10, 5.04, 5.63, 1.70, fill=C_RR_TINT, border=C_RR1, border_pt=0.9, rounded=True, radius=0.05)
    add_text(s, 7.34, 5.20, 5.15, 0.34, "Consistent gap across N = 4, 8, and 16 hosts", size=14.5, bold=True, color=C_NAVY)
    add_rich_bullets(
        s, 7.34, 5.60, 5.15, 1.04,
        [
            ("Area overhead:", "FAI stays 38.2% to 39.3% larger than round-robin at all three host counts."),
            ("Intermediate finding:", "Round-robin appeared both faster on 4-host bursts and much cheaper in silicon."),
        ],
        size=12.5, lead_color=C_INK, body_color=C_MUTED, space_after=6,
    )

    who, txt = notes[5]
    set_notes(s, f"{who}\n\n{txt}")


def build_slide_06(prs, notes):
    """Slide 6: Why FAI-10 Trailed Round-Robin at 4 Hosts."""
    s = prs.slides.add_slide(prs.slide_layouts[6])
    add_header(
        s, "Part 1 — Root Cause Analysis",
        "Why FAI-10 Trailed Round-Robin at 4 Hosts",
        "6 / 13",
        footnote="Fixed classes, all four queues continuously backlogged over 20,000 cycles (exact shares: 49.9975% vs. ~16.67% each).",
    )

    add_text(s, 0.60, 1.36, 12.13, 0.34, "Measured Output Port Share with All Four Hosts Backlogged (FAI-10, 10 Turns per Class)", size=14.5, bold=True, color=C_NAVY)

    chart_data = CategoryChartData()
    cats = ["Bursty Host 3 (High)", "Bursty Host 2 (High)", "Bursty Host 1 (High)", "Bulk Host (Low)"]
    vals = [16.7, 16.7, 16.7, 50.0]
    colors = [C_RR10, C_RR10, C_RR10, C_FAI]
    chart_data.categories = cats
    chart_data.add_series("Port Share (%)", vals)

    chart_shape = s.shapes.add_chart(
        XL_CHART_TYPE.BAR_CLUSTERED, Inches(0.55), Inches(1.74), Inches(12.18), Inches(2.68), chart_data
    )
    chart = chart_shape.chart
    style_chart_common(chart, show_legend=False)
    plot = chart.plots[0]
    plot.gap_width = 55
    ser = plot.series[0]
    for i, col in enumerate(colors):
        pt = ser.points[i]
        pt.format.fill.solid()
        pt.format.fill.fore_color.rgb = col
        pt.format.line.fill.background()
    enable_bar_labels(ser, num_fmt='0.0"%"', size_pt=13.0, color=C_INK)

    style_axis(chart.category_axis, font_size=13, color=C_INK, grid=False)
    style_axis(chart.value_axis, font_size=11, color=C_MUTED, grid=True)
    chart.value_axis.minimum_scale = 0.0
    chart.value_axis.maximum_scale = 60.0
    chart.value_axis.major_unit = 10.0

    add_box(s, 0.60, 4.62, 5.92, 1.40, fill=C_FAI_TINT, border=C_FAI, border_pt=0.9, rounded=True, radius=0.05)
    add_text(s, 0.82, 4.76, 5.48, 0.34, "1. Equal turns per class, not per host", size=14.5, bold=True, color=C_FAI)
    add_text(s, 0.82, 5.14, 5.48, 0.78, "The classifier correctly placed the Bulk host in Low priority. Alternating 10 turns per class still gave the single Bulk host 50% of the port while three Bursty hosts split the other half.", size=12.4, color=C_INK, line_spacing=1.16)

    add_box(s, 6.81, 4.62, 5.92, 1.40, fill=C_CARD, border=C_BORDER, border_pt=0.85, rounded=True, radius=0.05)
    add_text(s, 7.03, 4.76, 5.48, 0.34, "2. Oldest-first selection requires time stamps", size=14.5, bold=True, color=C_NAVY)
    add_text(s, 7.03, 5.14, 5.48, 0.78, "Selecting the oldest request within a class adds 32-bit time stamps to every FIFO slot and wide age comparators every cycle, accounting for most of the area and path penalty.", size=12.4, color=C_INK, line_spacing=1.16)

    add_box(s, 0.60, 6.18, 12.13, 0.64, fill=C_CGRR_TINT, border=C_CGRR, border_pt=0.9, rounded=True, radius=0.08)
    add_rich_bullets(
        s, 0.82, 6.32, 11.70, 0.38,
        [("Next in Part 2:", "Adding more Bulk hosts slows plain round-robin down as well. Can per-host credits without time stamps address both issues?")],
        size=12.8, lead_color=C_CGRR_DARK, body_color=C_INK, space_after=0,
    )

    who, txt = notes[6]
    set_notes(s, f"{who}\n\n{txt}")


def build_slide_07(prs, notes):
    """Slide 7: Part 2 — Per-Host 2:1 Credit Scheduling (CGOF & CGRR)."""
    s = prs.slides.add_slide(prs.slide_layouts[6])
    add_header(s, "Part 2 — New Arbiter Designs", "Per-Host 2:1 Credit Scheduling (CGOF & CGRR)", "7 / 13")

    add_text(s, 0.60, 1.36, 7.60, 0.28, "FAI rate classifier (unchanged)", size=12, bold=True, color=C_MUTED)
    add_text(s, 9.65, 1.36, 3.08, 0.28, "New: per-host budget", size=12, bold=True, color=C_CGRR_DARK)

    stages = [
        ("Count Service\n(5M-cycle window)", C_CARD, C_BORDER, C_INK),
        ("Compare vs.\nAverage Share", C_CARD, C_BORDER, C_INK),
        ("2-Window\nHysteresis", C_CARD, C_BORDER, C_INK),
        ("High: 2 credits / round\nLow:  1 credit / round", C_NAVY, C_NAVY, C_WHITE),
    ]
    sx = 0.60
    widths = [2.62, 2.62, 2.62, 3.08]
    for idx, ((label, bg, bd, fg), sw) in enumerate(zip(stages, widths)):
        add_box(s, sx, 1.70, sw, 1.02, fill=bg, border=bd, border_pt=1.0, rounded=True, radius=0.08)
        add_text(s, sx + 0.10, 1.70, sw - 0.20, 1.02, label, size=13.5, bold=(idx == 3), color=fg, align=PP_ALIGN.CENTER, valign=MSO_ANCHOR.MIDDLE, line_spacing=1.18)
        if idx < 3:
            add_arrow_right(s, sx + sw + 0.08, 2.11, 0.24, 0.20, color=C_SUBTLE)
        sx += sw + 0.40

    # Two-step cards
    add_box(s, 0.60, 3.10, 5.65, 2.72, fill=C_CGOF_TINT, border=C_CGOF, border_pt=1.1, rounded=True, radius=0.05)
    add_text(s, 0.86, 3.28, 5.15, 0.28, "STEP 1 — ISOLATE PER-HOST CREDITS", size=11, bold=True, color=C_CGOF)
    add_text(s, 0.86, 3.58, 5.15, 0.40, "CGOF  (Credit-Gated Oldest-First)", size=17.5, bold=True, color=C_NAVY)
    add_rich_bullets(
        s, 0.86, 4.10, 5.15, 1.60,
        [
            ("Grant rule:", "each completed request spends 1 credit; all hosts refill together in the same cycle once no waiting host has credit left."),
            ("Arbitration:", "picks the oldest eligible request, so it still stores 32-bit time stamps and compares queue heads."),
        ],
        size=12.6, lead_color=C_NAVY, body_color=C_INK, space_after=7, line_spacing=1.18,
    )

    add_arrow_right(s, 6.40, 4.28, 0.52, 0.36, color=C_CGRR)

    add_box(s, 7.08, 3.10, 5.65, 2.72, fill=C_CGRR_TINT, border=C_CGRR, border_pt=1.3, rounded=True, radius=0.05)
    add_text(s, 7.34, 3.28, 5.15, 0.28, "STEP 2 — REMOVE ALL TIME STAMPS", size=11, bold=True, color=C_CGRR_DARK)
    add_text(s, 7.34, 3.58, 5.15, 0.40, "CGRR  (Credit-Gated Round-Robin)", size=17.5, bold=True, color=C_NAVY)
    add_rich_bullets(
        s, 7.34, 4.10, 5.15, 1.60,
        [
            ("Grant rule:", "identical 2:1 per-host credits and zero-waste synchronous refill."),
            ("Arbitration:", "rotating round-robin pointer among hosts with work and credit, removing all time stamps (similar to classifier-driven weighted round-robin)."),
        ],
        size=12.6, lead_color=C_CGRR_DARK, body_color=C_INK, space_after=7, line_spacing=1.18,
    )

    add_box(s, 0.60, 6.10, 12.13, 0.72, fill=C_CARD, border=C_BORDER, border_pt=0.8, rounded=True, radius=0.08)
    add_rich_bullets(
        s, 0.84, 6.26, 11.65, 0.44,
        [("Terminology note:", "Scheduling credits denote per-round arbiter turns, separate from CXL link-layer flow-control credits.")],
        size=12.5, lead_color=C_NAVY, body_color=C_MUTED, space_after=0,
    )

    who, txt = notes[7]
    set_notes(s, f"{who}\n\n{txt}")


def build_slide_08(prs, notes):
    """Slide 8: Burst Completion Model — Aligned Cycle Timeline + Formula."""
    s = prs.slides.add_slide(prs.slide_layouts[6])
    add_header(
        s, "Part 2 — Analytical Model",
        "Burst Completion Model: 8 Rounds vs. 4 Rounds",
        "8 / 13",
        footnote="H = 3 Bulk hosts (B0-B2) and 1 Bursty host (Bst) issuing an 8-request burst on an always-ready port.",
    )

    # Top container: vertically aligned 20-cycle comparison (compact vertical spacing for bottom headroom)
    add_box(s, 0.60, 1.34, 12.13, 2.98, fill=C_CARD, border=C_BORDER, border_pt=0.85, rounded=True, radius=0.04)

    cell_w = 0.365
    cell_gap = 0.030
    step = cell_w + cell_gap  # 0.395" -> 20 slots = 7.90" (x=1.96 to 9.83)
    x0 = 1.96
    bulk_fill = RGBColor(0xDC, 0xE3, 0xEA)

    # Row 1: RR-1 (R1..R5 = 20 cycles, then ... R6-7 ..., then R8)
    y1 = 1.84
    add_text(s, 0.76, y1 - 0.02, 1.12, 0.28, "RR-1", size=14, bold=True, color=C_RR1)
    add_text(s, 0.76, y1 + 0.25, 1.12, 0.24, "1 / round", size=11, color=C_MUTED)

    for r_idx in range(5):
        rx = x0 + r_idx * 4 * step
        add_text(s, rx, y1 - 0.30, 4 * step - cell_gap, 0.24, f"R{r_idx + 1}", size=10.5, bold=True, color=C_SUBTLE, align=PP_ALIGN.CENTER)
        for j, tok in enumerate(["B0", "B1", "B2", "Bst"]):
            cx = rx + j * step
            is_b = (tok == "Bst")
            add_box(s, cx, y1, cell_w, 0.46, fill=C_CGRR if is_b else bulk_fill, border=None, rounded=True, radius=0.14)
            add_text(s, cx, y1, cell_w, 0.46, tok, size=9.2, bold=True, color=C_WHITE if is_b else C_INK, align=PP_ALIGN.CENTER, valign=MSO_ANCHOR.MIDDLE)

    # Vertical alignment guide at Cycle 20
    x_c20 = x0 + 20 * step - 0.015
    add_line(s, x_c20, 1.54, x_c20, 4.12, color=C_CGRR, width_pt=1.0)
    add_text(s, x_c20 - 2.35, y1 + 0.50, 2.30, 0.26, "RR-1: only 5 / 8 done here", size=10.5, bold=True, italic=True, color=C_MUTED, align=PP_ALIGN.RIGHT)

    # Ellipsis + Round 8 on Row 1
    x_ell = x_c20 + 0.08
    add_text(s, x_ell, y1 - 0.30, 0.56, 0.24, "R6–7", size=9.5, color=C_SUBTLE, align=PP_ALIGN.CENTER)
    add_text(s, x_ell, y1, 0.56, 0.46, "...", size=15, bold=True, color=C_SUBTLE, align=PP_ALIGN.CENTER, valign=MSO_ANCHOR.MIDDLE)

    x_r8 = x_ell + 0.62
    add_text(s, x_r8, y1 - 0.30, 4 * step - cell_gap, 0.24, "R8", size=10.5, bold=True, color=C_SUBTLE, align=PP_ALIGN.CENTER)
    for j, tok in enumerate(["B0", "B1", "B2", "Bst"]):
        cx = x_r8 + j * step
        is_b = (tok == "Bst")
        add_box(s, cx, y1, cell_w, 0.46, fill=C_CGRR if is_b else bulk_fill, border=None, rounded=True, radius=0.14)
        add_text(s, cx, y1, cell_w, 0.46, tok, size=9.2, bold=True, color=C_WHITE if is_b else C_INK, align=PP_ALIGN.CENTER, valign=MSO_ANCHOR.MIDDLE)
    add_text(s, x_r8, y1 + 0.50, 4 * step - cell_gap, 0.26, "Done: 8 rounds", size=10.5, bold=True, color=C_RR1, align=PP_ALIGN.CENTER)

    # Row 2: 2:1 Credits (4 rounds x 5 cycles = exact 20 cycles!)
    y2 = 2.98
    add_text(s, 0.76, y2 - 0.02, 1.12, 0.28, "2:1 Credits", size=14, bold=True, color=C_CGRR_DARK)
    add_text(s, 0.76, y2 + 0.25, 1.12, 0.24, "2 / round", size=11, color=C_CGRR_DARK)

    for r_idx in range(4):
        rx = x0 + r_idx * 5 * step
        for j, tok in enumerate(["B0", "B1", "B2", "Bst", "Bst"]):
            cx = rx + j * step
            is_b = (tok == "Bst")
            add_box(s, cx, y2, cell_w, 0.46, fill=C_CGRR if is_b else bulk_fill, border=None, rounded=True, radius=0.14)
            add_text(s, cx, y2, cell_w, 0.46, tok, size=9.2, bold=True, color=C_WHITE if is_b else C_INK, align=PP_ALIGN.CENTER, valign=MSO_ANCHOR.MIDDLE)
        add_text(s, rx, y2 + 0.50, 5 * step - cell_gap, 0.26, f"Round {r_idx + 1}", size=10.5, bold=True, color=C_CGRR_DARK, align=PP_ALIGN.CENTER)

    # Completion badge right after cycle 20
    add_box(s, x_c20 + 0.14, y2 - 0.04, 2.54, 0.54, fill=C_CGRR, border=None, rounded=True, radius=0.14)
    add_text(s, x_c20 + 0.14, y2 - 0.04, 2.54, 0.54, "Done in 4 rounds!", size=13.5, bold=True, color=C_WHITE, align=PP_ALIGN.CENTER, valign=MSO_ANCHOR.MIDDLE)
    add_text(s, x_c20 + 0.14, y2 + 0.54, 2.54, 0.26, "8 rounds → 4 rounds", size=11.5, bold=True, color=C_CGRR_DARK, align=PP_ALIGN.CENTER)

    # Bottom: Analytical Model vs Measured Verification (generous 2.28" height!)
    add_box(s, 0.60, 4.54, 5.92, 2.30, fill=C_WHITE, border=C_BORDER, border_pt=0.85, rounded=True, radius=0.05)
    add_text(s, 0.84, 4.70, 5.44, 0.34, "Zero-Parameter Analytical Model (B = 8)", size=14.5, bold=True, color=C_NAVY)
    add_rich_bullets(
        s, 0.84, 5.10, 5.44, 1.58,
        [
            ("Round intuition:", "RR-1 takes ~8(H + 1) cycles; 2:1 credits take ~4(H + 2) cycles."),
            ("With arrival phase:", "E[T] = 7.5H + 8.5 (RR-1) vs. 3.5H + 8.5 (2:1 credits)."),
            ("Predicted slope drop:", "each extra Bulk host adds 53.3% less delay."),
        ],
        size=12.0, lead_color=C_NAVY, body_color=C_INK, space_after=6, line_spacing=1.15,
    )

    add_box(s, 6.81, 4.54, 5.92, 2.30, fill=C_CGRR_TINT, border=C_CGRR, border_pt=1.0, rounded=True, radius=0.05)
    add_text(s, 7.05, 4.70, 5.44, 0.34, "16-Host Isolated Control Verification", size=14.5, bold=True, color=C_CGRR_DARK)
    add_rich_bullets(
        s, 7.05, 5.10, 5.44, 1.58,
        [
            ("Measured RTL slopes:", "7.49 cyc/Bulk host (RR-1) vs. 3.50 (CGOF & CGRR), R² = 1.000, zero fitted parameters."),
            ("Measured slope drop:", "53.2% (95% CI: 52.8%–53.6%), matching 53.3%."),
            ("Why small 2:1 rounds:", "scaling to 4:2 or 10:5 worsened both Bursty P99 and Bulk max stall."),
        ],
        size=12.0, lead_color=C_CGRR_DARK, body_color=C_INK, space_after=6, line_spacing=1.15,
    )

    who, txt = notes[8]
    set_notes(s, f"{who}\n\n{txt}")


def build_slide_09(prs, notes):
    """Slide 9: 16-Host Burst Completion Scaling (H = 1 to 8)."""
    s = prs.slides.add_slide(prs.slide_layouts[6])
    add_header(
        s, "Part 2 — 16-Host Performance Results",
        "16-Host Burst Completion Scaling (H = 1 to 8 Bulk Hosts)",
        "9 / 13",
        footnote="16 hosts (H Bulk + 16-H Bursty), 8-request bursts, 100% ready port, 20 matched seeds, preset classes.",
    )

    add_text(s, 0.60, 1.36, 7.75, 0.32, "Mean Burst Completion Time vs. Active Bulk Hosts (cycles)", size=14.5, bold=True, color=C_NAVY)

    # Left: Native XY scatter-line chart plotting RR-1 vs CGRR directly
    xy_data = XyChartData()
    s_rr = xy_data.add_series("RR-1")
    for x_v, y_v in [(1, 17.94), (2, 26.08), (4, 41.98), (8, 72.56)]:
        s_rr.add_data_point(x_v, y_v)
    s_cg = xy_data.add_series("CGRR")
    for x_v, y_v in [(1, 13.48), (2, 17.15), (4, 24.37), (8, 38.50)]:
        s_cg.add_data_point(x_v, y_v)

    chart_shape = s.shapes.add_chart(
        XL_CHART_TYPE.XY_SCATTER_LINES, Inches(0.55), Inches(1.74), Inches(7.78), Inches(4.78), xy_data
    )
    chart = chart_shape.chart
    style_chart_common(chart, show_legend=True)
    chart.legend.position = XL_LEGEND_POSITION.TOP
    chart.legend.include_in_layout = False
    chart.legend.font.name = FONT
    chart.legend.font.size = Pt(12)

    plot = chart.plots[0]
    ser_rr = plot.series[0]
    ser_rr.format.line.color.rgb = C_RR1
    ser_rr.format.line.width = Pt(2.6)
    ser_rr.marker.style = XL_MARKER_STYLE.DIAMOND
    ser_rr.marker.size = 8
    ser_rr.marker.format.fill.solid()
    ser_rr.marker.format.fill.fore_color.rgb = C_RR1
    ser_rr.marker.format.line.color.rgb = C_RR1
    set_xy_data_labels(ser_rr, pos="t", color_hex="475569", size_pt=11.5, num_fmt="0.0")

    ser_cg = plot.series[1]
    ser_cg.format.line.color.rgb = C_CGRR
    ser_cg.format.line.width = Pt(3.0)
    ser_cg.marker.style = XL_MARKER_STYLE.CIRCLE
    ser_cg.marker.size = 8
    ser_cg.marker.format.fill.solid()
    ser_cg.marker.format.fill.fore_color.rgb = C_CGRR
    ser_cg.marker.format.line.color.rgb = C_CGRR
    set_xy_data_labels(ser_cg, pos="b", color_hex="9A3F00", size_pt=11.5, num_fmt="0.0")

    style_axis(chart.category_axis, font_size=11.5, color=C_MUTED, grid=False)
    style_axis(chart.value_axis, font_size=11.5, color=C_MUTED, grid=True)
    chart.category_axis.minimum_scale = 0.0
    chart.category_axis.maximum_scale = 9.0
    chart.category_axis.major_unit = 1.0
    chart.value_axis.minimum_scale = 0.0
    chart.value_axis.maximum_scale = 85.0
    chart.value_axis.major_unit = 20.0
    add_text(s, 2.30, 6.52, 4.30, 0.30, "Active Bulk Hosts (H)", size=12, bold=True, color=C_MUTED, align=PP_ALIGN.CENTER)

    # Right: Separated callout cards (Neon clarity + v7 context)
    add_box(s, 8.62, 1.48, 4.11, 1.72, fill=C_CGRR_TINT, border=C_CGRR, border_pt=1.2, rounded=True, radius=0.05)
    add_text(s, 8.86, 1.62, 3.65, 0.28, "MULTI-HOST RESULT (H = 8)", size=11, bold=True, color=C_CGRR_DARK)
    add_text(s, 8.86, 1.92, 3.65, 0.62, "−46.9%", size=34, bold=True, color=C_CGRR)
    add_text(s, 8.86, 2.54, 3.65, 0.56, "72.56 → 38.50 cycles (1.88× faster)\nCGRR stays within 0.35 cycles of CGOF.", size=12.0, color=C_INK, line_spacing=1.18)

    add_box(s, 8.62, 3.42, 4.11, 1.44, fill=C_CGOF_TINT, border=C_CGOF, border_pt=0.95, rounded=True, radius=0.05)
    add_text(s, 8.86, 3.56, 3.65, 0.28, "ISOLATED CONTROL: SLOPE DROP", size=11, bold=True, color=C_CGOF)
    add_text(s, 8.86, 3.88, 3.65, 0.42, "53.3% predicted  |  53.2% measured", size=14.2, bold=True, color=C_NAVY)
    add_text(s, 8.86, 4.30, 3.65, 0.46, "Single Bursty host sweep (R² = 1.000,\n95% CI: 52.8%–53.6%).", size=11.5, color=C_MUTED, line_spacing=1.16)

    add_box(s, 8.62, 5.08, 4.11, 1.68, fill=C_CARD, border=C_BORDER, border_pt=0.85, rounded=True, radius=0.05)
    add_text(s, 8.86, 5.22, 3.65, 0.30, "Other baselines at H = 8", size=13, bold=True, color=C_NAVY)
    add_rich_bullets(
        s, 8.86, 5.56, 3.65, 1.08,
        [
            ("FAI-10 (15.0 cyc):", "fastest on isolated bursts, but 18.0 cyc Bulk stall and 23.84 ns path."),
            ("RR-10 (51.5 cyc):", "helps bursts, but stalls Bulk hosts up to 97.1 cycles."),
        ],
        size=11.6, lead_color=C_INK, body_color=C_MUTED, space_after=5, line_spacing=1.14,
    )

    who, txt = notes[9]
    set_notes(s, f"{who}\n\n{txt}")


def build_slide_10(prs, notes):
    """Slide 10: 16-Host Load Sweep Under Latency Targets."""
    s = prs.slides.add_slide(prs.slide_layouts[6])
    add_header(
        s, "Part 2 — 16-Host Performance Results",
        "16-Host Load Sweep Under Joint Latency Targets",
        "10 / 13",
        footnote="16 hosts (4 Bulk + 12 Bursty), 90% ready port, 20 seeds. Port saturates at 0.806 aggregate Bulk offered load.",
    )

    add_text(s, 0.60, 1.38, 7.80, 0.34, "Highest Bulk Load Where ≥ 18 of 20 Seeds Meet Both Targets (req/cycle)", size=14.0, bold=True, color=C_NAVY)

    chart_data = CategoryChartData()
    cats = ["RR-1", "FAI-10", "RR-10", "CGOF", "CGRR"]
    vals = [0.30, 0.30, 0.45, 0.806, 0.806]
    colors = [C_RR1, C_FAI, C_RR10, C_CGOF, C_CGRR]
    chart_data.categories = cats
    chart_data.add_series("Max Reliable Bulk Load", vals)

    chart_shape = s.shapes.add_chart(
        XL_CHART_TYPE.BAR_CLUSTERED, Inches(0.55), Inches(1.78), Inches(7.80), Inches(4.74), chart_data
    )
    chart = chart_shape.chart
    style_chart_common(chart, show_legend=False)
    plot = chart.plots[0]
    plot.gap_width = 60
    ser = plot.series[0]
    for i, col in enumerate(colors):
        pt = ser.points[i]
        pt.format.fill.solid()
        pt.format.fill.fore_color.rgb = col
        pt.format.line.fill.background()
    enable_bar_labels(ser, num_fmt="0.00#", size_pt=12.5, color=C_INK)

    style_axis(chart.category_axis, font_size=13, color=C_INK, grid=False)
    style_axis(chart.value_axis, font_size=11.5, color=C_MUTED, grid=True)
    chart.value_axis.minimum_scale = 0.0
    chart.value_axis.maximum_scale = 0.98
    chart.value_axis.major_unit = 0.20
    add_text(s, 2.30, 6.52, 4.40, 0.30, "Aggregate Bulk Offered Load (req/cycle)", size=12, bold=True, color=C_MUTED, align=PP_ALIGN.CENTER)

    # Right: Dual-criterion callout (explicitly fixing v7's 2.0x vs 2.7x alignment!)
    add_box(s, 8.62, 1.48, 4.11, 2.04, fill=C_CGRR_TINT, border=C_CGRR, border_pt=1.2, rounded=True, radius=0.05)
    add_text(s, 8.86, 1.62, 3.65, 0.28, "ALLOWABLE BULK LOAD VS. RR-1", size=11, bold=True, color=C_CGRR_DARK)
    add_text(s, 8.86, 1.96, 1.78, 0.62, "2.0×", size=34, bold=True, color=C_CGRR)
    add_text(s, 10.68, 1.96, 1.85, 0.62, "2.7×", size=34, bold=True, color=C_NAVY)
    add_text(s, 8.86, 2.62, 1.78, 0.72, "20-seed mean\n(0.806 vs. 0.40)", size=11.5, color=C_INK, line_spacing=1.16)
    add_text(s, 10.68, 2.62, 1.85, 0.72, "≥ 18 / 20 seeds\n(0.806 vs. 0.30)", size=11.5, color=C_INK, line_spacing=1.16)

    add_box(s, 8.62, 3.74, 4.11, 1.24, fill=C_CARD, border=C_BORDER, border_pt=0.85, rounded=True, radius=0.05)
    add_text(s, 8.86, 3.88, 3.65, 0.30, "Joint Latency Targets", size=13.5, bold=True, color=C_NAVY)
    add_rich_bullets(
        s, 8.86, 4.22, 3.65, 0.68,
        [
            ("Bursty Request P99:", "≤ 40 cycles"),
            ("Burst Completion P99:", "≤ 48 cycles"),
        ],
        size=12.2, lead_color=C_INK, body_color=C_MUTED, space_after=4,
    )

    add_box(s, 8.62, 5.18, 4.11, 1.58, fill=C_FAI_TINT, border=C_FAI, border_pt=0.9, rounded=True, radius=0.05)
    add_text(s, 8.86, 5.32, 3.65, 0.30, "Why FAI-10 drops to 0.30 per seed", size=13, bold=True, color=C_FAI)
    add_text(s, 8.86, 5.66, 3.65, 0.98, "FAI-10 keeps its 20-seed mean inside both targets, but bursts arriving during a Low turn fail individual runs (only 50%–70% of seeds pass at ≥ 0.70 load).", size=11.8, color=C_INK, line_spacing=1.16)

    who, txt = notes[10]
    set_notes(s, f"{who}\n\n{txt}")


def build_slide_11(prs, notes):
    """Slide 11: 16-Host Synthesis — 3-Panel Ablation (Area, Power, Critical Path)."""
    s = prs.slides.add_slide(prs.slide_layouts[6])
    add_header(
        s, "Part 2 — 16-Host Hardware Cost",
        "16-Host Synthesis: Area, Power, and Critical Path",
        "11 / 13",
        footnote="32 nm SAED32 pre-layout synthesis, whole 16-host switch including 16-entry FIFOs, 25 ns clock, zero-delay SAIF activity power. CGRR+TS keeps unused stamp FFs.",
    )

    cats = ["RR-1", "FAI-10", "CGOF", "CGRR+TS", "CGRR"]
    bar_colors = [C_RR1, C_FAI, C_CGOF, C_CGRR_TS, C_CGRR]
    panels = [
        ("Total Area (kAU)", "Silicon size (whole switch)", [316.6, 437.6, 436.8, 431.8, 336.3], 520.0, 100.0, "0"),
        ("Power (mW)", "Activity-based energy / sec", [10.33, 13.76, 13.75, 13.70, 10.68], 16.5, 4.0, "0.0"),
        ("Critical Path (ns)", "Longest logic path (limits clock)", [6.24, 23.84, 23.75, 12.35, 12.35], 28.0, 5.0, "0.0"),
    ]

    px = 0.60
    pw = 3.86
    for title, sub, vals, ymax, unit, fmt in panels:
        add_text(s, px, 1.32, pw, 0.30, title, size=14.5, bold=True, color=C_NAVY)
        add_text(s, px, 1.60, pw, 0.24, sub, size=11, color=C_MUTED)

        cd = CategoryChartData()
        cd.categories = cats
        cd.add_series(title, vals)
        cs = s.shapes.add_chart(XL_CHART_TYPE.COLUMN_CLUSTERED, Inches(px - 0.08), Inches(1.88), Inches(pw + 0.14), Inches(3.22), cd)
        ch = cs.chart
        style_chart_common(ch, show_legend=False)
        plot = ch.plots[0]
        plot.gap_width = 55
        ser = plot.series[0]
        for i, col in enumerate(bar_colors):
            pt = ser.points[i]
            pt.format.fill.solid()
            pt.format.fill.fore_color.rgb = col
            pt.format.line.fill.background()
        enable_bar_labels(ser, num_fmt=fmt, size_pt=10.5, color=C_INK)

        style_axis(ch.category_axis, font_size=10.0, color=C_INK, grid=False)
        style_axis(ch.value_axis, font_size=10.0, color=C_MUTED, grid=True)
        ch.value_axis.minimum_scale = 0.0
        ch.value_axis.maximum_scale = ymax
        ch.value_axis.major_unit = unit
        px += pw + 0.275

    # Bottom 3 ablation step cards
    steps = [
        ("Step 1: Replace Age Compare", "CGOF → CGRR+TS", "Critical path drops 48% (23.75 → 12.35 ns), while area (432 kAU) and power (13.70 mW) barely change because 8,224 stamp flip-flops remain.", C_CGOF_TINT, C_CGOF, C_CGOF),
        ("Step 2: Drop Stamp Registers", "CGRR+TS → CGRR", "Removing unused time stamps cuts area by 23.0% and power by 22.3% relative to CGOF with no timing regression.", C_CARD, C_BORDER, C_NAVY),
        ("Final Overhead vs. RR-1", "CGRR vs. RR-1", "+6.2% area (493 extra FFs: 446 classifier, 32 credit) and +3.4% power (10.68 vs. 10.33 mW). Path remains ~2× RR-1's 6.24 ns.", C_CGRR_TINT, C_CGRR, C_CGRR_DARK),
    ]
    bx = 0.60
    bw = 3.86
    for head, sub, body, bg, bd, accent in steps:
        add_box(s, bx, 5.26, bw, 1.56, fill=bg, border=bd, border_pt=1.0 if bg == C_CGRR_TINT else 0.85, rounded=True, radius=0.05)
        add_text(s, bx + 0.16, 5.38, bw - 0.32, 0.28, head, size=13.5, bold=True, color=accent)
        add_text(s, bx + 0.16, 5.64, bw - 0.32, 0.24, sub, size=10.8, bold=True, color=C_MUTED)
        add_text(s, bx + 0.16, 5.90, bw - 0.32, 0.84, body, size=11.3, color=C_INK, line_spacing=1.14)
        bx += bw + 0.275

    who, txt = notes[11]
    set_notes(s, f"{who}\n\n{txt}")


def build_slide_12(prs, notes):
    """Slide 12: Policy Selection and Study Limitations."""
    s = prs.slides.add_slide(prs.slide_layouts[6])
    add_header(s, "Summary", "Policy Selection and Study Limitations", "12 / 13")

    # Clean 4-row academic policy matrix (combining Neon's clarity + Report Table 4)
    tbl_shape = s.shapes.add_table(5, 3, Inches(0.60), Inches(1.40), Inches(12.13), Inches(3.86))
    tbl = tbl_shape.table
    for ci, cw in enumerate([3.30, 1.75, 7.08]):
        tbl.columns[ci].width = Inches(cw)

    for ci, htxt in enumerate(["Operating Regime", "Recommended", "Observed Performance and Hardware Trade-Offs"]):
        style_cell(
            tbl.cell(0, ci), htxt, size=12.5, bold=True, color=C_WHITE,
            fill=C_NAVY, align=PP_ALIGN.CENTER if ci == 1 else PP_ALIGN.LEFT, border_sides=(),
        )

    matrix = [
        ("Multiple Bulk hosts with\nlatency targets & practical cost", "CGRR", "Cuts H = 8 Burst FCT by 46.9%, passes load sweep to capacity (2.0x mean / 2.7x per seed), beats RR-1 across all multi-Bulk closed-loop runs (+1.8% to +17.2%). Costs +6.2% area, +3.4% power, 12.35 ns path.", C_CGRR_TINT, C_CGRR_DARK),
        ("Single Bulk host, or smallest\narea and fastest clock needed", "RR-1", "Smallest (316.55 kAU) and fastest (6.24 ns) switch with shortest Bulk gaps. Beats CGRR by 7.7% weighted speedup at (H = 1, Tcomp = 40), but stretches bursts at higher H.", C_WHITE, C_RR1),
        ("Many overlapping bursts;\narea and clock secondary", "CGOF", "Age ordering finishes earlier bursts first, making it the only policy above RR-1 across all five closed-loop settings (+4.3% to +24.5%). Costs +38.0% area and 23.75 ns path.", C_CGOF_TINT, C_CGOF),
        ("Rare, isolated bursts with\nlong compute intervals", "FAI-10", "Lowest open-loop Burst FCT at H = 8 (15.01 cyc) and highest speedup at Tcomp = 300, but drops 37.0% below RR-1 on rapid returns and passes only 50%-70% of seeds at high load.", C_FAI_TINT, C_FAI),
    ]
    for ri, (regime, pol, detail, bg, pcol) in enumerate(matrix, 1):
        style_cell(tbl.cell(ri, 0), regime, size=12.2, bold=True, color=C_INK, fill=bg, border_sides=("lnB",), border_hex="CBD5E1")
        style_cell(tbl.cell(ri, 1), pol, size=14.0, bold=True, color=pcol, fill=bg, align=PP_ALIGN.CENTER, border_sides=("lnB",), border_hex="CBD5E1")
        style_cell(tbl.cell(ri, 2), detail, size=11.8, color=C_INK, fill=bg, border_sides=("lnB",), border_hex="CBD5E1")

    # Limitations block
    add_box(s, 0.60, 5.44, 12.13, 1.48, fill=C_CARD, border=C_BORDER, border_pt=0.85, rounded=True, radius=0.05)
    add_text(s, 0.84, 5.56, 11.65, 0.30, "Study Limitations", size=13.5, bold=True, color=C_NAVY)
    add_rich_bullets(
        s, 0.84, 5.90, 11.65, 0.94,
        [
            ("1. Preset 16-host classes:", "dynamic 10M-cycle training was verified at 4 hosts; 16-host runs (8k-20k cycles) preset classes to isolate grant rules."),
            ("2. Pre-layout synthesis:", "area, timing, and zero-delay SAIF power exclude placement, clock-tree synthesis, and routing parasitics."),
            ("3. Switch-port scope:", "models one lossless egress port and omits CXL packet framing, link flow-control credits, and DRAM bank timing."),
        ],
        size=11.6, lead_color=C_INK, body_color=C_MUTED, space_after=3, line_spacing=1.13,
    )

    who, txt = notes[12]
    set_notes(s, f"{who}\n\n{txt}")


def build_slide_13(prs, notes):
    """Slide 13: Standalone AI Use Acknowledgment (Course Requirement)."""
    s = prs.slides.add_slide(prs.slide_layouts[6])
    add_header(s, "Course Disclosure", "AI Use Acknowledgment", "13 / 13")

    # Two clean columns: Project & Reports | Presentation
    add_box(s, 0.60, 1.48, 5.88, 3.86, fill=C_CARD, border=C_BORDER, border_pt=0.85, rounded=True, radius=0.05)
    add_text(s, 0.86, 1.68, 5.36, 0.36, "Project Implementation & Reports", size=16, bold=True, color=C_NAVY)
    add_rich_bullets(
        s, 0.86, 2.18, 5.36, 2.98,
        [
            ("ChatGPT:", "assisted with initial switch design study, experiment setup, early RTL verification, and drafting the first progress report."),
            ("Claude Code (RTL Agent Team):", "assisted with Verilog RTL implementation and cocotb verification scripts."),
            ("Codex:", "assisted with experiment orchestration, independent review, result cross-checking, and editing progress and final reports."),
        ],
        size=13.0, lead_color=C_NAVY, body_color=C_INK, space_after=11, line_spacing=1.20,
    )

    add_box(s, 6.85, 1.48, 5.88, 3.86, fill=C_CGOF_TINT, border=C_CGOF, border_pt=0.95, rounded=True, radius=0.05)
    add_text(s, 7.11, 1.68, 5.36, 0.36, "Final Presentation Preparation", size=16, bold=True, color=C_NAVY)
    add_rich_bullets(
        s, 7.11, 2.18, 5.36, 2.98,
        [
            ("Grok:", "assisted with early presentation outlining and report readability feedback."),
            ("Codex & GPT-6.2 Astra:", "generated draft slides, visual comparisons, figures, speaker notes, and Q&A notes."),
            ("Antigravity (Gemini 4 Neon):", "generated draft slides, charts, backup slides, and merged final script and deck."),
        ],
        size=13.0, lead_color=C_NAVY, body_color=C_INK, space_after=11, line_spacing=1.20,
    )

    # Bottom Team Ownership box
    add_box(s, 0.60, 5.62, 12.13, 1.18, fill=C_CGRR_TINT, border=C_CGRR, border_pt=1.0, rounded=True, radius=0.05)
    add_text(s, 0.86, 5.76, 11.60, 0.32, "Team Verification & Responsibility", size=14.5, bold=True, color=C_CGRR_DARK)
    add_text(
        s, 0.86, 6.10, 11.60, 0.56,
        "All latency, throughput, area, timing, and power numbers come from our own Verilator RTL simulations and Synopsys SAED32 synthesis runs. Jay Chiang and Yun-Chi Chou take full responsibility for all content and accuracy; prompts and AI logs are archived in the repository.",
        size=12.4, color=C_INK, line_spacing=1.16,
    )

    who, txt = notes[13]
    set_notes(s, f"{who}\n\n{txt}")


def build_slide_14(prs, notes):
    """Slide 14: Silent Deep Navy Questions? Summary Dashboard."""
    s = prs.slides.add_slide(prs.slide_layouts[6])
    set_slide_bg(s, C_NAVY)

    add_text(s, 0.78, 0.72, 11.7, 0.34, "ECE 509 / CS 598 HPN   |   SUMMARY", size=12.5, bold=True, color=C_ICE)
    add_text(s, 0.78, 1.18, 11.7, 0.86, "Questions?", size=42, bold=True, color=C_WHITE)

    add_text(
        s, 0.78, 2.16, 11.7, 0.82,
        "Per-host 2:1 credit scheduling cuts burst completion time nearly in half under multi-host contention, and round-robin arbitration removes time stamps to keep hardware overhead close to RR-1.",
        size=16.5, color=C_ON_DARK, line_spacing=1.24,
    )

    # 3 crisp hero metric cards
    stats = [
        ("−46.9%", "Mean Burst FCT at H = 8", "72.56 → 38.50 cycles (1.88× faster)\n2.0× mean / 2.7× per-seed reliable load", RGBColor(0xFD, 0xBA, 0x74), C_CGRR),
        ("+6.2%", "Area Overhead vs. RR-1", "336.3 vs. 316.6 kAU (+3.4% power)\n16-host whole switch incl. FIFOs", C_WHITE, C_NAVY_LINE),
        ("−48%", "Critical Path vs. CGOF", "23.75 → 12.35 ns (drop age compare)\n−23.0% area (drop stamp flip-flops)", RGBColor(0x93, 0xC5, 0xFD), C_CGOF),
    ]
    sx = 0.78
    sw = 3.72
    for big, lbl, sub, big_col, bd_col in stats:
        add_box(s, sx, 3.36, sw, 2.38, fill=C_NAVY_CARD, border=bd_col, border_pt=1.1, rounded=True, radius=0.06)
        add_text(s, sx + 0.24, 3.56, sw - 0.48, 0.78, big, size=40, bold=True, color=big_col)
        add_text(s, sx + 0.24, 4.38, sw - 0.48, 0.34, lbl, size=14.5, bold=True, color=C_WHITE)
        add_text(s, sx + 0.24, 4.76, sw - 0.48, 0.82, sub, size=12.0, color=C_ICE, line_spacing=1.20)
        sx += sw + 0.30

    add_line(s, 0.78, 6.22, 12.55, 6.22, color=C_NAVY_LINE, width_pt=0.9)
    add_text(s, 0.78, 6.42, 7.60, 0.38, "Jay Chiang   &   Yun-Chi Chou     |     December 9, 2026", size=14, color=C_ICE)
    add_text(s, 8.60, 6.42, 3.95, 0.38, "Backup slides B1-B7 follow", size=12.5, italic=True, color=C_ICE, align=PP_ALIGN.RIGHT)

    who, txt = notes[14]
    set_notes(s, f"{who}\n\n{txt}")


# =============================================================================
# BACKUP SLIDES (15–22: Divider + B1–B7)
# =============================================================================
def build_backup_divider(prs):
    s = prs.slides.add_slide(prs.slide_layouts[6])
    add_header(s, "Appendix", "Backup Slides for Q&A", "Backup")

    items = [
        ("B1", "Why 2:1 credits instead of a larger ratio w or larger round sizes?"),
        ("B2", "FAI-10 finishes faster at H = 8 (15.0 cycles). Why recommend CGRR?"),
        ("B3", "16-host runs used preset classes. Would the dynamic classifier agree?"),
        ("B4", "Closed-loop evaluation: why does CGRR trail RR-1 by 7.7% at (H = 1, Tcomp = 40)?"),
        ("B5", "Clock target (25 ns / 40 MHz) and full 16-host pre-layout synthesis table"),
        ("B6", "Full 16-host latency-target load sweep curves (40-cycle and 48-cycle targets)"),
        ("B7", "Relation to weighted round-robin / DRR, CXL-CCL, and IRN flow control"),
    ]
    y = 1.48
    for code, desc in items:
        add_box(s, 0.60, y, 0.88, 0.58, fill=C_NAVY, border=None, rounded=True, radius=0.12)
        add_text(s, 0.60, y, 0.88, 0.58, code, size=14, bold=True, color=C_WHITE, align=PP_ALIGN.CENTER, valign=MSO_ANCHOR.MIDDLE)
        add_box(s, 1.62, y, 11.11, 0.58, fill=C_CARD, border=C_BORDER, border_pt=0.75, rounded=True, radius=0.06)
        add_text(s, 1.84, y, 10.70, 0.58, desc, size=13.5, color=C_INK, valign=MSO_ANCHOR.MIDDLE)
        y += 0.74
    set_notes(s, "Backup navigation slide — jump directly to B1-B7 as needed during Q&A.")


def build_b1(prs):
    s = prs.slides.add_slide(prs.slide_layouts[6])
    add_header(s, "Backup", "B1: Credit Ratio Trade-Off (Why 2:1?)", "B1")

    add_image_fit(s, ASSETS_DIR / "b1_w_tradeoff.png", 0.55, 1.42, 7.15, 4.55)

    # Right: Formula + Round-size sweep table
    add_box(s, 7.92, 1.48, 4.81, 1.68, fill=C_CGOF_TINT, border=C_CGOF, border_pt=0.95, rounded=True, radius=0.05)
    add_text(s, 8.14, 1.62, 4.38, 0.30, "Generalized Phase-Adjusted Formula", size=13.5, bold=True, color=C_NAVY)
    add_text(s, 8.14, 1.98, 4.38, 0.44, "E[T_w] = (B/w - 0.5) H + B + 0.5", size=15.5, bold=True, color=C_CGOF)
    add_text(s, 8.14, 2.46, 4.38, 0.62, "Larger w cuts burst slope further, but each active HP host can delay Bulk hosts by up to w cycles per round. Ratios w > 2 were not built in RTL.", size=11.5, color=C_INK, line_spacing=1.15)

    add_text(s, 7.92, 3.38, 4.81, 0.30, "4-Host Round-Size Sweep (Fixed 2:1 Ratio)", size=13.5, bold=True, color=C_NAVY)
    tbl = s.shapes.add_table(4, 3, Inches(7.92), Inches(3.74), Inches(4.81), Inches(2.10)).table
    for ci, cw in enumerate([1.51, 1.65, 1.65]):
        tbl.columns[ci].width = Inches(cw)
    for ci, h in enumerate(["Budget", "Bursty P99", "Bulk Max Stall"]):
        style_cell(tbl.cell(0, ci), h, size=11.5, bold=True, color=C_WHITE, fill=C_NAVY, align=PP_ALIGN.CENTER, border_sides=())
    for ri, row in enumerate([("2:1", "3.45 cyc", "9.20 cyc"), ("4:2", "4.35 cyc", "11.00 cyc"), ("10:5", "7.90 cyc", "12.00 cyc")], 1):
        bg = C_CGRR_TINT if ri == 1 else C_WHITE
        for ci, val in enumerate(row):
            style_cell(tbl.cell(ri, ci), val, size=12, bold=(ri == 1), color=C_CGRR_DARK if (ri == 1 and ci == 0) else C_INK, fill=bg, align=PP_ALIGN.CENTER)

    add_text(s, 7.92, 6.00, 4.81, 0.62, "Scaling round size while keeping the 2:1 ratio degraded both Bursty P99 and Bulk Max Stall, so we kept small 2:1 rounds.", size=11.5, color=C_MUTED, line_spacing=1.15)
    set_notes(s, "B1: Larger w lowers burst slope further, but Bulk stall scales with w times active HP hosts. Scaling round size (2:1 -> 4:2 -> 10:5) also hurt both metrics in 4-host single-request tests (90% ready).")


def build_b2(prs):
    s = prs.slides.add_slide(prs.slide_layouts[6])
    add_header(s, "Backup", "B2: Comparing CGRR and FAI-10 at 16 Hosts", "B2")

    tbl = s.shapes.add_table(6, 4, Inches(0.60), Inches(1.48), Inches(12.13), Inches(3.82)).table
    for ci, cw in enumerate([3.20, 2.95, 2.95, 3.03]):
        tbl.columns[ci].width = Inches(cw)
    for ci, h in enumerate(["Metric (16 Hosts)", "CGRR", "FAI-10", "Practical Implication"]):
        style_cell(tbl.cell(0, ci), h, size=12.5, bold=True, color=C_WHITE, fill=C_NAVY, align=PP_ALIGN.LEFT if ci in (0, 3) else PP_ALIGN.CENTER, border_sides=())
    rows = [
        ("Mean Burst FCT at H = 8", "38.50 cycles", "15.01 cycles", "FAI-10 drains isolated bursts in one 10-req HP turn."),
        ("Bulk Max Stall at H = 8", "14.50 cycles", "18.00 cycles", "Long HP turns stretch Bulk wait gaps."),
        ("Load Sweep (>= 0.70 Bulk load)", "90%-100% seeds pass", "50%-70% seeds pass", "Bursts landing in a Low turn fail individual runs."),
        ("Closed-Loop (H = 1, Tcomp = 40)", "-7.7% vs. RR-1", "-37.0% vs. RR-1", "Rapid returning bursts stall behind LP turns."),
        ("Area & Critical Path (32 nm)", "336.3 kAU  |  12.35 ns", "437.6 kAU  |  23.84 ns", "FAI-10 is +30% larger and ~2x slower than CGRR."),
    ]
    for ri, (m, cgrr, fai, imp) in enumerate(rows, 1):
        bg = C_CARD if ri % 2 == 0 else C_WHITE
        style_cell(tbl.cell(ri, 0), m, size=12.5, bold=True, color=C_INK, fill=bg)
        style_cell(tbl.cell(ri, 1), cgrr, size=12.5, bold=True, color=C_CGRR_DARK, fill=C_CGRR_TINT, align=PP_ALIGN.CENTER)
        style_cell(tbl.cell(ri, 2), fai, size=12.5, bold=True, color=C_FAI, fill=C_FAI_TINT, align=PP_ALIGN.CENTER)
        style_cell(tbl.cell(ri, 3), imp, size=12.0, color=C_MUTED, fill=bg)

    add_box(s, 0.60, 5.56, 12.13, 1.12, fill=C_CARD, border=C_BORDER, border_pt=0.85, rounded=True, radius=0.05)
    add_text(s, 0.84, 5.74, 11.65, 0.76, "Summary: FAI-10 excels only when bursts are rare and widely spaced. Across high-load reliability, rapid closed-loop arrivals, silicon area, and clock speed, CGRR is far more robust.", size=13.2, color=C_INK, line_spacing=1.20)
    set_notes(s, "B2: FAI-10's 10-turn HP class drains isolated bursts fastest (15.01 cyc), but drops 37% on rapid closed-loop bursts, passes only 50-70% of seeds at high load, and requires +38.2% area and a 23.84 ns critical path.")


def build_b3(prs):
    s = prs.slides.add_slide(prs.slide_layouts[6])
    add_header(s, "Backup", "B3: Dynamic Classifier Training vs. Preset 16-Host Classes", "B3")

    # Left: 4-host trained table
    add_text(s, 0.60, 1.40, 5.85, 0.34, "4-Host Dynamic Training (10M Cycles, 20 Seeds)", size=14, bold=True, color=C_NAVY)
    tbl = s.shapes.add_table(6, 4, Inches(0.60), Inches(1.80), Inches(5.85), Inches(3.25)).table
    for ci, cw in enumerate([1.45, 1.45, 1.45, 1.50]):
        tbl.columns[ci].width = Inches(cw)
    for ci, h in enumerate(["Policy", "Single P99", "Burst P99", "Bulk Stall"]):
        style_cell(tbl.cell(0, ci), h, size=11.5, bold=True, color=C_WHITE, fill=C_NAVY, align=PP_ALIGN.CENTER, border_sides=())
    t1 = [
        ("FCFS", "18.10", "33.45", "3.50"),
        ("RR-1", "2.00", "16.65", "3.05"),
        ("RR-10", "11.00", "17.70", "17.00"),
        ("FAI-10", "10.00", "21.05", "11.00"),
        ("CGOF", "1.10", "12.35", "5.10"),
    ]
    for ri, row in enumerate(t1, 1):
        is_c = (row[0] == "CGOF")
        bg = C_CGOF_TINT if is_c else (C_CARD if ri % 2 == 0 else C_WHITE)
        for ci, val in enumerate(row):
            style_cell(tbl.cell(ri, ci), val, size=12, bold=(ci == 0 or is_c), color=C_CGOF if is_c else C_INK, fill=bg, align=PP_ALIGN.CENTER)
    add_text(s, 0.60, 5.20, 5.85, 0.90, "On fixed-class 4-host bursts, CGRR matches CGOF's burst P99 (12.30 vs. 12.35 cycles) with a slightly higher Bulk max stall (6.05 vs. 5.10 cycles).", size=12, color=C_MUTED, line_spacing=1.18)

    # Right: 16-host share audit
    add_box(s, 6.80, 1.42, 5.93, 5.20, fill=C_CARD, border=C_BORDER, border_pt=0.85, rounded=True, radius=0.05)
    add_text(s, 7.06, 1.62, 5.42, 0.36, "16-Host Classifier Threshold Audit", size=15, bold=True, color=C_NAVY)
    add_rich_bullets(
        s, 7.06, 2.10, 5.42, 4.30,
        [
            ("Classifier rule at N = 16:", "promote to HP if share < 1.875% (30% of average); demote to LP if share > 6.25% (above average). Two consecutive windows required."),
            ("Why 16-host runs preset classes:", "8k-20k cycle runs are much shorter than two 5M-cycle training windows, so classes were preset to evaluate grant rules cleanly."),
            ("CGRR Bursty shares:", "2.30%–5.63% across closed-loop runs, staying below the 6.25% demotion threshold though above the 1.875% promotion threshold."),
            ("CGOF corner cases:", "Bursty shares reach 6.42%-6.54% in the two busiest closed-loop runs, and Bulk shares dip to 3.70%/5.38% at (1, 40) and (4, 60)."),
            ("Implication:", "a deployed 16-host switch would need tuned thresholds or software priority hints."),
        ],
        size=12.0, lead_color=C_NAVY, body_color=C_INK, space_after=8, line_spacing=1.16,
    )
    set_notes(s, "B3: Dynamic 10M-cycle training was verified at 4 hosts. At 16 hosts, CGRR light shares remain below the 6.25% demotion threshold (2.30-5.63%), but closed-loop runs exceed the 1.875% promotion threshold, so production switches need tuned thresholds or priority hints.")


def build_b4(prs):
    s = prs.slides.add_slide(prs.slide_layouts[6])
    add_header(s, "Backup", "B4: Closed-Loop Performance and the (H = 1, Tcomp = 40) Case", "B4")

    add_image_fit(s, ASSETS_DIR / "b4_closed_loop.png", 0.52, 1.38, 7.95, 5.10)

    add_box(s, 8.64, 1.48, 4.09, 5.05, fill=C_CGRR_TINT, border=C_CGRR, border_pt=1.0, rounded=True, radius=0.05)
    add_text(s, 8.86, 1.66, 3.65, 0.36, "Why CGRR trails by 7.7% at (1, 40)", size=14.5, bold=True, color=C_CGRR_DARK)
    add_rich_bullets(
        s, 8.86, 2.14, 3.65, 4.20,
        [
            ("Workload:", "1 Bulk host + 15 Bursty apps that compute for only 40 cycles between bursts."),
            ("Mechanism:", "freshly waking Bursty apps arrive asynchronously while earlier bursts are still draining, each holding 2 unspent credits from the prior refill."),
            ("Effect under CGRR:", "rotating one request at a time across newly waking credited hosts postpones the next refill for exhausted bursts, keeping bursts interleaved and doubling the lone Bulk host's port share (17.2% vs. 8.5% under RR-1)."),
            ("Why CGOF avoids it:", "oldest-first selection finishes earlier bursts before starting newer ones (+4.3% vs. RR-1)."),
        ],
        size=11.8, lead_color=C_NAVY, body_color=C_INK, space_after=8, line_spacing=1.15,
    )
    set_notes(s, "B4: Focus on the orange CGRR bar at (1,40): -7.7% vs RR-1 (separate from FAI-10's -37.0% drop). Asynchronous waking apps postpone refill and double the lone Bulk host's share (17.2% vs 8.5%). CGRR beats RR-1 in all four multi-Bulk settings (+1.8% to +17.2%).")


def build_b5(prs):
    s = prs.slides.add_slide(prs.slide_layouts[6])
    add_header(s, "Backup", "B5: Full 16-Host Synthesis Table and Methodology", "B5")

    tbl = s.shapes.add_table(8, 6, Inches(0.60), Inches(1.44), Inches(12.13), Inches(3.86)).table
    for ci, cw in enumerate([2.23, 1.98, 1.98, 1.98, 1.98, 1.98]):
        tbl.columns[ci].width = Inches(cw)
    for ci, h in enumerate(["Policy (N = 16)", "Area (kAU)", "vs. RR-1", "Path (ns)", "Slack (ns)", "Power (mW)"]):
        style_cell(tbl.cell(0, ci), h, size=12, bold=True, color=C_WHITE, fill=C_NAVY, align=PP_ALIGN.LEFT if ci == 0 else PP_ALIGN.CENTER, border_sides=())

    t2 = [
        ("RR-1", "316.55", "baseline", "6.24", "18.76", "10.33"),
        ("RR-10", "316.61", "+0.0%", "6.31", "18.69", "10.32"),
        ("FCFS", "416.89", "+31.7%", "21.11", "3.89", "13.40"),
        ("FAI-10", "437.62", "+38.2%", "23.84", "1.16", "13.76"),
        ("CGOF", "436.77", "+38.0%", "23.75", "1.25", "13.75"),
        ("CGRR (w/ TS)", "431.82", "+36.4%", "12.35", "12.65", "13.70"),
        ("CGRR", "336.31", "+6.2%", "12.35", "12.65", "10.68"),
    ]
    for ri, row in enumerate(t2, 1):
        is_cgrr = (row[0] == "CGRR")
        bg = C_CGRR_TINT if is_cgrr else (C_CARD if ri % 2 == 0 else C_WHITE)
        for ci, val in enumerate(row):
            style_cell(tbl.cell(ri, ci), val, size=12, bold=(ci == 0 or is_cgrr), color=C_CGRR_DARK if is_cgrr else C_INK, fill=bg, align=PP_ALIGN.LEFT if ci == 0 else PP_ALIGN.CENTER)

    add_box(s, 0.60, 5.52, 12.13, 1.24, fill=C_CARD, border=C_BORDER, border_pt=0.85, rounded=True, radius=0.05)
    add_rich_bullets(
        s, 0.84, 5.66, 11.65, 0.96,
        [
            ("Why 25 ns (40 MHz) clock target:", "all seven policies were synthesized under one relaxed target so slow time-stamped designs meet timing for apples-to-apples critical-path comparison."),
            ("Pre-layout scope:", "Synopsys DC / PrimeTime / Formality in 32 nm SAED32, zero-delay SAIF activity power (100k cycles), without placement, clock-tree synthesis, or routing parasitics. Production switches would pipeline the arbiter for higher frequency."),
        ],
        size=12.0, lead_color=C_NAVY, body_color=C_INK, space_after=6, line_spacing=1.15,
    )
    set_notes(s, "B5: Relaxed 25 ns clock target ensures even time-stamped designs close timing cleanly so path delays can be compared fairly. All figures are pre-layout SAED32 32 nm estimates.")


def build_b6(prs):
    s = prs.slides.add_slide(prs.slide_layouts[6])
    add_header(s, "Backup", "B6: Full 16-Host Latency-Target Load Sweep Curves", "B6")

    add_image_fit(s, ASSETS_DIR / "b6_load_sweep.png", 0.55, 1.32, 12.20, 4.30)

    add_box(s, 0.60, 5.74, 12.13, 1.24, fill=C_CARD, border=C_BORDER, border_pt=0.85, rounded=True, radius=0.05)
    add_rich_bullets(
        s, 0.84, 5.88, 11.65, 0.96,
        [
            ("Setup & saturation:", "4 Bulk + 12 Bursty hosts (0.094 Bursty req/cycle) on a 90%-ready port saturates at 0.806 Bulk load; extra Bulk arrivals queue losslessly outside full FIFOs."),
            ("Allowable load vs. RR-1:", "CGRR and CGOF meet both 40/48-cycle targets to capacity: 2.0× RR-1 on 20-seed mean (0.806 vs. 0.40) and 2.7× requiring ≥ 18/20 seeds (0.806 vs. 0.30)."),
        ],
        size=11.8, lead_color=C_NAVY, body_color=C_INK, space_after=6, line_spacing=1.15,
    )
    set_notes(s, "B6: Full load sweep curves for both targets (Bursty P99 <= 40 cycles and Burst FCT P99 <= 48 cycles). Shaded region indicates violations; vertical dotted line marks port capacity at 0.806 Bulk req/cycle.")


def build_b7(prs):
    s = prs.slides.add_slide(prs.slide_layouts[6])
    add_header(s, "Backup", "B7: Relation to Weighted Round-Robin and Course Systems", "B7")

    tbl = s.shapes.add_table(4, 3, Inches(0.60), Inches(1.52), Inches(12.13), Inches(4.80)).table
    for ci, cw in enumerate([2.85, 4.40, 4.88]):
        tbl.columns[ci].width = Inches(cw)
    for ci, h in enumerate(["Related Mechanism / System", "How It Relates", "Distinction in Our Project"]):
        style_cell(tbl.cell(0, ci), h, size=13, bold=True, color=C_WHITE, fill=C_NAVY, border_sides=())

    rows = [
        (
            "Weighted Round-Robin &\nDeficit Round-Robin (DRR)",
            "CGRR is closely related to weighted round-robin and DRR's per-queue quantum.",
            "CXL.mem requests are uniform cache-line transfers, removing byte/deficit counters. Weights are set dynamically by the rate classifier; our focus is cycle-level RTL behavior and whole-switch silicon cost.",
        ),
        (
            "CXL-CCL\n(Shared GPU Memory Pool)",
            "Demonstrates real multi-server GPUs communicating through a switched CXL memory pool.",
            "Provides concrete motivation for shared-port contention. Our work zooms into one switch egress arbiter to quantify cycle-level burst latency and hardware cost (we do not model full CXL-CCL apps).",
        ),
        (
            "IRN / RDMA & Falcon\n(Lossy Network Transports)",
            "Manage congestion and packet loss across datacenter networks using endpoint recovery or delay control.",
            "CXL links are lossless with link-level credit flow control, so admitted requests stay queued at the switch until accepted. Our scheduling credits grant arbiter turns, separate from receiver buffer space.",
        ),
    ]
    for ri, (name, rel, dist) in enumerate(rows, 1):
        bg = C_CARD if ri % 2 == 0 else C_WHITE
        style_cell(tbl.cell(ri, 0), name, size=12.8, bold=True, color=C_NAVY, fill=bg)
        style_cell(tbl.cell(ri, 1), rel, size=12.4, color=C_INK, fill=bg)
        style_cell(tbl.cell(ri, 2), dist, size=12.4, color=C_MUTED, fill=bg)

    set_notes(s, "B7: Covers common professor questions on WRR/DRR novelty, CXL-CCL connection, and IRN / lossless flow control vs scheduling credits.")


# =============================================================================
# MAIN BUILD
# =============================================================================
def main():
    notes = load_speaker_notes()
    assert len(notes) == 14, f"Expected 14 slide notes, found {len(notes)}"

    prs = Presentation()
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)
    prs.core_properties.author = "Jay Chiang and Yun-Chi Chou"
    prs.core_properties.title = "When Does Per-Host Credit Scheduling Help at a CXL-Inspired Switch Port?"
    prs.core_properties.subject = "ECE 509 / CS 598 HPN Final Presentation"

    # Main Deck (1–14)
    build_slide_01(prs, notes)
    build_slide_02(prs, notes)
    build_slide_03(prs, notes)
    build_slide_04(prs, notes)
    build_slide_05(prs, notes)
    build_slide_06(prs, notes)
    build_slide_07(prs, notes)
    build_slide_08(prs, notes)
    build_slide_09(prs, notes)
    build_slide_10(prs, notes)
    build_slide_11(prs, notes)
    build_slide_12(prs, notes)
    build_slide_13(prs, notes)
    build_slide_14(prs, notes)

    # Backup Deck (15–22)
    build_backup_divider(prs)
    build_b1(prs)
    build_b2(prs)
    build_b3(prs)
    build_b4(prs)
    build_b5(prs)
    build_b6(prs)
    build_b7(prs)

    OUT_PPTX.parent.mkdir(parents=True, exist_ok=True)
    prs.save(str(OUT_PPTX))
    print(f"Built {OUT_PPTX} ({len(prs.slides)} slides)")


if __name__ == "__main__":
    main()
