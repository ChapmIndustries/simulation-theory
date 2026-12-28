# XB-8 | Does the centre of a turning walk drift sideways?

EE, 27 December 2026. Physics base 9adeaa0a17b1d5ea05676b248ac9ef6a8f6e7bc0.
The brief commit 7fcc130395492df4e80366ae3f8d29a83b3130f1 adds only briefs.
Freeze and hash these LF bytes before preparing packets, propagating,
testing, mutating or replaying. Pin this hash in the runner. This is a
local prospective record. No pilot, fitted correction or optional stopping.

## Rule and units

Use the XB-7 G reflection and reversing shift with a new external-field
research rule 0x52500007. Use the full L by L periodic grid, centred
coordinates -L/2 through L/2-1, and z = exp(2 pi i/256). Count one turn
as 256. Set electric phase epsilon = 2 pi e/256 along +X and magnetic
phase beta = 2 pi b/256 along +Z. Use a uniform production LatticeEM vacuum
snapshot Ex=4e, Ey=0, Bz=b (the Faraday curl divisor is 4). One electric
grid count thus means 1/4 phase count per tick, one magnetic grid count
means one phase count per square. Check zero Gauss residual, identical
grids and energy after a vacuum step. These are imposed fields with a
support, without walker feedback or block admission.

For hop t to t+1 the positive links in gauge A are (-et,bX), in gauge B
(-et-bY,0). The first hop sees zero electric link offset. Require bL=0
mod 256. Check oriented spatial curl b and old minus next spatial links
(e,0) including seams. Use trivial temporal links. The change of frame
is g=-bXY. An electric scalar ramp without a seam twist would generally
be wrong here. At each sender apply sum of channels minus twice the
departing channel, with common divisor 2 per hop. Stream E,N,W,S to
their neighbours, reversing the arrival slot. Conjugate a negative
edge at its positive tail. Only local information enters a hop.

Work in Z[z]/(z^128+1) with unbounded integer coefficients. Use both
gauges independently, beginning with B=z^g A. Require this exact array
identity at every slice. Require the raw coin Gram matrix 4I and signed
permutation transport. Check the squared coefficient sum grows by 4
per tick and the physical norm divided by its launch value stays within
2^-60 of one. The former trace check alone cannot measure probability.
External support takes the opposite change of streaming momentum.

## A prediction and its limitations

Take exp(i ky Y) and eigenvalue exp(i omega). On the cover multiplying
by z^(etX) puts the kick z^(eX) after the magnetic hop. The vertical
links in that fibre depend on beta X - ky. In a smooth isolated band
shift the coordinate to X - ky/beta. Only the kick retains ky, giving
omega = epsilon ky/beta + constant. Stationary phase gives vy =
-d omega/d ky = -e/b. A bounded orbit has no secular X velocity.
Integer translations alone do not permit a fractional shift, and this
cover argument does not remove the torus twist.

Here is an independent way to track corrections on the actual lattice.
In A let T_t f(X,Y)=z^(-et) f(X-1,Y), C_t=<psi_t,T_t psi_t>. Use
normalized states, conjugate first. For chi=G psi_t with normalized G
write K_d=<chi_d,T_t chi_d>, Kp=K_N+K_S, Km=K_N-K_S. The coin
commutes with T_t. Translating a streamed channel gives the extra
factor exp(-i beta dy), hence

    exp(i epsilon) C_{t+1} - C_t = (cos beta - 1) Kp - i sin beta Km.

