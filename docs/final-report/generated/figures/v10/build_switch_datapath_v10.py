from pathlib import Path
from xml.etree import ElementTree
from xml.sax.saxutils import escape


OUT = Path(__file__).with_name("switch-datapath-v10.drawio")
W, H = 1679, 730
MIN_PANEL_MARGIN = 12

BLUE = "#0072B2"
ORANGE = "#D55E00"
GREEN = "#009E73"
GRAY = "#4D4D4D"
LIGHT_BLUE = "#EAF4FA"
LIGHT_ORANGE = "#FDF0E9"
LIGHT_GREEN = "#EAF6F1"
PALE_GRAY = "#F7F8F8"
MID_GRAY = "#B8C0C4"

cells = []


def esc(value):
    return escape(str(value), {'"': "&quot;"}).replace("\n", "&lt;br&gt;")


def box(cell_id, x, y, w, h, text="", fill="#FFFFFF", stroke=GRAY, sw=1.3,
        fs=15, bold=False, align="center", valign="middle", dash=None, rx=0,
        extra="", parent="1"):
    style = (
        f"rounded={1 if rx else 0};arcSize={rx};whiteSpace=wrap;html=1;"
        f"fillColor={fill};strokeColor={stroke};strokeWidth={sw};"
        f"fontFamily=Helvetica;fontSize={fs};fontColor=#1F2328;"
        f"fontStyle={1 if bold else 0};align={align};verticalAlign={valign};"
        "spacing=5;spacingLeft=7;spacingRight=7;spacingTop=4;spacingBottom=4;"
    )
    if dash:
        style += f"dashed=1;dashPattern={dash};"
    style += extra
    cells.append(
        f'<mxCell id="{cell_id}" value="{esc(text)}" style="{style}" vertex="1" parent="{parent}">'
        f'<mxGeometry x="{x}" y="{y}" width="{w}" height="{h}" as="geometry"/></mxCell>'
    )


def line(cell_id, points, color=BLUE, sw=2.0, dash=None, arrow="block",
         end_arrow="block", start_arrow=None, parent="1"):
    style = (
        "edgeStyle=orthogonalEdgeStyle;rounded=0;orthogonalLoop=1;"
        f"jettySize=auto;html=1;strokeColor={color};strokeWidth={sw};"
        f"endArrow={end_arrow};endFill=1;endSize=7;startSize=7;"
        "fontFamily=Helvetica;fontColor=#2F3437;"
        "labelBackgroundColor=#FFFFFF;spacing=1;"
    )
    if start_arrow:
        style += f"startArrow={start_arrow};startFill=1;"
    if dash:
        style += f"dashed=1;dashPattern={dash};"
    pts = "".join(f'<mxPoint x="{x}" y="{y}"/>' for x, y in points)
    cells.append(
        f'<mxCell id="{cell_id}" value="" style="{style}" edge="1" parent="{parent}">'
        f'<mxGeometry relative="1" as="geometry"><mxPoint x="{points[0][0]}" y="{points[0][1]}" as="sourcePoint"/>'
        f'<mxPoint x="{points[-1][0]}" y="{points[-1][1]}" as="targetPoint"/>'
        f'<Array as="points">{pts}</Array></mxGeometry></mxCell>'
    )


def label(cell_id, x, y, w, h, text, fs=12, color=GRAY, bold=False,
          align="left", valign="middle", parent="1", bg="none"):
    style = (
        "text;html=1;whiteSpace=wrap;strokeColor=none;fillColor=none;"
        f"fontFamily=Helvetica;fontSize={fs};fontColor={color};"
        f"fontStyle={1 if bold else 0};align={align};verticalAlign={valign};"
        "spacing=0;spacingLeft=2;spacingRight=2;"
    )
    if bg != "none":
        style = style.replace("fillColor=none", f"fillColor={bg}")
    cells.append(
        f'<mxCell id="{cell_id}" value="{esc(text)}" style="{style}" vertex="1" parent="{parent}">'
        f'<mxGeometry x="{x}" y="{y}" width="{w}" height="{h}" as="geometry"/></mxCell>'
    )


# Figure background and panels.
box("fig-bg", 0, 0, W, H, "", fill="#FFFFFF", stroke="#FFFFFF", sw=0, extra="pointerEvents=0;")
box("panel-a", 15, 15, 854, H - 30, "", fill="#FFFFFF", stroke=GRAY, sw=1.3)
box("panel-b", 887, 15, 777, H - 30, "", fill="#FFFFFF", stroke=GRAY, sw=1.3)

