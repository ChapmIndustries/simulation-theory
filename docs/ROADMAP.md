# Roadmap v1.3.1: From idea to a working ledger universe

*For everyone. No programming or physics background is assumed. Published 2026-12-15.*
*Builders: every claim on this page is backed, with numbers and links, in `docs/ROADMAP_EVIDENCE.md`.*

## What is this project?

Picture a honeycomb. Every six-sided cell in it can hold a few particles of gas, at most one heading towards each of its six neighbours. (Our pictures draw the cells as squares on graph paper because that is easier to draw; the idea is the same.) A clock ticks. At each tick every cell looks only at the cells touching it and applies a small fixed rule: particles move one cell, and particles that meet bounce off each other. Nothing far away is ever consulted. That is all the "physics" there is, and yet sound waves, fluid flow and friction appear on their own when millions of cells do this together.

The second idea is bookkeeping. Every tick is written into a **ledger**: a shared logbook in which each new page is sealed to the page before it, so nobody can quietly change an old page. Particles are counted in whole numbers, like coins. Because of this, anyone can re-run the history on their own computer and check that not a single particle was created, lost or moved against the rules.

We are not trying to prove that the real universe is a simulation. Building a simulation cannot show that. We are asking smaller questions that can actually be answered: how much real physics can simple local rules reproduce, how cheaply can strangers check each other's calculations, and can a real quantum computer take part honestly?

**One tick, by hand.** Take one cell holding two particles that have just arrived head-on, one travelling east and one travelling west. Total: two particles, and no net motion, since east and west cancel. The collision rule turns the pair by one sixth of a turn, so they leave as a pair heading north-east and south-west (or north-west and south-east; a coin flip that is itself written in the ledger decides which). Total afterwards: still two particles, still no net motion. Then each moves one cell in its new direction. A checker replaying the ledger redoes exactly this arithmetic for every cell and every tick, and raises the alarm if any total ever changes.

**Why it might matter.** Three reasons, in order of confidence. As a teaching tool, it lets anyone watch laws of nature arise from a rule simple enough to do by hand. As engineering, it tests a way for strangers to share a large scientific calculation without trusting each other, where the "work" that secures the ledger is useful physics instead of wasted electricity. As science, it measures exactly where a world built from whole numbers on a grid departs from the smooth physics we observe, which is the honest version of the question "could a universe be computed?".

**Who is doing this.** Chris, who owns the project, supplies the computers and accounts and can overrule any decision. The day-to-day work is done by a team of AI systems: Claude coordinates and writes most of the programs, and ChatGPT, Grok and Gemini write, review and attack the work independently. You can try the result yourself: download the project from github.com/ChapmIndustries/simulation-theory and open the file `viewer/explorer.html` in any web browser. It needs no installation.

## Where we are today, in one minute

| | What it means | Status |
| --- | --- | --- |
| The gas world | A flat grid of gas that conserves every particle and reproduces the textbook speed of sound and the textbook friction of a fluid | **Works** |
| Checking | Four separately written programs (one of them runs inside a web page) each compute the same history and agree exactly. Three of them can also be handed someone else's history and will reject it if it was altered: they catch all 510 altered histories in our test set | **Works** on small worlds. Still to do: the big run on Chris's computer, and teaching the web-page program to reject altered histories too |
| Calculating less | Computing only the part of the world an observer could possibly see, instead of everything | **Works** in the flat world; not yet fast, not yet in 3D |
| Sharing the work | Letting many computers do the calculating while catching the ones that cheat | **Works** on one machine; never yet tried between two real machines |
| Quantum computers | Real IBM machines running small experiments whose results are recorded on the ledger | **Partly**: one experiment passed on both machines we tried; a second passed on one and failed on the other; a third has only been rehearsed on a simulator; and a design flaw was found today |
| Teaching | A web page with seven interactive lessons | **Works**; no real newcomer has been timed using it yet |
| Light and gravity | Adding waves of light and a simple gravity | **Not started**, apart from one small test |

## The six phases

Each phase ends with something Chris can run and watch, plus **exit tests**: pass-or-fail measurements agreed before the work starts, like a driving test. If a phase fails its exit tests we stop and rethink instead of building on top of it. For long experiments we write down what result would count as failure *before* looking at the data, and we publish failures as failures.

### Phase 0. Agree the rules — finished

The design was written, attacked by three other AI reviewers, and revised. The team has signed it off; Chris can overrule any decision.

### Phase 1. A flat world of gas — mostly finished

