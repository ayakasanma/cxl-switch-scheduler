# Seven minutes at a shared memory port

Speaker A presents slides 1–6. Speaker B presents slides 7–11. Each `[CLICK]` advances one physical frame. A bracketed direction is silent. Spoken word counts use space-separated English words, with internal apostrophes and hyphens counted as part of the word.

## 1 | 0:10 | When does per-host credit scheduling help at a CXL-inspired switch port?

*Spoken words: 20.*

[Speaker A · Face the room.]
When several servers share memory, who gets the next turn? We studied that question one clock cycle at a time.

## 2 | 0:45 | One exit serves many lines

*Spoken words: 87.*

[Point to the orange group.]
Imagine one cashier serving several lines. Some lines always have someone waiting. A quiet line suddenly gets a group of friends. The friends leave together, so the time that matters is when the last friend pays.

[CLICK]

[Trace the path to memory.]
Now each line is a server sending requests to memory. A busy server keeps its line full. A light server sends a short group of requests, called a burst. The cashier is a circuit called the arbiter. It picks one line each clock tick, so its rule has a hardware cost.

## 3 | 0:45 | Several servers can reach the same memory port

*Spoken words: 80.*

[Follow the three decisions from top to bottom.]
Why care about that wait? A processor can stall while it waits for memory. In the CXL-CCL reading, graphics processors on different servers exchanged data through a shared memory pool. 
[Optional]
The shared path can add to the time a processor spends waiting.
Software can choose where a page of memory lives. In MemChannel, a host paces applications over a scheduling window. Even then, two requests can reach our cashier together. The circuit still needs a rule for the next tick.

## 4 | 0:45 | Round-robin splits bursts. FAI-10 tracks arrival times.

*Spoken words: 90.*

[Point first to the round-robin result, then to the class turn.]
Round-robin gives the cashier a simple rule. Take one customer from each line in turn. As more busy servers join, the last friend has to wait through longer rounds. Our other starting point came from FAI-CXL, a published design that groups servers by how much service they get. We built a baseline with ten turns per class. A long turn can clear a lone group, but picking the oldest request means keeping an arrival time for every request. Could we keep the classes and give turns to each server instead?

## 5 | 1:00 | Give each light server two turns per round

*Spoken words: 127.*

[Trace the first four boxes. X marks a request from the group.]
Give each light server two turns per round. Here are three busy servers and one light server with eight requests. Watch the orange boxes. Round-robin serves the three busy lines, then one friend. The light line needs eight rounds before the last friend can leave.

[CLICK]

[Trace both orange boxes in the second row.]
Now give a busy line one turn and a light line two. We call these turns credits. They say how often the cashier may serve a line in a round. Link credits answer a separate question about room at the receiver. The classifier counts each server’s completed requests over a long window. A server using a small share can earn the extra turn.

[CLICK]

[Point to the finish.]
Eight friends now finish in four rounds. How should the cashier choose among lines that still have a turn?

## 6 | 0:45 | A round-robin pointer replaces arrival times

*Spoken words: 86.*

[Point to the oldest-first rule.]
Our first version gives each line its own credits, then serves the oldest eligible request. The cashier still has to read arrival times.

[CLICK]

[Follow the pointer and then the formula.]
Our second version, called C G R R, walks around the eligible lines in order. It keeps a pointer to the next place to look. That lets us remove every time stamp. If H is the number of busy servers, each one adds about eight ticks to a burst under round-robin, but only four with credits. My partner will show what we measured.

## 7 | 0:50 | With eight busy servers, bursts finish 47% sooner

*Spoken words: 97.*

[Speaker B · Point along the round-robin line.]
With eight busy servers, the last request leaves in about half the time. We tested sixteen servers and counted cycles from the release of a burst until its last request left. The round-robin line climbs from about eighteen cycles to about seventy-three.

[CLICK]

[Point to the two endpoints.]
With our rule, that last point is about thirty-nine cycles. Several light servers can send bursts in this test. To check the formula itself, we repeated the test with just one light server sending bursts. Each extra busy server added about fifty-three percent less delay, just as predicted. What did that gain cost in hardware?

## 8 | 0:45 | CGRR adds 6% area over round-robin

*Spoken words: 87.*

[Read the panels from left to right.]
Area is how much silicon the circuit takes. Power is how much energy it uses per second. The slowest path is the longest chain of logic that must finish in a clock tick. We measured the whole switch, including the queues, before placing and wiring the cells.

[CLICK]

[Point to the orange bars.]
Our design takes about six percent more area and three percent more power than round-robin. Its slowest path is about half as long as the oldest-first credit design’s, but still about twice round-robin’s. So when is that trade worth making?

## 9 | 0:40 | The traffic pattern determines which rule wins

*Spoken words: 84.*

[Move down the three rows.]
Choose credits when several busy servers compete and delay matters. With four busy servers, our design met both delay targets at about twice the busy load round-robin could carry. With just one busy server, round-robin is enough. When applications waited for each burst and then computed for forty cycles, our design fell about eight percent behind round-robin in weighted speedup. For rare, isolated bursts, the ten-turn baseline wins. 
[Optional]
A long turn can clear the whole group.
That gives us a simple rule of thumb.

## 10 | 0:20 | Give extra turns where the wait grows

*Spoken words: 44.*

[Gesture back to the group of friends.]
Give the group an extra turn when several busy lines keep the cashier occupied. One busy line is fine with round-robin. We trained the classifier at four servers and preset the classes at sixteen. Hardware costs are before layout. 
[Optional]
One last note before questions.

## 11 | 0:10 | AI Use Acknowledgment

*Spoken words: 22.*

[Attribution record. Claude Code with the RTL Agent Team implemented and verified project hardware. Codex coordinated and independently reviewed that work. The submitted report acknowledged AI help with verification scripts, experiment organization and report edits. Grok helped draft the outline. Codex / GPT-6.2 Astra implemented the script, figures, deck and Q&A for this edition. Coordinating Codex checked sources and deliverables. The team owns the results and final review.]
[Advance after thanking the audience. Hold the next slide in silence during questions.]
AI helped with the project and this presentation. The results are ours, and our team is responsible for final review. Thank you.

<!-- Timing generated -->
## Timing at 130 words per minute

| Slide | Planned time including pauses | Words | Speech only |
|---|---:|---:|---:|
| 1 | 0:10 | 20 | 0:09 |
| 2 | 0:45 | 87 | 0:40 |
| 3 | 0:45 | 80 | 0:37 |
| 4 | 0:45 | 90 | 0:42 |
| 5 | 1:00 | 127 | 0:59 |
| 6 | 0:45 | 86 | 0:40 |
| 7 | 0:50 | 97 | 0:45 |
| 8 | 0:45 | 87 | 0:40 |
| 9 | 0:40 | 84 | 0:39 |
| 10 | 0:20 | 44 | 0:20 |
| 11 | 0:10 | 22 | 0:10 |
| **Total** | **6:55** | **824** | **6:20** |

The 35 seconds between the speech estimate and the planned finish cover clicks, pointing, pronunciation, and the handoff. The silent closing frame stays up for questions.

## Running late

Drop these marked optional sentences in this order.

- Slide 3 — “The shared path can add to the time a processor spends waiting.” Saves about 5.5 seconds.
- Slide 9 — “A long turn can clear the whole group.” Saves about 3.7 seconds.
- Slide 10 — “One last note before questions.” Saves about 2.3 seconds.
