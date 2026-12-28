# XB-9f | Energy from a tapered replay of the turning walker reaches all three far detectors

**PASS under the [frozen registration](2026-12-28_walk_radiate9f_REGISTRATION.md),
zero misses.** Across 64 cells the measured energy delay was 132.05 to
132.10 ticks against a forecast of 133.25. The outer square passed
99.999481% of the inner square's signed energy. The tiny difference
remained in the annulus. A matched drive without the changing spatial
pattern produced about 0.109% as much carrier-band magnetic power at
the probes. The experiment supports finite-distance radiation from the
tapered one-way current. It does not show mechanical damping, radiation
reaction, a uniquely cyclotron mechanism or asymptotic steady power.
XB-9c and XB-9e remain FAIL. XB-9d remains INVALID.

## Energy arriving over transitions 1 through 768

The signed fluence I is the sum over all sides and ticks. The three
mobile charges are m/512. Every number shown is rounded after scoring.

| R | I at m=1 | I at m=3 | I at m=4 | I/q² for all m | I/(8R) at m=4 |
|---:|---:|---:|---:|---:|---:|
| 144 | 3.330118851e−7 | 2.997106966e−6 | 5.328190162e−6 | 0.08729706761 | 4.625165071e−9 |
| 176 | 3.330113784e−7 | 2.997102406e−6 | 5.328182054e−6 | 0.08729693478 | 3.784220209e−9 |
| 208 | 3.330101567e−7 | 2.997091411e−6 | 5.328162508e−6 | 0.08729661453 | 3.202020738e−9 |

All 36 side integrals were positive. The minimum was 8.216913032e−8
on the north side at R=144, m=1. The minimum I/q² was 0.0872966
against a strict floor of 0.005. At fixed radius the three ratios
were exactly equal before rounding. This confirms homogeneity of a
linear receiver driven by one orbit. The near-constant total means
the average per unit perimeter falls as 1/R. It does not imply uniform
intensity along a square or independence of the three trials.

| Annulus | Final minus initial H at m=4 | Fraction of inner I, all loads | Work | Balance residual |
|---|---:|---:|---:|---:|
| 144 to 176 | +8.107193610e−12 | 1.521566116e−6 | 0 | 0 |
| 176 to 208 | +1.954635983e−11 | 3.668485729e−6 | 0 | 0 |
| 144 to 208 | +2.765355344e−11 | 5.190046264e−6 | 0 | 0 |

Both the signed flux difference and independently measured storage
change were at most **0.000519005%** of inner I. Limits were 1% for
the difference and strictly below 0.5% for storage. At m=4, global
field energy at release was 5.329015836e−6. The three final square
energies were 8.256746661e−10, 8.337818598e−10 and 8.533282196e−10.
As an additional description, the outer fluence was 99.9840% of the
release energy. All source links and their endpoint charges were
inside the innermost cut for the moving, mean and gradient histories.

## Flight time and carrier content

The following are differences of magnetic-energy centroids across
the complete window. They coincide across the three moving loads.
The positive delay is unwrapped in time. It is not a first-arrival
measurement. The axial dispersion gives k=0.6451086 radians/cell,
v_g=0.48028533 cell/tick. The maximum relative miss was **0.907%**
against 8%. All measured centroids arrived a little earlier than the
monochromatic prediction. The pulse has finite bandwidth.

| Pair | Predicted ticks | East | North | West | South |
|---|---:|---:|---:|---:|---:|
| 144 to 176 | 66.6271 | 66.0336 | 66.0508 | 66.0426 | 66.0267 |
| 176 to 208 | 66.6271 | 66.0319 | 66.0510 | 66.0424 | 66.0230 |
| 144 to 208 | 133.2541 | 132.0655 | 132.1019 | 132.0849 | 132.0497 |

Band measurements pool four shared magnetic probes. They are not
fractions of the total Poynting energy. Bins 36..68 on a padded
1024-point grid and their negative partners cover the registered
band. The moving fraction had to reach 50%. At m=4 the matched mean
had to carry at most 25% of the moving absolute band power.

| R | Moving fraction | Moving band at m=4 | Mean band | Mean / moving |
|---:|---:|---:|---:|---:|
| 144 | 88.40229% | 3.867522880e−8 | 4.213751588e−11 | 0.1089522% |
| 176 | 88.40112% | 3.164255904e−8 | 3.447541254e−11 | 0.1089527% |
| 208 | 88.40078% | 2.677411250e−8 | 2.916929836e−11 | 0.1089459% |

The mean control retained about 9.25% of the total moving fluence,
despite carrying only about 0.109% as much probe power in the band.
Its integrated current matched the moving history exactly link by
link. This control still drives a pulse, so a ratio of powers cannot
be interpreted as an additive share uniquely due to turning. The
older XB-9d band ratio used a different waveform, estimator and band.

