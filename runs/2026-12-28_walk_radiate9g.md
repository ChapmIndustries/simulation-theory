# XB-9g | Where a point dipole sends its power

**PASS, zero misses under the frozen registration.** Six carriers,
two current histories and three square radii gave 324 power comparisons,
72 complex field comparisons and 36 pairwise total-power comparisons.
All three controls were silent. The largest relative power error was
8.2422e-7, on the north side for W29 at R=208. The limit was 0.001.
The registration SHA-256 is 1947c37f8347e8fb0f65f1cd135b837ad03d2fdf49e08f623cdfe5342a91ec32.

At the lowest sampled frequency, the unit point current radiated
1.315% more than the two-dimensional continuum prediction. At
0.88357 rad/tick it radiated 52.16% more. At the highest carrier,
90.625% of the band edge, it radiated 17.95% less. There is a
low-frequency line-dipole law. Extrapolating its continuum
coefficient across the lattice band fails.

Direction changed as well. At R=208 the east and west sides together
received 17.12% of the point power below the saddle at m=18 and
70.51% above it at m=24. The continuum value is 18.17%. The dipole
stayed on the same x link. The sign of the difference of squared
group velocities is the sign of (u-v)(1-D). Changing branches
reverses which sign of u-v reaches an x-normal side. Near D=1
the group velocities concentrate toward diagonals. The four corner
sectors accounted for 62.13% at m=24, against 40.97% in the continuum.

The walker is an extended coherent source. At m=6 its four sides
each received about one quarter. At m=29 the south side received
50.56%, the north just 3.28%. At this last frequency its total was
56.48% of the continuum value computed from its own distributed
current. The point coefficient alone cannot predict those shares.

## Spectrum at the outer square

P labels the point and W the filtered walker. The suffix m gives
omega=2 pi m/128 in radians per tick. Green-P is predicted lattice
power. Ratio is measured power divided by the continuum value for
that source. Each continuum W link is sampled at its physical midpoint.

|ID|omega|L|Green-P|Measured-P|Measured-P/L|Continuum-P/L|Ratio|
|:---|---:|---:|---:|---:|---:|---:|---:|
|P4|0.1963495|1|0.0497328645|0.0497328645|0.049732864|0.049087385|1.01315|
|P6|0.2945243|1|0.0758751023|0.0758751023|0.075875102|0.073631078|1.03048|
|P12|0.5890486|1|0.168801156|0.168801156|0.16880116|0.14726216|1.14626|
|P18|0.8835729|1|0.336116353|0.336116334|0.33611633|0.22089323|1.52162|
|P24|1.1780972|1|0.420833575|0.420833714|0.42083371|0.29452431|1.42886|
|P29|1.4235342|1|0.291998438|0.291998419|0.29199842|0.35588354|0.820489|
|W4|0.1963495|0.03349214|0.0377298468|0.0377298468|1.1265284|1.1158855|1.00954|
|W6|0.2945243|2.3979597|1.26370252|1.26370252|0.52699072|0.52937605|0.995494|
|W12|0.5890486|0.00041523317|5.38579611e-05|5.38579611e-05|0.12970534|0.11073178|1.17135|
|W18|0.8835729|2.2411167e-05|2.02877599e-06|2.02877604e-06|0.09052523|0.097115863|0.932136|
|W24|1.1780972|6.6151291e-06|1.21995925e-06|1.21995902e-06|0.18441953|0.1707378|1.08013|
|W29|1.4235342|1.0050034e-05|1.47803558e-06|1.47803564e-06|0.14706773|0.26037553|0.564829|

## Measured angular fractions at R=208, percent

ENWS partition the perimeter. Each diagonal takes the adjacent outer
quarter of two sides. Corners gives the sum of the four diagonal
fractions. Adding that sum to the sides would count those edges twice.

