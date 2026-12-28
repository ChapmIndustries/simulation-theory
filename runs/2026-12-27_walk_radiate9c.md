# XB-9c | Outward flux passes, projected work exceeds its limit

**FAIL overall.** The turning source sent energy out through both
squares. Doubling the mobile charge quadrupled the measured flux.
The two radii agreed within the registered band. The current left
after removing the charge-related field did more work between the
squares than allowed. All three charges missed that one condition
by the same fraction. The limit stays where it was set.

## What crossed the squares

Each entry is a signed outward sum over 79 transitions, 102 through
180. The detector covers 176 edges at R=22 and 240 at R=30.
Every side of every square had positive net outward flow. I is
integrated flux, in the model's excess field energy units. I/79 is
mean power per tick.

| Mobile q | I at 22 | I at 30 | Mean at 22 | Mean at 30 | Absolute gap | Allowed gap |
|---:|---:|---:|---:|---:|---:|---:|
| 2 | 0.700497547 | 0.710260685 | 0.008867058 | 0.008990642 | 0.009763138 | 0.026601174 |
| 3 | 1.576119480 | 1.598086541 | 0.019950879 | 0.020228944 | 0.021967062 | 0.059852639 |
| 4 | 2.801990186 | 2.841042740 | 0.035468230 | 0.035962566 | 0.039052554 | 0.106404692 |

At R=22 all three values of I/q² round to 0.175124386648.
At R=30 all round to 0.177565171272. Both comparisons passed the
1e-10 relative gate before rounding. The outer sum was 1.39374%
higher in each case, inside 3/79 (3.79747%) plus 1e-9 absolute.
The independent radius, storage and work tests matter because a
linear field can obey the charge law even when a detector is poorly placed.

The magnetic peak was 0.050659180 cycles per tick at both radii and
every load. The original XB-7 period predicts 0.050664202. This is
a four-cycle record with an interpolated spectrum. The maximum ratio
of tangential physical current RMS to shared magnetic RMS was
9.06e-7, below 0.01. The 125-centre fit gave 0.050664319 cycles per
tick, radius 1.22637666 and 6.2823761 turns with no charge at the seam.
The source passed its orbit gate.

## The condition that failed

For the annulus A the signed balance is I22 - I30 = D + W_A. D is
the change in transverse stored energy from 101 to 180. Positive W_A
is work received by the projected current. All three residuals were
below 9e-16 in magnitude. The plan allowed two mean inner tick
energies for |D| and one for |W_A|.

| q | D | Storage limit | W_A | Work magnitude limit | Work verdict |
|---:|---:|---:|---:|---:|---|
| 2 | +0.000439609 | 0.017734115 | -0.010202748 | 0.008867058 | FAIL |
| 3 | +0.000989121 | 0.039901759 | -0.022956183 | 0.019950879 | FAIL |
| 4 | +0.001758437 | 0.070936460 | -0.040810991 | 0.035468230 | FAIL |

The storage change consumed 0.04958 mean tick energies. The work
magnitude consumed 1.15064, exceeding its limit by 15.06%. Thus the
gap could pass even while its assumed work budget failed. The
separate work limit was a quantitative hypothesis about this annulus.
The discrete energy identity fixes the sum and does not guarantee
that budget. Rescaling a common orbit produces correlated results.

### Why appreciable work survived a tiny local current

I checked the six fluxes by a second route, then added a diagnostic
after the verdict. It uses the same packet preparation, a complex
Grover walk on the full grid, currents from departing ports and a scalar
magnetic wave equation. Eliminating the electric field gives

    b_(t+1) = 2 b_t - b_(t-1) + (laplacian b_t + C J_t)/4
    C M_t = 2 (b_(t-1) - b_(t+1))
    M_T = C* (C C*)^+ C M_t

Here M is midpoint E. The superscript + denotes the zero-mean inverse.
The check constructs the closed boundary by applying C* to the face
indicator. All six totals agree with the exact-source calculation to
the 12 decimal places printed. This alternative calculation neither
uses the runner's Poisson split nor reads its field history.

For q=4 the second calculation obtained H_A(101)=0.670007996267,
H_A(180)=0.671766433398 and W_A=-0.040810991125. It also separated
the three terms of W_A using the same half-edge weights on the boundary.

