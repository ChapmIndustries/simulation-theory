# XB-7 | Can a magnetic field turn the walker?

**FAIL for the original coin. PASS for a separate turning coin.** In the original walk, a packet moving east or north must take another step east or north. A magnetic field can change the odds of those two choices, but it cannot turn the packet back. At one sixteenth of a flux quantum, the centre was still 22.63 cells from launch after one magnetic beat. When we changed the rule to allow turns and prepared a packet from two energy levels, its centre circled in 19.74 ticks, as predicted. The orbit tests held the field fixed. A separate six-tick test showed the walker changing a field and responding to that change.

DA · 26 December 2026 · base d8746ace1a3065a5291d0021350246760a7f8993

[Static registration](2026-12-26_walk_landau7_REGISTRATION.md) ·
[Coefficient correction](2026-12-26_walk_landau7_coefficients_REGISTRATION.md) ·
[Feedback registration](2026-12-26_walk_landau7_feedback_REGISTRATION.md) ·
[Local rules](../src/simtheory/contracts/walk_magnetic.py) ·
[Runner](../experiments/walk_landau7.py) ·
[Feedback](../experiments/walk_landau7_feedback.py) ·
[Tests](../tests/test_walk_landau7.py) ·
[Mutants](../experiments/walk_landau7_mutants.py)

## Scope and decisions

The pinned v0.3 Light law starts from zero magnetic field, a specified plane
wave and zero integrated link angles. Its periodic unwrapped potential has
zero total curl. In addition, each rational Cayley product lies in Q(i).
For a root of unity in this field both twice its real part and twice its
imaginary part are rational algebraic integers. Their squares sum to four,
leaving only ±1 and ±i. Exact eighths or sixteenths are impossible even
if the four links around a square have different rational angles.

The static generalization uses the same nearest-neighbor transport geometry.
It changes the domain of the phases and the allowed preparations. Neither
static probe is a valid v0.3 genesis. These are proposed local experiment
identifiers only. There is no block format or ledger change.

| Rule | What the walker does | What is tested |
|---|---|---|
| 0x52500004, H | Pinned Hadamard pairs EN and WS, external exact magnetic links | Original coin, extended states |
| 0x52500005, G | Four-port Grover reflection, reverse channel on arrival | A changed coin that can turn |
| 0x52500006, XB-7B | Original pairs with quarter-flux bias and self-induced rational Cayley phases | Short two-way coupling |

For H and G the source is an integer LatticeEM vacuum with q counts per
flux quantum. Its grids are unchanged by a vacuum step, including the
one-quantum case. The zero and one fields have different magnetic energies.
Only their compact phases and walker histories coincide. At a site (X,Y)
each east or north departure reads its own outgoing link, each reverse
departure reads the neighbor's conjugated positive link. In gauge A the
exponents are (0,pX), in B they are (-pY,0). Both give p around every
square mod q. The grid size makes the gauge transformation single valued.

Write z=exp(2πi/q). Multiplication by a link z^k shifts powers and negates
terms crossing z^(q/2)=-1. This represents the Cayley factor with half-angle
parameter tan(π/q) and its powers using integer coefficients. At q=4 a
separate all-channel test changes rational frames using link(BASE_Q,BASE_Q/512)
and checks the result against the production walk_waves.transport, including
the common denominator. XB-7B also uses the production dynamical phase.

The raw H and G coins satisfy C* C = 2 I and 4 I respectively. The shift
is a bijection of channels with unit phases. Thus every sender's total
outgoing probability equals its incoming probability after normalization.
The integer squared coefficient sum checks the trace over embeddings.
The physical embedding has a separate norm check. Equality of the full
coefficient arrays after applying z^(-pXY) proves exact probability
equality even at the seams. The tests also multiply amplitudes by their
conjugates directly. The static source and coin can supply momentum.
With P the sum of directional arrival probabilities times hop vectors,
the support takes P(0)-P(t). No closed energy or recoil law is inferred.

## Why the old walk misses the orbit

