# XA-1 | Reversal on the integer lattice | 2026-12-25

Local pre-registration for CoupledBlock v0.3, written before execution.
Base dfe5e537db9f6ac7384b47ecdf3ab6af032477c1. Its parent 1eab575
has the same code. Run from the root with
`PYTHONPATH=src python experiments/closed_system.py`. Use the exact
file bytes (UTF-8, LF including final LF). Record their SHA-256 before
running. The runner must reject a changed registration. Report the first
attempt and any corrections. No calibration run, timing threshold, seeds,
hardware, floating point, omitted cases or fitted parameters.

## R1. A reversing member of a neutral pair launches a transverse field

Use a 33 by 33 periodic LatticeEM plasma box in vacuum, all grids and
links zero. Put two unit real east channels together at (13,16), one of
phase charge +1, the other −1, with source charges +K and −K, K=4^12.
Set X=Y=16, τ=3. No mixing, temporal phase zero. Run ticks 0 through 16
inclusive. Cases in order are s=+1, −1, 0. Only species s has a fixed
E/W swap (2,1,0,3) at (X,Y). For s=0 both stream freely. All other
routes are identity. The packet at the defect at τ exits west on block
τ→τ+1. No packet or signal wraps. No static compensator.

* Require the specified straight trajectories at unit weight, with the
  turned one at X−(t−τ) after τ. Both must always stay on y=Y.
  Through τ, and for the entire control, require every E and B, both
  momenta of the plasma and every signed account zero. The control keeps
  both sources on. The two oriented crossings cancel edge by edge.
* For each turn, at τ+1 require Ex=sK on just (X−1,Y) and (X,Y), all
  other fields zero, each walker work account −MK², plasma correction
  zero and support impulse (4K,0) in doubled units, M=2^32. The
  combined current is −sK on both positive edges. The field shadow
  increases by 2MK² and the westbound packet loses 4K of doubled x
  momentum. These signs are predictions, independent of the code.
* Probe both columns x=X−1,X. For d=0..11 the north and south face rows
  are Y+d and Y−1−d, a transverse distance r=d+1/2 from the source row.
  Require all earlier Bz samples zero and first nonzero at t=τ+2+d,
  north −sK/4^(d+1), south +sK/4^(d+1). The unsigned sequence is
  4194304,1048576,262144,65536,16384,4096,1024,256,64,16,4,1.
  Require odd reflection across y=Y and opposite fields under s→−s at
  all ticks. At each first hit require outward shadow energy flux through
  the entire horizontal cut just north of that face row equal to
  2M(K/4^(d+1))². Sum −M B_new(x,Y+d) times
  (Ex_old+Ex_new)(x,Y+d+1) over x. It must vanish earlier. There is no
  matter crossing this cut.

## Distinguish the wave speed from first support

Let n=t−τ−1, b_n=Bz at tick t, indexed by stored slice. With Δ the
five-point Laplacian and C the edge curl, elimination of E gives

    b_{n+1} = (2I+Δ/4)b_n − b_{n−1} + C J_{τ+n}/4
    b_{−1}=b_0=0.

J has just two x entries −sK, at columns X−1−n and X+n on row Y.
The first signal has one shortest vertical path from each initial face,
multiplying by 1/4 per row. Later currents cannot get there as early.
The one-row-per-tick boundary of nonzero support is different from
the wave speed c=1/2. Treating 2r as the first nonzero delay would
give a false prediction for d>0. Test both timings without censoring
small signals.

1. Require every magnetic grid to equal the above independently evolved
   recurrence with exact division. Also test actual fixed-probe values
   at the c=1/2 crossing n=2r=2d+1 for d=0..5 with this closed formula.
   Sum P_(n−1−m)(D) C J_(τ+m)/4 over m=0..n−1 where D=I+A/4,
   A sums four neighbours, and
   P_l(D)=Σ_(j=0..floor(l/2)) (−1)^j binom(l−j,j) D^(l−2j).
   In D^h use binom(h,a)/4^a times the count of length-a paths for
   each a=0..h. That count for displacement (u,v) is
   binom(a,(a+u+v)/2) binom(a,(a+u−v)/2), zero for invalid indices.
   This follows by stepping independently in x+y and x−y. All divisions
   are exact after multiplying by K.
2. Test a collective radius independently of the fixed probes.
   Define u_n(y)=Σ_x (b_n−b_(n−1))(x,y), z=2(y−Y)+1 and
   D_j(n)=Σ_y z^j u_n(y). For every n=1..12 require

       D_1(n)=−sKn,    D_3(n)=−sKn³.

   The projected source is constant from reversal, so differencing
   gives 4δ²u=Δ_y u with u_0=0, u_1=−sK(δ_Y−δ_(Y−1))/2.
   Since Δ_y z=0 and Δ_y z³=24z, summation by parts gives the stated
   moments. There is empty margin at the chart boundary. Thus the
   squared signed-moment radius D_3/(4D_1)=n²/4 reaches r² at tick
   τ+1+2r. Check by integer equality. This diagnostic is neither a
   peak fit nor a claim of compact support inside the half-speed cone.
   In the control both moments vanish and no ratio is defined.

## E1. Exchange including a limited plasma grant

One additional block on a 4 by 3 torus, both east packets at (0,0),
K=4, no defect. Zero links, B and Ey. Uniform pos=neg=1, Ex=4,
px=2M+4, py=M/2. The kicked requests round to 2 and 0. Only one
electron per donor can move. Require uniform Ex′=5, Ey′=B′=0,
px′=2M, py′=M/2 and both stocks unchanged. Require the five accounts
in order (+36M,−36M,108M,96,0). In particular, current cancellation
does not excuse dropping the individual work entries. No further tick
is requested in this sector.

## All-or-nothing gates

On every block audit both local continuities, both norms and clocks,
joint Gauss, link curl, fixed ions and token totals, pointwise shadow
energy exchange including spatial flux, and total energy and both
momentum components including the signed support account. Zero tolerance.
Use E′=E+CᵀB′+F−ΣJ_s for granted electron flux F and N equal to the
minimum adjacent ion count. The conservation targets use

    U = M (E²+4B²−B·CE) + Σ Np(p−E)
    ΔW_s = M (E+E′)·J_s
    ΔR = (E+E′)·(Np′−MF)
    energy = U+W_+ +W_− +R.

Doubled momentum is the sum of 4Σ B(Ey+Ey_R,−Ex−Ex_U), twice
carrier momentum Σ Np per axis, twice channel direction weighted by
absolute charge, and support recoil. Book to supports the discrete
Lorentz impulse less carrier kicks and coin impulses. These are signed
exchange accounts, with no claim of a positive walker Hamiltonian.

Repeat from fresh inputs and compare every decoded state and joint root.
Expect four histories, 49 transitions and 53 snapshots before replay.
Hash raw 32-byte joint roots in the order above, genesis included, first
pass only. Report the resulting digest and SHA-256 of stdout as replay
fixtures. Neither digest is used as a physics target. PASS requires every
gate. Any discrepancy fails the run. Source mutation testing and static
checks are separate engineering gates.
