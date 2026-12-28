# XB-13 | The walker can pay in a bound three-site model

[Registration](2026-12-28_massive_walker_REGISTRATION.md) ·
[Contract](../docs/contracts/CONTRACT_MassiveWalker_v0.1.md) ·
[Runner](../experiments/massive_walker.py)

Registration SHA-256 bf3e941065fa76fa19c305343ef5d8dc1e5905c59f02f68a1a113b1a82083632.
Forecast JSON with LF SHA-256 2e7f60d73880356e5d9d73b1a599ace1dc5b9e1af284bd2ecd932a95398808e0.

**Funding PASS (2/2). Forecast PASS (2/2).** Both packets completed
240 steps without support work. Each paid for its own excess field,
sent energy through both squares and slowed down. The largest
relative errors were 0.094% for tapered loss and 2.19% for the
change in angular frequency. This is a constructive example for a
confined packet with an internal register. Whether an extended
freely moving quantum walk has a comparable law remains open.

## Registered comparisons

Energy loss is in physical units per tick. Angular frequencies and
their changes are in radians per tick. All errors are absolute
differences divided by the magnitude of the prediction.

| Guide n | Predicted loss | Measured loss | Error | Predicted drift | Measured drift | Error | Funding | Forecast |
|---|---:|---:|---:|---:|---:|---:|---|---|
| 11 | 2.449098900e−9 | 2.450410557e−9 | 0.05356% | −0.002358116670 | −0.002306576828 | 2.18564% | PASS | PASS |
| 14 | 1.227168075e−9 | 1.228317949e−9 | 0.09370% | −0.000880594296 | −0.000876420207 | 0.47401% | PASS | PASS |

| n | Early forecast | Measured | Error | Late forecast | Measured | Error |
|---|---:|---:|---:|---:|---:|---:|
| 11 | 0.173173038 | 0.172964141 | 0.12063% | 0.170814921 | 0.170657564 | 0.09212% |
| 14 | 0.137181610 | 0.137064619 | 0.08528% | 0.136301015 | 0.136188199 | 0.08277% |

Loss had to be positive and within 15%. Both frequencies had to
agree within 2%, and drift had to be negative and within 25%.
Loss averages all 240 signed changes of internal energy. The two
overlapping frequency windows are 1–160 and 81–240, measuring
the angle between consecutive density vectors, independent of the
rotation code. All three means use normalized midpoint sine-fourth
weights. There were no discarded bins. The maximum turn was
0.181319775, below pi/16. Across all eight new runs max 2H was
3.45023e−6, below 1e−4. All closure checks passed.

## Where the energy went

The following accounts are **fractions of the initial mechanical
energy** g²=1/65536. The support-work column is exactly zero.

| n | k at 240 | H at 240 | Support work | Outside 8 | Outside 16 | Between cuts | Debits / credits |
|---|---:|---:|---:|---:|---:|---:|---:|
| 11 | 0.891717219 | 0.108282781 | 0 | 0.036525654 | 0.033647451 | 0.002878203 | 150 / 90 |
| 14 | 0.963029692 | 0.036970308 | 0 | 0.018290417 | 0.017014562 | 0.001275855 | 146 / 94 |

By tick 240, 3.365% and 1.701% of launch energy had crossed
the outer square, net of any returning flux. The cuts count overlapping energy. The raw endpoint
loss rates were 6.884433834e−9 and 2.350508883e−9. Both substantially
exceed the outgoing forecasts. For n=14 the walker even gained
energy from tick 120 (0.922071531) to 240 (0.963029692) as the
exterior beyond 16 grew from 0.007280730 to 0.017014562. A field
can return stored energy locally while a wave keeps travelling out.

The endpoint discrepancy is largely explained by the longitudinal
field. The supplementary infinite-plane calculation below puts
0.068616362 and 0.016820938 in it at tick 240, leaving 0.039666419
and 0.020149370 in the transverse shadow. The weighted changes of
that transverse part alone were 2.439037714e−9 and 1.222811621e−9
in physical units per tick. This split uses reconstructed charge
after the run. It never changes the scored observable. Neither
a finite cut nor the transverse shadow alone measures asymptotic
power. The rate test concerns the tapered mechanical loss.

## How the forecast was made

The new source is a bound single quantum state with two channels at
a pivot and one on each of two leaves. Two orthogonal two-port
rotations move its Born weights. At fixed internal energy the motion
is unitary. A finite internal account pays the actual electric work.
The guide changes no energy. An immobile constraint takes momentum.
This changes the matter law in [XB-12](2026-12-28_walk_reaction.md).
Neither the obstruction for the original Grover packet nor the
negative result for its proposed damping observable is overturned.

