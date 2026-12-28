# XB-10 | Guided turning walk, Yee field and cold slab | JD, 2026-12-27

Local prospective freeze by SHA-256. Base dcdc5b89a18b5e38effe625de4e72bef66aa5851.
No pilot or trajectory before this hash. Verify it at runner entry. All rows
and thresholds below are conjunctive. Exact invariant violation, missing
row, contaminated guards or unmeasurable signal means FAIL. Retain all
results, including failures. No tuning or outcome-dependent retries.

## Hypothesis and law

Propose research-only 0x5250000A. This is a normal-incidence, translation
invariant in y, **guided permutation walk** with a finite onboard energy.
It keeps XB-9 signed nearest-link charge transport, two-way field work and
Yee staggering. It replaces the magnetic Grover coin and switching support.
It uses the exact rational, unlimited transverse current of the LatticeEM
v0.2/v0.3 linear equation. Neither frozen codec is used. No claim about a
free cyclotron orbit or dissipation. A lossless slab can store energy,
reflect and tunnel. It cannot absorb net steady power as heat.

One unit positive walker in each row, countercharge at its initial x.
On the periodic grid each proposes the next port of a rectangular track
N^h E S^h W, h=P/2-1. Port phase advances only on a funded hop. Current
is the signed crossing of the traversed link. Identity in y is preserved
by simultaneous streaming, with no sum or spatial filtering to create it.
X=Ex, Y=Ey, B=Bz, p=py. Set u=N/M=1/4 in slab, zero outside, M=2^32.
B'=B-(Y_right-Y)/4, p'=p-Y on plasma links (zero elsewhere),
X'=X-Jx, Y'=Y+B'_left-B'+u p'-Jy. Book K'=K+J.(E+E') on the
walker using the proposed crossing and its local candidate successor.
If K'<0 reject that hop, hold K and port and use zero current instead.
There is no independent drive. A zero K at zero field pins the charge.

Use exact doubled energy per row, with no accumulated drift or heat term.
For each column let H=X²+Y²+4B²-B(Y_right-Y)+u p(p-Y).
Check H'-H=F_left-F-J.(E+E') in each cell with F=B'(Y_right+Y'_right),
and K'-K equal to the signed local work. Check transported K plus H
locally and sum(K+H) globally every tick in integer units. Check the
hop, continuity, Gauss, fixed carriers, |p'|<=M in plasma, zero flux
sum for B, exact stencils and zero seam guards. The only x-directed
walker links in these trajectories lie in vacuum.

## Geometry and observation

W=1320 periodic columns, period 32 in y represented exactly by one row.
Source starts at x=650 and height zero relative to each row. Slab starts
at a=670, sites a through a+L-1. All fields and p initially zero.
P in {20,16,10,8}, L in {0,3,5,7} crossed, K=4096, 640 steps each.
Require every main hop accepted, four right-angle changes per orbit
(including the turn back to N), unit return after each complete cycle.
Check zero two-column guards at both ends every state. A signal reaches
at most one column farther per tick. Require a cold P=16,L=7,K=0 run
to stay exactly dark through 640. For an active feedback check repeat
P=16 with K=224 at L=0,7 for 320 ticks. Predict at least one different
accepted-hop decision between the pair, none before a return signal can
arrive (use conservative lower bound of 2*(670-651) ticks, zero-based).
The low-energy pair is excluded from spectroscopy. Require nonzero
plasma kinetic excitation in each driven slab and zero in each vacuum.

Use only local time samples of the physical fields. For n=240..639
take 2 times the weighted mean with exp(+i w n), w=2pi/P,
weights sin^8(pi*(n-240)/400). No transient/window choices. The taper
is orthogonal to DC and other exact harmonics here. Require modulus of
the locked total signed y crossing >0.5 (the two source links, observed
only), and a larger fundamental than each higher harmonic through
Nyquist, using the same convention. No claim of spectrally pure motion.
For each vacuum link j lock B' at j and Y+Y' at j+1 separately.
Use f=Re[b conj(e_sum)]/2, the harmonic contribution to F.
Left probe j=a-5, right j=a+9. In vacuum require each f>0.01,
|f_right/f_left-1|<=0.002 and complex Y transfer from left to
right (sites j+1) within 0.002 of exp(14 i k0). The identical
current requirement permits a matched reflected trace at the left
link by subtracting its vacuum phasors locally, before multiplying.
R=-f_reflected/f_left,vac, T=f_right/f_right,vac. Phase is arg of
right Y divided by the same vacuum Y. No longitudinal or transverse
spatial projection. Require left net f/f_left,vac and T to agree
within 0.003, and |1-R-T|<=0.003.

