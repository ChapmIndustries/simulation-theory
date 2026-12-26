# CoupledBlock v0.4 | A walker and a freely recoiling scatterer

YA · 2026-12-26 · Draft contract

[Code](../../src/simtheory/contracts/recoiling_walker.py) ·
[Unit tests](../../tests/test_recoiling_walker.py) ·
[Independent oracle](../../tests/test_recoiling_walker_oracle.py) ·
[Registration](../../runs/2026-12-26_recoiling_walker_REGISTRATION.md) ·
[Experiment](../../experiments/recoiling_walker.py) ·
[Run note](../../runs/2026-12-26_recoiling_walker.md)

## 1. Which object recoils?

A neutral **tag** reverses one species at contact and receives the
opposite coin impulse. Its momentum changes its position. Only a tag
that reaches the second packet can scatter it. The tag carries a
finite supply of internal energy to power the reversal. With no
further contact it coasts, even if its supply has reached zero.

The [v0.3 support](CONTRACT_CoupledBlock_v0.3.md) also absorbs the
difference between electromagnetic momentum transfer and the
linearized carrier kicks. That term can arise far from the tag.
Assign it to **neutral grains** at the interaction sites. Each grain
has the same kinetic law, drift and finite energy constraint as the
tag. The defect assembly consists of the tag and these grains. Its
total impulse replaces the entire old support increment. On the
first vacuum reversal the tag alone takes that increment. There is
no support variable and no step that sets momentum from a measured
global deficit. A distant plasma event cannot accelerate the tag.

This is an active, finite-energy scatterer in the unmixed two-walk
sector. The grains are present even in electromagnetic vacuum. They
are neutral material degrees of freedom, separate from the fixed
ion reference density. The EM coupling of the tag is through the
walk it redirects. The model has no independent charged-wall current,
elastic collision law, positive walker Hamiltonian or continuum claim.
Energy uses the same staggered shadow as v0.3. All identities below
are exact on accepted blocks.

## 2. State and conventions

Use periodic (x,y), positive x east and positive y north, planes
indexed [y][x], size at least 3 by 3. R,U,L,Dn as subscripts mean
right, up, left and down. B denotes the stored Bz face at the
northeast of its cell. Prime means the successor. Electric links E
and densities are at t, and B, plasma p and Z4 link potential A at
t−1/2. Define

    C E  = Ey_R − Ey − Ex_U + Ex
    Cᵀ b = (b − b_Dn, b_L − b)
    div j = jx − jx_L + jy − jy_Dn
    M = 2^32,   G = 2^64,   D = 4G/M = 2^34.

Call `RecoilBlock.start(em, plus_cells, minus_cells, units=K,
site=(x,y), mass=m, select=s, tag_fuel=A0, grain_fuel=F0)`.
Defaults are s=+1, A0=2^104 and F0=2^128. The experiment explicitly
sets A0=2^92. Optional common `links` can replace the genesis lift.
Use tick zero, LatticeEM RULESET_PLASMA, 0<K<2^63, and two nonempty
GaugeWalk instances with charges +1, −1, zero mixes and common n0.
Each has four Gaussian integer channels E,N,W,S. Write w for the sum
of squared moduli at a site. Require w_plus=w_minus at each genesis
site, and at all ticks

    ρ = pos − neg + K(w_plus − w_minus),    div E = ρ,
    C A = B mod 4,    Σ w_plus = Σ w_minus = n0.

Each `Body(x,y,mass,fuel,px,py,rx,ry)` has mass m a power of two
from 1 through G, nonnegative internal energy V (`fuel`), doubled
momentum P and centered position remainder r. Position in each
coordinate is cell + r/(2m), with −m ≤ r < m. Require |P_i| ≤ 2m.
All start centered at rest. The tag has a selector in {+1,−1,0}.
There is one grain of mass G per site initially. The immutable grain
tuple index is its ID, initially y times width plus x. All positions,
momenta, energies, phases, totals and codec inputs are plain Python
integers. No floats or booleans represent numeric state.

## 3. Local rule for one block

Call `state.step(temporal)`. Optional temporal phases T are a matching
immutable grid of Z4 representatives 0..3, default zero. Every force,
contact and donor sees the **old** occupants. Motion writes the next
occupancy only. Steps in this section are local stages, each using
one site and incident neighbours of that stage. A composed block can
span several such reads. Creation of a link lift at genesis, validation,
serialization, binning bodies by their own positions and box sums are
separate from the choice of local dynamics.

1. At the old tag cell swap the E and W channels of the selected
   species. Zero selects neither. Elsewhere stream both walks.
   For selected incident channels c, the doubled impulse to the tag is

       Q = (4K (|c_E|² − |c_W|²), 0).

   Use Q=0 for no selection or empty input. Reverse the selector's
   sign iff Q is nonzero. Equal opposing weights may still exchange
   phases. No caller-supplied coin schedule is needed.

