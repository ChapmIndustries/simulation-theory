# XB-14 | What crosses a distant cut of the massive walker field?

OC, 2026-12-28. Code base 35308bc9fb1bfe4a5ff304c9e76fb4d43beac97a.
Known inputs include XB-9g, XB-12, XB-13, TX and TY. No XB-14 pilot.
Hash these bytes and post the pin before any XB-14 numerical evaluation,
including controls. Print the numerical forecast and its hash before
observations. Local ordering only, no independent timestamp. The unrelated
TX square-solver regression can run separately. Keep all choices below
fixed through any implementation repair. Report repairs, misses and aborts.

## State, cases and horizons

Use XB-13 cold start, guide n=11, g=1/256, initial mechanical K=g².
For each Q=4,8 use charge q=g/Q on walker and opposite initial background,
and dimensionless fields and transfers in units q. Energy units q², hence
initial k=Q². Round 256 k/Q² to nearest halves up for the same coin.
Apply exact local work to k. Keep XB-13 packet impulse in g² and all
other field-related impulse in q². No live support. Evolve 216 ticks each.

Measure squares of faces [-R,R)² for R=2,4,8,12,16,24. Half-width 128,
perfect magnetic reflector outside. A field disturbance reaches at most
one more grid index per full step. Even allowing four stencil/offset cells,
2*128-24-4 > 216. Thus the primary contours and source cannot receive a
return, even at stencil speed. Whole-box totals include the actual wall.
Report signed instantaneous and integrated transport by the XB-13 oriented
Poynting sum, never rectify. Do not count overlapping cuts additively.

