# RM-52 | Free nitrogen in RM-36g | PE | 2027-01-02

Base 5a95801e33124103fb9cb8bb987243056cc7623f. Local SHA-256 before
dynamics, scoring or mutant tests. Prior information includes the
published RM-36g tables, the isolated law-25 OH agreement and H2 null,
the NO loss screen and panel misses. Expect OH inside the band, weak
H2 attack, and possible excess stabilization or poor NH recycling.
One diagnostic attempt. Keep every law, historical pin and gate intact.

## Primary targets

T = 2000 K. Binary k in cm^3 molecule^-1 s^-1. Use the stated central
curves, no further spin factor. The index j also chooses the stream.

0. N + N + N -> N2 + N. Explicit M = N, present in the boxes.
   Event k3 = 6.5e-27 T^(-1.5) cm^6 molecule^-2 s^-1, Taylor in
   NBS TN 866 (1975) p. 33 row 8.8M, DOI 10.6028/NBS.TN.866,
   2000–10000 K, same convention as RM-36g. Loss is twice event rate.
   Sensitivity only, Bortner TN 484 p. 13 DOI 10.6028/NBS.TN.484,
   4.6e-27 T^(-1.5) (high-temperature extrapolation).
1. N + H2 -> NH + H. NIST Chemical Kinetics 1990DAV/HAN843-861:1,
   Davidson & Hanson DOI 10.1002/kin.550220805, 1950–2850 K,
   2.66e-10 exp[-104762/(8.314472 T)]. Use this direct experiment
   in place of the earlier theoretical comparator for this new test.
2. NH + H -> N + H2. 5e-11 from Baulch et al. 2005 p. 941,
   DOI 10.1063/1.1748524, 1500–2500 K, also Hanson & Salimian
   DOI 10.1007/978-1-4684-0186-8_6, 1790–2200 K as tabulated
   there. Check forward scale via Kc = 0.483 T^-0.099 exp(12190/T).
3. NH + O -> NO + H. Use branch-specific 1.16e-10, NIST
   1991COH/WES1211-1311:68, Cohen & Westberg DOI 10.1063/1.555901,
   250–3000 K. Baulch 2005 p. 825 total 1.8e-10 exp(-300/T)
   includes the competing N + OH branch, for context only.
4. NH + OH, sum NO + H2, N + H2O and H + HNO (H bonded to N).
   8e-11, Baulch 2005 p. 1043, 300–2000 K, DOI 10.1063/1.1748524.
   List alternatives separately. Uncertainty at 2000 K is a full
   decade, so even a screen failure may be within literature error.
5. N + OH -> NO + H. 1.8e-10 T^-0.2, Baulch 2005 p. 786,
   100–2500 K, DOI 10.1063/1.1748524.

## Isolated trials

Law 30 NITROGEN_COMPETITION (0x434D001D) throughout. No thermostat.
Sample sizes for j=0..5 are 16384, 32768, 4096, 4096, 8192, 4096.
Use random.Random(520000000000000000 + j*10000000 + i), zero-based
i and same immutable mark seed. No gate-dependent changes. If short
on the 14400 aggregate CPU seconds, use fixed contiguous prefixes,
clearly label incomplete channels and do not pass them. Reserve time
for the panel accounting and three survivor checks.

For binary beams use RM-36g flux Gamma(2,kT) and projected disks
b^2 uniform, azimuth uniform. Projectile first, in order N, H, O,
OH, N on H2, NH, NH, NH, OH. Disk radii 2.8, 4, 4, 5.1, 4 Å.
Launch centers at 4 Å except 5.2 for the two diatoms. Canonical
classical inner arms via the existing H/O sampler and radial Morse
rejection for NH, isotropic with thermal internal momenta. Inner
radii H2 1.10, NH 1.35, OH 1.30 Å. Correct rounded momenta to
exact fragment totals and subtract the initial kick. Estimate
pi bmax^2 sqrt(8 kT/(pi mu)) times hit fraction, in Å^3/fs times
1e-9 with the repository mass conversion. Report outer 0.25 Å hits.

For j=0 use six-dimensional free flux in equal-mass orthonormal
Jacobi coordinates (r1-r2)/sqrt(2), (r1+r2-2r3)/sqrt(6).
Draw isotropic velocity direction, E ~ Gamma(7/2,kT), independent
uniform transverse five-ball of radius B=5 Å (b^5 uniform).
Start at the earliest incoming crossing of a 2.55 Å pair sphere
on the free line, before any force. Lines missing all three are
analytic misses. Keep out-of-box launches as unresolved. Count
any one energetically bound N2 plus separated outgoing atom once,
including a stretched pair within force support if internal energy
is negative. Three free mutually receding atoms outside support
are a miss. Use the event estimator
(3 sqrt(3)/6) (8 pi^2/15) B^5 sqrt(2 kT/m_N) Gamma(7/2)/Gamma(3)
times fraction times 1e-33 (Å^6/fs). The COM Jacobian is 3^(3/2)
and unordered triples give 1/3!. Report cumulative results through
3, 4, 5 Å and outer 0.25 Å hits. A finite aperture cannot exclude
delayed encounters beyond it. Flag any outer hits as a tail warning.
Do not apply this k3 to non-N colliders.

Use the mixed integer driver in the 26 Å cube, guard on, 2048-phase
segments, 5000 fs rounded up to eight phases. Check no cross stencil
at entry, exact momentum, phase work, Python endpoints, peak correction
<=0.1 eV. Use separated receding products (box.outgoing at 4 Å or
5.2 Å for OH + NH), isolated graph components for binary channels.
Keep exchange, alternatives, guard and deadline separate. No credit
for graph touches. No relaunching exceptions as new seeds.

For each rate give point ratio to target, 95% Wilson limits, plus
upper limit treating all unresolved as successes. Gate the central
estimate on [1/3,3] inclusive. Separately require the whole interval
including unresolved upper inside for a secure pass. Lower >3 is clear
excess, worst upper <1/3 clear deficit, overlaps indeterminate.
Intervals cover sampling within aperture only. Require all six secure
passes and no unresolved aperture warning for an overall pass.
Record defects and a PROPOSAL for excesses, never implement a new law.

## Panel budget and tests

Regenerate the twelve RM-36g law-30 draws with original recipe, seeds,
bath, audits, panel grouping 0–3, 4–7, 8–11 and all three read times.
Compare the four historical candidate tables bytewise. Use only
RM-36g profile/precursor (5 fs retained isolated NH and N2 spells,
50 fs bounded lookback, strict flag) and mixed_no_core.events /
accounting (existing NO episode returns, endpoints and gaps).
Report gross labels separately from stock changes. Close per draw
16 - free N = 2(N2 - 8) + NH + NO + other bound N at each read.
Break down surviving labels where available, keep unmatched inventory.
Count N2 partner exchanges as zero net loss. Never add a NO ending
again as an independent sink on top of an N2 start. Compare measured
pair-time to the frozen rates where applicable. No causal or asymptotic
rate inference from repeated graph events. Preserve existing panel gate.

Use Grok OF fixtures for B4, B7 and E5 on unmodified code, then each
single mutant separately in scratch. Require baseline pass and a
behavioral failure for each change. No source pin as the kill criterion.
