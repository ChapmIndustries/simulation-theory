# CONTRACT_CoupledBlock v0.2 | Walk backreaction

WA · 2026-12-25 · Combined test 3 · Draft for review

A wave packet crosses an edge. The crossing changes the electric field on
that edge. On a later hop, the changed field alters the phase of the same
walk. When two paths meet, the change can move probability between detectors.

[Contract code](../../src/simtheory/contracts/backreaction.py) ·
[Worked tests](../../tests/test_backreaction.py) ·
[Independent checks](../../tests/test_backreaction_oracle.py) ·
[Registration](../../runs/2026-12-25_walk_backreaction_REGISTRATION.md) ·
[Run](../../runs/2026-12-25_walk_backreaction.md)

## 1. State and conventions

Retain the seven-grid plasma state of [LatticeEM v0.2](CONTRACT_LatticeEM_v0.2.md)
and the four-channel [gauge walk](CONTRACT_QuantumWalk_v0.2.md) of
[CoupledBlock v0.1](CONTRACT_CoupledBlock_v0.1.md). The new module composes
those states without changing either codec or the v0.1 step. One periodic
W by H square grid, W,H at least 3. Coordinates are (x,y), arrays [y][x].
Positive edges point east and north. R,U,L,D denote the right, upper,
left and lower neighbours. E, pos and neg are at t. B, p and the spatial
connection A are stored on the slice labeled t−1/2. The walk clock is t.

    C E    = Ey_R - Ey - Ex_U + Ex
    C^T B  = (B - B_D, B_L - B)
    div J  = Jx - Jx_L + Jy - Jy_D

Call BackreactingBlock.start(em, cells, charge=q, units=K, links=links)
at tick zero. The spatial connection can be supplied with chosen windings,
or lifted once from the initial B as in v0.1. Its curl must equal B mod 4.
The initial plasma must satisfy div E = pos - neg. The walk stores Gaussian
integer pairs in E,N,W,S order. Write w(u) for the sum of their squared
moduli at site u, n0 for initial total weight and m for global mix count.

- q is the signed charge in the quarter-turn phase law. It multiplies the
  link exponent on a hop. K is the signed EM charge per **initial** unit
  of raw weight, fixed for the history. These are explicit inputs in
  different units. In the main interference test K=8q. Setting K=0 keeps
  exactly the same phase coupling and switches off the walk source.
- The position probability is w(u)/(n0 2^m). Total mobile walk charge is
  K n0. Hence the current integer charge per raw unit is k=K/2^m and the
  mobile density is ρ(u)=k w(u). Require that division to be exact, even
  if a particular site's weight is even. K=0 always gives k=0. Raw
  amplitude rescaling at fixed K changes the physical source strength.
- Fix a static opposite density β(u)=−K w₀(u) at injection. This leaves the
  initial field unchanged and supplies neutrality on a periodic grid.
  It has no current, never follows the walk and never participates in
  electron allocation. Neither ρ nor β is put into the plasma token grids.

Import a checkpoint with BackreactingBlock(em, walk, K, background).
The background is an immutable grid β. For K≠0 each entry is a multiple
of K of opposite sign or zero, with sum −K n0. For K=0 it is identically
zero. At tick zero check it site by site against the injection. At a later
tick verifying its history requires replay. The public em accessor returns
a copy. The walk and background are immutable.

## 2. One atomic block

Supply one Layer and optionally a matching grid T of integers 0 through 3,
default zero. Use the phase and routing conventions of v0.1. Primes denote
the candidate successor. The following stages use old values except where
a primed value is explicitly indicated.

1. Require every old electric component divisible by four. Compute
   B′ = B − C E/4. For a positive edge u→v form
   A′ = A − E/4 + T(v) − T(u) mod 4. The winding on each torus cycle
   changes by the sum of −E/4 along it. Also C A′ = B′ mod 4.
   The explicit old E avoids mistaking walk current for an electric kick.
2. At u rotate all four channels by i^(q T(u)). If mixing, replace each
   of (E,N) and (W,S) by its sum and difference, then apply the site's
   permutation. Otherwise apply just the permutation. Stream one edge
   per channel with phase i^(q A′) using the oriented exponent. A reverse
   hop negates the positive exponent at the opposite endpoint. Increase
   m by one on a mix. Require k′=K/2^m′ integral.
3. Each outgoing channel transports k′ times its squared magnitude.
   Equivalently, let a′ be the arriving amplitudes. Gather one signed
   current per positive edge, including both directions on a shared edge.

       Jx(u) = k′ ( |a′_E(R)|² - |a′_W(u)|² )
       Jy(u) = k′ ( |a′_N(U)|² - |a′_S(u)|² )

   Every channel has one predecessor and each link phase has modulus
   one. These are the same crossings a scatter from senders would give.
   Test ρ′−ρ+div J=0 at **each site** before committing any field.
4. Independently use the LatticeEM v0.2 kick and grants with M=2^32.
   N on each link is the minimum endpoint ion count. For N>0 set
   p′=p−E, otherwise p′=0. Request N p′/M rounded to nearest integer,
   ties to even, using integer division. Grant in E,N,W,S order from
   old donor stock. F is the oriented granted electron flux, so the
   conventional electron current is −F. The walk spends none of that
   stock. Apply the entire Ampere update in wide integers.

       E′   = E + C^T B′ + F - J
       neg′ = neg - div F
       pos′ = pos

