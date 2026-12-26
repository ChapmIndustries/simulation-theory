# CONTRACT_CoupledBlock v0.3 | Two mobile charges and an exact exchange ledger

XA · 2026-12-25 · Draft for review

The second packet carries the countercharge. Both packets read and source the
same field. A coin can turn one while the other continues straight. A small
magnetic signal then reaches faces off the line of flight, carrying a
measurable flux of the conserved lattice energy.

[Implementation](../../src/simtheory/contracts/closed_system.py) ·
[Worked examples](../../tests/test_closed_system.py) ·
[Independent oracle](../../tests/test_closed_system_oracle.py) ·
[Registration](../../runs/2026-12-25_closed_system_REGISTRATION.md) ·
[Run note](../../runs/2026-12-25_closed_system.md)

> **Exact walk-weight growth, per sign.** Let `n0 > 0` be the initial
> sum of squared channel magnitudes for one walk and `m` its number of
> accepted mixing layers. Its **total weight = `n0 << m`**, so
> **`bit_length(total weight) = bit_length(n0) + m`**. Each mix adds
> exactly one bit because |a+b|² + |a−b|² = 2(|a|² + |b|²). Phases,
> permutations and hops preserve the sum. Count mixes separately for
> each sign, even if the clocks agree. Since `2^m` must divide K and
> `0 < K < 2^63`, at most 62 mixes fit. With `n0 < 2^64`, the total
> needs at most 126 bits.
> This bounds raw weight. Halving the charge per unit at each mix keeps
> the signed charge fixed. The amplitude and field limits still apply.

## 1. What closes

The invariant is a **signed shadow energy**. It includes the staggered
field and carrier quadratic, a correction for actual electron grants and
a separate work balance for each walk. The walker share is accumulated
midpoint work along its crossings. Its value may be negative.
The exact momentum balance also records recoil carried by the prescribed
coins and fixed medium. Neither account feeds the transition. The model
imposes no finite fuel budget.

This defines conservation for the enlarged ledger. The support records
the impulse a fixed apparatus takes without changing its position or
the next hop. [Version 0.4](CONTRACT_CoupledBlock_v0.4.md) separately
models a moving scatterer and local grains for unmixed walks. A walker
Hamiltonian and an isolated mechanical system remain open. The
field is classical. Here radiation means a transverse disturbance carrying
outward shadow energy through a source-free cut. The source keeps separating
after the turn, so the measurement includes its subsequent field.

## 2. Data, coordinates and one tick

Use the periodic positive edges, staggered clock, signed storage and
quarter-turn phases of [v0.2](CONTRACT_CoupledBlock_v0.2.md). The dimensions
are at least 3 by 3. Sites are (x,y), arrays [y][x]. Subscripts R,U,L,D
mean east, north, west, south. At tick t the electric field and densities
are current, and B, p and link A have label t−1/2. Set M=2^32.

    C E   = Ey_R − Ey − Ex_U + Ex
    Cᵀ B  = (B − B_D, B_L − B)
    div J = Jx − Jx_L + Jy − Jy_D

Start with `ClosedBlock.start(em, plus_cells, minus_cells, units=K, links=A)`.
Use zero tick, LatticeEM RULESET_PLASMA and 0<K<2^63. The vacuum case has
zero stocks. The two nonempty walks have phase charges s=+1 and −1, a
common link grid with C A=B mod 4 and equal initial weight at each site.
A may be lifted once at preparation. Their common initial norm is n0.
Each site weight w_s is the sum of squared moduli of its Gaussian integer
E,N,W,S channels. The two mix counts m_s may differ.

    k_s = K / 2^m_s, exactly integral
    ρ_s = s k_s w_s
    ρ   = pos − neg + ρ_+ + ρ_−

Each walk carries constant total charge s K n0. No static compensator is
added. Require div E=ρ pointwise from genesis onwards. Initialize all
five accounts to zero and store the three genesis totals below.

Call `state.step(plus_layer, minus_layer, temporal)`. Each layer has a
uniform mix flag and local permutations. The common Z4 temporal grid T
defaults to zero. A prime denotes a candidate value.

1. Require every old E component divisible by four. Set B′=B−CE/4 and
   A′=A−E/4+grad T mod 4, using head minus tail for the gradient.
   Thus C A′=B′ mod 4.
2. Rotate each sender by i^(sT). For a mix, take sums and differences
   in pairs (E,N) and (W,S) and increment that walk's m. Permute locally,
   then hop one edge with phase i^(sA′) and opposite exponent on a
   reverse hop. A mix doubles raw weight and halves k. Reject a fractional
   k′. Every output direction enters exactly one receiving channel.
3. Gather the two currents from the arrivals separately. With squared
   modulus denoted by | |², the positive edge components are

       J_sx = s k′_s (|a′_E(R)|² − |a′_W|²)
       J_sy = s k′_s (|a′_N(U)|² − |a′_S|²).

   The weights match those of the senders since every hop is a unit
   phase. Hence ρ′_s−ρ_s+div J_s=0. Test **each sign at each site**.
   The sum alone can hide two opposite errors.