The launch has p=(1−cos phi,1−sin phi)/4 on the leaves, with phi=0.
At angular advance w the actual differences of these probabilities
are in quadrature with peak sin(w/2)/2 on each link. For a steady
tone the cross term in the outgoing spectral integral is odd under
inversion of both wave numbers. Thus the registered outgoing
power, in physical energy per tick with g=1/256, is

    P = 2 g² [sin(w/2)/2]² F(w)
    F = sin(w) / [4 AGM(1, 1−4 sin²(w/2))].

This uses peak current and the low branch of the [XB-9g lattice
law](2026-12-28_walk_radiate9g.md). The unloaded powers were
2.8664333594e−9 and 1.3902685486e−9. The independent 256-panel
extended-source shell differed by 0 and 1.11e−16 relative, within
1e−10. At small w the power approaches g² w³/32. We did not fit
an exponent or feed that power into the evolving packet. The
unscored predictions including the change in L were 2.460980600e−9
and 1.233570737e−9 per tick.

For the phase forecast the temporary electric energy also matters.
The final charge is a pair of point differences with signed
displacements x=(1−cos phi)/4 and y=−sin phi/4. On the infinite
square grid each diagonal of the longitudinal link projector is
1/2 by symmetry and trace. The resistance between the two leaf sites
equals 2/pi. For example, integrating the Fourier resistance
2(1−cos(k_x−k_y))/(4−2cos k_x−2cos k_y) over one Brillouin zone
with unit normalized measure gives the mean of |sin u| after
u=(k_x−k_y)/2 and integration over the other rotated coordinate.
Polarizing the two unit link differences gives off-diagonal
(1/2+1/2−2/pi)/2. Hence in units g² the Coulomb energy is

    L=(x²+y²)/4 + (1/2−1/pi)xy.

Start predicted cumulative radiation R at zero. Compute the coin
from 1−R−L each tick and increment R by P/g². This is a slowly
varying carrier approximation with a static longitudinal correction.
It neglects reactive transverse storage and transients. It is the
combination of that approximation with this particular energy-sensitive
guide that predicts a change in frequency.

[TM](../docs/reviews/REVIEW_XB8b_XB9b_Gemini_TM_2026-12-27.md)
motivated a declared angle ceiling of pi/16. Here n controls the
hopping angle, not the magnetic flux denominator of the old walk.
[TQ](../docs/reviews/REVIEW_PR124_Gemini_TQ_2026-12-28.md)
motivated the full zero guard including the controls and smooth
weights. The maximum causal extent is 1+240=241. A half-width of
244 leaves the two guard cells plus a spare. The omitted exterior
is zero by locality. No taper changes a current in the dynamics.

## Controls and accounting

All six new controls completed 240 transitions. In neutral mode the
mobile current vanished. In frozen mode the mobile current was nonzero
and the impressed clamp cancelled it. Both modes gave exactly zero
fields, zero work and k=1. The supported packets had k=1 at every
tick. Their support paid 0.049992737070 and 0.076280685329 in units
g². The work-based loss field in the runner's powered JSON is a
weighted **support** debit. The mechanical endpoint rates in both
powered controls are zero. Every control matched the closed-form
unloaded amplitudes at every height. Live amplitudes, probabilities
and mobile transfers all first departed from that solution on tick 3.

| Compatibility sector | Heights | Original ON ledger SHA-256 reproduced |
|---|---:|---|
| q=16, frame A | 125 | 9180e0ae7c07bd54291963ca0ac284538b55d6e92626c1a8bd27d3b6ae2b8f90 |
| q=32, frame A | 125 | 659629c7fdbe6c0eb59b691090434f146b89b7b5b9e7bd20f27904a1350ef0c8 |

These are [XB-9](2026-12-27_walk_radiate9.md) energy transcripts
in the old supported sector with its own amplitude ring. The new
sector uses only integer and rational accounts. The two controls
establish backwards reproduction on the original state space.
They do not imply that the new two-bond packet is a Grover limit.

The new digests include, after each of 240 steps, the tick, squared
norm scale, four spinor coefficients, mobile and total current pairs,
k, supply, H, W, the two outside accounts, then doubled packet, field
and mount momenta. Each scalar is Python hex followed by LF. This
identifies the recorded accounts, not every field value. Each old
digest covers K, real overlap, H, support and total with the old
decimal-vector encoding from genesis through height 124.

| n | Sector | SHA-256 |
|---|---|---|
| 11 | live | 164acdfb56aea8fc61b5cc9570bad79aaef2c6649a4b041e223e779450e503fc |
| 11 | neutral | 3090a3791ca819838583b99727e77d223d945c0c93bef82fc32187d6c23ddd6a |
| 11 | frozen | 9a8f59d91723155f34654528e4f5d7efc89919c92f0ca434ca6344a11566cd9e |
| 11 | powered | 6cb2aca800c7284d38ea3cd4960bc3086e788bf19cdb40c3dff2e9220e9fe7b8 |
| 14 | live | 7fd06f40f71835ad98e61d7bafa114c1e97ec4371d493986e16e377f9652d474 |
| 14 | neutral | 2b3024c6d847333d41e1656c3daa0956b3ddc8d729d9d59a30782b0d01f8fc7c |
| 14 | frozen | 9c43ee1f3a83a01551fded27139f88f8e02de3169fa3c025e9a36bf882e6c93e |
| 14 | powered | 76ab5fa57ece75b2fa4f3edadee3c1442699559877221e1c25d6872be4080576 |

