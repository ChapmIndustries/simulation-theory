# XB-10b | How much of a Grover walk's radiation crosses a plasma slab?

**PASS. Cold scattering C and collisional heating H both passed.**
The five-column slab reflected 99.77% and 98.22% of the two low
tones. It transmitted 91.79% and 90.60% of the two high tones.
The largest relative error in cold transmission was 0.0651% or less.
All eight cold comparisons and twelve heating comparisons passed.

At each of four frequencies, increasing the collision rate from 1/1024
to 1/512 to 1/256 increased the measured absorption. At 0.754034 rad
per tick the slab absorbed 0.742%, 1.478% and 2.931%, respectively.
The largest relative error against the finite-rate calculation was
0.0565% or less. Against the linear weak-damping law it was 1.65% or
less. The exact energy residual stayed zero on every tick.

## Which claim passed

KA, 28 December 2026. The [registration](2026-12-28_grover_slab_REGISTRATION.md)
was locally frozen before trajectory, test or mutation with SHA-256
`28fb4a050075229e21bb8f0455695a8e910075a9ddb1212b5183c2300a379367`.
The hash records local ordering without an independent timestamp.
The [new composition](../docs/contracts/CONTRACT_GroverSlab_v0.1.md)
proposes 0x5250000B. The frozen XB-9 module SHA-256 remains
`32b9c7c2db69114eabc5b305f7307f8d954127cb435875df908c4ab9155ce6e9`.

The experiment changes the launch relative to the earlier localized
XB-9 orbit. A spinor repeated across rows combines three magnetic
modes and a stationary component. Their interference provides four
lines in a single current record. The launch is a choice of initial
data. The phases, Grover coin, shift, signed current and switching
work all use frozen functions. Exact row symmetry reduces the 1120
square to one evolving row while preserving whole-square charge and
energy. Each job evolves independently for 512 ticks. The slab shares
the grid with the walker and every current tail. Both components of
the field remain local. No control waveform enters the evolution.

The cold y links have precisely the unrounded XB-10 response. The
guide in XB-10 excluded horizontal plasma drive. Here horizontal links
with two material ends also respond, and their charge change enters
Gauss. Thermal energy comes from contraction of centered momentum at
fixed E. This tests the registered model of relaxation. It does not
demonstrate thermalization from a microscopic collision simulation,
a single localized orbit's spectrum or a return force on this launch.

All vacuum left and right fluxes exceeded 2.10e-8 against a 1e-13
minimum. Maximum relative flux mismatch was below 0.000783 (limit
0.02), transfer error below 0.000886 (limit 0.03), and direct current
ratio below 5.94e-9 (limit 0.003). At both low tones transmission
decreased with thickness and width-five reflection exceeded 0.95.
The smallest above-cutoff transmission was 0.74848 or greater (limit
0.65). Spectral closure is approximate because the lock-in window is
finite. The separate integer ledger uses no such tolerance.

## Optical observations

Left and right are signed incident fluxes in doubled units. The transfer
error is the absolute complex deviation over eight links. J ratio is
the largest local current amplitude on the registered strip in either
component divided by incident Y amplitude. All four lines were fixed
by the launch design before simulation. No line search was used.

| Angular frequency | Vacuum left | Vacuum right | Ratio error | Transfer error | J ratio |
|---:|---:|---:|---:|---:|---:|
| 0.318332 | 3.8466581e-08 | 3.8455125e-08 | 0.0002978 | 0.0001878 | 5.935e-09 |
| 0.435702 | 5.4103448e-08 | 5.4116249e-08 | 0.0002366 | 0.0001978 | 4.074e-09 |
| 0.754034 | 1.1363953e-07 | 1.1364055e-07 | 8.958e-06 | 7.844e-06 | 3.216e-10 |
| 0.965094 | 2.1083823e-08 | 2.1100313e-08 | 0.0007821 | 0.0008852 | 2.69e-11 |

R uses the product of vacuum-subtracted left amplitudes. T uses the
right flux directly. All entries are fractions. The cutoff is
2 asin(1/4) = 0.5053605103 rad/tick.

