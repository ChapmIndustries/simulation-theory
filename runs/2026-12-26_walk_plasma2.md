# XB-2 | Why a dilute box can still give a hard phase flip

YB · 2026-12-26 UTC · CoupledBlock v0.2 and v0.3 · Proof arm (b)

**In plain words.** The smooth, dilute plasma oscillation that XB-1 looked for cannot happen under the v0.2 and v0.3 rules. Two independent reasons: a walk can only change the field back at a mixer that holds at least four charge units, more than the dilute regime allows, and Z4 link phases can only turn in quarter steps, never by a small angle. The "original numerical acceptance FAIL" below is a bookkeeping miscount in the registration (6,144 written where 3,072 was correct); every trajectory, control and replay passed. The rational-phase successor [XB-3](2026-12-26_walk_plasma3.md) removes both obstacles and PASSES. (Plain-language opening added after the Gemini ST review.)

**The dilute XB branch is inaccessible under the current rules.** There
are two obstacles. The first mixer whose output changes because of the
walk source must see at least four local charge units in one species.
The smooth XB branch ends below three. Also, the least nonzero change
of a relative path phase is a quarter turn, at any box size. Even without
a small-angle assumption, tripling the injected amplitudes in the
registered vacuum sweep gives exactly the same normalized walk motion.
The square-root law remains untested. [XB-1](2026-12-25_walk_plasma.md)
retains its FAIL.

**Original numerical acceptance FAIL.** I overcounted one subtotal in
the [registration](2026-12-26_walk_plasma2_REGISTRATION.md). The
[four-channel supplement](2026-12-26_walk_plasma2_SUPPLEMENT_REGISTRATION.md)
passed. All originally specified trajectories, feedback controls and
replays passed. The proof below is independent of those numerical gates.

[Runner](../experiments/walk_plasma2.py) · [Tests](../tests/test_walk_plasma2.py) ·
[Mutations](../experiments/walk_plasma2_mutants.py) ·
[v0.2](../docs/contracts/CONTRACT_CoupledBlock_v0.2.md) ·
[v0.3](../docs/contracts/CONTRACT_CoupledBlock_v0.3.md)

## What is ruled out

Hold the incident state, external layers, routing and temporal gauge
fixed in a feedback comparison. Disconnect the walk source and propagate
the same probe in the resulting field. Compare channel weights, hence
also site weights and crossings in the same normalization. A change in
E alone is insufficient. The statements concern legal common histories.
When the comparison field cannot step, there is no matched trial there.

For the symmetric positive-curvature carrier of XB-1, write X and Z for
the transverse coherence and channel imbalance of the positive pair,
delta for the offset from p=pi/2, e=(Ex-Ey)/2 and v=Jx/n. The
[smooth calculation](2026-12-25_walk_plasma_REGISTRATION.md) gives

    delta' = delta + g e       X' = -Z + 2 delta'
    Z' = X                     e' = e - n Z'/2       g = pi/8.

Thus Z(t+1)+Z(t-1)=2 delta(t), while the second difference of delta
is -g n Z(t)/2. Elimination on a mode exp(-i omega t) gives

    4 sin²(omega/2) cos(omega) = g n/2
    cos(omega_low) = (1 + sqrt(1-g n))/2.

This branch needs 0 < n <= 8/pi < 3 and small coherent phase changes.
The asymptote omega ~ sqrt(pi n/16) additionally needs g n small.
Here n is mobile charge per site for the uniform walk. Other schedules
can have other dispersions. The phase obstruction below does not use
this dispersion.

### 1. A responding mixer costs at least four units

Consider the first channel magnitude that differs between the sourced
walk and its source-off twin. Before it, all corresponding magnitudes
agree. A permutation and a unit-modulus hop send each output channel
to exactly one slot. Neither can create that first difference. A mixer
has outputs of squared magnitudes

    |a|² + |b|² ± 2 Re(a conjugate(b)).

