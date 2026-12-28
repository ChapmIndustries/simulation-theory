# XB-11b | Transient echoes and Hall reflection on the diagonal slab

**PASS as registered.** E, N, T, A and C all passed on the first execution.
The largest of eight relative echo errors was 3.978×10⁻¹⁴ against
the 10⁻⁵ gate. All 64 signed optical cases passed. Opposite tilts
gave reflected powers differing by as much as 0.700931 on the lattice
while the isotropic continuum predicted equal power. The original
XB-11 failure stands.

MA, 28 December 2026. Base 142ec5ecf7f95e6d93726ffbcd29a4f570aa220b.
[Prospective registration](2026-12-28_stable_echo_REGISTRATION.md),
SHA-256 f63bc864730e11fd269c2dca2b2251260150dea880a2fc4b775630fa4ab2f446.
This is local ordering evidence without independent timestamping. MA
record 007 froze the plan. Record 010 confirmed it alongside the
observer and runner before the first score. Record 011 printed the
optical and continuum predictions before launching the jobs. Its raw
stdout has SHA-256 1f1c977b7d4263dc3e679a38815271f2dacfb5d5dd8747f4b4b04c9d25d9309c. It exited 0 with empty stderr.

## What changed after XB-11

[XB-11](2026-12-28_walker_magnetized_plasma.md) remains **FAIL**.
The two relative errors there were 0.00917379 and 0.01101275. A later
diagnosis on the same observations found large substitution residuals
despite moderate condition numbers. It motivated this new registration.
It did not identify a specific library defect. None of those records
contributes to this score.

Here the two illumination centers move one step in opposite x
directions, to (−3,−2) and (2,0). This changes both the distance to the
interface and the bias seen by each walker. Both patches now count at
both signs of θ and both guides. A small solve residual is mandatory.
The material law, the temporal contour, the source split and the error
norm are unchanged. These changes test whether the repaired measurement
works on fresh data. The old replay remains the more direct isolation
of the solver change.

## T | Eight finite-source echoes

| t | Patch | θ | Tapered norm | Relative L2 | Gate |
|---:|---:|---:|---:|---:|---:|
| 1/8 | A | +π/4 | 0.2199740377 | 2.3650339e-14 | PASS |
| 1/8 | A | −π/4 | 0.2199740377 | 3.2683587e-14 | PASS |
| 1/8 | B | +π/4 | 0.3256796660 | 3.8658024e-14 | PASS |
| 1/8 | B | −π/4 | 0.3256796660 | 3.4714741e-14 | PASS |
| 1/4 | A | +π/4 | 0.1999385624 | 3.5796201e-14 | PASS |
| 1/4 | A | −π/4 | 0.1999385624 | 2.9416282e-14 | PASS |
| 1/4 | B | +π/4 | 0.2669742274 | 3.9777511e-14 | PASS |
| 1/4 | B | −π/4 | 0.2669742274 | 3.6836056e-14 | PASS |

Each prediction uses the measured crossing current. It is conditional,
including for times when the walk switches. All 48 samples enter the
specified tapered comparison. Sources through layer −2 drive the vacuum
incident field. Sources from −1 onward drive a second, slab-present
field. Subtract both from the measured b at −1 and compare with the
inverse transform of the incident spectrum times the independently
matched reflection. The 256-bin contour suppresses a full later period
by exp(−32). Equality of the two displayed norms for some opposite
tilts does not imply identical complex waveforms. For real input the
two projected transient channels are conjugate before numerical error.
The two checks therefore share information.

## N | Numerical acceptance

| System | Count | Max κ₂ | Max relative residual | Max absolute residual |
|---:|---:|---:|---:|---:|
| continuum | 64 | 127.9197 | 3.0070e-16 | 6.4974e-16 |
| interface | 2112 | 28.3909 | 6.0681e-16 | 2.5317e-15 |
| local | 64 | 15.08809 | 5.9158e-16 | 5.9158e-16 |
| optical | 64 | 757.4263 | 2.8911e-15 | 5.1338e-15 |
| slab | 2048 | 29.24874 | 9.9556e-16 | 5.6827e-15 |
| vacuum | 2048 | 27.44567 | 1.0840e-15 | 4.8275e-15 |

