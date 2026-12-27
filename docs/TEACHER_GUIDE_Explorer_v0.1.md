# Can a wrong move keep the right totals?

**Explorer teacher guide v0.1 · Grades 9–12 · 45 minutes · Quiz v0.2 plus recoil, walk plasma, walk waves, light cutoff, turning light and crossed fields questions**

Draw two arrows pointing in opposite directions. Slide one arrow an extra square without turning it. Ask the class, “If I only tell you how many arrows I have and which way they point, could you tell I moved one?” Save the vote. Students will try the move on a simulated gas and decide what evidence would settle the question.

## Before class

- Put one browser and a sheet of paper between each pair. Open [the explorer](../viewer/explorer.html) locally in a recent browser that supports BigInt. All fifteen lessons and the quiz run from this single HTML file. No account, server or internet connection is needed.
- Select **Gas, 40 x 40, density 1/4**. Use the seed `hello universe`, press **New genesis** and leave the simulation paused. The button should read **Play**. Check that **Latest block** shows height 0 and total mass 2400.
- One partner operates the controls. The other writes a prediction before each trial and records the evidence afterward. Swap jobs between activities. With one projector, collect individual predictions before a volunteer clicks.
- Label three columns on the board **Prediction**, **What we saw** and **What that tells us**. Students can describe arrow directions and read the numbers aloud. Color is never the only clue.

### Learning goals

By the end, students can sketch a collision that preserves mass and momentum, explain why a small region can give an exact answer, and use evidence to distinguish replaying a rule from sampling a few results. They can also apply a pass rule written before an experiment.

| Minutes | Work | Evidence to collect |
|---|---|---|
| 0–4 | Opening vote and vocabulary | A prediction about the extra move |
| 4–12 | 1. Turn a pair of particles | Two sketches and the valid state root |
| 12–21 | 2. Predict a single cell | Two comparisons of local and full calculations |
| 21–30 | 3. Test three forged blocks | A reason for each rejection |
| 30–39 | Six quiz questions and pair discussion, or one of lessons 8, 11, 12, 13, 14 and 15 below | A calculation and a verdict |
| 39–45 | Return to the vote and collect exit tickets | Two short individual answers |

## 0–4 minutes · Opening vote

Use the arrow demonstration above. A **cell** is one place. A **tick** is one step in time. A **block** records the result. In this gas, mass counts particles. Momentum adds their arrows, so opposite arrows cancel. A **state root** is a short fingerprint of the whole arrangement, including where the arrows are.

## 4–12 minutes · 1. Which way can the pair turn?

1. Open **3. Laws as contracts**. In **Collision lab**, choose **pair** and set **tie bit** to **0**. Sketch the incoming and outgoing arrows. Predict what will stay the same when you choose **1**.
2. Choose **1** and draw the second result. Ask, “Can both drawings be legal even though the arrows point in different directions?”
3. Press **Collide only**, then **Step** once. Have the recorder save the height, mass, momentum and first eight characters of the **state root** under **Latest block**. Save these for activity 3.

**Look for** two opposite arrows rotating 60° in one direction or the other. Both have mass 2 and momentum (0, 0). The tie-bit menu changes the illustration. The live grid calculates its own choice from the seed, tick and coordinates.

**Collide only** leaves the height at 0. **Step** finishes streaming to neighbors and produces a valid block 1. With the setup above, the whole grid has mass 2400, momentum (−35, −38) and a state root starting `e12372c2`. The pair’s zero momentum describes just those two particles.

## 12–21 minutes · 2. How much of the box matters?

1. Press **New genesis**, then **6. Light cones**. Leave the center cell (20, 20) selected. Ask, “Could a change three steps away affect this cell in two ticks?” Have students draw a center hexagon and the two rings around it.
2. Set **T** to **1**. Press **Compute picked cell at tick 0 + 1 from its cone only**. Record both bytes and both collision counts. A byte here encodes the directions occupied in a cell.
3. Change **T** to **2**. Predict how many starting cells are in reach, then press the compute button again. Stay at block 0 for the next activity.

| T | Starting cells in reach | Byte from cone / box | Collision calculations in cone / box |
|---|---|---|---|
| 1 | 7 | 36 / 36 | 7 / 1,600 |
| 2 | 19 | 4 / 4 | 26 / 3,200 |

