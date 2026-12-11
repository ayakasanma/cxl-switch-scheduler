# Spoken Script — ECE 509 Final Presentation (`gemini-neon`)

- **Speakers:** Speaker A (Slides 1–6) and Speaker B (Slides 7–11). One handover between Slide 6 and Slide 7.
- **Pacing target:** 130 words per minute (steady, clear pace for non-native speakers). Hard limit: **7:00** (420 s).
- **Budget adjustments vs. `OUTLINE.md`:** Adjusted Slide 3 (`0:45 -> 0:40`), Slide 5 (`1:00 -> 0:55`), and Slide 7 (`0:50 -> 0:45`) so Slide 10 (`0:20 -> 0:25`) and Slide 11 (`0:10 -> 0:15`) have room for honest limits and concrete AI attribution, keeping total slide budget at **6:50** (410 s) and spoken length at **867 words (6:40 at 130 WPM)**, leaving **~20 seconds** inside 7:00 for 6 build clicks, slide transitions, and the Speaker A→B handover (plus 23.1 s of optional cuts).
- **Conventions:** `[CLICK]` on its own line advances a build step. `[Stage direction]` is silent. `(Optional)` marks sentences that can be dropped cleanly in order if running late (see cut table at the bottom).

---

## Slide 1 — Title (Speaker A | Budget: 0:10)
**Title:** When Does Per-Host Credit Scheduling Help at a CXL-Inspired Switch Port?

Hello everyone. Today we ask when per-host credit scheduling helps at a shared CXL switch port, and what it costs in silicon.

- **Spoken words:** 22

---

## Slide 2 — One exit, many lines: who goes next? (Speaker A | Budget: 0:45)
**Title:** One exit, many lines: who goes next?

Picture one cashier serving sixteen checkout lines, one customer per tick.
[Point to the busy lines on the left]
Busy lines stay full.
[Point to the orange group of eight]
A light line stays empty until eight friends arrive, and they leave only when all eight finish.

[CLICK]

[Point to the right hardware panel]
A CXL switch output port has the same shape: one queue per server feeding one memory device.
Those eight friends are a burst, eight requests sent together, so the server waits for the last one.
The cashier is a circuit called an arbiter.
Because it picks one request every clock cycle, a complex rule makes it bigger and slower.

- **Spoken words:** 91

---

## Slide 3 — Shared memory only pays off if this wait stays short (Speaker A | Budget: 0:40)
**Title:** Shared memory only pays off if this wait stays short

Why does one switch port matter?
[Point to the top pool diagram]
Our class reading, CXL-CCL, connected servers to one switched memory pool.
Pond showed small pools recover spare memory, though added delay affects which workloads benefit.
(Optional) Levis and colleagues questioned pooling on cost, complexity, and utility.
[Point down the three layers]
Software places pages across tiers, and MemChannel paces host applications over a hundred microsecond window.
Once requests reach our port, admitted requests stay queued until accepted.
The arbiter chooses who waits every clock cycle.
How do existing arbiters make that choice?

- **Spoken words:** 82

---

## Slide 4 — Today's two answers fail in opposite ways (Speaker A | Budget: 0:45)
**Title:** Today's two answers fail in opposite ways

Today's two answers fail in opposite ways.
[Point to the left card, RR-1]
Round-robin visits each queue once per lap.
It is smallest and fastest, yet as busy servers rise from one to eight, an eight request burst grows from eighteen to seventy three cycles.
[Point to the right card, FAI-10]
Our ten turn baseline follows FAI-CXL's class quotas, and picking oldest first adds a time stamp per slot.
That adds thirty eight percent silicon size, or area, and stretches the slowest logic path, which sets clock speed, from six to twenty four nanoseconds.
(Optional) At four hosts, it trailed round-robin on bursts.
[Point to the bottom question]
Can bursts finish fast near round-robin cost?

- **Spoken words:** 97

---

## Slide 5 — Our idea: a small budget of turns per host (Speaker A | Budget: 0:55)
**Title:** Our idea: a small budget of turns per host

Our idea is a small budget of turns per server, called credits.
Credits mean turns per round, not link flow control credits.
[Point to Row 1]
Take three busy servers, B zero to B two, and light server X with an eight request burst.
Round-robin gives X one turn per round, taking eight rounds.

[CLICK]

[Point to Row 2]
To set budgets, FAI's classifier counts each server's requests over a long window: low-share servers earn two credits, busy servers get one.
We trained it at four hosts and preset classes at sixteen.
Each request spends one credit; budgets refill together when active servers run out, so X finishes in four rounds.

[CLICK]

[Point to the bottom callout]
Eight rounds drop to four.
(Optional) Think weighted round-robin with automatic weights.
How do we make it cheap?

- **Spoken words:** 119

---

## Slide 6 — Make it cheap: drop the time stamps (Speaker A | Budget: 0:45)
**Title:** Make it cheap: drop the time stamps

We cut hardware cost in two steps.
[Point to Step 1, CGOF]
First, add two to one credits while keeping oldest first order.
That isolates credits, yet still needs time stamps and sixteen way age checks every cycle.

[CLICK]

[Point to Step 2, CGRR]
Second, replace age order with a round-robin pointer among credited servers and drop every time stamp.
We call this CGRR: the cashier walks in order, giving light lines two turns and busy lines one.
[Point to the formula]
With H busy servers, eight rounds of H plus one cycles become four rounds of H plus two.
Now my teammate presents our results.

- **Spoken words:** 91

---

## Slide 7 — Bursts finish about 2x faster, as predicted (Speaker B | Budget: 0:45)
**Title:** Bursts finish about 2x faster, as predicted

