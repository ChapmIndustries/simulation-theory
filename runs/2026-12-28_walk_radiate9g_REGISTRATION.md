# XB-9g | Power and angular distribution of a lattice line dipole
LD, 2026-12-28. Base d80a725f70b677b88fd145154842c205e461af36.
Local prospective SHA-256 freeze before any native generation, prediction
evaluation, trial, receiver, control or test. Verify it in the runner.
No exclusions, fitted gains, phase shifts, retiming, alternatives or
post-data changes to gates. Implementations can follow this freeze.
Retain failures and disclose repairs. A lost computation can restart
with identical inputs. Print and hash forecasts before collecting the
new detector data. The prior 9f run is known and is a replication check.

## Inputs and hypothesis

Use unmodified far_source.source, then its load with 9f checkpoint
f665da6c17e1484d90c0046ce6766c2c032b4b47e9dad4b77e1cfc90ac3181b1.
All 79 crossings, signs, links, rational embedding and 9f integer audits
stand. Two separate input histories K_t, indexed from 1, zero elsewhere.

* P is a single x link at tail (0,0), unit impulse at t=1.
* W is the frozen one-way walker's own current j_t times the 9f shutter
  [t(80-t)]²/1600². Use unit gain. No truncation or spatial filtering.

For EACH, drive six distinct currents locally at m=4,6,12,18,24,29,
omega=2 pi m/128 rad/tick. Use the causal sums
    J_t(x) = sum_{s=1..t} K_s(x) h_{t-s},
    h_l = c(ml) [ (1-c(l))/2 ]² for 0<=l<64, c(ml) thereafter.
c(j) is cos(2 pi j/128) represented by the average of the two integer
bounds from the native cosine routine at 80 bits, divided by 2^80,
using evenness and periodicity. End the drive at T=1984. Thus a smooth
turn-on and then a pure tone to embedding accuracy. Each link only
needs its own history. On the plateau its ideal peak phasor is
Jhat(x)=sum_s K_s(x) exp(i omega s), convention Re[Jhat exp(-i omega t)].
Use that unrounded prediction. Require positive drive L=sum_links |Jhat|²
and check the actual plateau fundamental against it in relative vector
norm <=1e-10. Unit drive power means P/L (peak convention), also give
P and explain RMS conversion. The walk is a fixed current record excited
by a bank of local tone filters. This measures its spatial and temporal
form factor. It does not turn one orbit into six different orbits.
Also score the unfiltered W basis total signed fluences at t=768 against
the prior per-q² values 0.08729706761, 0.08729693478, 0.08729661453
at R=144,176,208 respectively (relative <=1e-8).

## Dynamics and exactness

Initially cold. C is forward curl as in walk_radiate. C* is its adjoint.
Per tick b_t=b_{t-1}-C E_{t-1}/4 and E_t=E_{t-1}+C* b_t-J_t.
Update charge by minus divergence of the actual current, never by
multiplying a density by the envelope. No feedback, projections, remote
state reads, dissipative boundaries or postselection. For both sources
use half-width 2304. Require extent + T + 4 < half even for extent 213
(static), and native 8+79+2<96. All source edges and endpoints strictly
inside R=144, except the separate static control. Zero padding and
intersections of forward and backward cones with full one-cell halos OK.

Use the 9f integer drive and/or its exactly equivalent recurrence.
Eliminate E by subtracting two consecutive b updates. Since
C C* = 4I-adjacency, 4 b_{t+1}=4 b_t + sum_nn b_t -4 b_{t-1}+C J_t.
A_t=sum_{s<=t} b_s, E_t=C* A_t-sum_{s<=t} J_s. In units 1/(d 4^t)
for K_t in units 1/d, the free integer stencil is 4 centre + neighbours
-16 older. Evolve through the last forcing, then coast. Use unbounded
integers or signed limbs with an explicit sufficient bound. Check drive
continuity, Gauss, zero total b, exact work through the last forcing and
keep free energy by the stencil identity. In 9f units H=sum(E²/2+
2b²-b CE/2), and H'-H=-sum (E+E')J/2 by expanding both squares and
adjointness. Since ||C||<=sqrt(8), H>=(1-1/sqrt(2)) sum(E²/2+2b²).
Hence 2H bounds b². This supplies a limb bound from release energy.
These external sources can exchange momentum and energy with the field.
This is a receiver experiment, with no change to any ledger rule.