**Ask** why 19 becomes 26. The starting layer needs 1 + 6 + 12 cells. The next layer needs 7. That makes 26 collisions. The final cell brings the display to 27 cell-ticks, but collecting its result needs no further collision.

**Look for** the word **Identical** twice. A signal moves at most one neighbor per tick, so all possible causes fit inside the cone. A change three steps away cannot arrive in two ticks. The counts measure work. A stopwatch would be needed to compare time. If the bytes differ from this table, check the seed, height and center cell.

## 21–30 minutes · 3. Which check catches the extra move?

1. Open **5. Cheat and get caught**. Answer its prediction before trying the buttons. Ask partners to say which number, if any, they expect to change.
2. Try each button once without stepping between attempts. Read the reason below **Latest block**. Each attempt proposes block 1 from the same starting point. Rejected candidates stay out of the history.

| Button | Expected observation | Reason the validator reports |
|---|---|---|
| **Create a particle** | Mass rises to 2401. | Mass changed. |
| **Turn a particle 60 degrees** | Mass stays 2400. Momentum becomes (−36, −37). | Momentum plus obstacle impulse changed. |
| **Move a particle one cell** | Mass and momentum match the valid block. The submitted root starts `8dc84877`. | The state root differs from the replay. |

3. For the last attempt, compare **expected** and **submitted** under **Picked cell**. Press **Step**. The valid root should start `e12372c2` again. Ask, “If you were allowed to see only the totals, which wrong move would you accept?”

**Teaching point.** The extra move leaves the same arrow pointing the same way at a different address. The validator starts from the previous block, reruns the rule and compares fingerprints. A fingerprint supplied by the worker alone cannot tell us whether the move was legal.

## 30–39 minutes · Quiz and discussion

Open **16. Quiz**. Use the **Question** menu to visit **2, 9, 27, 7, 30, 25** in that order. Allow a minute per question and three minutes to discuss the audit and the hardware result. Pause before question 25 for the rule below. Each student writes a letter before the pair clicks. Ask each pair to explain one choice using an observation. Only answered questions count. Answers lock on the first click. **Start again** clears the quiz.

- **Q27.** Imagine a separate job with one wrong cell among 40,000. Why would checking 64 different cells at random usually miss it? Each cell has the same chance of selection. The chance is 64 ÷ 40,000 = 0.0016 = **0.16%**. In activity 3 the browser replayed the full block. Moving a particle changed two cells, its origin and destination.
- **Q30 and Q25.** Before opening question 25, give the class the rule for a real test of charges on a line. All 17 checks must pass. Now open the question. IBM Kingston passed 16. At tick 4 the particle density error was 0.0401 against 0.0371 allowed. Ask, “What should the headline say? What do we still want to know?” Keep both the **FAIL** and the 16 successes. The result alone cannot identify the cause.

If time is short, prioritize 7, 27 and 25. For later work, ask students to explain why a simulated failure cannot settle what happened on a device (26), when a checker chooses the work to inspect (28) and what made a new prediction blind (29).

**Recoil follow-up.** In **10. Recoil**, ask each pair to predict where the body will go before revealing the first turn. Compare that tick with **Freeze the body**. Which account receives the kick in each case? Return to **16. Quiz** for questions 31–33.

## Lesson 8 · Light and plasma · 9-minute option

Use this activity in the 30–39 minute slot in place of the quiz discussion, or save it for another day. It keeps the 45-minute plan intact. Students will measure the speed of a broad flash in empty space and test whether changing a source’s frequency changes how far its signal travels in plasma.

**0–3 minutes · Call the landing spot.** Choose **8. Light & plasma** or **Open light lab**. The gas pauses. Start in **1. Pulse** at tick 0. A tick is one step in time. Each square is one cell. Both graphs show the electric field along a row, with the launch point marked 0. The height above or below the middle line tells us the size and direction of that field.

Have both partners mark their prediction for tick 64 before pressing **+32 ticks** twice. The dashed line moves at the predicted speed. The dot sits on the measured peak. Press **Finish** for tick 128. Use **Replay** to watch continuously or **Reset** and **1 tick** for a single step.