The EN and WS weights never exchange. Label a path by its unwrapped
coordinates. The change of X+Y per hop is +1 for EN and -1 for WS,
so the displacement of the centre along that sum is exactly
t(P_EN-P_WS). A closed orbit with unequal weights is impossible, and
equal weights constrain the centre to a line. In a periodic box we
integrate the measured directional current. Paths that meet through a
seam can change the transverse component relative to a larger box.
The sum and its distance lower bound t/sqrt(2) for EN survive this choice.

| Flux | Predicted beat | Local spectral beat | Tick sampled | Centre (cells) | Distance |
|---|---:|---:|---:|---|---:|
| 1/8 | 16.6634500 | 16.6634500 | 17 | (8.487807, 8.512193) | 12.020828 |
| 1/16 | 32.0797761 | 32.0797761 | 32 | (15.999897, 16.000103) | 22.627417 |

The allowed closure error was 0.1 cell. The beat agrees but both orbits
fail. The zero-field packet followed (t/2,t/2). A full quantum gave
identical integer states. The G ballistic control was a diagonal stripe,
with W=S on X+Y=t, velocity (1/2,1/2) and no broadening normal to it.
The localized G launch also had its own matched zero and one controls.

### Exact magnetic-cell predictions

For H set d_X=z^(pX) exp(-i ky). Eliminating N from the two EN equations
gives the successive E ratio
exp(-i kx)(λ+sqrt(2)d_X)/(λ(sqrt(2)λ+d_X)).
Multiplying over one period gives the H polynomial in the registration.
WS reverses both momenta. Each branch winds under a common shift of kx
and ky. A diagonal shift π/q changes its continuously followed phase
by ±π/q, at least the reference gap, versus 1% allowed. The flatness
hypothesis fails. A q by q torus alone samples just one pair of cell
twists. Its apparent recurrence is especially misleading here. A point
source on the infinite plane cannot return to its site after a positive
number of steps.

For G, a scalar state f lifts to Vf=(f,f,f,f)/2. The phased reversing
shift S satisfies S²=I. On an eigenvector of D=V*SV with eigenvalue μ,
the one-step map sends Vf to SVf and SVf to 2μ SVf−Vf. Therefore
λ+1/λ=2μ and (V−λSV)f is an eigenstate. S has 2q eigenvectors of
each sign per cell. Removing one of each per dispersive pair leaves
q at each of ±1 for the walk. These dark modes are excluded from the
low-band test. They have zero overlap with the V-delta probe.

The q-site transfer product gives P(s) for s=4μ. Invariance under
ky→ky+2π/q and degree q permit only harmonics 0 and ±q. The two
winding terms give -2cos(q ky) in the trace. The boundary condition
sets the trace to 2cos(q kx). Between the two limiting right-hand
sides ±4, all q roots are real. A turning point of P in this open
range would lose real roots on one side, which the Hermitian cell
forbids. Thus the corners bound the ordered bands. The runner checks
42 direct unitary spectra, with multiplicities, and certifies 14 sets
of corner roots by integer sign bounds, including central double roots.
The stdout rows headed P give ascending s powers, then coefficients
in ascending z powers. Missing s powers have zero coefficient.

### A failed prediction about the coefficients

The original registration incorrectly required every coefficient of
P to be an ordinary integer. An algebra review after freeze, before
static numerical execution, identified the four-hop plaquette term.
I left that gate in place and froze XB-7C separately. The polynomial failed the
original requirement at all seven fluxes. All seven passed the
prospective real cyclotomic check. For example, at 1/8 the polynomial is

    s^8 − 16 s^6 + (72 − 8 sqrt(2)) s^4 + (−96 + 32 sqrt(2)) s^2 + 4.

The irrational contribution to s^(q−4) is −q(z^p+z^(-p)).
Storing its integer vector is exact. Dropping that part would change
the physics. XB-7's original conjunction remains FAIL.

## What the turning coin adds

| Flux | Two lowest positive phases (rad/tick) | Widths (rad/tick, approx.) | Small-field estimates |
|---|---|---|---|
| 1/8 | 0.604714601, 1.047197551 | 0.00075127, 0.00712061 | 0.6266571, 1.0854019 |
| 1/16 | 0.435701889, 0.754034461 | 6.90e-8, 1.48e-6 | 0.4431135, 0.7674950 |
| 1/32 | 0.310738419, 0.538113261 | 5.51e-16, 2.48e-14 | 0.3133285, 0.5427009 |

