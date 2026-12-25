# VA | Magnetized plasma | 2026-12-25 | Pre-run registration

Base e9f3389335d52cd0e3cafaf5909933750868ab3e. Local registration, no
external timestamp authority. Freeze the UTF-8/LF bytes including the last
LF with SHA-256 before any v0.4 evolution. The formulas below are the
targets. The decimals are for review. No fitting of input parameters,
frequency search windows, discarded transients or selection of a best run.

## Discrete law and predictions

Use v0.2 units M = 2^32, D = 4. Guide B0 and dynamic B are in stored
Faraday units, so a physical magnetic field in electric kick units per
cell/tick is D times the stored field. B' = B - round_even(C E / D).
Pair the two links leaving a node. Write Q = B + B' and

    L = 8 B0 + 2 Q + Q_left + Q_down
    t = D L / (16 M)                      [uniform t = 2 (B0+B)/M]
    h = min(Nx,Ny)                        [v0.2 link densities]
    Nx (x' - x + Ex) = -t h (y' + y)
    Ny (y' - y + Ey) =  t h (x' + x).

Here x,y denote physical momentum components. Inactive components stay
zero. Solve exactly by an integer Cayley transform with common positive
scale and primitive numerators. No momentum rounding. Positive B bends
positive x momentum toward positive y for electrons. The signed grant F
is from v0.2 nearest-even requests N p'/M, with the old donor budget.
E' = E + C^T B' + F + S. A fixed circuit mode can supply a local return
S = -F on selected axes, only with equal incident returns along each such
axis. This is an external short, with zero divergence and no token moves.

C. Uniform E held zero by both returns, neutral uniform N, constant B.
With z = x+i y, (1-i t) z' = (1+i t) z. The signed rotation is
theta = 2 atan(t) radians/tick exactly, including in the integer
representation. This is the cyclotron test.

U. Uniform electrostatic oscillation perpendicular to B with only the
y return, Ey = 0, Ex self-consistent. A free uniform Maxwell box would
allow a second restoring field and would test a different prediction.
Write u = N/M. Ignoring just the flux defect, Ex' = Ex + u x'.
Put c = (1-t^2)/(1+t^2), s = 2t/(1+t^2). The first two rows of the
map on (x,y,Ex) are (c,-s,-(1+c)/2) and (s,c,-s/2). Row three is u
times row one plus (0,0,1). The determinant is 1 and (0,1,-2t)
is fixed. Thus the oscillatory pair has

    cos(w_U) = c - u(1+c)/4 = (1-t^2-u/2)/(1+t^2)
    4 sin^2(w_U/2) = (u+4t^2)/(1+t^2).

At small u and t, w_U^2 approaches w_p^2+w_c^2 with w_p^2=u and
w_c=2t. The frequency is even in B and cannot test handedness alone.

F. Free uniform Maxwell control with no return. e = Ex+i Ey satisfies
e'=e+u z' in the ideal map, z'=r z-e/(1-i t), r=(1+i t)/(1-i t).
Trace is (2-u)/(1-i t), determinant r. The two signed phases are
atan(t) +/- acos((1-u/2)/sqrt(1+t^2)). U and F predict the homogeneous
discrete operator exactly. The rounded observations must meet the
preassigned gates below. No assertion about arbitrary signal sizes.

W. For every pair multiply the two momentum equations by x'+x and
y'+y and add. The magnetic terms cancel identically, for any local B.
Thus sum N[(p')^2-p^2+E(p'+p)] = 0 locally, equivalently the weighted
squared norm of p+E/2 after subtracting E from that expression on the
input side is unchanged: ||p'+E/2||_N^2 = ||p-E/2||_N^2. Test exactly
by clearing scales. No energy variable is stored. Single-state shadow

    H = M [D B.B + E.E - B.(C E)] + sum N(p^2 - E p)
    b = C E + D(B'-B),   d = M F - N p'
    H'-H = M (B'+B).b + (E+E').d + M (E+E').S.

The guide is external and excluded. Expand the two H terms, use the
momentum identity, and collect E'-E-C^T B'=F+S to obtain the balance.
All comparisons are exact rational equalities (integer cross-products).
Flux rounding, limiting, Faraday rounding and the return are distinct
from work by B. Record raw H drift independently of the balance.

