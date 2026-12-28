# XB-12 | The cold walker cannot pay for the first hop

[Registration](2026-12-28_walk_reaction_REGISTRATION.md) ·
[Contract, budgets and proof](../docs/contracts/CONTRACT_WalkReaction.md) ·
[Runner](../experiments/walk_reaction.py)

Registration SHA-256 `62383398f4806cb1d9aad445135e38cbeb0555767c0957ef8b467e397119027f`.
Forecast JSON plus LF SHA-256
`7fc11c6dae1b46f23f622604c65ec60071f7fb65d56fa75888bd9da9154deb25`.

**Primary damping FAIL (0/2). Obstruction PASS (2/2).
Separate dipole prediction FAIL (1/2).** The original Grover walker
would create a field on its first hop while its mechanical energy
stayed constant. With no work from the apparatus, neither first hop
was admissible. There is no unsupported orbit whose loss or frequency
could be measured. The apparatus can pay, and the supported walk then
reproduces XB-9. The local loop below rules out a whole class of
energy assignments on that unchanged walk.

A different matter rule with explicit velocity did transfer energy
to the field without outside work. Both dipoles sent energy through
both squares and changed their angular speeds. At the weaker guide
setting the net mechanical loss exceeded the predicted rate by
44.31%. The registered allowance was 20%. A mechanical ledger is
possible here even though this particular quantitative prediction
failed. The reduced source cannot establish damping in a Grover packet.

## What was predicted before evolution

All values are per tick unless otherwise specified. XB-9g measured
a filtered, prescribed current. Its six W rows are six drives of
the same record. They do not give six freely decaying orbits.
For N the forecast uses the lattice shell, the complex cross term
of the two XB-7 launch modes, and the published XB-7 beat frequency.
For D it uses the same shell specialized to a circular dipole.

The native integral is (pi sin w/2) times the Brillouin-zone average
of |C Jhat|² delta(s−Dwave)/(4s), where s is the sum of the two
squared half-angle sines, Dwave=4 sin²(w/2). All Fourier phases
are added before squaring. With u=Dwave sin²(alpha) the four
sign branches are regular. Changing 128 to 256 midpoint panels
changed neither answer by 1e−14 relative. Both single-link shell
values matched the elliptic formula within 1e−14 relative.

| Flux | M0 and M1 of ideal levels | Predicted loss | Upper population at 124 | f, cycles/tick | Change in f |
|---|---|---:|---:|---:|---:|
| 1/16 | 45.599621, 119.976157 | 0.036153713 | 0.439725 | 0.050664202 | 0 |
| 1/32 | 23.933507, 67.244410 | 0.023139716 | 0.433751 | 0.036187829 | 0 |

Both populations are in range. In this approximation the population
affects the radius, while the gap fixes the beat. A fixed-gap orbit
has zero predicted drift. The registered native tests require all
124 unsupported moves, positive loss within 25%, both half-window
fits within 10% of f, their difference at most 2% of f, and net
positive signed transport through R=16. Failure at admission ends
that path. Its loss and drift are **undefined**, not observed zeros.

## First-hop and recurrence results

| Flux | M at launch and first proposal | H1 | Admitted without work | Damping |
|---|---:|---:|---|---|
| 1/16 | 82.790677012511 | 0.059691139968 | No | FAIL |
| 1/32 | 45.588944208263 | 0.030518885329 | No | FAIL |

The numerators of H1 are purely rational. For 1/16 the value is
4618366212288581470506176 / 77371050624539528469104704. For 1/32
it is 2361285390651070418501504 / 77371285523864489456548096.
The phase kick reads the old zero field. The old and new M sums
match coefficient for coefficient. Even an arbitrary multiplier
on this mechanical energy would leave the mismatch.

| q | Rectangle perimeter | H1 | H2 | Normalized state and links returned | O |
|---:|---:|---:|---:|---|---|
| 16 | 36 | 8/36 | 128/1296 | Exactly | PASS |
| 32 | 68 | 8/68 | 256/4624 | Exactly | PASS |

Each closed example ends with nonzero magnetic energy and exactly
the initial normalized walker and phase table. A single-valued
function of those returning variables cannot lose energy over the
loop. Even a nonlinear account would fail. This is an obstruction
for the sampled-link transition. It says nothing against all
integer mechanics, coupling to unquantized fields or new matter
states. A link resolution change alone cannot cure the cold first
hop of an invariant fixed-guide energy.

## The supported control

Both 124-step runs matched the original [XB-9 ON transcripts](2026-12-27_walk_radiate9.md)
over all 125 heights. The digest covers K, Re overlap, H, the old
support and the old total, in XB-9 order. It does not fingerprint
the entire mesh. Frame A alone was registered. The new mechanical
scale is a choice. Its reserve B and old S are mutually exclusive
ways to account for the same field. The balances below are summed
changes, with the large common initial credit removed.

