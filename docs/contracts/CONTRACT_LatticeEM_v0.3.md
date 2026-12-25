# CONTRACT_LatticeEM v0.3 | DRAFT | 2026-12-25

Light moving along x can shake electrons along y. The moving electrons
change the electric field that set them in motion. At a low enough drive
frequency the oscillation fades with distance from the source. A stronger
restoring current at higher density raises this cutoff.

This draft specifies the transverse sector of the cold fluid, a local
external source and an exact accounting of its work. It uses
`src/simtheory/contracts/lattice_em.py`. The registration and measurements
are in `runs/2026-12-25_light_in_plasma_REGISTRATION.md` and
`runs/2026-12-25_light_in_plasma.md`.

## 1. State and source

Keep v0.1 drift and v0.2 plasma exactly as defined in
`CONTRACT_LatticeEM_v0.1.md` and `CONTRACT_LatticeEM_v0.2.md`. Free evolution
is unchanged. There is no new ruleset or grid. Use
`EMState.vacuum(W, H, ruleset=RULESET_PLASMA)`, identifier 0x454D0002,
W,H >= 3, on a periodic square lattice. At tick n store ex, ey on outgoing
links, pos and neg on nodes, and bz on plaquettes and px, py on links
at n-1/2. The mass M is 2^32. Keep the v0.2 density limits, inactive-link
rule, signed int64 planes and mathematical-integer intermediates.

For a plasma transition only, both `s.step(sheet=...)` and
`step_arrays(arrays, sheet=...)` accept one optional `SheetDrive(column,
increment)`. None is free evolution. Require actual Python integers,
0 <= column < W and signed int64 increment. Reject any other input,
including a sheet on the five-grid layout. The source is the same
prescribed integer on each +y link of that column, including the link
that wraps. All other source components vanish. Let S_n denote that grid,
in units of an electric field increment. Its conventional current is -S_n.
A zero sheet and None on a plasma state give the same successor.

Apply v0.2 Faraday, kick, request and grant without change. In Ampere add
S_n to the field update, after computing the token contribution. Check the
complete successor for representability before accepting it. An intermediate
Ampere sum may exceed int64. Never narrow it before adding the source.

    B'   = B - R(C E / 4)
    p'   = p - E on active links, zero elsewhere
    F    = signed electron crossings granted by the v0.2 donors
    E'   = E + C^T B' + F + S_n
    neg' = neg - div F,    pos' = pos.

Here R rounds to nearest with half ties to even on either sign. Primes
advance the stored values one tick. C, C^T and div use the v0.2 stencils.
The source at a link depends only on its own coordinate and the supplied
input. No detector, fit, remote cell, reduction or floating-point quantity
feeds evolution. Each stage still reads only neighbours. Keep the v0.2
conservative two-link Manhattan radius per tick. The work sums below are
verifier diagnostics.

## 2. What must agree exactly

* **A1** checks both species totals, fixed ions and nonnegative counts.
  The source sends no tokens. Donors spend only electrons present at the start,
  and credits and debits use the same F.
* **A2** checks the entire grid div E - (pos - neg), including nonzero
  initial residuals. The two incident source terms at each node cancel
  exactly, so div S_n = 0. Also div C^T = 0. Field divergence and charge
  therefore change by the identical div F, even when a donor is limited.
* **A3** checks the v0.2 state root. Use BLAKE2b-256 personalized with
  `st-em-root`, four little-endian unsigned 64-bit words (ruleset, width,
  height, tick), then complete signed little-endian int64 planes in order
  ex, ey, bz, pos, neg, px, py, x fastest. The v0.1 codec still omits px
  and py. Replay starts from a trusted genesis and the ordered external
  inputs. The source schedule is part of the experiment specification.
  The state root alone does not authenticate which source was requested.
  The registered run compares the decoded states and roots of independent
  scalar and array trajectories at every tick, including genesis.

