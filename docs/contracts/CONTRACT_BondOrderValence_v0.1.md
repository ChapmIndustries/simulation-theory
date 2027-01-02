# BOND_ORDER_VALENCE v0.1 · law 28

Ruleset `0x434D001B` · domain `st-chem-v27` · experimental H/O/N/C surface.

Law 28 gives C–C, C–N, C–O and N–N a local bond order. Each end
reserves room for its other sigma contacts before it offers pi slots.
A second pass shares those slots among competing edges. The force includes
the effect of each offer on neighbouring bonds. The attraction strength
and the observable bond count use different quantities.

This document specifies a single force evaluation, then the ledger that
uses it. All indexing starts at zero. A reproduction of the evaluator
needs no fitted files or other code. The inherited terms below fix the
meaning of law 23 on the PR 151 base. Their calibration stays unchanged.

## Interface, units and arithmetic

- `neighbours(box, x)` returns the local dictionary G from sorted index
  pairs to integer displacement triples. `pairs(sp, A)` takes the already
  active graph A. `evaluate(sp, G, *, seed=0, temperature=2000, ids=None)`
  prepares the sites and composes the full law. Both results have fields
  `potential` (integer), `kick` (tuple of signed integer triples in site
  order) and `bonds` (lexicographically sorted tuple of pairs).
- Q = 2^32 ticks per Å, F = 2^40, U = 2^59 ticks per eV, S = 2^96.
  Q40 quantities represent their real values times F, including energies
  in eV, slopes in eV/Å and dimensionless numbers. A kick component J
  represents force in units of 2^-28 eV/Å. Q59 potential is signed.
  Use unbounded integer intermediates. Powers in formulas are mathematical.
- For m positive, N(x,m) takes q,r = divmod(x,m) with 0 ≤ r < m and
  returns q+1 if 2r > m or if 2r = m and q is odd, else q. This includes
  negative x. M(x,y) = N(x*y,F), D(x,y) = N(x*F,y). All // operations
  round down, including on a negative product. Root means floor integer
  square root. Never fuse or reassociate rounded operations. Raw sums
  and products have no implied rescaling. Clamp cosine to [−F,F].
- The ordered species tuple uses H=0, O=1, N=2, C=3. Here N with arguments
  denotes rounding. Site ids default to 0 through n−1. A component cut
  out of a larger graph keeps its original distinct nonnegative integer ids
  in this tuple. Require 0 ≤ seed < 2^64 − max(ids, default=0), one id per
  site, and temperature in {2000,2500,3000} K. Reject invalid tags, types,
  duplicate ids or lengths. Integer inputs exclude booleans.

## Graph and composition