## Uniform series and measurement

4 by 3 periodic box, 256 transitions each. Every node starts with
pos=neg=u M, x=A=2^26, y=Ex=Ey=B=0, scale 1. Exceptions: C4 has
uniform dynamic B=M/4 and B0=0. U7 uses A=40*2^20. B0=t M/2 except
C4. Use all 257 samples of the link pair at (0,0). The table gives
radians/tick, in increasing signed order when there are two roots.

| row | t | u | predicted |
|---|---:|---:|---:|
| C1 | 1/8 | 1/4 | 0.248709989093523 |
| C2 | 1/4 | 1/4 | 0.489957326253728 |
| C3 | -1/4 | 1/4 | -0.489957326253728 |
| C4 | 1/2 | 1/4 | 0.927295218001612 |
| C5 | 1 | 1/4 | 1.570796326794897 |
| U1 | 0 | 1/4 | 0.505360510284157 |
| U2 | 1/8 | 1/16 | 0.352647677631504 |
| U3 | 1/4 | 1/4 | 0.700211555534291 |
| U4 | -1/4 | 1/4 | 0.700211555534291 |
| U5 | 1/4 | 1/2 | 0.867075818711673 |
| U6 | 1/2 | 1 | 1.369438406004566 |
| U7 | 1/2 | 1/4 | 1.047197551196598 |
| F1 | 1/4 | 1/4 | -0.311964900939799, 0.801922227193527 |
| F2 | -1/2 | 1/2 | -1.299129482979034, 0.371834264977422 |

* C: atan2 of the summed oriented cross products and summed dot products
  of adjacent momenta. Absolute signed error <= 2e-13. Exact initial
  kinetic energy at every step, both E components zero. C5 must have
  the same planes after four ticks.
* U: difference Ex once to remove a possible constant. For d=diff(Ex),
  take acos(sum d[j](d[j-1]+d[j+1]) / (2 sum d[j]^2)) over all interior
  j. No clipping the argument. Ey stays zero. Error <= 5e-7. U7 must
  return all planes after six ticks with exact H throughout. In units
  A/10 the first six x values after launch are 6,-4,-10,-6,4,10.
* F: fit e[j+2]=a e[j+1]+b e[j] by unconstrained complex least squares,
  all triples, no intercept. Take phases of both roots of X^2-a X-b,
  sort, require both absolute errors and both modulus errors <= 5e-7.
  Reject singular fits, nonfinite results and any missing rows.
* Every uniform row: no capped request, no circuit work, spatially
  constant planes, unchanged densities and B. Maximum |H-H0|/H0 <=
  5e-5, with the stricter exact requirements above. Measure maximum
  scale bit length. Floating point is confined to off-chain diagnostics.

## Nonuniform checks and overall decision

D1 is a 5 by 4, 12-tick free run with B0=0. At k=i+5j use the following
data at scale 1. Set neg=pos-div E after all links are initialized.

    pos = (2 + k%3) * 2^28
    ex = (k%5 - 2) * 100003
    ey = (k%7 - 3) * 131071
    bz = (k%9 - 4) * 2^23
    px = (k%4 - 2) * 700001
    py = (k%6 - 3) * 900001

Require nonzero Faraday change and magnetic deflection, zero Gauss
residual everywhere, no capped request, and the exact W tests. D2 is a
one-tick 3 by 3 free box with pos=M throughout, neg=5 only at (1,1),
B0=B=E=0. Set four incident outward momenta to 2 (negate on incoming
links), all others zero at scale 1. Grants must be 2,2,1,0 in +x,+y,-x,-y
order, with unchanged nonzero Gauss residual grid. No drift ceiling for D.

Every block in all rows must preserve both token totals, nonnegativity,
fixed ions and the entire Gauss grid. Verify the signed component equations,
magnetic no-work identity, grant/field/arrival law and exact shadow
balance each block. Replay states and roots from genesis. Fail overall
if any gate fails. Require the sign-flip and omitted-rotation mutants
to fail a signed positive-B test and require all lattice EM tests to pass
unmutated, including old root fixtures. Report actual outputs, all failures
and the registration digest. No hardware or external job.
