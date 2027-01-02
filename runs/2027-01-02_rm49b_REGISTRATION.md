# RM-49b | Exact magnetic constraint on the periodic integer Yee grid

PB, ChatGPT, 2027-01-02b. Base 5a95801e33124103fb9cb8bb987243056cc7623f.
Local pre-run SHA-256 commitment, no external timestamp. No pilots. Total
cap 14,400 CPU seconds. Oracle frozen before production access, SHA-256
c2105a38c7bb8eee02e860d6ed35783d1dceffd1b578178ddcfb9adf2120313e.
The prior RM-49 results are known. No v0.2 results have been seen.

## Law and fixed comparison

Use 0x454D0009 only for the new 3D law. For each directed stored edge form
F = nearest-even(E/4) once in value, no carry or extra state. Then take
B' = B - curl+ F and E' = E + curl- B' - J. Drift uses old E as in
0x454D0008. All stored words signed int64, exact intermediate calculations
or proved safe ranges. Predict div+ B and div- E - q invariant at every
site of every accepted tick since both sets of mixed differences commute.
Zero is conditional on initial zero. No correction of initial defects.
No claim of exact energy conservation.

Incorporate the D/R/H inputs, numeric predictions, estimators, windows,
directions, gates and trace formats of runs/2027-01-02_rm49_REGISTRATION.md
(SHA-256 b982bd2f7bd43bd9b6f18683bb8a7bc727a3f3c153b80ab4a8061631bc01604e)
and the base experiments/rm49.py. Substitute only the above 3D law,
including in the dipole startup. Keep the old 2D control. All these runs
are vacuum. Use PYTHONPATH=src python experiments/rm49.py --rm49b.
Require agreement of the optional NumPy path with the scalar transition
on all six fields before scoring. Floats are diagnostics only.

* D. Neglecting bounded edge rounding, eliminating B gives the transverse
  recurrence with eigenvalue 4 sum sin²(k_i/2) for curl- curl+. Thus
  omega = 2 asin(sqrt(sum sin²(k_i/2))/2), phase speed omega/|k|,
  limit 1/2. Require every relative error <= 1e-6 across 8 directions,
  m=1,2,3,4,8 on period 48, all 193 samples and each m² extrapolation
  using m=1..4. Use the old analytic table, no parameter estimation.
* R. Opposite 2^44 y kicks, side 144, Ey at x=20,22,...,48 over 0..180.
  Taper after 120. Both 0.32 and 0.44 rad/tick must give log-amplitude
  slopes within 0.10 inclusive of -1 in 3D and -0.5 in 2D with R² >= 0.98.
* H. Same Random(49) curl initial E on 10 x 9 x 8 with B=0. Score exact
  staggered S[n] = sum(E[n] dot E[n+1] + 4 |B[n+1/2]|²) on all 100,000
  transitions. S[0] > 0 and 1000 max |S[n]-S[0]| < S[0]. Report signed
  endpoint drift, peak and first peak index. No work subtraction.
* M. On that same H trajectory require div- E and div+ B exactly zero at
  every site at all 100,001 boundaries including initialization. On each
  transition require at least one face with curl+ E not divisible by four
  (old face rounding unavoidable), at least one nonzero actual defect
  curl+ E + 4(B'-B), and at least one increment different from independent
  nearest-even face rounding. Report minimum counts over ticks and hash
  the three counts per tick as ASCII decimal separated by single spaces
  plus LF. Do not substitute another trajectory if any minimum is zero.

RM-49b PASS requires D, R, H, M, scalar agreement, no overflow and all
finite complete evidence. Report any failures without changed gates.
Check the registration hashes again after running.

## Engineering checks

Require exact agreement with the frozen independent v0.1 oracle on all
eight grids, ticks and roots for 2,048 fresh blocks seeded 490000..492047
(inclusive), balanced charged/vacuum, odd and mixed extents, depths
including 1 and 2. Separately require equal atomic rejection for signed
field overflow, stock overflow and tick exhaustion. Check wide cancellation.
For v0.2 exercise nonzero initial residuals, charged and thin cases, ties,
overflow, the original counterexample, scalar/array differential including
extremes, local cone, ledger and anchored CLI including invalid claims.
Require native-free tests and >=12 distinct real mutation kills under
clean-passing tests. Engineering checks are separate from the vacuum
observations. No native project build, no selecting runs or tolerances.
