# ECE 509 final report

English academic LaTeX report, using the supplied first progress report's Letter-sized,
two-column Times layout, numbered sections, booktabs-style tables, and numeric references.
The report title and author line (Jay Chiang; Daniel Chou) follow that PDF. This is a course
report, not a claim of IEEE/ACM publication-template compliance or submission acceptance.

Evidence cutoff: **2026-10-21 Asia/Taipei**. Accepted starting snapshot:
`9141dfe3303d60b2f00747811eee80cb16db7269`.

## Files and editing

- [main.tex](main.tex): editable report, including abstract, shared architecture, policy semantics,
  verification, methodology, area/STA, qualified power, Algorithm-2 supplement, limitations,
  conclusion, AI acknowledgment, references and reproduction appendix.
- [generate_results.py](generate_results.py): standard-library-only data checks and generation of
  numerical tables/PGFPlots coordinates from the six accepted JSON/profile inputs.
- [generated/results.tex](generated/results.tex): generated presentation data, checked into Git
  so the LaTeX editor can compile immediately. Do not hand-edit numerical rows.
- [generated/evidence_manifest.json](generated/evidence_manifest.json): full input file digests,
  evidence snapshot, asserted matrix sizes and energy formula.
- [Final PDF](../../output/pdf/cxl-scheduler-final-report.pdf): local rendered deliverable, ignored
  with build products. Regenerate from source after checkout. PDF generation is separate from
  synthesis or verification; it does not launch SSH, Claude, or RTL tests.

Open this directory or `main.tex` in the Codex LaTeX editor to edit and preview. Preserve
the project folder: `main.tex` includes `generated/results.tex` and is not a standalone file.

## Rebuild

From `docs/final-report/` with Python 3 and PDFLaTeX already installed:

```sh
python generate_results.py
mkdir -p ../../output/pdf
pdflatex -interaction=nonstopmode -halt-on-error -output-directory=../../output/pdf -jobname=cxl-scheduler-final-report main.tex
pdflatex -interaction=nonstopmode -halt-on-error -output-directory=../../output/pdf -jobname=cxl-scheduler-final-report main.tex
```

PowerShell: replace `mkdir -p` with
`New-Item -ItemType Directory -Force ../../output/pdf | Out-Null`.
For MiKTeX, add `--disable-installer` to avoid installing missing packages automatically.
The actual build used this flag. No TeX distribution/package was installed by this report task.
An initially missing local `fancyhdr` dependency was removed by using the standard LaTeX
page-style mechanism; the desktop editor's compiler also compiled the project successfully.

Dependencies: article, geometry, fontenc, mathptmx, amsmath, booktabs, graphicx, array,
PGFPlots/TikZ, caption and hyperref. Figures are native vector LaTeX/PGFPlots, not screenshots.
Tables preserve the printed power precision; derived N16 cold energy uses integer pJ because
the printed total has only three significant figures. Energy includes leakage and is specific
to the measured traffic window. It is not marginal scheduler energy.

The generator's assertions check the complete 9-case matrix, common profile, positive timing
margins, 140 explicit constant-disabled checks, 14 clean equivalence outcomes and negative
control status, complete 27-case cold/3-case boundary power matrices, shared intended-traffic
hashes, ordering and measured fire counts. Pinned canonical JSON digests reject changed evidence
before any generated file is overwritten, independently of whitespace/line endings. Updating
those pins requires a deliberate manuscript/evidence review. These checks do not rerun EDA.

## Source PDF inspection and provenance

The following files are supplied outside the repository in its parent directory. They were
available and inspected during report preparation on 2026-10-21; none is copied into Git.
Historical frozen-spec statements about then-unavailable PDFs are left intact.

| Supplied source | Inspection used | SHA-256 |
| --- | --- | --- |
| `ECE509.pdf` | All five pages rendered/read; format, title, author line, original scope and proposed evaluation | `7703ac42b732f4f1e21aac4536a048a8a97424b400bc45ef070a57345968913a` |
| `FAI-CXL_An_Efficient_Hardware-Accelerated_Fairness-Aware_CXL_Memory_Pool_Management_with_Fine-Grained_Cacheline-Level_Interleaving.pdf` | Title/author/abstract metadata; complete Algorithm 2 page 5 text and rendered page | `817105335c362b8a95b934e852efd8764ef97c19fd88f8b8a760d1cee4c84366` |
| `BLISS.pdf` | Title/authors/report identifier/abstract for related-work framing; no reused numerical baseline | `8b4e74c8d9eba0a0f2973a54deb69b67a8087beede8d1a19ab01bf99db6f6f0c` |

The FAI paper's stored-target assignments and KEEP behavior agree with the approved
supplementary interpretation. Its dispatch statements do not uniquely specify the project's
one-output 10/10 schedule. The final report clearly labels that reconstruction, retains Main
as the primary baseline, and does not silently revise Spec v1.0.

## Evidence boundaries

Use the latest accepted outcomes in [DEVELOPMENT_REPORT](../DEVELOPMENT_REPORT.md),
[STATUS](../STATUS.md), the per-milestone verification reports, and the five PPA/equivalence
JSON datasets. Older dated NOT_RUN/RUNNING statements remain historical checkpoints; they
are not current missing experiments and are not rewritten to invent past completion.

Accepted area/STA is the **entire v2 matrix**, not a mixture of v1/pilots and v2. Supplemental
Main/Algorithm-2 source, original cold-power tooling, and newer supplementary tooling have
distinct recorded revisions. Formality bridges relate current Main RTL to accepted netlists.
Do not add repeated model collections or vector-file comparisons as new RTL coverage.

All power is qualified zero-delay/pre-layout estimation. The N4 boundary sample has 50 times
the natural classification-event density. Cold transient X and FCFS/RR table-range warnings
remain explicit. No Fmax, full-CXL, generalized fairness, physical/multicorner signoff,
Algorithm-2 power or trained N8/16 power result is claimed. Raw commercial artifacts are
ignored, locally retained evidence; copying tracked summaries alone does not archive them.

## Delivery checks

Build/render results, final PDF hash/page count, final-log diagnostics and source/data checks
are recorded in [QA.md](QA.md). The source and local PDF are both reviewable; further author
editing changes the PDF hash and requires a fresh compile/render check.
