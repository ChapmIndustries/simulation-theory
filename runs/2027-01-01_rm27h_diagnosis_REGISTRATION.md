# KB • RM-27h • diagnosis before the trajectory freeze

Local SHA-256 freeze on 54eac608dc459ea2cb0159e0a891976639159e23.
No external timestamp. Already read the RM-27f/g reports, data and
source (including their RRKM and section sensitivities), XML and
literature. Reference build started. No new rates or trajectories run.

At RM-27f grains g = 315,370,425 hold excess above OH + CO fixed.
Use 35g+17.5 cm^-1 above the 104.62 kJ/mol depth convention.
Reproduce the RM-27f two-bath rates and repeat without the active
R6 WKB element. Keep the hindered rotors and ZPE origins. Require
the old pin, positive rates at each grain, agreement within 1% across
baths and unchanged R5. Also try classical external and internal rotor
plugins in sequence without WKB, reporting limitations of plugin changes.
Hypothesis: tunnelling has little leverage on total decay, even if
it matters for the minority branch.

Re-evaluate classical RRKM on law 26's own sites from RM-27g.
Take the density of two rapidly exchanging nonlinear wells and the
cumulative counts at TS1, TS2, dropping the unstable modes. Use
sqrt(det I) [E - V]_+^6.5 / product(nu) with c in cm/ps, and J=0
as a sensitivity. Include both a literal subtraction of the well
half-sum at fixed total energy and the change relative to the
separated OH and CO half-sums. Keep TS fixed for these denominator
tests. Also report releasing that energy, consistent changes of
both well and TS origins, and discrete oscillator counts. A shift of
both energy zero and energies by a common amount has no effect.
Law 26 already incorporates a 0 K depth. No duplicate ZPE shift
is a new physical surface. Compare rates, ratios to each reference
and the old observed rate. Compare the finite-amplitude section flux
and L dependence to the local harmonic picture. Do not infer a
quantum explanation from a large denominator sensitivity alone.

Consider the quantum explanation dominant only with a physically
consistent classical reduction accounting for over half the log gap
at a majority of grains and no independently identified material
surface defect. Inspect matched classical and discrete counts, including
a continuum estimate for the published model if possible. Assess
uncertainty from preparation, mode and origin choices separately.
A demonstrable residual surface problem warrants one prospective
law 29 test, even if the gap is mixed. Otherwise test law 26 against
a classical reference. Freeze that choice, law/target, seeds, scoring
and sample size separately before new dynamics. No retuning. Total
budget 14,400 CPU seconds for both phases.