Each system uses two least-squares calls, the second for the residual
correction. The periodic residual is evaluated from the three original
bands, including both seam entries. This checks the assembled matrix as
well as the solver. The condition ceiling is 10⁶ for square systems,
10⁸ for the two scaled transition fits. Relative residual ceilings are
10⁻¹⁰ and 10⁻⁸ respectively. The fits must also meet an absolute 10⁻⁸
ceiling in the original units. All 6,400 systems passed. The 4,096 periodic systems
had κ₂ below 30 and relative residuals below 1.09×10⁻¹⁵. The optical
fits had rank 25, local fits rank 4, and all square systems full rank.
The smallest predicted reflection magnitude was 0.12134 (rounded),
well above 10⁻⁶.

## A | Direction, optical reflection and the Hall response

The synthesis uses 96 columns from exact 2D transitions, with no
interior optical model in the fit. The 25 constraints impose harmonic
advance, cancel the eight current components and select vacuum
incidence. A separate four-row fit applies a unit x drive on the first
active layer and measures the ratio p_y/p_x. The fit uses no predicted t.
The phase of this local response and the phase difference of the two
reflections answer different questions.

| Observable | Maximum error | t | ω | Signed bin |
|---:|---:|---:|---:|---:|
| Complex r, relative | 1.222172e-14 | 1/8 | 0.965094 | -16 |
| Power, relative | 2.287059e-14 | 1/8 | 0.965094 | -16 |
| Hall phase, rad | 8.555656e-15 | 1/8 | 0.965094 | 4 |
| Hall phasor, relative | 8.555656e-15 | 1/8 | 0.965094 | 4 |
| Local ratio, relative | 2.080160e-15 | 1/8 | 0.965094 | 36 |
| Local phase, rad | 1.824463e-15 | 1/8 | 0.965094 | 36 |

### From tangential bin to physical angle

Here m is the positive tangential bin, θ=2πm/128. The negative partner
reverses all three angles and has the same two wavenumber corrections.
Angles are measured from (1,1) toward (1,−1). These are oblique Fourier
components of two broadband launches per guide. The sweep reuses the
same records at each tilt.

| ω | m | Wave ° | Ray ° | Continuum ° | Δk | Directional Δk |
|---:|---:|---:|---:|---:|---:|---:|
| 0.754034 | 4 | 5.133972 | 2.921641 | 5.282409 | 0.043480 | 0.002698 |
| 0.754034 | 8 | 10.256851 | 5.994316 | 10.610399 | 0.051397 | 0.010614 |
| 0.754034 | 12 | 15.364110 | 9.385569 | 16.033219 | 0.063990 | 0.023208 |
| 0.754034 | 16 | 20.464989 | 13.297662 | 21.608316 | 0.080333 | 0.039550 |
| 0.754034 | 20 | 25.591614 | 17.988002 | 27.408041 | 0.099050 | 0.058267 |
| 0.754034 | 24 | 30.813013 | 23.787953 | 33.531080 | 0.118209 | 0.077426 |
| 0.754034 | 32 | 42.190253 | 40.354944 | 47.435726 | 0.145788 | 0.105006 |
| 0.754034 | 36 | 49.132989 | 51.795452 | 55.953541 | 0.144287 | 0.103504 |
| 0.965094 | 4 | 3.924692 | 0.794070 | 4.124897 | 0.098296 | 0.003799 |
| 0.965094 | 8 | 7.824054 | 1.627385 | 8.271370 | 0.109606 | 0.015108 |
| 0.965094 | 12 | 11.674768 | 2.543969 | 12.462031 | 0.128165 | 0.033668 |
| 0.965094 | 16 | 15.457451 | 3.598488 | 16.721712 | 0.153538 | 0.059041 |
| 0.965094 | 20 | 19.158471 | 4.864659 | 21.078968 | 0.185103 | 0.090605 |
| 0.965094 | 24 | 22.771786 | 6.448626 | 25.568202 | 0.222029 | 0.127532 |
| 0.965094 | 32 | 29.763783 | 11.310276 | 35.130936 | 0.307250 | 0.212752 |
| 0.965094 | 36 | 33.196608 | 15.267978 | 40.344188 | 0.352058 | 0.257561 |

With δ=θ/2 and X=4 sin²(ω/2), the plane wave has k=(f+δ,f−δ) where
cos f=(1−X)/cos δ. Its ray is parallel to (sin kx,sin ky). The first
correction is the magnitude of k minus the continuum 2ω. The directional
part subtracts the lattice diagonal value at the same ω instead. Only
this latter subtraction isolates the angle dependence of the vacuum
dispersion from its angle-independent offset. The largest absolute wave-to-ray separation
was 18.4535° at ω=0.965094, |m|=32. For +32 the wave normal tilted
29.7638° whereas the energy ray tilted only 11.3103°.

