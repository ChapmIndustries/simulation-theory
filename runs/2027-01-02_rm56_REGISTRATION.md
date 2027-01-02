# RM-56 | Does the transpose charge gather remove the static self-force?

RA, ChatGPT, 2027-01-02d. Base 51818d773a725020d008c4926c6eca89dbb78ac6.
Freeze by SHA-256 before running any predicted quantity. Local ordering,
no external timestamp. Prior information includes QF's large self-force
and repulsion at 1.25 cells and QA's RM-53 summary. Cap 10,800 aggregate
CPU seconds. A missing required row makes that panel incomplete.

## Law and primary decision

Use 0x454D000C on 0x454D0009. Keep the integer cloud including its z
apportionment, continuity current, receipt and two schedules. At each
vertex average its two incident axial edges for each component. Apply the
transpose of the actual charge scatter. Round once per impulse component,
ties to even. No self subtraction, filtering, explicit pair term or fit.

Use the periodic 16-cube, spacing one cell, no applied field. Solve the
seven-point negative Laplacian for G with source delta_0 minus 1/n^3 by
exact arithmetic. Fix the constant and verify every equation including
the omitted one. This is an offline reference only. Evaluate electrostatic
link differences exactly, scaled to a common integer denominator. For
one sign alone the constant is a mathematical zero-mode removal. No
nonneutral coupled genesis is allowed. Require exactly zero numerator
and kick in all three directions for a single ion over the Cartesian
product of subdivision offsets 0, 1, D/8, D/4, D/2, 3D/4, 7D/8, D-1
in a cell touching all seams. Include both signs. Prove the general
identity by symmetry of G and antisymmetry of its centered difference.

Place + at a vertex and − at d times each of (1,0,0), (1,1,0),
(1,1,1), d=1 through 6 (18 lattice strides). Also test the literal
radii d cells on each ray (18 rows), rounding the nonzero entries
d D/sqrt(number of active axes) to the nearest subdivision. Reference
force on + in units of C is [G(r-e_i)-G(r+e_i)]/2, using ordinary
trilinear interpolation of this point kernel for fractional r, independent
of the integer z split. Compare the actual rounded kicks in C units.
Require opposite kicks, strictly positive projection toward the partner
for both charges everywhere, and Euclidean relative error <= 15% for
every d >= 2 (also any shorter stride of length >= 2). Compare squares
exactly. Report per-row errors, maxima and minima. Include a diagnostic
sweep of axial 1.25-cell pairs over subcell phase, including legacy
gather, without changing the primary gate. No continuum 1/r^2 target.
RM-56 PASS requires the static gates plus exact continuity, Gauss, div B,
work identities and total momentum including support in coupled checks.
A physical capture claim has a separate energy gate.

## RM-53 primary replay

After the static panel, change only the gather in both field samples.
Use the 28 n=128 launches of 2027-01-02_rm53_REGISTRATION.md verbatim
(s0, bias, 6n preparation, k from prepared energy, rb, P64, schedule 32,
X/Y/Z/YZ, 40/60/85/115/160/240/350 micro-eV, through first return
to s0 or 720). Check P64 against the archived panel. Reuse RM-53's
classifier, trace, flux and compact checks with a scalar xyz differential.
Report C/E/other, individual changes and only bracket monotone nonempty
C then E. 'Other' includes reflection without entry. Record an invalid
candidate at the first failure of the live 0.1 eV band separately and
do not publish it. Require exact identities at accepted boundaries.
Score peak closed drift <= 0.010 meV separately for physical qualification.
No recalibration, surrogate radiation loss or energy compensation. A
missing bracket precludes a numerical claim about a new capture threshold.
Expect a change in the effective saddle and potentially substantial
work mismatch because charge interpolation need not be work-adjoint to J.

As a diagnostic extract axial force slope k_F from the initial unbiased
dipole's gathered relative force divided by s0 (take half the difference
of the two forces). Report the barrier and equivalent launch offset
using k_F instead of k, keeping the original P64 panel primary. If
resources permit, run a separate seven-energy axial control at that
force-derived saddle, keeping all ledger and drift gates. Never substitute
those rows for failed primary launches. No additional volume, planar or
new continuum-prediction gate. Check old-law root and trajectory hashes
against RM-50 and RM-53 within the same budget.
