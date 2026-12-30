# RM-23 | AB | frozen before statics and new launches | 2026-12-30d

Base d04067ec5874ba95161eaaa8f4c809d154cbdb26. Local registration.
Question: can a single saturating Morse model transfer from diatomic
constants to two elementary Zeldovich rates? Predict good calibrated
statics and FAIL overall, especially an excess of N + O2 exchange without
an electronic entrance restriction. No fitting to any rate or trajectory.

Law ZELDOVICH 15, ruleset 0x434D000E, st-chem-v14. H/O/N masses
1032/16383/14339 in 1/1024 u. Use the three reactive_bend Morse inputs
and NH, NO, NN (De eV, re Å, omega_e cm^-1, inner and outer Å)
3.598039 1.03621 3282.27 1.35 1.85
6.624661 1.15077 1904.204 1.50 2.00
9.905180 1.097685 2358.57 1.45 2.00
Widths from 1.00794/15.9994/14.003074 u and the bend conversion.
Quintic switch on both Dg² and 2Dg with g=exp(-a(r-re)).
Subtract A_i²/sqrt(sum_j A_j²) per edge from repulsion, j shares
at least one endpoint including i, A is switched attraction. Differentiate
all affected terms. Q40 Hermite energy/slope knots every 0.005 Å, Q32
distance, Q40 response, Q59 energy output, J rounded from -2^28 gradient.
At zero distance use zero vector. No external barrier, spin factor,
zero-point injection, thermostat or third body. Fixed eight subcycles,
R <- R + 2J, drift R/(128 M) nearest even, as RM-15.

First measure isolated N2 and NO equilibrium from the minimum of the
integer energy (refined search), well depth from separation, harmonic
frequency from the curvature with ledger masses (central h=0.0005 Å,
also h=0.001). Compare to WebBook X re and omega_e and independent
Wang/Gong D0 in cm^-1 (78691.09, 52396.92) plus spectroscopic G(0)
(1175.7037175, 948.58325). Give D0 proxy by subtracting the same G(0).
These are calibration checks, no extra decision gates.

QCT. Use the RM-15 classical measure and contact clock. Cases 6 (O,N,N)
and 7 (N,O,O) with atom 0 incoming. 4096 Å box. Radius and bmax 3 Å,
uniform b² and azimuth, flux energy E/kT ~ Gamma(2,1) via two logs.
Rejection-sample uniform-ball displacement at r < inner with density
proportional to exp(-V/kT). Uniform orientation. Three relative Gaussian
velocity components at the internal reduced mass give kinetic K.
Zero COM momentum, round integer positions and momenta, put residual
on last site and stagger by -J. Regenerate from random.Random seed
23020261230 * 10000000 + case * 1000000 + index, zero based.
Fixed 90000 starts at proposal Tp=10500 K for 6, 30000 at 2500 K
for 7. Same paths for all targets. No adaptive stopping or exclusions.
Use full-support importance sampling to resolve the rare endothermic
tail. For target T=2000,2500,3000 K set delta=(1/T-1/Tp)/kB,
h=exp(-delta*(V+De+constant envelope slack)), g=(Tp/T)^3.5
exp(-delta*(E+K)) using unrounded draws. p=sum(h*g*hit)/sum(h).
Only the configurational normalization is unknown. k=pi*9*p*1e-9
sqrt(8 kB T/(pi AMU mu)), mu the collision reduced mass in u.
No pseudocount. Record normalization sum(hg)/sum(h), reactive ESS,
largest share, outer b>=2.7 Å, fates, energy errors and raw SHA-256.
Use 30 equal delete-groups by index mod 30 and paired recalculation
across T for jackknife SE of k and activation slope. Unavailable log
or uncertainty stays missing. Sampling errors only, no gate on SE.

First cross distance <=2 Å sets contact. Form links strictly inside
inner, break at or beyond outer. Require exactly one 0-j link and
both interfragment distances >2.2 Å to start by floor(300 fs/dt)
after contact. Keep same pair and both distances >2 Å continuously
for ceil(200 fs/dt) more ticks. Finish open windows. Stop on success,
original linked reagents escaping outward beyond launch radius, or
timeout (no-contact guard 10 times the deadline). All other outcomes
count zero. Check total momentum and endpoint cross-energy. Compare
native steps against Python and keep all numerical failures visible.

Baulch et al. 2005 DOI 10.1063/1.1748524 Table 4.1 pp. 777,785,
cm³ molecule⁻¹ s⁻¹, T in kelvin. Case 6 3.0e-10 exp(-38400/T)
[1700,4000]. Case 7 9.7e-15 T^1.01 exp(-3120/T) [280,5000].
PASS iff both 2500 K point ratios model/reference are in [1/3,3]
and Ea/R for 6 is within 15% inclusive of 38400 K. Use minus the
unweighted least-squares slope of ln k vs 1/T at all three T.
Any zero for 6 makes slope undefined and fails. Do not change the
gate after inspection. Earlier registered replays are separate controls.