5. Advance the common clock once. Validate the candidate, including
   the audits below, and return a fresh block. Any failed check raises
   without changing the parent. The successor may be outside the next
   step's divisible sector. No rounding or projection repairs that.

This ordering has no same-tick feedback loop. B′ and A′ depend on old E.
The current just transported writes E′, which first enters the next link
update. Each stage reads the site and incident neighbours. A two-edge
Manhattan bound on predecessor data suffices for the prepared state
because the walk uses old E directly, and an edge's current can be formed
from its two senders. Validation, root hashing and totals are reductions.
None chooses a local update.

## 3. Exact checks

**A1.** Require the original nonnegative species totals, fixed ion grid,
nonnegative populations, unchanged q, K, β and n0, scheduled clocks and
mix count, total raw weight n0 2^m and mobile charge K n0. The local
sum/difference operation doubles squared weight. Halving k on that
operation preserves the outgoing charge of each site. Permutations and
phases preserve weight. The total arriving charge at a site is its old
charge minus the net outward crossings. This proves local continuity
without dividing a current by the total norm.

**A2.** Require G=div E−(pos−neg+ρ+β)=0 pointwise on construction,
including genesis and each successor. Because div C^T=0, the field
divergence changes by div F−div J. The token charge changes by div F,
the walk by −div J and β stays fixed. Thus G′=G. The plasma-only
EMState.gauss_residuals() can equal a nonzero ρ+β. Use the joint
block's gauss_residuals() for A2. A uniform circulating current can
leave every density unchanged while changing E, so test edges too.

**A3.** Replay from trusted injection data with the same ordered layers
and T grids. Require identical decoded snapshots and identical EM and
joint roots at every tick. Use BLAKE2b with digest size 32 and ASCII
personalization `st-coupled-v02`. Concatenate without padding or separators.

| Order | Bytes |
|---|---|
| 1 | Raw 32-byte joint root of CoupledBlock v0.1 for the current EM and walk snapshot, including both clocks, q, m, n0, all fields, links and channels |
| 2 | K, little-endian signed int64 |
| 3 | Every β entry including zeros, y outer then x, little-endian signed int64 each |

Length is 40+8WH bytes. Retain the v0.1 header and amplitude bounds, the
plasma ruleset and its signed int64 grid bounds. Require plain Python
integer data, list planes with list rows for EM, and tuples of tuples for
β. Reject invalid routes, shapes, headers, charge, norm, link curl,
countercharge, inactive momenta, nonintegral scales and any stored overflow.
Use arbitrary-width intermediates for all sums, products, currents and
work. Check the final E after both sources, since the unsourced sum might
overflow even when the final E fits. Nothing wraps or clips to fit.

The root binds a gauge representative. For any chi_t, transform the walk
by i^(q chi_t), A by grad chi_t and T by chi_(t+1)−chi_t in addition to
its original value. Source and hop factors telescope to the destination
rotation at t+1. All transported weights, J and EM fields agree between
gauges. Compare transformed amplitudes and links across gauges, and roots
within each replay. The root alone does not commit to the external schedule.

## 4. Signed work and impulse

Use the single-slice staggered quadratic U, in 2M units. Dots and sums
run over matching faces or links. Write Df for the signed work coefficient.

    U = M ( E·E + 4 B·B - B·C E ) + Σ N p (p-E)
    Df = M (F-J) - N p′
    U′ - U = (E+E′)·Df

For a proof, expand H=M(4 B′·B′+E·E′)+Σ N p′² first around the old
slice, then the new one. Use 4(B′−B)=−C E, transpose the periodic curl
and use N(p′−p)=−N E. This gives H=U+E·Df=U′−E′·Df. The implementation
checks the resulting identity and each conducting link's impulse exactly.
The walk contribution is −M(E+E′)·J. Rounding and donor limiting contribute
(E+E′)·(M F−N p′). These signed terms account for the change in the field
and plasma, even on clipped grants.

The walk is an externally routed wave with a classical field sourced by
its density. Fixed ions, pinned countercharge and prescribed coins are
external supports. The model specifies no walker Hamiltonian, mechanical
recoil of those supports or closed total momentum. It does not establish
a quantized electromagnetic field or a physical radiation law.

## 5. Worked checks

- One east channel of amplitude 1 at (0,0) on a 3 by 3 vacuum with K=4
  gives Ex(0,0)=−4 after streaming. The bare residual on row zero is
  (−4,4,0). The pinned −4 and arriving +4 make the joint residual zero.
- On a 5 by 5 vacuum or full-density plasma, inject W=2 along x=0 and
  S=1 along y=0. With q=1, K=8, stream, reverse, mix and stream. At the
  origin the returning pair is (2,−1). Mixing gives weights (1,9) out
  of 50 at (1,0) and (0,1). The origin face reaches B=−11 at tick 4.
  With K=0 the weights are (9,1) and B=0.
- A single east packet at (4,6) on a 15 by 15 vacuum with q=1, K=1024
  gives magnetic values 256,64,16,4,1 at (4,6) through (4,10) on ticks
  2 through 6. At tick 6 the outer electric value −1 prevents a seventh
  step. The rejection leaves the tick-6 root intact.