# Panel headers.
box("a-badge", 32, 30, 34, 34, "A", fill=BLUE, stroke=BLUE, sw=0, fs=18, bold=True,
    extra="fontColor=#FFFFFF;")
label("a-title", 76, 29, 715, 36, "Shared switch datapath", fs=24, color="#1F2328",
      bold=True, valign="middle")
box("b-badge", 904, 30, 34, 34, "B", fill=BLUE, stroke=BLUE, sw=0, fs=18, bold=True,
    extra="fontColor=#FFFFFF;")
label("b-title", 948, 29, 650, 36, "Shared classifier, two service policies", fs=24,
      color="#1F2328", bold=True, valign="middle")

# Panel A ingress.
label("a-ingress-heading", 32, 76, 160, 24, "N ingress ports", fs=18, color="#1F2328", bold=True)
box("port-0", 32, 108, 145, 88, "", fill="#FFFFFF", stroke=GRAY, sw=1.2, rx=8,
    extra="align=left;verticalAlign=middle;")
label("port-0-title", 42, 118, 125, 28, "Source 0", fs=19, bold=True, color="#1F2328")
label("port-0-rv", 42, 148, 125, 35, "ready / valid", fs=17, color=BLUE)
label("port-dots", 90, 199, 30, 24, "...", fs=18, color=GRAY, bold=True, align="center")
box("port-last", 32, 230, 145, 88, "", fill="#FFFFFF", stroke=GRAY, sw=1.2, rx=8)
label("port-last-title", 42, 240, 125, 28, "Source N−1", fs=19, bold=True, color="#1F2328")
label("port-last-rv", 42, 270, 125, 35, "ready / valid", fs=17, color=BLUE)

label("a-format-heading", 32, 336, 163, 26, "105-bit descriptor", fs=17, color="#1F2328",
      bold=True)
label("a-format-fields", 32, 368, 163, 121,
      "Tag 32 b\nAddress 32 b\nOpcode 1 b\nLength 8 b\nPayload 32 b", fs=17)

# Panel A FIFO bank.
box("fifo-bank", 213, 91, 260, 350, "", fill=LIGHT_BLUE, stroke=BLUE, sw=1.6, rx=10)
label("fifo-title", 225, 101, 235, 50,
      "N per-source FIFOs\n16 entries × 105 b", fs=20, color="#1F2328",
      bold=True, align="center")
box("fifo-0", 228, 158, 230, 84, "", fill="#FFFFFF", stroke=GRAY, sw=1.0, rx=5)
label("fifo-0-title", 244, 163, 198, 23, "FIFO[0]", fs=17, bold=True)
for index in range(16):
    box(f"fifocell-0-{index}", 244 + 12.5 * index, 192, 10, 22, fill=LIGHT_BLUE, stroke=BLUE, sw=0.9)
label("fifo-0-head", 244, 217, 75, 20, "Head", fs=16)
label("fifo-0-tail", 366, 217, 75, 20, "Tail", fs=16, align="right")
label("fifo-dots", 337, 250, 24, 22, "...", fs=17, color=GRAY, bold=True, align="center")
box("fifo-n", 228, 278, 230, 84, "", fill="#FFFFFF", stroke=GRAY, sw=1.0, rx=5)
label("fifo-n-title", 244, 283, 198, 23, "FIFO[N−1]", fs=17, bold=True)
for index in range(16):
    box(f"fifocell-n-{index}", 244 + 12.5 * index, 312, 10, 22, fill=LIGHT_BLUE, stroke=BLUE, sw=0.9)
label("fifo-n-head", 244, 337, 75, 20, "Head", fs=16)
label("fifo-n-tail", 366, 337, 75, 20, "Tail", fs=16, align="right")
label("fifo-total", 224, 381, 238, 44, "6,720 descriptor bits (N4)\n44,404.0 AU", fs=17,
      color=BLUE, bold=True, align="center")

# Optional timestamps.
box("ts-bank", 213, 460, 260, 66, "", fill=PALE_GRAY, stroke=GRAY, sw=1.1, dash="5 4", rx=7)
label("ts-title", 222, 469, 242, 24, "Optional arrival timestamps", fs=17, color="#1F2328",
      bold=True, align="center")
label("ts-body", 222, 495, 242, 24,
      "2,048 b (N4), 13,532.7 AU", fs=17, color=GRAY,
      align="center")

# Policy and hold.
box("policy-slot", 504, 175, 150, 183, "", fill="#FFFFFF", stroke=GRAY, sw=1.4, rx=8)
label("policy-title", 512, 184, 134, 51, "Policy\nselection", fs=20, color="#1F2328",
      bold=True, align="center")
