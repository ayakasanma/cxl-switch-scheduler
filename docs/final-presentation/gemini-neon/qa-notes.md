# Q&A Crib Sheet — ECE 509 Final Presentation (`gemini-neon`)

Scan-ready answers for the 3-minute Q&A period. **Top 5 most likely questions are listed first**, followed by the remaining backup-table questions and extra networking/instructor questions. Keep every spoken answer to 2–3 plain sentences.

---

## Top 5 Most Likely Questions

### Q1. How does this relate to IRN, PFC, or Falcon from class?
- **Backup slide:** Closing slide (or Slide 3)
- **Spoken answer:** IRN asks how an RDMA endpoint can recover from packet loss with selective retransmission instead of relying on PFC, and Falcon combines delay-based control with hardware retransmissions on lossy Ethernet. In our switch port model, an admitted request is never dropped—it stays queued until the output accepts it, so congestion shows up as waiting time. Our scheduling credit is simply permission to take an output turn; link-level buffer credits and receiver space are a separate question that we did not model.
- **Evidence:** Final report §3 (p. 2), §9 limit (4) (p. 6); `related-work-notes.md` (IRN [10], §3 p. 3; Falcon [11], p. 1).

### Q2. Isn't CGRR just weighted round-robin or Deficit Round-Robin (DRR)?
- **Backup slide:** **Backup B7** (Figure 2)
- **Spoken answer:** Yes, the grant rule is close to weighted round-robin, and each host's credit budget is analogous to a DRR quantum. The differences are that every CXL request has the same cache-line unit size so we need no byte or deficit counters, and our weights come dynamically from the rate-based classifier rather than static configuration. Our main contribution is the cycle-level apples-to-apples comparison inside the exact same switch circuit with full area, timing, and power cost.
- **Evidence:** Final report §4 "Fair queueing" (p. 2), §6.3 (p. 3); `related-work-notes.md` (DRR [16], p. 234).

### Q3. You preset the server classes at 16 hosts. Would the real classifier actually agree?
- **Backup slide:** **Backup B3** (Table 1)
- **Spoken answer:** We trained the classifier dynamically from reset only at four hosts (10 million cycles), because sixteen-host simulations lasted 8,000 to 20,000 cycles—far shorter than two five-million-cycle windows. Checking the steady-state shares at sixteen hosts shows a real limitation: light servers stay below the 6.25% demotion limit under CGRR (2.30–5.63%), but exceed the 1.875% promotion limit in all five closed-loop runs, and busy servers drop below 6.25% in two CGOF runs. So a deployed sixteen-host switch would need tuned thresholds or priority hints.
- **Evidence:** Final report §7 (p. 4), §8.1 & Table 1 (p. 4), §9 limit (1) (p. 6).

### Q4. Why 2:1 credits and not 3:1 or 4:1?
- **Backup slide:** **Backup B1** (Equation 2)
- **Spoken answer:** Our analytical formula $E[T_w] = (B/w - 1/2)H + B + 1/2$ shows that larger $w$ reduces the slope further, but every busy server then waits up to $w$ times longer for each active light server. We stayed at 2:1 to keep busy-server stalls bounded, and kept the round small because scaling up the round at the same ratio (2:1 → 4:2 → 10:5) worsened both tail latency and busy-server stall. We did not build $w > 2$ as a circuit.
- **Evidence:** Final report §6.2 (p. 3, 2:1/4:2/10:5 sweep), §6.4 & Eq. (2) (p. 3), §9 limit (2) (p. 6).

### Q5. What does this add to CXL-CCL from our class reading?
- **Backup slide:** Closing slide (or Slide 3)
- **Spoken answer:** CXL-CCL built a library letting GPUs on different servers communicate through a switched CXL memory pool. We zoom in on a single shared output port in such a switch, vary the cycle-by-cycle arbitration rule, and measure both queueing delay and silicon cost. We did not run CXL-CCL workloads end-to-end, so we do not claim a measured speedup on CXL-CCL collective operations.
- **Evidence:** Final report §3 (p. 2), §9 limit (4) (p. 6); `related-work-notes.md` (CXL-CCL [9], §2.2/Fig. 1, pp. 3–4).

---

## Remaining Backup-Table Questions

### Q6. FAI-10 finishes bursts in 15 cycles at H = 8—faster than CGRR's 38.5 cycles. Why not just use FAI-10?
- **Backup slide:** **Backup B2** (Table 3)
- **Spoken answer:** FAI-10 wins only when bursts are rare and isolated, because one ten-request high-priority turn drains a lone eight-request burst immediately. As soon as bursts return quickly in closed-loop runs, FAI-10 stalls behind ten-request low-priority turns and drops 37.0% below round-robin in weighted speedup at (1, 40). In the separate high-load sweep, only 50–70% of seeds pass both latency targets from 0.70 load upward, and its time-stamped circuit is 38.2% larger with a 23.84 ns slowest path.
- **Evidence:** Final report Table 2 & Table 3 (p. 5), §8.3–8.5 (pp. 5–6), Table 4 (p. 6).