Here are sixteen host simulations across twenty matched seeds.
[Point to the RR-1 line]
In our multi host test, as busy servers grow from one to eight, round-robin burst time climbs from eighteen to seventy three cycles.

[CLICK]

[Point to the CGRR line and gap]
Now add CGRR.
At eight busy servers, average burst time drops to thirty eight point five cycles, forty seven percent lower, nearly twice as fast.
[Point to the isolated control badge]
In a separate isolated test with one light server, our formula predicts fifty three point three percent less slope; simulation measures fifty three point two.
(Optional) Nothing is fitted to data.
What does CGRR cost in silicon?

- **Spoken words:** 93

---

## Slide 8 — ...at close to round-robin cost (Speaker B | Budget: 0:45)
**Title:** ...at close to round-robin cost

We built every sixteen host circuit in one thirty two nanometer cell library, including all queues, before chip layout.
[Point to the first three bars across Area, Power, and Slowest Path]
Here are area, power, and slowest logic path.
Our ten turn baseline and time stamped credits add thirty eight percent area and nearly four times the path delay.

[CLICK]

[Point to the orange CGRR bars]
Dropping time stamps fixes that.
CGRR adds six point two percent area and three point four percent power over round-robin.
Its slowest path drops forty eight percent versus time stamped credits, to twelve nanoseconds, though still twice round-robin's six.
When does CGRR win or lose?

- **Spoken words:** 92

---

## Slide 9 — When does it help, and when doesn't it? (Speaker B | Budget: 0:40)
**Title:** When does it help, and when doesn't it?

No single policy wins everywhere.
[Point to Row 1, CGRR]
With several busy servers and latency targets, pick CGRR.
In our four busy server load sweep, CGRR meets both targets up to port capacity, twice round-robin's allowable busy load on the twenty seed mean.
[Point to Row 2, RR-1]
With one busy server, round-robin suffices; CGRR trails by eight percent in weighted speedup in one closed loop test.
[Point to Row 3, FAI-10]
With rare, isolated bursts, ten request turns finish fastest, at fifteen cycles.
(Optional) Yet when bursts return quickly, it drops thirty seven percent in weighted speedup, and under high load many runs miss targets.

- **Spoken words:** 91

---

## Slide 10 — Takeaway (Speaker B | Budget: 0:25)
**Title:** Takeaway

Back at our cashier: two turns per lap for light lines pays off when multiple busy servers compete under latency targets, nearly halving burst delay at six percent more area.
With one busy server, round-robin suffices; ten turn classes win only on rare, isolated bursts.
Two limits: preset classes at sixteen hosts, and pre-layout hardware numbers.

- **Spoken words:** 56

---

## Slide 11 — AI Use Acknowledgment (Speaker B | Budget: 0:15)
**Title:** AI Use Acknowledgment

Claude Code and Codex assisted project scripts, verification, and edits.
Grok assisted the outline, Antigravity with Gemini 4 Neon built this deck, and Codex checked sources.
We own all results and final review.

- **Spoken words:** 33

---

## Timing Summary (at 130 words per minute)

| Slide | Speaker | Budget | Spoken Words | Est. Time (130 WPM) | Delta vs. Budget | Clicks / Handover |
|---:|:---:|---:|---:|---:|---:|---|
| 1 | A | 0:10 | 22 | 0:10.2 | +1.5% | — |
| 2 | A | 0:45 | 91 | 0:42.0 | -6.7% | 1 click |
| 3 | A | 0:40 | 82 | 0:37.8 | -5.4% | — |
| 4 | A | 0:45 | 97 | 0:44.8 | -0.5% | — |
| 5 | A | 0:55 | 119 | 0:54.9 | -0.1% | 2 clicks |
| 6 | A | 0:45 | 91 | 0:42.0 | -6.7% | 1 click + A→B handover |
| 7 | B | 0:45 | 93 | 0:42.9 | -4.6% | 1 click |
| 8 | B | 0:45 | 92 | 0:42.5 | -5.6% | 1 click |
| 9 | B | 0:40 | 91 | 0:42.0 | +5.0% | — |
| 10 | B | 0:25 | 56 | 0:25.8 | +3.4% | — |
| 11 | B | 0:15 | 33 | 0:15.2 | +1.5% | — |
| **Total** | **A + B** | **6:50** | **867** | **6:40.2** | **-2.4%** | **6 clicks + 10 transitions + 1 handover (~20 s buffer to 7:00; +23.1 s optional cuts)** |

- **Speaker A (Slides 1–6):** 502 words = 3:51.7 spoken (4 build clicks + handover).
- **Speaker B (Slides 7–11):** 365 words = 2:48.5 spoken (2 build clicks).

---

## Running-Late Cut List (Drop in Order)

If the clock runs tight, drop these `(Optional)` sentences in order. The story and logic stay complete with all five dropped:

| Order | Slide | Optional Sentence | Words Saved | Time Saved (130 WPM) |
|---:|---:|---|---:|---:|
| 1 | 3 | "Levis and colleagues questioned pooling on cost, complexity, and utility." | 10 | 4.6 s |
| 2 | 4 | "At four hosts, it trailed round-robin on bursts." | 8 | 3.7 s |
| 3 | 5 | "Think weighted round-robin with automatic weights." | 6 | 2.8 s |
| 4 | 7 | "Nothing is fitted to data." | 5 | 2.3 s |
| 5 | 9 | "Yet when bursts return quickly, it drops thirty seven percent in weighted speedup, and under high load many runs miss targets." | 21 | 9.7 s |
| **Total** | — | **All 5 dropped** | **50** | **23.1 s** |