label("policy-signals", 510, 240, 138, 70,
      "cand_valid\ncand_source\ncand_ctx", fs=17, color="#1F2328", align="center")
label("policy-hint", 512, 314, 134, 29, "Selects one head", fs=16, color=GRAY,
      align="center")

box("hold", 694, 175, 142, 183, "", fill=LIGHT_ORANGE, stroke=ORANGE, sw=1.7, rx=8)
label("hold-title", 700, 184, 130, 33, "cxl_out_hold", fs=18, color="#A33B00", bold=True,
      align="center")
label("hold-body", 700, 220, 130, 127,
      "On stall, hold\nsource + context\n\nMux the selected\nFIFO head", fs=16, color="#1F2328", align="center")

label("link-label", 696, 363, 140, 48, "Memory link\n105 b, ready/valid", fs=16, align="center")
label("a-fire-rule", 495, 455, 355, 61,
      "Fire = out_valid AND out_ready\nOnly fire pops a head and commits grant/quota state.",
      fs=15, color="#7C3100", align="center")
# Architectural budget table.
box("budget-title", 32, 543, 819, 27, "Architectural bit budget at N = 4", fill="#FFFFFF",
    stroke=GRAY, sw=1.3, fs=18, bold=True, align="left")
cols = [("Policy", 32, 174), ("Descriptor", 206, 218), ("Timestamp", 424, 214),
        ("Queue + TS bits", 638, 213)]
for idx, (text, x, w) in enumerate(cols):
    box(f"budget-h-{idx}", x, 570, w, 30, text, fill=LIGHT_BLUE, stroke=GRAY, sw=1.0,
        fs=17, bold=True)
rows = [
    ("FCFS", "6,720 b", "2,048 b", "8,768 b"),
    ("Main", "6,720 b", "2,048 b", "8,768 b"),
    ("CGOF (OF)", "6,720 b", "2,048 b", "8,768 b"),
    ("RR1 / RR10", "6,720 b", "0 b (pruned)", "6,720 b"),
]
for r, row in enumerate(rows):
    y = 600 + 25 * r
    fill = "#FCEDE7" if row[0] == "RR1 / RR10" else "#FFFFFF"
    for c, text in enumerate(row):
        x, w = cols[c][1], cols[c][2]
        box(f"budget-{r}-{c}", x, y, w, 25, text, fill=fill, stroke=GRAY, sw=0.8, fs=17,
            bold=(c == 0), align="left" if c == 0 else "center",
            extra="spacingTop=1;spacingBottom=1;")
# Connect ingress to FIFO bank.
line("e-port0-fifo", [(177, 152), (213, 152)], color=BLUE, sw=2.5)
line("e-portn-fifo", [(177, 274), (213, 274)], color=BLUE, sw=2.5)
line("e-ts-optional", [(343, 441), (343, 460)], color=GRAY, sw=1.3, dash="5 4")

# FIFO to policy.
line("e-fifo-hold", [(473, 124), (764, 124), (764, 175)], color=BLUE, sw=2.4)
label("head-data-label", 498, 96, 260, 24, "Descriptor heads", fs=17, color=BLUE, align="center")
line("e-fifo-policy", [(473, 264), (504, 264)], color=GRAY, sw=1.8)
label("fifo-policy-label", 495, 363, 175, 61, "Policy inputs\nQueue state + timestamps*", fs=16, align="center")
label("ts-scope", 495, 426, 355, 23, "* Timestamped policies only", fs=16, align="center")
line("e-policy-hold", [(654, 264), (694, 264)], color=GRAY, sw=1.8)
line("e-grant-feedback", [(694, 205), (675, 205), (675, 160), (579, 160), (579, 175)],
     color=ORANGE, sw=1.8, dash="5 3")
label("grant-label", 510, 132, 154, 24, "Fire / grant", fs=16, color="#7C3100", align="center")
line("e-hold-link", [(836, 264), (857, 264)], color=BLUE, sw=2.4)

# Panel B classifier.
box("classifier", 905, 86, 742, 230, "", fill=LIGHT_BLUE, stroke=BLUE, sw=1.6, rx=9)
label("classifier-title", 925, 95, 340, 30, "Windowed history classifier", fs=21,
      color="#1F2328", bold=True)
label("classifier-sub", 1287, 96, 333, 25, "Production W = 5,000,000 cycles", fs=17,
      color=GRAY, align="right")