Linearity permits exact delayed copies. Store the two integer basis
solutions and the rational filters as the representation of all twelve
solutions. At any site and tick the sum of copies satisfies both local
updates by distribution, with the corresponding J and continuity. Thus
one may apply the identical causal convolution on the detector fields
before forming products. Never filter flux. Only observers (prediction,
edge readout, sums, convolutions for analysis and scoring) may use
binary64 or higher floating precision. No rounded observer value enters
the state. Validate with direct small first-order local solutions.

## Prospective Green function and power law

Transform in space with exp(-ik.x), in time with z^t, |z|<1 approaching
exp(i omega) from inside. Write d0=1-z, D=-d0²/z -> 4 sin²(omega/2)+i0,
u=sin²(kx/2), v=sin²(ky/2), s=u+v.
C=(1-exp(i ky),exp(i kx)-1), CC*=4s. The transformed equations give
    d0 b=-z C E/4, d0 E=C* b-J
    (d0²+zs)b=z C J/4,  b=C J/[4(s-D)],  A=b/d0.
Thus free waves satisfy s=4 sin²(omega/2), group velocity components
sin(k_i)/(4 sin omega). The upper edge is pi/2 and the saddle pi/3.

For each side retain tangential Fourier coordinate k. Put a=4-2 cos k-4D.
Normal inversion solves a g_n-g_{n-1}-g_{n+1}=delta_{n0}. The decaying
root lambda+1/lambda=a gives
    g_n=lambda^|n|/(1/lambda-lambda).
Take lambda=exp(+i acos(a/2)) on the open propagating interval and
the real root of modulus <1 outside it. Multiply g by the tangential
transform of C Jhat and sum over normal source coordinates. Invert
integrating exp(i k x_tan) dk/(2 pi) on [-pi,pi]. This predicts b on
the INSIDE face line (-R or R-1) of every cut. Outside is one additional
factor lambda under the integral. No fit from measured fields. Split
at the square-root threshold sin²(k/2)=D (D<1) or D-1 (D>1), remove
the endpoint singularity by quadratic substitution. Use converged
quadrature, doubling order or panels, requiring all predicted powers
to agree to relative 1e-7 between the two resolutions. Use finer values.

On any outward boundary edge define M as oriented tangential E_old+E_new
and B as new b_inside+b_outside. From E=C*A outside the sources,
    Mhat=(1+z)(b_inside-b_outside)/(1-z), Bhat=b_inside+b_outside.
The 9f signed outward flux is MB/4. Therefore the predicted mean is
Re[Mhat conj(Bhat)]/8. Sum edges, without clipping. Predict all four
whole sides ENWS and ALSO four corner sectors NE,NW,SW,SE. At a side
coordinate j=-R,...,R-1 take tangential centre j+1/2. The two adjacent
outer quarters |j+1/2|>=R/2 belong to their corresponding corners.
Combine the two arms of each corner. The four corners are disjoint
subsets of the full perimeter. Total is the four sides only.

Independent infinite-time prediction from the work identity. The
transverse part of (1+z)E is 2i sin(omega) J_T/(s-D-i0) at real omega,
where here D denotes its real limit. The longitudinal part is reactive.
Taking minus one quarter real work, using Im 1/(x-i0)=pi delta(x),
    P=(pi sin omega/2) integral_BZ |C Jhat(k)|²/(4s)
                                    delta(s-D) d²k/(2 pi)².
