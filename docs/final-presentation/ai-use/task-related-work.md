# Task: check the related-work claims for the ECE 509 final presentation against the papers

A 7-minute class talk will place our project in the context of related work, including papers this class read during the semester. Your job is to check each sentence the talk plans to say about someone else's paper against that paper, and to give the slide builder wording that is safe to put on a slide. This is a read-and-report task: you write one notes file and change nothing else.

## Why this matters

The talk is graded by the course instructor, Prof. Radhika Mittal. She chose the class readings, and she is the first author of one paper we cite (IRN, "Revisiting Network Support for RDMA", SIGCOMM 2018). A sentence that misstates a paper she wrote or assigned would cost the team credibility in front of the person grading them. A cautious sentence that is exactly right is worth more than a vivid one that is slightly off.

## Read first

1. `docs/final-presentation/OUTLINE.md` in this repo, especially the notes for slides 3 and 4 and the backup-slide table. These hold the planned tie-ins.
2. Our final report, `<local-downloads>/ECE509_Final_Report.pdf`: Section 1 (Introduction), Section 4 (related work) and the reference list. The talk should not say more about a paper than the report does unless you have checked it in the paper.

## Papers available on this machine

Class readings are in `<local-downloads>/ECE509_Readings/`:

- `cxl-ccl.pdf`: CXL-CCL (class reading for 10/23, "CXL Shared Memory Pool"; our reference [9])
- `irn.pdf`: IRN (class reading for 10/14; our reference [10])
- `falcon.pdf`: Falcon (class reading for 11/06; our reference [11])
- the other class readings, in case one of them offers a natural tie-in (for example `rmt.pdf`, `p4.pdf`, `spectrumx.pdf`, `ultraethernet.pdf`, `snap.pdf`)

Also in `<local-downloads>/`:

- `againstCXLMemPool.pdf`: "A Case Against CXL Memory Pooling" (optional class reading for 10/23; our reference [3])
- a file whose name starts with `FAI-CXL_An_Efficient_Hardware-Accelerated`: the FAI-CXL paper (our reference [12]), the design our project started from

PyMuPDF (`import fitz`) is installed for extracting text. Pond [2], TPP [6], the CSFQ-inspired transport [7] and DRR [16] are not on this machine. For those, use the web if you have a tool for it and read the paper's own abstract or text; if you cannot reach the paper, say so and limit the wording to what our report states.

The class schedule, with the date each paper was read, is at `https://courses.grainger.illinois.edu/ece509/fa2026/syllabus.html`.

## What to check

For each planned statement below, find the passage in the paper that supports or contradicts it.

1. CXL-CCL: nodes share a CXL memory pool. What exactly is shared, between what, and through what hardware (is there a switch in their setup)? Is "requests from different hosts still collide at a switch port" a fair thing to say with this paper as the example, the way our report's Section 1 cites [8, 9]?
2. Pond: pooling recovers unused (stranded) memory, on the condition that the added latency stays small. What does the paper actually say about latency and pool size?
3. "A Case Against CXL Memory Pooling": what are its arguments, and is latency of the shared path one of them? State its real arguments so the slide does not put words in its mouth.
4. TPP and the CSFQ-inspired transport: they act over longer time scales than a per-cycle arbiter. What time scale does each paper state for its own decisions?
5. IRN and Falcon: our report says "a datacenter network can drop or mark packets and let senders slow down [10, 11]". Is that an accurate use of each paper? What is the most accurate single sentence that contrasts them with a CXL link, which never drops and uses credit-based flow control? Note that IRN argues RDMA does not need a lossless network (PFC), which is the opposite situation from CXL; check whether that contrast can be stated cleanly.
6. FAI-CXL: it classifies hosts into two classes by how much service they received, gives the classes turns of 10 requests, and orders requests by age, which needs time stamps. Check each part against the paper, and check what the paper itself reports about hardware cost. Our arbiter is "FAI-CXL-inspired" and not a reimplementation; note any place where the slide wording should make that clear.
7. DRR: our credits are like a per-round quantum in deficit round-robin, with the weights set at run time by a classifier. Is "close to weighted round-robin" a fair description?

Then look for at most two further tie-ins to papers the class read that would come naturally in a talk about a hardware scheduler at a switch port (for example, a programmable or hardware scheduler discussed in class, or credit-based flow control in another reading). The user asked for these only where they are natural. "None worth adding" is a good answer if that is what you find.

## What to write

One file, `docs/final-presentation/related-work-notes.md`, with:

1. A summary table at the top, one row per statement: the planned statement, a verdict (supported, supported with rewording, or not supported), and the wording you recommend for the slide (at most 20 words) and for speech (one sentence).
2. Below it, one short section per paper: the supporting quotation, copied exactly, with its page number; one or two sentences on what the paper does and does not say; and anything about it the speakers should avoid saying.
3. A one-paragraph answer the speakers can give if asked "how is your project different from the CXL-CCL paper we read?" and one for "how does this relate to IRN?".
4. The optional extra tie-ins, each with its evidence, or the statement that none is worth adding.
5. A list of what you could not check and why.

Mark each recommended sentence as either checked against the paper's text or resting only on our report's description.

## Limits

- Create or edit only `docs/final-presentation/related-work-notes.md`. Do not edit any other file. Do not commit, push, or create branches. Other workers are writing in `docs/final-presentation/` at the same time; leave their files alone.
- Quote exactly. Do not paraphrase inside quotation marks, and do not cite a page you did not read.

## Report back

Reply in Traditional Chinese. Lead with the verdicts: which planned statements are safe as written, which need the rewording you give, and which should be dropped. Then the extra tie-ins if any, and what you could not check.
