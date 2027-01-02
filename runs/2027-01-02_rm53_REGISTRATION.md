# RM-53 | Prospective test of a 3D capture window

QA, 2027-01-02c. Base 33ca732e0bf3db137ad1c046fdf7de826c0cc499.
Hash locally before numerical forecasts, initial fields, tests or flight.
No independent timestamp. Known prior RM-50 axial results at 0.040 and
0.350 meV and RM-45 planar results motivated the design. No pilots.
Aggregate budget 14,400 CPU seconds. No substitutions for failed rows.
Report every error and repair, including any cap truncation as incomplete.

## Launch and observable

Use ChemistryEM3D 0x454D000B with the shared rounded-edge curl
0x454D0009, periodic n=128, side spacing 7 angstrom, c=1/2, g=49,
formal H+ left, H- right. Keep the RM-50 6n local preparation, zero B,
s0=109/64 angstrom along +x, center of central cell, seed Ex/R=-3/14
plus R*s0/28 tokens on each of its four x links. Require max |curl E|/R
<1e-7. Use k=2 H_dipole/s0^2 excluding uniform bias but including
dipole DC. Define rb, top by the first maximum of switched integer HH
plus k r^2/2 - 1.5 r at grid i/65536 in [1.4,1.7] angstrom.
Schedule 32, both passes with old-position gathers, no constraint on
any of the three components. No imposed radiation loss in the lattice.

Cross excess energies 0.040, 0.060, 0.085, 0.115, 0.160, 0.240,
0.350 meV above this saddle with the following headings. For relative
separation s=x_minus-x_plus use initial velocity direction (-cos θ,
sin θ u_y, sin θ u_z). The impact parameter b=s0 sin θ is the closest
approach of the unforced incoming line, not the actual periapsis.

| ID | b (angstrom) | u_y,u_z |
|---|---:|---|
| X | 0 | 1,0 |
| Y | 1/64 | 1,0 |
| Z | 1/64 | 0,1 |
| YZ | 1/32 | 3/5,4/5 |

Use exact rational target P64 squared for each ion from the total kinetic
energy. Round transverse magnitudes by nearest square root, then choose
the nonnegative axial magnitude minimizing absolute remaining energy
error (lower on ties). Opposite momenta. Verify each excess within
0.000001 meV. Duplicated Y and Z radii are a symmetry check, not new
independent random draws. Record each component's excursion.

Use full Euclidean separation, squared for exact comparisons. Stop at
the first r>=s0 after launch or t=720. Take the last tick of any turn
plateau. Class C requires an HH bond before first outer turn, first inner
then outer strictly below rb then second inner, no r>=rb from first
inner through 720. Class E requires a post-inner outward recross of rb.
Report a turn outside without entry, no entry, censoring or ambiguity
as other (fails the boundary gate). This is finite-time dynamical
capture. At the first outer turn or outward crossing report signed
outward perturbation fluence (RM-50 exterior, radius 24), depth below
the axial top and loss using K+V+k|s_grid|^2/2-1.5 s_grid,x where
s_grid differences use the floored subdivisions. The quadratic is a
diagnostic approximation off-axis and never enters the actual ledger.
Report any confinement above the axial top separately. Do not impose
the old 0.175 meV margin, which exceeds the expected axial loss.

## Independent prospective classifier

Before measuring any launch, print all classifications from this
continuum model. Use the analytic RM-50 switched Morse, k from the
longitudinal Fourier projection on the same n (DC=1), smooth axial
saddle. Take U=V_HH(|s|)+k|s|^2/2-1.5 s_x, mu=8256, a=-grad U/mu.
The field sees a coherent dipole s/7. The calibrated Larmor power in
eV/tick is 0.96*49 |a/7|^2 / (6 pi (1/2)^3) = gamma |a|^2,
gamma=0.96*4/(3 pi). Use the reduced radiation equations

    ds/dt = u + gamma a/mu,    du/dt = a,    dL/dt = gamma |a|^2.

Then d(mu |u|^2/2+U)/dt=-dL/dt exactly in this approximation. The
coordinate velocity has the leading acceleration correction, so its
derivative includes the first-order jerk term. Set initial u by the
target kinetic energy and heading. This retains bias torque without a
central-force assumption. Neglect higher cloud moments, near-field
inertia, images of outgoing waves and corrections to the calibration.
Use DOP853, rtol 1e-10, atol 1e-13, max step one tick. Score integer
times as above, HH at r<1.1. Also classify the same smooth trajectories
with gamma=0 to distinguish conservative confinement. Expect axial
transition near 0.075 meV, C at 0.040 and E at 0.350. Print calibrated
loss to first decision. The model specifies predictions, never adjust
them after seeing lattice outcomes.

## Decision

For EACH heading require monotone nonempty C then E in the forecast
and the measured grid. Bisect between the forecast's last C and first E
14 times using the same classifier, rejecting any other class. Use the
midpoint as the predicted boundary. BOTH endpoints of the measured
bracket [largest C, smallest E] must fall within [prediction/2,
2 prediction]. Require both axial endpoint calls above. Report every
individual miss even if the factor-two gate passes. Repeat X and YZ at
0.060 and 0.115 on n=192, rescoring with that box's own k. Require
same measured classes as n=128. First-decision times and fluences are
diagnostic. This is a periodic box, not an infinite-volume claim.

Re-run periodic 2D ChemistryEM SUBCYCLE32 with the RM-45 PlanarProbe(0)
at n=768, radius 24, 6n preparation, X, 0.350 meV over its own saddle,
same s0, bias, species, horizon and units. Require 2D C, 3D E. Compare
depth and fluence. Different saddle heights require different incoming
momenta. Keep the matched quantity explicit.

Every measured boundary including both endpoints must satisfy exact
Gauss, both sign totals, forward div B zero (3D), exact momentum with
support, work and closed drift decomposition, live band 0.1 eV and
peak absolute delta(H_staggered+K+V) <=0.010 meV. No sinks, compensator
or subtraction of outgoing radiation. Check integer continuity and both
predictor and committed 3D motion. Require scalar vs accelerated agreement
on a small xyz test (fields, matter and receipts), native-free law tests
including old byte fixtures. Hash all traces. Overall physical PASS
requires boundary, size, dimension and ledger gates. Do not infer
permanent capture, a rate, or real hydrogen recombination.
