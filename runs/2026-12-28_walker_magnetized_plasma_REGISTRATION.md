# XB-11 | LA | 2026-12-28 | prospective protocol

Base d80a725f70b677b88fd145154842c205e461af36. One local freeze by
SHA-256 before any model run, numerical forecast, test or fault injection.
No public timestamp. Print this digest and check the XB-9 and KA file
pins on launch. Print numerical predictions before exact observations.
The following equations and choices define the predictions. No fitted
source amplitude, window selection, outcome-dependent reruns or retuning.
The first score stands. A broken execution is disclosed and can be
repaired only to implement this protocol. Score E, S, O, C separately.
Overall PASS iff all four pass. Missing evidence, invalid denominators,
nonfinite diagnostics or an uncaught law failure fail the affected gate.
Units are lattice units and angular frequencies are radians per tick.

## E. Exact composition

Use new research rule 0x5250000C. Keep XB-9 q=16, gauge zero, ON,
bias (0,x), physical charge 4, field step 1/4, frozen quantization,
hop, arrival current, overlap and switching. Use the exact linear cold
limit of the v0.4 pair kick with an imposed guide. No dynamic b in
the plasma rotation, rounding, collision or token cap. The walker bias
is held fixed as plasma t varies. Activate a link only between ions.
Let R(x,y)=(-y,x). In physical units

    a'=a-E/4, b'=b-CE/4, Δp=-E+t R(p'+p)
    E'=E+C* b'-J+u p', Δcharge=div(u p').

Only active components kick. Rotate only active pairs. All fields and
p start at zero. Magnetic work (Δp+E)·(p'+p) must vanish locally
on active pairs. Check the signed equation and the individual zero,
not just the sum. K is XB-9's signed proxy. W=sum J·(E'+E)/2.
Predict ΔK=switch, ΔS=W-switch, Δ(Hf+Hp)=-W, and exactly constant

    K+S+sum[E²+4b²-b CE+u p·(p-E)]/2.

Require equality in the integer real ring every tick, including clocks,
norm, continuity, Gauss with fixed neutralizer and plasma perturbation,
zero net charge perturbation and excess flux, curl a=b, and no inactive
momentum. No negative electron stock or insufficient donor headroom.
Guard the two outer index layers on each stored Cartesian axis from
genesis through the last tick for all disturbances including spinor,
fixed charge, momenta, potentials and link changes. No boundary in a
replicated direction. Include diagonal layer guards for O. Fixed ions
and imposed bias are backgrounds. Require a magnetic impulse and
simultaneous material, walk and nonzero momentum on common cells in
each bright magnetized run.

## S. Four uniform, fully co-located jobs

Use the exact cosine-edge KA LAUNCH, all 1120 rows identical, all
columns active, N=1120. Run 192 ticks for the entire Cartesian product
u=1/8,1/4 and t=1/8,1/4. Predict zero departures from bias in this
weak sector. Independently evolve the normalized complex four-port
launch with the static Grover matrix (all entries 1/2 minus identity),
oriented phases exp(±2πix/16) on y hops and port reversal. From its
signed probability crossings predict E,p from zero by spatial Fourier
response with C=(0,exp(ik)-1), C* its adjoint, all 1120 modes, and
p'=(I-tR)^(-1)[(I+tR)p-E]. This is a launch-only finite-record
forecast including turn-on. No measured J, E or p enters it.

For n=0..191 sample E_n,p_n,J_n (crossing n to n+1). At each of
0.318332, 0.435702, 0.754034, 0.965094 use twice the normalized
sin^6(πn/191) weighted exp(iωn) transform after subtracting the
weighted mean. Compare each complex two-vector J,E,p at x=0 and
each full two-component spatial array in Euclidean relative norm.
All predicted norms must exceed 1e-12 and all relative errors <=1e-6.
Report p at the source including both phases or complex components.
The complex response is for the tapered finite record, not infinite
steady state. No frequency search.

With X=4 sin²(ω/2), predict cyclotron 2 atan(t), upper-hybrid pole
Xh=(u+4t²)/(1+t²) and two k=0 cutoffs

    X±=(u+2t² ± t sqrt(4u-u²+4t²))/(1+t²).

Independently measure poles by least squares on the driven records,
no assumed u or t in the fit. Multiply equations by sin³(πn/191).
For k=0 sum over x and fit the 4 by 4 map (E,p) -> (E'+J,p').
Take both positive eigenphases. For UH stack all x and n=1..190
and regress p_x[n+1]+p_x[n-1] on p_x[n], J_x[n-1],
E_y[n]+E_y[n-1]. Predict coefficients
(2-u-2t²,1,t)/(1+t²). Take acos(first/2) and twice atan(third/second)
for UH and cyclotron. Require full column ranks, condition numbers
below 1e9, both cutoff moduli within 1e-7 of unity, positive frequencies,
and each of the four frequencies within 1e-6 relative. UH is the pole
at fixed transverse drive. It is not a third free k=0 root.

