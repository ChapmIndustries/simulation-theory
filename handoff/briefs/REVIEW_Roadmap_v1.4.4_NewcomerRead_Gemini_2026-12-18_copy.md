# **Newcomer Review: Roadmap v1.4.4 ("From idea to a working ledger universe")**

**Reviewer:** Gemini (curious, technical first-time reader)  
**Date:** 2026-12-18  
**Target:** Roadmap v1.4.4 (published 2026-12-18)

# **1\. The first place I got lost or bored (and why)**

In the **"Where we are today, in one minute"** table, under the Quantum block row:"software version 5 stops supplier-side cheats in tests (10 of 12 code-review faults fixed with tests; 2 open; reference file replayable on its own; schedule registration tested across 2,000 trials), and a strict registration layer (QRG6) is merged, but it still needs a hardware version of the registration rules (today they accept only simulated measurements), a real quantum-hardware run of a quantum block, and a chain that actually uses authenticated public random values (a checker for them now exists and passed on 20 real values from the NIST beacon)"

Why: That is a \~90-word pile-up of parenthetical status notes packed inside a "one minute" overview table before I have even been told what a quantum block, a supplier-side cheat, QRG6, schedule registration, or the NIST beacon is. Up to that row the document was engaging and clear; hitting that cell felt like tripping into an internal engineering ticket board.

# **2\. Terms used before they are explained**

| Term | Where first used | Where explained (or "never") |
| :---- | :---- | :---- |
| quantum block | Top builders' note ("latest quantum-block findings") and "Where we are today" table | "Words used on this page" glossary at the end (and informally in Phase 5\) |
| QRG6 | "Where we are today" table ("Quantum block" row) | Never expanded; briefly described as "a strict registration layer" in Phase 5 |
| NIST beacon | "Where we are today" table ("Quantum block" row) | Phase 5 ("Choosing what happens next") defines public random numbers from NIST, and glossary |
| contract v0.5 | "The plan for the next four weeks" table (22 Dec row) | Never |
| RTX 5070 | "The plan for the next four weeks" ("Later, after the 12 Jan milestones") | Never (context implies a graphics card) |
| IBM Fez / IBM Kingston | Phase 5 ("A quantum walk") | Never (context implies specific free IBM quantum machines) |
| schedule grinding | Exit tests, Phase 5 table ("Quantum chain 5" row) | Never by that exact name (the concept of choosing schedules late is described in Chain 5 prose) |
| round 5 files | Phase 3 ("Still to do") | Never (context implies files from an earlier round with an outside AI agent) |
| synthetic-only | Exit tests, Phase 5 table ("Quantum chain 5 replay & review" row) | Never by that exact label (earlier prose says "accepts only simulated measurements") |
| backdating | Phase 5 table (Chain 3 row) | Same cell (parenthetically explained) |
| state fingerprints | Phase 1 ("The big replay") | Same sentence (defined inline and in glossary) |

# **3\. Places where two parts of the document disagree**

**The 12-fault code review count disagrees with itself across four sections:**

1. **"Where we are today, in one minute" table (`Quantum block` row):**"10 of 12 code-review faults fixed with tests; 2 open"  
2. **Phase 5 (`Chain 5: removing the remaining handles`):**"ChatGPT code review (12 faults found, 3 serious): 10 faults are fixed, each with a test; 1 remains open (a hardware check list)." *(10 \+ 1 \= 11, not 12.)*  
3. **Exit tests table (`Quantum chain 5 replay & review` row):**"ChatGPT review (11 of 12 faults fixed with tests)" ... "passed except one open fault (hardware check list)"  
4. **What failed, in one place:**"ChatGPT's code review also found 12 faults (3 serious), with 1 still open (a hardware check list)."

*(Note: I did not count the differences in "Changes between versions" as contradictions, since those bullets are explicitly dated historical snapshots of v1.4.2 and v1.4.3.)*

# **4\. Five questions I still have**

1. If Chain 5's quantum measurement no longer influences the next state, what happens if an IBM machine is slow or offline—does the block still advance on schedule as "unverified," or does the chain wait?  
2. What is the "hardware check list" (the 1—or 2?—open fault from ChatGPT's 12-fault code review), and why isn't it already folded into the planned hardware version of QRG6?  
3. How will the team provide "public proof of when a registration was published" before the 22 Dec milestone that requires one schedule to be publicly registered with a timestamp before its first pulse?  
4. In Phase 1, why hasn't the failed prediction for how a stirred fluid's long-term memory fades stopped Phase 2 or Phase 3 work—or does nothing in those phases depend on that result?  
5. If finishing the settlement system from the "round 5 files" hits a snag before 22 Dec, what is the fallback plan?

# **5\. Scores (1 to 10\)**

* **Clarity:** 7.5/10 — Strong analogies in the opening, but the "one-minute" status table and Chain 5 bullets still read like dense internal release notes.  
* **Honesty:** 9.5/10 — Unusually candid about failed runs, abandoned rounds, reviewer scores, and Chain 5's trade-offs.  
* **Would keep reading:** 7.0/10 — The core premise and hand-worked example hook you, though the jargon density in Phase 5 slows momentum.  
* **How convincing the plan is:** 7.5/10 — Clear owners, dates, and exit gates, but the 10/11/12 fault mismatch and tight 22 Dec deadlines leave small cracks.

# **6\. The three changes that would most raise the lowest score ("Would keep reading": 7.0/10)**

1. **Trim the "Where we are today" table to one plain-English sentence per cell.** Move ticket-level counts (QRG6, 10 of 12 faults, 2,000 trials, 20 NIST values) down into Phase 5 or `docs/ROADMAP_EVIDENCE.md` so the overview truly reads in one minute.  
2. **Reconcile the 12-fault count everywhere.** Confirm whether it is 10 fixed / 2 open or 11 fixed / 1 open, and update the status table, Chain 5 prose, Exit tests table, and "What failed" section together.  
3. **Add a 3-step visual summary of "How Chain 5 stays honest."** Replacing the dense Chain 5 paragraphs with a simple sequence (1. Schedule registered early → 2\. NIST pulse picks next state → 3\. Quantum measurement earns "verified" badge) would make the biggest technical section effortless to read.