| Product summed in the annulus | Contribution |
|---|---:|
| Midpoint transverse E with physical J | -0.0000003200 |
| Subtraction of longitudinal J | -0.0403115041 |
| Subtraction of spatial mean J | -0.0004991670 |

The physical-current term was tiny even before cancellations. Its
sum of absolute edge products was 0.000010046. Removing longitudinal
current supplied 98.78% of the signed projected work. The projection
acts across the entire torus. A region with little physical current
can therefore have appreciable projected current. Orthogonality on
the whole grid does not imply orthogonality on this annulus. The
negative W_A accounts for the extra outgoing transverse flux and
the slight increase in stored transverse energy. This is a local
balance for projected fields. The pinned background has zero physical
current throughout.

For comparison, the full electric midpoint with the same excess b
gave 2.854855856004 and 2.853111532468 at q=4. Those unprojected
readings were diagnostic only. The projected result was insensitive
to doubling the projection grid from 384 to 768 at the registered
precision. The inner and outer changes were 0.01341% and 0.00650%,
both below 0.5%. The exact two-cell guard passed through tick 180.
The launch radius plus 180 stencil steps and two guard cells reaches
190, short of the periodic cut at 192. The registration separately
derives the 1/2 wave-speed bound. Neither the guard nor that speed
removes the nonlocal component of the projection.

## What this says about the model

The native calculation uses the unchanged Radiator, gauge A, one-way
links, phase order 16 and mobile charge 4. The symbol q in the contract
is the phase order. In this note q is the mobile source strength.
The three response fields start at zero and evolve independently
from the same crossing history multiplied by q/4. The charge density
and pinned countercharge scale together. Only the native path advances
an integer spinor. The other loads test the common-orbit linear
response and have exact balances inherited by the q²/16 lift.
No measured flux was rescaled to generate another measurement.

All 180 native steps passed the coefficient checks, including the
joint energy, work and support recurrences. At t=180 the native
excess H was +7.6292227801, S was -7.6292227801, and the signed
proxy K stayed at -0.5532070511. The worst absolute errors for
the separate binary64 readouts were 3.053e-16 against the embedded
fields, 1.536e-15 in the split, 2.463e-16 in projected Ampere and
7.078e-16 for square balance. Each ceiling was 1e-9.

The data support outward energy transport at finite distance for
this prescribed source. They leave open whether a different source
or detector would meet the weak-work condition. No inference of
mechanical energy loss follows from these open support accounts.
The earlier [XB-9 failure](2026-12-27_walk_radiate9.md) and
[XB-9b attribution result](2026-12-27_XB9_DIAGNOSIS.md) stand.

## Execution record

The sequential run completed on one pinned CPU in 1,727.982 seconds
(28 min 48 s elapsed, 1,038.457 CPU seconds, peak RSS 1,126,616 KiB).
It exited 0 with the printed scientific conjunction FAIL. The raw
stdout was 3,123 bytes, SHA-256
`a9393518563f0a5fdb759fce1e55aa5c00c0cd8c74518d4888cc3df889d7b1f0`.
All six recorded commands had empty stderr, SHA-256
`e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855`.
The handoff carries each stream separately. Test timings vary by host.

## Provenance and replay

HB. The brief at 3ac7ed84a872bdd25e8d63cb95498bf8e434bd0d names
4ea780eb4521ae047cc98f67e29d63a30f29d300 as the experimental base.
I cloned that project, checked out the named base and worked on a local
branch. I froze the [registration](2026-12-27_walk_radiate9c_REGISTRATION.md)
at 17:33:49 UTC on 27 December, before running any new trajectory,
test or mutation. Local commit 427b9232d9d0f55ac9aac8b13f9b08fbfce95e9f,
SHA-256 `35232089fc8cce5123ffa1343c3bf81529e55c809ae85fd9cee9d4c4b31081ff`.
The commit is local evidence of order, without an external timestamp.
The runner also checks the hashes of walk_radiate and radiate_metrics.

During setup a short prefix stopped at launch because the first padding
implementation failed the native integer type check. Explicitly copying
into zero-filled arrays fixed it. A miniature test with too little room
for its last tick hit the image guard. That test now uses five ticks.
Neither affected the frozen design or its 180 transitions. The main run
began at 17:35:56 UTC. Its only source difference from the enclosed runner
is a lint comment on the final account format string. The compiled code
objects, including line tables, matched byte for byte under Python 3.12.16
when compiled with the same path. The launch source SHA-256 was
`843eeb13a79ea59748b5f750cd16411e7dff770e4463f18e52bb4b855c367e50`.

