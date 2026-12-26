# CONTRACT_LatticeEM v0.4 | Magnetized cold fluid | Draft 2026-12-25

A positive out-of-plane magnetic field turns an electron moving along
+x toward +y. A magnetic force can change the direction of that motion
without changing its kinetic energy. This draft makes that statement an
exact local arithmetic check, even when the field changes during a tick.

Use `src/simtheory/contracts/lattice_em_magnetized.py` and
`tests/test_lattice_em_magnetized.py`. The registration and measurements
are in `runs/2026-12-25_magnetized_plasma_REGISTRATION.md` and
`runs/2026-12-25_magnetized_plasma.md`. This is a new scalar box law,
identifier `0x454D0004`. The five- and seven-plane laws, roots and
NumPy interfaces in `lattice_em.py` retain their previous meanings.

## 1. State and commitment

Use `MagnetizedState.vacuum(W, H, bz0=0, circuit=FREE)`. Each dimension
is at least 3 and below 2^63. Coordinates wrap. Index [j][i] means column
i, row j. Set M = 2^32, D = 4, unit electron charge magnitude and one tick
per step. The immutable signed guide bz0 is uniform. The circuit, also
immutable, selects one of the external conditions in section 3.

| Plane | Site and time | Representation |
|---|---|---|
| ex, ey | outgoing +x, +y links at n | signed int64 electric kick units |
| bz | plaquette above and right of the site at n-1/2 | signed int64 dynamic field |
| pos, neg | node at n | fixed ions, mobile electrons, nonnegative int64 |
| px, py | corresponding outgoing links at n-1/2 | signed integer momentum numerators |
| scale | common to the pair at n-1/2 | positive integer denominator |

Use plain Python lists of list rows with exact Python integers. Each plane
has H rows of width W. The tick is uint64. Require pos <= M. On each link
N is the lesser endpoint ion count. N=0 closes that link and requires zero
momentum there. At a node (X,Y,q) = (px,py,scale) represents p=(X/q,Y/q).
Require gcd(X,Y,q)=1. Each of these three integers may have at most 65,536
magnitude bits. Zero momentum has scale one. No floating-point, fraction
object, energy balance or fitted parameter enters a committed state.

Use mathematical integers during updates. Validate the predecessor and
the entire candidate. Reject overflow, noncanonical scale, malformed input
and open returns atomically. Never reduce precision to make a step fit.
This format spends space to keep exact rotations. Denominators can grow
multiplicatively. A long run may reach the cap even at bounded energy. As a
quantitative horizon: the nonuniform case D1 grew to 812 bits in 12 ticks
(about 68 bits per tick), so a comparable nonuniform run reaches the
65,536-bit cap in roughly 1,000 ticks. Uniform runs grow far more slowly
(1,542 bits in 256 ticks for C1/U2).

Hash with BLAKE2b-256, personalization `st-em-root`. Encode the header
as little-endian `<4QqQ` in order ruleset, W, H, tick, bz0, circuit.
Append entire planes in table order, j outermost, i fastest. Each entry
of the first five planes is a signed little-endian 64-bit integer. For
each entry of the last three append a one-byte negative flag (1 iff
negative), a uint32 little-endian byte length and the unsigned magnitude
in the shortest little-endian form. Zero has flag and length zero and
no magnitude bytes. These lengths and the primitive triple avoid aliases.
Replay begins with trusted genesis, including both guide and circuit.

## 2. Local field and rotation

Let R,U,L,A denote right, up, left and down adjacent sites. Define

    C E   = ey_R - ey - ex_U + ex
    C^T B = (B - B_A, B_L - B)
    div F = Fx - Fx_L + Fy - Fy_A.

Round to nearest integer, half ties to even for either sign. Start from
the old state. Update the dynamic plaquette field first.

    B' = B - round_even(C E / D)
    Q  = B + B'
    b8 = 8 bz0 + 2 Q + Q_L + Q_A
    t  = D b8 / (16 M).

