I cannot open or write to Google Drive from here.

## (1) Newcomer Score (6.5 / 10)

* **Clarity:** 7 / 10
* **Honesty:** 7 / 10
* **Usefulness:** 5.5 / 10

I get the core picture: a six-direction grid of gas particles that bounce and move tick by tick, recorded in a tamper-evident logbook so people can check the math, paired with experiments on quantum computers and rules to stop people from rigging steps or cheating on shared work. The document is remarkably candid about broken tests, rigged odds, and unfinished pieces. Where it drops points for a newcomer is the dense chain of quantum-block rule changes ("chains" 1 through 5, pulses, schedules, witnesses) and a four-week schedule that relies on internal project shorthand without explaining why a newcomer should care about each milestone.

---

## (2) Sentences I Had to Read Twice or Did Not Understand

* > "We are not trying to prove that the real universe is a simulation. Building a simulation cannot show that."


I had to re-read this to see why it was stated so flatly. I understand the disclaimer, though I wasn't sure why the project is named after simulation theory if it says a simulation can't prove anything about the real universe.
* > "Four separately written programs, including one in a web page, compute the same history. Three can also check somebody else's history and reject all 510 altered histories in our test set"


"Four" in the first sentence and "Three" in the next left me wondering which program doesn't check someone else's history—or if the web-page program is the odd one out, since the next column says its own verification tool is outstanding.
* > "The honest description of the third rule is that a successful quantum measurement *licenses* the step; it does not *choose* the outcome."


I read this twice because "licenses" sounded like a permission slip or a driving licence rather than a clear role in a computer step. Even after the explanation, it felt slightly bureaucratic.
* > "We found that chain 3 accepts a commitment claiming to have been made before a pulse, even when that pulse is already public."


I had to read this slowly to picture how someone could claim to have sealed a promise *before* a public number came out when that number is already public. The cheat makes sense once you see they are backdating a claim, not actually travelling in time, but the wording tripped me up at first.
* > "Both outside reviewers agree that no design can let a measurement steer the next state without giving the supplier a retry, unless some trusted party guarantees each measurement is run once."


This was dense on first pass. I followed that letting a measurement steer the outcome opens a retry loophole, and that a trusted party watching for single use is one possible fix, but the phrasing took two passes.
* > "The chain trusts the pulse service completely, and stops if a scheduled pulse is missing."


I wasn't sure whether "stops" means the whole project halts, one calculation pauses, or the ledger refuses to advance until a pulse appears.

---

## (3) Words Used Before They Are Explained

* **Ledger** — used in "written into a **ledger**" before the bold definition in the next paragraph.
* **Graphics card** — used in the table ("graphics-card acceleration") before it is explained in Phase 2 and the glossary.
* **Chain 3** — introduced under "Cancelling and trying again — fixed in chain 3" before "chain" or numbered "chains" are explained as versions/designs of the quantum-block mechanism.
* **Pulses** — used in "Pretending to have committed earlier" ("before a pulse, even when that pulse is already public") before "pulses" are defined two sentences later as numbered releases of the public random number.
* **Commitment** — used in the table and text under "Pretending to have committed earlier" before the term is defined in the following paragraph.
* **Witness** — used under Chain 4 ("from a registered witness") before "witness" is defined in the glossary at the end.
* **Schwinger model** — named in Phase 5 ("describes electric charges and their electric field along a line") with only a one-clause description rather than an explanation of what is being tested or why it matters.

---

## (4) Contradictions in the Text