The low bands flatten compared with their separation at both scored
small fluxes. They are not exactly flat. At q=32 both widths round to
zero in the main printout. The supplementary test bisects the certified
corner neighborhoods with outward interval arithmetic on a finer grid.
It resolves nonzero s widths of 6.74279e-16 and 5.09264e-14. The table
converts those tiny widths using |dω/ds|=1/sqrt(16−s²) at the band.
The registered coarser brackets already suffice for the gate. For both
low bands s<3.9, so even 4e-10 uncertainty in Δs changes a width by
less than 5e-10 rad/tick.

### Measuring the centre

We prepared an equal superposition of two nearby positive-phase levels.
Projecting a point source into the first level localizes it. A circular
spatial modulation followed by projection into the second gives a state
with a nonzero position matrix element between the levels. Interference
then contributes a term varying as exp(i(ω₁−ω₀)t). This preparation
selects a beat deliberately. The tests ask whether the quantized packet
actually traces a closed two-dimensional curve when propagated locally.
They cannot establish that an arbitrary localized launch would circulate.

Only the preparation uses eigenvectors. After rounding once to units of
2^-20, the walker evolves as integers. The centre fit gets all 121
positions and no predicted period. Coordinates on the antipodal cut
are shared equally between the two images. The closure column reports
the worst distance from launch after one, two and three predicted
periods, using linear interpolation, in units of fitted radius.

| Flux | Predicted ticks | Fitted ticks | Radius in cells | Turns | Closure/R | Max cut mass | Max split from zero in cells |
|---|---:|---:|---:|---:|---:|---:|---:|
| 1/16 | 19.7378021 | 19.7378021 | 1.226071 | 6.07970 | 0.0126094 | 0.00020918 | 2.421901 |
| 1/32 | 27.6335994 | 27.6335999 | 1.726918 | 4.34254 | 0.0059966 | 0.00000001 | 4.798585 |

Both fits are within 2% of the prediction. Each has at least three
turns without a reversal and closure better than 0.10 R. Maximum
radial variation relative to the radius is 0.0000011 and 0.0000013,
respectively. The independent straight stripe control and the matching
zero versus full-quantum histories pass. These are finite-box tests.
The very narrow bands make a two-level description plausible beyond
the box, but that extrapolation has not been tested here.

### Local spectral readout

At the launch site the return amplitude is the inner product with the
initial coin. For H, returning at t=q with a final E requires q eastward
hops, giving amplitude 2^(-q/2). At other positive times below q the
return vanishes. The zero-twist polynomial then gives the registered
cosine recurrence. For G, compressing U^t between the two V maps gives
the Chebyshev polynomial T_t(D). Magnetic translations equalize the
diagonal entries of this operator, hence its local return equals its
normalized trace. The exact finite-box predictions include multiplicity.

| Walk | Flux | Samples | Predicted distinct signed lines | Found |
|---|---|---:|---:|---:|
| H | 1/8 | 65 | 16 | 16 |
| H | 1/16 | 129 | 32 | 32 |
| G | 1/8 | 65 | 14 | 14 |
| G | 1/16 | 129 | 30 | 30 |
| G | 1/32 | 257 | 62 | 62 |

The blind matrix pencil recovered all 154 signed lines across the five
records, with no extras. Every relative frequency error was below 1%.
The largest error in each row rounds to zero at eight decimal places.
This is numerical agreement at the stated precision. It does not
establish exact equality of fitted frequencies. All weight, modulus,
reconstruction, time-domain and gauge checks passed. Positive lines
appear in stdout. The corresponding negative partners were scored too.

## Separately registered two-way pilot

