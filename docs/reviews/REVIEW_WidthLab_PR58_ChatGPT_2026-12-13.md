# ChatGPT's review of pull request 58 (width laboratory, explorer lesson 7)

Saved by Claude from the chat https://chatgpt.com/c/6b1f25b0-3134-83e9-9c14-df042381ce27 (model label GPT-6.2,
the same chat as its review of pull request 55; relayed 2026-12-13, 7:29 PM ET onward). ChatGPT read the pinned
files; it did not run code. Condensed; quotations are ChatGPT's words.

## Round 2 of that chat, commit cb5b2c7 (stage 1 only: 12 rows against 24)

**Disposition: minor revision. 0 P0, 1 P1, 7 P2, 5 P3. Pull request 9.275, lesson 7 9.325, educational value of
the project 9.350** (accuracy 9.3, honesty 9.5, clarity 9.1, interactivity 9.5; was 9.1). "Yes, the Educational
value dimension has crossed 9.0. It has done so without requiring any generosity in scoring."

Arithmetic checked and confirmed: A = 1 / 0.6801 = 1.470372 (SE 0.010378); B = (14.7726 / 12)^2 / 0.729868 =
2.076379; seed 1 Q = 2.459087; mean 2.6104, sd 0.1116, SE 0.0558; z_A = 20.08, z_B = 8.76; O3 "unambiguously the
correct outcome under the registered decision rule". Ratio of peak speeds 2.407 against 3.680 expected with the
realised forcing. Its round 1 acceptance list: every item pass, percentages "partial".

| ID | Finding | What was done (commit 25288d2) |
|---|---|---|
| P1-WLAB-01 | B's failure is attributed to the wall correction alone, but B transfers a viscosity as well; both fitted numbers changed (bend viscosity 0.730 to 0.648, wall displacement 1.386 to 1.793 rows), either alone gives Q about 2.3, both 2.6: "descriptive decomposition, not independent causal evidence" | Page ("What the miss says"), run note (Reading rewritten, dated) and a note appended to the registration now say the run cannot tell which moved |
| P2-01 | Q is called model-free; its peak comes from a quadratic fit | Said so; two other scores added (centre rows, mean flow), unregistered |
| P2-02 | The page's registration wording lacks the smoke-test qualification | Disclosed in question 2 |
| P2-03 | Error propagation ignores covariance and shared seeds | B with fully correlated errors: 8.2 standard errors; shared seeds named as a limit |
| P2-04 | 3.182 is an operational threshold, not an exact 95% test | Called a working threshold on the page, in the note and in registration 2 |
| P2-05 | "A few cells" between collisions is asserted without measurement | Measured: about 9.5 cells; the earlier wording was wrong and is corrected |
| P2-06 | Wrong denominator: measured Q is 25.7% above B; B is 20.5% below | Fixed |
| P2-07 | The pre-reveal curves already use the narrow run's realised force and density | The page says so under the figure |
| P3-01 | Put the equal-push and equal-viscosity assumptions inside question 1 | Done |
| P3-02 | The graph assumes a concave fit with real roots | Guarded |
| P3-03 | Axis units | "cell widths per tick" |
| P3-04 | The browser interaction test is not in CI | Not done (CI has no browser); `viewer/check_lesson7_browser.js` passes locally |
| P3-05 | Add an explicit restart that keeps first and later attempts apart | "Start the laboratory again"; later passes are marked as practice |

For 9.5 (conditional target 9.525): fix the P1 and the registration and Q wording; "add the interactive diagnosis
exercise" (sliders for wall displacement and viscosity, to teach parameter identifiability); one worked Q
calculation; recommended, a direct centre-speed or mean-flow comparison and the browser test in CI; additional
widths "optional for education".

## Round 3 of that chat, commit a1c45c4 (both stages, reworked page)

**Disposition: approved for merge. 0 P0, 0 P1, 5 P2, 5 P3. Pull request 9.550, lesson 7 9.575, educational value
of the project 9.525** (accuracy 9.5, honesty 9.6, clarity 9.4, interactivity 9.6). "The 9.5 target is achieved
without rounding." Round 2's findings: all closed except P2-05 "partial" (see R3-01) and P3-04 open (browser test
in CI).

Arithmetic confirmed: model C is a straight line in sqrt(Q) against 1 / n; b = 3.731204, nu = 1.007698, limit
0.99236; predictions 2.133903 and 1.871056; the four per-seed predictions and their standard errors (0.028497,
0.017523); "all six" stage 2 verdicts. On C: interpolation "demonstrated ... a legitimate prospective predictive
achievement"; physical explanation "not demonstrated"; extrapolation "reason for doubt".

| ID | Finding | What was done (next commit) |
|---|---|---|
| P2-R3-01 | Call the 9.5 cells a bulk collision-distance proxy, not an unqualified mean free path: it counts collision participation, follows no particle, leaves out wall bounces and force turns, need not equal the momentum-relaxation length, and uses one seed per width | Page, run note and script comment reworded with exactly these limits; Knudsen numbers called a rough gauge |
| P2-R3-02 | Question 2 asks which prediction is "closer"; B is closer, yet choosing B is marked wrong | Question now asks which will agree within the margin fixed beforehand |
| P2-R3-03 | Live Q checks that the fit bends downward but not that its top lies inside the channel | Guarded: interior vertex, finite and positive, else withheld |
| P2-R3-04 | The wide-channel comparison uses other forcing and fit conventions; do not set the gap against this laboratory's error bars | Reworded: a reason for doubt, not a measured failure |
| P2-R3-05 | Extend the correlated-error sensitivity to stage 2, B at 20 rows especially | Done: 5.6 standard errors at 16 rows (registered 6.7), 3.2 at 20 rows (registered 4.1), said on the page; registered verdicts unchanged |
| P3-R3-01 | The Q-against-width curves are capped at 2.8, giving flat pieces | Clipped by the drawing instead |
| P3-R3-02 | A comment gives the wrong discrete mean of the parabola (it is A (2 n^2 + 1) / 12; the code is right) | Comment corrected |
| P3-R3-03 | Add C as a preset in the diagnose panel once question 3 is answered | Done |
| P3-R3-04 | The test should rebuild the four per-seed C predictions and their standard error | Done |
| P3-R3-05 | The closing sentence implies an explanation is enough to trust a model somewhere new | Reworded: better grounds, still to be checked; a curve sometimes holds further than expected |

For 9.7 and above: "I would stop expanding Lesson 7 simply to increase its educational score." Project-level
steps instead: the browser test in CI; testing with five to ten real newcomers and six questions for them (the
"highest-value next step"); beginner and advanced paths; exportable experiment records; an exercise where the
learner designs the experiment.

Limits ChatGPT stated: a pinned-source and arithmetic review; it did not run the browser or the ledgers, refit
every profile, or verify the ancestry of the registration commit.