For each link average the two adjacent plaquettes at both half ticks.
Average those two link samples at their common tail and add the guide.
The result is b8/8. The factor D converts stored B to force units since
Faraday updates D B by minus the electric curl before rounding. In a
uniform field the signed cyclotron parameter per tick is 2t = D(bz0+B)/M.

Use h = min(Nx,Ny) for the paired density and let x,y denote physical
momentum components. The centered equations are

    Nx (x' - x + Ex) = -t h (y' + y)
    Ny (y' - y + Ey) =  t h (x' + x).

For a negative charge the force is -E plus (-vy B, vx B) in these units.
The common h gives opposite weighted cross terms even at uneven density.
It restricts the magnetic coupling to the part of the flow present on
both links. This interface rule and the common-tail pairing are modeling
choices. At a closed link set its momentum to zero. The other component
receives its electric kick alone. If t=0 use p'=p-E on active links.

The following integer solve specifies the remaining case exactly.

    m = 16 M                 g = D b8 h
    P = m^2 Nx Ny            T = P + g^2
    u = 2X - q Ex            v = 2Y - q Ey
    X* = P u - m g Ny v - T X
    Y* = P v + m g Nx u - T Y
    q* = q T

Divide all three starred entries by their positive common gcd. This is
twice the solved midpoint minus the incoming momentum. At equal density
it is the Boris half electric kick, Cayley rotation, half electric kick
(J. P. Boris, 1970; see Birdsall & Langdon, Plasma Physics via Computer
Simulation, 1991).
Swapping p and p' and negating both E and b8 gives exactly the inverse
for the same densities. The canonical triple is recovered. This assertion
concerns the local push. A capped grant can discard donor information
and this contract supplies no inverse for the whole box.

## 3. Crossings, circuits and locality

On each oriented link request round_even(N X' / (M q')) electrons, using
Y' on y links. A negative request spends from the head. At each old donor
take the positive parts of (rx, ry, -rx_L, -ry_A) in that order. Grant
at most the remaining old neg on each request. Credit arrivals only after
allocation. Let F be the signed grants with the original link orientation.
Each link has at most one requesting donor. Conventional current is -F.

| Circuit | Value | External increment S in Ampere | Purpose |
|---|---:|---|---|
| FREE | 0 | (0,0) | Both field components respond |
| RETURN_Y | 2 | (0,-Fy) | Short the transverse current |
| RETURN_XY | 3 | (-Fx,-Fy) | Isolate the uniform gyration |

For each returned axis require the grant on the outgoing link to equal
the grant on the incoming link at every node. Reject a violation. These
external currents circulate along periodic lines and carry no simulated
tokens. They cancel the selected current locally. They do not reset E or
override a curl. Only in the uniform zero-initial-field experiments does
a short hold its component at zero throughout.

    E'   = E + C^T B' + F + S
    neg' = neg - div F
    pos' = pos
    n'   = n + 1.

Every stage reads the owner and immediate neighbours. A safe whole-tick
dependency radius is four Manhattan links. Faraday and the paired
magnetic sample use up to two, an adjacent request at a donor adds one,
and a grant at a receiver adds one. A test changes ex at (-2,2) and
changes the arrival at (0,0) by changing which direction spends a scarce
electron. An electron itself crosses at most one link. Neither global
checks nor measurement results feed back into a valid transition.

## 4. Block acceptance and energy

Use `t = s.step()` to propose a successor and `audit_block(s,t)` before
acceptance. Check fixed header data and ions, clock increment, both token
totals, all counts and the complete residual grid div E - (pos-neg). The
periodic divergence sums to zero. Also div C^T = 0 and div S = 0, so
div E and charge change by precisely the same div F, including at a
limited donor. An initial error in Gauss is preserved. Check Faraday,
both signed momentum equations, grants, arrivals and Ampere locally.
Compare canonical roots on replay. Matching totals alone cannot identify
the direction of rotation.

Multiply each momentum equation by the sum of old and new components.
The two magnetic products cancel at that pair even for varying B. Thus

    sum_pair N [(p')^2 - p^2 + E(p'+p)] = 0
    ||p' + E/2||_N^2 = ||p - E/2||_N^2.

