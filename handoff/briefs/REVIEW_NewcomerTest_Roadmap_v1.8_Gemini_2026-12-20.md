Newcomer Review: Roadmap v1.8 (2026-12-20)
Reviewed Document: Roadmap_v1.8_Claude_2026-12-20
Reviewer Persona: Intelligent newcomer with no physics or blockchain background (fresh read; no prior versions referenced)
Date: 2026-12-20
Prepared by: Gemini (relayed by Claude for Chris)
(1) Every Place I Stumbled
Below are the exact quotes from Roadmap v1.8 that stopped me as a non-physicist, non-blockchain reader, why each one caused friction, and a concrete rewrite.
1. Undefined "tick" vs. "moving" mechanics
* Exact quote: "Two particles approach from opposite sides. One tick, a step of simulated time, brings them together. On the next tick they turn and leave in opposite directions. You still have two particles and their motions still cancel."
* Why it stopped me: I can picture two balls bouncing, so "motions still cancel" makes vague sense—until I ask which way they turn and why a toy gas needs rules about turning instead of bouncing straight back. Later, the doc introduces "six neighbours" and a "tie bit," which answers this, so the opening tease feels slightly mysterious rather than concrete.
* Concrete rewrite: "Two particles approach a cell from opposite sides. One tick (a single step of simulated time) brings them together. On the next tick, they turn away from each other along a different pair of directions—still two particles, still balanced in opposite directions."
2. "Digital fingerprint" without explaining how it catches edits
* Exact quote: "Give each cell a digital fingerprint. Combine fingerprints in pairs, then pair the results until one remains. That top fingerprint, the state root, represents the grid."
* Why it stopped me: I understand a fingerprint as a unique ID, so combining them into one top fingerprint makes sense structurally. What stopped me is why changing one cell changes the top fingerprint—that only clicks if you explicitly say changing even one cell alters its fingerprint and cascades all the way to the top.
* Concrete rewrite: "Give each cell a digital fingerprint (a short code generated from its contents). Combine fingerprints in pairs, then pair those results until only one remains at the top. If even one cell changes, its fingerprint changes—which changes every paired fingerprint above it all the way to the top code, called the state root."
3. "The ledger links each page of the world's history to the previous page."
* Exact quote: "The ledger links each page of the world's history to the previous page."
* Why it stopped me: Nice metaphor, but as a newcomer I don't know whether "links" means a hyperlink, a page number, or a tamper-evident fingerprint chain. Without that, "ledger" just sounds like a diary.
* Concrete rewrite: "The ledger is a tamper-evident history log where each page includes the digital fingerprint of the previous page—so editing an old page breaks the chain."
4. "Slow currents" and "estimated contribution to stress"
* Exact quote: "Slow currents can carry part of the push for many ticks. Subtract their estimated contribution to stress. Does what's left (the residual) still track the earlier motion?"
* Why it stopped me: I just learned "stress" means particles carrying motion between sliding layers of gas. Now suddenly there are "slow currents" whose contribution gets "subtracted," leaving a "residual." I don't know if a slow current is a swirl, a gentle wind, or an artifact of the simulation, or why subtracting it answers whether the gas remembers a push.
* Concrete rewrite: "Even after a push spreads out, gentle, slow-moving currents in the gas can carry part of that motion for many ticks. We estimate how much of the motion transfer (stress) comes from those slow currents and subtract it. Then we check whether the leftover part (the residual) still shows a memory of the original push."
5. "Settlement" and "play credits" vs. "missing the fingerprint deadline"
* Exact quote: "Settlement tracks deposits, rewards and fines in play credits with no cash value. In the local test, workers put down 20,000 credits. Missing the fingerprint deadline cost 3,200 credits, the fee for serving one tick."
* Why it stopped me: Wait—why is the penalty for missing a deadline "the fee for serving one tick"? Is 3,200 credits what a worker gets paid, or what it loses? Calling a fine "the fee for serving one tick" without saying "forfeiting one tick's pay" made me re-read it twice.
* Concrete rewrite: "Settlement tracks deposits, rewards, and fines in play credits (no real money). In the local test, each worker deposited 20,000 credits. Missing the deadline to submit a fingerprint cost a worker 3,200 credits—equal to the payout for running one tick."
6. "A supplier can hide poor results and skew which blocks earn that label"
* Exact quote: "A supplier can hide poor results and skew which blocks earn that label, but withholding measurements cannot change the next state under this rule."
* Why it stopped me: This is super honest, which I appreciate, but as a newcomer it raises an immediate question: if hiding bad results doesn't change the next state, why does it still matter? A half-sentence clarifying the consequence ("making the verified blocks look more reliable than the device really is") would save me from wondering.
* Concrete rewrite: "A supplier can still hide poor results, making the verified blocks look more reliable than the device really is. However, under this rule, hiding measurements cannot change what the next state of the world becomes."
7. "Both reports below place registration 2b0f872 before run 49d1394."
* Exact quote: "Both reports below place registration 2b0f872 before run 49d1394."
* Why it stopped me: I know from "Words you will meet" that a commit is a saved project version, but dropping raw 7-character hex codes (2b0f872 and 49d1394) right into the first row of a newcomer table feels jarring and overly technical.
* Concrete rewrite: "Both reports record that the saved plan (version 2b0f872) came before the saved run (version 49d1394)."
8. "6.270144814466887e-7 (about 6.27e-7)"
* Exact quote: "The pilot projected a standard error of 8.18e-7 for the winning design. The draft requires positive sample counts and at most 6.270144814466887e-7 (about 6.27e-7) within one hour."
* Why it stopped me: A 16-digit scientific-notation number in the main four-week table stopped me cold. Putting the rounded version first (or moving the 16-digit exact threshold to the appendix) makes the table readable without losing rigor.
* Concrete rewrite: "The pilot projected a noise estimate (standard error) of about 8.18 × 10⁻⁷ for the best design—higher than the draft's limit of 6.27 × 10⁻⁷ (exact limit in the appendix) within a one-hour compute budget."
9. "All three detection counts and the duplicate assignment count fell inside their registered ranges."
* Exact quote: "All three detection counts and the duplicate assignment count fell inside their registered ranges."
* Why it stopped me: Inside the 2027-01-12 bullet list, "all three detection counts" comes out of nowhere—it doesn't say three what (you have to scroll way down to the appendix table to discover it means 1, 376, and 4,357 wrong cells in 40,000).
* Concrete rewrite: "The spot checks caught the expected number of planted errors across all three test levels (1, 376, and 4,357 wrong cells out of 40,000), and the number of duplicate assignments fell inside its target range (details in the Network appendix)."
10. Unexplained "Changes since v1.7" note directed at Claude
* Exact quote: "Claude, on landing: the three future run notes (2027-01-12, 01-14, 01-17) are named without the runs/ prefix, because the docs test checks that every cited runs/ file exists."
* Why it stopped me: This reads like an internal sticky note left between team members rather than part of a public newcomer roadmap. It broke the spell of being addressed as an outside reader.
* Concrete rewrite: Move to a footnote or internal editor comment, or rephrase for readers: "Note: The three future run notes (2027-01-12, 01-14, and 01-17) are written without a runs/ folder prefix because those files do not exist yet."
11. "Dense" and "sparse" used before full contrast is clear in the table
* Exact quote: "On the sparse grid the list had to beat scanning on median time and the entire paired difference interval had to fall below zero."
* Why it stopped me: "Words you will meet" defines sparse world ("mostly empty"), which helps, but "entire paired difference interval had to fall below zero" is pure statistics jargon dropped into the main table without a plain-English gloss ("meaning the list had to be reliably faster across repeats, not just on average").
* Concrete rewrite: "On the mostly empty (sparse) grid, keeping a list had to beat scanning on median time and be reliably faster across repeated runs (its entire uncertainty range had to be below zero)."
12. "Schwinger model" defined twice, slightly out of rhythm
* Exact quote: Under Words you will meet: "The Schwinger model describes charges interacting through an electric field along a line." Under Exit tests → Workers, fields, quantum devices and learning: "The Schwinger model describes charges interacting through an electric field along a line. Its small size lets us compare a quantum device with an exact calculation and ask whether it captures the field’s effect."
* Why it stopped me: Minor stumble, not a blocker—seeing the exact same sentence repeated in two places felt slightly redundant, though the second sentence added helpful context ("why we use it").
* Concrete rewrite: Put the complete two-sentence explanation in Words you will meet and shorten the appendix reminder to a brief callback.
13. Unclear "6 × 64 = 384 per 40,802" in the Network appendix
* Exact quote: "Count the calculations that produce tie bits. Spot checks must cost exactly 6 × 64 = 384 per 40,802 worker calculations, under 1%."
* Why it stopped me: Where did 6 and 40,802 come from? I can guess 64 is the 64 random cells checked, but 6 (six neighbours? six steps?) and 40,802 (why 802 more than the 40,000 cells?) aren't explained right there.
* Concrete rewrite: Briefly annotate the formula (e.g., "6 tie-bit calculations per cell × 64 checked cells = 384, out of 40,802 total worker calculations—under 1%").
(2) Four-Week Plan: Who Does What & Pass/Fail Checkability
For every dated row/milestone in the four-week plan, I checked: (a) Does it tell me who does what? and (b) How would I know it passed or failed?


