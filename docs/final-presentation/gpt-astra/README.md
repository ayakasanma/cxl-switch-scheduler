# Presenting the GPT-6.2 Astra edition

Open `deck/ECE509_Final_Presentation.pptx` in Presenter View. Speaker A has physical slides 1–10 and Speaker B has slides 11–17. Advance once more to the silent closing slide, physical slide 18. Leave it on screen during questions. Use the jump numbers in `qa-notes.md` when an answer needs a backup. Physical slide 19 is the divider.

`script.md` contains the English speech, click cues, counted words, timing and three optional cuts. The PPTX holds native, frame-specific notes. `deck/ECE509_Final_Presentation.pdf` and `deck/preview/slide-01.png` through `slide-26.png` show the same 26 physical slides. The PDF is audience-facing and contains no presenter notes.

## Rebuild locally

From the repository root, using the installed Python with PyMuPDF and Pillow, Node.js, PptxGenJS 4.0.1 and LibreOffice Impress, run:

```powershell
python docs/final-presentation/gpt-astra/assets/make_figures.py
node docs/final-presentation/gpt-astra/deck/build_deck.js
python docs/final-presentation/gpt-astra/deck/check_deck.py
```

The first command reads the submitted PDF in the current user's Downloads directory. Set `ECE509_REPORT` to the file if it lives elsewhere. The figure source checks its SHA-256 before using any coordinates. It reads the project scaling CSV, checks the PDF’s underlying plotted coordinates, writes the chart data, renders ten 300-dpi figure frames and crops the report exhibits at 600 dpi. All temporary figure decks and LibreOffice profiles live in the edition folder and are removed after use. `SOFFICE` may point to a different LibreOffice executable.

The second command reads the chart data, crops and script. It builds the editable deck, refreshes script counts and timing, and exports the PDF and the PNG previews. It uses the available `pptxgenjs` package or the Codex-bundled installation in the current user's runtime cache. To edit the talk, change spoken text and logical headings in `script.md`, keeping the click lines. To edit the data, change the commented evidence block in `assets/make_figures.py` and rebuild both stages. The generator checks data against the pinned submission, so a revised submission needs a deliberate update to the evidence pin. For a last-minute change directly in PowerPoint, edit the relevant build frames and save a presentation copy.

The last command reads the saved PowerPoint package and exported pages, checks the notes against the script and counts eight native charts with embedded workbooks. It also checks all 26 rendered page bounds and sizes. The installed PPTX skill's `scripts/office/validate.py` independently checks the Office schema and package relationships. No additional package was installed.

## Source map

Report pages below refer to the submitted seven-page PDF. Citations to the original readings follow `../related-work-notes.md`. The physical numbering is identical in PowerPoint, the PDF and the PNG filenames.

