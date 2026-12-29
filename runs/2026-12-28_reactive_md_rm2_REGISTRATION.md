# RM-2 | ReactiveMD v0.2 | OA | 2026-12-28

Prospective local registration. Base 2864ae48a46026c9decdc298adcf6996fdba89e1.
Freeze this file by SHA-256 before executing the kernel, targets, controls
or tests. No unpublished runs used. RM-1 is prior information. No re-fit,
seed replacement, burn-in change, gate widening or rescue by a diagnostic.
A missing or nonfinite required result fails. All G1–G5 must pass.

## Model fixed in advance

H,O masses and dt as v0.1. Position Q=2^32 per Å, energy U in 2^-59 eV.
Use the same Morse parameters, 0.005 Å cubic Hermite segments in radius
for unswitched Morse factors, quintic switches at old endpoints and the
same ramp and c. Use 96 internal fractional bits. Smoothly screen H-H
attraction, repulsion and coordination by shared O with product factor
Π(1−W_iO W_jO), fading this screening in with a quintic from 1 to 1.35 Å
H-H distance. Add 4.37/2 eV times W_OH1 W_OH2 (C+0.25038)^2 per H-O-H,
C=4R(a·b)/[(a²+R)(b²+R)], R=0.96966², a,b the OH vectors in Å.
Angle centre and stiffness are calibration from 104.5° and the 1595
bend via the isolated-angle inverse mass. They are not blind predictions.
Kick on the first end of d=X_i−X_j is U(d−e)−U(d+e) per axis e
(independent edges, all dependent terms updated), opposite on second.

## Water, drift and identities

G1. Isolated water in a 16 Å periodic box, O at box centre, H offsets
(x,±y,0). Minimize integer U from (0.7,0.7) and (0.45,0.90) Å by
8-neighbour pattern descent starting at 1/16 Å, halving on stasis down
through one position unit. Ties stay put or choose smallest (x,y)
among strict improvements with equal U. Both angles 2 atan2(y,x) within
1° of 104.5°, both radii within 0.03 Å of 0.958, both energies below
the linear arrangement at 0.96966 Å. This is a local minimum test.

G2. At first minimum, central Cartesian energy Hessian (diagonal
three-point, off-diagonal four corners, h=2^-12 Å), mass weight with
M/1024, symmetric eigensolve. Require six rigid |signed frequencies| <20
cm^-1 and three positive modes. Assign increasing frequency to bend,
symmetric, antisymmetric. Confirm assignment by largest absolute linear
change among angle in rad times equilibrium r, (r1+r2)/sqrt(2),
(r1−r2)/sqrt(2) on each mass-unweighted eigenvector. Each mode within
3% of respectively 1595,3657,3756 cm^-1. Isolated OH sets both stretches,
their kinetic coupling splits them. A few percent allows harmonic versus
fundamental shifts and absent stretch cross terms, still testing each mode.

G3. Use all integer-time cross energies E=U/2^59+Σ P⁻·P⁺/(2M 2^60)
at t=0..65535, no thermostat. (a) From first water minimum add
(0.004,0.002,0) Å to first H only, zero incoming momenta. Require
max−min ≤0.00001 eV and |mean last 8192 − mean first 8192| ≤0.000001 eV.
Also report largest Hann FFT peaks of the three G2 internal coordinates
(angle 800–2400, sums and differences 3000–4500 cm^-1) as diagnostics.
(b) Hot 16 H in 15 Å, four dimers plus eight singles. First 12 sites
of lexicographic {2,7,12}³, first four also get a partner +0.74144 Å
along x. In site then partner order use Python Random(581), 48 consecutive
randint(−70000000,70000000) momenta in old units, remove component means
by integer floor and put remainder correction on atom zero, scale by 4096.
Require span ≤0.10 eV and first/last mean difference as above ≤0.010 eV.
Bands allow finite-step oscillations and are tighter for the small signal.
Compare old H kernel on identical initial physical scales, descriptive only.
Nearest lattice rounding for all coordinates, ties even.

G4. Both new trajectories preserve species and total momentum every tick
and undo the first 256 ticks bit exactly. Reject if an observed energy
increment exceeds the contract's drift bound.

## RM-1 diagnosis and mass action

Hypothesis: outside-window interactions carry potential energy missed by
the ideal equation. Their contribution and extra-partner bond weakening
can differ. At fixed N=128, total P=0, E=40 eV, sample configuration
weights (E−U)^(3(N−1)/2−1) for U<E, zero otherwise. This integrates out
classical continuous momenta. Off-ledger Metropolis-Hastings (MH) tests
equilibrium independently of slow three-body kinetics. It does not test
time to equilibrium. Use the actual integer potentials on their own grids.

At L=30 Å compare v0.1, full v0.2, and four v0.2 counterfactuals:
delete direct V_R,V_A only in shell [1.10,1.70) Å, delete only shell W,
delete both, or double c everywhere. Former two and joint deletion form
a factorial control. The shell cuts are diagnostic discontinuities only.
Doubling c changes bond order alone without allowing unrestricted b=1
polymerization. At L=256 Å use full v0.2. Low density suppresses third
partners and lower fixed-E equilibrium temperature should suppress
shoulder relative to deep well. No post hoc choice of ideal regime.

Six independent chains per arm, seeds 8100+100a+j (a=0..6 in the order
legacy, full, noV, noW, neither, double, dilute, j=0..5). Even j all
singles, odd j 64 dimers of length 0.74144 Å. Centres on a separated grid.
240000 proposals per chain. Discard first 48000, sample every 64 thereafter,
including rejections. Uniform random atom relocation, half uniform box,
half uniform integer cube of half-width floor(1.7 Q) about a random
other atom. Include the exact mixture proposal density ratio (count
*all* covering cubes) and use log acceptance. Equal-weight chain means,
SE=sample SD of six means / sqrt(6). Record start split and acceptance.

Use v0.1 bond graph criteria (inner distance, B>1/2), count exactly
two-atom components. Predict n via n=(N−2n)^2 I/(2L³), I the 4πr²
Boltzmann integral inside 1.10 Å, E=1.5(N−1)kT+n u, u its weighted
mean PE. Use v0.2 isolated pair, 11000 midpoint radii, k=8.617333262e-5
eV/K, bisection in 300..100000 K. For legacy also give RM-1 predictor.
G5. Dilute mean count within 5% and mean T=(E−U)/[1.5(N−1)k]
within 3% of ideal. Additionally require count SE ≤1.5% of prediction
and absolute difference of start-group means ≤4% of prediction.
These thresholds seek improvement on the reported 8–14% misses while
allowing finite-N and finite-sampling effects.

Diagnostics, no additional gates. Decompose count error at fixed E into
kinetic, dimer-energy, short non-dimer and outer-shell contributions in
ideal dimer units. Report larger clusters. Call a contrast resolved only
above three combined chain SE (descriptive, no familywise inference).
Compare old equilibrium with RM-1 and new, each deletion and double-c
with full. Distinguish the cost of missing PE from causal changes on
deletion. Report incomplete mixing or clustering even if gates pass.
