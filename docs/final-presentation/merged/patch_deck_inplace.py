"""Surgically patch the user-edited ECE509_Final_Presentation_Merged.pptx in place.

Preserves all user manual edits (including Slide 4) untouched.
Updates ONLY:
  - Slide 5: de-box the two bottom cards into clean academic typography on white space
  - Slide 9: add dashed RR-10 and FAI-10 curves to the left XY scaling chart
  - Slide 10: add target-basis line inside the Joint Latency Targets card
  - Slides 1-14: sync speaker notes from docs/final-presentation/merged-script.md
"""
from __future__ import annotations

from pathlib import Path
import re
from pptx import Presentation
from pptx.chart.data import XyChartData
from pptx.dml.color import RGBColor
from pptx.enum.chart import XL_CHART_TYPE, XL_LEGEND_POSITION, XL_MARKER_STYLE
from pptx.enum.dml import MSO_LINE_DASH_STYLE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.oxml.ns import qn
from pptx.oxml.xmlchemy import OxmlElement
from pptx.util import Inches, Pt

HERE = Path(__file__).resolve().parent
SRC_PPTX = HERE / "ECE509_Final_Presentation_Merged.pptx"
OUT_PPTX = HERE / "ECE509_Final_Presentation_Merged_v2.pptx"
SCRIPT_PATH = HERE.parent / "merged-script.md"

FONT = "Arial"
C_NAVY = RGBColor(0x13, 0x29, 0x4B)
C_INK = RGBColor(0x1E, 0x29, 0x3B)
C_MUTED = RGBColor(0x47, 0x55, 0x69)
C_SUBTLE = RGBColor(0x64, 0x74, 0x8B)
C_BORDER = RGBColor(0xCB, 0xD5, 0xE1)
C_GRID = RGBColor(0xE2, 0xE8, 0xF0)
C_CGRR = RGBColor(0xD5, 0x5E, 0x00)
C_RR1 = RGBColor(0x64, 0x74, 0x8B)
C_RR10 = RGBColor(0x94, 0xA3, 0xB8)
C_FAI = RGBColor(0x6D, 0x4C, 0x8C)


def load_notes() -> dict[int, tuple[str, str]]:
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


def remove_shape(shape) -> None:
    el = shape._element
    el.getparent().remove(el)


def set_xy_labels(
    ser,
    pos: str,
    color_hex: str,
    size_pt: float = 11.0,
    num_fmt: str = "0.0",
    visible_indices: tuple[int, ...] | None = None,
    total_points: int = 4,
) -> None:
    """Attach clean OOXML <c:dLbls>, optionally restricting labels to specific point indices."""
    ser_el = ser._element
    old = ser_el.find(qn("c:dLbls"))
    if old is not None:
        ser_el.remove(old)
    dLbls = OxmlElement("c:dLbls")
    if visible_indices is not None:
        for idx in range(total_points):
            if idx not in visible_indices:
                dl = OxmlElement("c:dLbl")
                idx_el = OxmlElement("c:idx")
                idx_el.set("val", str(idx))
                dl.append(idx_el)
                del_el = OxmlElement("c:delete")
                del_el.set("val", "1")
                dl.append(del_el)
                dLbls.append(dl)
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
    for tag, val in (
        ("c:showLegendKey", "0"),
        ("c:showVal", "1"),
        ("c:showCatName", "0"),
        ("c:showSerName", "0"),
        ("c:showPercent", "0"),
    ):
        el = OxmlElement(tag)
        el.set("val", val)
        dLbls.append(el)
    xval = ser_el.find(qn("c:xVal"))
    if xval is not None:
        xval.addprevious(dLbls)
    else:
        ser_el.append(dLbls)