### Corrections at each signed angle

Write H=aI+dR in Cartesian components. Expanding the registered bulk
symbol gives

    h/z + a(1−cos f cos δ) − i d sin δ (cos δ−cos f) = 0.

The last term follows from the relative phase between the two
outgoing links. It changes sign under a mirror at fixed guide, and
vanishes for t=0. The continuum antisymmetric term cancels in the
bulk because both spatial derivatives have the same phase. It still
enters the tangential field at the two interfaces.

The comparison keeps ω, q=θ/√2 and the distance √2 between b[−1]
and b[1] fixed. The continuum uses the positive or decaying normal
root and continuity of b and tangential E at both faces. A different
choice of reference plane changes complex phases. These corrections
include the finite timestep and interface placement as well as spatial
anisotropy. They quantify differences between models.

R+ and R− are lattice powers for +m and −m. Rc is the common continuum
power. Each ΔR is lattice minus continuum. Φ is the full principal
phase of r(+m) times conjugate r(−m), Φc its continuum value, and ΔΦ their
wrapped difference in radians. At −m the phase columns reverse sign.
D± is the magnitude of the complex difference r−rc at the indicated
sign. The raw record gives both complex predictions, both measured
components, and each individual error. The largest power correction was −0.501515 at
t=1/4, ω=0.754034 and m=+36. The largest absolute Hall correction
was 1.547177 rad at that same guide and frequency for |m|=32.
At the weaker guide, ω=0.754034 and |m|=32, the two lattice powers
differed by 0.700931. The continuous slab gives equal powers at
those opposite tilts despite a nonzero phase difference.

### t = 1/8, ω = 0.754034

| m | R+ | R− | Rc | ΔR+ | ΔR− | Φ | Φc | ΔΦ | D+ | D− |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 4 | 0.227557 | 0.203786 | 0.138088 | 0.089469 | 0.065698 | 0.152761 | 0.221325 | -0.068565 | 0.108569 | 0.079875 |
| 8 | 0.232651 | 0.185567 | 0.133667 | 0.098984 | 0.051900 | 0.329862 | 0.464500 | -0.134638 | 0.124761 | 0.066230 |
| 12 | 0.231744 | 0.162644 | 0.126038 | 0.105706 | 0.036606 | 0.567289 | 0.759103 | -0.191813 | 0.142711 | 0.049703 |
| 16 | 0.222757 | 0.136202 | 0.115667 | 0.107090 | 0.020535 | 0.935703 | 1.154273 | -0.218570 | 0.163549 | 0.030127 |
| 20 | 0.202842 | 0.119023 | 0.106095 | 0.096747 | 0.012928 | 1.584189 | 1.735427 | -0.151238 | 0.189270 | 0.076979 |
| 24 | 0.169274 | 0.174458 | 0.110639 | 0.058635 | 0.063819 | 2.634213 | 2.603450 | 0.030763 | 0.222396 | 0.236355 |
| 32 | 0.108614 | 0.809545 | 0.340913 | -0.232299 | 0.468632 | -1.214269 | -1.714116 | 0.499847 | 0.300212 | 0.685131 |
| 36 | 0.266500 | 0.964940 | 0.633973 | -0.367473 | 0.330967 | -0.260416 | -1.083867 | 0.823452 | 0.293819 | 0.622007 |

### t = 1/8, ω = 0.965094

| m | R+ | R− | Rc | ΔR+ | ΔR− | Φ | Φc | ΔΦ | D+ | D− |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 4 | 0.051986 | 0.045067 | 0.017294 | 0.034693 | 0.027774 | 0.047447 | 0.102783 | -0.055336 | 0.096681 | 0.080864 |
| 8 | 0.056091 | 0.042177 | 0.017529 | 0.038562 | 0.024649 | 0.097501 | 0.211233 | -0.113732 | 0.104887 | 0.073623 |
| 12 | 0.060592 | 0.039525 | 0.017813 | 0.042778 | 0.021712 | 0.153375 | 0.332307 | -0.178932 | 0.113471 | 0.067560 |
| 16 | 0.065372 | 0.036901 | 0.017974 | 0.047399 | 0.018928 | 0.219812 | 0.476179 | -0.256367 | 0.122872 | 0.063552 |
| 20 | 0.070188 | 0.033953 | 0.017754 | 0.052434 | 0.016198 | 0.304931 | 0.659984 | -0.355053 | 0.133786 | 0.062351 |
| 24 | 0.074562 | 0.030112 | 0.016863 | 0.057698 | 0.013248 | 0.424843 | 0.916213 | -0.491370 | 0.147189 | 0.063722 |
| 32 | 0.077542 | 0.017365 | 0.013485 | 0.064057 | 0.003880 | 1.000564 | 1.990531 | -0.989967 | 0.186903 | 0.059580 |
| 36 | 0.071222 | 0.014723 | 0.015636 | 0.055586 | -0.000913 | 1.924094 | 3.095570 | -1.171477 | 0.216648 | 0.029950 |