|ID|E|N|W|S|NE|NW|SW|SE|Corners|Continuum-corners|
|:---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
|P4|9.1231|40.9159|9.0451|40.9159|10.4353|10.3484|10.3484|10.4353|41.5675|40.9666|
|P6|9.1220|40.9181|9.0419|40.9181|10.6327|10.5444|10.5444|10.6327|42.3543|40.9666|
|P12|9.0766|40.9709|8.9816|40.9709|11.9016|11.8058|11.8058|11.9016|47.4149|40.9666|
|P18|8.6403|41.4415|8.4767|41.4415|15.1717|15.0745|15.0745|15.1717|60.4923|40.9666|
|P24|35.3460|14.7435|35.1670|14.7435|15.5253|15.5412|15.5412|15.5253|62.1330|40.9666|
|P29|27.7895|22.2563|27.6978|22.2563|11.6117|11.5911|11.5911|11.6117|46.4058|40.9666|
|W4|18.8207|43.1566|30.5397|7.4830|14.0683|18.1602|6.3695|2.9708|41.5688|40.9137|
|W6|25.2442|24.2506|24.7847|25.7205|10.4452|10.2768|10.7746|10.9068|42.4033|40.4915|
|W12|21.7264|38.8138|30.9388|8.5210|12.4604|20.9668|5.9924|7.5361|46.9557|40.0442|
|W18|26.4904|7.3655|10.2695|55.8747|11.9204|3.0088|28.9747|14.7144|58.6182|32.0529|
|W24|46.7963|4.1160|9.1932|39.8944|13.6215|1.1356|26.8569|29.3990|71.0129|33.7553|
|W29|38.8465|3.2823|7.3161|50.5552|10.0129|0.6111|20.7895|12.3963|43.8098|25.1171|

## Registered errors

The power column is the largest relative error in any of the nine
powers at any cut. M and B are maximum complex relative L2 errors over
a full perimeter, for the oriented electric endpoint sum and shared
magnetic sum. Radius compares measured total powers with the inner
value as denominator. Every entry has a 0.001 ceiling.

|ID|Power|M|B|Radius|
|:---|---:|---:|---:|---:|
|P4|1.554e-15|1.663e-14|1.737e-14|1.998e-15|
|P6|6.661e-16|1.966e-14|1.998e-14|4.441e-16|
|P12|2.776e-15|8.528e-15|8.692e-15|1.665e-15|
|P18|6.651e-08|1.141e-07|6.238e-08|6.246e-08|
|P24|4.827e-07|4.836e-07|9.75e-07|4.17e-07|
|P29|2.571e-07|2.204e-06|1.29e-06|1.855e-07|
|W4|5.551e-15|1.884e-14|2.163e-14|1.11e-15|
|W6|1.11e-15|1.944e-14|1.977e-14|3.331e-16|
|W12|5.862e-14|2.241e-14|2.339e-14|4.441e-16|
|W18|5.515e-08|9.105e-08|5.344e-08|2.778e-08|
|W24|3.47e-07|6.02e-07|1.216e-06|2.903e-07|
|W29|8.242e-07|2.407e-06|1.437e-06|1.054e-07|

The largest quadrature change was 6.44e-15 and the largest point
integral discrepancy against the elliptic formula was 1.00e-15
(limit 1e-7 each). The plateau current differed from the analytic
input phasor by at most 3.88e-13 in relative norm (limit 1e-10).
All drives were nonzero. All predicted and measured powers were
positive. Unfiltered W fluences at tick 768 in increasing radius
were 0.08729706760686, 0.08729693477860 and 0.08729661453104.
They reproduce the published 9f unit values within 3.61e-11
relative (limit 1e-8). This checks the same 9f observable before
tone filtering. Neither the point impulse nor unfiltered W is the
continuous power observable.

## Matched observation ticks

Each range is inclusive. The same 512 retarded ticks after the slower
of the centre-to-axis and centre-to-corner carrier flights were used
at each cut. This addresses the startup problem in Gemini TS, section
2 of [the PR 125 review](../docs/reviews/REVIEW_PR125_Gemini_TS_2026-12-28.md).
The final window ends 21 ticks before the simulation stops.