In a local prepass at fixed E let z=B-CE/8. Add delta=(a-1)z to B,
book heat 2(1-a²)z² and the opposite change in doubled field impulse
4 delta (R_x E_y,-R_y E_x) to the layer. Then take the normal Yee step.
Use a=1 in vacuum, a=-1 on the exterior faces (B'=-B=0 from cold).
Keep a zero guard. Small boxes use half-width 36 and monitor R through
12. With d=max(|x+1/2|,|y+1/2|)-1/2 on faces, the absorbing case uses
a=1-ceil((d-15)²/25)/32 for 16<=d<36, same reflector outside. No
smearing of charge or current. Use only neighbour passes and exact
integers or rationals. Global sums and real-valued predictions are passive.

Require norm, continuity, Gauss, magnetic sum including injected delta,
stencil identities, nonnegative k, supply, heat and shadow, exact joint
energy and doubled impulse every tick. Test each contour's interior
shadow plus cold cumulative signed transport against total field plus
heat every tick. Check annuli by differences. Recompute whole-grid
shadow and impulse directly at 0,36,...,216 and advance by exact work,
layer and Lorentz identities between checks. Require physical 2H<=1e-4,
positive turn <=pi/16, no clipping, no overdraw. Measure turns by atan2
from successive Born directions. Require for each primary all-tick
max |Delta K|/(turn K_old) <=0.01, plus at least one change of coin
from unloaded, positive final debit and exact zero support work. Also
report the signed window mean debit vs power. Solvency failure is FAIL,
other broken invariants, missing data or failed controls invalidate a pass.

## Predictions without trajectory inputs

Use the unloaded w=2 atan(1/11), c=1/2. Both currents have peak
A=sin(w/2)/2 in q units. Quadrature and inversion remove their integrated
cross term. XB-9g predicts P=2 A² sin(w)/(4 AGM(1,1-4 sin²(w/2))) in
q²/tick. Cross-check with the 256-panel extended-source shell to 1e-10
relative. Use the same P at every cut. Do not substitute measured w.
Forecast physical rates by multiplying by q². At small w, P~w³/32.

Independently forecast the mean interior shadow at all six radii from
the steady outgoing lattice solution including its zero-frequency part.
For Re[phasor exp(-iwt)] let Z=exp(iw), D=4 sin²(w/2),
J=(1-Z)(-1,-i)/4 at the pivot. Use the XB-9g scalar resolvent to solve
(CC* - 4D)B=CJ and E=(C*B-J)/(1-Z). Evaluate the quadratic shadow with
harmonic products replaced by half the real conjugate product, plus the
static electric shadow. For the latter solve the zero-mean lattice Poisson
problem for +1/4 east, -1/4 pivot, by Fourier quadrature. Use 32 then 64
panels in the transformed resolvent and 512 then 1024 sites per side for
Poisson. Require relative agreement of total interior forecasts <=0.001
at all cuts. Use the higher resolutions. These are observer calculations.

Test two storage components. The longitudinal energy on the infinite
plane from the two net leaf charges x,y is L=(x²+y²)/4+(1/2-1/pi)xy.
Forecast its mean as 1/32. Recover x,y by divergence of observed E.
Also square the temporal mean of the measured link E (DC), with shared
edges split equally. The static dipole moment has length 1/4. Its leading
energy outside the square is C/R², C=(pi+2)/(16 pi² *16), from the
angular integral of max(cos²,sin²). Forecast DC annuli [R,2R) as
3C/(4R²) at R=4,8. Their ratio is four. All storage scales as q² at
fixed w. DC and L overlap, and the total interior also contains waves
in transit. No claim that the full interior is purely reactive.

## Windows, tolerances and decisions

Weights b_j count quadruples in {0,...,34}^4 summing to j=0,...,136,
divided by 35^4. This repeated box average suppresses a carrier close
to one turn per 35 samples. Use W_j=137 b_j for tapered fluence.
Source ticks 8..144 inclusive. At each cut use those ticks plus 3R,
a rounded-up slow carrier flight allowance (check both XB-9g axis and
corner delays <=3R). Forecast sum W_j flux =137 P. Also print untapered
signed sums in each such window and complete cold totals as diagnostics.
Use common ticks 80..216 with b for all storage comparisons. No fits.

* Transport PASS per Q needs all six tapered fluences positive, each
  within 5% of forecast, and max/min - 1 <=3% over all six. Require
  the weak and funding conditions above. A raw endpoint is not a gate.
* Storage PASS per Q needs each mean interior within 6% of its forecast,
  mean L within 4%, each DC annulus within 20% of its leading prediction
  and their ratio within 15% of four.
* Require the Q4/Q8 physical ratio within 5% of four for each tapered
  fluence and each mean interior. All relative errors divide by the
  absolute prediction, bounds inclusive. Overall PASS is the conjunction
  for both charges, scaling, valid forecasts and all controls. Report
  distinct verdicts. This tests a finite weak window on a bound packet,
  not an infinite-distance limit or a law for a free particle.

Controls Q=4 for 216 ticks. Neutral (small plain box) must have zero
fields, heat, current and work, constant k. Powered (large box) starts
with Q² additional supply and pays W from that supply alone with k
constant and positive net cost. Both follow the exact unloaded ray.
Also independently reproduce XB-9 ON frame A, size 96, 125 heights
q_old=16,32, the original five-vector decimal LF ledger hashes
9180e0ae7c07bd54291963ca0ac284538b55d6e92626c1a8bd27d3b6ae2b8f90
and 659629c7fdbe6c0eb59b691090434f146b89b7b5b9e7bd20f27904a1350ef0c8.
These are separate original-sector controls. Run live small reflecting
and absorbing boxes. Require identical signed R12 fluxes to large live
through tick 16 exactly, zero mirror heat and positive absorber heat.
For each small box compute RMS of the difference of instantaneous signed
R12 flux from large live over ticks 145..216. Require mirror RMS >0.05 P
and absorber RMS < half mirror RMS. No small-box row enters the forecast.
Require >=12 independently killed behavioural mutants on the XB-14 tests
and kill the TX 1e-10 to 1e-8 square residual mutant separately. Count
test failures only, never import, setup, timeout or syntax errors.
