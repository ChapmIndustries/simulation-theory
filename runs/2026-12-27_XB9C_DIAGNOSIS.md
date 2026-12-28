# XB-9c diagnosis | The missing work is an overlap at the two boundaries

**XB-9c remains FAIL.** A small physical current in the annulus did not
imply a small projected current. The longitudinal subtraction by itself
used 1.13655 of the allowed mean tick energies. The harmonic subtraction
and the physical-current term brought the total to 1.150635. Almost all
of the net work recurs at the orbital beat. Changing the endpoints by
one tick cannot explain it.

All new decomposition and sensitivity numbers on this page are **diagnostic**.
The historical registration, decision, radii, source and window stand.
Here q means the mobile load. Phase order stays at 16.

## Reproduce the failed inequality

On the same 384 torus, let A be the faces inside R=30 and outside R=22.
All sums below use transitions 102 through 180 inclusive, with states
101 and 180 as endpoints. Use the new half-step magnetic field b_s,
the average of the old and new transverse E on each edge, and half
the magnetic sum of the adjacent faces. Signs on E,N,W,S are +,-,-,+.
A 2R by 2R square contributes 8R edges, with no clipping or averaging
of the sum. Write G(X)=I22(X)-I30(X) for the flux gap with electric
midpoint X and this common b_s.

At q=4, I22=2.8019901863651 and I30=2.8410427403583.
The cap is I22/79=0.035468230207153. With W_T=-0.040810991124742,
the absolute excess is 0.005342760917589 and the percentage excess is
100 (|W_T|/cap - 1) = 15.0635114478%. This is a percentage of the work
allowance. The outer flux is only 1.39374% higher than the inner flux.
All quadratic terms scale by (q/4)^2, so the three correlated loads give
the same percentage.

| q | I22/79 | W_T | Magnitude over cap |
|---:|---:|---:|---:|
| 2 | 0.008867057552 | -0.010202747781 | 0.001335690229 |
| 3 | 0.019950879492 | -0.022956182508 | 0.003005303016 |
| 4 | 0.035468230207 | -0.040810991125 | 0.005342760918 |

## Where the term lives

Let alpha_e be half the number of annulus faces incident on edge e.
Write <u,v>_A for the sum of alpha_e u_e v_e and include time when
using midpoint work. Solve independently for T by curl and L by
divergence on the full periodic mesh. Keep the constant mode separate.
For M_T=(E_T(s-1)+E_T(s))/2 and J_T=J-J_L-J_0 the signed terms are

| q=4 term | Sum |
|---|---:|
| <M_T,J>_A | -0.000000319985 |
| -<M_T,J_L>_A | -0.040311504109 |
| -<M_T,J_0>_A | -0.000499167031 |
| W_T | -0.040810991125 |

Even the sum of absolute physical edge products is only 0.000010046.
With J_L=grad phi and div M_T=0, summation by parts gives

    -<M_T,J_L>_A = sum_(s,v) phi_s(v) div(alpha M_T)(v).

The right hand side is supported where the mask weights change. Directly
summing only those vertices gives +0.011659209988 at the outer cut
minus +0.051970714096 at the inner cut. Their difference accounts for
98.78% of the signed work. The global orthogonality of a gradient and
a divergence-free field does not survive weighting by the annulus.
Negative W_T means a source for the transverse balance. This is no
evidence of a large physical current doing local mechanical work.

## Independent accounting through the removed flux

At a slice put P=E_L+E_0, U_P=<P,P>_A/2 and X=<E_T,P>_A.
The curl of P vanishes. Thus H_full=H_T+U_P+X on A. Subtract the two
discrete balances with M=(E(s-1)+E(s))/2 to get

    W_T = <M,J>_A + Delta(U_P+X) - G(M-M_T).

| Electric midpoint | I22 | I30 | G |
|---|---:|---:|---:|
| M_T | 2.801990186365 | 2.841042740358 | -0.039052553993 |
| M-M_T | 0.052865669639 | 0.012068792110 | +0.040796877529 |
| M | 2.854855856004 | 2.853111532468 | +0.001744323536 |

Full work is -0.000000293463. Delta U_P is +0.000015521148 and Delta X
is -0.000029341281. Together these give -0.000014113595, leaving
-0.040796877529 from the removed flux. This reconstructs the same W_T.
The two decompositions are alternative accounts of the same energy.
Adding them would double count it. The unprojected readings cannot
replace the registered transverse readings.

## Storage, staggering and endpoints

