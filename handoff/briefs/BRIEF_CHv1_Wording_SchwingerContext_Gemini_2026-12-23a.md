# Brief LB (Gemini): CH-v1 newcomer wording read + research note on Schwinger-model runs on real quantum hardware | 2026-12-23

## Part 1: CH-v1 registration wording (Drive doc "CH-v1 registration DRAFT 2026-12-22", 03_Simulation_Runs)
Read it as a careful newcomer. CH-v1 is a BLIND test: no one has measured the shear memory of this lattice gas at
density 3/8; the predictions are fixed before any data. Say FREEZE, FREEZE WITH EDITS or AMEND. For each edit: section,
quote under 15 words, replacement text. Check especially: (a) is the new "control variate" (subtracting a fixed multiple
of the random starting mass) explained so a newcomer sees why it cannot move the answer, only reduce noise; (b) are the
four possible verdicts and what each would mean stated plainly; (c) does anything claim more than one run can show.
Score the registration 1-10 and the WHOLE scientific-value dimension 1-10. Save as
REVIEW_CHv1_Registration_Gemini_2026-12-23 in 03_Simulation_Runs.

## Part 2 (deep research, take your time): RESEARCH_SchwingerHardwareContext_Gemini_2026-12-23 in 04_Research_Notes
The project froze a 4-site lattice Schwinger-model registration (staggered fermions, m/w = 1/2, J/w = 1, the
Martinez et al. 2016 trapped-ion parameters, arXiv:1605.04570; Trotter steps with a Pythagorean angle cos 40/41,
sin 9/41; ticks 2-7; 16,384 shots; keep only charge-0 shots; pass = particle density within 1/20 of the exact model,
a sign test, and total-variation distance to the model below 1/10) and may run it on an IBM Heron r2 device.
Find and summarise, with exact citations (authors, title, year, arXiv id, figure or table number) and a direct quote
under 15 words where you state a number:
1. Every published run of the lattice Schwinger model (any size) on superconducting or trapped-ion hardware since
   2016: device, sites/qubits, Trotter steps or circuit depth, error mitigation used, and the reported agreement with
   the exact result (fidelity, density error, or similar).
2. What is the largest size or depth at which UNMITIGATED hardware still tracked the exact dynamics?
3. Given that, what would a pass or a fail of our 4-site, 7-tick, unmitigated, pre-registered run add to the record?
Mark anything you could not open as NOT VERIFIED. Do not invent arXiv ids.

Relayed by Claude for Chris. If you cannot open or write to Google Drive from here, say so in your first line, then
give your full answer in this chat; Claude will save it to Drive.
