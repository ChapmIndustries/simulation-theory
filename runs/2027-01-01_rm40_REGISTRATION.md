# RM-40 | Biased dipole capture on three meshes and in a velocity ensemble

KC · 2027-01-01 · base 54eac608dc459ea2cb0159e0a891976639159e23.
Freeze locally by SHA-256 before preparation, pilot, test or trajectory.
The [RM-39b results](2027-01-01_rm39b.md) are known. Coarse and half
are reproductions. Quarter, ensemble and new gates are prospective.
No refits or replacements. Record implementation errors and reruns.
Cap 14,400 aggregate CPU seconds including preparation and tests.
If a mandatory audit breaks, invalidate that trajectory and withhold
any affected inference until an implementation error is fixed and the
case rerun unchanged. Missing required data cannot pass.

## Geometry and dynamics

Inherit [RM-39b](2027-01-01_rm39b_REGISTRATION.md) and its parent
[RM-39](2026-12-31_rm39_REGISTRATION.md) for the biased SUBCYCLE32
encounter. Fixed horizontal H+ and H- labels, no transverse motion.
For m = 1, 2, 4 use n = 768m periodic cells per side, dx = 7/m Å,
dt = 1/m old tick, square detector h ± 24m inclusive, h = n/2.
Use the same 6n red-black circulation sweeps and require max |curl|/R
below 10^-7. E starts with uniform bias -3R/(14m) in x plus the
longitudinal source links below before relaxation. No relaxation or
drive afterwards. Keep g=49 eV, R, HH potential and 7 Å matter cells.
Keep 32/m chemical microsteps per field tick with synchronous p64,
m times the rounded grid kick in each half step, one predictor and
one corrected flight. Use the original integer Yee law throughout.

At m=1 keep the two links unchanged. At m=2,4 average m² equal CIC
subcharges per ion in the m by m block of cell centres around vertex
(h,h) displaced by the ion offset. For d in fine cells along x, the
x weights at h-m/2 through h+m/2 are (1-2d, 2,...,2, 1+2d)/(2m),
y weights b/(2m) with b=(1,2,...,2,1). Use the same floor in units
of 256, require |d|<1/2, and check each sign sums to R. There are m
horizontal links across each row with source C b_j/m on each,
C=Rs/14 for the grid separation s. Transport Jx=-ΔC b_j/m, Jy=0.
Average Ex with weights b_j/(2m²) per link and require zero transverse
kick to rounding precision. Local deposit and gather can be staged
by neighbouring subcells of the same matter cell. No global diagnostic
feeds the flight. This holds the assignment span fixed, not its precise
shape or electrostatic stiffness.

At each m compute the reversible U(s)=k s²/2-1.5 s from the prepared
dipole energy as in RM-39b. First maximizer of V_HH+U on multiples
of 1/65536 Å in [1.40,1.70] gives (rb,B*), required interior.
Launch symmetrically from 109/64 Å with nearest kinetic energy to
B*+ε-U(start), lower momentum wins ties. Low ε=0.350 meV.
Run live for 720m ticks, matched static low and live 20 meV hot
controls to first return to launch radius or 720m. A launch return
on any live row is a failure of capture and may terminate the row.

## Fixed tests

1. Require all RM-39b biased score checks per mesh. Entry into HH
   before first outer turn, first inner before it, first outer at
   r<rb and P=K+V_HH+U below B* by >0.175 meV, at 87..780 original
   ticks. Use last tick before r decreases, never a later turn.
   Require a second inner, no r>=rb from first inner through 720m,
   signed perturbation fluence >0.350 meV by turn+80m and at end,
   peak exterior magnetic term >0.175 meV, Hrad>0.350 meV at turn
   and end. Require both escape controls to bounce and return,
   with HH entry for hot. Tighten low live total |drift| to
   <0.0875 meV at **every** boundary. Preserve the separate
   inclusive 0.1 eV live band. Keep sign, Gauss, continuity, work,
   support-inclusive momentum and field checks.