In XB-7B the bias is a uniform quarter quantum on an 8 by 8 grid.
The first hop changes the local electric field. At the origin the two
components become −1/8192, and the next magnetic value is 1+1/32768.
The induced link phase changes interference and first changes a site
probability at arrival 3. At (2,1) the disconnected probability is
3/32. The connected probability is lower by Im(Z)/(16 D), checked by
integer cross multiplication, or approximately 0.000002995776. The
electric field also first differs from the induced-phase-off control
at arrival 3. Both gauges passed six arrivals in all three modes,
36 transitions in total. The tests check local continuity, Gauss,
magnetic flux, streaming momentum and the signed field-work balance.

The static quarter turn is exact. Perturbations use the production
ternary Cayley response with nominal magnetic gain 355/226 radians per
unit. That gain is close to π/2 and differs slightly from it. Feedback
is demonstrated only in this short original-coin pilot. There was no
feedback during the G orbit measurement.

## Replay and audit

The three registrations were frozen locally before their respective
measurements. These are local hash records without an external timestamp.
The static runner hashes both the original plan and the coefficient
correction. The feedback runner checks its own plan. No acceptance
threshold changed. The first static attempt stopped at frame setup
before any recorded lattice time series because the phase powers needed
a leading channel axis. I fixed the broadcasting and restarted the full
runner. An early frame mutant survived a probe that sampled only Y=1.
I added a Y=2 observation. The disconnected-current mutant triggers the
specific Gauss failure. The harness now recognizes that rejection and
lets unexpected errors propagate. No syntax, import or digest failure
counts as a kill.

All 33 focused pytest cases passed. All 27 distinct behavioral mutants
were detected. Each original probe passes before its changed source is
executed. The tests include an independent scatter, direct integer
probability products, both seams, finite propagation, corrupted spectra,
failed orbit controls and feedback work tampering. Ruff passed the new
Python files, and mypy passed the new local-rule module. The project-wide
test suite was outside this focused replay. The four requested legacy
experiments ran and matched the full byte counts and digests in their
published run notes. No pre-existing files were edited. This is a
handoff for review, with no remote commit or hardware submission.

From the repository root use CPython 3.12.16 with NumPy 2.3.5 and pytest
9.2.0 to reproduce this environment. Keep LF line endings and the final
newline of each file. Numeric readout uses floating point, so byte
identity across all numerical libraries or platforms is not guaranteed.
The static runner exits normally after reporting the predicted physical
failures. Read its final verdict lines. An unexpected check failure raises.

    export PYTHONPATH=src OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 PYTHONHASHSEED=0
    python experiments/walk_landau7.py > XB7.stdout
    python experiments/walk_landau7_feedback.py > XB7B.stdout
    python experiments/walk_landau7_mutants.py > XB7.mutants
    PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 python -m pytest -q tests/test_walk_landau7.py
    PYTHONPATH=src:. python tests/test_walk_landau7.py > XB7.widths
    python experiments/walk_plasma3.py > XB3.stdout
    python experiments/walk_plasma4.py > XB4.stdout
    python experiments/walk_light5.py > XB5.stdout
    python experiments/walk_light6.py > XB6.stdout
    sha256sum XB7.stdout XB7B.stdout XB7.mutants XB7.widths XB3.stdout XB4.stdout XB5.stdout XB6.stdout

| Record | Bytes | SHA-256 |
|---|---:|---|
| Static registration | 9870 | 609a54a2465e6607343dbcf87af7226ff3b78534193a595eb4f6f4631a13594b |
| Coefficient correction | 1474 | 10d9d0fad72de72bd87114cf1058d09bc480599058a64e1ffe726829e4da76e5 |
| Feedback registration | 4466 | 7719ff2ca7ed1ef95330d4270408c33806bba78cc23c9e7a8ab751ea0823a3f1 |
| XB7.stdout | 7447 | 67eb604492abb57aab829d82893641f7fa0023a28e912bbae552be7a7f1501c2 |
| XB7B.stdout | 202 | c571662de67e51d73cd7b1f9750e26c30b064bf7fa00c54c82192032756ff7ac |
| XB7.mutants | 2600 | 4b28f0dce54d9481f9e6cf98f1e1a6c21c8c2cb448877889fdc49a02818ce1aa |
| XB7.widths | 248 | 723b47821c0978f9edc0df857880b612064c455af539c1a4fc903023207226b3 |
| XB3.stdout | 2590 | 946a29bb413b6976a5a9e25e7fe660e09e9c465029eba8f4ad7c13095c5ad8ce |
| XB4.stdout | 1089 | e52ef87be3fc54cbffbb193e3bb9d16ee78ad57f8d220a2048bea73241f26057 |
| XB5.stdout | 2575 | ff1348166d969a4462b93c28bd83da753e42fb5f04dbcb76dcb78fc2c287ef1c |
| XB6.stdout | 5177 | 52c38502e9081a8d2f5609c2702e1105491433b892fc9cce7b79013e5629dd64 |