The verifier multiplies through by (q q')^2. This is an exact integer
zero-work test. For E=0 it preserves kinetic energy exactly. The field
can still exchange energy with the fluid electrically.

Derive a shadow H from one state in units of 2M times physical energy.
Dots sum over matching links or plaquettes. Exclude the imposed guide.

    H = M [D B.B + E.E - B.(C E)] + sum_links N (p^2 - E p)
    b = C E + D (B'-B)
    d = M F - N p'
    H' - H = M (B'+B).b + (E+E').d + M (E+E').S.

To derive the last line, expand the squares. Substituting Ampere in
(E'+E).(E'-E) cancels the outgoing curl cross term and leaves
(B'+B).(C E). The pair identity reduces the kinetic difference including
the -E p terms to -sum N (E+E') p'. Collect terms as shown. This checks
even the first tick with exact rational arithmetic. No integrated residual
is part of the state. The three contributions are Faraday rounding,
grant error and circuit work. With no limiting, |b| <= D/2 and
|d| <= M/2 componentwise. Limiting can exceed the latter bound.

Completing squares in H/M gives D||B-C E/(2D)||^2 plus
sum (N/M)(p-E/2)^2 plus ||E||^2 - ||C E||^2/(4D) -
sum (N/M) E^2/4. Since ||C||^2 <= 8, D=4 and N<=M, the last three
terms together are at least ||E||^2/4. This controls the ideal energy.
An exact balance with nonzero defects still allows raw H to drift.

## 5. Uniform predictions

Take equal nonzero link densities, pos=neg=N, u=N/M, and uniform fields.
With z=x+i y and e=Ex+i Ey the centered push becomes

    (1-i t) z' = (1+i t) z - e.

With both returns and e=0 the signed angle is exactly 2 atan(t). With
only the y return and Ey=0, set Ex'=Ex+u x' in the ideal grant law.
Write c=(1-t^2)/(1+t^2), s=2t/(1+t^2). The three rows on (x,y,Ex) are
(c,-s,-(1+c)/2), (s,c,-s/2) and u times row one plus (0,0,1).
The determinant is one, (0,1,-2t) is fixed, and the trace gives

    cos(w_U) = (1-t^2-u/2)/(1+t^2)
    4 sin^2(w_U/2) = (u+4t^2)/(1+t^2).

This is the electrostatic upper-hybrid sector. In the small-step limit
w_U^2 approaches u+(2t)^2. At zero field it recovers v0.2. In a free
uniform box e'=e+u z'. Its two-dimensional complex map has determinant
(1+i t)/(1-i t) and trace (2-u)/(1-i t). The signed phases are

    atan(t) +/- acos((1-u/2)/sqrt(1+t^2)).

These last two predictions concern the homogeneous difference equations.
The actual grants include quantization. The registered runs fix finite
amplitudes, require no caps and compare the corresponding measured modes.

## 6. Worked examples and limits

* On a 4 by 3 free neutral box with N=M/4, bz0=M/4, zero fields and
  p=(20,0) everywhere, t=1/2. The first p'=(12,16), F=(3,4), E'=(3,4).
  Reversing or dropping the magnetic term preserves the original norm
  and fails the signed test.
* In the same box with RETURN_Y and p=(40,0), the next six (x,y,Ex)
  are (24,32,6), (-16,36,2), (-40,8,-8), (-24,-24,-14), (16,-28,-10)
  and (40,0,0). All scales are one. H=4800 M throughout. Tick 0 and 6
  roots are respectively
  `546d7225e2608c38ca318c35536c099794ae34c86573d676b14b36c7e6243b52`
  and `dfc407d72e5b26c730c8bf08912c0a489d7c2e8990987e6943ca23873a0a1e87`.

Ions and the guide apparatus can absorb momentum. The model omits ion
recoil, pressure, advection and density corrections to the flux. It
retains the dynamic magnetic force selectively. Pairing staggered links
at a common tail can introduce directional error at finite wavelength.
The tests establish discrete identities and specified mode frequencies.
They give no general nonlinear plasma or isotropy validation.