## O. Actual 2D diagonal slab, two independent illuminations

Use N=128, 48 ticks, full Cartesian torus. Ions on l=x+y mod N
in {0,1,2}, hence active outgoing pairs on {0,1}. u=t=1/4.
Use two real integer launch patches centred at (-2,-2) and (1,0).
For offsets i,j=-2..2 multiply separable [1,3,4,3,1] Hann samples
by ports (2+i,1-j,-1+i+j,3-i) and (1+j,2-i+j,3+j,-2+i),
respectively. All other ports zero. Maximum initial |l|=8, then at
most 56 < 62. No substitution of one-dimensional normal incidence.
Allow switches, retain every direct current. Project by summing over
each layer with exp(-iθx), θ=±π/4. At ω=.754034,.965094 each,
z=exp(-iω), h=z-1, c=(1,-1), d=(-1,exp(iθ)). Predict complex b
reflection r at l=-1 and power |r|². With dagger denoting adjoint,

    H_l=[hI+u_l z (hI-t_l(z+1)R)^(-1)]^(-1)
    E_l=H_l[z(c† b_l+d† b_{l-1})-J_l]
    4h b_l+c E_l+d E_{l+1}=0.

Set u_l=t_l=0 on vacuum pairs. Solve these three scalar rows l=-1,0,1
with J=0, b_-1=1+r, b_-2=1/p+ + r/p-, b_2=p+ b_1.
The exterior factors p±=exp(i ky±) have kx=ky+θ,
cos(ky+θ/2)=(1-X)/cos(θ/2), opposite normal group velocities.
Thus reflected and incident normal flux factors have equal magnitude.

Measure independently by harmonic synthesis from the two actual
time records. Each transition supplies a column. State v contains
E on -1..2, p on 0..1, b on -1..1. Solve for a complex linear
combination of columns with v'-zv=0, J on -1..2 zero, no incoming
right wave and unit incoming left wave as above. Use b' / z on
the two exterior ports -2 and 2. Taper columns by sin²(πn/47),
use minimum norm least squares, unit row scaling allowed. Measure
r=b_-1-1 directly. This linear superposition isolates the field
response from distributed sources. Do not insert plasma parameters
or predicted r in the estimator. Require constraint residual <=1e-8
in original units, scaled condition number <1e10 and full row rank.
Require |r_pred|>1e-6, and relative errors in complex r and power
<=1e-5. No claim of a steady monochromatic orbit.

Also test an actual transient echo for the first launch at both θ.
Use all recorded J as conditional forcing. Split at l=-2 (left
sources l<=-2). Forecast the incident b_-1 from left sources in
vacuum, the field from remaining sources with slab, and the echo
r(z) times the incident. Use the equations above on the periodic
layers with a 256-point one-sided transform on |z|=exp(32/256),
outgoing attenuation root for r. Zero-pad J after 48 ticks. Undo
the exponential weight after inversion. Compare observed b_-1
minus incident and remaining-source field to the predicted echo
for n=0..47 with sin² taper. Require predicted tapered norm >1e-10
and relative L2 error <=1e-5. No exclusion of direct source tails.

## C. Controls

Use this new rule at t=0, u=1/4 for the original KA cold runs:
N=1120, KA LAUNCH, vacuum and widths 3,5 starting at x=23, 512
ticks. Same KA observations, sin^6 window n=192..511, lock and flux.
Require zero switches and each measured R,T within 1e-5 relative
of these published finite-window numbers in increasing tone order:

    3  .95783526 .04191328   .87243709 .12776445
       .02342727 .97657341   .25183011 .74848532
    5  .99765188 .00208489   .98222670 .01798596
       .08211205 .91788801   .09349931 .90601932

Require positive vacuum left and right flux at each tone and both
within 1e-5 relative of the published pairs (units 1e-8)
(3.8466581,3.8455125), (5.4103448,5.4116249),
(11.363953,11.364055), (2.1083823,2.1100313).
This is a replication of cold XB-10b, including window bias. The
collisional extension is outside this cold law. Also run KA's pinned
launch uniformly immersed at u=t=1/4 for 192 ticks. Require fixed
physical spinor and zero currents, changes of links, plasma charge,
fields, potential, momenta and all four energy accounts throughout.
For all row jobs 27+512+2 < 558. No controls are stopped early.

## Engineering evidence

Deliver tests including frozen comparisons, worked examples, signed
kick and locality. Exercise at least ten isolated behavioural mutations
with unified diffs, exit codes, stdout and stderr. Engineering checks
do not override the physics verdict. No hardware, consensus changes,
nonlinear Lorentz, kinetic particle or closed momentum claim.