| Flux | Final M | Change in M | H | Change in B | Change in old K | Change in old S |
|---|---:|---:|---:|---:|---:|---:|
| 1/16 | 97.616613013 | +14.825936001 | 4.471076224 | −19.297012225 | +0.054561820 | −4.525638044 |
| 1/32 | 50.618307900 | +5.029363692 | 4.248655593 | −9.278019285 | +0.008808760 | −4.257464354 |

The supported walker gained energy in both cases. Signed loss
rates below are (initial M − final M)/124. A positive signed
outward count is compatible with a negative mechanical loss rate
because the support supplied energy. Frequencies use cycles/tick.

| Flux | Supported loss rate | f, 0..62 | f, 62..124 | Change in f | R16 signed fluence |
|---|---:|---:|---:|---:|---:|
| 1/16 | −0.119564000 | 0.041975776 | 0.044991295 | +0.003015519 | 3.037619132 |
| 1/32 | −0.040559385 | 0.034003776 | 0.036849175 | +0.002845399 | 2.434716161 |

The first changed link and the first returned density difference
were ticks 11 and 12 at 1/16, then 16 and 17 at 1/32. A separately propagated bias copy starts just before
the first link change. Charge-off with the guide held fixed kept
M exactly constant for both 124-step controls. No source, field,
work or countercharge is present in that sector. Both joint
momentum components and the energy ledger were checked at every
step. The comparison with XB-9 is the supported positive control
for reproduction. The XB-9 damping result remains FAIL.

## Recoil with a different local force law

For a circular pair of link currents in quadrature the cross term
integrates to zero by k -> −k. Each peak amplitude is
sqrt(s) cos(w/2), s=K/32. The mean-loss forecast evolves K by
subtracting 2 F(w) s cos²(w/2) per step, with
F=sin(w)/(4 AGM(1,|1−Dwave|)) from XB-9g. The guide in the forecast
uses the smooth dependence on s. The actual dynamics uses integer
bins and the self-consistent field. Neither the elliptic law nor
a damping coefficient is used in the update.

| B0 | Predicted rate | Observed rate | Relative error | Predicted drift | Observed drift | Relative error | Gate |
|---:|---:|---:|---:|---:|---:|---:|---|
| 20 | 0.127580419 | 0.150500168 | 17.96% | 0.058174079 | 0.045912661 | 21.08% | PASS |
| 15 | 0.101352626 | 0.146259965 | 44.31% | 0.035133730 | 0.027487175 | 21.76% | FAIL |

Angular drifts are changes in mean radians/tick, last 32 steps
minus first 32. Rate and drift must be positive and within 20%
and 30% respectively. Early to late turns were 0.356708608 to
0.402621270 at 20 and 0.287147057 to 0.314634232 at 15.
In cycles/tick the predicted and observed shifts were
0.009258692 and 0.007307227 at 20, and 0.005591707 and
0.004374720 at 15. The guide is deliberately energy dependent.
The frequency shift is a test of that coupled model. It does not
follow from an emission law alone.

| B0 | K0 | K128 | H128 | Signed fluence R8 | Signed fluence R16 | g=0 | Joint checks | Return to v and J |
|---:|---:|---:|---:|---:|---:|---|---|---|
| 20 | 32 | 12.735978464 | 19.264021536 | 13.792449159 | 11.857730785 | PASS | PASS | PASS |
| 15 | 32 | 13.278724537 | 18.721275463 | 10.770902746 | 9.256729520 | PASS | PASS | PASS |

Both fields started cold. The guide absorbed impulse but supplied
zero work. Both neutral controls kept K=32 and exactly followed the
free rotation for all 128 steps. A small-grid test also recovered the cumulative signed fluence
as the direct exterior shadow on every step, assigning half of each
electric link's energy to each adjacent face. The two signed fluences in a row
are measurements of overlapping transport and must never be added.
H includes near and propagating fields, some still inside the cuts.
Loss of K alone cannot identify asymptotic outgoing power.

### Independent check after the registered runs

An exact-rational calculation recovered all ten printed non-genesis
kinetic checkpoints and the four printed window means to their
display precision. This check eliminates the mesh from the readout.
For unit impulses on the two links, let A be lattice adjacency.
The magnetic Green function h_l=P_l(A) delta / 4^l has P0=0, P1=1,
P_{l+1}=(4+A)P_l−16P_{l−1}. Evaluate the origin, axial and diagonal
coefficients by counting independent plus/minus walks in x+y and
x−y. Summing C* h_l C gives the two-by-two electric response at
the pivot. Feed back all previous impulses through that kernel.
The same-lag current is solved implicitly. See
[the check](../tests/test_reaction_green.py). This calculation
verifies the motion, not the perimeter sums. An independent scalar
fraction grid also checked every field and impulse on small tori.