### t = 1/4, ω = 0.754034

| m | R+ | R− | Rc | ΔR+ | ΔR− | Φ | Φc | ΔΦ | D+ | D− |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 4 | 0.880203 | 0.932426 | 0.950886 | -0.070682 | -0.018459 | 0.526993 | 0.437359 | 0.089634 | 0.371080 | 0.289062 |
| 8 | 0.859286 | 0.964623 | 0.953574 | -0.094287 | 0.011049 | 1.126103 | 0.883689 | 0.242414 | 0.349989 | 0.121280 |
| 12 | 0.838186 | 0.990839 | 0.958042 | -0.119856 | 0.032798 | 1.854341 | 1.346778 | 0.507563 | 0.311369 | 0.182216 |
| 16 | 0.813736 | 0.999750 | 0.964142 | -0.150405 | 0.035609 | 2.702835 | 1.831811 | 0.871024 | 0.265230 | 0.587291 |
| 20 | 0.782152 | 0.999905 | 0.971447 | -0.189295 | 0.028458 | -2.715818 | 2.339909 | 1.227459 | 0.220477 | 0.967038 |
| 24 | 0.738247 | 0.989128 | 0.979178 | -0.240931 | 0.009950 | -1.938256 | 2.867562 | 1.477368 | 0.189671 | 1.222563 |
| 32 | 0.585067 | 0.863502 | 0.992156 | -0.407088 | -0.128654 | -0.777120 | -2.324297 | 1.547177 | 0.237268 | 1.303374 |
| 36 | 0.494734 | 0.841455 | 0.996249 | -0.501515 | -0.154795 | -0.356032 | -1.755488 | 1.399456 | 0.308385 | 1.154257 |

### t = 1/4, ω = 0.965094

| m | R+ | R− | Rc | ΔR+ | ΔR− | Φ | Φc | ΔΦ | D+ | D− |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 4 | 0.139405 | 0.111057 | 0.057161 | 0.082244 | 0.053895 | 0.085594 | 0.205026 | -0.119432 | 0.136049 | 0.095073 |
| 8 | 0.156058 | 0.099770 | 0.058808 | 0.097250 | 0.040962 | 0.179760 | 0.417855 | -0.238095 | 0.158104 | 0.078765 |
| 12 | 0.173864 | 0.090526 | 0.061585 | 0.112279 | 0.028941 | 0.292933 | 0.647216 | -0.354284 | 0.180418 | 0.067766 |
| 16 | 0.192240 | 0.083411 | 0.065592 | 0.126648 | 0.017819 | 0.440124 | 0.903776 | -0.463652 | 0.202986 | 0.062627 |
| 20 | 0.210388 | 0.078818 | 0.071132 | 0.139255 | 0.007686 | 0.645803 | 1.201219 | -0.555416 | 0.226265 | 0.059401 |
| 24 | 0.227209 | 0.078537 | 0.079036 | 0.148173 | -0.000499 | 0.952369 | 1.556886 | -0.604517 | 0.251259 | 0.047685 |
| 32 | 0.249706 | 0.146612 | 0.113704 | 0.136001 | 0.032908 | 2.119857 | 2.514215 | -0.394358 | 0.314031 | 0.107798 |
| 36 | 0.248763 | 0.353796 | 0.157918 | 0.090844 | 0.195878 | 2.983148 | 3.118578 | -0.135430 | 0.357704 | 0.370094 |

### Local Hall response

For an x drive on a pair the signed kick gives p_y/p_x =
i t cot(ω/2), compared with 2it/ω in continuous time. Both phases
are +π/2. The local phase does not rotate with incidence in this
model. The interface phase above does. Values below show imaginary
parts and worst errors over both signs and all tilts.