## What was checked independently

The local rule updates the electric field, the magnetic field and
the mechanical balance with integer numerators. It never consults
a global deficit. At both cuts we sum signed Poynting transport
and recompute the energy inside. Their sum must equal the same
whole-field energy each tick. The annular storage matches the
difference of the two transport accounts. We advance momentum by
the local Lorentz impulse identity. Whole-grid shadow and momentum
are recomputed directly at 0,40,80,120,160,200,240. The new tests
also do that on every step through 21. These are exact equalities.
The fitted numbers, trigonometry and AGM use copies outside the law.

As a supplementary check, [an independent calculation](../tests/test_massive_green.py)
rotates the density vector directly and eliminates the grid from the
feedback equation. It uses XB-12's path counts for the two-link
response on the plane. If A is nearest-neighbour adjacency, then

    P_0=0, P_1=1, P_(l+1)=(4+A)P_l−16P_(l−1)
    Q_0=0, Q_l=4 Q_(l−1)+P_l.

P_l/4^l acts on the curl of an impulse to give its magnetic field
at lag l. Q_l/4^l integrates that field. The coefficient of A^r from
the origin to (x,y) is the product of the binomials for r independent
sign steps ending at x+y and x−y. Convolving these kernels with
the reconstructed transfers recovers both terminal interiors.
Subtract each from the independent total work to get the exterior.
This path uses neither the time-integrated contour code nor the
production spinor update. It checks the feedback with exact fractions
through tick 22 in tests, including the two exact exteriors there.
The reconstructed histories match all 18 printed nonzero-time
mechanical checkpoints to 12 decimal places, both debit/credit
counts and the loss, two frequencies and drift within 1e−12 relative.
All four terminal exterior values matched within 1e−13 relative.
These comparisons do not assert bitwise equality of entire meshes.

## Reproduction

Base 852717b4d4b0bf05739ad3aeabf5baddc81f8b31. Python 3.12.16,
NumPy 2.3.5, pytest 9.2.0. From the repository root use

    export PYTHONPATH=src:. OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 PYTEST_DISABLE_PLUGIN_AUTOLOAD=1
    python3 -u experiments/massive_walker.py forecast
    python3 -u experiments/massive_walker.py all
    python3 -u tests/test_massive_green.py
    python3 -u tests/massive_walker_mutants.py
    python3 -m pytest -q --tb=short tests/test_massive_walker.py tests/test_massive_green.py tests/test_walk_reaction.py tests/test_dipole_recoil.py tests/test_reaction_forecast.py tests/test_reaction_green.py tests/test_walk_radiate9.py tests/test_walk_radiate9_oracle.py tests/test_far_spectrum.py

For concurrency I used separate invocations in place of all. Use
legacy 16 and legacy 32, then for each n use n live and n neutral
frozen powered as the runner arguments. The separate jobs print
the same forecast and compare with the same analytic free ray.
The reported combined verdict uses the registered conjunctions.
No Git write, earlier registration edit or IBM service was involved.
The Git clone failed certificate verification. I used the prescribed
GitHub archive with verification enabled and checked its commit
comment. Its SHA-256 was
94be8fc1fdcf985a04536a330a3913307c42ba078e6d68ce798308c339969cce.

The registration hash was posted in the task chat before forecast,
tests or trajectories. It has no independent timestamp. The forecast
and compatibility functions ran before the new observation and
scoring functions were appended. Those initial functions stayed
unchanged. The first short grid check failed when NumPy padding
introduced fixed-width scalars at tick 17. Explicit zero-filled
object arrays and a centre copy preserve unbounded integers.
I repeated the check for all eight cases through tick 20 and started
the full runs with this repair. A synthetic overdraw test first
violated Gauss's law before reaching the target rejection. I changed
that test to use equal and opposite magnetic faces. Neither repair
changed a parameter, gate, window or completed trajectory.

The [17-test file](../tests/test_massive_walker.py) passed unmodified.
All 18 isolated changes in the [mutation script](../tests/massive_walker_mutants.py)
failed at least one test when the entire file ran in a fresh process.
They include a conservative unloaded coin, reversed handedness,
omitted refunds and altered guide, current, force and flux terms.
The handoff includes every diff, command, failure and stream hash.
The two supplementary path-count tests ran separately from mutation
testing. All 121 tests in the focused regression set passed, including XB-9,
XB-9g and XB-12 cases. The repository-wide suite was outside this run.