| Logical slide and physical page | Figure or exhibit | Origin of the claims and numbers |
|---|---|---|
| 1 · 1 | Editable cover | Report title and authors, p. 1. Course and December 9, 2026 date from the shared outline/course schedule. The cover diagram illustrates the two-to-one budget in §6.2, p. 3. |
| 2 · 2–3 | `port-analogy-1/2` | One of 16 queues, one shared output and eight-request burst from §§1, 3, 6.1, pp. 1–2 and Fig. 1, p. 3. Dots and queue blocks are schematic. |
| 3 · 4 | `time-scales-1` | Project §§1, 3–4, pp. 1–2. CXL-CCL §2.2/Fig. 1, TPP abstract, and MemChannel §4.3 via the checked paper notes. The port makes one selection on a ready cycle. No software scheduling period is asserted. |
| 4 · 5 | Two editable baseline columns | §3, p. 2, §8.3 and Table 2, p. 5. RR-1 rises from 17.94 to 72.56 cycles as H rises from 1 to 8. FAI-10 uses ten requests per class turn and has about 38% more whole-switch area at N=16. Published FAI-CXL, pp. 5 and 7, for classes and quotas. |
| 5 · 6–8 | `grant-timeline-1/2/3` | Fig. 1(c) and §§6.1–6.4, p. 3. B0/B1/B2 and X represent three busy servers and one light server. The aligned eight-request example takes eight 1:1 rounds or four 2:1 rounds. §6.1 shows how service counts drive the classifier. |
| 6 · 9–10 | Editable rule comparison and formula | §§6.2–6.4, p. 3. CGOF orders by timestamp, CGRR rotates among eligible queues. The simplified expressions 8(H+1) and 4(H+2) are the aligned intuition for eight requests. Eq. (2) adds the random-phase and entry effects. |
| 7 · 11–12 | `burst-fct-1/2`, editable XY charts | §8.3, Fig. 2(a) and Table 3, p. 5. Sixteen hosts, 20 seeds, H=1/2/4/8. RR-1 17.94/26.08/41.98/72.56. CGRR 13.48/17.15/24.37/38.50. Reduction at H=8 is 46.9%. The separate single-light-host control checks the 53.3% predicted versus 53.2% measured slope reduction, 95% CI 52.8–53.6%. |
| 8 · 13–14 | `hardware-cost-1/2`, editable bar charts | Table 2, p. 5 and §8.2, p. 4. In RR-1/FAI-10/CGOF/CGRR order: area 316.55/437.62/436.77/336.31 kAU, power 10.33/13.76/13.75/10.68 mW, path 6.24/23.84/23.75/12.35 ns. Area +6.24% and power +3.4% relative to RR-1. Path −48% relative to CGOF. |
| 9 · 15 | Editable three-row choice map | Fig. 3 and §8.4, p. 5, Fig. 4 and Table 4, p. 6. The 2.0× load result uses four busy and twelve light servers. At (H,Tcomp)=(1,40), CGRR loses 7.7% in weighted speedup. FAI-10 serves rare isolated bursts quickly. |
| 10 · 16 | Takeaway and limits | §7, p. 4 and §§9–10, p. 6. Dynamic classification was trained at four hosts. The 16-host comparisons preset the labels. All synthesized costs are pre-layout. |
| 11 · 17 | Editable AI attribution and extended notes | AI Use Acknowledgment, p. 6. `docs/DEVELOPMENT_REPORT.md`, project agent roles. The assignment records Grok, Codex/GPT-6.2 Astra and coordinating Codex roles. Team owns the results and final review. |
| Closing · 18 | Three headline numbers | Tables 2–3, p. 5 and §8.2, p. 4. Same 46.9% burst result, +6.24% area versus RR-1 and −48% path versus CGOF. |
| Divider · 19 | Backup navigation | No new result. |
| B1 · 20 | Eq. (2) | Full equation and surrounding discussion, §6.4, p. 3. B requests, w turns, H busy servers. Values above w=2 were not implemented. |
| B2 · 21 | Table 3 with caption | Table 3, p. 5 (all five rows, H=8, 20 seeds). The accompanying 50–70% seed pass rate is from the separate load sweep, §8.4, p. 5. The 23.84 ns path is from Table 2, p. 5. |
| B3 · 22 | Eq. (1) with preset-class discussion | §6.1 and Eq. (1), p. 3, and §9 limit 1, p. 6. Light CGRR share 2.30–5.63%, demotion threshold 6.25%, promotion threshold 1.875%. |
| B4 · 23 | Fig. 4, first category | Fig. 4 and §8.5, p. 6. H=1, 40 compute cycles, weighted speedup versus RR-1: CGRR −7.7%, FAI-10 −37.0%. |
| B5 · 24 | Table 2 with caption | §7, p. 4, Table 2, p. 5, §9 limit 3, p. 6. 25 ns target = 40 MHz. The original table includes all seven implementations, 32 nm, a 100k-cycle trace and seed 509. |
| B6 · 25 | Fig. 3(a) plus both targets | Fig. 3 and §8.4, p. 5. Four busy hosts and 12 light hosts, 90% memory readiness, capacity 0.806 busy requests/cycle. At the 99th percentile, targets are 40 cycles/request and 48 cycles/burst. The criteria are seed means or at least 18 of 20 seeds passing both targets, corresponding to 2.0× or 2.7× the RR-1 load. Complete two-panel figure with caption is in `assets/report/figure-3.png`. |
| B7 · 26 | Fair-queueing paragraph | §4, p. 2 and §§6.2–6.3, p. 3. Original DRR paper, p. 4, via the related-work notes. |

`assets/report/` also includes the complete captioned Figures 2, 3 and 4, Tables 1–4 and the full Eq. (2) passage. Their filenames match the submitted PDF's numbering. The seven-page contact sheet records the inspected submission. The analysis script checks eight chart coordinates against `artifacts/implementation/v11-n16-rtl-20261129/rtl-summary.csv` (benchmark B1, policy `RR1` and `CGOF (2:1, RR)`) and the vector line coordinates of the submitted Figure 2(a). The older generator was consulted for provenance and colors. CGRR stays orange, CGOF blue and FAI-10 dark grey. RR-1 uses the neutral grey requested in the brief instead of the old chart’s green.

## Team handoff

Assign the A/B roles, rehearse the handoff and the physical slide changes with a timer, confirm final wording and attribution, and check Presenter View on the classroom computer. The timing estimate is 130 English words per minute. The live rehearsal will establish each speaker’s pace. The talk stops on physical slide 18. Q&A has its own three-minute allowance.