## Predictions before any run

LatticeEM v0.3 section 3 gives D=4 sin²(w/2)=u+sin²(k/2).
Cutoff 2 asin(1/4)=0.5053605103 rad/tick. k0=2 asin(sqrt(D)).
Below, k=i alpha with alpha=2 asinh(sqrt(u-D)). Above,
k=2 asin(sqrt(D-u)), lattice index k/k0. Put c=1+2(u-D),
c0=cos(k0), s0=sin(k0). The site matrix [[2c,-1],[1,0]]
maps [Y_j,Y_{j-1}] to [Y_{j+1},Y_j]. Matching its Lth power to
unit incoming and zero right-incident wave gives

    t=1/(cos(Lk)-i (1-c c0) sin(Lk)/(s0 sin(k)))
    T=|t|², R=1-T, phi=arg(t exp(-i k0 L)).

Use cosh and sinh continuation below cutoff. This includes both faces.
The exact finite-slab answer supersedes a bare bulk-phase approximation.
The table lists P,L,w,k0,alpha or k, amplitude and power lengths below
(or k/k0 and k0/k above), T,R,phi in radians. Use unrounded formulas.

20  3 0.3141592654 0.6364242197 0.7615003795 1.3131969817 0.6565984909 0.0402535468 0.9597464532 -2.0052166673
20  5 0.3141592654 0.6364242197 0.7615003795 1.3131969817 0.6565984909 0.0019512515 0.9980487485 3.0032184129
20  7 0.3141592654 0.6364242197 0.7615003795 1.3131969817 0.6565984909 0.0000928649 0.9999071351 1.7302786285
16  3 0.3926990817 0.8016555586 0.6155640764 1.6245262488 0.8122631244 0.0849255786 0.9150744214 -2.0767410190
16  5 0.3926990817 0.8016555586 0.6155640764 1.6245262488 0.8122631244 0.0074976181 0.9925023819 2.6172825652
16  7 0.3926990817 0.8016555586 0.6155640764 1.6245262488 0.8122631244 0.0006410345 0.9993589655 1.0152007113
10  3 0.6283185307 1.3324788650 0.7435532662 0.5580225591 1.7920422458 0.7349267758 0.2650732242 -1.8733145936
10  5 0.6283185307 1.3324788650 0.7435532662 0.5580225591 1.7920422458 0.8535992766 0.1464007234 -2.8363141583
10  7 0.6283185307 1.3324788650 0.7435532662 0.5580225591 1.7920422458 0.6903041919 0.3096958081 2.0719368846
 8  3 0.7853981634 1.7432223245 1.2361584825 0.7091226776 1.4101932310 0.9231384575 0.0768615425 -1.4623029066
 8  5 0.7853981634 1.7432223245 1.2361584825 0.7091226776 1.4101932310 0.9969925475 0.0030074525 -2.5490480048
 8  7 0.7853981634 1.7432223245 1.2361584825 0.7091226776 1.4101932310 0.8768858518 0.1231141482 2.6704082082

For each slab require T>0, relative T error <=0.01, absolute R error
<=0.002 and circular phase error <=0.005 rad. Use the complex Y phasors
on all slab sites j and immediate neighbours to estimate c by the real
least squares coefficient of (Y_{j-1}+Y_{j+1})/2 on Y_j, no intercept.
Require the correct branch without clipping. Require acosh(c_hat) below
or acos(c_hat)/k0 above within 0.5% relative of alpha or index.
Below require R>0.90, strictly decreasing T at both thickness steps,
and 4/log(T3/T7) within 2% of 1/(2 alpha) (finite-face correction).
Above require T>0.65 for every thickness. PASS only on all these checks,
the exact and control checks above, and rejection of at least eight
distinct law/ledger mutants with passing unmutated controls. No forecasts
from mutants. Binary64 is allowed only in analysis. No fitted dispersion,
phase offset, amplitude adjustment or retrospective gate changes.
