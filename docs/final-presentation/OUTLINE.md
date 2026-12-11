# ECE 509 final project presentation: shared brief

This file is the single brief for everyone working on the talk. Read it fully before starting.

## Fixed facts

- **Course**: ECE509/CS598HPN, Fall 2026, "High-speed and Programmable Networks" (UIUC, Prof. Radhika Mittal). Presentation day: Wed 12/09.
- **Rules** (course site): at most 7 minutes of talk, then at most 3 minutes of Q&A. Must cover (1) motivation, especially in the context of relevant related work, (2) approach/design, (3) key results. AI assistance for the presentation is allowed, but the team is fully responsible for accuracy, and the deck must have **a separate slide** documenting all AI contributions.
- **Speakers**: Jay Chiang and Daniel Chou. Both are non-native English speakers; the talk is in English. They split the talk: Speaker A presents slides 1-6, Speaker B presents slides 7-11 (the team decides who is A and who is B).
- **Deck format**: PowerPoint (.pptx), 16:9. The team makes its last edits by hand in PowerPoint.
- **Source of truth for every number and claim**: the submitted final report, `<local-downloads>/ECE509_Final_Report.pdf` (7 pages, title "When Does Per-Host Credit Scheduling Help at a CXL-Inspired Switch Port? An RTL Study of Scheduling and Its Hardware Cost"). Never use a number that is not in that PDF. If a number below disagrees with the PDF, the PDF wins and you report the mismatch.
- **Report figure sources in this repo** (same data and palette as the report): `docs/final-report/generate_v12_figures.py`, outputs in `docs/final-report/generated/figures/v12/`.
- **Language**: slides and script in English. Reports back to the coordinator in Traditional Chinese.

## Audience

Graduate students in a networking course. They know switches, queues, round-robin, lossless Ethernet (PFC), RDMA, and they read one paper on CXL shared memory pools. They do **not** know chip design: "area", "critical path", "synthesis", "flip-flop" each need one plain sentence, once. Assume no one has read our report.

Design rule: start from zero and go deeper one step at a time. One idea per slide. One figure per slide. Say "busy server" and "light server" out loud; the terms Bulk/Bursty and HP/LP may appear on a slide once, small.

The audience should leave remembering three numbers only:

1. Bursts finish about 2x faster (72.56 -> 38.50 cycles with eight busy servers).
2. The circuit is only 6.24% larger than round-robin (and draws 3.4% more power).
3. Its slowest logic path is about half that of the time-stamp design (12.35 vs 23.75 ns).

## The running analogy (use it on every slide where it fits)

- One cashier, 16 lines. The cashier is the switch output port: one customer per tick (one request per clock cycle).
- Busy lines never empty (busy servers).
- A light line is usually empty. Sometimes a group of 8 friends arrives, and they can only leave when all 8 have paid (a burst; what matters is when the last one finishes).
- The cashier's rule is the scheduling policy. The cashier is a circuit, so a complicated rule means a bigger, slower circuit.
- Round-robin: one customer from each line in turn. The group needs 8 laps, and each lap gets longer as busy lines are added.
- FAI-CXL: light lines and busy lines take long turns as two classes, and inside a class the cashier serves whoever arrived first. That needs an arrival time stamp on every customer and a comparison of all 16 line heads every tick.
- Ours: each light line gets 2 turns per lap, each busy line 1. The cashier just walks around in order. No time stamps.

## Slide plan (11 slides, target 6:55 spoken)