| t | ω | Im local | Im continuum | ΔIm | Max relative error | Max phase error |
|---:|---:|---:|---:|---:|---:|---:|
| 1/8 | 0.754034 | 0.315690090 | 0.331550036 | -0.015859947 | 2.058e-15 | 1.733e-15 |
| 1/8 | 0.965094 | 0.238616797 | 0.259042124 | -0.020425328 | 2.080e-15 | 1.824e-15 |
| 1/4 | 0.754034 | 0.631380179 | 0.663100072 | -0.031719893 | 7.061e-16 | 4.512e-16 |
| 1/4 | 0.965094 | 0.477233593 | 0.518084249 | -0.040850656 | 6.020e-16 | 4.803e-16 |

## E | Exact dynamics

| t | Patch | Switches | K | S | Field | Plasma incl. stagger |
|---:|---:|---:|---:|---:|---:|---:|
| 1/8 | A | 85 | 0.12501102 | -1.29256792 | 1.28160424 | 0.02794195 |
| 1/8 | B | 28 | 0.14837039 | -3.18610356 | 3.08534429 | 0.11891633 |
| 1/4 | A | 85 | 0.13413963 | -1.31622981 | 1.29508096 | 0.02899851 |
| 1/4 | B | 34 | 0.15421188 | -3.05758649 | 2.95632590 | 0.11357617 |

The table rounds terminal balances. The raw record includes both
kinetic terms and the state digests. All four bright jobs had a magnetic
turn and a simultaneous overlap of walker density, momentum and active
material at a cell. The pin and cold controls had zero switches. Across
1,920 verified transitions the largest energy residual was zero in
every integer coefficient, and local magnetic work vanished before
ring reduction. Initial extent plus propagation stays within
9+48=57<62 for the 2D guards and 27+512+2=541<558 for the rows.
The guard checks also ran at each slice. The support supplies work.
The fixed guide and ions can exchange momentum. This gives no
closed mechanical momentum or isolated-particle damping result.

## C | XB-10b cold limit, vacuum and pinned control

| ω | Left ×10⁸ | Right ×10⁸ | R3 | T3 | R5 | T5 |
|---:|---:|---:|---:|---:|---:|---:|
| 0.318332 | 3.84665808 | 3.84551247 | 0.95783526 | 0.04191328 | 0.99765188 | 0.00208489 |
| 0.435702 | 5.41034479 | 5.41162493 | 0.87243709 | 0.12776445 | 0.98222670 | 0.01798596 |
| 0.754034 | 11.36395318 | 11.36405498 | 0.02342727 | 0.97657341 | 0.08211205 | 0.91788801 |
| 0.965094 | 2.10838233 | 2.11003132 | 0.25183011 | 0.74848532 | 0.09349931 | 0.90601932 |

All vacuum cuts were positive. The worst relative vacuum difference
was 1.593×10⁻⁸ and the largest cold R or T difference was 3.704×10⁻⁷
or less against the printed finite-window references. The latter
occurs at width five on the lowest tone in transmission. The window
and flux definitions retain their finite-record bias. This tests the
zero-guide, collisionless sector of XB-10b only. The immersed pin
retained its physical spinor through 192 ticks. Its currents, charge
perturbation, momenta, fields, potential and energy accounts stayed zero.

## Reproduction and test evidence

Use the seven complete additions on the stated base. Python 3.12.16,
NumPy 2.3.5, pytest 9.2.0. From the repository root run

    export PYTHONPATH=src:. PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 PYTHONDONTWRITEBYTECODE=1
    export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
    sha256sum runs/2026-12-28_stable_echo_REGISTRATION.md
    python3 -u -m experiments.stable_echo
    python3 -m pytest -q --tb=short tests/test_stable_echo.py tests/test_stable_echo_oracle.py
    python3 tests/stable_echo_mutants.py
    python3 -m pytest -q --tb=short tests/test_walker_magnetized_plasma.py tests/test_grover_slab.py tests/test_grover_slab_cleanroom.py tests/test_walk_radiate9.py tests/test_walk_slab.py tests/test_lattice_em_magnetized.py tests/test_magnetized_differential.py

Record 022 passed 24 tests after extracting and hashing the six
protocol and code blocks on a fresh tree. The independent checks
include a full 15-variable harmonic match, direct time stepping with
a known echo defect, and an independent synthesized Hall ratio.
The solver tests inject a wrong first solution, a bad second-pass
condition, a matrix with missing seam terms and a small scaled defect
that is excessive in original units. Record 019 contains 21 isolated
unified diffs and 21 named pytest failures with raw streams. Record
014 passed 178 related tests. No full repository or hardware run.
