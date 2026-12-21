**Brief ED complete.** Both patches apply cleanly to commit `42dc2aaf09a420703f151b3ffed6d790cb313003`. All six documentation tests pass.

Two points for Claude’s review:

- The later-time pair registration is listed as upcoming because its linked registration document explicitly says “Unfrozen.”
- The January 8 timing design implies 50 paired runs. It specifies no distinct seed count, so the patch makes that limitation explicit without introducing a new rule.

The supplier percentages use one-decimal rounding, with ties rounded up. The underlying measurements remain unchanged.

## 1. White paper v1.0.19

FILE: docs/WHITEPAPER.md
```diff
diff --git a/docs/WHITEPAPER.md b/docs/WHITEPAPER.md
index 45e0fc3..9dd0381 100644
--- a/docs/WHITEPAPER.md
+++ b/docs/WHITEPAPER.md
@@ -4,7 +4,7 @@ An educational physics simulator in which space is represented by accounts, matt
 
 Code, experiments and interactive explorer: [https://github.com/ChapmIndustries/simulation-theory](https://github.com/ChapmIndustries/simulation-theory)
 
-**White paper v1.0.18** · 2026-12-21 · Revision of v1.0: one registered result (pair memory and viscosity) and the reviewers' fixes to it. See Appendix D for changes and credits.
+**White paper v1.0.19** · 2026-12-21 · Revision of v1.0: one registered result (pair memory and viscosity) and the reviewers' fixes to it. See Appendix D for changes and credits.
 
 > **The idea in one minute**
 >
@@ -236,6 +236,8 @@ A physical law is a rule that determines which transitions are permitted.
 
 ![In one tick a head-on pair turns by 60 degrees and then moves into opposite neighbouring cells.](figures/fhp_tick.svg)
 
+**Step 1 (collide).** The two particles meet head-on in one cell and turn 60° while still facing opposite directions. **Step 2 (stream).** Each moves one cell in its new direction, so they end up in opposite neighbours.
+
 This is an analogy, not a claim that ordinary financial blockchains obey the same physical laws.
 
 ### 2.5 What the ledger does not do
@@ -358,6 +360,8 @@ A cone renderer can calculate those earlier events rather than the entire univer
 
 ![Box mode updates every cell while cone mode narrows the work by one cell on each side per tick toward the observer.](figures/box_vs_cone.svg)
 
+Trace the cone backwards in time from the observer. At each earlier tick, the cone widens by one cell on each side to include every possible source of influence. Box mode updates the whole grid at every tick.
+
 The initial state is defined reproducibly from the seed.
 
 Each step uses the previous step's output. Recording fingerprints of intermediate layers lets an auditor check a step against those inputs without replaying the whole cone from the beginning (Appendix C).
@@ -392,24 +396,12 @@ It then investigates more complicated physical models.
 
 > **Quick glossary**
 >
-> - **CI** means continuous integration, which runs tests on each change.
-> - **Floating point** stores numbers with limited precision, so some values need rounding.
-> - **Bit for bit** means every binary digit matches.
-> - **Hash** means a fingerprint of data made here with a cryptographic function such as BLAKE2b.
-> - **Merkle tree** means a tree of paired fingerprints that lets you check one part against the whole.
 > - **HPP and FHP** are the square-grid model of Hardy, Pomeau and de Pazzis and the hexagonal model of Frisch, Hasslacher and Pomeau, respectively.
 > - **Viscosity** measures how strongly neighboring layers of fluid resist sliding past each other.
 > - **Stress memory** measures how closely later stresses in the fluid track earlier ones.
 > - **Staggered momentum** is a grid effect found by counting momentum with alternating signs across rows.
-> - **Galilean invariance** means the laws of motion look the same to observers moving at constant velocity relative to each other.
-> - **Reynolds number** compares the effects of inertia and viscosity in a flow.
 > - **Schwinger model** describes charged particles interacting with an electric field along a line.
 > - **Public randomness** comes from a **beacon**, a service that publishes random values for everyone to use. A **pulse** is one such release. A **schedule** specifies the starting pulse and spacing that assign a pulse to each quantum step.
-> - **Tie bit** means the binary digit that chooses between two allowed collision outcomes.
-> - **Vectorised CPU code** applies an operation to batches of values on the computer's main processor.
-> - **Autocorrelation** measures how a quantity tracks itself over time. **Cross-correlation** measures how two different quantities track each other, possibly with a time delay.
-> - **Synthetic credits** are make-believe money used to compare costs in the economic simulator.
-> - **QPU** means quantum processing unit, the device that runs a quantum circuit.
 
 ### 4.1 Level 1: lattice-gas tokens
 
@@ -600,15 +592,15 @@ In software tests, a supplier could steer the result by choosing which attempts
 
 A **state** is one possible arrangement of the particles and field. A **retry** lets the supplier discard an unwanted result and try again.
 
-We tested five successive designs in software. Each range shows how often the supplier got its preferred state, first with a single attempt or choice and then with the extra chances shown. For example, 0.2225 means 22.25% of trials. [Appendix C](#attack-measurements-and-design-changes) gives the trials and limits.
+We tested five successive designs in software. The percentages show how often the supplier got its preferred state with a single attempt or choice and then with the extra chances shown. We round to the nearest tenth of a percentage point, rounding ties up. [Appendix C](#attack-measurements-and-design-changes) gives the underlying measurements and limits.
 
 | Design | Tested weakness | Reported result |
 |---|---|---|
 | Choice of measurements | A supplier could construct acceptable measurements that selected any of six states. | All six states selectable |
-| Retries | The supplier could discard a loss and start again. | Ten retries raised the target share from 0.2225 to 0.9385. |
-| Dated commitments | A submission could falsely appear to have been registered earlier. | Sixteen candidates: 0.250 to 0.9925 |
-| Witness receipts | Several genuine receipts could be obtained, with only the favorable one published. | Sixteen submissions: 0.205 to 0.970 |
-| Public schedule | A schedule could be selected after the relevant public randomness became known. | Sixteen schedules: 0.2230 to 0.9820 |
+| Retries | The supplier could discard a loss and start again. | Ten retries raised the target share from 22.3% to 93.9%. |
+| Dated commitments | A submission could falsely appear to have been registered earlier. | Sixteen candidates raised the share from 25.0% to 99.3%. |
+| Witness receipts | Several genuine receipts could be obtained, with only the favorable one published. | Sixteen submissions raised the share from 20.5% to 97.0%. |
+| Public schedule | A schedule could be selected after the relevant public randomness became known. | Sixteen schedules raised the share from 22.3% to 98.2%. |
 
 These tests used simulated measurements. We have yet to test a live chain backed by quantum hardware.
 
@@ -941,6 +933,16 @@ Appendix D records the project decisions and research priorities behind these qu
 - **Staggered momenta:** three extra totals conserved by this particular grid and collision rule, which alternate in sign from row to row. An artifact of the lattice.
 - **Two-point / four-point correlation:** how the values of a quantity at two (or four) places or times vary together.
 - **CI (continuous integration):** tests that run automatically on every change to the code.
+- **Floating point:** a way to store numbers with limited precision, so some values need rounding.
+- **Bit for bit:** every binary digit matches.
+- **Hash:** a fingerprint of data made here with a cryptographic function such as BLAKE2b.
+- **Merkle tree:** a tree of paired fingerprints that lets you check one part against the whole.
+- **Tie bit:** the binary digit that chooses between two allowed collision outcomes.
+- **Vectorised CPU code:** instructions that apply an operation to batches of values on the computer's main processor.
+- **Autocorrelation:** how closely a quantity tracks itself over time.
+- **Cross-correlation:** how closely two different quantities track each other, possibly with a time delay.
+- **Synthetic credits:** make-believe money used to compare costs in the economic simulator.
+- **QPU (quantum processing unit):** the device that runs a quantum circuit.
 - **Golden vectors:** stored inputs with their known correct outputs, used to check that every implementation agrees.
 - **Fixed-point numbers:** fractions stored as whole numbers with an agreed scale, so every machine rounds identically.
 - **Proof of authority:** a chain in which one trusted machine assembles the blocks. Our starting arrangement.
@@ -1762,6 +1764,8 @@ No hardware access is required to replay these software attack experiments.
 
 ## Appendix D: change lists
 
+**Changes since v1.0.18 (2026-12-21).** Added captions for collision, streaming and the observer's cone, shortened the quick glossary and rounded the supplier table to one decimal place in percent. ChatGPT, brief ED.
+
 **Changes since v1.0.17 (2026-12-21).** Grok's result review (recomputed CONFIRM from the raw records, result integrity 10) asked that the unregistered shortfall remark be marked as outside the registered rule; done. Gemini's fresh newcomer read asked for one consistent viscosity story: §4.1's lead-in and the §9.5 table no longer call the excess wholly unexplained, "running viscosity" is defined, the wavelength failure gives its numbers, and a truncated sentence in this appendix is finished. Added the long-lag pair calculation, the CD-v1 draft and the literature note (ChatGPT, briefs DB and DC). Claude.
 
 **Changes since v1.0.16 (2026-12-21).** The pair-memory viscosity prediction was registered (reviewed by Grok and Gemini), run once and confirmed; §4.1 now reports the result and the small remaining shortfall. Claude.
```