| Frequency | Width | Predicted R | Measured R | Predicted T | Measured T | Net left |
|---:|---:|---:|---:|---:|---:|---:|
| 0.318332 | 3 | 0.95809210 | 0.95783526 | 0.04190790 | 0.04191328 | 0.04219121 |
| 0.318332 | 5 | 0.99791551 | 0.99765188 | 0.00208449 | 0.00208489 | 0.00237499 |
| 0.435702 | 3 | 0.87225280 | 0.87243709 | 0.12774720 | 0.12776445 | 0.12757843 |
| 0.435702 | 5 | 0.98202572 | 0.98222670 | 0.01797428 | 0.01798596 | 0.01778798 |
| 0.754034 | 3 | 0.02342689 | 0.02342727 | 0.97657311 | 0.97657341 | 0.97657254 |
| 0.754034 | 5 | 0.08211185 | 0.08211205 | 0.91788815 | 0.91788801 | 0.91788745 |
| 0.965094 | 3 | 0.25167608 | 0.25183011 | 0.74832392 | 0.74848532 | 0.74828077 |
| 0.965094 | 5 | 0.09368932 | 0.09349931 | 0.90631068 | 0.90601932 | 0.90643225 |

## Heating and its independent measurement

Width five, collision rate 1/m. The linear column is the zero-rate
derivative times the rate. The finite-rate prediction includes both
interfaces and comes from outgoing power. The observation instead uses
the local pre-collision centered momentum. Missing transmitted power is
a mix of reflection and absorption. Closure reports |1-R-T-A|.

| Frequency | m | Linear A | Finite A | Measured A | Measured R | Measured T | Closure |
|---:|---:|---:|---:|---:|---:|---:|---:|
| 0.318332 | 256 | 0.01764017 | 0.01751348 | 0.01751077 | 0.98017808 | 0.00204950 | 0.0002617 |
| 0.318332 | 512 | 0.00882009 | 0.00878838 | 0.00878702 | 0.98888369 | 0.00206685 | 0.0002624 |
| 0.318332 | 1024 | 0.00441004 | 0.00440211 | 0.00440143 | 0.99325995 | 0.00207578 | 0.0002628 |
| 0.435702 | 256 | 0.02531658 | 0.02500788 | 0.02501528 | 0.95765590 | 0.01754070 | 0.0002119 |
| 0.435702 | 512 | 0.01265829 | 0.01258088 | 0.01258463 | 0.96986687 | 0.01776077 | 0.0002123 |
| 0.435702 | 1024 | 0.00632915 | 0.00630976 | 0.00631165 | 0.97602809 | 0.01787272 | 0.0002125 |
| 0.754034 | 256 | 0.02980391 | 0.02931221 | 0.02931241 | 0.07973051 | 0.89095735 | 2.688e-07 |
| 0.754034 | 512 | 0.01490195 | 0.01477832 | 0.01477842 | 0.08090499 | 0.90431675 | 1.626e-07 |
| 0.754034 | 1024 | 0.00745098 | 0.00741998 | 0.00742003 | 0.08150439 | 0.91107569 | 1.088e-07 |
| 0.965094 | 256 | 0.02261005 | 0.02231034 | 0.02232294 | 0.09144378 | 0.88578821 | 0.0004451 |
| 0.965094 | 512 | 0.01130503 | 0.01122973 | 0.01123605 | 0.09245772 | 0.89584319 | 0.000463 |
| 0.965094 | 1024 | 0.00565251 | 0.00563364 | 0.00563681 | 0.09297502 | 0.90091601 | 0.0004722 |

Worst errors are taken over the full corresponding table. For T and
both A comparisons the error is relative. The other errors are absolute.

| Quantity | Cold | Relaxing | Limit |
|---|---:|---:|---:|
| Closure | 0.00048137 | 0.000472157 | 0.02 |
| Net left minus T and A | 0.000412925 | 0.000403869 | 0.02 |
| R | 0.000263633 | 0.000262555 | 0.02 |
| T | 0.000650007 | 0.000646545 | 0.05 |
| Finite A | n/a | 0.000564607 | 0.04 |
| Linear A | n/a | 0.0164911 | 0.06 |

## Ledger and controls

Every transition checks the exact sum against genesis in the four
real basis coefficients. Seven jobs times 512 gives 3,584 transitions,
4,014,080 representative column transitions. The largest absolute
integer residual is zero. The observed rates and ratios above are
floating-point diagnostics. This table shows rounded whole-square
terminal accounts in physical units. The kinetic contribution is the
sum of the bare and stagger columns. Cold denotes nu=0.