* **Quantum block hardware status (Table vs. Phase 5 text):** The summary table says "No hardware run yet" for the quantum block, while the "What failed, in one place" list says "Chain 5 stops every supplier-side cheat, at a price: the quantum measurement no longer influences the next state"—which reads as if chain 5 is already running or settled, even though the schedule says checking chain 5 against contract v0.5 and reviewing it happens by 22 Dec and no quantum-block hardware time will be spent until after that review.
* **Sharing the work status (Table vs. Phase 3 text):** The table says "The replacement payment and fine system is not integrated," while Phase 3 says "The replacement remains outside the running system until it is independently checked and integrated" and eight rounds with an outside AI agent did not produce a complete runnable set—so it isn't just unintegrated, it isn't finished yet.
* **Four-week plan vs. "Later, in order":** The four-week plan ends on 12 Jan with two real machines sharing work and real newcomers testing the explorer, and then says "Later, in order: the graphics-card version... the gas in three dimensions, then light and gravity." Yet the table lists "graphics-card acceleration and 3D" as still outstanding under "Calculating less" and "Light and gravity" as having one small wave test, making it unclear whether graphics-card and 3D work start after 12 Jan or overlap earlier.

---

## (5) Three Changes That Would Raise My Score Most

1. **Explain the "chains" (1 to 5) in plain order at the top of the quantum-block section.** Instead of jumping straight into rules 1–3, chain 3, backdating, chain 4, and chain 5, give a short, plain overview of what a "chain" is here and why the project went from chain 1 to chain 5.
2. **Use plain everyday words in the four-week plan.** Replace internal shorthand like "Schwinger run," "chain 5 against contract v0.5," "round 5 files," and "registered follow-up experiment" with what is actually happening in plain English.
3. **Group the exit tests by topic or phase instead of dumping 40+ rows into two long tables.** A newcomer gets lost in long lists of numbered items (`Phase 3.7, existing checks`, `Phase 3.7, two sources`, `Phase 3.7, test faults`) without a short summary of what passes and fails in each area.

---

## (6) What the Project Is and Where It Stands (In Five Sentences)

This project builds a grid-based gas simulation where particles follow simple local rules tick by tick, and every tick is recorded in a tamper-evident ledger so anyone can check the history. The team is testing how much physics emerges from these rules, how strangers can share computing work without trusting one another, and how quantum computers and public random numbers fit into the system. So far, the basic gas world, small-scale history checking, past-light-cone shortcuts, and local cheat-catching simulations work, while big replays, two-machine tests, 3D/graphics-card speedups, and light and gravity are unfinished or not started. Several experiments and quantum-block designs have hit real failures or loopholes—such as an interference test failing on IBM Kingston and ways to rig random draws—which the team documents and tries to close in newer versions like chain 5. Over the next four weeks, the team plans to finish and review the quantum-block and settlement-system code, run a larger replay and a Schwinger quantum test with Chris's approval, investigate the Kingston failure, and test the browser explorer with real newcomers.

---

## (7) Builder Editor Score for Status Table and Four-Week Plan (6 / 10)

As a careful editor looking at whether a **builder** could use the status table and four-week plan to decide what to do next, I give it **6 out of 10**.

* **What works for a builder:** The roadmap explicitly flags **Chris-gated** items, gives concrete target dates (22 Dec, 29 Dec, 5 Jan, 12 Jan), states clear "Done when" criteria for several rows, names exact evidence files (`docs/ROADMAP_EVIDENCE.md`, `runs/2026-12-16_qblock_chain5_beacon_schedule.md`, `handoff/briefs/BRIEF_Roadmap_v1.4_ChatGPT_2026-12-16.md`), and defines dependency/stop rules if a test fails or slips.
* **Where it falls short for a builder:** The four-week table mixes engineering tasks, code reviews, hardware runs, and user testing without naming who owns each non-Chris-gated task (for instance, whether Claude, ChatGPT, Grok, or Gemini leads the 22 Dec quantum-block review or the 5 Jan Kingston investigation). Several "Done when" conditions are underspecified for execution (such as "each open limit is measured or stated" or "a measured cause, or a registered follow-up experiment"), and the exit-test tables list `E`, `Q`, and `B` without tying individual rows to specific task owners, blockers, or acceptance thresholds in the roadmap itself.