4. For each positive edge let N be the minimum endpoint ion density.
   Use p′=p−E on active links and p=p′=0 on inactive ones. Request
   Np′/M rounded to the nearest integer, ties to even. The donor spends
   its old stock in E,N,W,S order. Denote the signed granted electron
   flux by F. Use the actual grant in all three places below and in work.

       neg′ = neg − div F,    pos′ = pos
       J = J_+ + J_− − F
       E′ = E + Cᵀ B′ − J.

   This gives ρ′−ρ=−div J=div(E′−E) since div Cᵀ=0.
5. Increment the common clock. Check both carrier kicks, both token
   totals, fixed ions, nonnegative stocks, local energy, the five
   accounts, both walk norms n0 2^m, common links, clocks, Gauss and
   all three totals before returning a fresh snapshot.

Each substep uses only the site and incident neighbours of that stage.
A prepared link or flux can itself depend on a previous neighbour read.
No total, digest or schedule lookup at a distant site chooses a local
update. The box-wide sums are audits and account reductions. Static
routes in R1 are local data. The three integer accounts for energy and
the two for recoil do not change a route, current or grant.

## 3. Energy proof, including transport between cells

Use units of 2M times energy. At each site group its two positive edges
and its northeast face. Write dot products here for just those two edge
components. Products with N are componentwise. Let e=E+E′. Define

    u = M (E·E + 4 B² − B CE) + Σ_edges N p (p−E)
    ℓ_s = M e·J_s
    r = e·(N p′ − M F)
    Φ = M B′ (ey_R, −ex_U).

The three energy accounts advance by ΔW_s=Σ_sites ℓ_s and ΔR=Σ_sites r.
The plasma ledger retains the cost of donor limiting as well as rounding.

On each edge N[p′(p′−E′)−p(p−E)]=−N p′ e, by the kick or N=0.
The change in 4B²−B CE is −B′ C e, since 4(B′−B)=−CE.
Expanding E′²−E² with Ampere now gives

    Δu + ℓ_+ + ℓ_− + r = M (e·Cᵀ B′ − B′ C e)
                        = M (B′ ex_U − B′_D ex − B′ ey_R + B′_L ey)
                        = −div Φ.

This is checked **before summing**. Periodicity cancels all interior
fluxes in the box sum. Thus

    H = Σ_sites u + W_+ + W_− + R

is constant. The code also recomputes Σu using the earlier single-slice
shadow and compares H to its genesis value. Work entries use independent
crossings and grants, never an observed deficit in H. The local identity
continues to hold when an electric link in the successor will prevent
the next exact step. A cut flux depends on the stated grouping of edges
and faces. Use this convention when reproducing R1.

## 4. Momentum proof and the role of the supports

Let T_i shift forward on axis i and R_i=I+T_i add the two endpoints.
Use componentwise sums over sites and doubled momentum units. Let d
range over the four unit direction vectors.

    P_field = 4 Σ B (R_x Ey, −R_y Ex)
    P_fluid = 2 Σ (Nx px, Ny py)
    P_walk  = 2 Σ_(s,site,d) k_s |a_sd|² d
    P       = P_field + P_fluid + P_walk + S.

The walker convention assigns one momentum unit per unit of absolute
transported charge on a directed channel. It is a choice of lattice
moment, without a mass-shell relation. Compute the following quantities
directly from the transition.

    L = Σ (Ex R_x ρ, Ey R_y ρ) + 4 Σ B′ (R_x Jy, −R_y Jx)
    I_fluid = −2 Σ (Nx Ex, Ny Ey)
    I_coin  = 2 Σ_(s,site,d) (k′_s |sent_sd|² − k_s |a_sd|²) d
    ΔS = L − I_fluid − I_coin.

L is the discrete Lorentz impulse on matter, using old total density
and the actual current J. The update assigns any impulse that the
carrier kicks and coins do not take to the fixed medium and steering
apparatus. The support receives zero displacement work by convention.
Streaming preserves each sent channel's directed weight. Therefore the
fluid and walk moments change by I_fluid and I_coin respectively.

To check the field change, write ⟨ , ⟩ for a periodic site sum of
products. A forward shift transposes to its inverse, so
⟨f,(T_i−T_i⁻¹)f⟩=0. Expanding the x component gives

    ΔP_field,x = 4 ⟨B′, R_x (Ey′−Ey)⟩ − ⟨CE, R_x Ey⟩
               = −4 ⟨B′, R_x Jy⟩ − ⟨Ex, R_x ρ⟩.

Indeed R_x(T_x⁻¹−I)=T_x⁻¹−T_x kills the magnetic self term.
In the curl product the (T_x−I)Ey term vanishes against R_x Ey.
Moving the remaining difference onto Ey gives
⟨Ex,R_x(I−T_y⁻¹)Ey⟩. Adding ⟨Ex,R_x(I−T_x⁻¹)Ex⟩ adds zero, leaving
exactly the Gauss density. For y, R_y(I−T_y⁻¹) is skew and
⟨CE,R_y Ex⟩=−⟨Ey,R_y ρ⟩. Hence

    ΔP_field,y = 4 ⟨B′, R_y Jx⟩ − ⟨Ey, R_y ρ⟩.