SHA-256 of resulting `docs/WHITEPAPER.md`

```text
af013cde91342d1e3483b943eb64e402d19b58853177f0f0b0a0bad07ac1f127
```

## 2. Roadmap v1.9.3

FILE: docs/ROADMAP.md
```diff
diff --git a/docs/ROADMAP.md b/docs/ROADMAP.md
index 7a318b9..aad642b 100644
--- a/docs/ROADMAP.md
+++ b/docs/ROADMAP.md
@@ -1,4 +1,4 @@
-# Roadmap v1.9.2 (2026-12-21)
+# Roadmap v1.9.3 (2026-12-21)
 
 ## Can you check a world without running all of it?
 
@@ -40,7 +40,7 @@ On a mostly empty (**sparse**) grid, updating just the affected branches of the
 
 Workers submit fingerprints before learning which cells face inspection. But a worker can copy two others and calculate only where they disagree. It can then earn credit for a full check while doing little independent work.
 
-**Settlement** tracks deposits, rewards and fines in play credits with no cash value. In the [local test](../runs/2026-12-13_pos_settle.md) a missed fingerprint deadline cost 3,200 credits, equal to one tick's serving fee. The worker paid that fine and kept the rest of the 20,000-credit bond.
+**Settlement** tracks deposits, rewards and fines in play credits with no cash value. In the [local test](../runs/2026-12-13_pos_settle.md) a missed fingerprint deadline cost 3,200 credits, equal to one tick's **serving fee** (what the worker pays the data source when the region is finalised). The worker paid that fine and kept the rest of the 20,000-credit bond.
 
 ### Phase 4. Can waves carry energy correctly?
 
@@ -64,10 +64,12 @@ Dates are targets. Some results arrived early. The **builder** produces the name
 
 A **pilot** is a small trial. **PASS** requires every listed condition. **FAIL** means a required check missed. **INCONCLUSIVE** means the evidence cannot decide the question. Missing evidence leaves work open. A **standard error** estimates the noise in a measurement.
 
-Rows that open with a bold result are finished; the rest are upcoming. Follow links for completed work. Bare report names identify planned files in [runs](../runs/). Use the [evidence record](ROADMAP_EVIDENCE.md) for exact values and the [scoring appendix](#appendix-exact-scoring-rules) for the original tests, [responses to misses](#if-a-check-misses) and [phase results](#exit-tests). The appendix opens with the original Q2 and Q4 pilots. Its December 22 response concerns Q2.
+Each section separates results from upcoming checks and sorts both by target date. Follow links for completed work. Bare report names identify planned files in [runs](../runs/). Use the [evidence record](ROADMAP_EVIDENCE.md) for exact values and the [scoring appendix](#appendix-exact-scoring-rules) for the original tests, [responses to misses](#if-a-check-misses) and [phase results](#exit-tests). The appendix opens with the original Q2 and Q4 pilots. Its December 22 response concerns Q2.
 
 ### Gas and lessons
 
+**Finished results**
+
 | Target | Builder | Independent reviewer | What to check |
 | --- | --- | --- | --- |
 | Dec 20 | ChatGPT | Grok | **Registered.** Both [pilot plans](ROADMAP_EVIDENCE.md#pilot-order) fixed inputs, controls, commands and scoring before measurement. A later plan would invalidate the claim. |
@@ -75,21 +77,33 @@ Rows that open with a bold result are finished; the rest are upcoming. Follow li
 | Dec 20 | Claude | Grok | **Q2 follow-up INCONCLUSIVE.** The revised [two-hour study](ROADMAP_EVIDENCE.md#q2-follow-up) found a difference of −0.74 standard errors. It needed more than 3 in either direction or a range entirely inside the narrow band for a negligible effect. Neither held. Stop here. |
 | Dec 21 | ChatGPT | Grok | **Draft review A.** Independently [recalculate the prediction](ROADMAP_EVIDENCE.md#pair-test), explain any discrepancies, catch every planted fault and pass the trial checks. Unresolved errors block registration. |
 | Dec 21 | ChatGPT | Gemini | **Draft review B.** Check the [wording and prior research](ROADMAP_EVIDENCE.md#pair-test). Require a single interpretation of the score, no choices after seeing data and clear limits on what earlier studies establish. Resolve objections before publication. |
-| Dec 21 | Claude | Grok | **Pair test CONFIRM.** Run once after both reviews and public registration: 19 minutes on 4 cores. Excess over Boltzmann 0.0205 at 16 ticks and 0.0338 at 64, predicted 0.0201 and 0.0327; both error ranges inside their bands ([result](../runs/2026-12-21_excess_viscosity.md)). |
-| Dec 24 | ChatGPT | Grok, Gemini | **Later-time pair test registered.** The [draft](../runs/2026-12-21_pair_closure_long_lag_REGISTRATION_DRAFT.md) predicts how much shear memory drops between ticks 65–96 and 161–256 in a 64 × 64 box (+0.000502, margin 0.000150). Freeze only when both reviewers return FREEZE (or FREEZE WITH EDITS, every edit made) and the seed domain is unused; then run once and publish whatever comes out. |
+| Dec 21 | Claude | Grok | **Pair test CONFIRM.** Run once after both reviews and public registration: 19 minutes on 4 cores. Excess over the **Boltzmann prediction** (the friction expected if incoming particles are independent) was 0.0205 at 16 ticks and 0.0338 at 64, predicted 0.0201 and 0.0327; both error ranges inside their bands ([result](../runs/2026-12-21_excess_viscosity.md)). |
 | Dec 22 | Claude | Grok | **Original Q2 INCONCLUSIVE.** [Counts, finite values, conservation and sums](#gas-memory) checked out. The largest of three differences between widths 128 and 64 reached +2.21 standard errors. A signal needed more than 3 in magnitude. |
 | Dec 23 | Claude | Grok | **Q4 PASS.** Do turns agree too often or too rarely? The [screen](#collision-choices) caught deliberate copies at +0.5 excess agreement and raised zero alarms in 64 fresh comparisons, as required. |
-| Dec 24 | Gemini | Claude | **Quiz built.** Check all [24 answers](../tests/test_explorer_quiz.py) in the [explorer](../viewer/explorer.html). Require coverage of every lesson, correct scores and explanations for every choice, and a cleared score on restart. |
+
+**Upcoming checks**
+
+| Target | Builder | Independent reviewer | What to check |
+| --- | --- | --- | --- |
+| Dec 24 | ChatGPT | Grok, Gemini | Register the later-time pair test. The [draft](../runs/2026-12-21_pair_closure_long_lag_REGISTRATION_DRAFT.md) predicts how much shear memory drops between ticks 65–96 and 161–256 in a 64 × 64 box (+0.000502, margin 0.000150). Freeze only when both reviewers return FREEZE (or FREEZE WITH EDITS, every edit made) and the seed domain is unused. Then run once and publish whatever comes out. |
+| Dec 24 | Gemini | Claude | Verify all [24 answers](../tests/test_explorer_quiz.py) in the [explorer](../viewer/explorer.html). Require coverage of all eight lessons before the quiz, correct scores and explanations for every choice, and a cleared score on restart. |
 
 ### Recording changes and checking independent work
 
 For speed, the typical time (median) must fall and the range of paired time differences must stay below zero. That means a reliable saving across repeats. For correctness, every state, change list and root must match, and hiding a change must break the root in both worlds.
 
+**Finished results**
+
 | Target | Builder | Independent reviewer | What to check |
 | --- | --- | --- | --- |
 | Dec 20 | ChatGPT | Grok | **Sparse positions. Correctness PASS, speed FAIL.** [All checks of the answers passed](ROADMAP_EVIDENCE.md#root-comparisons). The dense penalty stayed within 5%. The sparse run needed a reliable gain in the predicted range. It lost 11 of 12 pairs, about 3.6% slower by the reported measure. |
 | Dec 27 | ChatGPT | Grok | **Change marks. Correctness PASS, speed FAIL.** [All answers matched and both omissions were caught](#changed-cells). Marking cells took about 0.7% longer on the sparse grid. Keep scanning. |
-| Dec 29 | Chris | Claude | In `2026-12-29_rehearsal.md`, show two operators on Chris's PC retrieving the same completed, explicitly non-private IBM job with separate identities in one account, one read-only. Require [successful live and offline checks](#retrieval), identical measurement order and identical counts. |
+
+**Upcoming checks**
+
+| Target | Builder | Independent reviewer | What to check |
+| --- | --- | --- | --- |
+| Dec 29 | Chris | Claude | In `2026-12-29_rehearsal.md`, show two operators on Chris's PC retrieving the same completed, explicitly non-private IBM job with separate identities in one account, one read-only. Both [live retrieval and offline replay](#retrieval) must exit 0 and give identical standardised results, including measurement order and counts. |
 | Dec 30 | Chris | Claude | In `2026-12-30_replay.md`, start the same 256 × 256 world independently on the PC and in the cloud. All thousand successive roots must match. Stop at the first difference. |
 | Jan 2 | Claude | Gemini | In `2027-01-02_settlement.md`, one command must pass [five payment cases](#payments) and catch all 36 planted faults. Gemini, as reviewer, signs a confirmation that no credits disappeared or doubled. |
 | Jan 4 | Chris | Gemini | Recruit at least five newcomers. In `2027-01-04_visits.md`, check each ran the [demo](../README.md) unaided in under 15 minutes: opened it, made one arrival-time prediction and finished the 24-question quiz without help. Record times, first answers and hesitations. |
@@ -98,14 +112,22 @@ For speed, the typical time (median) must fall and the range of paired time diff
 
 Stack flat grids like pages to make a cube. Causes can now spread through layers too. Does checking one cell lose its advantage sooner?
 
+**Finished results**
+
+| Target | Result |
+| --- | --- |
+| — | No results yet for these targets. |
+
+**Upcoming checks**
+
 | Target | Builder | Independent reviewer | What to check |
 | --- | --- | --- | --- |
-| Jan 6 | Chris | Claude | In `2027-01-06_gpu.md`, require the [graphics card](ROADMAP_EVIDENCE.md#phase-2) and ordinary processor to agree on a thousand roots and every queried cell. Publish [every paired time](#timing), even without a crossover. |
-| Jan 8 | Grok | Claude | In `2027-01-08_cube.md`, publish the design and working code. Every local answer must match the whole cube. Require [five paired timings per delay](#timing) at widths 32 and 64. |
+| Jan 6 | Chris | Claude | In `2027-01-06_gpu.md`, find where local updates become slower than updating the whole grid on the [RTX 5070 graphics card](ROADMAP_EVIDENCE.md#phase-2). The card and ordinary processor must agree on a thousand roots and every queried cell. Publish [every paired time](#timing) and the first crossover interval or report no crossing in range. Either qualifies. |
+| Jan 8 | Grok | Claude | In `2027-01-08_cube.md`, publish the design and working code. Publish [five paired timings per delay](#timing) at widths 32 and 64 across five delays each. In all 50 paired runs, every local query must match the full cube from the same starting world. The plan sets no distinct seed count. |
 | Jan 10 | Claude | Grok | In `2027-01-10_review.md`, require a passed live rehearsal and a [checklist](#review) signed by Grok as reviewer. Reject edits and late plans, preserve safeguards across restarts, verify draw signatures and publication times, and retrieve the evidence independently. |
 | Jan 12 | Chris | Grok | In `2027-01-12_network.md`, publish both machine logs. Require every [network check below](#two-computers), including the predicted catch counts and cost. |
-| Jan 14 | Claude | Chris | In `2027-01-14_schedule.md`, require the Jan 10 pass, two independent time proofs for the same plan, both checked before the first draw and showing earlier publication, and at most 60 seconds of estimated device time. Discard a late plan. |
-| Jan 17 | Chris | Gemini | In `2027-01-17_attempt.md`, require advance approval, all prerequisites, a complete first sample, [independent reproduction and both accuracy checks](#one-hardware-block), a public attempt log and automated acceptance into the ledger. Never retry automatically. |
+| Jan 14 | Claude | Chris | In `2027-01-14_schedule.md`, require the Jan 10 pass, two independent time proofs for the same plan, both checked before the first [NIST Randomness Beacon 2.0](../src/simtheory/quantum/qblock_beacon.py) draw and showing earlier publication, and at most 60 seconds of estimated device time. Discard a late plan. |
+| Jan 17 | Chris | Gemini | In `2027-01-17_attempt.md`, document the Dec 29 retrieval pass, Jan 10 signed review pass, Jan 14 advance registration and Chris’s explicit approval before submission. Require a complete first sample, [independent reproduction and both accuracy checks](#one-hardware-block), a public attempt log and automated acceptance into the ledger. Never retry automatically. |
 
 ### Two computers
 
@@ -119,16 +141,20 @@ Each checked cell takes input from six neighbours. Checking 64 cells costs 384 t
 
 Document retrieval, review and advance registration. Chris must explicitly approve submission. The first attempt must return 4,096 measurements. An independent operator using separate credentials must obtain the original response. The reviewer must reproduce the bytes, all 16 counts and the ledger result under the [hardware rules](#hardware).
 
-Require at least 80% of measurements to preserve zero net charge. Among those, total distribution error and average particle-count error must each be at most 0.20. A missing draw means waiting with the saved results. This is separate from the [longer particle experiment](ROADMAP_EVIDENCE.md#phase-5).
+Require at least 80% of measurements to preserve **zero net charge** (positive and negative charges balance exactly). Among those, total distribution error and average particle-count error must each be at most 0.20. A missing draw means waiting with the saved results. This is separate from the [longer particle experiment](ROADMAP_EVIDENCE.md#phase-5).
 
 ## What failed, in one place
 
-- The box-size prediction missed. A [difference between collision-choice methods](../runs/2026-12-12_fhp_tie_source.md) disappeared on repetition. Fresh data left Q2 undecided.
-- Dense updates lost to rebuilding. Neither change-tracking method beat scanning on the sparse grid.
-- Copying two workers escaped detection. Five payment bugs forced withdrawal. Later tests still missed two planted faults. The replacement remains isolated.
-- We corrected rounding bias in the wave trial. Kingston missed the interference limit at tick 2 for reasons still unknown.
-- In simulation, a dishonest quantum-hardware supplier could force outcomes, retry until it liked a result, backdate a promise or pick a favourable randomness schedule; each attack was measured and blocked. An early automated search underestimated how much bias a supplier could add, by a factor of ten. A supplier could still hide bad runs and publish only good ones.
-- Two reviews found blocking faults. Edited counts now fail, but matching downloads cannot exclude wholesale replacement or hidden jobs. Hardware clearance remains open.
+- **Gas memory.** We asked how long a push leaves a trace in the gas. The box-size prediction missed. A [difference between collision-choice methods](../runs/2026-12-12_fhp_tie_source.md) disappeared on repetition. Fresh data left Q2 undecided.
+- **Recording changes.** To save time, we tried updating only the parts of the fingerprint tree that changed. Rebuilding was faster on a dense grid. Neither method for finding changes beat scanning on the sparse grid.
+- **Paying for independent work.** A worker copied two others and escaped detection. Five payment bugs forced us to withdraw the code. Later tests still missed two planted faults. The replacement remains isolated.
+- **Wave motion.** We corrected a rounding bias in the wave trial. In a separate test of how paths reinforce or cancel each other, the Kingston quantum computer missed the interference limit at tick 2 for reasons still unknown.
+- **Choosing outcomes.** In simulation, a dishonest supplier could steer the next state by forcing outcomes, retrying until it liked a result, backdating a promise or picking a favourable randomness schedule. We measured and blocked each attack. An early automated search underestimated the possible bias by a factor of ten. A supplier could still hide bad runs and publish only good ones.
+- **Checking hardware evidence.** Two reviews found faults that blocked approval. Checks now reject edited counts. Even if two operators download identical records, they cannot tell whether someone replaced the entire record or hid other jobs. Hardware clearance remains open.
+
+## Changes since v1.9.2
+
+Separated results from upcoming checks, clarified how to score the planned work and explained the failed tests in context. ChatGPT, brief ED.
 
 ## Changes since v1.9
 
```

SHA-256 of resulting `docs/ROADMAP.md`

```text
f62595a7aa11e6b4793c65e3358517e9dd89dfa682cb6834fced2681c2ce5fb2
```

## 3. Verification

I applied the generated patches to a separate clean Git worktree at the specified commit and confirmed that regenerating the diff produced identical bytes.

| Check | Result |
|---|---|
| `git diff --check` | PASS |
| `git apply --check` | PASS |
| Clean-worktree patch application | PASS |
| Regenerated diff byte comparison | PASS |
| Documentation consistency tests | 6 passed |

**Command executed**

```bash
PYTHONPATH=src PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 python -m pytest -q tests/test_docs_match.py
```

**Actual output**

```text
......                                                                   [100%]
6 passed in 0.31s
```

**Actual resulting-file checksum output**

```text
af013cde91342d1e3483b943eb64e402d19b58853177f0f0b0a0bad07ac1f127  docs/WHITEPAPER.md
f62595a7aa11e6b4793c65e3358517e9dd89dfa682cb6834fced2681c2ce5fb2  docs/ROADMAP.md
```

No repository commits or remote changes were made. Both patches are ready for Claude’s integration and independent review.