def patch_slide_05(slide) -> None:
    """De-box the bottom two cards on Slide 5 into clean academic white-space typography."""
    # Remove any shape whose top >= 4.80" and < 6.95" (preserves header, table, footnote!)
    to_remove = [sh for sh in slide.shapes if 4.80 <= (sh.top / 914400) < 6.95]
    for sh in to_remove:
        remove_shape(sh)

    # Muted scaling note directly under table
    tb_note = slide.shapes.add_textbox(Inches(0.60), Inches(4.84), Inches(12.13), Inches(0.32))
    tf = tb_note.text_frame
    tf.word_wrap = True
    tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = Inches(0)
    p = tf.paragraphs[0]
    r = p.add_run()
    r.text = "FAI stays 38.2%–39.3% larger than round-robin across N = 4, 8, and 16 hosts."
    r.font.name = FONT
    r.font.size = Pt(12.0)
    r.font.italic = True
    r.font.color.rgb = C_MUTED

    # Subtle thin divider rule
    conn = slide.shapes.add_connector(1, Inches(0.60), Inches(5.26), Inches(12.73), Inches(5.26))
    conn.line.color.rgb = C_BORDER
    conn.line.width = Pt(0.85)

    # Two clean un-boxed takeaways directly on white canvas
    tb = slide.shapes.add_textbox(Inches(0.60), Inches(5.44), Inches(12.13), Inches(1.36))
    tf2 = tb.text_frame
    tf2.word_wrap = True
    tf2.margin_left = tf2.margin_right = tf2.margin_top = tf2.margin_bottom = Inches(0)
    bullets = [
        ("Identical FIFOs across all policies:", "the extra area and delay come from storing a 32-bit arrival time per queued entry and comparing ages every cycle."),
        ("Part 1 takeaway:", "up until this point at 4 hosts, plain round-robin appeared both faster on bursts and substantially cheaper in silicon."),
    ]
    for idx, (lead, body) in enumerate(bullets):
        p = tf2.paragraphs[0] if idx == 0 else tf2.add_paragraph()
        p.space_after = Pt(10 if idx == 0 else 0)
        p.line_spacing = 1.22
        r0 = p.add_run()
        r0.text = "•  "
        r0.font.name = FONT
        r0.font.size = Pt(13.8)
        r0.font.bold = True
        r0.font.color.rgb = C_NAVY
        r1 = p.add_run()
        r1.text = lead + " "
        r1.font.name = FONT
        r1.font.size = Pt(13.8)
        r1.font.bold = True
        r1.font.color.rgb = C_NAVY
        r2 = p.add_run()
        r2.text = body
        r2.font.name = FONT
        r2.font.size = Pt(13.8)
        r2.font.color.rgb = C_INK


def patch_slide_09(slide) -> None:
    """Replace only the left XY chart on Slide 9 to include dashed RR-10 and FAI-10."""
    charts = [sh for sh in slide.shapes if sh.has_chart]
    assert len(charts) == 1, f"Expected 1 chart on Slide 9, found {len(charts)}"
    old_chart = charts[0]
    left, top, width, height = old_chart.left, old_chart.top, old_chart.width, old_chart.height
    remove_shape(old_chart)

    xy_data = XyChartData()
    series_specs = [
        ("RR-1",   [(1, 17.94), (2, 26.08), (4, 41.98), (8, 72.56)]),
        ("RR-10",  [(1, 14.65), (2, 20.01), (4, 30.92), (8, 51.45)]),
        ("CGRR",   [(1, 13.48), (2, 17.15), (4, 24.37), (8, 38.50)]),
        ("FAI-10", [(1, 17.60), (2, 17.03), (4, 16.38), (8, 15.01)]),
    ]
    for name, pts in series_specs:
        s = xy_data.add_series(name)
        for xv, yv in pts:
            s.add_data_point(xv, yv)

    cs = slide.shapes.add_chart(XL_CHART_TYPE.XY_SCATTER_LINES, left, top, width, height, xy_data)
    chart = cs.chart
    chart.has_title = False
    chart.has_legend = True
    chart.legend.position = XL_LEGEND_POSITION.TOP
    chart.legend.include_in_layout = False
    chart.legend.font.name = FONT
    chart.legend.font.size = Pt(11.5)

    # Remove chart border
    spPr = chart._chartSpace.find(qn("c:spPr"))
    if spPr is None:
        spPr = OxmlElement("c:spPr")
        chart._chartSpace.append(spPr)
    ln = spPr.find(qn("a:ln"))
    if ln is None:
        ln = OxmlElement("a:ln")
        spPr.append(ln)
    for child in list(ln):
        ln.remove(child)
    ln.append(OxmlElement("a:noFill"))

    plot = chart.plots[0]
    styles = [
        # (color, width_pt, dash, marker, marker_sz, label_pos, label_hex, vis_idx)
        (C_RR1,  2.6, None,                     XL_MARKER_STYLE.DIAMOND,  8, "t", "475569", (0, 1, 2, 3)),
        (C_RR10, 1.8, MSO_LINE_DASH_STYLE.DASH, XL_MARKER_STYLE.TRIANGLE, 6, "t", "64748B", (3,)),
        (C_CGRR, 3.0, None,                     XL_MARKER_STYLE.CIRCLE,   8, "b", "9A3F00", (0, 2, 3)),
        (C_FAI,  1.8, MSO_LINE_DASH_STYLE.DASH, XL_MARKER_STYLE.SQUARE,   6, "b", "6D4C8C", (3,)),
    ]
    for idx, (col, lw, dash, mk, msz, lpos, lhex, vidx) in enumerate(styles):
        ser = plot.series[idx]
        ser.format.line.color.rgb = col
        ser.format.line.width = Pt(lw)
        if dash is not None:
            ser.format.line.dash_style = dash
        ser.marker.style = mk
        ser.marker.size = msz
        ser.marker.format.fill.solid()
        ser.marker.format.fill.fore_color.rgb = col
        ser.marker.format.line.color.rgb = col
        set_xy_labels(ser, pos=lpos, color_hex=lhex, size_pt=11.0, num_fmt="0.0", visible_indices=vidx, total_points=4)

    for axis, grid in ((chart.category_axis, False), (chart.value_axis, True)):
        axis.tick_labels.font.name = FONT
        axis.tick_labels.font.size = Pt(11.5)
        axis.tick_labels.font.color.rgb = C_MUTED
        axis.format.line.color.rgb = C_BORDER
        axis.format.line.width = Pt(0.75)
        axis.has_major_gridlines = grid
        if grid:
            axis.major_gridlines.format.line.color.rgb = C_GRID
            axis.major_gridlines.format.line.width = Pt(0.75)
    chart.category_axis.minimum_scale = 0.0
    chart.category_axis.maximum_scale = 9.0
    chart.category_axis.major_unit = 1.0
    chart.value_axis.minimum_scale = 0.0
    chart.value_axis.maximum_scale = 85.0
    chart.value_axis.major_unit = 20.0