If either input vanishes in one history, it vanishes in both and this
pair cannot create the difference. Therefore some pair has two nonzero
Gaussian integers in the full history, of combined weight at least two.
The pre-mix scale k=|K|/2^m is a positive even integer because the
next mixer must halve it exactly. The local absolute charge of this
species is at least 2k >= 4. Common factors in the amplitudes cannot
waive the scale check. Routing, delayed mixers and unequal sign clocks
do not change the argument.

This is a bound on the first conversion of self-field phase to weight
for a sourced walk, K nonzero. An externally driven K=0 probe can see
an imposed field. Previously changed weights can travel through empty
space. Neither case needs fresh interference. In v0.3 each sign mixes
separately. Opposite charges can cancel in Gauss's law while both
populations are large. No cancellation lowers the cost of a butterfly.

In fact, let Qc=|K| n0 and let M be the number of mixes of one sign.
At mix r, disjoint pairs with both inputs occupied each use at least
2|K|/2^(r-1) units. Their number over the whole history is at most

    sum[r=1..M] n0 2^(r-1)/2 = n0(2^M-1)/2 < Qc/2,

since 2^M divides |K|. Sum separately over signs. The maximum M from
a valid nonempty injection is 62. The signed endpoint K=−2^63 in v0.2
would overflow the positive pinned background at any occupied site.
v0.3 requires positive signed-int64 K. Waiting can spread these events
out. After the final mix, future fields cannot redirect weights through
prescribed permutations. Earlier deflections can still repeat.

### 2. The phase gap survives every choice of preparation

Expand the *actual* walk along its paths with that history's fields
held at their realized values. This conditional expansion is exact even
with backreaction. Every path coefficient contains an initial amplitude,
coin signs and factors i raised to integer powers. The electric update
adds −E/4 modulo four on legal links. Temporal and reverse transports,
any integer phase charge, changes of winding, and long products stay
in the same group. Compare the relative transport multiplier of any
two paths contributing to one output against their matched disconnected
counterparts. Common endpoint phases cancel. Include the initial phase
at each origin if comparing gauges. The field-induced ratio z obeys

| z | 1 | i | −1 | −i |
|---|---:|---:|---:|---:|
| squared chord from 1 | 0 | 2 | 4 | 2 |

If all contributing relative changes have principal magnitude below
pi/2, every ratio equals one. All cross terms and hence every weight
agree. Conversely a weight response requires at least one finite jump.
This applies to a nonuniform carrier whose *initial* phase differences
may themselves be arbitrarily fine. It compares field-induced changes
of path factors, without treating the phase of a sum as a fourth root.

There is a quantitative impediment to approximating the linearization.
For any target rotation exp(i h) with |h| < pi/4 the nearest fourth
root is 1. Even the best discrete approximation has error at least
|exp(i h)-1|, the size of the entire target perturbation. This survives
any positive weighting in a pathwise norm. Even averaging same-reference
multipliers with nonnegative weights summing to one gives
1-Re(mean z) >= |Im(mean z)|. A coherent rotation needs a second-order
real loss and a first-order imaginary change. Rare quarter turns cannot
supply that tangent.

These are local and pathwise claims. They exclude the weak coherent
feedback limit for every preparation of the current contracts. They
leave open a different macroscopic law based on sparse strong events,
cancellations under a projection, and finite-amplitude oscillations.
A low box mean alone cannot establish which regime is being measured.

### 3. Exact alias in the three-density sweep

With vacuum, zero initial fields and identical initial links, multiply
all incident amplitudes by three, keeping K, q and the external inputs
fixed. At genesis the fields scale by nine. Suppose this scaling and
the amplitude ratio hold at a slice with identical links. The difference
between the next electric kicks is −8(E/4), a multiple of four because
the smaller history steps legally. The new links coincide. Coin,
routing and transport are linear for those links, so amplitudes remain
tripled. Every signed crossing scales by nine, even with different mix
counts for the two signs. Vacuum Faraday and Ampere are linear in the
fields and currents, hence B and E again scale by nine. This closes the
induction at every common legal tick. Passive work accounts need not
scale the same way.

