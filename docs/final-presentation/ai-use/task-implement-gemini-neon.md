# Task: build the complete ECE 509 final presentation (version `gemini-neon`)

Two students give a 7-minute talk in class on Wednesday, 12/09. You build everything they need for it: the figures, the spoken script, the notes for the question period, and the PowerPoint deck. They will rehearse from what you hand over and make their last edits by hand in PowerPoint, so the result has to be correct, complete and easy to edit.

A second version is being built at the same time, from this same brief, by a different AI model, in `docs/final-presentation/gpt-astra/`. The team will compare the two versions and use the better one, or combine them. The comparison is only useful if the versions are independent, so do not read or edit that folder.

## Read first

1. `docs/final-presentation/OUTLINE.md`. The shared brief: the audience, the cashier analogy that runs through the talk, the 11-slide plan with a time budget for each slide, the numbers each slide uses, the backup slides, and the rules. The story and the slide order are decided there. The wording, the layout and the visual design are yours.
2. The submitted final report, `<local-downloads>/ECE509_Final_Report.pdf` (7 pages). It is the source of truth for every number and every claim. Read all of it, and render its pages to images so that you see the figures and tables (PyMuPDF, `import fitz`, is installed).
3. `docs/final-report/generate_v12_figures.py` and `docs/final-report/generated/figures/v12/`. These made the report's figures. Reuse the colour the report gives each policy. Their data comes from an earlier version and may differ from the final report; where they differ, the final report PDF wins.
4. `docs/final-presentation/related-work-notes.md`. This file does not exist yet. Another worker is checking every statement the talk plans to make about other people's papers against those papers, and will put its verdicts and safe wording there. You will get a message when it is ready. Start the rest of the work now. Before you finish slides 3 and 4 and the Q&A notes, read that file and follow it. If it still has not appeared when everything else is done, keep slides 3 and 4 to what the report's Sections 1 and 4 say, and state in your report that the notes were not available.

## The situation

- The talk is in English. Both speakers are non-native speakers and will be nervous. The time limit is hard: the instructor stops the talk at 7:00. Three minutes of questions follow.
- The listeners are networking graduate students. They have not read the report and do not know chip design. They hear each sentence once and see each slide for under a minute, some of them from the back row.
- The instructor, Prof. Radhika Mittal, grades the talk. She chose the class readings and is the first author of IRN, which the report cites as [10]. A sentence that misstates a paper she wrote or assigned costs the team credibility, so on other people's work a careful sentence that is exactly right beats a vivid one that is slightly off.
- What the team asked for, in their words: go from simple to deep, so that a listener with no background at all follows the talk; the story must flow; ties to the references and to papers the class read are welcome where they come naturally, and should not be forced.
- The hard part is restraint. The report has seven pages of results and the talk has seven minutes. The outline has already chosen what to leave out. A slide with one figure and one sentence that the back row understands is the goal; a slide that shows everything is a failure here.

## What to make

Everything goes under `docs/final-presentation/gemini-neon/`.

### A. Figures: `assets/`

Each figure is on screen for under a minute, so it carries one message, with few elements and large labels, and the message is stated in the figure's own labels. Leave the slide title out of the image; the deck adds it as text.

Make every figure for a 16:9 slide (the picture area is about 12 x 5.5 inches). The smallest text is at least 16 pt at that size. White background. The same policy has the same colour in every figure: our design (CGRR) gets the strongest colour, round-robin (RR-1) a neutral grey, FAI-10 a third colour. Do not rely on telling red from green. Label lines and bars directly where you can, in place of a legend.

Where the speaker builds a figure up step by step, export one image per step. Each is a full frame that adds to the one before, with the same axes and layout, so that nothing jumps when the slide advances.