| q=4 energy on A | State 101 | State 180 | Change |
|---|---:|---:|---:|
| Electric T, weighted half norm | 0.344664691 | 0.345736476 | +0.001071786 |
| Magnetic, 2 sum b^2 | 0.342462490 | 0.343310564 | +0.000848074 |
| Stagger correction, -sum b C E_T / 2 | -0.017119185 | -0.017280607 | -0.000161423 |
| H_T | 0.670007996 | 0.671766433 | +0.001758437 |

D is +0.049578 mean tick energies. Its sign offsets part of the work
in G(M_T)=D+W_T. The entire observed storage range is 0.002843142,
smaller than even the work overrun. Time averaging by trapezoids gives
(mean magnetic minus mean electric T)/mean H_T = -0.00361250.
A single free plane wave has equal cycle-mean electric and magnetic
terms in these units. This imbalance is only a diagnostic of possible
reactive storage. Finite windows, interference, dispersion and inductive
fields overlap. Helmholtz separation alone gives no unique bound versus
radiative energy on this finite ring.

The stagger term is required. Using b_s-b_(s-1)=-C E_(s-1)/4,
the magnetic and stagger differences combine to -b_s C M_T.
Distributing the edge electric difference over its two faces then
gives the stated shared-b flux and midpoint current work, with opposite
internal contributions cancelling exactly. The integrated residual
G(M_T)-D-W_T is 1.69e-15. Substituting endpoint E_T for the midpoint
leaves +0.008937751363. Substituting old b leaves +0.019651682325.
Both deliberately inconsistent substitutions break the balance.
There is no sign or time-index correction to apply to XB-9c.

Four disjoint pieces contribute -0.0103782254 (102..121),
-0.0098144235 (122..140), -0.0103151086 (141..160) and
-0.0103032336 (161..180). For sensitivity, recomputing the mean tick
energy for each trimmed interval gives work ratios of 1.13532 without
the first tick, 1.13607 without the last and 1.12075 without both.
No trimmed window was used to score the result.

To isolate the small mismatch between 79 ticks and four periods, fit
each sqrt(alpha)-weighted edge series independently with columns
Z=(1,cos(2 pi t/P),sin(2 pi t/P)) and fixed XB-7 P=19.7378021.
For coefficients A,B and residuals u,v, the dot product is the sum
of the diagonal ideal-cycle term with D0=diag(79,79/2,79/2), the
finite-phase term A^T (Z^T Z-D0) B and u^T v, summed over edges.
The two mixed residual terms vanish by least-squares orthogonality.

| Product | DC | Beat | Finite phase | Residual |
|---|---:|---:|---:|---:|
| M_T with J_T | -6.718e-9 | -0.040810698382 | -2.951e-7 | +9.094e-9 |
| M_T with -J_L | -4.615e-9 | -0.040311284281 | -2.229e-7 | +7.729e-9 |

This isolates a persistent in-phase overlap at the driving frequency.
The fit describes this window only. It cannot exclude a transient that
projects onto the fitted beat. The physical implication for a follow-up
is specific. To eliminate projected drive work while retaining static
charge, stop J globally and measure the subsequent finite pulse.
The new XB-9d protocol addresses that question separately.

## Replay and checks

On base 0d8b73636689591cdb4a0afcdff2a8f570508d6d I ran the unmodified
XB-9c runner to t=180. Its 3,123 stdout bytes matched the archived
SHA-256 a9393518563f0a5fdb759fce1e55aa5c00c0cd8c74518d4888cc3df889d7b1f0.
Stderr was empty. The native ledger digest was
6699bbfed48a29fdefc4981ed41e5f7f2b2847b8c194594316f332ea5fdde703.
All three original rows failed work alone. The independent q=4
diagnostic uses the same launch, complex departing ports, a full
physical Yee evolution and two independent periodic inversions.
That diagnostic finished before XB-9d was frozen. The slower exact
replay ran independently and finished afterward.

All 152 selected radiation, ledger, Landau and helper tests passed,
including 12 IB checks and 21 IB mutations. Ruff passed all five
new Python files. For a local check, set PYTHONPATH=src, use a single
CPU with one numerical thread and run from the repository root.

    python -m experiments.walk_radiate9c --sequential
    python -m experiments.walk_radiate9c_diagnosis
    PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 GD_TEST_GMP=1 python -m pytest -q -rs tests/test_walk_radiate9*.py tests/test_radiate_ledger*.py tests/test_walk_landau7.py tests/test_landau7_helpers.py

The IB handoff includes shell invocations and byte counts for both
streams. See the [XB-9d record](2026-12-27_walk_radiate9d.md) for
the invalid follow-up and the post-stop boundary calculation.