| # | Time | Title (an assertion, not a topic) | What is on the slide |
|---|---|---|---|
| 1 | 0:10 | When Does Per-Host Credit Scheduling Help at a CXL-Inspired Switch Port? | Title, names, course |
| 2 | 0:45 | One exit, many lines: who goes next? | Cashier picture mapped to a switch output port; the one new word is "arbiter" |
| 3 | 0:45 | Shared memory only pays off if this wait stays short | CXL memory pool picture; related work placed by time scale |
| 4 | 0:45 | Today's two answers fail in opposite ways | Round-robin vs FAI-CXL side by side, one number each; then our question |
| 5 | 1:00 | Our idea: a small budget of turns per host | Grant timeline, built in 3 steps (RR-1 row, then 2:1 row, then the takeaway) |
| 6 | 0:45 | Make it cheap: drop the time stamps | CGOF -> CGRR in two steps; one-line formula 8(H+1) -> 4(H+2) |
| 7 | 0:50 | Bursts finish about 2x faster, as predicted | Burst completion time vs number of busy servers: RR-1 vs CGRR only |
| 8 | 0:45 | ...at close to round-robin cost | Three small bar panels: area, power, slowest path |
| 9 | 0:40 | When does it help, and when doesn't it? | Three-row map: which policy for which situation, including where ours loses |
| 10 | 0:20 | Takeaway | One sentence that answers the title; one line of limits |
| 11 | 0:10 | AI Use Acknowledgment | Separate slide, required by the course |

Speaker split: Speaker A presents slides 1-6, Speaker B presents slides 7-11. One handover, between slides 6 and 7.

After slide 11 comes one closing slide with no spoken text, left on screen during the questions: the takeaway sentence and the three numbers. The backup slides follow it.

### Slide notes

**Slide 2.** Analogy only. No numbers. End with: the cashier decides every tick, so it has to be hardware, so its rule has a hardware cost.

**Slide 3. This is where "motivation in the context of related work" lives.** Tie to papers this class read (verify each sentence against the PDFs before using it):

- CXL-CCL (class reading, 10/23; our ref [9]) showed nodes sharing a CXL memory pool. Pond (our ref [2]) says a pool recovers unused memory if the extra latency stays small; "A Case Against CXL Memory Pooling" (optional reading, our ref [3]) doubts pooling for the same reason: latency of the shared path.
- Software page placement (TPP, ref [6]) and a transport that paces hosts (ref [7]) work over microseconds or longer. Who goes next in each clock cycle is left to the arbiter.
- Contrast with the RDMA lectures. The report (Section 1) says: "a datacenter network can drop or mark packets and let senders slow down [10, 11]", citing IRN (class reading, 10/14; first author is the course instructor) and Falcon (class reading, 11/06). A CXL.mem link never drops; it uses credit-based flow control. So the only thing the port can choose is who waits.

**Slide 4.**

- Round-robin (RR-1): smallest circuit, but an 8-request burst goes from 17.94 to 72.56 cycles as busy servers go from 1 to 8 (16 hosts).
- FAI-CXL-style (FAI-10; our ref [12]): a long turn drains a lone burst at once, but it needs a 32-bit time stamp on every queued request. At 16 hosts: 38% larger than RR-1, slowest path 6.24 -> 23.84 ns.
- Midterm finding in one line: our FAI-inspired arbiter was much larger than round-robin and still slower on bursts.
- The question: keep FAI's way of finding busy servers, but divide the output per host. Can bursts be fast at close to round-robin cost?

**Slide 5. The most important slide; go slowly.**

- Example from the report's Figure 1(c): 3 busy servers (B0, B1, B2) and one light server with an 8-request burst.
- RR-1: B0 B1 B2 X B0 B1 B2 X ... one request per lap, 8 laps.
- Credits 2:1: B0 B1 B2 X X B0 B1 B2 X X ... two requests per lap, 4 laps.
- Say plainly: "credits" here are turns per round, like a quantum in weighted round-robin (DRR, our ref [16]). They are **not** link flow-control credits. The weights come from FAI's classifier while the switch runs.

**Slide 6.**

- Step 1 (CGOF): credits plus "oldest first". Still needs time stamps.
- Step 2 (CGRR): credits plus a round-robin pointer. No time stamps at all.
- Formula, simple form only: about 8(H+1) cycles for round-robin, about 4(H+2) with credits, where H is the number of busy servers. Each extra busy server costs half as much.

**Slide 7.**