label("classifier-rules", 925, 137, 350, 157,
      "On fire: increment 23-bit B[h] and S.\n"
      "At window close (S > 0):\n"
      "10×N×B[h] < 3×S  →  UP\n"
      "N×B[h] > S       →  DOWN\n"
      "Otherwise → KEEP\n"
      "32-bit unsigned comparisons",
      fs=18, color="#1F2328")
box("classifier-divider", 1286, 134, 1.2, 164, "", fill=MID_GRAY, stroke=MID_GRAY, sw=0)
label("fsm-title", 1305, 125, 325, 27, "Class transitions", fs=19,
      color="#1F2328", bold=True, align="center")

# FSM states and edges.
box("fsm-h", 1320, 170, 66, 34, "H", fill="#FFFFFF", stroke=BLUE, sw=1.4, rx=12, fs=19, bold=True)
box("fsm-bh", 1535, 170, 66, 34, "B_H", fill="#FFFFFF", stroke=BLUE, sw=1.4, rx=12, fs=19,
    bold=True)
box("fsm-l", 1535, 244, 66, 34, "L", fill="#FFFFFF", stroke=ORANGE, sw=1.4, rx=12, fs=19,
    bold=True)
box("fsm-bl", 1320, 244, 66, 34, "B_L", fill="#FFFFFF", stroke=ORANGE, sw=1.4, rx=12, fs=19,
    bold=True)
line("fsm-h-bh", [(1386, 179), (1535, 179)], color=ORANGE, sw=1.5)
line("fsm-bh-l", [(1568, 204), (1568, 244)], color=ORANGE, sw=1.5)
line("fsm-l-bl", [(1535, 269), (1386, 269)], color=GREEN, sw=1.5)
line("fsm-bl-h", [(1353, 244), (1353, 204)], color=GREEN, sw=1.5)
line("fsm-bh-h", [(1535, 195), (1386, 195)], color=GRAY, sw=1.1, dash="4 3")
line("fsm-bl-l", [(1386, 253), (1535, 253)], color=GRAY, sw=1.1, dash="4 3")
label("fsm-down-1", 1386, 153, 149, 21, "DOWN", fs=16, color="#A33B00", bold=True, align="center")
label("fsm-down-2", 1578, 214, 59, 21, "DOWN", fs=16, color="#A33B00", bold=True)
label("fsm-up-1", 1386, 272, 149, 21, "UP", fs=16, color="#006D50", bold=True, align="center")
label("fsm-up-2", 1311, 214, 36, 21, "UP", fs=16, color="#006D50", bold=True, align="right")
label("fsm-cancel-bh", 1383, 198, 155, 21, "UP / KEEP / S = 0", fs=15, align="center")
label("fsm-cancel-bl", 1383, 229, 155, 21, "DOWN / KEEP / S = 0", fs=15, align="center")
label("fsm-note", 1294, 292, 344, 20,
      "Effective High: H, B_H   |   Low: L, B_L", fs=16, color=GRAY, align="center")

# Branch connectors to Main and CGOF.
line("branch-trunk", [(1237, 316), (1237, 339)], color=BLUE, sw=2.3, end_arrow="none")
line("branch-main", [(1237, 339), (1058, 339), (1058, 365)], color=BLUE, sw=2.3)
line("branch-cgof", [(1237, 339), (1444, 339), (1444, 365)], color=BLUE, sw=2.3)
label("classifier-share", 1247, 317, 286, 22, "Effective classes", fs=16,
      color=BLUE)

# Main branch.
box("main-branch", 905, 365, 306, 251, "", fill=PALE_GRAY, stroke=GRAY, sw=1.3, rx=9)
label("main-title", 919, 375, 278, 39, "Main - class-level turns", fs=21, color="#1F2328",
      bold=True, align="center")
label("main-rule", 919, 416, 278, 49,
      "10 fires per class turn\nOldest head within the class", fs=18, color="#1F2328",
      align="center")
box("main-low", 921, 475, 137, 40, "Low 50%", fill=LIGHT_ORANGE, stroke=ORANGE, sw=1.0,
    fs=18, bold=True)
box("main-high", 1058, 475, 137, 40, "High 50%", fill=LIGHT_BLUE, stroke=BLUE, sw=1.0,
    fs=18, bold=True)
label("main-caption", 919, 520, 278, 44, "1 Low + 3 High\nAll sources backlogged", fs=16, color=GRAY,
      align="center")
label("main-scope", 919, 570, 278, 33, "Class shares", fs=17, bold=True, align="center")

# CGOF branch.
box("cgof-branch", 1241, 365, 405, 251, "", fill=LIGHT_GREEN, stroke=GREEN, sw=1.5, rx=9)
label("cgof-title", 1255, 374, 377, 31, "CGOF (2:1, OF) - per-source credits", fs=20,
      color="#1F2328", bold=True, align="center")