|m|R144|R176|R208|
|:---|---:|---:|---:|
|4|699–1210|790–1301|881–1392|
|6|701–1212|793–1304|884–1395|
|12|717–1228|812–1323|907–1418|
|18|792–1303|903–1414|1015–1526|
|24|917–1428|1057–1568|1196–1707|
|29|1095–1606|1274–1785|1452–1963|

## What the two sources mean

A unit x link emits into a two-dimensional vacuum. Power here is energy
per tick per unit length in the suppressed dimension, in the 9f
staggered energy convention. The reference P/L uses a peak phasor with
L = sum_links |Jhat|². Divide by the summed mean square current instead
and every P/L doubles. For W, L includes the cross terms in time on a
link. It has no interference terms between different links. The emitted
field does have those terms, so the two normalized curves need not agree.

The independent variable is the carrier of a local impressed drive.
Each W link replays its actual 79 tapered signed crossings with the
same six causal filters used on the point impulse. No rescaling by a
fitted charge, centre-of-mass surrogate or cropping. W at the second
carrier has L near 2.398. At the fifth L is only about 6.62e-6. A
comparison of unnormalized powers alone would mainly see this spectral
contrast. There is only one native trajectory and no new orbital law.
The source supplies work. These results do not measure damping.

## How the forecast was made

See [the frozen derivation](2026-12-28_walk_radiate9g_REGISTRATION.md).
The Fourier solver used the source alone. It selects the outgoing root
and the decaying branch, retains evanescent contributions and integrates
on the actual square edges. Each signed edge uses the product of the
two time-staggered fields. At a finite radius even the point source
can have slightly unequal E and W because an x link is centred half a
cell to the east. The quadrature used 16 Gauss points per panel with
96 then 192 panels on each transformed interval of each sign. The
second resolution supplies every forecast. The independent point law
uses the arithmetic-geometric mean.

In the continuum comparison a line current along x has the sin²(theta)
pattern and mean power omega/4 per unit squared peak current with c=1/2.
A fixed dipole moment has current amplitude omega times that moment.
Its power therefore goes as omega³ in two dimensions. With
D=4 sin²(omega/2), the lattice replaces omega/4 by
sin(omega) K(D(2-D))/(2 pi), with K in the parameter convention.
Expansion at small omega gives a ratio 1 + omega²/3 + O(omega⁴).
The square dispersion saddle at pi/3 is logarithmically singular in
the ideal infinite steady point calculation. On approach to pi/2 from
below the power tends to 1/4. Above the band propagating power vanishes.
The six rows sample both sides of the saddle, neither singular point
nor an above-band drive. The edge and singular limits are analytic.

