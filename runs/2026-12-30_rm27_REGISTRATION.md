# RM-27 | CC | CO + OH → CO₂ + H | 30 December 2026

Local SHA-256 registration on f429d0f95e4fa380fa213f0b8a350442af391db9.
No law 18 statics, forces, launches or trajectories have run. RM-15 and
RM-23/24 are independent, previously registered controls. Algebra to
convert constants and set the geometry and depth parameters precedes
this freeze. No adjustment using rates, trajectories, barriers or HOCO data.

**Prediction.** The calibrated isolated statics should recover their
inputs. I predict FAIL high at 1500 K. An attractive, almost collinear
approach can access the OCO stabilization without a distinct entrance
saddle. Classical motion without tunnelling or protected zero point
and a single simplified surface are especially questionable for the
HOCO intermediate. Expect brief contacts as well as some longer
residence. Measure even if there are no retained products.

## Fixed model

CARBON, law 18, 0x434D0011, st-chem-v17. Use the law 15 H/O/N masses,
parameters, Hermite knots, clock, energy and update conventions. Add
C=3, 12288/1024 u. Static Morse inputs (eV, Å, cm⁻¹, inner/outer Å)
from diatomics only, with the same kind of quintic compact cutoffs.

    CH   3.643156400   1.1199    2858.5       1.40 1.90
    CO  11.245021420   1.128323  2169.81358   1.50 2.00
    CN   7.851834      1.17182   2068.59      1.50 2.00
    CC   6.359316      1.24253   1854.71      1.60 2.00

Per edge with switched repulsion R and attraction A take R − A²/S,
S the norm of all attractions incident on either endpoint, self once.
Differentiate all such contributions. Form individual shares A/S,
their squares and products in Q40, nearest ties even. Ignore identically
inactive edges. Add just one symmetric term per unordered O–C–O,
B W₁ W₂ cos θ, W=t(2−t), t=min(1,A/A₀), B=12.928893272 eV,
A₀=44.192422881 eV. Differentiate both weights and the angle.
A₀ and B solve for r=1.1600 Å and atomization well 16.8780386 eV,
at θ=π. They do not encode the reaction energy profile. Q32 lengths
via integer square root. Kicks in Q28, round individual edge and
three-body contributions separately. Use the law 15 Hermite floors,
nearest even for all other gradient divisions. Check exact momentum
and endpoint energy. Native accelerator on isolated launches only.
Verify against integer Python. No thermostat or electronic labels in state.

Report isolated CO equilibrium, well and harmonic wavenumber from the
integer potential (central curvature h=0.0005 and 0.001 Å, ledger masses).
Search CO₂ arm lengths and angle, check asymmetric and angular stability
and report atomization and CO + O well gaps. Reference De estimates
add zero point to ATcT D0, using ωe/2−ωexe/4 for diatomics and
7.24 kcal/mol for CO₂. These checks do not select the rate model.

## Fixed experiment

Independent canonical ensembles, T in K. Take (1000,8000), (1500,24000),
(2000,8000) as (T,N). Indices i=0..N−1, Python random.Random with seed
27020261230*10**7 + 1000*T + i. No pilot, early stopping, postselection
or reweighting. C,O | O,H in the 4096 Å box, COM launch separation and
impact disk radius both 4.1 Å. Uniform b² and azimuth. This clears even
the two maximal inward offsets at launch for each specific cross pair.
Incident E/kT from minus two independent log(1−U) draws. Rejection
sample each diatom within its inner radius from uniform volume times
exp(−V/kT), random orientation, independent relative Cartesian Gaussian
velocities with variance kT/μ in consistent units. Project total momentum
to zero, round to the ledger and stagger by minus J. Classical RM-15
measure including rotation and vibration, no vibrational ZPE injection.
Eight fine steps per coarse step.

At every tick including launch, a link forms at r < inner and clears
at r ≥ outer. Contact starts at any original cross distance ≤2 Å.
Score success only after both CO links alone persist with H farther
than 2.2 Å from all other atoms for ceil(150 fs/dt) consecutive intervals.
A separated CO and OH in either pairing alone with all cross distances
>4.1 Å and receding fragment centers is a miss. Stop at floor(1200 fs/dt)
ticks after contact, or triple this count from launch if never in contact.
Check success and miss before the limits. Unresolved cases and guard
misses contribute zero and stay in N. Show all-unresolved-as-success
sensitivity and counts by impact. Abort on numerical errors. No deletion.

Define a HOCO episode by exactly two CO and one OH link, either oxygen,
without another link. Record occupied ticks, spell count and first and
longest continuous durations. Report first-spell distribution with
right censoring when that same spell is still running at termination,
and separate brief contact from residence ≥50 fs. This geometric proxy
does not identify a stationary complex, isomer or experimental lifetime.

Rate = π(4.1 Å)² × sqrt(8 kT/(πμ)) in Å/fs × 1e−9 × hits/N × f(T),
cm³ molecule⁻¹ s⁻¹. μ is the fragment reduced mass. Single reactive
doublet sheet with f(T)=1/[1+exp(−139.2×1.4387768775/T)] applied once,
following Li et al., JCP 136, 041103 (2012), Eq. 2,
https://doi.org/10.1063/1.3680256 . No further multiplicity or ZPE cut.
Show binomial Wilson 95% sampling intervals at each temperature.
Evaluated binary low-pressure reference in the same units, exactly as in
the publisher abstract of Joshi & Wang, IJCK 38, 57–73 (2006),
https://onlinelibrary.wiley.com/doi/10.1002/kin.20137 (120–2500 K,
P/bar < 9e−17 T^5.9 exp(520/T)),

    k₁b,₀ = 1.17e−19 T^2.053 exp(+139/T) + 9.56e−12 T^(−0.664) exp(−167/T).

**Only gate.** PASS iff the 1500 K point estimate divided by k₁b,₀ is
in [1/3, 3] inclusive. No other row, confidence bound, lifetime,
alternative denominator or control changes the decision.