The static control held H=7996375/4294967296 and max |E_i|/2=159/131072.
The gradient null left central charge 1/128 and H=1/131072. Both had
zero magnetic field and exactly zero side flux throughout. The worst
moving-load bound 2H was 1.262673182e−5. The matched mean reached
4.392272590e−6. The null peaked at 1/65536. All are below 1e−4.

## Why XB-9e could not answer this question

In [XB-9e](2026-12-27_walk_radiate9e.md) the 20-site ring started
abruptly in an equilibrium field. For q=4, from slice 160 to 240,
the R=22 square passed 1.000434825 and R=38 passed 1.064718375
in corrected field-energy units. The exact local account reads

    I22 − I38 = H_ann(240) − H_ann(160) + W_ann.

The measured work was zero. The stored energy fell by 0.064283550,
6.4256% of the inner total. R=30..38 supplied 0.048715635, about
75.8% of that drop. Even the unsubtracted account fell by 0.065336951.
The outer excess was 0.048054071 in the first 40 ticks and 0.016229480
in the next 40. Outgoing energy already inside the shell at the start
can make the outer integral larger even for lossless outward travel.

There is no unique reactive-energy measurement here. A time-periodic
reactive field would have equal endpoints four periods apart. Subtracting
the pinned electrostatic field leaves both reactive changes and travelling
waves. The abrupt start of a circulating mean plus a rotating pattern
can launch a front with a long dispersive tail. The declining excess
is consistent with that explanation. It does not identify the cause.
At period 20 the axial wavelength is 9.873 cells. The old cuts were
only 2.23, 3.04 and 3.85 wavelengths out. A centre-to-outer-corner
estimate is about 112 ticks at the axial speed, leaving just over two
periods before scoring began. A phase lag modulo 20 cannot time a packet.

## What changed in XB-9f

I restored the one-way XB-9c walker and used all 79 exact crossings
through a local, rational observer. The walker runs on the original
integer law. Only the impressed current gets a quartic taper, zero
with zero slope at the two ends. The observer integrates the signed
excess charge by continuity. Simply tapering both current and density
would introduce a spurious source. When the drive stops, its residual
charge stays in place. The calculation retains its physical field.

The same aggregate crossing on every link, replayed with the same
envelope and fixed spatial pattern, gives the matched mean control.
A separate static field reaches every detector. A gradient-current
null moves charge and deposits energy. Neither can emit under this
stencil. Controls are calculated at q=4/512. The source half-width
is 96 and 87+2 < 96. Already on tick one the mean can use links out
to 87. The largest extent including the static electrodes is 213.
The worst bound with the full coast and padding is 985 < 1024.

The detector squares R=144,176,208 begin at 14.65, 17.91 and 21.17
carrier wavelengths using the longer diagonal wavelength 9.82649.
Even 144 / 14.257 exceeds ten at the low edge of the scored band.
This criterion is measured from the centre. A source link address
can be only 57 cells from the inner boundary. An extra descriptive
check on the stored checkpoint, outside scoring, found 0.01297% of
the tapered sum of absolute link currents outside half-width 8 and
3.843e−8 of it outside 32. Those are amplitude weights, not energy
fractions. No link was discarded.

All cuts see the same transitions 1..768. The initial shell is
empty. The last carrier launched at the centre reaches the far corner
at roughly 79+613 ticks by the axial-speed estimate. The remaining
76 ticks give late energy time to leave. The endpoint test measures
what actually remained, including any residual electrostatic energy.
A small remainder limits net storage bias. It cannot decompose all
intermediate fields or put every Fourier component in the far zone.

## Computation and independent checks

The unit history uses all four real coefficients of each signed link.
The embedding interval is checked per link. The checkpoint is 79
consecutive C-order arrays (axis, row, column), shape (2,180,180),
signed 40-byte little-endian numerators over the printed unit. No
object deserialization is needed. The first 39 transitions reproduce
the XB-9d integer ledger prefix, including launch. The one-way
background and neutralizing density remain fixed in physical units.

While the current flows, each independent receiver advances the
first-order Yee equations. It checks Gauss, charge continuity, net
magnetic flux, work and the reconstruction from accumulated b. For
the coast, write A_t for the sum of b through t and U for the final
integrated current. Then E_t=C* A_t−U. Eliminating E gives the
four-neighbour recurrence in the registration since C C* equals four
times identity minus the adjacency matrix. The update has no remote
reads. Only the intersection of source support with the backward
dependence of the detectors and final squares needs to be calculated.
The active box initially carries empty layers and then shrinks by
at most one layer per tick. The retained sites see the full stencil.