### Q7. Why does CGRR lose to round-robin at (H = 1, Tcomp = 40)?
- **Backup slide:** **Backup B4** (Figure 4)
- **Spoken answer:** Look at the orange CGRR bar at (1, 40)—it trails round-robin by 7.7% in weighted speedup (much smaller than FAI-10's 37.0% drop, but still a real loss). Here fifteen light apps wake asynchronously while earlier bursts are still draining, and each waking host still holds two credits from the last refill. Because CGRR rotates one request at a time across all credited hosts, fresh arrivals postpone the next refill for exhausted bursts, stretching interleaving and doubling the lone busy host's share from 8.5% to 17.2%; CGOF avoids this by finishing older bursts first.
- **Evidence:** Final report §8.5 last paragraph (p. 6), Figure 4 (p. 6).

### Q8. Is 40 MHz (25 ns) too slow for a real CXL switch? Did you do place-and-route?
- **Backup slide:** **Backup B5** (Table 2)
- **Spoken answer:** We used a relaxed 25 ns clock target (40 MHz) specifically so even the slow time-stamped designs (23.75–23.84 ns) would meet timing in the 32 nm SAED32 teaching library, letting us compare critical paths cleanly under one flow. All numbers are pre-layout—before placement, clock-tree synthesis, and wire routing parasitics—and power uses zero-delay activity simulation. A commercial switch in an advanced node would pipeline the arbiter, but the ~2× critical-path advantage from dropping the 16-way age comparator remains structural.
- **Evidence:** Final report §2 (pp. 1–2), §7 "Synthesis" (p. 4), Table 2 (p. 5), §9 limit (3) (p. 6).

### Q9. Where is the latency-target (SLO) load sweep data?
- **Backup slide:** **Backup B6** (Figure 3)
- **Spoken answer:** Here is Figure 3: 4 busy servers and 12 light servers on a 90%-ready port, tested against both a 40-cycle request P99 target and a 48-cycle burst-completion P99 target, with port capacity at 0.806 busy load. On the 20-seed mean criterion, round-robin passes only up to 0.40 while CGRR passes all the way to capacity—2.0× the allowable busy load. Under the stricter per-seed criterion (at least 18 of 20 seeds passing both targets), round-robin and FAI-10 stop at 0.30 while CGRR still reaches capacity—2.7× the allowable busy load.
- **Evidence:** Final report §7 (p. 4), §8.4 & Figure 3 (p. 5).

---

## Additional Likely Questions from a Networking Audience

### Q10. Could you fix CGRR's 7.7% loss at (1, 40) without bringing back time stamps?
- **Backup slide:** **Backup B4** (Figure 4)
- **Spoken answer:** We did not build or test a fix in RTL yet, so we cannot claim a measured result. One timestamp-free idea we noted in Section 9 is letting a high-priority host spend both of its credits back-to-back on a single visit, which would finish draining bursts faster without postponing refills—at the cost of slightly longer busy-server gaps.
- **Evidence:** Final report §9 limit (2) (p. 6).

### Q11. What if all 16 servers are busy, or all 16 are light?
- **Backup slide:** Closing slide (or Table 4 / Backup B2)
- **Spoken answer:** Under symmetric load where all hosts land in the same class, every host gets the same credit budget, so 2:1 behaves like equal-share round-robin without favoring anyone—though as we note in Section 9, using 1:1 credits or plain RR-1 avoids unnecessarily stretching rounds when every server is high-priority. We did not run a dedicated all-16-same-class sweep in our 16-host experiments.
- **Evidence:** Final report §9 first paragraph (p. 6).

### Q12. Did you model CXL packet framing, link flow-control credits, or DRAM response latency?
- **Backup slide:** Closing slide (or Slide 3)
- **Spoken answer:** No—we modeled a single switch output port with 16-entry per-host FIFOs holding 105-bit request descriptors and backpressure via a memory-ready signal (100% or 90% ready). Full CXL.mem packet framing, link-level credits, and DRAM bank timing are outside this study; those belong to a full-system CXL simulator such as CXL-DMSim.
- **Evidence:** Final report §6.1 (p. 2), §9 limit (4) (p. 6), ref [18] (p. 7).

### Q13. Why does CGRR's critical path still double RR-1's (12.35 ns vs. 6.24 ns) if there are no time stamps?
- **Backup slide:** **Backup B5** (Table 2)
- **Spoken answer:** Even without time stamps, CGRR still checks whether any waiting host has remaining credit, triggers same-cycle credit refills when all active hosts run out, and updates the per-host classifier counters—that combinational refill and classification logic accounts for the gap between 6.24 ns and 12.35 ns. Meanwhile, only 32 of CGRR's 493 extra flip-flops over RR-1 are for credits; 446 belong to the classifier's window counters.
- **Evidence:** Final report §8.2 (p. 4), Table 2 (p. 5).

### Q14. Why compare against an FAI-10 baseline when FAI-CXL is a system-level paper?
- **Backup slide:** **Backup B2** (Table 3)
- **Spoken answer:** Published FAI-CXL specifies service-based classes, FCFS within each class, and configurable dispatch quotas (set to ten in its experiment), evaluated in ChampSim and Ramulator rather than RTL. To measure cycle-level behavior and hardware cost inside one shared switch circuit, we reconstructed a single-output ten-turn version using 32-bit admission time stamps for oldest-first ordering. All area and critical-path numbers belong strictly to our synthesized reconstruction, not to the published paper.
- **Evidence:** Final report §4 (p. 2), §5 (p. 2); `related-work-notes.md` (FAI-CXL [12], pp. 1, 5, 7).