Take imaginary parts. For the next hop's measured north minus south
weight J, define H=(||(1-T_t)chi_N||²-||(1-T_t)chi_S||²)/2. Then
H=J-Re Km and, with C'=C_{t+1},

    J = -sin(epsilon) Re C' / sin(beta)
        - (Im C' - Im C_t) / sin(beta)
        + (1-cos(epsilon)) Im C' / sin(beta)
        + (cos(beta)-1) Im Kp / sin(beta) + H.

The first term tends to -e/b for smooth states and small phases.
Its sine ratio relative to e/b is 1+(beta²-epsilon²)/6 plus fourth
order terms for nonzero e. Coherence, a telescoping boundary term,
time discretization, vertical link phase and directional gradients
can change this estimate. Measure all five terms, computing H from
differences of amplitudes. Require their sum to match J within 2^-60
per magnetic hop. Report their weighted contributions to the same
velocity as below. This identity checks the measurement and explains
departures. It cannot rescue a miss of the independent -e/b forecast.

## Fixed cases

The target columns give exact cells per tick. Test the full vector
to the tolerances below, printing at least six decimal places.

| L | e | b | vx | vy | w |
|---|---|---|---|---|---|
| 16 | 1 | 16 | 0 | -0.062500 | 20 |
| 16 | 2 | 16 | 0 | -0.125000 | 20 |
| 16 | -1 | 16 | 0 | +0.062500 | 20 |
| 16 | 1 | -16 | 0 | +0.062500 | 20 |
| 32 | 1 | 8 | 0 | -0.125000 | 28 |
| 16 | 0 | 16 | 0 | 0 | 20 |
| 32 | 0 | 8 | 0 | 0 | 28 |
| 16 | 1 | 0 | 0 | 0 | 20 |
| 16 | 0 | 0 | 0 | 0 | 20 |

For b nonzero prepare a localized approximation to the two positive
levels of XB-7, using no spectral computation. Set s=sign(b), r²=X²+Y²,
a=floor(2^16 ((2L-3)/(2L))^(r²)), f=a z^(bXY/2). Take h0=1000 f,
h1=m (X-i s Y) f. For L=16 set m=274 and (l0,l1)=(907+422i,729+685i).
For L=32 use m=187 and (952+306i,859+513i). With V repeating into
four slots and S the pure phased reversing shift in A at t=0, launch

    sum over n=0,1 of (1000 V h_n - l_n S V h_n).

These integer design constants approximate the Landau Gaussian
exp(-|beta| r²/4) in the Landau frame, a first circular excitation,
and 1000 exp(i omega_n) from the published XB-7 gaps and phases.
The relative raw slope approximates sqrt(|beta|/2) sin(w0)/sin(w1)
where w0,w1 denote those phases. The actual integer launch sets the
norm. No projection during evolution. Use the same preparation for all
electric drives at fixed b. For b=0 use V delta at the origin. Y
reflection and X reflection with conjugation force zero mean current.
At arrival 3 the west slot at (1,0) receives the east departure from
the origin. The four return phases at tick 2 are exp(±i epsilon),1,1
times a common -2 in raw units. The third raw amplitude has squared
modulus 16(1+sin² epsilon), so predict probability (1+sin² epsilon)/16.
Require error <=2^-60 there. This interference check distinguishes an
electric drive from a silently disabled one even at zero mean current.

## Measurement and gates

For t=0..6w set P(0)=(0,0) and accumulate normalized arrival weights
(W-E,S-N) each hop. This is displacement by integrated current on a
torus, including winding. Identify three centres

    M_j = mean_{u,v=0..w-1} P(j*2w+u+v),  j=0,1,2.

Score V=(M_2-M_0)/(4w) and each half (M_{j+1}-M_j)/(2w).
The rounded XB-7 periods w suppress a residual A exp(i Omega t)
by [sin(w Omega/2)/(w sin(Omega/2))]^2. At separation D its
contamination of speed is at most 2|A| times this factor divided
by D. The filter preserves a constant velocity. It need not remove
sidebands. For each crossed case require both absolute component
errors <=10% of |e/b| for V and <=20% for each half. At e=0 with b
nonzero require <=0.002 per component for V and <=0.004 for each
half. At b=0 require each hop current component <=2^-60 in magnitude.

Check rotation separately in every magnetic record. At each integer t
from w/2 through 6w-w/2 take R(t)=P(t) minus its mean over the symmetric
w+1 samples. Require |R| >=1/4 cell, positive dot products of successive
R, and at least three net signed crossings in absolute value of the
positive X ray (standard half-open winding count, upward positive).
This test excludes a straight sliding packet. Print position samples.
No trajectory fit or removal of outliers. Use exact integer arithmetic
also in analysis. Bound physical embedding errors with integer
enclosures of roots and conservative propagated bounds. Fail closed
for unresolved gate comparisons. Scientific PASS requires every case,
including the orbit and null checks. Report misses without retuning.

Require focused pytest including an independent scatter, locality,
seams, gauge and zero-drive XB-7 comparisons, >=16 killed behavioural
mutants with clean baselines and no exception-only kills, and identical
legacy XB-3 through XB-7 and DB stdout. Keep these engineering checks
separate from physical agreement. Preserve all earlier records.
