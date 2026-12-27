# XB-9 diagnosis | What paid for the wave?

**XB-9 still fails. XB-9b passes its test of energy attribution.**
The original field and the signed walker account both gained energy.
The prescribed current and link switches have separate work terms. The rule
does not require those terms to agree. The support account pays their
difference. The fixed negative charge carries zero current, so its own
electrical work is exactly zero on every tick.

A second preparation gives the decisive test. Reverse the sign of the
initial amplitudes on alternate sites, leaving the links untouched.
At both fluxes the new and original packets produced identical currents,
orbits and fields at all 125 slices. Changes in the signed walker measure
K were exactly opposite. The field and orbit alone cannot tell us the
sign of that change. It would be unjustified to reverse the damping inequality
or to call a loss on the second branch mechanical damping.

GC, 27 December 2026. Source f86e8c2043e01327e27598da114368f10250e0ab.
[Original plan](2026-12-27_walk_radiate9_REGISTRATION.md) and
[result](2026-12-27_walk_radiate9.md). [XB-9b registration](2026-12-27_walk_radiate9b_REGISTRATION.md).
The same [Radiator](../src/simtheory/contracts/walk_radiate.py) ran throughout.
Its rule is 0x52500008. No contract or old decision changed.

## Where the energy went

All entries below are in physical embedding units of this model.
H denotes the staggered excess above the constant bias energy 2n²,
which is 18,432 on the original 96-square mesh.
The signs of W and L refer to work received from the field and a change
of walker proxy, respectively. Supply drawn from the support account is
minus its change. Figures are rounded only after the exact comparison.

| q | Preparation | ΔK = ΣL | H = -ΣW | S = Σ(W-L) | Sum |
|---|---|---:|---:|---:|---:|
| 16 | One-way | 0 | 5.87468023 | -5.87468023 | 0 |
| 16 | ON | +0.05456182 | 4.47107622 | -4.52563804 | 0 |
| 16 | ON, alternate signs | -0.05456182 | 4.47107622 | -4.41651440 | 0 |
| 32 | One-way | 0 | 4.55209325 | -4.55209325 | 0 |
| 32 | ON | +0.00880876 | 4.24865559 | -4.25746435 | 0 |
| 32 | ON, alternate signs | -0.00880876 | 4.24865559 | -4.23984683 | 0 |

For example, on the first tick E and b start at zero, no phase changes
and E' = -J. Thus W = -sum |J|²/2, L = 0 and the support account pays
the entire initial field energy. It pays this way even in one-way mode.
At q=16 that first energy is 0.0596911 and at q=32 it is 0.0305189.
On later ticks either sign of field work is possible. A negative support
balance is allowed. It does not represent a simulated battery losing
stored mechanical energy.

### Exact identities behind every row

Use normalized arrays, C for the forward plaquette curl, C* for its
periodic transpose, and brackets for a sum over the appropriate edges
or faces. A prime denotes the new slice. The unrounded residual potential
and the magnetic excess advance first.

    a' = a - E/4                 b' = b - C E/4
    E' = E + C* b' - J           div E' = rho' + beta
    H = ( <E,E> + 4<b,b> - <b,C E> ) / 2
    W = <J,E'+E>/2