During the coast, total energy is constant by the source-free local
identity. There is no numerical full-domain energy scan on every
coast tick. At each cut the code multiplies actual boundary fields,
then independently reconstructs final face energy with half weight
for shared edges and checks the exact square balance against drive
work. The annular balance and radial agreement thus test related
quantities. No outgoing result was inferred from its neighbour.
The weak regime bound follows from the peak global energy and the
registered norm inequality. The two zero-flux controls use exact
stationarity or compact support and zero b, including a one-step
fixed-point certificate for their free evolution.

A small independent first-order reference keeps its full square.
It agrees on every cardinal sample for 52 ticks and all 12 integrated
side totals. An independent real FFT checks the rational spectral
calculation on synthetic input only. The scientific decisions use
integer or fractional comparisons throughout. All 145 tests selected
by the radiation glob passed, including 16 new ones. During test
development the reference initially violated its own conservative
margin. A second fixture version let NumPy promote a mixed-sign
list of large integers to floats. I enlarged only that test box and
used Python integers throughout its accumulation. The main run
used neither version of the fixture. The early failures are retained.

All 18 isolated substitutions produced their intended test failures.
M01–02 relax the guard or source support, M03–04 change the taper or
matched mean, M05–06 change the recurrence or source sign, M07–09
change edge orientation, shared b or flux scaling, M10–12 change
arrival weighting, delay tolerance or charge scaling, M13–16 change
thresholds or a band edge, M17–18 reverse the null or empty a static
detector. Each runs in memory in a fresh process. A passing clean
counterpart and a specific failure are both required. These checks
do not change the registered verdict.

## Reproduction

The brief at dea7bcf36c66acb94cf5f7c7feb15e74907b630e specifies
experimental base f8d30727eb78858c7890cf6c59139f738e202e5b. Git clone
failed certificate verification. I kept verification enabled and used
the GitHub archive for that base, verified by the ZIP comment.
Its SHA-256 was 168240ae5f69237bd6b1bfd0a7692958fb1ea16559a6979820230c33fcba985e.
The local Git index tracked selected inputs and the new registration.
Its commit 4dc30a54bc74eaf5954666e025d8f513101deefa froze the plan on
28 December at 00:13:38 ET. This is local ordering evidence without
independent timestamping. The native job ran 00:14:06 to 00:17:05 ET.
The receiver job ran 00:17:09 to 00:25:12 ET. No native or receiver rerun.
The registration and three scientific files have the same hashes
before and after the scheduled measurement.

With the handoff files placed at their paths on the experimental base,
run the following in Bash with Python 3.12.16, NumPy 2.3.5 and pytest
9.2.0. Use an absent checkpoint path. The Linux run used four forked
processes, one per independent history. Single-process mode is the
default for machines with less memory. Progress ordering can vary.

~~~bash
export OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1 OMP_NUM_THREADS=1 PYTHONHASHSEED=0 PYTHONPATH=src:. \
  LC_ALL=C.UTF-8 PYTEST_DISABLE_PLUGIN_AUTOLOAD=1
python -u -m simtheory.far_source ../walker.bin
python -u -m experiments.walk_radiate9f ../walker.bin \
  f665da6c17e1484d90c0046ce6766c2c032b4b47e9dad4b77e1cfc90ac3181b1 --jobs 4
python -m pytest -q -rs tests/test_*radiat*.py
for fault in M{01..18}
do
  python -m experiments.walk_radiate9f_mutants "$fault"
done
~~~

Expect exit 1 on each mutant with the named targeted failure. The
registered runner prints the scientific decision. An integrity exception
also returns a nonzero status. The shared-B hashes use increasing
radius, then tick, then ENWS, with one space-separated line of four
decimal integers per sample followed by LF. All samples are aligned
at denominator D_768. The hash of the checkpoint covers the binary
numerators, not their decimal renderings.

    registration 6ef4febfe9856c41f9b86eef15f6e3702e697ae9d223edb7be2e4c8e4686b0fc
    source       18686394f019d6ab1dbcc0e987085de3d7746e61cf00bcba49a3cf36533a48ce
    receiver     0d5e89b9739c2057c3b1af03c0006140856f3131f8b8c1531b74dbd54eff774d
    runner       c7920a447c2cc4dda4333a004e94494ff5ccc84de4056652601056382b833232
    ledger 0..79 51db3cebe1bc7aa8bd21e73275c76af178ed69b81179e07da77d492e21b652f8
    checkpoint   f665da6c17e1484d90c0046ce6766c2c032b4b47e9dad4b77e1cfc90ac3181b1