So ΔP_field=−L and ΔP=0. The implementation computes ΔS from L and
the kick and coin data. The independent test recovers S instead by
subtracting predicted momenta from the initial total. They must agree.

## 5. Atomicity, gauge and bytes

The EM input and public accessor use copies. Link planes, amplitudes,
accounts and origin are immutable. Evolution accepts Python integers
only in numeric state. Use wide intermediates, including the complete
Ampere sum before range validation. Preserve the v0.1 EM and walk codec
bounds, including signed int64 grids, symmetric signed amplitudes and
unsigned 64-bit clocks and n0. The species order is always + then −.
Reject invalid shapes, routes, exponents, scales, domains, overflows
and failed audits without modifying the parent. No clipping repairs
a failed step.

Under a gauge change χ_t, rotate each species by i^(sχ_t), add grad χ_t
to A, and add χ_(t+1)−χ_t to T modulo four. Each hop then has exactly
the destination rotation. All currents, work, support and EM grids
are identical across gauges. Compare roots within a gauge.

Import with `ClosedBlock(em, plus, minus, K, accounts, origin)`. At
genesis the origin may be computed. On later imports supply it as the
integer tuple (H,Px,Py). A snapshot checks self-consistency only.
Offsetting changes to two accounts can preserve totals. Compare a
trusted root or replay from trusted inputs including the layer and
temporal schedule to authenticate history.

The state root uses BLAKE2b with digest size 32 and personalization
`st-coupled-v03`. Feed the following in order without padding.

| Item | Encoding |
|---|---|
| EM and plus, EM and minus | Two raw 32-byte [v0.1](CONTRACT_CoupledBlock_v0.1.md) joint roots |
| K | Signed int64 little endian |
| W_+, W_−, R, Sx, Sy, H₀, Px₀, Py₀ | Eight signed integers in the encoding below |

For each wide integer write a sign byte (1 for negative, 0 otherwise),
the uint64 little-endian byte count of its minimal unsigned magnitude,
then that magnitude little endian. Zero has sign 0 and length 0. No
raw schedule or future input enters the snapshot root.

## 6. Worked predictions

* On a 7 by 7 vacuum put both unit east channels at (3,3), K=16.
  With identity layers both arrive at (4,3) and all fields stay zero.
  Swap E and W for the plus member only. Ex becomes 16 on (2,3) and
  (3,3). The field shadow is 512M. Both work entries are −256M and
  the support gains (64,0). The initial totals (0,64,0) survive.
  Next, B at (3,3) is −4 and at (3,2) is +4. One tick later B at
  (3,4) is −1. Ex at (3,5) is 1, so a fourth step must reject.
* With full density M and the same turn, the second block also carries
  electron flux −16 on each of the original two edges. Their Ex becomes
  −8, the plasma correction stays zero and the shadow is 1024M.
* On a 3 by 3 torus put a north channel of sign + and a south channel
  of sign − at every site, K=4. With no mixing and zero initial fields,
  no charge density changes. The two currents add to +8 on every y
  edge. Thus Ey′=−8 and each work entry is −288M. A continuity-only
  check would miss this circulating current.

## 7. When the signal arrives

Use the [registered geometry](../../runs/2026-12-25_closed_system_REGISTRATION.md).
A positive or negative member s turns at (X,Y) at tick τ. The two
oriented currents add to −sK on the two flanking x edges. At τ+1
only E has changed. The first magnetic values at τ+2 are −sK/4 on
the two faces above those edges and +sK/4 below. With n=t−τ−1,
b_n the stored magnetic grid and Δ the five-point Laplacian, C Cᵀ=−Δ
gives the vacuum recurrence

    4(b_(n+1)−2b_n+b_(n−1)) = Δ b_n + C J_(τ+n).

The homogeneous Fourier symbol obeys
sin²(ω/2)=[sin²(kx/2)+sin²(ky/2)]/4, giving long-wave speed 1/2.
The earliest path from either face to a probe d rows farther out in its
column has d vertical steps. Each supplies a factor 1/4. The adjacent
column and later sources need more time. Thus first support arrives at
τ+2+d with magnitude K/4^(d+1), with the original sign. On the north
edge one row ahead, Ex was zero and becomes the negative of this B.
Summing Φy across both columns gives positive 2M(K/4^(d+1))².

There is also an exact half-speed diagnostic. Sum the first difference
b_n−b_(n−1) along x to obtain u_n(y). The projected source is constant
after separation, so 4δ²u=Δ_y u. For z=2(y−Y)+1 the first and third
moments start at zero and both equal −sK at n=1. Since Δ_y z=0 and
Δ_y z³=24z, the moments evolve as −sKn and −sKn³ until wrap. Their
ratio divided by four gives squared radius n²/4. At transverse radius
r=d+1/2 the crossing tick is τ+1+2r. The first nonzero sample can
arrive earlier. The [runner](../../experiments/closed_system.py) checks
both, including a direct path sum for B at the crossing. The unturned
pair has zero net current everywhere and no defined moment radius.