### XB7.stdout

    XB-7 H=0x52500004 G=0x52500005 registration_sha256=609a54a2465e6607343dbcf87af7226ff3b78534193a595eb4f6f4631a13594b
    XB-7C registration_sha256=10d9d0fad72de72bd87114cf1058d09bc480599058a64e1ffe726829e4da76e5
    flux=1/8 H_diagonal/gap=1.041466 G_w0=0.604714601 G_w1=1.047197551 widths=0.00075126724,0.00712060977 coeff_Z=FAIL
      P ascending 0=4,0,0,0 2=-96,32,0,-32 4=72,-8,0,8 6=-16,0,0,0 8=1,0,0,0
      H_beat=16.6634500 G_T=14.1998360 small_B=0.6266571,1.0854019
    flux=3/8 H_diagonal/gap=1.041466 G_w0=0.858885759 G_w1=0.966081725 widths=0.02651366460,0.05177708132 coeff_Z=FAIL
      P ascending 0=4,0,0,0 2=-96,-32,0,32 4=72,8,0,-8 6=-16,0,0,0 8=1,0,0,0
    flux=1/16 H_diagonal/gap=1.002493 G_w0=0.435701889 G_w1=0.754034461 widths=0.00000006896,0.00000147984 coeff_Z=FAIL
      P ascending 0=4,0,0,0,0,0,0,0 2=-6784,5888,-4416,2432,0,-2432,4416,-5888 4=14624,-10144,6560,-3680,0,3680,-6560,10144 6=-15296,7104,-2944,1216,0,-1216,2944,-7104 8=8360,-2272,536,-96,0,96,-536,2272 10=-2496,320,-32,0,0,0,32,-320 12=400,-16,0,0,0,0,0,16 14=-32,0,0,0,0,0,0,0 16=1,0,0,0,0,0,0,0
      H_beat=32.0797761 G_T=19.7378021 small_B=0.4431135,0.7674950
    flux=3/16 H_diagonal/gap=1.002493 G_w0=0.720795159 G_w1=0.727755751 widths=0.00141694255,0.00295924914 coeff_Z=FAIL
      P ascending 0=4,0,0,0,0,0,0,0 2=-6784,-2432,4416,5888,0,-5888,-4416,2432 4=14624,3680,-6560,-10144,0,10144,6560,-3680 6=-15296,-1216,2944,7104,0,-7104,-2944,1216 8=8360,96,-536,-2272,0,2272,536,-96 10=-2496,0,32,320,0,-320,-32,0 12=400,0,0,-16,0,16,0,0 14=-32,0,0,0,0,0,0,0 16=1,0,0,0,0,0,0,0
    flux=5/16 H_diagonal/gap=1.002493 G_w0=0.831870738 G_w1=0.872517942 widths=0.00099271254,0.00800655351 coeff_Z=FAIL
      P ascending 0=4,0,0,0,0,0,0,0 2=-6784,2432,4416,-5888,0,5888,-4416,-2432 4=14624,-3680,-6560,10144,0,-10144,6560,3680 6=-15296,1216,2944,-7104,0,7104,-2944,-1216 8=8360,-96,-536,2272,0,-2272,536,96 10=-2496,0,32,-320,0,320,-32,0 12=400,0,0,16,0,-16,0,0 14=-32,0,0,0,0,0,0,0 16=1,0,0,0,0,0,0,0
    flux=7/16 H_diagonal/gap=1.002493 G_w0=0.858535466 G_w1=0.868297038 widths=0.00427061170,0.00502263869 coeff_Z=FAIL
      P ascending 0=4,0,0,0,0,0,0,0 2=-6784,-5888,-4416,-2432,0,2432,4416,5888 4=14624,10144,6560,3680,0,-3680,-6560,-10144 6=-15296,-7104,-2944,-1216,0,1216,2944,7104 8=8360,2272,536,96,0,-96,-536,-2272 10=-2496,-320,-32,0,0,0,32,320 12=400,16,0,0,0,0,0,-16 14=-32,0,0,0,0,0,0,0 16=1,0,0,0,0,0,0,0
    flux=1/32 H_diagonal/gap=1.000010 G_w0=0.310738419 G_w1=0.538113261 widths=0.00000000000,0.00000000000 coeff_Z=FAIL
      P ascending 0=4,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0 2=-67834112,66521600,-62659968,56396544,-47956480,37678848,-25955200,13229056,0,-13229056,25955200,-37678848,47956480,-56396544,62659968,-66521600 4=306859392,-300288256,282156288,-253734528,215333824,-168588032,115875200,-59077248,0,59077248,-115875200,168588032,-215333824,253734528,-282156288,300288256 6=-703823104,674097152,-602318720,505309440,-391977344,276758528,-173163136,83081472,0,-83081472,173163136,-276758528,391977344,-505309440,602318720,-674097152 8=1012953632,-935521152,777406560,-592585344,400695072,-233469312,117285024,-47637376,0,47637376,-117285024,233469312,-400695072,592585344,-777406560,935521152 10=-1017125632,880894976,-657465472,441914880,-250939904,111767296,-38707456,11846144,0,-11846144,38707456,-111767296,250939904,-441914880,657465472,-880894976 12=751749184,-587061248,378514112,-217084352,98647168,-29724992,5081024,-1709440,0,1709440,-5081024,29724992,-98647168,217084352,-378514112,587061248 14=-420317824,281634176,-150543104,71159424,-24227840,3597440,327936,515456,0,-515456,-327936,-3597440,24227840,-71159424,150543104,-281634176 16=179469992,-97464832,41389856,-15497856,3549016,84992,-148320,-145408,0,145408,148320,-84992,-3549016,15497856,-41389856,97464832 18=-58348672,24129024,-7771328,2193280,-267392,-75136,6976,17152,0,-17152,-6976,75136,267392,-2193280,7771328,-24129024 20=14278080,-4195872,969152,-191904,3936,7712,896,-672,0,672,-896,-7712,-3936,191904,-969152,4195872 22=-2582912,496512,-76096,9344,704,-256,-64,0,0,0,64,256,-704,-9344,76096,-496512 24=336976,-37824,3376,-192,-32,0,0,0,0,0,0,0,32,192,-3376,37824 26=-30592,1664,-64,0,0,0,0,0,0,0,0,0,0,0,64,-1664 28=1824,-32,0,0,0,0,0,0,0,0,0,0,0,0,0,32 30=-64,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0 32=1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0
      H_beat=64.0006217 G_T=27.6335994 small_B=0.3133285,0.5427009
    unitaries=42 corner_sets=14 bracket_s<=2e-10 XB-7C=PASS
    local H q=8 lines=16 max_rel=0.00000000 positive=0.18853195,0.59686622,0.97393011,1.38226438,1.75932827,2.16766254,2.54472644,2.95306071
    H q=8 measured_beat=16.6634500 at=17 x=8.487807 y=8.512193 distance=12.020828 zero_v=(0.5,0.5)
      xy every 4 ticks (0.00000,0.00000) (1.57322,2.42678) (3.23261,4.76739) (5.56655,6.43345) (7.98801,8.01199) (9.57979,10.42021) (11.25641,12.74359) (13.56020,14.43980) (15.95278,16.04722)
    local G q=8 lines=14 max_rel=0.00000000 positive=0.60471460,1.04719755,1.29678212,1.57079633,1.84481053,2.09439510,2.53687805
    local H q=16 lines=32 max_rel=0.00000000 positive=0.09793063,0.29476845,0.49062971,0.68746753,0.88332879,1.08016662,1.27602787,1.47286570,1.66872696,1.86556478,2.06142604,2.25826386,2.45412512,2.65096294,2.84682420,3.04366202
    H q=16 measured_beat=32.0797761 at=32 x=15.999897 y=16.000103 distance=22.627417 zero_v=(0.5,0.5)
      xy every 8 ticks (0.00000,0.00000) (3.11834,4.88166) (6.30559,9.69441) (11.11828,12.88172) (15.99990,16.00010) (19.11839,20.88161) (22.30579,25.69421) (27.11823,28.88177) (31.99959,32.00041)
    local G q=16 lines=30 max_rel=0.00000000 positive=0.43570189,0.75403446,0.96508911,1.12959599,1.26359004,1.37908177,1.45863514,1.57079633,1.68295751,1.76251088,1.87800262,2.01199666,2.17650355,2.38755819,2.70589076
    G q=16 T=19.7378021 rel=0.00000000 R=1.226071 radial=0.0000011 turns=6.07970 closure/R=0.0126094 seam=0.00020918 zero_split=2.421901
      xy every 5 ticks (1.16447,0.38374) (-0.40795,1.15621) (-1.14745,-0.43199) (0.45583,-1.13818) (1.12842,0.47948) (-0.50293,1.11817) (-1.10744,-0.52615) (0.54914,-1.09622) (1.08452,0.57189) (-0.59440,1.07235) (-1.05972,-0.61664) (0.63862,-1.04662) (1.03307,0.66032) (-0.68173,1.01906) (-1.00462,-0.70284) (0.72365,-0.98974) (0.97442,0.74414) (-0.76432,0.95868) (-0.94253,-0.78415) (0.80365,-0.92596) (0.90899,0.82279) (-0.84158,0.89163) (-0.87387,-0.86000) (0.87804,-0.85574) (0.83723,0.89571)
    local G q=32 lines=62 max_rel=0.00000000 positive=0.31073842,0.53811326,0.69211474,0.81527787,0.91991965,1.01164844,1.09355665,1.16754034,1.23483423,1.29627737,1.35236749,1.40370594,1.44928762,1.49321536,1.52248670,1.57079633,1.61910595,1.64837729,1.69230503,1.73788671,1.78922516,1.84531528,1.90675843,1.97405232,2.04803600,2.12994421,2.22167301,2.32631478,2.44947792,2.60347939,2.83085424
    G q=32 T=27.6335999 rel=0.00000002 R=1.726918 radial=0.0000013 turns=4.34254 closure/R=0.0059966 seam=0.00000001 zero_split=4.798585
      xy every 5 ticks (1.68247,0.38929) (0.35416,1.69021) (-1.38467,1.03196) (-1.51848,-0.82247) (0.10783,-1.72355) (1.60915,-0.62680) (1.24525,1.19650) (-0.56207,1.63289) (-1.71787,0.17654) (-0.88243,-1.48444) (0.97587,-1.42476) (1.70300,0.28641) (0.45613,1.66559) (-1.31946,1.11412) (-1.56562,-0.72876) (0.00299,-1.72692) (1.56813,-0.72334) (1.31560,1.11868) (-0.46189,1.66401) (-1.70398,0.28052) (-0.97093,-1.42812) (0.88756,-1.48138) (1.71725,0.18248) (0.55642,1.63482) (-1.24938,1.19218)
    H flat=FAIL orbit=FAIL directed_prediction=PASS
    G physical=PASS gauges=PASS controls=PASS original_coefficient_gate=FAIL
    XB-7 original_conjunction=FAIL