| ID | Slide | What it shows | Build steps |
|---|---|---|---|
| `port-analogy` | 2 | Left: several lines of people feeding one cashier. Right: the same shape as hardware: one queue per host, feeding a box labelled "arbiter", feeding one memory device. Draw 4 lines and "... 16 in total", not 16. Mark the busy lines (always full) and one light line that holds a group of 8. Simple flat shapes are fine. | 2: analogy alone; analogy with the hardware mapping |
| `time-scales` | 3 | Who decides what, and how often: software page placement, a transport that paces hosts, and the arbiter that decides in every clock cycle. Take the wording and any time scale from the report's Sections 1 and 4 and from the related-work notes. Where neither gives a number for a layer, use words and no invented number. | 1 |
| `grant-timeline` | 5 | The report's Figure 1(c), redrawn large: 3 busy servers (B0, B1, B2) and one light server X with an 8-request burst. Row 1, round-robin: B0 B1 B2 X repeated; the burst is done after 8 rounds. Row 2, credits 2:1: B0 B1 B2 X X repeated; done after 4 rounds. Colour the X grants strongly and the busy grants pale. Mark where each burst finishes. Check the grant order against the report's figure. | 3: row 1; rows 1 and 2; rows 1 and 2 with an "8 rounds -> 4 rounds" callout |
| `burst-fct` | 7 | Mean burst completion time in cycles against the number of busy servers H = 1, 2, 4, 8, at 16 hosts. Two lines only: RR-1 and CGRR. Annotate the H = 8 points with their values (72.56 and 38.50) and the gap ("46.9% lower"). Take every plotted point from the report (Figure 2(a), Table 3, the text). If the report shows a value only as a plotted point, take it from the repo's plot data and confirm that it matches the report's figure; list every value you could not confirm. | 2: RR-1 alone; RR-1 and CGRR |
| `hardware-cost` | 8 | Three small bar panels side by side: area, power, slowest path (the report says critical path). Four bars each: RR-1, FAI-10, CGOF, CGRR, from the report's Table 2. Print the value on each bar. Annotate CGRR against RR-1 on area (+6.24%) and power (+3.4%), and against CGOF on the path (-48%). Give each panel a plain-word subtitle that a networking student understands, such as "Area: how much silicon" and "Slowest path: limits the clock speed". Bars start at zero. | 2: RR-1, FAI-10 and CGOF; then with CGRR |
| `report/` crops | backup | Crops straight from the final report PDF at 300 dpi or more, for the backup slides: Figure 2 (both panels), Figure 3, Figure 4, Tables 1 to 4, and Equation (2) with the sentence around it. Crop tightly and keep the caption. | none |

Files: `assets/make_figures.py` regenerates every figure and crop when run from the repo root. Keep the numbers in one clearly marked block near its top, each with a comment that names the page and the table or figure of the report it comes from. Write each drawn figure as `<id>-<step>.png` at 300 dpi.

### B. The spoken script: `script.md`

For each of the 11 slides, in order: the slide title and its time budget; the words to say, in full sentences, exactly as spoken; `[CLICK]` on its own line wherever the slide advances a build step; a short stage direction in brackets where the speaker should point at something; and the word count of that slide. Mark which speaker says it: Speaker A for slides 1-6, Speaker B for slides 7-11. Write the handover between slides 6 and 7 as one short spoken line.

At the end of the file: a table of slide, time budget, word count and estimated time at 130 words per minute, with totals; and a "running late" list of sentences marked optional in the script, in the order to drop them, with the seconds each one saves. The talk must still make sense with all of them dropped.

Requirements:

- **Length.** At most 880 spoken words in total, which fits 6:55 at 130 words per minute with a few seconds left for slide changes. Count the words with a script, not by eye. Keep each slide within about 10% of its budget.
- **Written for the ear.** Short sentences in plain words, one idea per sentence. Say the point of each slide first, then support it. Repeat a key noun where "it" or "this" could lose the listener. Round numbers when speaking ("about 73 cycles", "about 6 percent"); the exact values are on the slide.
- **Easy to say.** Prefer words that are easy for non-native speakers to pronounce. Write numbers and symbols the way they are spoken ("two to one", "eight times H plus one").
- **Terms.** Introduce each new term once, in one plain sentence, before using it: arbiter, burst, credits (turns per round; not link flow-control credits), area, slowest path. Say "busy server" and "light server". Do not say Bulk, Bursty, HP, LP, FCT, P99, SLO, PPA, RTL or SAIF out loud; say the idea in words ("the time until the last request of the burst is served").
- **Story.** Keep the cashier analogy alive through slides 2 to 6 and return to it once in the takeaway. The last sentence of each slide leads to the first sentence of the next.
- **Honesty.** Say plainly where the design loses (one busy server; the closed-loop setting where it trails round-robin by 7.7%; its slowest path is still about twice round-robin's) and the main limits (classes were preset at 16 hosts; results are before layout). Claim nothing the report does not show, and add no adjective the data does not support.

### C. Q&A notes: `qa-notes.md`

A crib sheet the speakers can scan in seconds. For each question: the question in the words a classmate would use; an answer of two or three spoken sentences; the backup slide to show; and the section, table or figure and page of the report that supports the answer.

Cover every question in the outline's backup table, then add the ones a networking audience and this instructor are most likely to ask that the table misses. Think about what someone who knows DRR, WFQ, PFC, RDMA and programmable switches would ask on hearing this talk for the first time. Where the report has no answer, the answer is a plain "we did not test that", followed by the closest thing the report does show. Put the five most likely questions first.

### D. The deck: `deck/ECE509_Final_Presentation.pptx`

- 16:9 (13.333 x 7.5 inches). Built by a script, `deck/build_deck.py` (or `.js`), that regenerates the whole deck from `assets/` and `script.md`, so that the team can change a number and rebuild.
- Order: main slides 1 to 11 as in the outline; then the closing slide the outline describes; then a "Backup" divider and one backup slide per row of the outline's backup table (the question as the title, the report crop, and one or two lines of answer).
- **Build steps are separate slides.** Generated PowerPoint animations cannot be checked without opening PowerPoint and are lost in PDF export and in Google Slides. So each build step is its own slide with the same layout and one more element. Show the logical slide number (1 to 11) in a corner, so that the steps of one slide share a number.
- **Titles are the outline's assertions** (you may improve the wording). Under the title: one figure, and at most about 25 words of other text. The speaker says the rest; the slide is not the script.
- **Editable.** Titles, bullets, call-out numbers and the three-row map on slide 9 are live text and shapes, since the team will fix wording by hand. Figures may be pictures from your figure script.
- **Readable from the back row.** Titles 32 pt or larger; other text 20 pt or larger; nothing below 16 pt anywhere, including inside figures. Dark text on a light background, because classroom projectors wash out dark themes.
- **Safe on another computer.** Use Arial or Calibri only: the classroom computer may not have other fonts. Set font sizes explicitly, do not rely on shrink-to-fit, and leave spare room in every text box, because PowerPoint and LibreOffice wrap lines slightly differently and the team presents with PowerPoint.
- **Speaker notes.** Each slide's notes hold the words spoken on that slide, taken from `script.md`, starting with "Speaker A" or "Speaker B". For a build step, the notes hold only the words for that step.
- **Slide 1** shows the title, the authors' names exactly as on the report, the course and the date.
- **Slide 11, AI Use Acknowledgment,** is a separate slide; the course requires it. Start from the report's "AI Use Acknowledgment" section and extend it to this talk: AI tools drafted the outline, script, figures and slides from the final report, and the team reviewed them and checked every number against the report. One line may say that the prompts and AI responses are kept on record. Do not name AI tools: put one clearly marked placeholder line, "[TEAM: list the AI tools used]", for the team to fill in.

Also write `deck/ECE509_Final_Presentation.pdf` and `deck/preview/slide-NN.png`, one image per slide, rendered from the finished deck.

### E. `README.md` and `REPORT.md`

`README.md`: how to rebuild everything; a table of every figure and slide with the report location (page, and table, figure or section) of each number on it; and the short list of things the team must still do by hand.

`REPORT.md`: a copy of your final report (see "Report back").

## Tools on this machine

- Windows with PowerShell. Python has `python-pptx` 1.0.2, `matplotlib` 3.10.0 and PyMuPDF. Node is installed. A `pptx` skill is installed in this environment; read it before you build the deck, and use its validation script if it runs here.
- To render the deck for checking, use LibreOffice in headless mode, with a profile folder of your own. The other version's worker runs LibreOffice at the same time, and two runs that share a profile fail or do nothing without an error:

  `& "C:\Program Files\LibreOffice\program\soffice.exe" "-env:UserInstallation=file:///<temp-dir>/lo-profile-gemini-neon" --headless --convert-to pdf --outdir <folder> <deck.pptx>`

  Then turn the PDF pages into PNG files with PyMuPDF.
- Do not start Microsoft PowerPoint, by hand or through COM automation. The user may have PowerPoint open with their own work; automation attaches to that same process, and closing it would close their files.
- Prefer what is installed. If you need one more small Python or npm package, you may install it; name it in your report. Do not install or change other software.

## Limits

- Create or edit files only under `docs/final-presentation/gemini-neon/`. Do not edit `OUTLINE.md`, the report sources, or anything else. Do not commit, push, or create branches.
- Use only numbers that appear in the final report PDF. If the outline and the PDF disagree, the PDF wins; say so in your report.
- Do not change what a figure claims to make it look better, and do not drop a value because it is inconvenient.
- You may reword a slide title, move a few seconds between slides, or change the number of build steps on a slide where the talk gets better; list each such change with its reason. Do not add or remove main slides.

## Done means

1. `python docs/final-presentation/gemini-neon/assets/make_figures.py` and the deck build script each run from a clean start with exit code 0 and write every file named above.
2. The deck converts to PDF without error, and you have looked at the PNG of every slide. On each one you checked: no text overlaps, runs past its box or off the slide; nothing is smaller than 16 pt; colours are the same across figures; the build steps of a slide line up frame to frame; the notes are present. Fix what you find, render again, and look again.
3. You compared every number in every figure, on every slide, in the script and in the Q&A notes against the PDF, one by one.
4. The scripted word count is at most 880, and the notes in the deck match `script.md`.
5. You read the whole script once from start to finish as a listener who knows nothing about the project, and fixed every place where a term appears before it is explained or a sentence needs a second reading.

## Report back

Reply in Traditional Chinese, and save the same text as `docs/final-presentation/gemini-neon/REPORT.md`. Lead with whether the presentation is complete and checked, the number of slides, the total word count and the estimated speaking time. Then:

- the files you made;
- each change you made to the outline's titles, timing or build steps, with the reason;
- each number where the outline, the repo data and the PDF disagreed, and what you used;
- each claim you could not support from the report or the related-work notes;
- what you checked by looking at the rendered slides, and anything that still looks wrong;
- what the team must still do by hand;
- the two or three places in the script or deck you are least sure about.