| Tick | Measured vacuum peak, cells from launch | Average speed |
|---|---|---|
| 64 | 32 | 32 ÷ 64 = ½ cell per tick |
| 128 | 64 | 64 ÷ 128 = ½ cell per tick |

This is the speed of a broad peak in this vacuum model. A sharp ripple can behave differently: on a grid, tight zig-zags travel a little slower than wide, smooth waves. In the second graph, electrons can move. (A plasma is a gas whose electrons are loose and free to wiggle when a light wave passes.) The same flash changes shape and spreads. Avoid assigning it the vacuum speed. The hexagons in lesson 6 track possible causes in a gas. Here we follow a measured wave on a separate square grid.

**3–7 minutes · Change one thing.** Switch roles. Choose **2. Two sources** and **Start sources**. Each graph now has its own copy of the same plasma. The biggest push (the peak strength, or amplitude, of the source's electric field) and the detector distance stay fixed. The lower source completes two cycles while the upper one completes one. Watch where the wave shrinks. Pause to inspect a single tick, then resume or choose **Finish**.

| Time per wave | Height of that beat at cell 24 compared with cell 0 | What the class should see |
|---|---|---|
| 32 ticks | 1.40% | Strong near the source, weak at the detector |
| 16 ticks | 100.01% | A repeating wave that reaches the detector at about full height |

The line is a snapshot. At tick 320 the shading shows the size of the source’s beat measured over ticks 128–319. A strong wave crosses zero twice per cycle, so one snapshot can fool us. These percentages compare field amplitudes. Wave energy grows with the amplitude squared, so half the height is only a quarter of the energy. Avoid reading them as energy fractions. A short measurement can read just over 100% even with essentially equal heights. Small ripples from starting the source can remain.

**7–9 minutes · Explain the result.** Ask the on-screen question before opening **Show answer**. Accept the 16-tick source, with the explanation that the faster beat is above this plasma’s cutoff and the slower one is below it. Listen for the difference between beating faster and pushing harder. Both sources use the same peak push. The slow source can still disturb the field nearby.

**Optional replay check.** At a fixed tick, expand **Check the two state roots**. Record the first eight characters of each, reset and repeat the same steps. Compare each run with itself. The two different media have different states. Switching back to lesson 1 returns to the paused gas. See the [lesson 8 measurements](../runs/2026-12-25_explorer_lesson8.md) for the full checks.

## Lesson 11 · Walk plasma · 9-minute option

Use the 30–39 minute slot. Draw two arrows between **field** and **walk**. Label the arrow from field to walk **phase** and the return arrow **current**. Ask, “If the field stays steady, can we tell which arrow I erased?”

**0–3 minutes · Find the delay.** Choose **11. Walk plasma** or **Open walk plasma lab**. Record a prediction, then reveal the curves. Select **Both on** and density 1/64. Every site starts with the same field. Follow how it changes in time at one site. A field reading of 1 means the starting value. A positive mean velocity means more weight arrives heading east than west.

Use the tick slider to compare ticks 27 and 28. The field crosses zero while falling between those ticks. **First crossing** returns to tick 28. Ask partners to read the velocity there. It is near its positive peak, roughly a quarter of a cycle after the field started high. Positive current drives the field down through zero. The two curves use different vertical scales, so compare **when** they turn.

**3–6 minutes · Hide the switch.** One partner secretly selects **Feedback off** or **Phase transport off** and sketches the two curves without labeling the setting. The other uses the sketch to identify the missing arrow. Swap roles and repeat.

| Setting | Field | Mean velocity | What broke the cycle? |
|---|---|---|---|
| Feedback off | Stays at 1 | Changes | The field still turns the walk’s phase. The current cannot change the field. |
| Phase transport off | Stays at 1 | Stays at zero | The field cannot turn the phase. East and west stay balanced. |

Ask what would happen if the class saw only the field. Both controls give the same flat line. The velocity trace distinguishes them.

**6–9 minutes · Predict a period.** Restore **Both on**. Measure one cycle from a downward zero crossing to the next downward crossing. Ask for a prediction at four times the density before moving the slider. Repeat at nine times the starting density. Compare the average gaps in the graph with the longer XB-3 run.

| Mobile charge per site | Graph, 256 ticks | XB-3, 1,024 ticks | Check using XB-3 |
|---|---|---|---|
| 1/64 | 113.4 ticks | 113.3 ticks | Start here |
| 4/64 | 56.5 ticks | 56.5 ticks | Twice 56.5 gives 113.0 |
| 9/64 | 37.5 ticks | 37.5 ticks | Three times 37.5 gives 112.5 |

The factors 2 and 3 are the square roots of 4 and 9. The period roughly follows 1/√n at these three densities. Ask students to explain why three cases cannot prove an exact rule at every density. **New prediction** resets the lab for a new pair. For follow-up, use **Try question 34** to reach questions 34–36.

**Discuss two missed predictions.** At 1/64 the graph covers just two complete gaps between downward crossings. Their mean is about 113.355 ticks. Eight gaps in the longer run average about 113.342. The estimates fall on opposite sides of the 113.35 rounding boundary. At 9/64, check tick 9. The field has just crossed zero. Velocity is positive, but only about 73% of its largest magnitude through tick 64. That misses the planned 80% threshold. Look at ticks 7–11 together to see how much the velocity varies near this crossing.

See the [XB-3 measurements](../runs/2026-12-26_walk_plasma3.md) for the 1,024-tick averages and [RationalPhaseWalk v0.1](contracts/CONTRACT_RationalPhaseWalk_v0.1.md) for the field and current rules. This is a uniform 4 by 4 model. The class is timing a local oscillation, with no traveling front to track.

## Lesson 12 · Walk waves · 9-minute option

Use the 30–39 minute slot. Ask, “If we fit more waves around the same ring, will they always beat faster?” Keep the class vote visible until the end. The **wave number m** counts repeats in space. The **period** counts ticks for one cycle in time.

**0–3 minutes · Make a prediction.** Choose **12. Walk waves**. Start at m = 1. Ask each partner to sketch one ripple and predict whether it will take **Longer** or **Shorter** to repeat than a field that starts flat. Choose an answer, then **Reveal the wave**. Have partners subtract the two periods. Ask why a difference of 0.30 tick would be hard to see just by pressing **Play**.

**3–6 minutes · Follow the charge.** Pause and compare ticks 0 and 2. Read the graph from left to right as 32 positions around a ring. Site 31 wraps back to 0. Each position represents a diagonal of identical cells on the square grid. **Field** measures the push along the link from that site to its eastern neighbor. **Walk density** shows the change in mobile charge at the site. Zero on the density graph means the site still holds its starting share of 9/64.

Find one site with extra charge and one with less at tick 2. Use **New prediction** and try m = 0. This time compare the flat start with one ripple. Play the run. The field changes together everywhere while the density stays level. Have students pass one pencil each around a circle, then reverse direction. After each exchange everyone still holds one pencil. A flow can change even when the amount at each site stays fixed.

**6–9 minutes · Test the vote.** Split the class between m = 2 and m = 3. Predict each period relative to m = 0. Combine the four results on the board, then open **Compare all four periods**. Ask for the pair of readings that disproves “more waves always beat faster.”

| Waves around the ring | Period in ticks | Compared with the flat start |
|---|---:|---|
| 0 | 37.50 | Flat start |
| 1 | 37.80 | 0.30 tick longer |
| 2 | 35.93 | 1.57 ticks shorter |
| 3 | 28.96 | 8.54 ticks shorter |

Use m = 0 and 1 as the counterexample. All four trials share the same mean density. To time a cycle, the experiment tracks how strongly the field matches its starting shape, smooths out rapid wiggles and averages the gaps between peaks. At m = 3 a steady part of the field can hide the beat if students count only crossings of zero. The 136 ticks yield only two or three complete measured gaps in each run.

Finish with **Try question 37** and use questions 37–39 for follow-up. Ask what would have to move to measure travel speed. A standing pattern can pulse in place. To measure the speed of a disturbance, follow a moving pulse as in lesson 8. See [XB-4 measurements](../runs/2026-12-26_walk_plasma4.md) and [RationalPhaseWalk v0.2](contracts/CONTRACT_RationalPhaseWalk_v0.2.md).

## Lesson 13 · Why some light cannot get in · 9-minute option

Use the 30–39 minute slot. Ask, “If the field wiggles far from the source, does that prove a crest traveled there?” Save the vote. Choose **13. Light cutoff**. Each stripe represents a diagonal of cells. The 24 stripes form a ring, so stripe 23 leads back to stripe 0.

**0–3 minutes · Count cycles.** Start at density 4/64. Give students the plasma’s own period, about 56.5 ticks. This sets the cutoff frequency for the long waves in this model. Ask how many cycles an 80-tick source can finish in that time. Now ask about an 18-tick source. A shorter period means a faster beat. For each source, predict whether the wave fades with distance or its crests travel along the ring. Record the predictions before revealing the results.

**3–6 minutes · Measure the fade.** Compare the 80-tick runs at both densities. First look at the raw field. Switching on the source starts other oscillations that persist around this ring. Now follow just the source’s beat. The model uses ticks 1–128 to separate that beat from the others. Its curve at tick 0 extends the fit backward. The raw field starts at zero.

Ask partners to compare the **amplitude**, the size of that beat over a cycle, at stripes 6 and 12. One snapshot can catch a strong wave crossing zero. Divide the amplitude at 12 by the amplitude at 6. Have students explain why the smaller fraction means a larger drop.

| Density | Plasma period | Amplitude left at stripe 12 relative to stripe 6 | Drop |
|---|---:|---:|---:|
| 4/64 | 56.5 ticks | About 82% | About 18% |
| 9/64 | 37.5 ticks | About 54% | About 46% |

The slow beat fades more in the denser plasma. Both measurements leave a field at stripe 12. These percentages describe field amplitude. The experiment did not measure how much energy crossed the ring.

**6–9 minutes · Follow a crest.** Switch to 18 ticks per cycle. At each density, step through a few ticks and watch the fitted beat between stripes 10 and 18. Ask which stripe sees a particular crest first. The crest moves toward higher stripe numbers. The fast drive uses two sources timed a quarter cycle apart to favor that direction. The slow drive uses one, so the trials also differ in how the wave starts.

Revisit the vote. Which observation settles the direction of travel? Listen for a sequence of crests across stripes. To measure the arrival of a new signal, launch and time a distinct pulse. Use **16. Quiz**, questions 40–42, for follow-up. See the [XB-5 measurements](../runs/2026-12-26_walk_light5.md) and [RationalPhaseWalk v0.3](contracts/CONTRACT_RationalPhaseWalk_v0.3.md).

## Lesson 14 · Turning light · 9-minute option

Use the 30–39 minute slot. Draw two arrows from the same spot. Go two squares right and one up for NE, then two right and one down for SE. Ask, “If we mirror a wave without changing the spacing between its crests, will it keep the same beat?” Save a vote for each setting.

**0–3 minutes · Turn the wave.** Open **14. Turning light**. Switch between **NE** and **SE**. The arrows show how two standing patterns face on the same 8 × 16 grid. The spacing stays fixed. In **Vacuum · feedback off**, choose **NE faster**, **Same rhythm** or **SE faster** before pressing **Show results**. Press **Play** and watch the two hands. A full turn means one cycle. Pause and switch directions at the same tick.

**3–6 minutes · Test the connections.** Swap roles. Predict and reveal **Vacuum · phase off**, then **Walk plasma**. At tick 64 ask which clock has gained on the other. Record both rates. Radians per tick measure how far a hand turns in one step. A larger number means a faster beat.

| Setting | NE, radians per tick | SE, radians per tick | What happens to the current? |
|---|---:|---:|---|
| Vacuum · feedback off | 0.432915316 | 0.432915316 | The walk can carry current, but it cannot change the field. |
| Vacuum · phase off | 0.432915316 | 0.432915316 | The walk produces no current here. |
| Walk plasma | 0.461620023 | 0.471044695 | The field changes the walk and the current changes the field in return. |

Ask, “Can the field readings tell us which connection was cut?” Both controls give a tie. With the connections restored at density 4/64, SE gains on NE. The walk pairs east with north and west with south. Mirroring the pattern changes how it lines up with those pairs.

**6–9 minutes · Check the size of the lead.** Give the class the reported gap of 0.009424671 radians per tick. Divide it by the NE rate in plasma and multiply by 100. The SE beat is about **2.04% faster**. A calculator using the printed rates gives a gap ending in 672. The experiment subtracted the fits before rounding, which explains that last digit.

Compare the clocks with the field traces. The hands show a single rhythm fitted over ticks 0–64. The field can contain several rhythms, so its height at one tick cannot decide which beat is faster. Ask how to test a claim about pulse speed. Listen for a proposal to follow matched pulses over time in both directions. These standing waves test two angles, and the separate packet trial followed one other direction. Use **Try question 43** for questions 43–45 in **16. Quiz**. See the [XB-6 measurements and controls](../runs/2026-12-26_walk_light6.md).

## Optional nine-minute activity · Crossed fields

Open **15. Crossed fields**. One tick is one step of this model. The dot
tracks average movement across a wrapping grid. It can draw a loop while
the centre of that loop moves. Have one student watch the dot and the
other track the gold squares.

1. **Two minutes.** Start at E = +1, B = +16. Ask each student to predict
   north, almost no drift or south. Reveal the track and press Play.
   Which way does the dot move over just a few ticks? Which way do the
   squares move over the whole run?
2. **Three minutes.** Press **Flip E** and compare the drift and the sense
   of rotation. Restore E, then press **Flip B**. Both changes reverse
   the drift from south to north. Only the second comparison reverses
   the rotation. The negative B run also uses the opposite starting swirl.
   Set B to zero. The point start is a different experiment.
3. **Two minutes.** Return to B = +16 and set E to +2. Compare a forecast
   of 0.125 cells south per tick with about 0.121 measured. The final
   dot alone would suggest about 0.138. Use the chart to explain why.
   A loop can finish above or below its centre.
4. **Two minutes.** Open **Try question 46** and discuss 46–48. Ask which
   settings were in the original [XB-8 study](../runs/2026-12-27_walk_crossed8.md).
   An exploration uses the same rule for another pair of settings.
   **Rebuild this track** reruns the rule locally. Agreement checks the
   calculation. It cannot tell us how every starting shape will move.

## 39–45 minutes · Exit ticket

Repeat the opening vote. Give each student the last four minutes to answer independently.

1. “A proposed block has the right mass and momentum. Give a wrong move that could slip through and explain how to detect it.”
2. “You need the exact value at one place in two ticks. Would you check 19 cells in its cone or 19 cells at random? Explain.”

**Score out of four.** Award one point each for a same-direction extra move, replay and comparison of the resulting state or root, choosing the cone, and explaining the one-step-per-tick limit. If students choose random cells, ask them to point to a neighbor the sample might leave out.

## Five common misconceptions to listen for

| If a student says… | Follow up with… |
|---|---|
| “Changing the tie bit adds a particle.” | “Count the arrows in each sketch. Which property changed?” |
| “Equal totals mean the block is valid.” | “Which roots did you record for the honest and moved versions of block 1?” |
| “A cone is just a good guess.” | “Show me a path from three steps away that gets here in two ticks.” |
| “Checking 64 cells will catch nearly anything.” | “What fraction of the 40,000 possible locations did we actually check?” |
| “Registered means it passed.” | “When was the rule written, and what happened at tick 4?” |

## Teacher answer key · All 48 questions

| Q | Key | Reason to accept |
|---|---|---|
| 1 | B | Six directions reduce directional bias. Some grid effects remain. |
| 2 | D | Collide locally, then stream one step. |
| 3 | B | The predicted growth rate failed. Viscosity leveled near 0.704. |
| 4 | B | The box-size effect stayed smaller than predicted with measured inputs. |
| 5 | C | Integer bookkeeping avoids differences from floating-point rounding. |
| 6 | C | A cell keeps its address while rules change its balance. |
| 7 | D | An extra move can preserve both totals. Replay exposes the wrong location. |
| 8 | A | Computing a full state root raised the original time per tick from 4.56 to 95.7 ms. |
| 9 | D | The cone includes all possible causes of the target state. |
| 10 | D | At the allowed speed, earlier cones fit inside the last one for a fixed view. |
| 11 | C | Saving two outer rings per layer avoided repeating work in the tests. |
| 12 | C | The tested CPU crossover occurred at about 0.4–0.8 times box width in ticks. |
| 13 | A | Committing first prevents tailoring the result to known audit cells. |
| 14 | B | An honest full redo can expose a lone error outside the random sample. |
| 15 | D | The empty guess gained 349 credits over honest work per region and tick. 70% of wrong regions became final. |
| 16 | A | One computer and simulated credits. Rotating identities defeated the fee hold. |
| 17 | B | Both devices passed five position tests. Phase needed a separate test. |
| 18 | A | Fez passed. Kingston’s tick-2 upper bound exceeded the limit. |
| 19 | B | Public draws choose the state. Picking a schedule late can bias the draw used. |
| 20 | C | Kingston passed 16 of 17 checks. The tick-4 density check failed. |
| 21 | D | A working model cannot establish the underlying mechanism of nature. |
| 22 | A | A fixed grid has preferred directions and a rest frame. |
| 23 | C | Divide the observable volume by the volume of a tiny cube to get roughly 10^185. |
| 24 | A | The review found no matching combination. Who tried it first remains open. |
| 25 | A | The rule required all 17 checks, so one miss gives FAIL. |
| 26 | D | A simulated miss can show what is possible under that noise model. Its cause on the device remains unknown. |
| 27 | B | 64 distinct uniform checks cover 0.16% of 40,000 cells. |
| 28 | D | Ringers are extra hidden targets. Here actual cells are sampled after commitment. |
| 29 | A | At density 3/8, four-particle memory at 16 ticks and three-particle memory at 64 met the margins. Pairs alone missed at 64. |
| 30 | C | The team records predictions and scoring rules before collecting the data. |
| 31 | B | The packet loses 256 units of x momentum. The free tag gains 256. |
| 32 | D | In the frozen run, the support account records the opposite kick. |
| 33 | C | The tag pays for kinetic energy from its finite internal supply. |
| 34 | C | At 1/64 the mean velocity is near a positive peak when the field first crosses zero. |
| 35 | A | With feedback off, velocity changes despite the steady field. Phase transport off leaves velocity at zero. |
| 36 | B | Four and nine times the density give roughly half and a third of the starting period in these runs. |
| 37 | D | Equal inflow and outflow keep the amount of charge fixed even as the current changes. |
| 38 | B | The period rises from 37.50 to 37.80 ticks, then falls to 35.93 and 28.96 ticks. |
| 39 | A | The pattern repeats in place. A moving pulse would be needed to measure pulse speed. |
| 40 | C | The 18-tick source finishes several cycles in 56.5 ticks. The 80-tick source completes less than one. |
| 41 | A | About 54% remains in the denser plasma, compared with 82% in the less dense plasma. |
| 42 | D | Following a crest shows which way the pattern moves along the tested diagonal. |
| 43 | B | The SE clock turns through a larger angle per tick, so it gains on NE. |
| 44 | D | Both disconnected controls give a tie on the same grid. Only the connected pair shows a split. |
| 45 | C | Comparing pulse speeds calls for tracking matched pulses along both directions. |
| 46 | A | Reversing E reverses the drift while the loops keep turning the same way. |
| 47 | C | Averaging nearby positions reduces the effect of ending partway through a loop. |
| 48 | B | The zero B result is specific to a symmetric point start. |

**For preparation** · [White paper v1.0.23](WHITEPAPER.md), especially §§3–7 and 9, and [Roadmap v1.9.9](ROADMAP.md). The [Kingston report](../runs/2026-12-23_schwinger_v1_ibm_kingston.md), [draft noise control](../runs/2026-12-24_schwinger_noise_REGISTRATION_DRAFT.md) and [blind density test](../runs/2026-12-23_three_eighths_RESULT.md) give the experimental details. Lessons 1–7 use the gas model. Lesson 8 uses the integer light model. Lessons 9 and 10 couple walkers to a field. See [CoupledBlock v0.4](contracts/CONTRACT_CoupledBlock_v0.4.md) for the recoil rules. The quiz also asks about experiments conducted separately.