Energy is a further check. With link equilibrium density N given by the
minimum ion count at the two ends, use the v0.2 integer shadow H[n] and
define signed defects from the actual update.

    H[n] = M (4 B' dot B' + E_n dot E_{n+1}) + sum_links N (p')²
    b_n  = C E_n + 4(B' - B)
    d_n  = M F_n - N p'
    H[n] - H[n-1] =
        M (B' + B) dot b_n + E_n dot (d_n + d_{n-1})
        + M E_n dot (S_n + S_{n-1}).

This is an integer equality for n >= 1. Expand the electric cross terms
as E_n dot (E_{n+1} - E_{n-1}), insert both Ampere steps and transpose
the curl. The kinetic difference cancels the two ideal flux terms by
p' - p = -E_n on active links. The last term is work supplied to the
shadow by the source. Subtract it before evaluating drift. The magnetic
defect has |b| <= 2. Uncapped flux has 2|d| <= M. At equality require
an even rounded quotient. Limiting can exceed this bound. Exact bookkeeping
allows a small nonzero drift due to rounding. With immobile ions and an
external drive this model has no closed-system momentum conservation claim.

## 3. Dispersion and its integer corrections

Put N ions and N electrons at every node, 0 < N <= M. Let all rows be
identical, ex = px = 0, and write E = ey, p = py, B = bz. The +y flux
entering a node equals its outgoing flux, including across the seam.
Every count stays fixed. The x update vanishes because B' has no y
variation. This is an invariant sector of the full 2D dynamics. A cap
can still occur if the absolute request exceeds N.

Here C E[x] = E[x+1] - E[x], C^T B[x] = B[x-1] - B[x]. Write L E[x] =
E[x+1] - 2E[x] + E[x-1], so -C^T C = L. Take the difference of the
last two Ampere increments at a common x. Insert the kick and Faraday
terms, retaining every rounding and source term.

    4M (E_{n+1} - 2E_n + E_{n-1}) =
        M L E_n - 4N E_n + M C^T b_n
        + 4 (d_n - d_{n-1}) + 4M (S_n - S_{n-1}).

For exp(i(kx - w n)), the time and space second differences have symbols
-4 sin²(w/2) and -4 sin²(k/2). Set u = N/M. The homogeneous dispersion is

    4 sin²(w/2) = u + sin²(k/2)
    w(k) = 2 asin(sqrt(u + sin²(k/2))/2),    0 <= w <= pi
    w_cut = 2 asin(sqrt(u)/2),               dw/dk = sin(k)/(4 sin(w)).

At k=0 this gives the v0.2 plasma oscillation. At u=0 the vacuum wave
speed approaches 1/2 cell per tick. For small w and k the relation becomes
w² approximately u + k²/4. In two dimensions the nonzero eigenvalue of
C^T C on transverse fields is 4(sin²(kx/2) + sin²(ky/2)), giving the sum
of the two sine squares in place of sin²(k/2). The measurements use the
axis only.

The symbol is exact for the homogeneous difference operator. The residual
equation above is exact for the integer evolution. Quantization and limits
can couple modes. For example, take N=M/16 and start with alternating
E=+1,-1 on an even ring, B=p=0. The first curl is ±2 and rounds to a zero
magnetic change. No electron crosses on that tick. E is unchanged, despite
the nonzero homogeneous frequency. A tolerance and a specified amplitude
are essential.

## 4. A source below cutoff

Take 0 < f < w_cut. Then delta = u - 4 sin²(f/2) is positive and no
real k solves the dispersion. For a solution that decays to the right,
k = i a gives sinh²(a/2) = delta. Thus the **field amplitude** falls by
a factor of e over 1/a cells, where a = 2 asinh(sqrt(delta)). The squared
amplitude would have half this length.

For a source on column 0, take the complex coefficient of exp(-i f n)
in E divided by that in the input S_n. Denote the ratio by T[x]. The
source difference contributes D = 1 - exp(i f). Away from turn-on and
ignoring the two defects, (delta - L/4) T is D at zero and zero elsewhere.
Write h = W/2, r = min(x,W-x). Periodicity and reflection join the two
decaying solutions in a cosh profile. At zero the jump condition is
delta T[0] + (T[0] - T[1])/2 = D. It fixes the normalization.

    T[x] = 2 D cosh(a (h-r)) / (sinh(a) sinh(a h)).

For -1 < delta < 0, k = 2 asin(sqrt(-delta)) gives the oscillatory
continuation, away from ring resonances sin(k h) = 0.

    T[x] = -2 D cos(k (h-r)) / (sin(k) sin(k h)).

The registered measurement starts with zero fields and no spatial
profile. It selects the drive frequency with a fixed time window because
an undamped ring retains startup transients. The driven control contains
waves arriving from both sides. Direction is measured separately from
freely traveling modes. This tests a gap in the transverse propagating
band. It does not prohibit finite near fields, rounding artifacts or
above-cutoff content at switch-on.

## 5. Worked examples and scope

* On a 4 by 3 ring at N=M/2 put E=(8,0,-8,0), p=E/2 and B=(-1,-1,1,1)
  on each row. The first (E,p,B) at x=0 is (8,4,-1). The next six are
  (4,-4,1), (-4,-8,2), (-8,-4,1), (-4,4,-1), (4,8,-2), (8,4,-1).
  Each H is 288 M. The planes return after six ticks, as k=pi/2 gives
  w=pi/3. The tick changes the root. Interchanging x and y reverses the
  sign of B. Both orientations have golden roots in the tests.
* On a cold 17 by 3 ring at N=M/4 add 4096 at column zero once. The first
  state has E=4096 only at the source. One free tick later both neighbours
  have E=1024. At tick n=1 through 6 the leading sites at distances n-1
  have E=4096/4^(n-1). Farther sites are still unperturbed. This front
  is a stencil check, separate from the group speed.

The equilibrium has zero magnetic field and zero carrier velocity.
Velocity and the wave magnetic field are both first order. Their cross
product is second order and is omitted consistently with v0.2, along
with advection and the density perturbation times velocity. No Boris
rotation is required. A magnetized background or nonlinear wave would
require a new contract for staggered interpolation, momentum exchange,
work and integer grant accounting. The present result covers neither.
