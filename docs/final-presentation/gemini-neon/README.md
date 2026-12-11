# ECE 509 Final Presentation — Independent `gemini-neon` Edition

Complete, editable presentation package for **ECE 509 / CS 598 HPN (Fall 2026, UIUC)**, Wednesday, December 9, 2026.

- **Deck:** `deck/ECE509_Final_Presentation.pptx` (26 physical slides: 11 logical main slides in 17 build frames + 1 Q&A pause slide + 1 Backup divider + 7 Backup slides B1–B7)
- **PDF export:** `deck/ECE509_Final_Presentation.pdf` (exported with desktop Microsoft PowerPoint 16.0 from the exact approved PPTX, SHA-256 `840dc4900387aeef7ef1566eaab1d289be269eff6e35c77279d4b891af8c289c`; 26 pages, zero MuPDF structure-tree warnings)
- **Slide previews:** `deck/preview/slide-01.png` through `slide-26.png` (regenerated at 180 dpi / `2400 x 1350` directly from the native Office PDF)
- **Spoken script:** `script.md` (867 spoken words = 6:40 at 130 WPM, embedded verbatim into native PPTX presenter notes; plus 50 optional words / 23.1 s running-late cut list)
- **Q&A crib sheet:** `qa-notes.md` (14 scan-ready Q&As, top 5 most likely first)
- **Figures & report crops:** `assets/` and `assets/report/`

---

## How to Rebuild Everything (from Repository Root)

Requires Python with `python-pptx`, `matplotlib`, `PyMuPDF` (`fitz`), and `Pillow`, plus LibreOffice (`soffice.com` / `soffice.exe`) for PDF export.

```powershell
# 1. Regenerate all drawn figures (300 dpi) and PDF report crops (350 dpi)
python docs/final-presentation/gemini-neon/assets/make_figures.py

# 2. Rebuild the editable PowerPoint deck (reads assets/ and script.md)
python docs/final-presentation/gemini-neon/deck/build_deck.py

# 3. Validate OOXML schema, relationships, and native charts
python "<skills-dir>/pptx/scripts/office/validate.py" docs/final-presentation/gemini-neon/deck/ECE509_Final_Presentation.pptx

# 4. Export PDF — Preferred: Desktop Microsoft PowerPoint (matches the distributed PDF)
#    Why: LibreOffice's impress_pdf_Export emits MuPDF "No common ancestor in structure tree"
#    warnings on this deck, whereas desktop Microsoft PowerPoint 16.0 exports a clean 26-page
#    PDF with exact native chart rendering and zero MuPDF warnings.
#    Steps in Microsoft PowerPoint:
#      1) Open docs/final-presentation/gemini-neon/deck/ECE509_Final_Presentation.pptx
#      2) File -> Export -> Create PDF/XPS Document -> Create PDF/XPS
#      3) Save as docs/final-presentation/gemini-neon/deck/ECE509_Final_Presentation.pdf
#         (Standard publishing quality; do not modify slides if reproducing the verified build.)
#
#    Optional headless fallback (only when desktop PowerPoint is not used):
#      & "C:\Program Files\LibreOffice\program\soffice.com" `
#        "-env:UserInstallation=file:///<temp-dir>/lo-profile-gemini-neon" `
#        --headless --convert-to pdf `
#        --outdir docs/final-presentation/gemini-neon/deck `
#        docs/final-presentation/gemini-neon/deck/ECE509_Final_Presentation.pptx