The argument works for any odd integer amplitude factor s since
s²=1 mod 4. In particular the first and third rows of a fixed-shape
1:4:9 sweep have identical normalized records, including any modulation
or spatial average of normalized currents. They cannot have different
fundamental frequencies. This stronger conclusion needs no restriction
on the size of a phase jump. It does require common amplitude scaling
and the stated vacuum assumptions. Changing routing or carrier with
density, or adding a nonlinear token current, need not respect the alias.

## What the checks found

| Check | Registered | Observed | Verdict |
|---|---|---|---|
| L, one pair | 15360 comparisons, 6144 at cost <=2 | 15360, 3072 at cost <=2 | FAIL |
| L, changed outputs | 0 low, 2304 at cost four | 0, 2304 | PASS |
| L4, whole site | 110592 comparisons, 12288 low | 110592, 12288 low | PASS |
| L4, changed outputs | 0 low, 7680 EN, 7680 WS | 0, 7680, 7680 | PASS |
| B, 4 by 4 trajectories | 24 of 64 change against both controls | 24, split 0/8/8/8 by turn | PASS |
| S, 1024 by 3 trajectories | Both models match the table below | All rows match | PASS |

The first invocation stopped in L at the count assertion before any
trajectory, with zero stdout bytes. Of the 40 inputs, eight have k=2
and weight one. The other eight weight-one inputs have k=4 and cost
four. The low subtotal is 8 times 16 exponent combinations times 24
routes. I had included both groups. The original registration is
unchanged. I then froze L4 after seeing L and before any L4, B or S
run. L4 overlaps L, so these are deterministic cross-checks and cannot
be pooled as independent evidence. L4 covers all four channels through
cost four because w<=2 leaves each Gaussian component in {−1,0,1}.
There are 16 choices of a single unit and 16 choices of a single
diagonal. Two different occupied channels give 6 times 16 more choices
at weight two. Only two units in the same pair can respond.

B shows the bound is sharp in a real field history. For b=d=q=1,
the extra east stripe drives Ex to −4 at x=1 on tick one. Two streams
bring (i,i,0,0) to (2,0) at local charge four. The last mixer sends
east and north weights (4,0). Either disconnection gives incident
(1,i,0,0) and weights (2,2). Running all residues checks orientation
as well as sensitivity.

For S the detector reads positive east and north arrival weights divided
by s². The local column is the positive charge at the mixer after two
hops. The mean is per sign in each full model. The negative member in
v0.3 matched its disconnected probe's channel weights on every slice.

| s | Mean | Local | v0.2 | K=0 probe | v0.2 q=0 | v0.3 |
|---:|---:|---:|---|---|---|---|
| 1 | 1/64 | 8 | 0,4 | 4,0 | 4,0 | 0,4 |
| 2 | 1/16 | 32 | 4,0 | 4,0 | 4,0 | 4,0 |
| 3 | 9/64 | 72 | 0,4 | 4,0 | 4,0 | 0,4 |

Tick one gives Ex(1,y)=−8s². At tick two Ax there is 2s² modulo
four. Interference therefore switches ports by parity. Empty padding
lowers the mean without reducing the phase jump. The first and third
full histories agreed under the complete scaling test, at every site
and on both signs. The v0.3 off comparison uses the two independent
unsourced probes in the same vacuum. ClosedBlock rejects K=0.
No frequency is assigned to these short sensitivity checks.

## Costed successor proposal, unrun

Changing the link table alone leaves the mixer charge floor. Changing
only charge units leaves the phase gap. A small pilot can remove both
obstacles with exact integer arithmetic. Use a separate contract and
root domain, fixed temporal gauge, uniform curl-free sector only,
a pinned countercharge and no ordinary matter. This is a rational
unit-circle approximation to continuous transport. It would require
new validation and a new registration. It does not implement a general
gauge transformation law for nonuniform fields.