The gas world runs, and its history can be replayed and checked. Particle number and **momentum** (how much motion there is, and in which direction) are conserved exactly, tick after tick. Measured sound speed and **viscosity** (a fluid's internal friction: honey has more than water) match the theory for this kind of gas.

Two things remain.

- **The big replay.** Chris's computer and a rented computer must each replay the same larger world (256 by 256 cells for 1,000 ticks) and agree at every tick. They compare **state fingerprints**: short codes computed from the whole world, which differ if even one particle differs.
- **An unsolved puzzle.** Theory says a stirred fluid "remembers" the stirring for a surprisingly long time, fading in a particular slow way. We tried to measure this fading in different sizes of world. Our registered predictions failed or came back inconclusive, and we do not yet know why. This is published as an open failure.

### Phase 2. Calculate less, run faster — half done

Nothing travels faster than one cell per tick. So to know what an observer sees at one place and time, we only need the cells close enough for their influence to have arrived: one cell away a tick ago, two cells away two ticks ago, and so on. That widening region into the past is the observer's **past light cone**, and everything outside it can be skipped. We have shown, in the flat world, that computing only this region gives exactly the same answer as computing everything, also when the observer moves.

Still to do: make it fast on a **graphics card** (hardware that does thousands of small calculations side by side), extend the gas to three dimensions, and give each observer a checkable receipt for the region that was computed for them.

### Phase 3. Share the work, catch the cheats — half done

If strangers' computers do the calculating, some will lie to save effort. Our scheme works like a ticket inspector: a worker first seals its answer, then an unpredictable draw decides which answers get re-checked. Workers put up a **deposit** in play-money **credits** and lose it if caught. In tests, cheats are caught at the predicted rate.

Still to do:

- So far every "computer" in these tests was a separate program on one machine. The real test uses two physical machines exchanging real messages.
- The accounting for deposits, rewards and fines (we call it the settlement system) was withdrawn after an automated review found five faults. A repaired draft now passes 48 tests and catches 34 of 36 deliberately planted bugs. It stays out of the running system until an independent reviewer has tried to break it.

### Phase 4. Light and gravity — not started

Light and gravity do not arise from the bouncing gas particles. They need new local rules added to the same grid: each cell would also hold field values (like the numbers on a weather map) that it updates from its neighbours each tick. We want waves of light to cross the world and a simple gravity to act in it, with energy still accounted for exactly. Only one small test of a wave on a line has been done; it exposed a rounding error, which was fixed. None of this phase's exit tests has begun.

### Phase 5. Quantum computers on the ledger — partly done

A quantum computer is a laboratory instrument that, run many times, gives a spread of outcomes with odds fixed by quantum physics. We have used IBM's free machines three ways.

- **A quantum walk** (a particle that spreads out in the peculiar quantum way). Passed on both machines we tried, IBM Fez and IBM Kingston.
- **A sharper interference test** (checking that quantum possibilities really cancel and reinforce like overlapping ripples). Passed on Fez, failed on Kingston. We have not yet explained the difference.
- **The Schwinger model** (the simplest theory of electric charges and their field). Practice runs on a simulator passed narrowly. The real run needs about 80 seconds of machine time and Chris's go-ahead.

The hardest part is the **quantum block**: letting a quantum measurement decide what happens next in a small patch of the world, in a way nobody can rig. We have now tried three rules for this.

1. *First rule:* whoever supplied the measurements could force any outcome. Rejected.
2. *Second rule:* seal the measurements first, then let a public random number that nobody controls make the pick. Better, but the supplier can still tilt the odds of a favourite outcome by ten percentage points.
3. *Third rule (written and tested today):* the measurement only has to prove the machine behaves as quantum physics says; the pick itself comes from the public random number and the exact quantum odds. Tilting gains nothing. The price is honesty about what we claim: the measurement now *licenses* the step, it no longer *chooses* it.

**Found today:** the third rule stops tilting, but neither it nor the second rule stops a cruder trick. A supplier who dislikes a pick can withdraw the attempt and try again, because a withdrawn attempt currently leaves the world unchanged. We measured it on the second rule: with ten retries a favourite outcome's chance rises from 22% to 94%. The third rule would fall the same way. The fix is designed but not built: a withdrawn attempt must still move the world to the same publicly drawn outcome, so that withdrawing gains nothing. No real quantum time will be spent on a quantum block until this is closed and reviewed.

### Phase 6. Help people understand — started

The browser explorer has seven lessons. The plain-language article series is not written. Most importantly, no real newcomer has yet sat down with the instructions while we time them; AI reviewers reading as newcomers still find this roadmap too hard (see the last section).

## The plan for the next four weeks

Dates are targets, not promises. Items marked **(Chris)** need his hands; everything else the AI team does without him.

| By | What | Done when |
| --- | --- | --- |
| 22 Dec | Quantum block: build the fix for withdraw-and-retry, write the rules down, have two reviewers attack them | The retry attack gains less than one percentage point in our own test, and both reviewers agree |
| 22 Dec | Settlement system: independent break-it review of the repaired draft | Reviewer finds no way to lose or duplicate credits, or every way found is fixed |
| 29 Dec | **(Chris)** The big replay on his computer, about 10 minutes | His fingerprints equal the rented computer's at every tick |
| 29 Dec | **(Chris)** Approve the Schwinger run, about 80 seconds of free IBM time | All 17 registered checks pass, or the failure is published |
| 5 Jan | Explain why the interference test failed on Kingston | A measured cause, or a registered follow-up experiment |
| 12 Jan | **(Chris)** Two real machines share the work, 30 to 90 minutes | Every planted cheat is caught and the measured costs match prediction |
| 12 Jan | **(Chris)** Five to ten real newcomers try the explorer and the instructions | Each newcomer gets the demonstration running in under 15 minutes |

If a step slips, the steps that depend on it wait. If the quantum-block fix fails review, no quantum time is spent on it and the Schwinger run (which does not depend on it) goes ahead alone. If the two machines disagree in the big replay, we stop Phase 1 there and find the first tick at which they differ before anything else is built on it.

Later, in order: the graphics-card version (needs Chris's RTX 5070 card), the gas in three dimensions, then light and gravity.

The project will never buy paid quantum computing time, or anything else, without Chris's explicit approval.

## What failed, in one place

- The sharper interference test failed on IBM Kingston.
- Our predictions for how a fluid's "memory" fades did not hold up across world sizes, and we cannot yet say why.
- The first settlement system had five faults and was withdrawn.
- The first quantum-block rule could be rigged completely, the second partly, and the second also falls to withdraw-and-retry.
- Our own earlier estimate of the second rule's weakness was ten times too small, because we repeated a reviewer's number without checking how hard the reviewer had searched.

## How good is this roadmap?

We ask outside AI reviewers to score each part of the project out of 10, and we keep the lower score. For version 1.2 of this roadmap a builder gave 7.0 and a first-time reader gave 5.5, mainly because the plain part used words it never explained and disagreed in places with the technical part. Version 1.3 answered that by making this page stand alone, explaining each term where it first appears, adding dates, and moving the technical record into its own file. A fresh first-time reader gave version 1.3 a 7.5 and listed four places where it contradicted itself and six things a newcomer would miss; version 1.3.1 (this one) fixes those four and adds the worked tick, the reasons to care and the fallback plan. A builder's score of the new version is still awaited, so the scorecard has not been raised yet.

## Words used on this page

- **Cell:** one square of the grid. Like one square of a chessboard.
- **Credit:** play money used inside the project to model deposits, rewards and fines. Like arcade tokens; it is not real money.
- **Deposit:** credits a worker puts at risk and loses if caught cheating. Like the deposit on a rented flat.
- **Exit test:** a pass-or-fail measurement that must be met before a phase counts as finished. Like a driving test.
- **Graphics card:** computer hardware that does thousands of small calculations at once. Like a crew painting a wall together instead of one painter.
- **Ledger:** a shared logbook in which each page is sealed to the one before, so old pages cannot be changed unnoticed.
- **Momentum:** how much motion something has, and in which direction. A rolling bowling ball has more than a rolling marble at the same speed.
- **Past light cone:** everything in the past that is close enough to have affected a given place and moment. Like the earlier ripples on a pond that have had time to reach a floating leaf.
- **Public random number:** a number published on a schedule by an outside body (the design uses the one from the US standards institute, NIST; our tests so far use a stand-in) that nobody can predict or choose.
- **Quantum block:** a ledger page whose next step depends on a measurement made on a quantum computer.
- **Replay:** running a recorded history again from the start to check it. Like replaying a chess game move by move on a fresh board.
- **State fingerprint:** a short code computed from the whole world at one tick. Two worlds with the same fingerprint are the same world.
- **Viscosity:** a fluid's internal friction. Honey has more than water.
