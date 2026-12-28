# XB-10b | Grover illumination and a cold or relaxing plasma

KA, 28 December 2026. Base f8d30727eb78858c7890cf6c59139f738e202e5b.
Hash this complete file before simulation, tests or mutants. Require it
and the base XB-9 SHA-256 at runner entry. No tuning, alternate launch,
post-selection or replacement of a failed prediction. Analytic band
calculation, launch construction and finite-interface forecasts precede
the hash. No trajectory data enter them. Use one production sample per
job. Retain any failure. An execution error may be repaired with the
fault and logs disclosed, with no change of law, observations or gates.

## Construction shared by both tests

Full 1120 square torus, coordinates -560..559, y-invariant including
all controls. Represent one row exactly, counting all 1120 rows in d
and extensive balances. No y boundary in this exact symmetry quotient.
Use XB-9 rule 0x52500008, q=16, gauge 0, feedback ON, full charge +4,
opposite static launch charge and no initial fields above bias. Use the
unchanged signed hop, phase quantizer, weight and switching work maps.
Include every current tail and both components on the actual Yee grid.
No forcing, spatial filter or projection. The supported walker account
means K plus XB-9 support S. Report both. We predict no link switches at
this dilution. Test that explicitly. No claim of self-powered radiation.

The y-invariant magnetic shift S0 and uniform coin isometry A give
A* S0 A = diag(cos(2 pi x/16)/2) + (left+right)/4. An eigenvector f
of eigenvalue cos(w) gives A f - exp(-i w) S0 A f of Grover eigenvalue
exp(-i w). Use the three highest open-well modes on -12..12 with
f(1)>0, each spinor normalized separately. Add an equal-norm stationary
mode supported on 1,2 with E1=1, W2=-1 before normalization and local
N=-(E+W)/(1-zeta^x), S=-zeta^x N, zeta=exp(i pi/8). Its port sum
vanishes and the shift negates it. These beats predict three lines and
the first frequency difference. Multiply the sum by a spatial cosine
squared taper from |x|=8 to 12. Round real and imaginary parts times
2^24. The following integers override any preparation roundoff. Rows
x=-11..11 in order, Re and Im for E,N,W,S. Zero elsewhere.

LAUNCH = (
    (30, -116, -106, -12, -40, -19, -25, 46),
    (480, -1343, -972, 78, -382, -149, -411, 483),
    (3623, -8950, -5227, 1485, -2333, -677, -3473, 2751),
    (17927, -43020, -20433, 10486, -10945, -2685, -20433, 10486),
    (68330, -170669, -64662, 51536, -45111, -10486, -97589, 27955),
    (211129, -602118, -172533, 206235, -176851, -43020, -413896, 35128),
    (421125, -1714497, -328960, 617332, -603990, -170669, -1441530, -156491),
    (49858, -3440939, -307879, 1146106, -1603586, -602118, -3736873, -1146106),
    (-2587970, -3664153, 112580, 597704, -2713337, -1714497, -6245446, -3231285),
    (-6979546, 630679, 177346, -1691880, -1240436, -3440939, -5004549, -3490015),
    (-5979467, 6159990, -170731, -820582, 4729845, -3664153, 311969, 1985924),
    (2343276, 5870992, 2152101, 6159990, 7923063, 630679, 2152101, 6159990),
    (10320740, 1932363, 2869416, -828682, 1675264, 6159990, -1624047, 11676862),
    (3566753, -277978, 4861754, 9382971, -8279512, 5870992, 2128980, -6650197),
    (623856, -509490, 8185, 1090626, -3926773, 1932363, 521821, -1303381),
    (-216609, -251602, -771665, 136963, -1557803, -277978, 247315, -136963),
    (-182781, -85389, -462855, 54186, -349930, -509490, 2044, 138382),
    (-72235, -24280, -164814, 39034, -37523, -251602, -44055, 81725),
    (-21986, -6494, -44605, 18277, 4901, -85389, -26023, 26585),
    (-6055, -1801, -10351, 6494, 3804, -24280, -10351, 6494),
    (-1430, -490, -1917, 1746, 1097, -5543, -3094, 1095),
    (-257, -116, -245, 323, 170, -901, -651, 83),
    (-30, -15, -16, 32, 10, -84, -79, -6),
)

Pinned control instead has N=1,S=-1 only at x=0. This is an exact
stationary eigenmode under the same dynamics. No clamp on its current.

Slab starts at +23. Fixed ions N=2^30, M=2^32. Use the unrounded
XB-10 response u=1/4 on each y link there. Also include the same
linear response on x links with both ends inside, since a Grover tail
can drive them. Carry the corresponding electron density change. At
each active link put q_c=p-E/2, contract by r=1-nu, then kick, giving
p'=r p-(1+r)E/2. E'=E+curl* b'-J+p'/4. Add u(1-r²) q_c² to doubled
heat locally. Inactive p=0. Use proposed research rule 0x5250000B.
Integer coefficient arithmetic in the frozen basis. Plasma, heat and
field are also exact. Only observation and forecasts use floats.