The uniform magnetic term is constant by periodicity and zero net excess
flux. Twice the electric energy change is <C(E'+E),b'> - 2W.
The other two terms contribute 4<b'+b,b'-b> - <b',CE'> + <b,CE>.
Substitute 4(b'-b) = -CE. The curl terms cancel, leaving ΔH = -W.
This calculation prices the entire field, near and distant.

Write U and U' for normalized hops using the old and new compact links.
For ψ' = U'ψ, unitarity gives <ψ',U'ψ'> = <ψ,U'ψ>. Therefore

    K = -Im <ψ,Uψ>             L = -Im <ψ,(U'-U)ψ>
    ΔK = L                     ΔS = W - L
    Δ(K+H+S) = 0               S_0 = H_0 = 0

S receives W for the prescribed current and -L for changing the
transport phases. The code evaluates W on actual crossings
and L by a separate scatter at changed links. It recomputes H and the
overlap independently. The trace reads those local variables on return
from the unmodified step. Reintegrating the two streams from genesis
checks every stored account coefficient. The sum telescopes even if
K is a poor energy. A reciprocal particle-field law without a third
reservoir would need a reason for ΔK = W or an independently defined
additional interaction energy.

In native units the real basis is 1 and z^k + z^(-k) for 1 ≤ k < q/4,
with z = exp(2πi/q). N is the integer launch norm squared and D_t = N 4^t. Lower-case k, h, s, w and l below
denote integer vectors. Divisors are 4D for k and l, 4D² for h, s and w.

    k_t = 4 k_(t-1) + l_t
    h_t = 16 h_(t-1) - w_t
    s_t = 16 s_(t-1) + w_t - D_t l_t
    D_t k_t + h_t + s_t = 16^t N k_0

The exact worksheet in the handoff is stdout of the --exact command.
It supplies N, k_0 and all 124 ordered w_off, w_on, l_on, m_on vectors
for each q, comma-separated within tab-separated columns. One-way l=0.
m uses the same divisor as l and is explained below. These data determine
every energy account exactly without rerunning a trajectory. The final appendix
here is the readable tick table. J_beta=W_beta=0 for every row, including
genesis. S_off=-H_off and K_off=K_initial throughout.

## Why K rises

### Sign and shape of a single switch

An eigenvalue exp(-i ε) contributes sin ε. The prepared positive-phase
exp(i θ) levels therefore contribute -sin θ. The minus sign agrees
with the registered convention. The prediction assumed that outward
field work would order this spectral quantity like mechanical energy.
Neither the spectrum nor the update supports that assumption.
Even `1-Re<U>`, a nonnegative measure, increased in the original ON cases,
by 0.13504274 and 0.02514082 relative to the controls.

For one oriented edge let P+ and P- select the two opposite arrival
slots. Put A± = <ψ,P± Uψ>, using the old normalized spinor and old links.
If the forward phase changes by δ radians, the reverse changes by -δ.
Taking the negative imaginary part of (exp(iδ)-1)A+ + (exp(-iδ)-1)A-
gives exactly

    L_edge = (1-cos δ) Im(A+ + A-) - sin δ Re(A+ - A-)
    J_edge = 4 ( ||P+ Uψ||² - ||P- Uψ||² )

J is unchanged by either phase on that hop. The next coin can convert
those phases into a different current. L depends on coherence with the
old spinor. For a single instantaneous eigenmode exp(i θ),
the odd term simplifies to -sin δ cos θ J_edge / 4. For that
mode the even term is (1-cos δ) sin θ times the sum of the two arrival
probabilities. For an infinitesimal kick δ = -(2π/q) E_old/4, the linear
eigenmode estimate would give π cos θ J_edge E_old/(8q). This has neither
the normalization nor the time centering of W. The real packet mixes
modes, and the actual compact kick is a staircase.

### Which term won in the original runs?

At each old state the observer also scatters the reflected change
2 links_old - links_new modulo q, obtaining M = L(-δ). This is an
operator evaluation on a fixed state. It never feeds back. The even
term is (L+M)/2 and the odd term is (L-M)/2. Sums were formed at a
common integer denominator before projection. Signs use interval bounds.

| q | Switch ticks / 124 | Changed links counted over time | Positive / negative / zero L | Σ even | Σ odd | ΣL |
|---|---:|---:|---:|---:|---:|---:|
| 16 | 101 | 479 | 61 / 40 / 23 | +0.0670270091 | -0.0124651894 | +0.0545618197 |
| 32 | 96 | 494 | 55 / 41 / 28 | +0.0098706007 | -0.0010618404 | +0.0088087603 |

**The even part of the switch cost outweighed the negative odd part in both cases.** The
first switch actually lowered K at both fluxes. At q=16, t=11, W was
-0.0225488 and L was -0.0027582. At q=32, t=16, W was +0.0011567
but L was -0.0017767. Even the work signs can disagree. In total the
field gained on 76 ticks and returned work on 48 at q=16, versus 79
and 45 at q=32. Changing the sign of K would still leave a
large discrepancy.
The magnitude of its net change is only about 1.22% and 0.207% of
the respective field gains. In fact the ticks with **no switch** alone
added a net 1.90899684 and 2.54023207 to H, with ΔK exactly zero.

The separation quantifies the effect of the actual finite kicks.
It cannot predict a trajectory under a smooth law. Subtracting the even
term during analysis leaves the actual spinors unchanged. A smooth law
would have to evolve its own history. Neither flux test is a phase-resolution convergence scan.

### Contrast with XB-1

The [XB-1 plan](2026-12-25_walk_plasma_REGISTRATION.md) and
[record](2026-12-25_walk_plasma.md) identify a different obstruction.
Uniform, unrouted Hadamard pairs used quarter turns. To permit T consecutive
mixes the source scale K_src was divisible by 2^T. At mix r the differential
current (4 K_src / 2^r) Re(E* N - W* S) was a multiple of 16 for
r ≤ T-2. Here E,N,W,S are ports. Dividing by four gave full turns in
the relative phase, invisible to the next relevant interference. The pure displacement
left the field constant. The tilt v repeated (-128,0,128,0)/16385 even in controls, giving
1:1:1 instead of 1:2:3 at densities 1:4:9. A short stream-first schedule
did show feedback. The plasma claim failed on its own registered test.

XB-9 uses Z_16 or Z_32 links, a spatially varying Grover walk and an
unrounded accumulator sampled by nearest integer with ties to even.
Four is both the mobile charge and the divisor-growth factor here.
It is not the phase-group order. The first actual switches at 11 and 16
altered density and E at 12 and 17. XB-1's phase invisibility does not
explain this response. Finite phase steps matter in both studies, but
a positive ΔK is no universal consequence of integer arithmetic.

## The countercharge and the orbit

Radiator.start fixes beta=-rho_0. Radiator.step multiplies its numerator
by four when D quadruples. Thus beta stays fixed in physical units and
has no current in Ampere's law. The prescribed uniform bias has zero
curl-adjoint and no time-dependent work term either. Simply making
beta follow the packet while retaining this J would violate continuity
and Gauss. A replacement source with its own countercurrent needs a
different rule. Every original run is already globally neutral.

### What the pinned profile can do indirectly

On the periodic grid project E onto gradients with symbol
g = (exp(i k_x)-1, exp(i k_y)-1), P_L = g g† / (g† g) and P_L(0)=0.
Gauss determines E_L from rho-rho_0. Since P_L C* = 0, ΔE_L = -P_L J,
so ΔH_L = -<J,P_L(E+E')>/2 for H_L=||E_L||²/2. The spatial mean field
has its own energy area times |mean E|²/2. The rest contains the
transverse electric field and the entire magnetic shadow term because
C E_L=0. This remaining energy includes near fields. It cannot be called
integrated radiated power. These projections used floating copies only.

| q | Mode | H_L at 124 | Mean electric | Transverse shadow | H_L / H |
|---|---|---:|---:|---:|---:|
| 16 | One-way | 0.340927 | 0.003137 | 5.530616 | 5.80% |
| 16 | ON | 0.419518 | 0.005030 | 4.046528 | 9.38% |
| 32 | One-way | 0.562956 | 0.010339 | 3.978798 | 12.37% |
| 32 | ON | 0.759530 | 0.016834 | 3.472292 | 17.88% |

Feedback left more energy in the part tied to charge separation at
both endpoints, even as total H fell relative to one-way. The transverse
reduction was larger. The largest absolute step residual in the
longitudinal work balance was below 3.0 × 10⁻¹⁶. A separate floating
midpoint product agreed with projected exact W within 5.6 × 10⁻¹⁷.

Through the first switch, the maxima of |a_L| and |a-a_L| were
0.331630 and 0.229876 at q=16, 0.356281 and 0.230948 at q=32. Neither
component alone reached half a count anywhere. The full potential
reached 0.507662 and 0.530566. For example, the first q=16 row includes
-0.307637 plus -0.196408, while a q=32 edge had -0.319028 plus -0.211538.
The charged profile thus participates in the first feedback decision.
One cannot assign that switch to a returning far wave. The switch precedes
the registered outer detections at 40 and 37. The subsequent coupling is
nonlinear, so projecting the observed history cannot remove its past.

### Neutral controls inside the rule

In the registered one-hop control, each vertex of a plaquette sends one
unit to the next vertex. The two currents into and out of each corner
balance. On both q grids in both gauges, rho stayed exactly equal to
-beta at every site, div J=0, E=-J, H=2, W=-2, L=0 and S=-2.
This checks the first tick only.

A separate retrospective control maintains pointwise neutrality through
all 124 hops. On n=2q take r_x=1 on the q columns starting at x=q/2
and zero elsewhere. At every y set the four slots to

    (r_x, -[x=q/2], -r_(x-1), [x=3q/2]).

The zero site sum makes the coin negate this vector. The bias is a half
turn on each occupied vertical column. With unchanged links horizontal
slots are restored and vertical slots swap. Site charge is constant.
Two opposite vertical currents of magnitude u=4/[n(2q+2)] alternate
in sign, with no mean or divergence. The magnetic excess is nonzero
at tick 2. The [strip check](../experiments/walk_radiate9_neutral.py)
solves the forced Fourier recurrence, bounds |a| by 2u(1+n)/12 < 1/2
and verifies each 2D state against a separate 1D integer field and work
calculation. The ON law never switches a compact link in the strip runs.
Only the horizontal slots overlap across one step. This gives real
overlap q/(q+1) and exactly zero K.

| q | H at 1 | H at 124 | peak absolute a | K throughout | S throughout |
|---|---:|---:|---:|---:|---:|
| 16 | 1/2312 | 0.000278499004 | 0.00105808146 | 0 | -H |
| 32 | 1/17424 | 0.000038066547 | 0.00026605855 | 0 | -H |

These currents load a transverse field while separation stays zero.
This control changes the launch. It neither reproduces the circulating
packet nor isolates a numerical damping rate for that packet.

### What the smaller frequency means

The registered fit c_(t+1) ≈ u c_t + v has fixed point c* = v/(1-u).
With r_t=c_t-c*, the normal equations give

    u = sum conj(r_t) r_(t+1) / sum |r_t|²

Hence arg u is a circular mean of angular increments weighted by
|r_t| |r_(t+1)|. Net winding uses their ordinary unweighted sum.
These differ when the orbit distorts. Both statistics below use all
124 increments. The rigid residual is the RMS of r_(t+1) - exp(i arg u) r_t.

| q | Mode | Fit f | Winding / 124 | Unweighted circular f | SD radius | Rigid residual |
|---|---|---:|---:|---:|---:|---:|
| 16 | One-way | 0.0506643 | 0.0506643 | 0.0506643 | 0.000300 | 0.000165 |
| 16 | ON | 0.0366183 | 0.0452051 | 0.0449466 | 0.461222 | 0.140347 |
| 32 | One-way | 0.0361878 | 0.0361878 | 0.0361878 | 0.000001 | 0.00000048 |
| 32 | ON | 0.0311356 | 0.0365256 | 0.0365154 | 0.485901 | 0.127117 |

The fits dropped by 27.72% and 13.96% relative to the XB-7 frequencies.
At q=16 even the winding rate fell. At q=32 the packet completed
slightly more turns than in one-way mode. Taking the unweighted circular
mean nearly recovers the winding rate at each q. Weighting by radius
accounts for most of the difference with the fitted rate. The radius and the step angles both vary. A falling fit frequency
alone does not establish a uniform slowdown or an energy loss. The identical partner
orbit with the opposite ΔK also excludes a unique sign inference from
the fit.

The field peak probes earlier motion at a distance. Four outward signs
and a peak within 8% of XB-7 do not demonstrate locking to the ON fit.
At q=16 ON the radius and fitted frequency both failed and the east-west
correlation was -0.484755 against a strict cutoff below -0.5. At q=32
ON the fitted frequency failed. In both q=32 modes arrival ticks 21 and
37 were early by three ticks beyond the allowed windows. Delay 16 passed.
These misses and both original damping failures remain in the conjunction.

## XB-9b | What can actually be predicted?

On an even torus P(x,y)=(-1)^(x+y) commutes with the local coin and
anticommutes with every nearest-neighbour hop, including both seams.
For the new packet Pψ_0 keep the links fixed at launch. The same site
weights give the same beta. By induction the same E and a produce the
same next links. The new state is (-1)^t Pψ_t, with unchanged port
weights, current, fields, work W and every trajectory observable built
from them. Meanwhile the overlap changes sign. This is a π shift of Floquet
branch at fixed links. A gauge transformation would transform the links
as well and preserve the overlap.

    K* = -K                 L* = -L
    S* = S + 2(K-K_0)       (K+H+S)* = -(K+H+S)

Here * denotes the partner and H excludes the uniform constant. The
coefficient tests cover every slice, including the steps without a
switch. The old signs were known when the plan was written. The new
content is their reversal with identical current, wave and orbit.

The checkerboard preparation had a nonzero switch cost and the original
four outward signs in each pair. The additional registered one-site
control confines the state to one alternating sublattice. Its one-hop
overlap and L are identically zero by disjoint support. Each q and gauge
gave H_1=8, a +1 seam kick at tick 2 and S=-H through tick 8.
This is a direct example of a working link switch with no overlap cost.

All 14 single-fault probes were detected. Eight are source substitutions
in an isolated module, five change the preparation or the checked
symmetry and one opens the current loop. A named invariant or observable
must fail. Syntax failures, arbitrary exceptions and baseline failures
cannot count. The original 35 XB-9 mutants are a separate unchanged suite.

A mechanical damping study would first need a defined particle energy
and a derivation of its exchange with the field and any support degrees
of freedom. It would also need controls for the longitudinal response
and a resolved phase limit. This rule alone does not supply those inputs.

## Reproduction and integrity

The local registration digest, frozen before any GC dynamics, is

    a2eadf48e0028399c221e1aa9e244a44596854b344e21bafa13692e7d6815ee1

The local subset commit is 8ee94beed78fe25ecef11d9f12165418458537a2.
It records ordering locally and supplies no independent timestamp.
The XB-9 plan digest remains
71bc666030de62f0afbf45a6c866a1917f9bd0aa47a9e4f65d7cdac8b17a381d.
The contract SHA-256 is
32b9c7c2db69114eabc5b305f7307f8d954127cb435875df908c4ab9155ce6e9.
I used 72 distinct files retrieved from the pinned base through GitHub,
checking content and Git blob identities. This was a source subset.
The registration, contract, fixtures and old output blocks are untouched.

On Linux with CPython 3.12.16 and NumPy 2.3.5, use a fresh checkout of
the stated base, add these handoff files verbatim and run from the root.
The order below is suitable for a smaller machine. All paths are relative
to the checkout. Give the run a fresh, private xb9b_records directory.
The replay cache uses local Python pickle files from this run only.
Never load untrusted cache files.

    export PYTHONPATH=src:. OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
    export PYTHONHASHSEED=0 LC_ALL=C.UTF-8 PYTHONDONTWRITEBYTECODE=1
    sha256sum runs/2026-12-27_walk_radiate9b_REGISTRATION.md
    python -u experiments/walk_radiate9b_capture.py 16
    python -u experiments/walk_radiate9b_capture.py 32
    python -u experiments/walk_radiate9b_metrics.py 32 16
    python -u experiments/walk_radiate9b_replay.py 32 on
    python -u experiments/walk_radiate9b_replay.py 32 off
    python -u experiments/walk_radiate9b_replay.py 16 on
    python -u experiments/walk_radiate9b_replay.py 16 off
    python -u experiments/walk_radiate9b_replay.py report > reference.out
    python -u experiments/walk_radiate9b_controls.py > controls.out
    python -u experiments/walk_radiate9b.py reference.out controls.out
    python experiments/walk_radiate9b.py --exact > exact.out
    python experiments/walk_radiate9b.py --ticks > ticks.out
    python experiments/walk_radiate9_neutral.py
    python experiments/walk_radiate9_mutants.py
    PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 python -m pytest -q tests/test_walk_radiate9*.py

The first four-way replay lost a worker (BrokenProcessPool, cause
undetermined). I restarted all four reference cases independently
from genesis. All 236 earlier per-slice records matched the prefixes of
the new files byte for byte. The replay wrapper runs the original
paired() in each case and caches its actual return. The report action
supplies those four results in place of the process pool to the original
run(). That preserves the original gauge comparison, measurements,
reporting and verdict. No saved transcript was substituted. Later
duplicate launch requests reused completed cases through a lock.
The observer evaluates reflected changes on the immutable old spinor and
new link arrays. No measurement, digest, cache or control enters a hop.

For each q the original ON reference and both independent partner
evolutions agreed on all 125 normalized state records. Transform B back
to A, undo the predicted sign only on the partner spinor, and concatenate
protocol-5 dumps of nested integer lists for psi,rho,beta,j,e,b,a,links
in that order. SHA-256 each record, then SHA-256 the 125 raw digests.
D and t are checked separately. Account comparisons are direct integer
vector equalities. The original A and B gauges are compared directly by
the original runner. The second partner run used gauge B to repeat the
orbit and detector analysis. All 27 returned values, lists and decisions
per q match the original ON result before display rounding. No gauge is
counted as an independent statistical replication.

The original eight trajectories comprised 992 transitions. The four
additional partner runs comprised 496. Both original output streams,
including the original FAIL and 35/35 mutant detections, matched their
published blocks. The main report is 4,888 bytes with SHA-256
e448baa43a11260ab998761c805dcb94488ccf05300709f38c824933c797c66b.
The exact work worksheet is 429,847 bytes with SHA-256
c9015c657306fa96132a745b9d42cc8f3235f79394e0fabe52654eb71d4f459e.
An independent integer readback of its columns reconstructed K,H,S
for both modes and both partners at every tick.

One extra audit unit test initially assumed the small interference
probe had nonzero L when a link changed at tick 2. The exact value
there was zero. The final test checks that zero and the nonzero
tick-4 vector (128,-112,32,16). This is a test of the observer, outside
the registered predictions. An initially starved neutral-strip process
was interrupted and restarted unchanged. Source formatting preserved
the parsed dynamics. Scheduling, type annotations, fault labels and
the full-precision comparison were refined without changing the launch
or gates. The final focused tests passed 31/31 (pytest 9.2.0).
Ruff 0.17.8 check and format --check and mypy 2.5.0 passed on all
seven new Python files.

Separate replays covered every XB-3 through XB-8 family and DB and
EA. The handoff labels each output with its command. Two concurrent
queues capped each pool at two workers, with single-threaded BLAS.
They changed scheduling and recorded completion times only. All 20
actual runs exited zero with empty stderr. Eighteen outputs matched
the published Markdown blocks byte for byte, after stripping the
four-space presentation indent where applicable. DB --predict is the
prediction prefix. EA and its mutant matched the archived lengths and
SHA-256 digests in the XB-9 note. XB-7 retained its failed conjunction.
Older files do not import any new code. Together with the XB-9 main
and mutant runs, this checks 22 historical streams.

The handoff separates raw stdout and stderr and hashes both, including
the empty streams. The interrupted attempts and initial test failure
are labelled separately. No IBM services or hardware were used.

## Tick-by-tick accounts

Each row gives the state after hop t and the work during that hop.
n counts changed oriented positive links. K,H,S,W,L,dS belong to ON.
dS = W-L. H_long is the projected H_L. H_off and W_off give the
one-way history. t=0 gives the initial state. Display precision is
six decimals. Use the exact worksheet for cancellation or small entries.

~~~text
q=16  K_initial=-0.553207051099
  t   n          K         H          S          W          L         dS      H_long       H_off       W_off
  0   0  -0.553207  +0.000000  +0.000000  +0.000000  +0.000000  +0.000000  +0.000000  +0.000000  +0.000000
  1   0  -0.553207  +0.059691  -0.059691  -0.059691  +0.000000  -0.059691  +0.014252  +0.059691  -0.059691
  2   0  -0.553207  +0.230262  -0.230262  -0.170571  +0.000000  -0.170571  +0.055572  +0.230262  -0.170571
  3   0  -0.553207  +0.488259  -0.488259  -0.257997  +0.000000  -0.257997  +0.119803  +0.488259  -0.257997
  4   0  -0.553207  +0.800549  -0.800549  -0.312290  +0.000000  -0.312290  +0.200476  +0.800549  -0.312290
  5   0  -0.553207  +1.130846  -1.130846  -0.330297  +0.000000  -0.330297  +0.289480  +1.130846  -0.330297
  6   0  -0.553207  +1.445529  -1.445529  -0.314683  +0.000000  -0.314683  +0.377888  +1.445529  -0.314683
  7   0  -0.553207  +1.717710  -1.717710  -0.272181  +0.000000  -0.272181  +0.456822  +1.717710  -0.272181
  8   0  -0.553207  +1.929805  -1.929805  -0.212095  +0.000000  -0.212095  +0.518375  +1.929805  -0.212095
  9   0  -0.553207  +2.074362  -2.074362  -0.144557  +0.000000  -0.144557  +0.556363  +2.074362  -0.144557
 10   0  -0.553207  +2.153327  -2.153327  -0.078964  +0.000000  -0.078964  +0.566991  +2.153327  -0.078964
 11   2  -0.555965  +2.175876  -2.173117  -0.022549  -0.002758  -0.019791  +0.549117  +2.175876  -0.022549
 12   4  -0.553887  +2.153702  -2.153021  +0.022174  +0.002078  +0.020096  +0.503469  +2.155411  +0.020464
 13   0  -0.553887  +2.098864  -2.098184  +0.054837  +0.000000  +0.054837  +0.435054  +2.106592  +0.048819
 14   0  -0.553887  +2.028282  -2.027602  +0.070582  +0.000000  +0.070582  +0.353895  +2.042922  +0.063670
 15   0  -0.553887  +1.951923  -1.951243  +0.076359  +0.000000  +0.076359  +0.267381  +1.975692  +0.067230
 16   0  -0.553887  +1.877477  -1.876796  +0.074446  +0.000000  +0.074446  +0.182482  +1.914273  +0.061420
 17   0  -0.553887  +1.815538  -1.814857  +0.061939  +0.000000  +0.061939  +0.108420  +1.866371  +0.047902
 18   0  -0.553887  +1.775655  -1.774975  +0.039883  +0.000000  +0.039883  +0.051505  +1.838205  +0.028166
 19   0  -0.553887  +1.767576  -1.766896  +0.008079  +0.000000  +0.008079  +0.020265  +1.834387  +0.003818
 20   1  -0.549554  +1.798731  -1.802384  -0.031155  +0.004334  -0.035489  +0.019507  +1.857748  -0.023360
 21   0  -0.549554  +1.869588  -1.873241  -0.070857  +0.000000  -0.070857  +0.048699  +1.908746  -0.050998
 22   0  -0.549554  +1.967420  -1.971074  -0.097832  +0.000000  -0.097832  +0.103521  +1.985250  -0.076504
 23   1  -0.551383  +2.075385  -2.077209  -0.107964  -0.001829  -0.106135  +0.174743  +2.082758  -0.097508
 24   0  -0.551383  +2.177315  -2.179140  -0.101931  +0.000000  -0.101931  +0.253848  +2.194704  -0.111946
 25   2  -0.555793  +2.272116  -2.269530  -0.094801  -0.004410  -0.090391  +0.338436  +2.312878  -0.118175
 26   2  -0.559266  +2.351413  -2.345354  -0.079297  -0.003474  -0.075823  +0.418397  +2.428421  -0.115543
 27   4  -0.571517  +2.424082  -2.405772  -0.072669  -0.012251  -0.060418  +0.493641  +2.532895  -0.104474
 28   2  -0.570324  +2.501974  -2.484857  -0.077892  +0.001193  -0.079085  +0.564783  +2.619012  -0.086117
 29   4  -0.571163  +2.587647  -2.569691  -0.085673  -0.000839  -0.084834  +0.629805  +2.681370  -0.062358
 30   2  -0.569087  +2.668056  -2.652176  -0.080409  +0.002076  -0.082485  +0.678646  +2.717142  -0.035772
 31   0  -0.569087  +2.725495  -2.709615  -0.057439  +0.000000  -0.057439  +0.702666  +2.726064  -0.008922
 32   2  -0.567332  +2.746452  -2.732326  -0.020957  +0.001755  -0.022711  +0.697281  +2.710536  +0.015528
 33   2  -0.562769  +2.730874  -2.721312  +0.015578  +0.004564  +0.011014  +0.663649  +2.675329  +0.035207
 34   3  -0.548758  +2.676586  -2.681035  +0.054288  +0.014011  +0.040278  +0.604373  +2.627258  +0.048071
 35   0  -0.548758  +2.590770  -2.595219  +0.085816  +0.000000  +0.085816  +0.527021  +2.574541  +0.052717
 36   0  -0.548758  +2.490322  -2.494771  +0.100448  +0.000000  +0.100448  +0.442831  +2.525838  +0.048704
 37   3  -0.548424  +2.400082  -2.404864  +0.090240  +0.000334  +0.089907  +0.358085  +2.489528  +0.036309
 38   4  -0.545324  +2.341516  -2.349399  +0.058566  +0.003101  +0.055465  +0.281085  +2.472851  +0.016678
 39   1  -0.546064  +2.325686  -2.332829  +0.015830  -0.000740  +0.016570  +0.217319  +2.481101  -0.008250
 40   1  -0.544529  +2.348824  -2.357501  -0.023138  +0.001534  -0.024672  +0.178747  +2.517110  -0.036009
 41   2  -0.544850  +2.393617  -2.401973  -0.044793  -0.000321  -0.044472  +0.168016  +2.580900  -0.063790
 42   2  -0.540449  +2.449456  -2.462213  -0.055839  +0.004401  -0.060240  +0.193973  +2.669692  -0.088792
 43   1  -0.539036  +2.531901  -2.546072  -0.082445  +0.001413  -0.083859  +0.261899  +2.778168  -0.108476
 44   1  -0.538959  +2.660036  -2.674283  -0.128135  +0.000077  -0.128211  +0.368437  +2.898969  -0.120801
 45   1  -0.539403  +2.842123  -2.855927  -0.182088  -0.000443  -0.181644  +0.505445  +3.023450  -0.124481
 46   1  -0.540176  +3.051773  -3.064804  -0.209649  -0.000773  -0.208876  +0.647437  +3.142747  -0.119297
 47   5  -0.548913  +3.247057  -3.251351  -0.195284  -0.008737  -0.186547  +0.773764  +3.248390  -0.105643
 48   4  -0.560355  +3.387578  -3.380430  -0.140521  -0.011443  -0.129079  +0.860699  +3.333308  -0.084918
 49   4  -0.559011  +3.470694  -3.464891  -0.083116  +0.001345  -0.084461  +0.901158  +3.392598  -0.059290
 50   7  -0.566412  +3.492951  -3.479746  -0.022257  -0.007402  -0.014856  +0.895330  +3.423939  -0.031341
 51   6  -0.569270  +3.450577  -3.434514  +0.042375  -0.002858  +0.045232  +0.835169  +3.427734  -0.003795
 52   1  -0.569271  +3.377719  -3.361656  +0.072858  -0.000001  +0.072858  +0.742736  +3.407130  +0.020604
 53   6  -0.563899  +3.295868  -3.285175  +0.081851  +0.005371  +0.076480  +0.634006  +3.367777  +0.039353
 54   5  -0.558204  +3.203113  -3.198116  +0.092755  +0.005695  +0.087060  +0.513420  +3.317177  +0.050600
 55  12  -0.548379  +3.124208  -3.129036  +0.078905  +0.009825  +0.069079  +0.395519  +3.263910  +0.053267
 56   4  -0.547943  +3.065162  -3.070426  +0.059046  +0.000435  +0.058611  +0.290703  +3.216940  +0.046970
 57   6  -0.549625  +3.020553  -3.024135  +0.044609  -0.001681  +0.046291  +0.204580  +3.184675  +0.032265
 58   4  -0.543904  +2.991415  -3.000718  +0.029138  +0.005721  +0.023416  +0.150743  +3.174041  +0.010634
 59   4  -0.543816  +2.973090  -2.982481  +0.018325  +0.000087  +0.018237  +0.128289  +3.189724  -0.015683
 60   1  -0.543829  +2.980126  -2.989504  -0.007036  -0.000013  -0.007023  +0.140494  +3.233818  -0.044093
 61   3  -0.541084  +3.024993  -3.037116  -0.044867  +0.002746  -0.047612  +0.185649  +3.305476  -0.071658
 62   4  -0.540654  +3.111004  -3.123557  -0.086011  +0.000430  -0.086440  +0.252445  +3.400981  -0.095506
 63   5  -0.539401  +3.224861  -3.238667  -0.113857  +0.001253  -0.115110  +0.331157  +3.514229  -0.113248
 64   3  -0.536677  +3.349060  -3.365590  -0.124200  +0.002723  -0.126923  +0.412861  +3.637506  -0.123277
 65   5  -0.539972  +3.457317  -3.470552  -0.108257  -0.003295  -0.104962  +0.484748  +3.762007  -0.124500
 66   2  -0.541318  +3.550668  -3.562557  -0.093351  -0.001345  -0.092005  +0.545445  +3.878847  -0.116841
 67   5  -0.542060  +3.621161  -3.632308  -0.070494  -0.000742  -0.069751  +0.586928  +3.980115  -0.101268
 68   3  -0.543757  +3.678715  -3.688165  -0.057554  -0.001697  -0.055857  +0.618404  +4.059354  -0.079239
 69   3  -0.544806  +3.710680  -3.719081  -0.031964  -0.001049  -0.030916  +0.632716  +4.112164  -0.052810
 70   5  -0.545976  +3.720948  -3.728179  -0.010268  -0.001170  -0.009098  +0.627735  +4.136837  -0.024674
 71   4  -0.542258  +3.713854  -3.724803  +0.007094  +0.003717  +0.003376  +0.598756  +4.134424  +0.002413
 72   8  -0.540678  +3.701260  -3.713789  +0.012594  +0.001581  +0.011014  +0.553963  +4.108637  +0.025787
 73   5  -0.540490  +3.670811  -3.683528  +0.030449  +0.000187  +0.030262  +0.495135  +4.065515  +0.043122
 74   7  -0.538502  +3.628054  -3.642759  +0.042757  +0.001988  +0.040768  +0.433816  +4.012994  +0.052520
 75   5  -0.531672  +3.573947  -3.595482  +0.054107  +0.006829  +0.047277  +0.374333  +3.960032  +0.052962
 76  14  -0.528518  +3.529912  -3.554601  +0.044035  +0.003154  +0.040881  +0.327981  +3.915674  +0.044358
 77   1  -0.528522  +3.493911  -3.518597  +0.036001  -0.000003  +0.036004  +0.292780  +3.888081  +0.027593
 78  10  -0.527509  +3.475769  -3.501468  +0.018142  +0.001013  +0.017129  +0.266328  +3.883678  +0.004403
 79   3  -0.530015  +3.473554  -3.496746  +0.002216  -0.002506  +0.004722  +0.250582  +3.906576  -0.022898
 80   4  -0.530094  +3.496225  -3.519338  -0.022672  -0.000079  -0.022592  +0.264586  +3.958115  -0.051539
 81   5  -0.535682  +3.542645  -3.560169  -0.046419  -0.005588  -0.040831  +0.300169  +4.036696  -0.078581
 82   6  -0.535284  +3.614604  -3.632527  -0.071959  +0.000398  -0.072357  +0.358685  +4.138071  -0.101374
 83   5  -0.534350  +3.710283  -3.729140  -0.095679  +0.000934  -0.096613  +0.432749  +4.255790  -0.117719
 84   3  -0.534251  +3.804488  -3.823443  -0.094205  +0.000099  -0.094304  +0.497507  +4.381651  -0.125861
 85   4  -0.532640  +3.908480  -3.929047  -0.103992  +0.001612  -0.105604  +0.566532  +4.506571  -0.124920
 86   3  -0.530606  +3.992941  -4.015542  -0.084461  +0.002033  -0.086495  +0.614583  +4.621602  -0.115030
 87   1  -0.528843  +4.073012  -4.097376  -0.080071  +0.001764  -0.081835  +0.654607  +4.718665  -0.097063
 88   2  -0.529655  +4.129835  -4.153388  -0.056823  -0.000812  -0.056011  +0.674668  +4.791535  -0.072870
 89   6  -0.528535  +4.178688  -4.203360  -0.048853  +0.001120  -0.049972  +0.684629  +4.836517  -0.044982
 90   6  -0.528633  +4.195106  -4.219680  -0.016418  -0.000098  -0.016320  +0.674193  +4.852875  -0.016358
 91   4  -0.524767  +4.185237  -4.213677  +0.009869  +0.003865  +0.006003  +0.648008  +4.842673  +0.010202
 92   1  -0.523924  +4.137647  -4.166930  +0.047590  +0.000843  +0.046748  +0.595717  +4.810587  +0.032086
 93   3  -0.523608  +4.084230  -4.113829  +0.053417  +0.000316  +0.053100  +0.538405  +4.763504  +0.047082
 94  12  -0.516685  +4.024013  -4.060535  +0.060217  +0.006923  +0.053294  +0.473129  +4.709796  +0.053709
 95   3  -0.516596  +3.953389  -3.990000  +0.070624  +0.000089  +0.070535  +0.393939  +4.658402  +0.051394
 96   7  -0.516642  +3.887127  -3.923692  +0.066262  -0.000046  +0.066308  +0.313963  +4.618040  +0.040361
 97   7  -0.510107  +3.836007  -3.879108  +0.051120  +0.006535  +0.044585  +0.241563  +4.596426  +0.021614
 98   3  -0.509618  +3.815804  -3.859394  +0.020203  +0.000489  +0.019714  +0.194279  +4.599272  -0.002845
 99   5  -0.505031  +3.832333  -3.880509  -0.016529  +0.004587  -0.021115  +0.194423  +4.629790  -0.030518
100   2  -0.505021  +3.879530  -3.927716  -0.047197  +0.000010  -0.047207  +0.220367  +4.688601  -0.058811
101   7  -0.507364  +3.971035  -4.016878  -0.091505  -0.002343  -0.089162  +0.287064  +4.773507  -0.084906
102   7  -0.514475  +4.095023  -4.133756  -0.123989  -0.007111  -0.116878  +0.366438  +4.879640  -0.106133
103   5  -0.514632  +4.247408  -4.285984  -0.152385  -0.000157  -0.152228  +0.458307  +5.000007  -0.120366
104   7  -0.517886  +4.389845  -4.425166  -0.142437  -0.003255  -0.139182  +0.543574  +5.126329  -0.126322
105   5  -0.517418  +4.512084  -4.547873  -0.122239  +0.000468  -0.122707  +0.608456  +5.249525  -0.123196
106   8  -0.516557  +4.569517  -4.606167  -0.057433  +0.000861  -0.058294  +0.643365  +5.360735  -0.111210
107   5  -0.513319  +4.578882  -4.618770  -0.009366  +0.003238  -0.012604  +0.653267  +5.452344  -0.091609
108  12  -0.510887  +4.563506  -4.605826  +0.015376  +0.002432  +0.012944  +0.642913  +5.518747  -0.066403
109   8  -0.510098  +4.540869  -4.583978  +0.022637  +0.000789  +0.021849  +0.628766  +5.556791  -0.038044
110  14  -0.510693  +4.491765  -4.534280  +0.049104  -0.000595  +0.049698  +0.595046  +5.566236  -0.009445
111   8  -0.508869  +4.407874  -4.452212  +0.083891  +0.001824  +0.082067  +0.527982  +5.549828  +0.016408
112   5  -0.509386  +4.321951  -4.365771  +0.085924  -0.000517  +0.086441  +0.442722  +5.512893  +0.036936
113   3  -0.506479  +4.248564  -4.295292  +0.073386  +0.002908  +0.070479  +0.361610  +5.462828  +0.050064
114   5  -0.495972  +4.203312  -4.260547  +0.045252  +0.010507  +0.034745  +0.302256  +5.408387  +0.054441
115   6  -0.494916  +4.203901  -4.262192  -0.000589  +0.001056  -0.001644  +0.290179  +5.358696  +0.049692
116   9  -0.491429  +4.227616  -4.289395  -0.023716  +0.003487  -0.027203  +0.290954  +5.322416  +0.036279
117   5  -0.491123  +4.269809  -4.331893  -0.042193  +0.000305  -0.042498  +0.316139  +5.306774  +0.015643
118  11  -0.496545  +4.294082  -4.350745  -0.024273  -0.005421  -0.018852  +0.329547  +5.316922  -0.010148
119   7  -0.496432  +4.317443  -4.374218  -0.023360  +0.000113  -0.023473  +0.345023  +5.355457  -0.038535
120   9  -0.496374  +4.335185  -4.392018  -0.017742  +0.000058  -0.017801  +0.359687  +5.422174  -0.066717
121   9  -0.495167  +4.365369  -4.423409  -0.030183  +0.001207  -0.031391  +0.370344  +5.513983  -0.091808
122   6  -0.495564  +4.400568  -4.458211  -0.035199  -0.000397  -0.034802  +0.385196  +5.625263  -0.111280
123   7  -0.498482  +4.431227  -4.485952  -0.030659  -0.002918  -0.027741  +0.401510  +5.748442  -0.123180
124   7  -0.498645  +4.471076  -4.525638  -0.039849  -0.000163  -0.039686  +0.419518  +5.874680  -0.126238
q=32  K_initial=-0.409139217849
  t   n          K         H          S          W          L         dS      H_long       H_off       W_off
  0   0  -0.409139  +0.000000  +0.000000  +0.000000  +0.000000  +0.000000  +0.000000  +0.000000  +0.000000
  1   0  -0.409139  +0.030519  -0.030519  -0.030519  +0.000000  -0.030519  +0.007256  +0.030519  -0.030519
  2   0  -0.409139  +0.119852  -0.119852  -0.089334  +0.000000  -0.089334  +0.028652  +0.119852  -0.089334
  3   0  -0.409139  +0.261617  -0.261617  -0.141764  +0.000000  -0.141764  +0.063085  +0.261617  -0.141764
  4   0  -0.409139  +0.446052  -0.446052  -0.184436  +0.000000  -0.184436  +0.108784  +0.446052  -0.184436
  5   0  -0.409139  +0.661135  -0.661135  -0.215083  +0.000000  -0.215083  +0.163396  +0.661135  -0.215083
  6   0  -0.409139  +0.893789  -0.893789  -0.232654  +0.000000  -0.232654  +0.224109  +0.893789  -0.232654
  7   0  -0.409139  +1.131012  -1.131012  -0.237224  +0.000000  -0.237224  +0.287799  +1.131012  -0.237224
  8   0  -0.409139  +1.360812  -1.360812  -0.229800  +0.000000  -0.229800  +0.351187  +1.360812  -0.229800
  9   0  -0.409139  +1.572907  -1.572907  -0.212095  +0.000000  -0.212095  +0.411009  +1.572907  -0.212095
 10   0  -0.409139  +1.759221  -1.759221  -0.186315  +0.000000  -0.186315  +0.464187  +1.759221  -0.186315
 11   0  -0.409139  +1.914189  -1.914189  -0.154967  +0.000000  -0.154967  +0.507982  +1.914189  -0.154967
 12   0  -0.409139  +2.034859  -2.034859  -0.120670  +0.000000  -0.120670  +0.540141  +2.034859  -0.120670
 13   0  -0.409139  +2.120806  -2.120806  -0.085946  +0.000000  -0.085946  +0.559007  +2.120806  -0.085946
 14   0  -0.409139  +2.173818  -2.173818  -0.053012  +0.000000  -0.053012  +0.563611  +2.173818  -0.053012
 15   0  -0.409139  +2.197415  -2.197415  -0.023597  +0.000000  -0.023597  +0.553714  +2.197415  -0.023597
 16   5  -0.410916  +2.196258  -2.194482  +0.001157  -0.001777  +0.002933  +0.529826  +2.196258  +0.001157
 17   3  -0.410154  +2.175071  -2.174056  +0.021187  +0.000762  +0.020426  +0.492881  +2.175551  +0.020707
 18   2  -0.409874  +2.138761  -2.138026  +0.036310  +0.000280  +0.036030  +0.445155  +2.140539  +0.035012
 19   2  -0.409851  +2.093339  -2.092627  +0.045422  +0.000023  +0.045399  +0.389478  +2.096160  +0.044379
 20   1  -0.409852  +2.041402  -2.040689  +0.051937  -0.000001  +0.051938  +0.328081  +2.046868  +0.049291
 21   0  -0.409852  +1.988259  -1.987546  +0.053143  +0.000000  +0.053143  +0.264966  +1.996596  +0.050273
 22   1  -0.409896  +1.936039  -1.935282  +0.052221  -0.000043  +0.052264  +0.202517  +1.948789  +0.047807
 23   0  -0.409896  +1.888693  -1.887937  +0.047346  +0.000000  +0.047346  +0.144460  +1.906470  +0.042319
 24   6  -0.407972  +1.848546  -1.849712  +0.040148  +0.001923  +0.038224  +0.093490  +1.872274  +0.034196
 25   0  -0.407972  +1.818846  -1.820013  +0.029700  +0.000000  +0.029700  +0.051831  +1.848439  +0.023835
 26   0  -0.407972  +1.802634  -1.803801  +0.016212  +0.000000  +0.016212  +0.022302  +1.836760  +0.011679
 27   0  -0.407972  +1.803312  -1.804479  -0.000678  +0.000000  -0.000678  +0.006728  +1.838516  -0.001756
 28   2  -0.406349  +1.822435  -1.825225  -0.019123  +0.001623  -0.020745  +0.006591  +1.854397  -0.015881
 29   0  -0.406349  +1.859872  -1.862662  -0.037438  +0.000000  -0.037438  +0.021934  +1.884447  -0.030050
 30   0  -0.406349  +1.914150  -1.916939  -0.054277  +0.000000  -0.054277  +0.051853  +1.928040  -0.043593
 31   0  -0.406349  +1.980339  -1.983128  -0.066189  +0.000000  -0.066189  +0.094108  +1.983893  -0.055853
 32   1  -0.406729  +2.052788  -2.055198  -0.072450  -0.000380  -0.072070  +0.145154  +2.050113  -0.066220
 33   1  -0.407076  +2.127263  -2.129326  -0.074474  -0.000346  -0.074128  +0.202639  +2.124288  -0.074175
 34   2  -0.410129  +2.198242  -2.197252  -0.070979  -0.003053  -0.067926  +0.262383  +2.203602  -0.079314
 35   7  -0.417049  +2.263868  -2.255958  -0.065626  -0.006920  -0.058706  +0.322298  +2.284976  -0.081374
 36   1  -0.417522  +2.322800  -2.314417  -0.058932  -0.000473  -0.058458  +0.379481  +2.365225  -0.080249
 37   4  -0.419402  +2.377885  -2.367622  -0.055085  -0.001880  -0.053205  +0.433335  +2.441222  -0.075997
 38   3  -0.420171  +2.431219  -2.420188  -0.053334  -0.000768  -0.052566  +0.482987  +2.510059  -0.068837
 39   0  -0.420171  +2.486425  -2.475393  -0.055205  +0.000000  -0.055205  +0.529156  +2.569200  -0.059141
 40   6  -0.420227  +2.541606  -2.530518  -0.055181  -0.000056  -0.055125  +0.569349  +2.616614  -0.047414
 41   4  -0.421542  +2.594760  -2.582357  -0.053154  -0.001316  -0.051839  +0.601936  +2.650878  -0.034264
 42   5  -0.423511  +2.641946  -2.627574  -0.047186  -0.001969  -0.045217  +0.624526  +2.671257  -0.020379
 43   1  -0.422711  +2.678708  -2.665137  -0.036763  +0.000800  -0.037563  +0.634955  +2.677741  -0.006484
 44   5  -0.420229  +2.699694  -2.688605  -0.020986  +0.002482  -0.023468  +0.630985  +2.671048  +0.006693
 45   2  -0.419205  +2.702179  -2.692114  -0.002485  +0.001024  -0.003509  +0.612207  +2.652590  +0.018458
 46   2  -0.417375  +2.685560  -2.677324  +0.016619  +0.001829  +0.014790  +0.579598  +2.624395  +0.028195
 47   1  -0.417422  +2.649820  -2.641537  +0.035740  -0.000047  +0.035787  +0.534597  +2.589011  +0.035384
 48   1  -0.416617  +2.596180  -2.588701  +0.053640  +0.000805  +0.052835  +0.478829  +2.549367  +0.039644
 49   3  -0.414967  +2.530003  -2.524175  +0.066177  +0.001650  +0.064527  +0.416453  +2.508626  +0.040741
 50   1  -0.413484  +2.457424  -2.453079  +0.072579  +0.001483  +0.071096  +0.350634  +2.470019  +0.038607
 51   0  -0.413484  +2.387985  -2.383640  +0.069439  +0.000000  +0.069439  +0.285848  +2.436681  +0.033339
 52   2  -0.413430  +2.329811  -2.325520  +0.058173  +0.000054  +0.058119  +0.225073  +2.411480  +0.025200
 53   2  -0.414556  +2.288971  -2.283554  +0.040840  -0.001126  +0.041966  +0.171102  +2.396879  +0.014601
 54   4  -0.413617  +2.270859  -2.266382  +0.018112  +0.000939  +0.017172  +0.128294  +2.394797  +0.002082
 55   3  -0.412664  +2.274637  -2.271112  -0.003778  +0.000953  -0.004731  +0.098696  +2.406515  -0.011718
 56   2  -0.412216  +2.298066  -2.294990  -0.023429  +0.000448  -0.023877  +0.085422  +2.432607  -0.026092
 57   2  -0.411957  +2.336130  -2.333313  -0.038064  +0.000259  -0.038323  +0.089121  +2.472908  -0.040301
 58   2  -0.411434  +2.383205  -2.380910  -0.047075  +0.000522  -0.047598  +0.109342  +2.526523  -0.053615
 59   1  -0.410809  +2.438648  -2.436978  -0.055442  +0.000626  -0.056068  +0.146606  +2.591871  -0.065348
 60   1  -0.410865  +2.503690  -2.501964  -0.065042  -0.000056  -0.064986  +0.199193  +2.666765  -0.074894
 61   0  -0.410865  +2.584281  -2.582556  -0.080591  +0.000000  -0.080591  +0.268279  +2.748527  -0.081762
 62   3  -0.409075  +2.685023  -2.685087  -0.100742  +0.001790  -0.102532  +0.350874  +2.834121  -0.085594
 63   3  -0.408789  +2.806016  -2.806367  -0.120994  +0.000286  -0.121279  +0.444283  +2.920312  -0.086191
 64   0  -0.408789  +2.940954  -2.941304  -0.134938  +0.000000  -0.134938  +0.540750  +3.003832  -0.083521
 65   1  -0.408996  +3.079304  -3.079448  -0.138350  -0.000207  -0.138143  +0.633472  +3.081551  -0.077718
 66   0  -0.408996  +3.208644  -3.208787  -0.129340  +0.000000  -0.129340  +0.715561  +3.150632  -0.069081
 67   4  -0.411574  +3.317628  -3.315193  -0.108984  -0.002578  -0.106406  +0.781055  +3.208684  -0.058052
 68   5  -0.416317  +3.398474  -3.391296  -0.080846  -0.004743  -0.076103  +0.825400  +3.253883  -0.045199
 69   8  -0.415979  +3.448087  -3.441248  -0.049614  +0.000338  -0.049952  +0.847178  +3.285066  -0.031183
 70   5  -0.417100  +3.462768  -3.454807  -0.014681  -0.001122  -0.013559  +0.842640  +3.301792  -0.016726
 71   5  -0.419294  +3.447910  -3.437755  +0.014859  -0.002194  +0.017052  +0.815762  +3.304366  -0.002574
 72   4  -0.418799  +3.400187  -3.390527  +0.047723  +0.000495  +0.047227  +0.763032  +3.293822  +0.010545
 73  12  -0.417410  +3.335698  -3.327427  +0.064489  +0.001389  +0.063100  +0.694852  +3.271870  +0.021952
 74  10  -0.413549  +3.252437  -3.248027  +0.083261  +0.003861  +0.079400  +0.609789  +3.240812  +0.031058
 75   8  -0.414314  +3.168367  -3.163192  +0.084071  -0.000764  +0.084835  +0.519027  +3.203419  +0.037393
 76   7  -0.413783  +3.088146  -3.083502  +0.080221  +0.000531  +0.079690  +0.427238  +3.162791  +0.040628
 77  10  -0.411155  +3.020174  -3.018158  +0.067972  +0.002628  +0.065344  +0.341027  +3.122198  +0.040594
 78   8  -0.409313  +2.970348  -2.970175  +0.049826  +0.001843  +0.047984  +0.266975  +3.084908  +0.037290
 79   7  -0.406292  +2.936416  -2.939263  +0.033932  +0.003020  +0.030911  +0.206716  +3.054023  +0.030885
 80   6  -0.405563  +2.917619  -2.921195  +0.018797  +0.000729  +0.018068  +0.162869  +3.032317  +0.021706
 81   6  -0.405142  +2.912279  -2.916276  +0.005340  +0.000421  +0.004919  +0.136818  +3.022091  +0.010225
 82   4  -0.405931  +2.918298  -2.921506  -0.006018  -0.000789  -0.005229  +0.128815  +3.025060  -0.002968
 83   7  -0.405278  +2.939734  -2.943595  -0.021436  +0.000653  -0.022089  +0.141213  +3.042256  -0.017197
 84   2  -0.405128  +2.978507  -2.982518  -0.038773  +0.000150  -0.038923  +0.171647  +3.073984  -0.031728
 85   4  -0.406433  +3.039161  -3.041867  -0.060653  -0.001304  -0.059349  +0.221578  +3.119797  -0.045813
 86   7  -0.408499  +3.116479  -3.117119  -0.077318  -0.002066  -0.075252  +0.283423  +3.178526  -0.058729
 87   2  -0.408373  +3.209855  -3.210621  -0.093376  +0.000126  -0.093502  +0.355985  +3.248334  -0.069808
 88   6  -0.409474  +3.308023  -3.307688  -0.098168  -0.001102  -0.097066  +0.431133  +3.326816  -0.078482
 89   6  -0.408214  +3.408697  -3.409621  -0.100674  +0.001260  -0.101934  +0.507698  +3.411117  -0.084301
 90   5  -0.408965  +3.501263  -3.501438  -0.092567  -0.000751  -0.091816  +0.579095  +3.498085  -0.086967
 91   4  -0.409605  +3.582053  -3.581587  -0.080789  -0.000640  -0.080149  +0.641632  +3.584425  -0.086341
 92   3  -0.409789  +3.646965  -3.646315  -0.064912  -0.000184  -0.064728  +0.692275  +3.666879  -0.082454
 93   4  -0.409147  +3.695846  -3.695838  -0.048881  +0.000642  -0.049523  +0.729326  +3.742384  -0.075505
 94   3  -0.408597  +3.728695  -3.729237  -0.032849  +0.000550  -0.033399  +0.751776  +3.808237  -0.065853
 95   4  -0.408782  +3.750140  -3.750498  -0.021446  -0.000185  -0.021261  +0.762213  +3.862230  -0.053993
 96   6  -0.410174  +3.758527  -3.757492  -0.008387  -0.001392  -0.006995  +0.758558  +3.902766  -0.040536
 97   5  -0.410012  +3.761654  -3.760781  -0.003126  +0.000162  -0.003289  +0.745573  +3.928939  -0.026173
 98   5  -0.409980  +3.756627  -3.755786  +0.005026  +0.000032  +0.004995  +0.720520  +3.940586  -0.011646
 99  11  -0.407819  +3.747421  -3.748741  +0.009207  +0.002162  +0.007045  +0.686327  +3.938287  +0.002299
100  13  -0.407031  +3.732367  -3.734476  +0.015054  +0.000788  +0.014266  +0.640860  +3.923345  +0.014942
101  11  -0.404611  +3.707763  -3.712291  +0.024604  +0.002419  +0.022185  +0.584193  +3.897712  +0.025633
102  13  -0.400459  +3.676640  -3.685320  +0.031123  +0.004152  +0.026971  +0.517949  +3.863891  +0.033821
103   5  -0.399909  +3.634318  -3.643549  +0.042321  +0.000550  +0.041771  +0.444496  +3.824808  +0.039083
104  15  -0.398960  +3.588118  -3.598298  +0.046200  +0.000949  +0.045251  +0.370584  +3.783661  +0.041147
105   8  -0.398670  +3.538582  -3.549051  +0.049536  +0.000290  +0.049246  +0.301600  +3.743754  +0.039907
106  11  -0.395849  +3.493479  -3.506769  +0.045103  +0.002821  +0.042282  +0.242866  +3.708329  +0.035425
107  10  -0.393905  +3.453985  -3.469219  +0.039494  +0.001944  +0.037550  +0.196526  +3.680396  +0.027932
108  11  -0.392940  +3.421112  -3.437311  +0.032873  +0.000965  +0.031908  +0.163327  +3.662584  +0.017813
109   8  -0.392770  +3.395738  -3.412108  +0.025374  +0.000171  +0.025203  +0.143975  +3.656997  +0.005587
110  11  -0.393955  +3.379642  -3.394827  +0.016096  -0.001185  +0.017281  +0.136769  +3.665113  -0.008116
111   5  -0.393297  +3.375469  -3.391311  +0.004174  +0.000657  +0.003516  +0.143780  +3.687703  -0.022590
112   4  -0.393086  +3.387442  -3.403495  -0.011973  +0.000211  -0.012184  +0.162838  +3.724795  -0.037092
113   7  -0.393562  +3.417039  -3.432617  -0.029597  -0.000476  -0.029122  +0.194474  +3.775669  -0.050874
114   5  -0.395454  +3.463809  -3.477494  -0.046770  -0.001892  -0.044878  +0.238230  +3.838896  -0.063227
115   7  -0.394492  +3.522528  -3.537175  -0.058719  +0.000962  -0.059681  +0.291316  +3.912411  -0.073515
116  11  -0.395796  +3.592969  -3.606313  -0.070441  -0.001304  -0.069137  +0.355245  +3.993618  -0.081207
117   9  -0.396127  +3.670745  -3.683757  -0.077776  -0.000331  -0.077444  +0.423595  +4.079527  -0.085909
118   5  -0.396967  +3.759390  -3.771562  -0.088645  -0.000840  -0.087805  +0.496989  +4.166903  -0.087376
119   3  -0.397414  +3.851855  -3.863581  -0.092465  -0.000447  -0.092019  +0.567148  +4.252438  -0.085535
120   2  -0.399083  +3.947773  -3.957829  -0.095917  -0.001669  -0.094248  +0.632101  +4.332916  -0.080478
121   9  -0.398500  +4.042223  -4.052862  -0.094451  +0.000583  -0.095034  +0.686950  +4.405381  -0.072466
122   6  -0.399206  +4.126559  -4.136493  -0.084336  -0.000705  -0.083630  +0.726502  +4.467292  -0.061910
123   7  -0.399139  +4.198678  -4.208678  -0.072119  +0.000067  -0.072185  +0.752237  +4.516647  -0.049355
124   7  -0.400330  +4.248656  -4.257464  -0.049978  -0.001191  -0.048787  +0.759530  +4.552093  -0.035446
~~~