For B0=20 there were 69 kinetic debits totalling 59.176337 and
59 credits totalling 39.912315. At 15 there were 70 debits
totalling 72.794089 and 58 credits totalling 54.072814. In the
second run K actually rose from 18.477673 at tick 32 to 21.412098
at tick 96. These reversals show why instantaneous source work
cannot be treated as a nonnegative stationary power at each tick.
They do not by themselves isolate the reason for the 44.31% miss.
No corrected forecast or replacement window was scored.

## Reproduction and scope

Use the base named in the registration. From its root, with Python
3.12.16, NumPy 2.3.5 and pytest 9.2.0 here, run

    env PYTHONPATH=src OPENBLAS_NUM_THREADS=1 python experiments/walk_reaction.py forecast
    env PYTHONPATH=src OPENBLAS_NUM_THREADS=1 python experiments/walk_reaction.py all
    env OPENBLAS_NUM_THREADS=1 PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 python -m pytest -q tests/test_walk_reaction.py tests/test_dipole_recoil.py tests/test_reaction_forecast.py tests/test_reaction_green.py

The four rows were executed as separate D20, D15, N32 and N16
commands for concurrency. The default all mode also prints both
conjunctions. A scientific FAIL is printed as data. A broken
invariant raises an exception. Handoff transcripts include the
exact commands, raw streams and hashes, including failed attempts.

The registration was hashed and posted in the task chat before
evaluating the forecast or any new transition. It has no independent
timestamp. The prospective record was printed and hashed before
the D runs and printed again before each run. No parameter, model,
window or gate changed after observation.

| Transcript | SHA-256 |
|---|---|
| N16 XB-9 | `9180e0ae7c07bd54291963ca0ac284538b55d6e92626c1a8bd27d3b6ae2b8f90` |
| N32 XB-9 | `659629c7fdbe6c0eb59b691090434f146b89b7b5b9e7bd20f27904a1350ef0c8` |
| N16 joint | `395be8bf7dffbda3c30a4713305ecb10baa188d1e6face4bc52338a5d06ef07b` |
| N32 joint | `2f885d6503e2342fe50be093e2b580ecbd6ad6fc91b52ded85408ba4dba7bb80` |
| D20 joint | `f98c795f0074446893a9244cefb64d4d9ed339027ab1c615cd7cf71c96041a39` |
| D15 joint | `bac2ae027b1574472dde0dc721eb2477a10f991ae733b441babfb24043398db0` |

For each native joint digest, at heights 0 through 124 append M
numerator, H numerator, summed reserve change, constant total in
current units, walk, field and mount momenta and accumulated R16
numerator. Each vector is row-major decimal integers separated by
one space followed by LF. For D append the time, common divisor,
velocity, displacement, field, kinetic, work, field impulse account,
mount, both fluence numerators, free divisor and free velocity in
order after every step. Each scalar is Python hex plus LF. Digests
are checks on those accounts, not full block roots.

### Execution record and repairs

Source files came from a targeted GitHub checkout at the requested
base. All 13 staged input blobs matched their Git blob IDs. No clone
was attempted, no frozen file was changed and no hardware service
was used. The newer brief defines the assignment only. The Drive
project specs and changelog were consulted. The deliverable is a
relay handoff. It makes no repository or changelog write.

The forecast and D commands used the completed forecast and D
functions before the N functions were inserted. The first native
runner had a stop guard for an unexpected accepted first hop.
Both first proposals were actually rejected by the work check.
The delivered runner generalizes that unexercised alternative,
tracks a possible accepted prefix through tick 124 and tests the
pass and fail branches. The accepted prefix here is zero. Neither
the evolution code nor the observed outcomes change. The delivered
scorer was tested on synthetic pass and failure inputs and applied
again to the recorded rows. The full trajectories were not repeated
after this reporting change. Source hashes of the three runner
stages are recorded in command 34.

An environment probe found no cgroup cpu.max file. It was not a
simulation. In the first test run one intended mutation did not
apply because its search expression wrote the two summands in
the opposite order. Correcting the test exercised that mutation.
All 15 dipole and six native transition mutants were then detected.
The final focused suite passed 61 tests, including acceptance of a
balanced unsupported crossing, receipt corruption, gauge and
checkerboard symmetry, a second spectral expression for M,
published point powers and the post-run path-count oracle.
No claim is made about the full repository test suite.
