# WB | LatticeEM v0.5 | Two species | Pre-registration 2026-12-25

Base 6b8edc21069a8dce43251e01bc271424b273ec96. Freeze this exact UTF-8
file with LF endings and final LF by SHA-256 before any v0.5 evolution.
The runner must verify it before launch. This is a local pre-registration.
All formulas outrank rounded display numbers. No frequency windows,
discarded samples, fitted input parameters or selection among runs.

## Predictions

Periodic square grid with v0.2 Yee fields, D=4, M=2^32, unit charges.
Use a fixed equilibrium plane N0. On each link N is its smaller endpoint.
G is head minus tail, div is outgoing minus incoming. Let e=neg-N0 and
i=pos-N0. Active links get the following integer kicks and requests.

    pe' = pe - E - K G e          re = even(N pe'/M)
    pi' = pi + E                  ri = even(N pi'/I)

I is the ion mass. I=0 is the fixed-ion sentinel with K=0 and pi=ri=0.
Inactive momenta and requests vanish. Use nearest-even for these two
requests and for curl E / 4 in Faraday only. Grant each species from
its own old donors in v0.2 order. Use those signed grants Fe, Fi in
both continuity equations and E'=E+C^T B'+Fe-Fi. No background guide,
return current, thermal ion pressure or Lorentz rotation.

For uniform N0=N, u=N/M and v=N/I (zero if fixed), neglect grant errors.
Gauss and the longitudinal kick give, for k=2 pi m/12,

    s = 4 sin^2(w/2),   L = 4 sin^2(k/2)
    -Delta_t^2 (e,i)^T = A (e,i)^T
    A = [[u(1+K L), -u], [-v, v]]
    T = u(1+K L)+v,   P = uv K L
    s_high = (T + sqrt(T^2-4P))/2,   s_low = P/s_high
    w = 2 asin(sqrt(s)/2).

Cold K=0 gives s_high=u+v, with the ion increment v and a zero mode.
K=1 gives an ion-acoustic branch with s_low/L tending to uv/(u+v)
as k tends to zero. The finite-k prediction retains electron inertia.
Do not substitute continuum w^2 or k^2 in the measurement gates.

## Longitudinal series

12 by 3, 1024 transitions per row, N=M/8. All rows in space identical.
Set a=4000000, b=6928203, V=(2a,b,a,0,-a,-b,-2a,-b,-a,0,a,b).
Let f[x]=V[(m x) mod 12], d[x]=f[x]-f[x-1]. This integer table
approximates 2a cos(k x) on links. Set all momenta, B and Ey to zero.

* C rows have m=2, K=0, e=d, i=0 and Ex=-f. C0 is fixed.
* A rows have I=16M, K=1, e=i=d and Ex=0. The neutral compression
  excites both roots. No theoretical eigenvector enters the launch.

| ID | I/M | m | low w | high w (rad/tick) |
|---|---:|---:|---:|---:|
| C0 | fixed | 2 | — | 0.355421201690224 |
| C16 | 16 | 2 | — | 0.366481962841491 |
| C64 | 64 | 2 | — | 0.358217008995336 |
| A1 | 16 | 1 | 0.039859794330287 | 0.408692496296201 |
| A2 | 16 | 2 | 0.062019855845215 | 0.509442840278640 |
| A3 | 16 | 3 | 0.071931533978937 | 0.624629730657207 |
| A4 | 16 | 4 | 0.076414320769236 | 0.724226846282890 |

At j=0 take x_t=sum_x d[x]*(e-i) for C, or the pair
(sum_x d[x]*e, sum_x d[x]*i) for A. Use all 1025 samples. Fit
y_t=2x_t-x_(t-1)-x_(t+1) to Bfit x_t for t=1..1023 by ordinary
least squares, no intercept. For C use the scalar slope. For A use
both sorted eigenvalues of the unconstrained real 2 by 2 fit. Use
integer sums for the normal equations. No model parameters enter the
fit. Require positive Gram determinant and, for A, det(Gram) divided
by the product of its diagonal entries > 1e-4. Require real distinct
A roots, every fitted s strictly between 0 and 4 and finite results.
Use the same s-to-w conversion as above.

Require every absolute frequency error <= 2e-6 radians/tick and
sqrt(sum ||y-Bfit x||^2 / sum ||y||^2) <= 2e-4 in each series.
For each mobile C, require |(s_fit - s_C0_fit) - v| <= 2e-6.
Require every entry of Bfit for A within 2e-6 absolute of A. This
also tests the force signs. Require ion count changes in every mobile
series. In C0 compare all seven legacy planes and ticks with undriven
v0.2 every step. Require zero Gauss residual, identical spatial rows,
zero B, Ey and transverse momenta, no capped requests and maximum
absolute shadow drift divided by initial shadow <= 2e-4 per series.

## Three controls

* Z uses A2 genesis with K=0. All planes must remain exactly stationary
  for 64 ticks. A neutral compression alone has no cold restoring force.
* D is 5 by 4, K=1, I=16M, 24 ticks. With r=x+5y, set
  N0=(2+r%3)*2^26, pos=N0, Ex=(r%5-2)*100003, Ey=(r%7-3)*131071,
  B=(r%9-4)*17011, pe=((r%4-2)*700001,(r%6-3)*900001),
  pi=((r%8-4)*1300003,(r%5-2)*1100009), neg=pos-div E.
  Require Gauss zero, evolving B and both token planes, no caps.
* L is 3 by 3, K=0, I=16M, N0=M. All counts and fields zero except
  five ions and three electrons at the center. On its four incident
  links set outward pe=2 and pi=32, negating incoming orientations.
  All other momenta zero. In one tick require outward grants (2,1,0,0)
  and (2,2,1,0) respectively, with 3 electron and 2 ion requests
  capped. Preserve the nonzero residual grid. No raw drift ceiling
  applies to the controls.

## Exact gates and decision

Every block must preserve each token total, nonnegativity, the entire
Gauss grid, masses, K and N0. Verify every local transition, replay all
states and roots from genesis. Check each axis of sum N(pe+pi) against
the pressure impulse -K sum N G e, or -sum N E for fixed ions.
Use unbounded integer arithmetic. With Q=lcm(M,I) (M if fixed),
a_e=E+K G e and dots denoting sums, require exactly

    H/Q = 4 B.B + E.E + K e.e - B.(C E)
          + sum N [pe(pe-a_e)/M + pi(pi+E)/I]
    H'-H = Q (B'+B).(C E+4(B'-B))
           + (a_e'+a_e).(Q Fe-(Q/M) N pe')
           - (E'+E).(Q Fi-(Q/I) N pi').

Omit ion terms when fixed. Report the raw drift separately. The
registered outcome is PASS only if all ten cases and gates pass, the
unmodified lattice EM and WB tests pass, and at least five different
executable source mutants fail behavioral tests that pass on the
original. Include a wrong ion sign, wrong ion mass and pressure
omission. Import errors, timeouts and source-hash checks do not count.
Record failures without changing this file. No hardware jobs.