Date
	Owner(s) Listed
	Tells Me Who Does What?
	How Would I Know It Passed or Failed? (Checkability)
	2026-12-20 (Registration)
	ChatGPT and Claude
	Partial. Lists both names, but doesn't specify who drafted vs. who reviewed.
	Clear. Both plans must be committed before measurement (2b0f872 before 49d1394).
	2026-12-20 (Q2 follow-up pilot)
	Claude and ChatGPT
	Yes (mostly). Says both reviewers must read the revised plan before Claude freezes it publicly.
	Clear. Pilot is explicitly labeled Infeasible because projected standard error (8.18e-7) exceeds the 6.27e-7 cap within one hour.
	2026-12-22
	Claude
	Yes. Claude owns the Q2 gas-memory report.
	Clear. Explicitly marked Q2 INCONCLUSIVE (validity gates passed, max residual difference +2.21 standard errors vs. required > 3).
	2026-12-23
	Grok and Claude
	Partial. Doesn't split roles between Grok and Claude.
	Clear. Explicitly marked Q4 PASS (flagged +0.5 deliberate copies and raised 0 alarms in 64 fresh comparisons).
	2026-12-24
	Gemini and Claude
	Partial. Doesn't say who wrote the quiz vs. who checked it.
	Clear. Quiz done: 24 expected answers match offline explorer, every lesson has a question, correct scores/explanations, restart clears score.
	2026-12-27
	Claude and Grok
	Partial. Doesn't split who ran vs. who verified.
	Clear. Explicitly split: Correctness PASS, speed FAIL (384/384 ticks, 768/768 roots, broken mask caught; 152.3 vs. 151.3 ms, interval +1.6 to +11.2 ms).
	2026-12-29
	Chris and Claude
	Yes. Two operators on Chris's PC use separate IBM identities (one read-only) to retrieve the same job.
	Clear. Live and offline checks finish without errors and match every measurement in order and all counts.
	2026-12-30
	Chris and Claude
	Yes (mostly). Chris's PC and the cloud run the same 256 × 256 world independently.
	Clear. Must match all 1,000 successive roots.
	2027-01-02
	Claude and Grok
	Partial. Requires "a named independent reviewer" to sign off, doesn't specify who between Claude/Grok wrote vs. reviewed.
	Clear. One command passes all 5 payment-bug tests and catches all 36 planted code faults; independent sign-off that no credits were lost or duplicated.
	2027-01-04
	Chris and Gemini
	Partial. Doesn't specify who recruits the five newcomers vs. who records the timings.
	Clear. At least five newcomers each run the demo unaided in under 15 minutes, with first answers and hesitations recorded.
	2027-01-06
	Chris and Claude
	Yes (mostly). Uses Chris's RTX 5070 GPU vs. ordinary processor.
	Clear. GPU matches CPU on 1,000 roots and every queried cell; all paired timings published.
	2027-01-08
	Grok and Claude
	Partial. Doesn't split who codes the 3D prototype vs. who verifies timings.
	Clear. Working code published; every local answer matches whole cube; five side-by-side timings at each delay for cubes 32 and 64 cells wide.
	2027-01-10
	ChatGPT, Claude and Grok
	Partial. Lists three assistants plus "a named independent reviewer" without assigning who runs the live rehearsal vs. who audits.
	Clear. Passed live IBM read-only rehearsal plus independent sign-off on all checklist items (altered data, late plans, restart safeguards, signed draws, publication times, independent retrieval).
	2027-01-12
	Chris, Claude and Grok
	Partial. Names three owners for the two-computer run, without specifying which role each plays.
	Clear (with minor jargon). 8 explicit pass conditions (replay/settlement first, published network rules, two physical PCs, proportional work, 3,200-credit fine, 100% forgery/corruption catch, registered detection/duplicate ranges, ≥99% caught in 44 ticks over 1,000+ trials, cost formula reported).
	2027-01-14
	Claude and Chris
	Partial. Says "an independent auditor verified both proofs" without naming who that is relative to Claude and Chris.
	Clear. 4 explicit pass conditions (Jan 10 review passed first, two independent time-proof services for same registration, auditor verified both before first pulse, ≤60s estimated quantum-device time).
	2027-01-17
	Chris and Claude
	Yes. Explicitly specifies Chris approves the run before submission; independent auditor reproduces evidence.
	Clear. 6 explicit pass conditions (prerequisites documented, Chris approved, 4,096 measurements returned, auditor matched all 16 counts/ledger, ≥80% zero net charge & ≤0.20 error limits, attempt log published & automated checker accepted block).
	