Run from the repository root using Python 3.12.16, NumPy 2.3.5,
pytest 9.2.0 and Ruff 0.16.9. I used Linux x86-64 and pinned the process
to CPU 3. Substitute one available CPU index on another host. The default
and explicit sequential mode run the same serial loop. There is no pool.

~~~bash
export PYTHONPATH=src:. LC_ALL=C.UTF-8 PYTHONHASHSEED=0
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
export NUMEXPR_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1
export PYTEST_DISABLE_PLUGIN_AUTOLOAD=1
taskset -c 3 python -m experiments.walk_radiate9c --sequential
taskset -c 3 python -m experiments.walk_radiate9c_mutants
taskset -c 3 python tests/walk_radiate9c_crosscheck.py
GD_TEST_GMP=1 taskset -c 3 python -m pytest -q -rs \
  tests/test_walk_plasma{3,4}.py tests/test_walk_light{,6}.py \
  tests/test_walk_landau7.py tests/test_walk_crossed{8,8b}.py \
  tests/test_walk_light_chiral.py tests/test_walk_instability.py \
  tests/test_walk_waves.py tests/test_walk_light_oracle.py \
  tests/test_rational_phase_walk.py tests/test_walk_radiate9{,_oracle,b,c,c_oracle}.py
ruff check tests/*radiate9c*.py experiments/walk_radiate9c*.py
ruff format --check tests/*radiate9c*.py experiments/walk_radiate9c*.py
~~~

The GMP opt-in exercises an older replay test and needs C++ and GMP.
The XB-9c runner itself uses NumPy and the existing project. Tests and
the supplementary calculation are separate from the decision. Read the
printed conjunction for the scientific verdict. A contract violation
raises. The ledger digest feeds SHA-256, for each t from 0 to 180, five
ASCII lines in k, re, field, support, total order. Each line is the
space-separated decimal coefficient vector with one final LF.

### Controls and preservation

All 300 selected tests passed, including the 10 new tests. A fixed 48
square and the expanding box agreed on the spinor, charge, fields and
accounts through tick 8, including the first expansion. Independent
incidence matrices checked every face of a small forced step, the
orientation at corners and a manufactured decomposition with a nonzero
constant component. All five new Python files passed Ruff and formatting.

The clean six-tick control used a fresh exact launch, a 32 square active
box, charge 3 and small contours (2,4) where a fault has immediate
consequences. Each of 21 isolated changes to the field or measurement
code crossed its specified audit tolerance. Four altered ledger inputs
failed the specified exact check. All 25 were detected. The mutant
controls test sensitivity, with no claim to have rerun 25 full orbits.

I checked each of the 1,510 original files against its Git blob. The
manifest SHA-256 was `fdc196daa28432b14cc95ed170141c357b31c993d269517697f5db31a30f28c7`.
In base git ls-tree -r -z order, append each filename, NUL, and the raw
32-byte SHA-256 of the file to a single SHA-256 input. No existing path
changed and no old runner depends on the new files.

As a separate archive check I verified 15 registration pins, 20 recorded
stdout blocks by byte length and SHA-256, the WE-AB-1 rehearsal fixture
and ten WE-AB-1 bundle checksums. For indented transcripts remove the
four Markdown spaces, for fenced ones use the body, and retain the final
LF. DB.pred is the 15-line prediction prefix. The base lacks complete
standalone EA, XB-8b, XB-9b and WE-AB-2 stdout. Their existing code and
records matched the base. This check preserves historical evidence. I
did not repeat those historical campaigns or contact IBM.

## Claude re-run (2026-12-27 4 PM ET)

`python -m experiments.walk_radiate9c --sequential` in a fresh container
(Python 3.13, ci.lock) gave the same 3,123 stdout bytes, SHA-256
a9393518563f0a5fdb759fce1e55aa5c00c0cd8c74518d4888cc3df889d7b1f0, empty
stderr. XB-9c FAIL (loads) confirmed. XB-8c (`experiments/walk_crossed8c.py`)
also re-ran to 2,878 bytes, SHA-256 356d6b2e...99da (match, PASS).