| Job | K | Support | Field | Bare | Stagger | Thermal | State SHA-256 prefix |
|---|---:|---:|---:|---:|---:|---:|---|
| Vacuum | 0.482183527 | -0.161570926 | 0.161570926 | 0 | 0 | 0 | e91f646da3ac18 |
| Cold L=3 | 0.482183527 | -0.163198622 | 0.163054302 | 0.000328462912 | -0.000184143117 | 0 | 27e364fbfe5222 |
| Cold L=5 | 0.482183527 | -0.155632492 | 0.155181828 | 0.000470217138 | -1.9553066e-05 | 0 | ef04fb8672f63c |
| Pinned | 0 | 0 | 0 | 0 | 0 | 0 | 405540766b656b |
| L=5 m=256 | 0.482183527 | -0.155447859 | 0.153268638 | 0.000466207969 | -2.05862422e-05 | 0.00173359985 | 41ffdd8f1b9922 |
| L=5 m=512 | 0.482183527 | -0.155539118 | 0.154218362 | 0.000467547497 | -2.00637321e-05 | 0.000873271759 | 2c9b0586cabf46 |
| L=5 m=1024 | 0.482183527 | -0.155585539 | 0.154698412 | 0.000468650699 | -1.9793481e-05 | 0.000438269875 | 14dd4f35b0c141 |

In the pinned control the physical spinor stayed fixed, every current,
dynamic field, momentum and heat stayed zero. K and support were tracked
even there. All illuminated cases used the same Gaussian integer
launch. Their links never switched. With the deterministic frozen hop
this means the walks were identical even though the returning fields
were different. No inference of orbital damping follows. The work came
from the explicitly priced support balance.

The temporal taper is sin^6 over n=192..511. The spatial launch uses
a cosine-squared edge. The initial support bound of 27 covers the slab,
the launch, and both controls. Add 512 unit-speed ticks starting at the
first transition and two columns for detector comparisons. This leaves
17 columns to the two-layer guard at x=558. Every guard test passed.
There is no finite y aperture or y guard in the invariant row sector.
All physical links evolve, including those with small source tails.
The leakage bound applies to the four measured frequencies on x=20..29.

## Reproduction

Use base f8d30727eb78858c7890cf6c59139f738e202e5b with the seven KA
files. Tested with Python 3.12.16, NumPy 2.3.5, pytest 9.2.0. No new
dependency of the project. Install the existing dev and fast extras
if needed. From the repository root run

    sha256sum runs/2026-12-28_grover_slab_REGISTRATION.md
    OPENBLAS_NUM_THREADS=1 PYTHONPATH=src:. python -u -m experiments.grover_slab
    OPENBLAS_NUM_THREADS=1 PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 python -m pytest -v tests/test_grover_slab.py
    python tests/grover_slab_mutants.py
    OPENBLAS_NUM_THREADS=1 PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 python -m pytest -q tests/test_walk_radiate9*.py tests/test_walk_slab.py tests/test_radiate_ledger*.py tests/test_lattice_em*.py

The first production invocation was the sole registered run. The
handoff includes a preceding hash check and its output in the same
record. The raw stdout of command 11production including its initial
sha256sum lines hashes to
`07862ba1f5ecb50674aa37efeb22450c494ed14873fd62be611e3ce51974787f`.
The runner prints complete SHA-256 histories of link departures from
bias as signed bytes in time and array order. For each final array in
the printed job, it hashes the integers in C order with a two-byte
little-endian length and a signed little-endian value of
(bit_length+8)//8 bytes. Order is psi, rho, beta, j, links, k, e, b,
a, p, charge, heat, support, total. The digest is a reproduction aid.
Grid settings, scalar denominators and tick come from the job.

## Independent checks and falsification

All 21 new tests passed. A full-square frozen Radiator matched the
row reduction through actual feedback switches on a small vacuum
case. A Fraction replay checked unscaled evolution at four rates.
A separate eight-power negacyclic product checked the column energy
identity on 1,056 column transitions, including transport across the
seam. A complex linear system matched the optical recurrence and
direct heat prediction. All 302 tests in the related command passed.
Ruff passed for the four new Python files.

The clean extraction from the handoff format reproduced the 21 passing
tests and 15 independent failures. Faults reverse crossings, Faraday,
dual curl, cold kick, surface charge or support work, double plasma
current, flip kinetic stagger, misprice heat, suppress relaxation, omit
switching work, reverse flux, remove the taper, shorten the recurrence
or halve the weak-rate slope. See the raw unified diffs, exit codes
and failing streams in handoff record 26extract. No production file was
modified for these checks. These tests are independent of the optical
score. An adversarial ledger codec, full repository suite and hardware
runs are outside this result.