def patch_slide_10(slide) -> None:
    """Add target-basis note inside the Joint Latency Targets card on Slide 10."""
    # Find card box near y=3.74 and text shape containing "Bursty Request P99"
    for sh in slide.shapes:
        y = sh.top / 914400
        x = sh.left / 914400
        if 8.5 < x < 8.75 and 3.65 < y < 3.85:
            sh.top = Inches(3.68)
            sh.height = Inches(1.36)
        elif x > 8.0 and sh.has_text_frame and "Joint Latency Targets" in sh.text_frame.text:
            sh.top = Inches(3.78)
        elif x > 8.0 and sh.has_text_frame and "Bursty Request P99" in sh.text_frame.text:
            sh.top = Inches(4.10)
            sh.height = Inches(0.88)
            tf = sh.text_frame
            # Only append if not already present
            if "single-Bulk tail" not in tf.text:
                p = tf.add_paragraph()
                p.space_before = Pt(3)
                r = p.add_run()
                r.text = "(~1.5–2× single-Bulk tail; 90% ready port)"
                r.font.name = FONT
                r.font.size = Pt(10.8)
                r.font.italic = True
                r.font.color.rgb = C_SUBTLE


def main() -> None:
    notes = load_notes()
    assert len(notes) == 14, f"Expected 14 slide notes, found {len(notes)}"

    prs = Presentation(str(SRC_PPTX))
    assert len(prs.slides) == 22, f"Expected 22 slides, found {len(prs.slides)}"

    # Surgical visual patches ONLY on Slides 5, 9, 10 (Slide 4 untouched!)
    patch_slide_05(prs.slides[4])
    patch_slide_09(prs.slides[8])
    patch_slide_10(prs.slides[9])

    # Update speaker notes on Slides 1-14
    for num in range(1, 15):
        who, txt = notes[num]
        prs.slides[num - 1].notes_slide.notes_text_frame.text = f"{who}\n\n{txt}"

    prs.save(str(OUT_PPTX))
    print(f"Saved patched deck to {OUT_PPTX} (built from user-edited {SRC_PPTX.name}; Slide 4 visuals 100% preserved).")


if __name__ == "__main__":
    main()