label("cgof-rule", 1255, 407, 377, 46,
      "2-bit budgets: Low = 1, High = 2\nOldest eligible head (credit > 0)",
      fs=18, color="#1F2328", align="center")
label("credit-label", 1257, 451, 55, 21, "Credits", fs=15, color=GRAY)
label("cgof-share", 1257, 475, 55, 40, "Share", fs=15, color=GRAY)
share_left = 1311
for source_index, credits in enumerate((1, 2, 2, 2)):
    share_width = 46 * credits
    credit_left = share_left + (share_width - 19) / 2
    for credit_index in range(2):
        fill = GREEN if credit_index < credits else "#FFFFFF"
        box(f"credit-{source_index}-{credit_index}", credit_left + 10 * credit_index, 455, 9, 14,
            fill=fill, stroke=GREEN, sw=0.8, rx=4)
    box(f"cgof-share-{source_index}", share_left, 475, share_width, 40,
        "14.3%" if credits == 1 else "28.6%", fill=LIGHT_ORANGE if credits == 1 else LIGHT_BLUE,
        stroke=GRAY, sw=0.9, fs=15, bold=True, extra="spacing=0;")
    share_left += share_width
label("cgof-src", 1255, 520, 377, 20, "Source shares with the same backlog", fs=16, color=GRAY, align="center")
label("cgof-refill", 1255, 543, 377, 61,
      "Refill if no queued source has credit.\nFire commits refill and debits the winner.",
      fs=17, color="#1F2328", align="center")

# Hardware cost callout.
box("cost", 905, 629, 741, 71, "", fill=LIGHT_GREEN, stroke=GREEN, sw=1.4, rx=7)
label("cost-head", 917, 635, 716, 25, "N4: CGOF (2:1, OF) vs Main", fs=18, color="#1F2328", bold=True)
label("cost-deltas", 917, 663, 716, 24,
      "−0.268% cell area   |   +3 flip-flops   |   ≈ −0.13% matched power",
      fs=17, color="#1F2328")

xml = (
    '<mxfile host="app.diagrams.net" type="device">'
    '<diagram id="switch-datapath-v10" name="Switch datapath and credit gating">'
    f'<mxGraphModel adaptiveColors="auto" dx="0" dy="0" grid="0" gridSize="10" guides="1" '
    f'tooltips="1" connect="1" arrows="1" fold="1" page="0" pageScale="1" pageWidth="{W}" '
    f'pageHeight="{H}" math="0" shadow="0">'
    "<root><mxCell id=\"0\"/><mxCell id=\"1\" parent=\"0\"/>"
    + "".join(cells)
    + "</root></mxGraphModel></diagram></mxfile>"
)


def validate_layout(source: str) -> None:
    """Validate geometry bounds and ensure zero middle dots remain."""
    assert "\u00b7" not in source
    graph_cells = list(ElementTree.fromstring(source).iter("mxCell"))
    by_id = {cell.attrib["id"]: cell for cell in graph_cells}
    assert len(by_id) == len(graph_cells) and by_id["1"].get("parent") == "0"

    bounds = {}
    for cell_id, cell in by_id.items():
        if cell.get("vertex") == "1":
            geometry = cell.find("mxGeometry").attrib
            left, top, width, height = (float(geometry[key]) for key in ("x", "y", "width", "height"))
            bounds[cell_id] = left, top, left + width, top + height

    panel_ids = ("panel-a", "panel-b")
    for panel_id in panel_ids:
        assert "rounded=0;" in by_id[panel_id].attrib["style"], f"{panel_id} is rounded"
    for cell_id, (left, top, right, bottom) in bounds.items():
        if cell_id in (*panel_ids, "fig-bg"):
            continue
        assert any(
            panel_left + MIN_PANEL_MARGIN <= left and panel_top + MIN_PANEL_MARGIN <= top
            and right <= panel_right - MIN_PANEL_MARGIN and bottom <= panel_bottom - MIN_PANEL_MARGIN
            for panel_left, panel_top, panel_right, panel_bottom in (bounds[key] for key in panel_ids)
        ), f"{cell_id} crosses a panel margin"
    assert bounds["budget-title"][1] - bounds["ts-bank"][3] >= MIN_PANEL_MARGIN


if __name__ == "__main__":
    validate_layout(xml)
    OUT.write_text(xml, encoding="utf-8", newline="\n")
    print(f"Layout checked and saved to {OUT}")