# 5. Render slide previews (slide-01.png .. slide-26.png at 180 dpi = 2400x1350)
python -c "import fitz, pathlib; d=fitz.open('docs/final-presentation/gemini-neon/deck/ECE509_Final_Presentation.pdf'); out=pathlib.Path('docs/final-presentation/gemini-neon/deck/preview'); [p.get_pixmap(dpi=180).save(str(out/f'slide-{i+1:02d}.png')) for i,p in enumerate(d)]"
```

> **Verified distributed PDF note:** The distributed `deck/ECE509_Final_Presentation.pdf` (2,249,093 bytes, SHA-256 `6394b55f1c2548117979e53b32ac75ffb28bac4db973b296d5d6f1aacfdc7688`) was exported in desktop Microsoft PowerPoint 16.0 from `deck/ECE509_Final_Presentation.pptx` (SHA-256 `840dc4900387aeef7ef1566eaab1d289be269eff6e35c77279d4b891af8c289c`, logged in `.setup-logs/implementation/presentation-20261207/gemini-neon/powerpoint-check.json`). On Slide 7 (`slide-12.png`), the native Office curve endpoint reads `38.5` while the adjacent editable callout reads `38.50`; both denote the exact same verified measurement (`38.50` cycles at `H = 8`).

---

## Source Traceability Table (Every Slide & Figure)

Primary source of truth: `<local-downloads>/ECE509_Final_Report.pdf` (7 pages). Related-work checks: `docs/final-presentation/related-work-notes.md`.

| Physical Slide(s) | Logical Slide | Asset / Chart | Numbers & Claims Traceability |
|---:|:---:|---|---|
| 1 | 1 (Cover) | Editable native cover | Title, authors (`Jay Chiang`, `Daniel Chou`), course (`ECE 509 / CS 598 HPN`): Final report p. 1 & `OUTLINE.md`. Date (`Wednesday, December 9, 2026`): course schedule. |
| 2–3 | 2 | `assets/port-analogy-1.png`, `port-analogy-2.png` | 16 hosts, per-host 16-entry FIFOs, 1 request/cycle arbiter, 8-request burst: Report §1 (p. 1), §3 (p. 2), §6.1 (p. 2). |
| 4 | 3 | `assets/time-scales-1.png` | CXL-CCL [9] switched memory pool (§2.2/Fig. 1, pp. 3–4), Pond [2] spare memory, Levis et al. [3] cost/complexity/utility, TPP [6] OS page placement, MemChannel [7] 100 µs host scheduling window, our cycle-level lossless-queue arbiter: Report §2–3 (pp. 1–2) & `related-work-notes.md`. |
| 5 | 4 | Editable native cards | RR-1 16-host burst FCT `17.94 -> 72.56` cycles (`H = 1 -> 8`), area `316.55 kAU`, path `6.24 ns`: Report §3 (p. 2), Table 2 & Table 3 (p. 5). FAI-10 baseline following FAI-CXL [12] 10-turn quotas: `+38.2%` area (`437.62 kAU`), `23.84 ns` path, 32-bit time stamps: Report §3–5 (p. 2), §8.2 (p. 4), Table 2 (p. 5), `related-work-notes.md`. |
| 6–8 | 5 | `assets/grant-timeline-1.png` .. `-3.png` | 3 busy hosts (`B0–B2`) + 1 light host (`X`) with 8-request burst; RR-1 1:1 (8 rounds) vs. 2:1 credits (4 rounds); rate-based classifier (`W = 5M` cycles, Eq. (1)), dynamic training at 4 hosts, preset classes at 16 hosts; DRR [16] quantum analogy: Report Fig. 1(b)–(c) & §6.1–6.2 (p. 3), §7 (p. 4), `related-work-notes.md`. |
| 9–10 | 6 | Editable native flow & formula | Two-step simplification (`CGOF -> CGRR`), 32-bit time stamps + 16-way age compare removed, simple scaling `~8(H+1) -> ~4(H+2)`: Report §6.2–6.4 (p. 3), §8.2 (p. 4). |
| 11–12 | 7 | Native editable XY chart (`assets/burst-fct-1..2.png` also exported) | **Multi-host (`N = 16`, 20 seeds):** RR-1 `17.94, 26.08, 41.98, 72.56` cycles (Report §8.3, Table 3, Fig. 2(a), p. 5); CGRR `38.50` cycles at `H = 8` (`46.9%` lower, `1.88x` faster: Report Abstract p. 1, §8.3 & Table 3 p. 5); intermediate CGRR `H = 1, 2, 4` (`13.48, 17.15, 24.37`) plotted in Fig. 2(a) and confirmed from `artifacts/implementation/v11-n16-rtl-20261129/rtl-summary.json` (all within `<= 0.35` cycles of CGOF per §8.3 p. 5). **Separate isolated control (1 light host, Eq. 2):** `53.3%` predicted vs. `53.2%` measured slope drop (`95% CI 52.8–53.6%`, `R² = 1.000`): Report §6.4 (p. 3), §8.3 (p. 5). |
| 13–14 | 8 | 3 native editable column charts (`assets/hardware-cost-1..2.png` also exported) | Pre-layout 32 nm SAED32 at `N = 16` (whole switch incl. FIFOs, 25 ns clock, zero-delay SAIF 100k-cycle power): Area (`316.55, 437.62, 436.77, 336.31 kAU`), Power (`10.33, 13.76, 13.75, 10.68 mW`), Critical path (`6.24, 23.84, 23.75, 12.35 ns`); CGRR vs. RR-1 `+6.24%` area (Table 2 rounds to `+6.2%`), `+3.4%` power; CGRR vs. CGOF `-48%` path, `-23.0%` area, `-22.3%` power: Report §8.2 (p. 4), Table 2 (p. 5). |
| 15 | 9 | Editable 3-row decision map | 4-busy + 12-light load sweep (`0.806` capacity, joint targets `<= 40 / <= 48` cyc): CGRR `2.0x` RR-1 allowable load on 20-seed mean (`0.806` vs `0.40`), `2.7x` at `>= 18/20` seeds (`0.806` vs `0.30`): Report §8.4 & Fig. 3 (p. 5). Closed-loop losses: CGRR `-7.7%` weighted speedup vs. RR-1 at `(1, 40)`; FAI-10 `-37.0%` at `(1, 40)` and `50–70%` pass rate at high load (`>= 0.70`); CGOF `+4.3%` to `+24.5%` across all 5 settings: Report §8.4–8.5, Fig. 4 & Table 4 (pp. 5–6). |
| 16 | 10 | Editable takeaway + 3 stat cards + limits | Conclusion sentence & 3 headline numbers (`72.56 -> 38.50`, `+6.24%` area / `+3.4%` power, `23.75 -> 12.35 ns`); limits (preset classes at 16 hosts, pre-layout synthesis, no CXL framing/DRAM timing): Report Abstract (p. 1), §9–10 (p. 6). |
| 17 | 11 | Editable AI attribution cards + full notes record | Project: Claude Code (RTL Agent Team) & Codex (`docs/DEVELOPMENT_REPORT.md` & submitted report p. 6). Presentation: Grok (outline), Antigravity / Gemini 4 Neon (this edition), Codex coordinator (evidence & deliverable review). Team owns results & final personal review (present tense). |
| 18 | Closing / Q&A | Editable Q&A pause slide | Same takeaway & 3 headline numbers from Slide 10; silent pause before backups. |
| 19 | Backup Divider | Editable 7-item index | Mirrors `OUTLINE.md` backup table (B1–B7). |
| 20 | B1 | `assets/report/eq2_formula.png` | Eq. (2) `E[Tw] = (B/w - 1/2)H + B + 1/2`, 2:1/4:2/10:5 round-size test (`3.45/4.35/7.90` P99, `9.20/11.00/12.00` stall), `w > 2` not built: Report §6.2 & §6.4 (p. 3), §9 limit (2) (p. 6). |
| 21 | B2 | `assets/report/table3_h8_metrics.png` | `H = 8` Table 3 (`15.01` vs `38.50` vs `72.56`), `-37.0%` at `(1, 40)`, `50–70%` pass rate at `>= 0.70`, `+38.2%` area & `23.84 ns` path: Report Tables 2–3 (p. 5), §8.4–8.5 (pp. 5–6). |
| 22 | B3 | `assets/report/table1_n4_trained.png` | 4-host 10M-cycle trained Table 1 (`12.35` CGOF vs `16.65` RR-1 vs `21.05` FAI-10); 16-host share audit (`1.875% / 6.25%` limits, CGRR `2.30–5.63%`, CGOF `6.42–6.54%`, Bulk `3.70% / 5.38%`): Report §8.1 Table 1 (p. 4), §9 limit (1) (p. 6). |
| 23 | B4 | `assets/report/fig4_closed_loop.png` | Closed-loop Figure 4; highlights CGRR's orange `-7.7%` bar at `(1, 40)` separately from FAI-10's `-37.0%`; lone Bulk host share `17.2%` vs `8.5%`: Report §8.5 & Fig. 4 (p. 6). |
| 24 | B5 | `assets/report/table2_hardware.png` | Table 2 (`25 ns` relaxed clock, 32 nm SAED32, pre-layout, zero-delay SAIF 100k-cycle seed 509): Report §7 (p. 4), Table 2 (p. 5), §9 limit (3) (p. 6). |
| 25 | B6 | `assets/report/fig3_load_sweep.png` | Figure 3 load sweep (4 Bulk + 12 Bursty, 90% ready, `40 / 48` cycle SLOs, `0.806` capacity, `2.0x` mean / `2.7x` per-seed `>= 18/20`): Report §8.4 & Fig. 3 (p. 5). |
| 26 | B7 | `assets/report/fig2_multi_bulk.png` | Figure 2 multi-Bulk & scatter; WFQ [15] / DRR [16] comparison: Report §4 (p. 2), Fig. 2 (p. 5), `related-work-notes.md`. |

---

## Checklist: What the Team Must Still Do by Hand

1. **Assign Speaker A (Slides 1–6) and Speaker B (Slides 7–11)** between Jay Chiang and Daniel Chou, and replace `"my teammate"` on Slide 6's handover line with the actual name if desired.
2. **Personally review slides, native notes, and AI attribution** before delivery; desktop PowerPoint 16.0 rendering has already been verified, so the remaining personal visual check is on the classroom computer.
3. **Rehearse live together with a 7:00 countdown timer**, practicing the 6 build clicks and the Speaker A→B handover; practice using the `(Optional)` cut list in `script.md` if pace runs slightly slower than 130 WPM.
4. **Test the `.pptx` on the classroom presentation computer** (or bring the verified native Office `.pdf` backup) and verify Presenter View displays the embedded notes and Q&A jump numbers (`B1–B7` = physical slides `20–26`).