- 16 hosts, mean burst completion time. RR-1: 17.94, 26.08, 41.98, 72.56 cycles at H = 1, 2, 4, 8. CGRR: 38.50 at H = 8 (46.9% lower).
- Formula check on the isolated run: predicted slope reduction 53.3%, measured 53.2% (95% CI 52.8-53.6%). Nothing in the formula is fitted.

**Slide 8.** (report Table 2, 16 hosts, whole switch including queues, before layout)

| Policy | Area (kAU) | Slowest path (ns) | Power (mW) |
|---|---|---|---|
| RR-1 | 316.55 | 6.24 | 10.33 |
| FAI-10 | 437.62 | 23.84 | 13.76 |
| CGOF | 436.77 | 23.75 | 13.75 |
| CGRR | 336.31 | 12.35 | 10.68 |

- CGRR vs RR-1: +6.24% area, +3.4% power. CGRR vs CGOF: path -48%, area -23.0%, power -22.3%.
- Be honest: CGRR's path is still about twice RR-1's.

**Slide 9.** (report Table 4 and Sections 8.4-8.5)

- Several busy servers and latency targets: CGRR. It holds both latency targets up to the port's capacity, about 2.0x the busy load round-robin can carry (2.7x under the stricter per-seed test).
- One busy server: round-robin is enough. CGRR even trails it by 7.7% in one closed-loop setting, (H, Tcomp) = (1, 40).
- Rare, isolated bursts: FAI-10's long turn is fastest (15.01 cycles at H = 8). But when bursts come back quickly it falls 37.0% below round-robin, and only 50-70% of runs meet the latency targets at high load.

**Slide 10.** Use the report's last sentence: per-host credits pay off when multiple busy servers compete under latency targets; round-robin suffices with a single busy server; FAI's long turns win only when bursts are rare and isolated. One line of limits: at 16 hosts the classes were preset, not learned.

**Slide 11.** Based on the report's "AI Use Acknowledgment" section, extended to cover this deck (outline, script, figures, slides, review were prepared with AI assistance and checked by the team against the report). Do not invent tool names; leave a clearly marked placeholder for the team to fill in.

## Backup slides (for Q&A; not counted in the 7 minutes)

| Likely question | Backup content |
|---|---|
| Why 2:1 and not a larger ratio? | Full Eq. (2), E[T_w] = (B/w - 1/2) H + B + 1/2, and the cost: a busy server waits up to w times longer per active light server. w > 2 was not built. |
| FAI-10 is faster at H = 8. Why not use it? | Report Table 3, plus the per-seed latency-target pass rates and the 23.84 ns path |
| Classes were preset at 16 hosts. Would the real classifier agree? | Report Section 9, limit (1): the share numbers |
| Why does CGRR lose at (1, 40)? | Report Section 8.5 last paragraph, and Figure 4 |
| Is 40 MHz too slow? Was it laid out? | Report Section 7 (25 ns relaxed clock, compare critical paths) and limit (3) |
| Where is the latency-target data? | Report Figure 3 (load sweep) |
| Isn't this just weighted round-robin? | Report Section 4, "Fair queueing": yes, close to it; weights come from the classifier at run time; what we add is the cycle-level comparison with full hardware cost |

## Output locations (all under `docs/final-presentation/`)

Two complete versions of the presentation are built independently from this brief, one per folder, so the team can compare them:

- `gpt-astra/` and `gemini-neon/` : each holds one full version: `assets/` (figures and the script that makes them), `script.md` (spoken script with timing), `qa-notes.md` (Q&A crib sheet), `deck/` (the PowerPoint deck, its build script and rendered previews), `README.md`, `REPORT.md`

Shared by both versions:

- `related-work-notes.md` : the checked wording and evidence for each statement about someone else's paper
- `ai-use/` : the task briefs given to AI workers (kept as part of the usage record the course asks for)

## Rules for all workers

- Create or edit files only in the location your task names. Do not edit anything else in the repo. Do not commit, push, or create branches.
- Do not edit this file. If you think it is wrong, say so in your report.
- Every number on a slide, in a figure, or in the script must be traceable to a page, table or figure of the final report PDF.
