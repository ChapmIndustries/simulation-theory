# CONTRACT_LatticeEM v0.5 | Mobile ions | Draft 2026-12-25

Both charges now carry momentum. A cold charge separation oscillates
faster when the ions can recoil. An initially neutral compression can
also propagate if the electrons exert pressure. This contract makes
the two effects separately testable.

Use `src/simtheory/contracts/lattice_em_two_species.py`. This is an
unmagnetized two-fluid extension of v0.2. The magnetic field still
evolves on the Yee grid. There is no guide, magnetic force on matter,
external current or imposed drive. The v0.4 rotation law remains separate.
Draft EM box ID `0x454D0005` follows the magnetized box ID in the EM
namespace. See section 9 of `docs/SPEC_CORE_LEDGER.md`. This draft does
not enable these states in the existing chain or change older roots.

## 1. State and bytes

Start with `TwoSpeciesState.vacuum(W, H, ion_mass=I, pressure=K)`.
A tick and either charge magnitude are one. Take D=4 and electron mass
M=2^32. Choose any integer M<I<2^64 for mobile ions, default 16M.
The special value I=0 denotes fixed ions. K is 0 (default, cold) or
1 (linear electron pressure). In the fixed case require K=0, pos=N0
pointwise and both ion momentum planes zero. These choices are committed
at genesis and cannot change in a valid transition.

Periodic W by H, each dimension at least 3. Plane entries [j][i] use
row j increasing along +y and column i along +x. Each pair of link
planes stores x then y, oriented from the owner to the positive neighbour.

| Planes in wire order | Location | Time | Contents |
|---|---|---|---|
| ex, ey | links | n | electric field E |
| bz | plaquette with owner at lower left | n-1/2 | magnetic field B |
| pos, neg | nodes | n | ion and electron inventories |
| px, py | links | n-1/2 | electron momentum pe per equilibrium carrier |
| ix, iy | links | n-1/2 | ion momentum pi per equilibrium carrier |
| equilibrium | nodes | immutable | common neutral reference density N0 |

All ten planes consist of H lists of W signed int64 entries. The scalar
API takes plain Python lists and integers, excluding booleans. Both
inventories are nonnegative. Require 0 <= N0 <= M when cold and
0 <= N0 <= M/4 with pressure. Only N0 has this upper density bound.
An ion inventory may locally exceed it after transport. The link weight
N=min(N0_tail,N0_head) is fixed for both fluids. N=0 closes the link
and requires both momentum components along it to be zero. A closed
link still supports the fields. A site outside the support traps any
inventory placed there.

Commit the concatenation of the six unsigned little-endian 64-bit
integers (ruleset,W,H,n,I,K) and then each entire plane in table order,
row-major, signed little-endian 64-bit, without padding or separators.
Hash by BLAKE2b with digest size 32 and ASCII personalization
`st-em-root`. The header is 48 bytes and each site adds 80 bytes.
Include the fixed limit's zero planes. Validate input and output, including
the uint64 tick. Reject malformed states and unencodable successors
without modifying the parent. Use mathematical integers for all products,
differences and sums, even if an intermediate exceeds int64.

## 2. A synchronous tick

Write R,U,L,Dn for the four neighbours, with periodic wrap. At a link
G is head minus tail. The old electron perturbation is e=neg-N0.
Use these stencils and the effective field a.

    C E   = ey_R - ey - ex_U + ex
    C^T B = (B - B_Dn, B_L - B)
    div F = Fx - Fx_L + Fy - Fy_Dn
    a     = E + K G e

For signed x and positive d use q,r=divmod(x,d), 0<=r<d.
Even(x/d) returns q+1 when 2r>d or when 2r=d and q is odd, else q.
Apply this rule only to Faraday and the two crossing requests below.

1. Update B' = B - Even((C E)/D). On each active link kick pe'=pe-a
   and, if mobile, pi'=pi+E. Other momenta remain zero. The electron
   pressure pushes away from excess density. Using the perturbation
   leaves a neutral reference profile at rest even at an interface.
2. Form signed requests re=Even(N pe'/M) and ri=Even(N pi'/I).
   For fixed ions take ri=0 without dividing. A positive request spends
   from the tail and a negative one spends from the head.
