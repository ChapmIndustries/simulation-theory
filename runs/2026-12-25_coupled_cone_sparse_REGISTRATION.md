# VB-1 supplement | Sparse timing | 2026-12-25

Written after seeing the complete VB-1 dense result. All 22 dense median
ratios were below one. The predicted timing loss at side four failed.
Keep that run. Freeze this supplement separately before sparse timings.

Replace only the incident walker by a unit east channel at (0,0). First
retain the dense benchmark's temporal inputs, then repeat this sparse
case with T=None on every step. Retain the same EM oscillator, charge,
permutations, first-step mix, delay four and 4x4 query. Use sides 4..16
by ones. Use seven alternating pairs per side, same timings and first
adjacent median-ratio rule as VB-1. Print every switch and raw time.
Compare exactly on every pair, reuse the independent geometry and forward
ray count checks. Predict identical cone work at fixed width except zero
temporal reads for T=None. Predict a box win at side four and a cone win
by side sixteen for the sparse T=None series. No timing gate. Report a
missing crossover if necessary. Make all three profiles reproducible in
one command. A rerun of the original dense series checks repeatability.