For the density-of-states step, the square-lattice tight-binding variable
2(cos kx+cos ky) equals 4(1-s) here. The Jacobian is four. See also
E. Kogan and G. Gumbs, “Green’s functions and DOS for some 2D lattices”,
[arXiv:2008.05544](https://arxiv.org/abs/2008.05544), square lattice
section, Eqs. (2) and (12). For the modulus convention take the square root of the parameter above.
The receiver normalization and source weights follow from the local
work identity in the registration.

## Independent direction check after registration

As a diagnostic, integrate the transverse work shell directly. Put
d=min(D,2-D), x=d sin²(q), y=d-x for 0<q<pi/2. Use u=x, v=y below
the saddle and u=1-x, v=1-y above. Sum the four sign choices of
k_i=±2 asin(sqrt(u_i)). For each sign the weight is

    sin(omega) dq |C J(k)|² / [4 pi sqrt((1-x)(1-y)) 4D].

The outgoing velocity is parallel to (sin kx,sin ky). Its larger
absolute component selects the side and a minor-to-major ratio of
at least 1/2 selects a corner. Split the integral at these transitions
and double Gauss order from 96 to 192. No spatial Green function or
observed fields enter these infinite-distance predictions.

The largest relative total difference from the R=208 Green integral
was 1.47e-14. The largest individual angular fraction difference was
0.002623 of total power (W24). This finite-distance effect would matter
for the 0.001 test. The registered comparator is the actual finite cut.
The shell calculation was added after the forecasts and is descriptive
only. It has no vote in the verdict.

## Time-domain calculation and checks

Half-width 2304 exceeds 213+1984+4=2201. The 9f native source has
8+79+2=89 < 96. Each observer integrates charge by continuity. The
driven steps use the original local first-order update and check work,
Gauss, zero net b, reconstruction and empty guards. The source-free
stencil for b uses the full four-neighbour halo. The last current at
n acts on E_n and therefore on b_(n+1), which is computed before the
homogeneous coast. A cold exterior by induction justifies skipping
early detector reads. The cut accumulator sums actual b values into A
and reconstructs the two tangential electric endpoints. Integer dot
products supply the independent unfiltered fluences.

For free propagation each signed numerator at tick t has magnitude
less than (1+floor(sqrt(ceil(2 H d²)))) 4^t. This and a sign bit set
the active 64-bit limb count. Each growth sign-extends the two slices
over the reading region. The kernel checks the high carry with signed
input corrections at every update. Forward bounds are |coordinate|
within t+10 and L1 distance at most n+20+t. The final detector square
with halo fits half-width 210 and L1 radius 420. Expanding these latter
bounds by one per backward tick contains every required read. The
retained intersection uses no incoming boundary values.

Delay-copy superposition is exact for this linear, initially empty
problem. The basis and rational filters define every driven state.
Only readouts are converted to binary64. For speed the observation
contracts the tone against the retarded lock weights first, then
applies the resulting coefficients to the field traces. This is a
change of summation order for the two linear operations. The flux
product comes last. It measures carrier power. The gates make
no assumption about equal startup fluences or a frequency-independent
time of flight.

Controls used the unmodified static and longitudinal 9f certificates
and a separate cold fixed point. Static H was 7996375/4294967296
and peak |E_i|/2 was 159/131072. The longitudinal drive left H=1/131072.
All three gave exactly zero outgoing flux and zero magnetic field.
No magnetic field can be hidden by cancellation between edges here.

## Tests and audit trail

Fourteen new tests passed. The independent 92-tick mixed-sign fixture
compares every retained M and B value against first-order Yee evolution
and compares integrated flux with the original side functional. A second
fixture actually drives the rational high tone on a link and compares
its probes against causal field superposition. Both use the original
field convention. The clean test run precedes the substitutions.

All 16 single substitutions produced their targeted test failure.
M01 weakens the margin, M02 turns the source, M03 changes the shutter,
M04–05 change the retarded clock, M06 misassigns a corner, M07 removes
complex conjugation, M08 selects the incoming root, M09 doubles the
continuum, M10–11 change shared b or the old E weight, M12 reverses
the lag convention, M13 loosens scoring, M14 reverses the last kick,
M15 swaps the west faces and M16 replaces sin(omega) with omega.
The handoff includes the raw unified diffs and pytest failures.
As a supplemental audit, the compiled parallel kernel agreed with
Python integers on all 8,836 cells per case, including skipped and
guard cells, at 2, 9, 17, 33, 63, 68 and 69 active limbs. Explicit
time convolution and the contracted lock agreed on all point-source
cardinal pairs to relative vector error below 1.8e-15. These are
targeted checks. The full repository suite was outside this run.

The brief is at 36c67021dc7a7ae32cc0e6fa798d8126e9300843. Its
specified experimental base is d80a725f70b677b88fd145154842c205e461af36.
The GitHub connector provided the pinned files directly. All 13 local
input blobs matched their Git object IDs. No clone was attempted.
The local registration digest records order without external timestamp
certification. The forecast and observation hashes bind the measured
files in this run. Portable reruns should use the hashes they produce
for the binary64 diagnostic files. No existing source, registration,
hardware helper or remote repository was changed.

## Reproduction

Use Linux little-endian, Python 3.12.16, NumPy 2.3.5, pytest 9.2.0,
g++ with C++17 and OpenMP. The time-domain kernel is local to this
experiment. No extra Python dependency. Run the large receivers in
sequence, with fresh output paths. The two packed integer buffers
alone require up to about 5.4 GB of virtual address space.

~~~bash
export PYTHONPATH=src:. PYTHONHASHSEED=0 PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 LC_ALL=C.UTF-8
export OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1 OMP_NUM_THREADS=1
sha256sum runs/2026-12-28_walk_radiate9g_REGISTRATION.md
python3 -u -m simtheory.far_source walker.bin
g++ -O3 -march=native -std=c++17 -fopenmp -fPIC -shared src/simtheory/yee_coast.cpp -o coast.so
python3 -u -m experiments.walk_radiate9g forecast walker.bin green.npz
G=$(sha256sum green.npz | cut -d' ' -f1)
OMP_NUM_THREADS=8 python3 -u -m experiments.walk_radiate9g measure P walker.bin coast.so green.npz "$G" point.npz
OMP_NUM_THREADS=8 python3 -u -m experiments.walk_radiate9g measure W walker.bin coast.so green.npz "$G" walk.npz
P=$(sha256sum point.npz | cut -d' ' -f1)
W=$(sha256sum walk.npz | cut -d' ' -f1)
python3 -u -m experiments.walk_radiate9g score green.npz "$G" point.npz walk.npz "$P" "$W"
python3 -m pytest -q --tb=short tests/test_far_spectrum.py
python3 -m experiments.walk_radiate9g_rays walker.bin green.npz
for m in M{01..16}
do
    python3 -m experiments.walk_radiate9g_mutants "$m"
done
~~~

Expect one pytest failure and status 1 for each intentional fault.
Use a shell that continues through those expected failures. The clean
score returns 0 for PASS and 1 for FAIL.

## Continuum angular fractions, percent

The continuum columns below use the same angular sectors in the
infinite-distance limit, including both orientation and interference.

|ID|E|N|W|S|NE|NW|SW|SE|
|:---|---:|---:|---:|---:|---:|---:|---:|---:|
|P4|9.0845|40.9155|9.0845|40.9155|10.2416|10.2416|10.2416|10.2416|
|P6|9.0845|40.9155|9.0845|40.9155|10.2416|10.2416|10.2416|10.2416|
|P12|9.0845|40.9155|9.0845|40.9155|10.2416|10.2416|10.2416|10.2416|
|P18|9.0845|40.9155|9.0845|40.9155|10.2416|10.2416|10.2416|10.2416|
|P24|9.0845|40.9155|9.0845|40.9155|10.2416|10.2416|10.2416|10.2416|
|P29|9.0845|40.9155|9.0845|40.9155|10.2416|10.2416|10.2416|10.2416|
|W4|18.7593|43.0889|30.5991|7.5527|13.8027|17.8859|6.3120|2.9130|
|W6|25.2433|24.2625|24.7861|25.7081|9.9770|9.8157|10.2860|10.4128|
|W12|20.6319|39.4176|31.2696|8.6808|10.2773|18.7651|4.9798|6.0221|
|W18|36.4558|19.5421|7.2120|36.7900|11.6685|2.4764|10.3262|7.5818|
|W24|38.0596|25.3467|27.6246|8.9692|10.0351|1.7924|3.6901|18.2377|
|W29|17.0992|28.2091|39.8971|14.7945|7.1861|1.5974|11.1366|5.1970|

## Measured power at all three radii

Absolute signed carrier power in the 9f convention, rounded after
the decision. Max-rel covers the total, every side and every corner
in that row. Full predictions and measurements are in the handoff
command streams 08 and 33, in identical order.

|ID|R|Total|E|N|W|S|NE|NW|SW|SE|Max-rel|
|:---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
|P4|144|0.049732864|0.0045458605|0.020348601|0.0044898014|0.020348601|0.0051993376|0.0051369531|0.0051369531|0.0051993376|1.55e-15|
|P4|176|0.049732864|0.0045407315|0.020348634|0.0044948648|0.020348634|0.0051936842|0.0051426417|0.0051426417|0.0051936842|4.44e-16|
|P4|208|0.049732864|0.0045371845|0.020348653|0.004498374|0.020348653|0.0051897682|0.005146578|0.005146578|0.0051897682|1.55e-15|
|P6|144|0.075875102|0.006934881|0.031046553|0.0068471151|0.031046553|0.0080824198|0.0079856602|0.0079856602|0.0080824198|4.44e-16|
|P6|176|0.075875102|0.0069268497|0.031046606|0.0068550409|0.031046606|0.0080736536|0.0079944857|0.0079944857|0.0080736536|4.44e-16|
|P6|208|0.075875102|0.0069212957|0.031046636|0.0068605342|0.031046636|0.0080675811|0.0080005924|0.0080005924|0.0080675811|6.66e-16|
|P12|144|0.16880116|0.015357261|0.069159093|0.015125708|0.069159093|0.020125805|0.019892323|0.019892323|0.020125805|7.77e-16|
|P12|176|0.16880116|0.015336045|0.06915926|0.015146591|0.06915926|0.020104675|0.019913644|0.019913644|0.020104675|2e-15|
|P12|208|0.16880116|0.015321376|0.069159356|0.015161068|0.069159356|0.020090035|0.019928393|0.019928393|0.020090035|2.78e-15|
|P18|144|0.33611635|0.029165507|0.13928993|0.02837099|0.13928993|0.051066821|0.050594922|0.050594922|0.051066821|8.68e-09|
|P18|176|0.33611635|0.029092221|0.139291|0.028442126|0.139291|0.051024088|0.050637992|0.050637992|0.051024088|5.56e-09|
|P18|208|0.33611633|0.029041604|0.13929161|0.028491506|0.13929161|0.050994484|0.050667789|0.050667789|0.050994484|6.65e-08|
|P24|144|0.42083355|0.14891354|0.062047109|0.14782579|0.062047109|0.065320493|0.065417268|0.065417268|0.065320493|8.65e-08|
|P24|176|0.42083354|0.14881569|0.062046092|0.14792566|0.062046092|0.065329489|0.065408667|0.065408667|0.065329489|1.42e-07|
|P24|208|0.42083371|0.1487479|0.062045519|0.14799478|0.062045519|0.065335693|0.065402689|0.065402689|0.065335693|4.83e-07|
|P29|144|0.29199844|0.081204474|0.064988163|0.08081764|0.064988163|0.033919222|0.033832354|0.033832354|0.033919222|2.69e-08|
|P29|176|0.29199847|0.081169363|0.064988125|0.08085286|0.064988125|0.033911491|0.033840418|0.033840418|0.033911491|2.57e-07|
|P29|208|0.29199842|0.081145033|0.064988085|0.080877216|0.064988085|0.033906103|0.033845959|0.033845959|0.033906103|2.38e-07|
|W4|144|0.037729847|0.0071137018|0.016287059|0.011509847|0.0028192393|0.0053145691|0.0068482952|0.0023964496|0.0011242944|5.55e-15|
|W4|176|0.037729847|0.0071062013|0.016284624|0.011517368|0.002821653|0.0053106614|0.0068503766|0.0024004322|0.0011222779|3.11e-15|
|W4|208|0.037729847|0.0071010104|0.016282933|0.011522574|0.0028233293|0.0053079499|0.0068518088|0.0024031886|0.0011208833|1.55e-15|
|W6|144|1.2637025|0.3189992|0.30645224|0.31321672|0.32503436|0.13198681|0.12986964|0.13616353|0.13782374|1.11e-15|
|W6|176|1.2637025|0.31900655|0.30645427|0.31320984|0.32503187|0.13199245|0.12986882|0.1361607|0.13782707|1.11e-15|
|W6|208|1.2637025|0.31901163|0.30645567|0.31320508|0.32503015|0.13199619|0.12986809|0.13615857|0.13782921|1.11e-15|
|W12|144|5.3857961e-05|1.1693611e-05|2.0911781e-05|1.6647193e-05|4.6053769e-06|6.7179956e-06|1.1288585e-05|3.2195968e-06|4.0650434e-06|5.82e-14|
|W12|176|5.3857961e-05|1.1698208e-05|2.0907383e-05|1.6656532e-05|4.5958384e-06|6.7138118e-06|1.1290794e-05|3.2242107e-06|4.0613459e-06|5.84e-14|
|W12|208|5.3857961e-05|1.1701403e-05|2.0904331e-05|1.6662988e-05|4.5892392e-06|6.7109068e-06|1.1292311e-05|3.2274037e-06|4.0587646e-06|5.86e-14|
|W18|144|2.028776e-06|5.3630071e-07|1.5078632e-07|2.0938942e-07|1.1322995e-06|2.4261726e-07|6.0789092e-08|5.8678515e-07|2.9736446e-07|6.07e-09|
|W18|176|2.028776e-06|5.3697183e-07|1.4998412e-07|2.087635e-07|1.1330565e-06|2.421602e-07|6.0938557e-08|5.8740653e-07|2.980515e-07|7.19e-09|
|W18|208|2.028776e-06|5.3743024e-07|1.4942888e-07|2.0834512e-07|1.1335718e-06|2.4183791e-07|6.1041869e-08|5.8783125e-07|2.9852145e-07|5.51e-08|
|W24|144|1.2199593e-06|5.7218394e-07|4.8831179e-08|1.122637e-07|4.8668051e-07|1.6669954e-07|1.3873409e-08|3.2828793e-07|3.5952619e-07|1.07e-07|
|W24|176|1.2199594e-06|5.7142179e-07|4.9644661e-08|1.1219528e-07|4.8669763e-07|1.6639037e-07|1.3862034e-08|3.2790771e-07|3.5901399e-07|1.86e-07|
|W24|208|1.219959e-06|5.7089622e-07|5.021379e-08|1.1215384e-07|4.8669517e-07|1.6617634e-07|1.3853978e-08|3.2764318e-07|3.5865533e-07|3.47e-07|
|W29|144|1.4780356e-06|5.7313027e-07|4.828066e-08|1.0880104e-07|7.4782359e-07|1.4729366e-07|8.9927609e-09|3.0813288e-07|1.8318681e-07|2.21e-07|
|W29|176|1.4780355e-06|5.73742e-07|4.8417509e-08|1.084056e-07|7.4747038e-07|1.4770818e-07|9.0162295e-09|3.0762832e-07|1.8321242e-07|5.47e-07|
|W29|208|1.4780356e-06|5.741644e-07|4.8513522e-08|1.0813415e-07|7.4722357e-07|1.4799435e-07|9.0325394e-09|3.0727647e-07|1.8322138e-07|8.24e-07|

## Run identifiers

    native ledger 0..79  51db3cebe1bc7aa8bd21e73275c76af178ed69b81179e07da77d492e21b652f8
    source checkpoint    f665da6c17e1484d90c0046ce6766c2c032b4b47e9dad4b77e1cfc90ac3181b1
    forecast             b3982197ba707c91aa32afe240007187dafe813404c16bfe5da37ec5bb25e963
    P observations       cd7384c46bea467f3fe1bd9c359f271cff16cc1f68be8bdd8723d4b8b0858ebd
    W observations       7777e3d9dbef8a5be1bd4ac1d139cf70751ef513cc1b62c2e33aefb7e170199b