Use an even cubic side 7Q ≤ box < 28Q, coordinates modulo box. For i < j
compute each axis of d as (x_i − x_j + box//2) mod box − box//2. Include
the edge iff d·d ≤ (N(252Q,100)+1)^2. Read the home cell and its 26
periodic neighbours once per distinct cell. With box//(7Q) cells per
axis they span this local box. For a finer edge search use box//10823317587
cells per axis, key floor(x*count/box), the same deduplication and cutoff.
Use only supplied edges thereafter. Missing edges contribute nothing.
Compute all rows before endpoint sums. Pass endpoint summaries along
incident edges to evaluate competitors, then send slope increments back
on those same edges. There is no global capacity pool or bond-history
filter. A four-site term can use relative coordinates assembled along a
local path. Do not extend this single-neighbourhood frame rule by silently
truncating its stars.

Each nitrogen gets a persistent sheet. Form bytes [2,1,1] followed by
temperature (2 bytes), seed + its permanent id (8) and attempt (8), all
unsigned little-endian. For attempts 0 through 2^64−1 use BLAKE2b with
digest size 16 and personalization ASCII `st-rm34-sheet`. Read the digest
as unsigned little-endian w. Retry if w ≥ 2^128 − (2^128 mod 6), failing
on exhaustion. Residue w mod 6 of 0 selects sheet 2, 1 or 2 selects 4,
and 3 through 5 select 6. Other species have mark −1.

A is G less every N–O edge at a sheet-6 N. H0 is the subset of G with
both endpoints in {H,O}. Add energies and kicks componentwise as follows.

    pairs(sp,A)
    + HOCO saddle and basin corrections on A
    + TRANSFER(sp,H0) − ordinary_pairs(sp,H0)
    + removed-edge repulsions and open N–O–O barriers on G

For empty H0 the third line vanishes. Keep only the bonds of pairs(sp,A).
This is also law 23 minus ordinary_pairs(sp,A) plus pairs(sp,A).
All three pair uses, including the isolated HOCO subtraction described
below, have the same radial data. A Q40 energy subtotal becomes Q59 by
multiplying by 2^19. Never apply this conversion twice to TRANSFER or
scale a projected kick by the energy conversion.

## Pair data and table compiler

| kind | elements | De (eV) | re (Å) | frequency (cm^-1) | lo | hi | nu |
|---:|:---|---:|---:|---:|---:|---:|---:|
| 0 | HH | 4.7446 | 0.74144 | 4401.21 | 110 | 170 | 0 |
| 1 | HO | 4.621 | 0.96966 | 3737.76 | 130 | 180 | 0 |
| 2 | OO | 5.213 | 1.20752 | 1580.19 | 160 | 200 | 0 |
| 3 | NH | 3.598039 | 1.03621 | 3282.27 | 135 | 185 | 1 |
| 4 | NO | 6.624661 | 1.15077 | 1904.204 | 150 | 200 | 2 |
| 5 | NN | 9.905180 | 1.097685 | 2358.57 | 145 | 200 | 1 |
| 6 | CH | 3.643156400 | 1.1199 | 2858.5 | 140 | 190 | 1 |
| 7 | CO | 11.245021420 | 1.128323 | 2169.81358 | 150 | 200 | 1 |
| 8 | CN | 7.851834 | 1.17182 | 2068.59 | 150 | 200 | 1 |
| 9 | CC | 6.359316 | 1.24253 | 1854.71 | 160 | 200 | 1 |

Kinds are unordered. lo and hi are in 0.01 Å and nu is the integer
occupancy multiplier for the hydrogen rule. Only the immutable table
compiler uses Decimal. Use precision 70, round half even, Emin −999999,
Emax 999999, clamp 0, exact decimal inputs, and correctly rounded exp
and sqrt. Use species masses (1.00794,15.9994,14.003074,12) in u,
1.66053906660e−27 kg/u, 1.602176634e−19 J/eV, and
2.99792458 = light speed in cm/s times 10^-10 m/Å numerically.

    mu = mass_i * mass_j / (mass_i + mass_j)
    a = 2 * 3.14159265358979323846264338327950288 * 2.99792458 * frequency
        * sqrt(mu * 1.66053906660e-27 / (2 * De * 1.602176634e-19))
    for k = 0 .. 2*hi inclusive:
        g = exp(-a * (k/200 - re))
        t = max(0, (k - 2*lo)/(2*(hi-lo)))
        w = 1 - t^3 * (10 - 15*t + 6*t*t)
        dw = -30*t*t*(1-t)^2 / (2*(hi-lo))
        R = De*g*g
        A = 2*De*g
        knot = (w*R, (dw-a*w/100)*R, w*A, (dw-a*w/200)*A)

Each knot entry is multiplied by F then rounded to the nearest integer
with ties to even. The derivative entries are per knot. At integer
r = root(d·d) take k,t = divmod(200*r,Q). Return four zeroes for k ≥ 2*hi.
For each of the two value/derivative pairs (x,u) at k and (y,v) at k+1 use

    c = 2*(x-y) + u + v
    h = 3*(y-x) - 2*u - v
    value = max(0, x + ((u + ((h + (c*t // Q))*t // Q))*t // Q))
    slope = 200 * (u + ((2*h + (3*c*t // Q))*t // Q))

Return (R,A,R',A') in that order. Drop a row only if all four integers
are zero. Stars I[k] contain the remaining incident edges. This filtering
is local to pair computations. The longer original graph still drives
HOCO and the inherited terms.

For each kind let depth0 = roundEven(De*F) from exact decimals.
Alpha is the interpolated A at r = N((re*10^9)*Q,10^9), where re*10^9
is an exact integer. In kind order, Alpha (Q40 eV) is

    10433485737874 10161686465174 11463508232149 7912171434309 14567783600812
    21781721172818 8011385646445 24728063615160 17266365561665 13984283774970

## Sigma reservation and pi sharing

Use a weight (x,g) with Q40 value x and a Q40 derivative g[f] for each
retained edge length in Å. An absent derivative is zero. A constant
has zero derivatives. Add and subtract componentwise. Scaling by fixed
c applies M(c,.) separately to the value and every derivative. Product
P(X,Y) has x=M(X.x,Y.x) and g[f]=M(Y.x,X.g[f])+M(X.x,Y.g[f]).
All gradient products below round in exactly that order.

Switch L(T) returns constant 0 for T.x ≤ 0 or constant F for T.x ≥ F.
In between, for t=T.x the value is M(M(t,t),3F−2t) and each derivative
is M(6*M(t,F−t),T.g[f]). For every retained edge e define contact s[e]
by applying L to a weight of value N((hi*Q−100*r)*F,(hi−lo)*Q) with
sole derivative N(−100*F,hi−lo) on e.

Capacities V are C=4, N=3, O=2. Promote exactly CC, CN, CO and NN.
For each promoted e=(i,j), work as if e itself were present at unit
contact, including in the taper.

    for k in (i,j):
        free = V[k]*F − sum(s[f] for f in I[k] excluding e)
        slot[e,k,m] = L(free − m*F) for m=0,1,2
    mix[e] = L(sum of those other contacts over both ends,
               omitting f only when e and f are both CO)
    want[e] = P(slot[e,i,1],slot[e,j,1]) + P(slot[e,i,2],slot[e,j,2])

The CO exemption applies only to mix. A CO neighbour always spends
capacity. After finishing every want, compute a ration at each end k.

    supply = slot[e,k,1]+slot[e,k,2]
    demand = want[e] + sum(P(s[f],want[f]) for promoted f in I[k] except e)
    if supply.x >= demand.x: ration[k] = constant F  (includes zero/zero)
    else:
        z = D(supply.x,demand.x)
        ration[k].x = z
        ration[k].g[f] = D(supply.g[f] − M(z,demand.g[f]),demand.x) for each f

    support = P(slot[e,i,0],slot[e,j,0])
    allowed = P(want[e],P(ration[i],ration[j]))
    depth = constant N(sigma*F,1000) + scale(allowed,N(2770*F,1000))
    t = root(depth.x*F*F // depth0)
    dt = N(F*F*F,2*depth0*t)
    amp = weight(t, {f: M(dt,depth.g[f])})
    target = P(support,amp)

Here sigma is 1710 meV for NN and 3940 meV otherwise. Each allowed
pi slot contributes 2770 meV. Store mix, target and support per edge.
For unpromoted edges all three weights are constant zero.

## Pair energy, overfill, slopes and census

Initialize factor and extra to zero per retained edge. Accumulate across
all edges before projecting any slope. For nu > 0 use the table above,
including nu=1 for every promoted kind. For each such edge compute

    tau = D(A,Alpha)
    if tau >= F: w,w' = F,0
    else: u=F−tau, u2=M(u,u), w=F−M(u2,u), w'=3*u2

Use C and N only as hydrogen centres. First sum used[k] = Σ nu[f]*w[f]
over I[k]. Every incident edge there has nonzero nu. There is no greedy
choice or clipping of the total. For CH and NH take k as centre and h as
hydrogen. The overfill sees the current edge. The bonus excludes it.

    E = used[k] − V[k]*F
    if E <= 0: psi,dpsi = 0,0
    elif E < F//2: psi,dpsi = 4*N(E*E,F),8*E
    else: psi,dpsi = 4*(E−F//4),4*F
    m = V[k]−1
    x = used[k]−w[e]
    beta = N(118408799*F,10^9) on C or N(94220757*F,10^9) on N
    if x >= m*F: g,dg = F+beta,0
    else:
        q = F−N(x,m)
        g,dg = F+M(beta,F−M(q,q)), M(beta,N(2*q,m))
    n = root(sum(A[f]^2 for f in I[h]) + A[e]*M(A[e],psi))
    b = D(A[e],n) if n else 0
    share = M(g,b)
    linked = 2*A[e] > n
    if n:
        sb = M(share,b)
        big = M(sb,b)
        factor[e] += 2*share − M(big,F+psi) − N(M(big,M(dpsi,M(tau[e],w'[e]))),2)
        for f in I[h] except e:
            factor[f] -= M(D(A[f],n),sb)
        for f in I[k] except e:
            rho = M(D(A[e],Alpha[kind[f]]),w'[f])
            factor[f] += nu[f]*(M(dg,M(rho,b)) − N(M(big,M(dpsi,rho)),2))

For every other e let J be the union I[i] ∪ I[j], with e present once.
For HO alone remove all CO edges from J. Read l=mix[e], T=target[e],
B=support[e]. The following uses scalar .x and edge derivatives .g.

    n = root(sum(A[f]^2 for f in J))
    b = D(A[e],n) if n else 0
    share = b + M(l.x,T.x−b)
    if n:
        factor[e] += M(F−l.x,2*b) + M(l.x,T.x)
        for f in J including e:
            factor[f] -= M(F−l.x,M(D(A[f],n),M(b,b)))
    for each f:
        extra[f] -= M(A[e],M(T.x−b,l.g[f]))
        extra[f] -= M(A[e],M(l.x,T.g[f]))
    occ = b + M(l.x,B.x−b)
    linked = (2*occ > F and A[e] > 0) if l.x != 0 else (2*A[e] > n)

Each edge adds R−M(A,share) in Q40. Admit a bond exactly when linked
and 10000*(d·d) < (lo*Q)^2. The squared comparison uses the original
components. After all contributions, slope = R'−M(A',factor)+extra.
For r>0 each axis adds N(−slope*d_axis,4096*r) to i and its exact
opposite to j. At r=0 skip projection only. Add the bend below, then
convert the total energy to Q59. This completes pairs.

For ordinary_pairs use the second branch for **all** edges, l=T=B=0,
the complete two-star union even on HO, and the same bend. This is the
inherited law-18 pair arithmetic, also used in the isolated basin below.

### O–C–O bend

For each carbon take all CO arms with A>0 and r>0, oriented d=x_C−x_O
by sign reversal of the given vector where needed. A0=N(44192422881*F,10^9)
and K=N(12928893272*F,10^9) are Q40 eV. For each arm set t=min(F,D(A,A0)),
w=M(t,2F−t), w'=M(2*(F−t),D(A',A0)). Each unordered pair i,j adds
M(W,c) Q40 eV for W=M(K,M(w_i,w_j)), c=clamp(N(F*(d_i·d_j),r_i*r_j)).
For each order of the pair and each axis use

    h_i = D(d_i_axis,r_i), h_j = D(d_j_axis,r_j)
    L = M(M(K,M(w'_i,w_j)),c)
    G = M(L,h_i) + N(Q*M(W,h_j−M(c,h_i)),r_i)

Add N(−G,4096) to C and its negative to oxygen i.

## Nitrogen preparation terms

At each removed edge use the NO radial R and R' alone, with the same
projection as above. Each remaining NO edge and each OO edge sharing
its O give one barrier using their respective floor radii r,s. Use Q40
eV heights 334754177469 (sheet 2) and 665648775152 (sheet 4). These are
the frozen law-22 heights. Outside 3Q//2 < r < 2Q and s < 2Q (both
conditions required), the barrier is zero. Otherwise

    u=(4*r−7*Q)*256
    a=F−M(u,u), a2=M(a,a)
    v=M(height,M(a2,a)), dr=M(height,−24*M(u,a2))
    if s <= 3*Q//2: return (v,dr,0)
    t=(2*s−3*Q)*256
    x=min(t,F−t), x2=M(x,x)
    tail=M(M(x2,x),10*F−15*x+6*x2)
    w=F−tail if t <= F//2 else tail
    dw=−60*M(x2,M(F−x,F−x))
    return (M(v,w),M(dr,w),M(v,dw))

Add the Q40 energy once and project the last two outputs separately on
the NO and OO edges per path, before summing. Convert energies to Q59.

## HOCO corrections on the active graph

For each C, each attached O with a CO edge, each H linked by a supplied
HO edge to that O and each **other** terminal O with a CO edge at that C,
enumerate the ordered sites (C, terminal, attached, H). Here existence
of the graph edges suffices, independent of census or table support.
Use vectors u=terminal−C, v=attached−C, w=H−attached from the edges,
reversing sign as needed. Add both saddle corrections and one basin
correction per ordering. Accumulate Q40 energies and project each term
individually. All coefficient arrays below are decimal integers in
10^-8 of their stated physical units. Convert each entry a separately
to N(a*F,10^8) before use.

### Geometry and common projection

For vectors u,v,w form r_i=root(d_i·d_i) and x=(256*r_0,256*r_1,
256*r_2,c01,c12,c02), where c_ij=clamp(N((d_i·d_j)*F,r_i*r_j)).
Compute only after the short-length guards below. The first three
coordinates have units Å, the last three are dimensionless. For projecting
a radial array R and angular derivatives B[3..5], use the indicated
oriented vectors d_i = position_head − position_tail. For each axis,

    h_i = D(d_i_axis,r_i)
    g = M(R[i],h_i)
    for l,(a,b) in [(3,(0,1)),(4,(1,2)),(5,(0,2))] with i in (a,b):
        dc = h_(a+b−i) − M(x[l],h_i)
        g += D(M(B[l],dc),x[i])

Add N(−g,4096) at head and its opposite at tail. Additional vectors
i=3..5 in the basin have no angular contributions.

Define rise(X,l,h) with endpoints in 0.01 Å. Put a=N(l*F,100),
b=N(h*F,100). Return (0,0) at X≤a, (F,0) at X≥b. Inside return
(M(M(t,t),3F−2t),N(6*t*(F−t),b−a)) for t=D(X−a,b−a).
Fall means (F−value,−derivative) using this same rise.

### Two saddles

Skip both saddles if any r ≤ Q//4, r_0 ≥ 2Q or 10*r_2 ≥ 18Q.
Coefficients for q=1 and 2 respectively are six reference coordinates,
an energy in eV, six first derivatives, curvatures on 3,4,q, and width
in Å. Derivatives are eV per coordinate unit or squared unit as appropriate.

    112942951 212971580 96742378 -55016935 5170371 -86238199
    -2534610 -13086757 0 10978040 5832130 4876661 9619872
    23009327 16087725 -223959423 38914740

    116518619 120788115 133120463 -92021102 42386662 -3552561
    36891952 -112794179 -57536571 71078893 -519462884 -42986026 -38958094
    4039702087 33672663 -810407671 36378085

For each converted row a use delta=x−a[0:6], width=a[16]. Skip the row
if abs(delta[q]) ≥ width. Slices exclude the upper endpoint.

    G = a[7:13] copied
    E = a[6] + sum(M(G[i],delta[i]) for i=0..5)
    for i,k in ((3,a[13]),(4,a[14]),(q,a[15])):
        E += N(M(k,M(delta[i],delta[i])),2)
        G[i] += M(k,delta[i])
    z = D(delta[q],width)
    y = F−M(z,z)

In order apply windows at indices 0,1,2,q. For the first three, if
x[i] < F//2 use rise(x[i],25,50), else use (F,0) at i=q or fall
at the respective endpoints (150,200), (150,174), (130,180) otherwise.
The final window at q is (M(M(y,y),y),D(−6*M(z,M(y,y)),width)).
For each window (t,dt) scale every G component by M(G[j],t),
then add M(E,dt) to G[i], then set E=M(E,t). Add E once. Project
G[0:3] and G[3:6] onto (u,v,w) for this row.

### Four-site basin

Build unwrapped local positions (0,u,v,v+w). Use all six vectors in the
order (1,0),(2,0),(3,2),(3,0),(2,1),(3,1), head first. Compute their
floor lengths r_i and X_i=256*r_i. For indices 0..5 take rise(X_i,l,h)
with endpoint pairs (80,95),(85,100),(55,70),(128,161),(158,198),(133,165).
For i<3 only, if this rounded value equals F replace the entire window by
fall(X_i,l,h) with pairs (142,165),(165,204),(110,132). A zero final value
at any index suppresses the entire basin. Otherwise use the same x as for
the saddles and form OLD on these four ordered sites. OLD consists of
ordinary_pairs on the six unwrapped edges (use reversed signs for i<j)
including the bend, **plus both saddles for every eligible ordering on
these six edges**, including the swapped oxygens. No basin recursion,
H/O replacement, or bond-order modification enters OLD. Keep its Q40
energy and already rounded kicks.

Basin coefficients, flattened in the following order, are two sets of
five rest coordinates and five curvatures, five polynomial coefficients
in eV, two sets of five shifted rest coordinates, and one eV offset.
Coordinate units and curvature units are the same as for the saddles.

    117630346 133927676 96068227 -60313029 30614576
    8323027563 3809264977 5094114694 1370803613 461122454
    118149153 132640570 97020803 -64658574 31068248
    7870252435 3029567736 4653855421 1604522593 574674757
    -87985768 4450946 -38141681 -613222 1650788
    112942951 212971580 96742378 -55016935 5170371
    116518619 120788115 133120463 -92021102 42386662
    -1586602142

For the converted array a take the following steps sequentially.

    c,d,g = x[3:6]
    m,n = F−M(c,c),F−M(d,d)
    p = M(m,n)
    if p < N(F,25): den,slope = N(F,10)+N(5*p,2),5*F//2
    else: den=root(p*F), slope=D(F//2,den)
    z=clamp(D(g−M(c,d),den))
    E,dz = a[24],0
    for k = 23,22,21,20:
        dz = E+M(z,dz)
        E = a[k]+M(z,E)
    E += a[35]
    alpha,da = rise(x[1],138,204)
    beta,db = rise(x[2],99,132)
    mix = N(F+z,2)
    G = six zeroes
    for i = 0..4:
        rest = a[i]+M(mix,a[i+10]−a[i])
        K = a[i+5]+M(mix,a[i+15]−a[i+5])
        rs = a[i+25]−rest if i in (0,3,4) else 0
        rest += M(alpha,rs)
        rh = a[i+30]−rest if i != 2 else 0
        y = x[i]−rest−M(beta,rh)
        half = N(M(y,y),2)
        cost = M(K,half)
        weight = F
        if y>0 and i in (1,2):
            depth = (4+i)*F//4
            scale = D(depth,depth+cost)
            cost = M(cost,scale)
            weight = M(scale,scale)
        E += cost
        gy = M(M(K,y),weight)
        G[i] += gy
        G[2] -= M(gy,M(db,rh))
        gr = gy if i==2 else M(gy,F−beta)
        G[1] -= M(gr,M(da,rs))
        if i in (0,3,4): gr=M(gr,F−alpha)
        dz += N(M(M(half,weight),a[i+15]−a[i+5])−M(gr,a[i+10]−a[i]),2)
    G[5] = D(dz,den)
    dp = M(M(G[5],z),slope)
    G[3] += M(dp,M(2*c,n))−M(G[5],d)
    G[4] += M(dp,M(2*d,m))−M(G[5],c)
    E -= OLD_energy_Q40
    R = [G[0],G[1],G[2],0,0,0]
    W = F
    for i = 0..5, using its final window t,dt:
        R = [M(v,t) for v in R]
        R[i] += M(E,dt)
        E = M(E,t)
        W = M(W,t)

Add E, then for each noncarbon site and axis subtract M(OLD_kick,W)
at the site and add the same integer at carbon. Finally project on the
six oriented vectors with R and angular B[l]=M(G[l],W) for l=3,4,5.

## Inherited TRANSFER on the H/O subgraph

This section defines the **replacement** H/O contribution (law 9), evaluated
on H–H, H–O and O–O edges only. Use the original indices, giving all other
sites zero kick. Its energy is already in U units per eV. Its bond list
does not enter the census. Variables in this section are local.

### Wells and edge list

Use S = 2^96. Table columns are equilibrium radius b in 10^-5 Å, depth D
in meV, inverse length a in 0.01 Å^-1 and taper limits l,h in 0.01 Å.

    kind             b     D    a    l    h
    0  HH        74144  4478  200  105  140
    1  HO        96966  4411  230  125  168
    2  OO       120752  5117  255  160  200
    3  OO + H   133100  2789  255  160  200
    4  OO + 2H  145180  2114  255  160  200

The edge kind is the sum of the species codes (0, 1 or 2). Keep an input
edge with Q32 displacement d iff 10000 dot(d,d) <= (h Q + 100)^2 for that
kind. This includes a one-coordinate-unit halo. Build both endpoint stars
from this fixed list, including zero-weight edges. An outward arm from site
i on edge (i,j), i < j, is −d, and from j it is d. Compute the Q96 radius
r = isqrt(dot(d,d) × 2^128) directly. For any table row at r the well
returns (E,w) in S units per eV and S units per unit occupancy.

    if 100r <= l S: T = S
    if 100r >= h S: return (0,0)
    if l S < 100r < h S:
        t = (100r − l S) // (h − l)
        T = S − (t^3 (10 S^2 − 15 t S + 6 t^2)) // S^4
    z = r − N(b S,100000)
    g = S − N(a z,102400)
    repeat exactly ten times: g = g^2 // S
    L = N(T (g − S)^2,S^2)
    E = N(D (L − T),1000)
    w = T if z <= 0 else T − L

Use the edge kind's well unless a conditional O–O row is requested.

### Angles

Use Q32 vectors, f = (Q // 4)^2 and a dot product denoted by a centered dot.
Both angle functions return S units per eV. The cosine targets below are
dimensionless billionths. Take one square root of the product in each case.

    bend(u,v):
        m = isqrt(max(u·u,f) max(v·v,f))
        e = N((u·v) S,m) − N(−250380004 S,10^9)
        return N(2 e^2,S)
    twist(u,v,p):
        Dp = p·p, A = u·p, B = v·p
        m = isqrt(max((u·u) Dp − A^2,f^2) max((v·v) Dp − B^2,f^2))
        e = N(((u·v) Dp − A B) S,m) − N(−401947777 S,10^9)
        return N(e^2,10 S)

### Pair energy

Add N(E U,S) once per edge, except for an O–O edge (i,j) of nonzero w
where at least one endpoint has degree greater than one. For this exception
use the following entire pair contribution instead.

At each O endpoint take all incident H arms of nonzero occupancy. Make
choices of no H (ID −1, zero vector) and of each individual H (atom ID and
outward O-to-H vector). With m such arms, a choice has weight
N(product,S^(m−1)), multiplying its selected arm's w and every other
arm's (S−w) as **one exact product**. For the empty choice every factor
is (S−w). With m = 0 give the sole empty choice weight S. Do not renormalize.

    p = outward vector i to j
    core = E + N(5117 w,1000)
    total = core S^2
    for every pair of choices (h,x,u) at i and (k,y,v) at j
        # entries are H ID, weight, vector
        if h == k:
            if h == −1: total += x y (E − core)
            continue
        both = (h >= 0 and k >= 0)
        (V,W) = well(row 4 if both else row 3, same O–O radius r)
        angle = 0
        if h >= 0: angle += bend(u,p)
        if k >= 0: angle += bend(v,−p)
        if both: angle += twist(u,v,p)
        total += x y (V − core + N(W angle,S))
    add N(total U,S^3)

### Star energy and transfer term

For each unordered pair of distinct edges at a center, let u,v be their
outward arms and P the exact product of their two occupancies. Add the
following contributions independently in U units. All penalty and transfer
coefficients here are in meV.

* At H add N(c P U,1000 S^2), with c = 4800 for unlike neighbors and
  5000 for like neighbors. For unlike neighbors **also** add the transfer
  term below. Use x = HH occupancy, y = HO occupancy and z = S − y.

      N(U x y (−139 S^2 + 1996 S z − 406 z^2),1000 S^4)

* At O with two O neighbors add N(5800 P U,1000 S^2). With two H neighbors
  add N((1000 bend(u,v) − 691 S) P U,1000 S^3). With unlike neighbors the
  pair contributes zero here.
* In addition, for every unordered triple of H arms at O, add
  N(6500 w1 w2 w3 U,1000 S^3), using their three occupancies.

### Graph differences

Sum the rounded pair, star and transfer contributions to get V in U units.
For each retained edge (i,j) and Cartesian component k, perturb **only**
d[k] on that edge by −1 and +1 Q32 integer unit, holding every other
displacement and the retained list fixed. Recompute all affected wells,
vectors, weights and terms. Add V(−1) − V(+1) to kick[i][k] and its
negative to kick[j][k]. There is no additional division or shift. Restore
the unperturbed input between probes. Equivalently, recompute just that
edge's pair, both endpoint stars including transfer terms, and, for an
HO edge, every O–O pair at its O atom. Even an edge of zero central
occupancy gets both probes.

## Staggered frames and commitments

Use exact tuples of integer triples for positions and momenta, one per
site in order. Empty is legal. Positions lie in [0,box), staggered p fits
signed 64 bits, tick fits unsigned 64 bits. Validate after every step.
Mass m in 1/1024 u is (1032,16383,14339,12288) in species order. The
velocity scale of p is 16Q*m per Å per coarse step. A coarse step is
eight fine ticks, duration sqrt((1.66053906660e−17/1.602176634e−19)/2^14)
fs for reporting. Site indices are permanent in a frame.

At x take J from evaluate. Set p_new=p+2J and drift each coordinate by
N(p_new,128*m). Reject a drift triple of squared norm > Q^2. Wrap x
plus drift mod box and advance tick by one. Undo by subtracting the drift
using current p, wrapping, then subtracting twice the kick at the restored
x and decrementing tick. Keep species, box, seed and temperature unchanged.

    E = potential/U + Σ p_i·(p_i+2J_i)/(1024*U*m_i)   in eV
    DEN = 1024*U*lcm(1032,16383,14339,12288)
    A = DEN*E   exact integer

Genesis requires the exact law-28 frame type at tick zero and a band in
[0,1/10] eV given as int or Fraction, stored as a reduced Fraction.
Coarse start first transforms p to 16p+7J. Fine genesis accepts p as is.
Reference is A of the fine genesis frame. A boundary has tick divisible
by 8, height tick//8, integer reference and exact band. Audit every
boundary and the eight following fine steps in order, retaining all nine
A values. At tick zero require A=reference. Require |A−reference| ≤
DEN*band and exact componentwise equality of total p to the parent at
each sample. Reject a failure. Return the final boundary with unchanged
reference and band, the parent boundary root and the nine integers.
Verify the exact types, receipt encoding and parent, then require exact
replay equality. Undo eight fine steps from the receipt child and verify
the reconstructed parent against the receipt.

Define H as BLAKE2b digest size 32, personalized by the law-28 domain
above. Strings below are ASCII without NUL, hashes inside hashes are raw
bytes, external representation is lowercase hexadecimal. Concatenate in
the displayed order. Fixed fields are little endian, unsigned unless
marked. I(v) is one sign byte (1 for negative, 0 otherwise), u64 byte
length of the magnitude then minimal little-endian magnitude (empty for 0).

    geometry = H(u64(ruleset), u64(28), u64(box), u64(tick), u64(n),
                 bytes(sp), all x then all p in site/axis order as signed i64)
    prepared = H("mixed", geometry, u64(seed), u16(temperature))
    frame = H("bond-order", prepared)
    state = H("state", frame, I(reference), I(band.numerator), I(band.denominator))
    receipt = H("receipt", parent_state, child_state,
                one byte 8 per site, I(A_0), ..., I(A_8))

## Worked checks

Use box=20Q, coordinates box//2 + N(v*Q,1000) per listed millångström
component, ordinary site ids, seed 7 and 2000 K unless specified.

1. CCCH at (0,0,0), (1310,20,0), (3100,70,0), (−1520,10,10)
   has potential −6529751411221069824 and only link (0,1). Kicks are
   (−743903374,42377603,16182236), (1096776249,52368119,0),
   (−2812572793,−78563486,0), (2459699918,−16182236,−16182236).
2. COOH at (0,0,0), (1176,0,0), (−805,1070,0), (−1520,465,90)
   has pair potential −10411897889824440320 and full potential
   −12156390475738364338. Full kicks are (−189752591,1546802873,−61615728),
   (274536789,−12536590,−20803046), (925999168,−2512638985,82196385),
   (−1010783366,978372702,222389). Links are (0,1),(0,2),(2,3).
3. CCHH on the x axis at 0,1200,−1060,2260 with zero y,z offsets,
   seed 29, 2500 K, zero coarse momenta and tick 0 gives these roots in
   order for the original frame, coarse-start boundary at band 1/10 eV
   and first receipt.

       9869b90058b7901b07eb40023811410b640cc2be51fa6267a912a99845cba26f
       70f352f965d52f27cf5db5a13ae2055c529f95bc353dbec4104c3cd57df865d5
       fbdd5cedad4e585669fbc267f93f7571395733f331f5a8c38e601a8d9e617de4

The census is a diagnostic. This specification makes no assertion that
the model gives correct reaction rates or arbitrarily accurate dynamics.