Start on 4 by 4 with i^(x-y)(1,−i,1,−i), one mix per tick, no routes.
Choose s=1,2,3 and charge per initial raw weight K=s²/256 so the
uniform n=4K=s²/64. Let Ex=−Ey=e, e0=2^(−17), theta_x=−theta_y=0.
Use g=355/904, a rational approximation to pi/8. Specify Q=2^30
and the following x-link update, using opposite signs on y.

    theta' = theta - g e
    a = round_to_nearest_even(Q theta')
    D = 4 Q² + a²
    R(a) = (4 Q² - a² + 4 Q a i) / D.

Reverse hops use the conjugate. Reject |a|>Q/256. Apply the complex
numerator by Gaussian integer multiplication, tracking a common
positive denominator L with L0=1, L'=D L. Each orientation has the
same D. The numerator has squared modulus D², so after r mixes the
physical amplitudes have denominator L sqrt(2^r) and charge per squared
numerator is K/(2^r L²). This preserves charge and continuity exactly
with no integer K/2^r test. The link angle is 2 atan(a/(2Q)). Its
error relative to theta' is at most 1/(2Q)+|a/Q|³/12.

To see why one denominator works, remove the plane wave and set
S(a,b)=(i b,−i a) on the EN spinor. Initially WS=S EN. The mixer
anticommutes with S. The EN transport is diag(−i R, i conjugate(R))
and WS has the entries swapped. Hence WS=(-1)^r S EN at slice r.
This gives Jy=−Jx and preserves the assumed opposite link angles.
All sites can compute D locally. Restrict genesis and layer validation
to this invariant sector.

For a concrete integer encoding take Bden=2^(17+r) L², e=U/Bden,
theta=V/(904 Bden), initially (U,V,L)=(1,0,1). Let dw be the arrived
east squared numerator at the head minus the west squared numerator
at the tail of the edge. Implement

    h = V - 355 U
    a = round_even(Q h / (904 Bden))
    Bden' = 2 D² Bden
    V' = 2 D² h
    U' = 2 D² U - 512 s² dw.

The coefficient is 2^17 K. Restore the opposite y update by the
same local rule. Check exact local continuity, Gauss, signed midpoint
field work, norm and replay. Version and hash all parameters, clocks,
L, signed numerators and initial normalization using canonical integer
encodings. The only transport approximation is the specified link map
at the chosen rational g. No floating state or trigonometric table is
needed. The first kick exceeds 3200 phase bins, and g n <=3195/57856.
At any finite Q there is still a dead zone. Take Q to infinity before
the pulse tends to zero, or demand Q times pulse amplitude diverge.
The angle error above then vanishes relative to a small pulse over
fixed time, and the smooth link derivative is one.

**Proposed measurements.** In the smooth limit the same tangent
recurrence applies with the rational g. Low periods in ticks are in
(113.335,113.336), (56.514,56.515), (37.502,37.503), respectively.
These are formula evaluations only. I bracketed 4c(1-c)=g n with
c=cos(2 pi/P) by rational alternating Taylor sums through powers 10
and 12, bounding pi between 3.14159265358979 and 3.14159265358980.
For a future registration compare all 1024 samples with the rational
linear recurrence above, X=Z=delta=0 initially, retaining the high
coin branch. Require both e and v squared residual sums <=1/400 of
their respective reference powers, at least seven downward e crossings
and mean interval within 1% of the low period. Interpolate crossings
at e_t>0>=e_(t+1) with exact fractions. Compare to both controls at
each density. Source-off omits the dw term and keeps e constant even
though the probe can move. Phase-off omits the 355 U term and predicts
zero current and constant e. Require both to fail restoration and
each v record to differ from the full one. Repeat at twice Q and half
pulse separately, demanding the same gates and convergence of traces
scaled by the pulse. For the half pulse replace 17 by 18 and 512 by
1024. These suggested gates have no verdict here.

**Cost per base history.** At Q=2^30, D<2^63, so L needs at most
64512 bits at tick 1024. The raw site weight 4·2^r L² bounds each of
eight signed amplitude components by 65027 bits. Bden<2^130065 at the
last tick. Since |Jx|<=n, |e|<145, and |theta|<65536 even by summing
the absolute field bound. Allow 130096 bits each for two U and two V
numerators. Storing L once per site and deriving Bden costs at most
2210224 bytes across the 16 sites at those bit budgets, before headers,
work accounts, byte padding and scratch space. A single pass costs
16384 site updates, including 131072 large component squares to form
all directed weights, plus phase products and field arithmetic. Bit
work grows with the operands, roughly O(16 T M(T log Q)) for T ticks
and multiplication cost M, using a bounded quotient at rounding.
Three densities, three couplings and three settings give 27 histories,
442368 site updates before replay. The double-Q setting increases
the D bound by two bits per tick. These are size and work estimates,
not timings. General nonuniform denominators and full gauge covariance
are outside this pilot.

## Reproduction and provenance

Base 656009b4ee4cd12c35842ea6a2c74425df415f97. I read AGENTS.md first
and used a local subset with Git blob IDs checked against the pinned
tree. No upstream change. The registrations were frozen and their
digests announced in the conversation in the order described above.
The local order record is not a third-party timestamp. The runner
requires both hashes. Copy the listed bodies in UTF-8 with LF including
the final newline. From the repository root run

    sha256sum runs/2026-12-26_walk_plasma2*REGISTRATION.md
    PYTHONPATH=src python experiments/walk_plasma2.py > XB2.stdout
    sha256sum XB2.stdout
    PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 python -m pytest -q tests/test_walk_plasma2.py
    python experiments/walk_plasma2_mutants.py > XB2.mutants
    sha256sum XB2.mutants

| Bytes | SHA-256 |
|---|---|
| Original registration | 820d1c15e01f8fc65d6b12fb296fb1a4dd6214ebf5037341f038fd1e3c99637c |
| Supplement | d5c59edaa2f4907f548382edee4e4714bfd18415df25106cb46f7cc7f5051b50 |
| XB2.stdout, 926 bytes | 252df25728671ca956657e1bf60282731b337c723c595c8ca93e2ec18ef2e7b0 |
| 828 raw roots, 26496 bytes | 50a5ccc37d229a5e82c2767de5cd31d5f450c35cb1e72f3ca40fd3c1aac4d421 |
| XB2.mutants, LF source files | 9a39f0d6e098a2836ac88a38f615beb08b3b971c8983070bda9b615faa7d6d01 |

Exit zero means reproduction including the original miss. The runner
compares fresh snapshots and 32-byte joint roots at each slice, then
hashes one root per pair in the original registration's order. It
recomputes signed flux from senders and compares with the actual field
and arrivals. A later type annotation and additional checks of L4
control weights and tick-one stripe fields left the stdout unchanged.
CPython 3.12.16 and 3.13.5 agreed byte for byte. The original XB-1
runner reproduced 1bbce5e2a490559b763244a0c9676e254c4297903fffc2de5e83ef0c1bf306c4.

The 30 new pytest tests passed. With nine related modules, 295 passed
on 3.12.16 with pytest 9.2.0 and NumPy 2.3.5. This was a targeted
regression run. Initial subset imports required additional pinned
runner and reference files. One development test incorrectly expected
the two currents on edge zero to cancel. A westbound negative walk
adds to the eastbound positive current there, so Ex is −16. I fixed
that extra expectation without changing the x=1 prediction or model.

    PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 python -m pytest -q tests/test_walk_plasma2.py tests/test_walk_plasma.py tests/test_backreaction.py tests/test_backreaction_oracle.py tests/test_closed_system.py tests/test_closed_system_oracle.py tests/test_coupled_block.py tests/test_quantum_walk.py tests/test_quantum_walk_gauge.py tests/test_lattice_em.py
    python -m ruff check experiments/walk_plasma2*.py tests/test_walk_plasma2.py
    MYPYPATH=src python -m mypy --explicit-package-bases --follow-imports=silent experiments/walk_plasma2*.py tests/test_walk_plasma2.py

Ruff and mypy passed. The mutation harness first passed all nine named
witnesses unchanged. It then compiled one unique live-source edit per
fresh temporary tree. A kill requires exit 1 with exactly the named
test failing during its call, no skips or setup errors. All 13 edits
were killed. The harness prints the SHA-256 of each edited source and
the exact pytest witness. No stdout snapshot test serves as a kill.

### Captured stdout

Strip four leading spaces per line and retain the last LF.

    XB-2 registration_sha256=820d1c15e01f8fc65d6b12fb296fb1a4dd6214ebf5037341f038fd1e3c99637c
    supplement_sha256=d5c59edaa2f4907f548382edee4e4714bfd18415df25106cb46f7cc7f5051b50
    L total=15360 cost_le_2=3072 changes_le_2=0 changes_at_4=2304 registered_cost_le_2=6144 FAIL
    L4 total=110592 cost_le_2=12288 changes_le_2=0 changes_EN=7680 changes_WS=7680 PASS
    B rows=64 changed=24 by_turn=0,8,8,8 controls=PASS
    S per-sign mean and local charge, E,N weights/s^2: v02 source-off phase-off v03
    S s=1 mean=1/64 local=8 0,4 4,0 4,0 0,4
    S s=2 mean=1/16 local=32 4,0 4,0 4,0 4,0
    S s=3 mean=9/64 local=72 0,4 4,0 4,0 0,4
    S negative-probe=PASS alias_s1_s3=PASS controls=PASS
    histories=207 advances=621 replay_pairs=828 audit=PASS
    roots_sha256=50a5ccc37d229a5e82c2767de5cd31d5f450c35cb1e72f3ca40fd3c1aac4d421
    original_numerical_gate=FAIL supplement=PASS reproduction=PASS
    dilute_XB_branch=INACCESSIBLE plasma_signature=NOT_TESTED sqrt_n=UNTESTED

### Captured mutation stdout

    PASS clean=9
    KILL kick-sign 2177dc989ecc5e11aebe2240c7cfdaedb614ddb889ea97b0138172b59168834f test_match_witness
    KILL old-links bd8f9d9ce6c35b751f2481b5104242e10920b0241c9210f30c1e6df02f1e7871 test_match_witness
    KILL ignore-q 948f038c7a4fcab3324fb22b296972be773c7dd739cbf06f319fe30e7df071f6 test_match_witness
    KILL swap-ports c5623a8d7f7587f5a25fee842ee81ead06e372508b0765859da34f388c55e836 test_match_witness
    KILL wrong-Faraday 3262e46a073bafcd0fc98bcaa84f50f2836f77d4ee8509a17fc4cfbe5858fc62 test_scaling_and_false_alias[full]
    KILL minus-sign 828c3548b686db2fda6e9eef40cc0a2f8a77d4f6169a838fdd95f1d48d1e0453 test_closed_edge_and_controls
    KILL omit-minus-y 84c870adefcff100448611fc8eed2bbd82044dfce50645ea91bda7e35b3658b2 test_vertical_negative_current
    KILL round-k 3b0f005952157b3435b8fcdb33046e424306f31dd4add1ed2248d902f377e7f9 test_fractional_scale
    KILL floor-E cae3e21607d735339300d2de5f1d771c7aec359ec97667475b66eabb01fb82b2 test_no_subquantum_electric_step
    KILL live-control 5232900c13d7ffc3229cffa3689ba117e5b4286a3adf8ed78cd5e57289d52a17 test_control_switches
    KILL wrong-port fbde390bcfd33f9fdbbe8030c60a796f80d318bccaf823f103c78359b46318f3 test_match_witness
    KILL skip-root 0a801fe70d6dfce593f72922fc94aa90e4ecf50765328fa5ad443579eebb8564 test_replay_checks_roots
    KILL skip-Ampere c567252fa82ae168597ce40611192062d5697db968a21a0122ae27239a707620 test_audit_catches_uniform_defect
    PASS kills=13/13
