# DB | RM-27b | 31 December 2026

Local SHA-256 freeze, base 8ca7460. The law-18 diagnostic freeze and replay
are separate. Law-18 statics and published saddle data informed the change.
No law-19 force, static check or trajectory has run. No external timestamp.
I predict two local index-one saddles and a composite FAIL. Even a correct
local barrier need not eliminate competing paths or produce the observed
temperature dependence on a classical single sheet. No outcome changes
the input, population, rule or sample size.

## Frozen surface

HOCO_SADDLE, 19, 0x434D0012, st-chem-v18. Keep the entire law-18
integrator and potential, including H/O/N/C masses and pair cutoffs.
For each distinct ordered O–C–O–H chain, take edges from C to terminal O,
C to attached O, attached O to H, of lengths r,s,h. Let c,d,g be the
cosines between edges 12,23,13 in that order (one-based). For each row
below use x=(r,s,h,c,d,g), X=x−x0, q=s for TS1, h for TS2. Add

    (A + b·X + (kc Xc² + kd Xd² + kq Xq²)/2) R(r) S(s) H(h) U(Xq).

U = max(1−(Xq/w)²,0)³. The three other windows rise on [0.25,0.5] Å
and stay at one until falling. R falls on [1.5,2], S only for TS2 on
[1.5,1.74], H only for TS1 on [1.3,1.8]. Use 3t²−2t³ on each normalized
interval and its complement for falling. Use integer Q32 floor lengths
and Q40 parameters, cosines (clamped), products and derivatives, nearest
ties even. Evaluate quadratic products from the square out, halving last.
Apply windows left to right with the product rule. Round each edge kick
to Q28 then add opposite impulses. One C owns the term. Maximum chain
length is below 7 Å. Only cell and 26 neighbours may be read.

Coefficients ×10^8 ordered x0, A, b, kc, kd, kq, w (eV and Å).
The integers below are authoritative. Reconstruct via carbon_surface.py.

    112942951 212971580 96742378 -55016935 5170371 -86238199 -2534610 -13086757 0 10978040 5832130 4876661 9619872 23009327 16087725 -223959423 38914740
    116518619 120788115 133120463 -92021102 42386662 -3552561 36891952 -112794179 -57536571 71078893 -519462884 -42986026 -38958094 4039702087 33672663 -810407671 36378085

Target electronic energies −0.58 and +2.41 kcal/mol relative to OH+CO,
Li et al. doi:10.1063/1.3680256 Table I and Fig. 1, ab initio. Geometry
and imaginary frequencies from Nguyen et al. doi:10.1021/jz300443a SI
pp. 4,7. No rate fitting. Set A by energy difference and linear terms
by cancelling the original gradient, using the opposite saddle splitting
to set a torsional tilt. Set radial curvature using the imaginary frequency
projected onto the changing bond with its reduced mass. Angular stiffness
scales from saddle splittings and the unmodified OCO force at TS2.
Widths from the TS1 distance beyond cutoff times three and the difference
in TS O–H lengths. These interpolation choices are model assumptions.
Report residual gradients, Hessian indices and possible bypasses. Do not
retune. The local tests do not define a rate PASS.

## Sampling and observations

Adopt the RM-27 registration (376e464943349cf7c9cafddf575245ddbfcefb057eaa29e124212de69a650637)
for launch law, canonical draws, integration, electronic factor, flux, link
masks, residence, retention and stopping, including unresolved = 0. Replace
the law and root domain as above. Independent Random seeds
27120261231*10**7 + 1000*T + i for i=0..N−1. Use (K, N)
(1000, 72000), (1500, 48000), (2000, 32000). The expected binomial
relative errors at the benchmark are approximately 14–15%. No pilot,
adaptive stops, replacement or trajectory exclusions. Numerical errors
invalidate the campaign. Deterministic restarts from the same indices
are allowed. Check every endpoint potential and momentum and the original
0.1 eV energy guard. Keep the raw hash. Report Wilson 95% intervals.

Use exactly the separate diagnostic registration's energy decomposition
and CO2 harmonic cut at retention. Count HOCO occupancy at the original
1200 fs post-contact horizon from the running spell at timeout. Check
last HOCO exit separately. No quantum energy injection or filtering of N.

## Single composite decision

PASS requires every condition below. Undefined mandatory statistics fail.
Use the RM-27 Joshi–Wang reference with positive 139/T. Ratios and
slopes use point estimates. For each temperature require

* raw AND endpoint-filtered rates within [1/3, 3] times reference,
* strictly under 15% of retained products below the CO2 harmonic threshold,
* strictly under 2% residents among launches ever showing HOCO, and
* raw binomial relative standard error sqrt((N−hits)/(N hits)) < 0.15.

For BOTH adjacent temperature pairs require the raw secant of ln k vs 1/T
to differ from its corresponding reference secant by at most 25% of the
absolute reference secant. Also show filtered slopes and residents per
launch for comparison. Neither overrides the joint decision. No pooling.