3. Separately for electrons and ions, visit each old donor with its own
   full old inventory. In order consider (rx,ry,-rx_L,-ry_Dn).
   Ignore nonpositive entries. For each positive request grant the
   smaller of the request and remaining budget, then debit that amount.
   Count a cap whenever a positive request is only partly met or refused.
   Apply the sign of the original link to each grant to get Fe and Fi.
   Incoming tokens are unavailable until the next tick. Neither rounding
   nor clipping feeds back into either momentum.
4. Use precisely those grants for all three updates.

       neg' = neg - div Fe
       pos' = pos - div Fi
       E'   = E + C^T B' + Fe - Fi

5. Preserve N0 and the law parameters, advance n by one and validate.

The equilibrium weight linearizes the advective flux about zero flow.
Using moving pos as that weight would introduce a density-velocity
product while leaving out other nonlinear terms. The pressure choice
corresponds locally at uniform N to sound coefficient c_e^2=K N/M.
There is no independent temperature or entropy variable.

Each stage reads a site and immediate neighbours. One donor can evaluate
all incident requests from that neighbourhood. A receiver can read the
adjacent donors' grants. Faraday followed by the magnetic difference
also fits a two-link Manhattan radius. The bound is attained when a
donor has one ion and opening its +x link changes what its +y neighbour
receives. Tokens themselves move at most one link per tick.

## 3. Acceptance and work

Propose t with `s.step()`. Require `audit_block(s,t)` to succeed before
acceptance. Check the header, clock, reference plane, both inventories,
all kicks, Faraday, grant-based arrivals and Ampere, in addition to the
following exact checks. On replay from trusted genesis check the state
and its canonical root at each tick.

* Each periodic divergence sums to zero. Both token totals, and hence
  total rest mass, are constant. The old donor budgets ensure nonnegativity.
* Preserve the entire grid div E - (pos-neg), even if initially nonzero.
  The divergence of C^T vanishes identically. Both div E and charge
  increment by div(Fe-Fi). No repair or projection is permitted.
* For each axis the change in sum N(pe+pi) is -K sum N G e with mobile
  ions. This vanishes for a cold fluid and for constant N by periodicity.
  A prescribed nonuniform support can exchange impulse with the fluid.
  Fixed ions instead leave -sum N E in the electron momentum balance.
  These are fluid momentum identities. They do not include a field
  momentum or establish nonlinear electromagnetic momentum conservation.

Use Q=lcm(M,I) for mobile ions and Q=M for fixed ions. Dots sum over
matching components, N acts linkwise. Omit all terms with I in the
denominator when fixed. The shadow H scales energy by 2Q.

    H = Q [D B.B + E.E + K e.e - B.(C E)]
        + (Q/M) sum N pe(pe-a) + (Q/I) sum N pi(pi+E)

    b  = C E + D(B'-B)
    de = Q Fe - (Q/M) N pe'
    di = Q Fi - (Q/I) N pi'                  [zero for fixed ions]

    H' - H = Q (B'+B).b + (a'+a).de - (E'+E).di