2. Use the v0.3 walk and field kernels. Require all old electric
   components divisible by four. Set b=B'=B−CE/4 and
   A'=A−E/4+grad T modulo four (head minus tail). Rotate each
   sender of charge σ by i^(σT) and hop its outgoing channels with
   i^(σA') using the oriented exponent. The source phase commutes
   with the swap. For arrived channels a' the signed current is

       Jσ,x = σ K (|a'_E(R)|² − |a'_W|²)
       Jσ,y = σ K (|a'_N(U)|² − |a'_S|²).

   Each sent channel has a single arrival of identical weight.
   Thus σK(w'−w)+div Jσ=0 at each site, checked for each sign.
   The link update preserves its curl. With a time-dependent gauge
   χ, add grad χ to A, rotate by i^(σχ) and add χ'−χ to T.
   These changes leave forces and trajectories identical.

3. On each positive edge let N be the minimum endpoint ion count.
   Kick p'=p−E on active links. Inactive links have p=p'=0.
   Request Np'/M electrons, rounded nearest with even ties, and grant
   only from old donor stock in east, north, west, south priority.
   Write f for the actual signed electron flux. Then

       neg' = neg − div f,    pos' = pos
       J = J_plus + J_minus − f,    E' = E + Cᵀ b − J.

   This preserves charge and Gauss since div Cᵀ=0. Verify the
   carrier continuity, kick, fixed ions and token totals. The new
   grids must fit the inherited codec after summing in wide integers.

4. At each site let e=E+E', and R_i=I+T_i where T_i shifts a plane
   forward along axis i. Use the following **local** energy and
   doubled impulse transfer to the resident grain.

       W   = e·(M J + N p')
       q_x = Ex (R_x ρ + 2 Nx) + 4 b R_x Jy
       q_y = Ey (R_y ρ + 2 Ny) − 4 b R_y Jx

   Products with N are componentwise. Use old ρ, new b and granted
   current. If grains coincide, only the smallest resident ID gets
   this pair (D W,q). The others coast. Reject an empty site requiring
   nonzero credit or impulse. Never search a distant cell for a payer.
   The tag always receives (0,Q) separately.

5. For a body receiving (credit,q), use these exact wide operations.
   The floor is Euclidean division even for negative motion.

       P' = P + q
       T_body(P) = (G/m) |P|²
       work = (G/m) q·(P + P')
       V' = V + credit − work
       hop_i = floor((r_i + P'_i + m)/(2m))
       r'_i = r_i + P'_i − 2m hop_i
       cell'_i = cell_i + hop_i   modulo the corresponding dimension.

   Reject negative V' or excessive speed. A half-cell tie chooses
   the larger coordinate before wrap. Each hop is in {−1,0,1} per
   axis. Diagonal destinations are neighbours. The exact displacement
   before periodic reduction is P'/(2m). A hop spends no momentum.
   Grain IDs and masses persist. Check the body energy locally and
   the complete totals against genesis before returning a new block.
   A failed step leaves the parent unchanged.

## 4. Energy proof

Use units of 8G times lattice energy. A physical momentum P/2 gives
8G |P/2|²/(2m)=(G/m)|P|². The old shadow uses units of 2M, hence
the common multiplier D. Group two positive edges and one face per
site, and define the shadow density and flux in the old units.

    u = M (E·E + 4B² − B CE) + Σ_edges N p(p−E)
    Φ = M b (ey_R, −ex_U)
    H = D Σ u + Σ_bodies (T_body + V).

On each active edge, p'=p−E gives
N[p'(p'−E')−p(p−E)]=−Np'e. The same weighted relation holds when
N=0. The change of 4B²−B CE is −b C e by 4(b−B)=−CE.
Taking the dot product of Ampere with e and adding gives

    Δu + W = M(e·Cᵀ b − b C e)
           = M(b ex_U − b_Dn ex − b ey_R + b_L ey)
           = −div Φ.

The code checks this pointwise. W is computed from actual transport
and kicks, including any discrepancy between requested and granted
current. It is exactly the sum of the three v0.3 work increments
at this cell. For each body, q·(P+P')=|P'|²−|P|², so
Δ(T_body+V)=credit. The tag's kinetic gain is paid locally from V.
At each site, before drift, the body gain is D W. Drift transports
each body's energy unchanged to its neighbour. Periodicity cancels
the flux sum, proving ΔH=0. The finite budgets are real acceptance
constraints. The model makes no positivity assertion for u.

## 5. Momentum proof

Let d run over the four unit channel directions. All P below are
in doubled units. Define

    P_field = 4 Σ B (R_x Ey, −R_y Ex)
    P_plasma = 2 Σ (Nx px, Ny py)
    P_walk = 2 K Σ_(species,cell,d) |a_d|² d
    P_total = P_field + P_plasma + P_walk + P_tag + Σ P_grain.

Define L=Σ(Ex R_x ρ + 4 b R_x Jy, Ey R_y ρ − 4 b R_y Jx).
To derive the field change, use the periodic inner product. Forward
shifts transpose to backward shifts, so
⟨v,(T_i−T_i⁻¹)v⟩=0. Faraday and Ampere give

    ΔP_field,x = 4⟨b,R_x (Ey'−Ey)⟩ − ⟨CE,R_x Ey⟩
    ΔP_field,y = −4⟨b,R_y (Ex'−Ex)⟩ + ⟨CE,R_y Ex⟩.

In x the magnetic self term contains R_x(T_x⁻¹−I), which is skew.
The y self term contains R_y(I−T_y⁻¹), also skew. In the x curl
term the difference (T_x−I)Ey vanishes against R_x Ey. Moving the
other difference onto Ey leaves ⟨Ex,R_x(I−T_y⁻¹)Ey⟩. Adding
⟨Ex,R_x(I−T_x⁻¹)Ex⟩=0 and using Gauss yields ⟨Ex,R_x ρ⟩.
Interchanging x,y negates the curl and gives
⟨CE,R_y Ex⟩=−⟨Ey,R_y ρ⟩. Therefore ΔP_field=−L.

Carrier kicks give I=ΔP_plasma=−2Σ(Nx Ex, Ny Ey).
The local grain impulses sum to L−I. The swap changes the selected
walk's doubled x moment from 2K(|E|²−|W|²) to its negative.
Streaming with unit phases preserves directed weights, so
ΔP_walk=−Q. The tag gains Q. Body transport changes neither vector.
Adding −L + I − Q + Q + L − I proves ΔP_total=0 for both axes,
including plasma limitation and periodic wrap. These two identities
use forces and currents independent of the final totals.

## 6. Worked reversal and changed front

On a 7×7 vacuum box put both real unit east channels at (3,3).
Set K=16, select +1, m=64. On the first tick Ex=16 on (2,3)
and (3,3) only. Each resident grain spends 4G·16². The tag gains
64 in x and spends 64G. Its position becomes x=4 with remainder
−64. The other eastbound species is now in that cell. On the
next tick it reverses, the tag reaches x=5 with momentum 128 and
zero internal energy if initialized with 256G. A third tick coasts
to x=6. At face (4,3) the first B is −1, versus −5 with m=1024.
The subsequent step fails exact divisibility. The unit tests also
give a moving grain example with an empty cell on the next block.

For the registered pair, launch at X=16 occurs on 3→4. The heavy
tag has displacement numerator at most 13·4K < 64K, below the
first cell boundary. The light one reaches the right neighbour at
the tie and subsequently travels one cell per tick. The initial
magnetic faces at t=5 are identical. Eliminating E using C Cᵀ=−Δ
gives 4(B_(t+2)−2B_(t+1)+B_t)=ΔB_(t+1)+C J_t. At x=X+1,
north row Y+d, the t=5 face at X has d+1 shortest paths, each
weighted by 4^(−d−1) after launch. Only the heavy case adds the
early source at X+1. Hence the first north values at t=6+d are
−s(d+1)K/4^(d+2) light and −s(d+5)K/4^(d+2) heavy.
The first nonzero time is unchanged at this probe. Its amplitude
changes through the second packet's trajectory.

## 7. Import and commitment

Import with `RecoilBlock(em, plus, minus, units, select, tag, grains,
origin)`. The origin is (H₀,Px₀,Py₀), required after genesis.
Check the v0.1 joint codec domains for both walks and the EM copy,
including clock, link curl and norm checks. The EM grids are copied
on entry and readout. Reject invalid shape, sign, mix, count, mass,
position, Gauss, energy or momentum. Imports prove consistency.
A trusted root or replay is needed to authenticate positions, selector
and compensating fuel changes. A temporal schedule belongs to replay
inputs. It is absent from the state commitment.

Use BLAKE2b-256 with personalization `st-coupled-v04`. Concatenate
the two raw v0.1 joint roots in + then − order, signed int64 K
little endian, signed int8 selector, then the origin and bodies.
Body order is tag then grains by ID, with exactly width×height
grains. Each body contributes (x,y,mass,fuel,px,py,rx,ry).
Each origin or body integer has a sign byte (1 if negative, else 0),
uint64 little-endian length of its minimal magnitude, then that
magnitude little endian. Zero has length and sign zero. The joint
root includes subcell motion even when EM is identical to v0.3.
