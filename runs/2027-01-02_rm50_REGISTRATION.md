# RM-50 | Charged 3D lattice, prospective decisions

PA, 2027-01-02b. Base 5a95801e33124103fb9cb8bb987243056cc7623f.
Freeze this file by local SHA-256 before any numerical forecast, test,
preparation or trajectory. No external timestamp. Known prior results are
RM-40/42/45/45c (2D tick 293) and RM-49 (vacuum spreading). No pilots.
Budget 14,400 aggregate CPU seconds. Report failed attempts and repairs.
Any missing primary, guard rejection or missed gate fails the conjunction.

## Model and accounting

Use ChemistryEM3D 0x454D000A, periodic cubic Yee, c=1/2 cell/tick,
A=7 angstrom, g=49 eV, R=2(A_in_MD_units/256)^2 as in ChemistryEM.
Split the original xy scatter vertically by nearest-even and complement,
transport the two horizontal paths split across z, close each column by
vertical continuity. Use tensor transverse edge gathers. Use the original
bias, HH surface, fixed labels, full old-position predictor/corrector,
32 matter microsteps and synchronous 64-fold momentum for the pair.
Integer evolution, exact accounts. Floats only for analysis. Compare
any accelerated field kernel with the scalar law on small volumes.

## A | One accelerated charge

One +1 moves along x from the central cell midpoint. A pinned -1 stays
there (required by Gauss), so initial fields vanish and no reference
radiation needs subtraction. External kinematics only for A. Apply the
actual endpoint current and change the sign grids. For integer t=0..32
use displacement m times round(32768 sin^4(pi t/32)) CIC subdivisions,
then zero, m=1,2,4,8. Use rms second differences including both ends,
in cells/tick^2. Sum signed outward staggered flux through the whole
cube h-24..h+24 to tick 160 and divide by 32 for mean power of the pulse.
Use n=160, h=n/2. The shortest image path to the farthest probe is
120 cells, with group transit >=240 ticks. This is a group-speed argument,
not strict stencil isolation. Check charge and exact field work throughout.
Regress log power on log acceleration. Require positive powers and slope
within 0.1 of 2. At m=8 take Ex on the +y ray (h,h+r,h), r=16,18,...,40.
Measure unsigned Fourier amplitude at pi/8 rad/tick over t=0..160 with
unit weight to 120, then (1+cos(pi(t-120)/40))/2. OLS log amplitude on
log r must give -1 within 0.1. Require both R^2 >=0.98. Report absolute
power against g<a^2>/(6 pi c^3) descriptively. The claim is on scaling.

## B | Does the unchanged RM-45 launch capture?

Use n=192, h=n/2, plus on left, minus on right, midpoint (h+1/2)^3,
s0=109/64 angstrom along x. Put Ex/R=-3/14 everywhere plus R*s0/28
tokens on each of the four bounding x links, others zero. Relax the
dipole by local integer damped wave iterations for a vector potential
(6n sweeps, Laplacian/4 and velocity retention 1-6/n), subtract its
double curl. Keep mean mode, zero initial B, require max |curl|/R<1e-7.
Use actual k=2 H_dipole/s0^2 after subtracting the uniform field.
Same first maximizing 1/65536 grid in 1.4..1.7, nearest synchronous
momentum by kinetic energy, 0.350 meV over this 3D saddle. No static
force substitution. Stop at first return to s>=s0 after launch or 720.
Record all turns, voltage bias included in energy, and signed perturbation
flux at radius 24. The earliest axial group return to source is ~384
ticks. This tests a first encounter and finite torus retention only.
Both boundary heat and work are identically zero. Require peak absolute
drift of Hfield + K + V + heat + work <=0.010 meV over the whole record,
including launch and last accepted step. No subtraction of rounding,
detector flux or an inferred bath. Live band 0.1 eV.

### Window fixed from the 3D radiation law

In the scaled continuum p=s/7. Angular integration of the transverse
dipole pattern gives P=g p''^2/(6 pi c^3)=4 s''^2/(3 pi).
K=4128 s'^2, mu=8256. Define U=switched HH Morse + k s^2/2 - 1.5s.
For the forecast only, use the smooth Morse behind the table and k
from the mean of X(1-Y)(1-Z)/(X+Y+Z) over the periodic Fourier grid,
X=sin^2(pi i/n) etc., DC=1. This is the longitudinal projection of
the four-link cloud, retaining its mean. Let b be the outer saddle,
E=U(b)+excess, a(E) the inner turning point. With dt=sqrt(4128/(E-U)) ds
predict encounter loss L=2 integral from a(E) to b of
4(U'/8256)^2 dt/(3 pi). Neglect recoil in computing L. Time to the
inner turn is I=integral from a(E) to s0 of dt at E. Define F(W) as
the time back out from a(W) to the next root below b (or to b if W
is above barrier), at energy W. Use W=E-L. Print numerical values
before evolving. Thus T0=I+F(W) estimates either capture or escape.

Expect L of order 0.1 meV, too small for 0.350 meV. In that case
there is **no** Larmor-predicted capture time. Still test the requested
capture hypothesis in a prespecified conditional window. Use I plus
F at the least allowed depth 0.175 meV below the top and at depth
0.175 meV + 2L. Pad the smaller/larger times by 15% outward, floor
lower and ceil upper. This brackets a marginal trap with up to two
more predicted losses, allowing for near-field storage and dispersion.
If W is already deep enough use its depth in place of 0.175 throughout.
This is a conditional timing test, not evidence that the loss occurs.

PASS B requires RM-40 capture through 720 (HH before first outer turn,
inner then outer then another inner, no saddle recross from first inner,
pair energy K+V+k*s_grid^2/2-1.5*s_grid strictly below saddle by more
than 0.175 meV at first outer) with that first outer inside this window,
positive outward perturbation fluence there >0.350 meV, and both drift
and preparation gates. Take the last tick of a plateau. Report crossing
time if instead escaping. As a separate sensitivity check use the same
preparation and 0.040 meV excess with the same horizon and drift checks.
Report turns, loss and depth without requiring 0.175 meV or claiming
that a shallow trap passes B. It cannot rescue B.

## C | Planar equivalence

Use n=4 and one H+ and O- per z layer, at (1/2,1/2) and (3/2,1/2)
in cells, z an integer layer. Rest start, Ex=R/4 on x,y in {0,1},
zero other fields. Compare with 2D ChemistryEM at every boundary 0..16,
both original and SUBCYCLE32 schedules, band 1/10 eV. Require identical
xy coordinates, momenta, chemical and electric impulses, Ex,Ey,Bz and
both sign grids per layer, no z motion, Ez=Bx=By=0, and exact work,
energy and support per layer. Roots differ by dimension. Layers are
separated by more than the short-range cutoff and have no z gradients.

Report trace SHA-256 and summary, native-free tests with >=90% coverage
of the new source and at least twelve behavioural mutation kills.
Overall physical PASS requires A, B and C independently.