For a single x link the factor is v/s, mean 1/2 by exchange. The
density of s is the convolution of two arcsine densities, i.e.
integrate du/[pi² sqrt(u(1-u)(D-u)(1-D+u))] from max(0,D-1) to min(D,1).
For D<1 put u=D(1+sin theta)/2 to remove endpoints, then use the
elliptic descending transformation (or integrate the arcsine form).
For D>1 reflect s -> 2-s. This gives 2 K(D(2-D))/pi² with K the complete
elliptic integral in parameter convention. Predict
    P_point=sin(omega) K(D(2-D))/(2 pi).
Check the Green totals against this independent formula at all cuts.
For W use the actual Jhat in the Green formula, without a point fit.

Continuum c=1/2 has s=k²/4 and transverse projector I-k k^T/k².
The same shell integral with sin omega -> omega and D -> omega² gives
dP/dtheta=omega |(-sin theta,cos theta).Jhat(2 omega n)|²/(4 pi).
Treat links as point samples at their physical midpoints for the
extended-source comparison. For a unit x dipole P=omega/4, each E,W
fraction is 1/4-1/(2 pi), each N,S is 1/4+1/(2 pi), each corner is
1/4-atan(1/2)/pi. For fixed dipole moment the current amplitude itself
scales as omega, so continuum power scales as omega³ in 2D. The lattice
should converge at low omega, enhance power near the logarithmic saddle
and cut off above pi/2 (one-sided point limit 1/4). Directions follow
group velocity, with |v_gx|²-|v_gy|² proportional to (u-v)(1-D).
Expect strong diagonal concentration near the saddle and changed side
weights on its upper branch. Continuum comparisons are descriptive.

## Retarded measurement and decision

Use actual 9f face geometry [-R,R)^2, R=144,176,208. Set U=D for D<1
and D-1 otherwise. Axis and diagonal times per radius from the above
velocities are 2 sin omega/sqrt(U(1-U)) and 4 sin omega/sqrt(D(2-D)).
For a ray incident on a vertical side |v_gx|>=|v_gy|. The normal sine
squared is 4u(1-u), concave on the permitted interval from the axis
to the diagonal, so the slower endpoint bounds the flight time from
the centre. Same for horizontal. Set tau_R=ceil(R max(axis,diagonal)).
Assert tau_R+800<=T. Match the very same retarded coordinates
t-tau_R=289..800 at each radius. This is after the last central
carrier front plus ring-down (64 ramp + 79 taps, then >=145 ticks).
The spatial extent and dispersive tails can still defeat it. No peak
search. Lock each M,B separately as twice the weighted mean with
exp(i omega t), weights sin^8(pi j/512), j=0..511. This suppresses
DC, the conjugate and transients. Score carrier power by the same
complex cross product as above. No claim of total broadband flux in
these windows. Report the unfiltered 9f replication separately.

Conjunctive gates, no rounding. Require all checks above. For every
source, frequency, radius and each of nine powers (total, four sides,
four corners), require finite positive prediction and measurement,
absolute difference <=0.001 times prediction. For each source and
frequency require each pair of measured totals to agree to 0.001
relative to the inner value. Require each Green point total to agree
with the elliptic law to relative 1e-7. Also require at each cut the
relative complex L2 error over all edges separately for M and B <=0.001.
The prediction must have nonzero norm. Require all three controls:
unmodified 9f controls() static electrodes and driven longitudinal
gradient including their nonzero energy, stationarity after release,
zero magnetic field and zero side flux. Additionally cold all-zero
input must be an exact fixed point with zero fields and flux. An exact
fixed point proves every subsequent step. Static and longitudinal
have identically zero flux on each edge, including the corners.

PASS iff every required check succeeds. Otherwise FAIL, distinguishing
data/integrity failure from physics mismatch. Report every miss.
Miniatures and at least ten isolated behavioural substitutions with
their exact diffs and actual failures are validation of the machinery,
separate from the physics verdict. No IBM service, no damping claim,
no free-orbit, radiation-reaction or three-dimensional Larmor inference.