Bottom line on Section (2): Pass/fail checkability is excellent (15/15 dated entries give concrete, falsifiable criteria). Role clarity ("who does what") is good but uneven—it's crystal clear where Chris's hardware or approval is involved, but frequently leaves AI assistant pairings (e.g., "Grok and Claude") without stating who is the builder vs. who is the independent reviewer.
(3) Scores (1–10)
* Clarity: 8 / 10 — The opening toy-gas hook, "Where we are today, in one minute," and pre-table glossary make the big picture genuinely approachable, dragged down only by a few jargon spikes (hex commit hashes, 16-digit scientific notation, and unexplained "40,802" math in the appendix).
* How Convincing: 8 / 10 — Tying every claim to pre-registered rules, independent audits, and concrete pass/fail counts makes the roadmap feel unusually disciplined, though keeping "two machines" and "first live hardware block" still open means the hardest proofs are ahead.
* Honesty: 10 / 10 — The dedicated "What failed, in one place" section, explicit INCONCLUSIVE/FAIL verdicts (like the 0.7% slower dirty-set list and the 2 missed faults out of 36), and candid admission that suppliers can still skew which blocks get verified show zero hand-waving.
* WHOLE Roadmap: 8.5 / 10 — As a newcomer, I came away understanding what the project is trying to prove, what already failed, and exactly what evidence is required over the next four weeks; a light pass to tighten owner roles and smooth out the few sticky spots in Section (1) would push it past 9.