Run 512 transitions each. Initial nonuniform support including slab is
within |x|<=27. Radius one per transition including the first. Allow two
extra links for averages and comparisons. 27+512+2=541<558. Require
two empty outside x layers initially and after every tick for matter
deviations, fields, currents, thermal and potential departures, all
controls included. No wrap inference from a group velocity.

Integrity applies to each job. Check norm, continuity, Gauss, flux and
potential curl, Faraday, Ampere, kick, material domain, unitarity work
and zero integer residual every tick in K+S+field+staggered kinetic+heat
against genesis. S increments by midpoint current work minus switching
work, never by a drift estimate. Use the XB-9 magnetic stagger and
kinetic p(p-E)/8. Thermal increments must have the stated square law.
Require zero heat in lossless runs, nonzero kinetic response in every
illuminated slab, no plasma response in vacuum, identical walker history
to vacuum in all illuminated jobs, and no dynamic fields, J, plasma
response, heat or physical spinor change at any pinned tick.

## Fixed observation

Use n=192..511 inclusive, E_n and B_(n+1/2) on transition n to n+1.
For any local time series use its weighted-mean-subtracted complex
amplitude with exp(+i w n), weights sin(pi (n-192)/319)^6, normalized
by twice the inverse weight sum. Use signed doubled flux
F_i=Re[Bhat'_i conj((Y_right+Y'_right)hat)]/2 with Y=Ey at x=i+1.
Left i=20, right i=28. R is minus left flux formed after subtracting
the matching vacuum amplitudes, divided by vacuum left flux. T is right
flux over vacuum right flux. Also measure net left flux over vacuum left.
A uses the sum over slab y links of u(1-r²)|q_c_hat|²/2 divided by left
incident flux. No subtraction from unity to measure A. Distinguish this
spectral estimate from the time-domain heat account over both axes.

## Test C. Cold scattering

Run vacuum, L=3,5 at nu=0, plus the pinned L=5 null at nu=1/256 shared
with H. Frequencies in rad/tick fixed to six decimal places. Require
finite measurements. At every tone require each incident vacuum flux
>1e-13, |F_right/F_left-1|<=0.02, and complex Y transfer between
x=21 and 29 within 0.03 of exp(8 i k). Bound direct source leakage by
max |Jhat| of either component on x=20..29 divided by absolute vacuum
Yhat at 21 <=0.003, separately per tone. Require |R-R0|<=0.02,
|T/T0-1|<=0.05, |1-R-T|<=0.02 and |left_net-T|<=0.02. Both low tones
must transmit less for L=5 than L=3, with R>0.95 at L=5. Both high
tones must have T>0.65 at both widths.

    omega       R3          T3          R5          T5
    .318332   .9580921039 .0419078961 .9979155102 .0020844898
    .435702   .8722528015 .1277471985 .9820257213 .0179742787
    .754034   .0234268894 .9765731106 .0821118497 .9178881503
    .965094   .2516760761 .7483239239 .0936893218 .9063106782

## Test H. Weak collisional heating

Share the vacuum and pinned requirements and L=5 lossless reference.
Use L=5, nu=1/m, m=256,512,1024. Require strictly positive actual
terminal heat and positive measured A strictly increasing with nu at
each tone. Require |A/A_exact-1|<=0.04, |A/(nu slope)-1|<=0.06,
|1-R-T-A|<=0.02 and |left_net-T-A|<=0.02 for each. Also require
|R-R_exact|<=0.02 and |T/T_exact-1|<=0.05. No total heat fit.

    omega      slope        A256        A512        A1024
    .318332   4.5158835369 .0175134763 .0087883791 .0044021120
    .435702   6.4810455543 .0250078772 .0125808804 .0063097638
    .754034   7.6298001291 .0293122110 .0147783244 .0074199807
    .965094   5.7881735675 .0223103416 .0112297305 .0056336430

For both tables use the unrounded following forecasts. z=exp(-i w),
k=2 asin(2 sin(w/2)), cutoff 2 asin(1/4). Starting with unit amplitude
at the last site of the slab and exp(i k) to its right, propagate L
steps to the left using Y_left=C Y-Y_right with

    C=2+4(z-1)^2/z+(1-nu/2)(z-1)/(z-1+nu).

At the vacuum site before the slab and the next site resolve I exp(i k x)
and O exp(-i k x) with origin at the vacuum site. R=|O/I|², T=1/|I|²,
A_exact=1-R-T. The slope is 0.5 cot(w/2)/sin(k) times the sum of cold
|Y/I|² over the slab. The real-frequency plane-wave prediction is an
approximation for these finite, tapered records, particularly for weak
tones and evanescent transmission.

C and H are separate conjunctions with shared integrity and incident/null
controls. Overall PASS requires both, plus the tests of the new code
passing and at least eight distinct behavioural mutants rejected by real
assertions. All misses count. No refitting on an apparently clean band.
This tests a dilute row-symmetric Grover preparation and toy relaxation.
It does not test a point orbit, persistent feedback, or thermal equilibrium.