2. At first outer and at 720m require
   |P(0)-P(t)-Phi(t)| < 0.0875 meV at every m, one quarter of
   the incident excess. No correction for drift or storage.
   Phi is the independent cumulative outward sum, using e=E-E0,
   F=e+e', right and upper face terms B' Fy_right, -B' Fx_up
   and opposite signs on the other two faces, times 49/(2R²).
   Keep the exterior perturbation balance exact per step.
   Also test the **bare mechanical** loss L=Δloss(K+V_HH) and
   full signed flux S (use E instead of e). Sum the interior
   change D of H=(E²+4B²-B curl E)·49/(2R²) separately.
   Require |L-S-D| < 0.0875 meV at both checkpoints and exact
   L-S-D = exterior Faraday defect - total drift at every live
   step. Publish L-S as well. Bias and storage prevent an
   expectation of L=S. Never infer the surface integral by loss.

3. The 2D outgoing pole integrates k dk δ(c_l² k²-Ω²) to
   1/(2 c_l²). With transverse angular average 1/2 and harmonic
   time mean 1/2 the [prior derivation](2027-01-01_rm39b_REGISTRATION.md)
   gives average g Ω j_peak²/(16 c_l²) per tick. Here c_l=1/2
   and j_peak=v_peak dt/dx. Halving dt and dx at fixed speed keeps
   j_peak fixed, halves Ω and the energy per tick, doubles ticks
   per passage and leaves energy per passage unchanged. Expect one
   passage and about 290m ticks to first trapped turn based on
   the known clocks. At BOTH successive refinements require ratios
   (finer/coarser) in [1.90,2.10] for local capture tick and
   [0.90,1.10] separately for positive Phi at capture, positive
   Phi at the common horizon and positive Hrad at capture.
   Hrad is Hfield less initial uniform constant and U(s).
   Missing capture fails. Also report whether successive absolute
   changes shrink in physical units, without fitting an order or
   claiming a continuum limit from ratio agreement.

4. Coarse head-on velocity ensemble, independent of outcomes.
   Use 48 draws with replacement, indices i=0..47. Take u as the
   unsigned big-endian first four bytes of SHA-256 of ASCII
   RM40:400037:i (replace i with unpadded decimal, no newline).
   Set ε=(2u+1)/2^32 meV, uniform midpoint grid on (0,2) meV.
   Vary incoming speed via the same integer launch. Hold b=0
   because the pair specialization enforces that symmetry. No
   stochastic state transitions. Use first return or 720 ticks.
   Success requires HH entry before first outer, that turn after
   first inner at r<rb and P<B*-0.175 meV, a second inner, full
   duration and r<rb from first inner onward. Keep all 48 in the
   denominator. Report shallow retention separately. Require the
   live audits and peak |drift| <0.0875 meV. No detector threshold
   in this classification. Record target excess, realized p64 and
   excess, turns, terminal state, drift and diagnostic trace hash.
   One harmonic excursion gives π v_peak²/2 eV for v_peak≈0.030
   Å per original tick, from ~3.6 eV and reduced inertia 8256.
   Freeze W=1.410 meV. Predict capture if ε<1.235 meV after the
   required depth margin, population p≈1.235/2=0.6175 (midpoint
   discretization below 2^-32). Compare to two-sided 95% Wilson
   score limits (z=1.96). Require 0.6175 inside, endpoints included.
   Report draw-level confusion counts too. This is a conditional
   probability over the velocity distribution, not a thermal rate,
   impact-area integral, 3D cross section or permanent binding.

5. Require zero differences on the unchanged ChemistryEM reference
   (SHA-256 1605c6d394c1b2460f56fdc6756fa9ce582f18f55f7ef878580e67fe8e259d4c)
   and inherited SUBCYCLE32 adapter. Check all m against scalar
   small meshes. Require exact RM-39b low trace hashes at m=1,2.
   Exercise the registered live band without native code and
   demonstrate rejection of the half-band mutation.

Overall PASS requires all five sections. Record negative results,
command streams, CPU and trace hashes. Report complete event and
ensemble tables instead of committing raw trajectories.
