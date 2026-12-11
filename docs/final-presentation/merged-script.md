# ECE 509 期末簡報定稿講稿（逐頁 Review 濃縮定稿版）

Jay Chiang | Yun-Chi Chou

本定稿融合逐頁 review 的所有微調與口語潤色，控制在 **852 字**（A 講 384 字、B 講 468 字；135 字/分純口白約 **6:18**、130 字/分約 **6:33**，低於 7 分鐘上限）。所有備忘稿均已同步寫入 [ECE509_Final_Presentation_Merged_v2.pptx](merged/ECE509_Final_Presentation_Merged_v2.pptx)。

---

## Part 1: Hardware Cost Study of CXL Switch Schedulers（Speaker A｜Yun-Chi｜0:00–3:05）

### 1. Hardware Cost and Design of CXL-Inspired Switch Arbiters | A | 0:00–0:24

> Hi everyone, we're Yun-Chi and Jay. Our project studies the CXL switch arbiter, which picks whose memory request goes next. First, I'll show what existing scheduling rules cost in hardware. Then Jay will present CGOF and CGRR, which cut burst latency nearly in half for about 6% more area.

### 2. Motivation: Shared CXL Memory Pools | A | 0:24–1:00

> First, quick background. CXL runs over PCIe so CPUs use remote memory with normal loads and stores. A switch lets servers share one pool, like CXL-CCL from class. Prior work manages pools at coarser scales, like OS page placement or microsecond pacing. At the switch, CXL doesn't drop requests; every cycle, an arbiter picks who goes next. So the question our project tries to answer is: which rule protects light hosts, and what does it cost in hardware?

### 3. Unified Switch Port Architecture and Setup | A | 1:00–1:30

> To compare policies fairly, we built one CXL-style switch port in Verilog. Each host has a 16-entry FIFO, and only the arbiter changes under the same traffic and 32-nanometer synthesis. Bulk hosts always have work; Bursty hosts send eight requests together and wait for the eighth. We track Bursty tail delay, average burst completion time, and Bulk's longest stall.

### 4. Part 1: Baseline Schedulers and 4-Host Latency | A | 1:30–2:02

> At four hosts, one Bulk and three Bursty, we compared four baselines. FCFS picks the oldest request; round-robin takes turns. Our FAI-inspired rule comes from prior CXL work aimed at cutting tail latency for light hosts, while BLISS throttles after six turns. On bursts, FAI cut FCFS P99 from 33 cycles to 21, and BLISS fell back to FCFS. Yet round-robin was still fastest at 17 cycles.

### 5. Part 1: Hardware Cost Breakdown (4–16 Hosts) | A | 2:02–2:34

> Next, we synthesized the switch for hardware cost, which prior work hadn't evaluated. All designs share identical FIFOs, so time stamps drive the gap: FCFS and FAI store 32-bit arrival times and compare ages every cycle. That makes FAI 39% larger across 4 to 16 hosts, with 35% higher power and nearly four times the path. Up until now, round-robin looked both faster and cheaper.

### 6. Part 1 Takeaways: Limits of Both Baselines | A | 2:34–3:05

> When we checked why FAI trailed, the classifier worked fine and found the Bulk host. The issue was splitting turns per class instead of per host. With all four queues full, ten turns per class gave one Bulk host 50%, leaving three Bursty hosts 16.7% each. Meanwhile, plain round-robin slows bursts as Bulk hosts grow. Next, Jay shows how per-host credits without time stamps address both.

---

## Part 2: Per-Host Credit Arbiters and 16-Host Results（Speaker B｜Jay｜3:05–6:44）

### 7. Part 2: Per-Host 2:1 Credit Scheduling (CGOF & CGRR) | B | 3:05–3:42

> Thanks, Yun-Chi. To solve both issues, we found we could keep FAI's classifier and give each host a per-round credit budget, meaning scheduling turns rather than link credits. Light hosts get two per round, busy hosts get one, refilling together once active hosts run out. First, CGOF keeps oldest-first ordering. Then, remember that time-stamp logic is very expensive in area? So we went further with CGRR, using a round-robin pointer to drop time stamps altogether, like classifier-driven weighted round-robin.

### 8. Burst Completion Model: 8 Rounds vs. 4 Rounds | B | 3:42–4:17

> To see why two credits help, look at three gray Bulk hosts, B0 to B2, and one orange Bursty host, Bst. For eight requests, round-robin serves Bst once per round, taking eight rounds. Two credits serve Bst twice, finishing in four when round-robin is barely halfway. Our arrival-phase model predicts a 53.3% smaller slope; fitting a line to 16-host RTL confirms 53.2%. Larger rounds like 4-to-2 hurt both metrics, so we kept 2-to-1.

### 9. 16-Host Burst Completion Scaling (H = 1 to 8) | B | 4:17–4:47

> Now the 16-host results, sweeping Bulk hosts from one to eight. Under round-robin, average burst completion climbs to 72.6 cycles at eight Bulk hosts. CGRR finishes in 38.5, 47% shorter and matching CGOF. FAI-10 drains isolated bursts fastest at 15 cycles, but raises Bulk stalls with a slow circuit. RR-10 helps bursts too, yet stalls Bulk hosts up to 97 cycles.

### 10. 16-Host Load Sweep Under Joint Latency Targets | B | 4:47–5:23

> However, averages alone don't show how much busy traffic a port handles reliably. With 10% backpressure, we swept Bulk load across four Bulk and twelve Bursty hosts, checking 40- and 48-cycle targets over 18 of 20 seeds. Round-robin stops at 0.30. FAI-10's mean passes, yet bursts hitting a Low turn fail single runs, also 0.30. In contrast, CGRR and CGOF hold up well under heavy load, passing to capacity: twice round-robin on average, and 2.7 times per seed.

### 11. 16-Host Synthesis: Area, Power, and Critical Path | B | 5:23–5:56

> So next, we analyzed all hardware metrics at 16 hosts, including area, power, and critical path, across these policies. FAI-10 and CGOF are 38% larger than round-robin with 24-nanosecond paths. First, swapping age compare for a round-robin pointer nearly halved the path to 12.35 nanoseconds, barely moving area or power. Dropping time-stamp registers then gave CGRR, cutting area 23% and power 22%. Versus round-robin, CGRR adds only 6.2% area and 3.4% power.

### 12. Policy Selection and Study Limitations | B | 5:56–6:31

> Putting open- and closed-loop results together, there's no clear winner; each policy fits a different regime. With multiple Bulk hosts and latency targets, pick CGRR. With one Bulk host or tight area, round-robin suffices, and CGRR trails 7.7% under fast bursts. CGOF fits overlapping bursts; FAI-10 wins only on rare bursts, dropping 37% on rapid returns. Limits: preset 16-host classes, pre-layout synthesis, no framing or DRAM timing. Overall, per-host credits without time stamps make rate classification practical.

### 13. AI Use Acknowledgment | B | 6:31–6:44

> Finally, these AI tools assisted with code, verification, editing, and slides. All measurements come from our own RTL runs and synthesis, and we take full responsibility. Thank you.

### 14. Questions? | B | 6:44+（無聲停留）

> *(Advance once after "Thank you" and keep this summary slide on screen during the 3-minute Q&A.)*