### XB7B.stdout

    XB-7B rule=0x52500006 registration_sha256=7719ff2ca7ed1ef95330d4270408c33806bba78cc23c9e7a8ab751ea0823a3f1
    XB-7B PASS flux=1/4 gauges=2 modes=3 ticks=36 first_density=3 first_E_split=3 loss_ppt=2995776

### XB7.mutants

    KILL M lost-bias probe=bias e9fa42e569bcb18d5ce86dd43a33d1831fce6e8a93f23a0be5b0efc72689b048
    KILL M conjugate-rotation probe=frame 8a4384bec59709db61c8caafaa430a35bb0ac42e10d45be6f1e556392d93098e
    KILL M periodic-power probe=frame 5b1ea8e8b8e20942438358ca91d9cb727d9600529c94a4994fb34cd4c060efd5
    KILL M linear-frame probe=frame b9f748ebaee8b8fc5794e62a728ec5a940a0e7969978e5c4846e9629d51c077c
    KILL M H-north probe=H 6df5671cdff86beadb038765d248e2158a94fb0cd9692440ae86a0709c3721c8
    KILL M H-west probe=H 96f439ed675aba66ecc66f19b71a9bfd79475813ea42088780dd058c9a23d3c0
    KILL M H-cross probe=H c08fb5fc16bfe856e78e6bdbf43961da702f9ad41d5583a0965b7a4460f1bd50
    KILL M G-diagonal probe=G 132913008ba375e9e087351595e3243cea68f14e7859be4e0a5b77a08b5d6d1a
    KILL M wrong-reversal probe=hop 5d6778e7211b485ee35db7e035bf292008c20feb4633e589ae31cfdc540c4dd8
    KILL M transposed-hop probe=hop 65bae60669b77690b5304bb990bf1c763e65929215b4c463ea17e22423d7e12a
    KILL M wrong-direction probe=hop 79a8426c49097e262f53006f4683fd0ec02de2bcc670e2262da9072d568aa2ae
    KILL M reverse-phase probe=hop f47ca5f2d22e5b667cf3920a257ff30acb55a02f316d6ca5c9e0c58bb1249e96
    KILL M swapped-links probe=hop f09894966448fa30f413b9548b71fd8a00fe4e9bee0fa2e50e10f9cdd337e3e5
    KILL M one-step-delay probe=hop c0fb230f074478eaa0a4a1182f40b819884aabb51b3e07f4448eca19ad005ac0
    KILL X wrong-trace probe=P c1164f497a5c12ca71c1db871dba4dd4c0d8411781e00ab2e2a6ae1bdf735113
    KILL X missing-area probe=P 069eabfdd9a98fcd0f6dc8fe079154472daba939b36e9cfab1ddecff77423c12
    KILL X wrong-holonomy probe=seam e1d08e8d85614cffaef08f4ada69cdb0f932d2c02e4c4c3a37bb803bd6367552
    KILL X twice-flux probe=seam de314b4c193a1c9cd03778a0587387cf371fac5efe3908797ff630f247419a61
    KILL X half-beat probe=comb d163d564995fe765b5904db02af88959dcd909c2dff2964ac2e3d42dcd9c3a1e
    KILL X conjugate-data probe=tones d47b26db2fd1d773f63cfd6beda8ebf66377dbf608c2214d6b7df1f58480c3ae
    KILL X wrong-weight probe=tones bda56f01457beed0910715d140eb3e9c648a2455901a965256adc4932cd70c99
    KILL X drop-y probe=centre 30c3fa08a44a93284f079d450992b47bfb225d4e3c1f7309996c7bf403cf0a3c
    KILL X cut-image probe=centre 16021deb4c0b6613133b3e3b92343a41a980b6f19aeed265be41240f41038209
    KILL X tight-period probe=period 7bd6185dfa4052a6c1c48c52f5721361bbfd410562076f77e3afe8c3ea85ca7e
    KILL X relax-radius probe=radius 4fc28dcc6882bc1dc5fca51d22560a5f496fdaed2d89bf1863efc5d4408fe413
    KILL B disconnected probe=current eeb6ee442eadb36d609ea2ef8c51c28f854bc0b39bd82caacc077f961e1a850b
    KILL B disable-phase probe=return 60e91c5591c2487485b10bf8f4d804740fac04ae97e3daf249f740e74a222a7b
    XB-7 mutants killed=27/27

### XB7.widths

    G 16 s-widths in 2^-100 units [(147572746324483449122235, 147572746324483449122237), (5136910360941156089732251, 5136910360941156089732253)]
    G 32 s-widths in 2^-100 units [(854750534892437, 854750534892439), (64556876245192463, 64556876245192465)]