All divisions by masses here are exact scale factors. Verify the last
line with zero tolerance on every block. To derive it, expand the field
squares, use Ampere and transpose C. The cross term leaves (B'+B).b
and the electric contribution (E'+E).(Fe-Fi) in units of Q. Since
G^T=-div, the pressure square adds K G(e'+e).Fe. Using pe'=pe-a in
the electron quadratic leaves -N pe'(a'+a)/M. For ions the analogous
term is +N pi'(E'+E)/I. Collecting gives the stated signs.

Raw H can drift. Without caps, |b|<=2 and each |de|, |di|<=Q/2.
Caps can exceed the latter bounds. Neither the audit nor its residuals
supply energy to the next state. Report drift separately from exact
accounting. No claim of exact raw-energy conservation under rounding.

For the ideal unrounded, uncapped linear map put u=N/M and v=N/I
(zero when fixed), X=(E,sqrt(K)e), Y=(2B,sqrt(u)pe,sqrt(v)pi) and
A X=(C E/2,sqrt(u)a,-sqrt(v)E). Then Y'=Y-A X, X'=X+A^T Y' and
H/Q=||Y-A X/2||^2+||X||^2-||A X||^2/4. Replacing u,v by their
maxima U,V bounds ||A X|| from above. For that constant bound the
periodic transverse and longitudinal sectors split because C G=0.
The squared transverse norm is at most 2+U+V. The longitudinal squared
norm is at most its Gram trace U(1+8K)+V since ||G||^2<=8. Both are
strictly below 4 for the stated domains (V<U when U>0). This explains
the warm density restriction. The bound controls the variables present
in X,Y only. In particular a cold neutral density pattern need not cost
energy. Finite precision and depletion require their own checks.

## 4. Two longitudinal branches

Take constant N, identical rows, zero transverse components, zero B,
Gauss zero and perturbations (e,i)=(neg-N0,pos-N0). For an x harmonic
with phase k per cell let L=4 sin^2(k/2). Then div G=-L and
div E=i-e. Difference each continuity equation once more in time and
insert the kicks with ideal fluxes. With Delta_t^2 f=f[n+1]-2f[n]+f[n-1],

    -Delta_t^2 (e,i)^T = [[u(1+K L), -u], [-v, v]] (e,i)^T
    s = 4 sin^2(w/2),   s^2 - [u(1+K L)+v]s + uv K L = 0.

At K=0 the high root is u+v. The mobile correction is v in s.
Convert each root to w before taking a frequency difference. The zero root describes
neutral compression without a restoring force. For K=1 the low root
is acoustic, with w_low^2/k^2 tending to uv/(u+v) as k tends to zero.
Electron and ion density perturbations have the same sign in this mode
and opposite signs in the high mode. Finite electron inertia and both
discrete symbols are retained. These predictions concern the ideal map.
The registration fixes finite amplitudes and tolerances for the actual
integer law.

For context on the ion-acoustic interpretation see R. Fitzpatrick,
[Ion Acoustic Waves](https://farside.ph.utexas.edu/teaching/plasma/lectures/node93.html).
The targets above follow from the stated difference equations. There is
no kinetic damping, ion thermal pressure, advection, self-consistent
background evolution or general plasma validation in this test.

## 5. Worked checks

1. On a 4 by 3 neutral uniform box with N0=M/4, I=4M, K=0, Ex=32
   and all other fields and momenta zero, pe_x'=-32 and pi_x'=32.
   Fe_x=-8 and Fi_x=2 give Ex'=22. Both inventory planes stay uniform.
   H=49152 M before and after. Genesis and tick-one roots respectively
   are `3dd944e4bb8d9cb06d538dda13ea7b47b480b8eadf122b676551bfedb3559345`
   and `3ba8eb34519ec5b88e640f34584cf5f5ad7350da57805817b4dda4302032f5c8`.
2. On the same geometry take N0=M/8, I=16M, K=1. Start from zero
   fields and momenta, both perturbations (0,8,0,-8) in every row.
   The first pe_x is (-8,8,8,-8). Both Fe_x and the new Ex are
   (-1,1,1,-1), e'=(0,6,0,-6), i'=i. H=384 times 16M on both
   states. At the following kick pi_x becomes that first Ex. At K=0
   the original neutral pattern remains stationary.
3. With N0=M/2, I=2M, zero fields and ample stock, a single +y link
   wrapping from the last row to the first with pi_y=-10,-6,-2,2,6,10
   gives signed grants -2,-2,0,0,2,2 respectively.
4. In a 3 by 3 cold box with N0=M, I=16M, zero fields, only the
   center holds tokens, three electrons and five ions. Set outward
   momenta 2 and 32 respectively on the four incident links. The
   grants in donor order are (2,1,0,0) and (2,2,1,0). The center
   empties, with three and two caps and unchanged nonzero Gauss grid.

With the fixed sentinel the seven shared planes and time reduce exactly
to undriven v0.2, including the six-tick slab cycle of its section 6.
Roots necessarily differ. For a finite horizon and sufficiently large
finite I, bounded pi can keep every ion request below half a token.
Then the same seven planes also agree while pi accumulates electric
kicks. This observation does not guarantee freezing forever at finite I.

See `tests/test_lattice_em_two_species.py`, `tests/test_two_species_oracle.py`
and `runs/2026-12-25_two_species_REGISTRATION.md`.
