# XB-13 | Can a bound quantum walk spend its own energy?

NA, 2026-12-28. Base 852717b4d4b0bf05739ad3aeabf5baddc81f8b31.
Freeze these bytes locally and give SHA-256 in chat before evaluating
any prediction, new step, control, test or mutant. No external timestamp.
Implementation follows. Pin the plan at runner entry, print and hash the
numerical forecast before evolution. Existing XB-7 through XB-12 results
including the failed second XB-12 recoil prediction are known. No pilot.
Report implementation errors and identical-input restarts. No changes to
the model, launch, window, thresholds or readout after the freeze.

## New matter, not a relabelled Grover observable

Use a confined walk on the centre and its east and north neighbours.
The centre has two orthogonal channels. Each mixes with one leaf. A
single normalized state has integer coordinates (a,b,c,d)=(2,0,1,-1)
for amplitudes (a,b,(1+i)c,(1+i)d)/sqrt(D), D=8 in that order
(centre X, east, centre Y, north). Leaf probabilities p=(b²,2d²)/D.
The fixed background cancels the launch distribution. Cold Yee field.
Unit g=1/256. Actual mobile charge g unless switched off. Energy unit g².
Initial internal mechanical energy k=1 in these units, support zero.
For each of n=11 and 14 the guide sets the unloaded angle 2 atan(1/n).
Every tick round 256 k to nearest integer, halves up, h. Apply the
same rotation to each pair, proportional to [[256n,-h],[h,256n]].
Common positive integer factors cancel. At k=0 it stops. This is
unitary at fixed k. A return of the normalized state need not return k.

Deposit the two signed Born transfers g(p'-p) at the common tail and
take one XB-9g step b'=b-CE/4, E'=E+C* b'-J with the same definitions
of C and C* as XB-12. Update g² k locally by W=J·(E+E')/2 on these
two edges. No other energy source. Reject an overdraw. Keep the guide
fixed and allow immobile constraints to take impulse at zero work.
Track doubled momentum as in XB-12 with packet momentum
2 g² (p'-p), initially zero. Whole-grid values are passive checks.
No phenomenological damping, Green function or forecast in the step.

## Weak window and controls

Score transitions 1 through 240 at each n, no drive or coast before or
after. Infinite zero exterior, or equivalent centred box with half-width
at least 244 (maximum launch extent one plus 240 plus two guard cells).
Use signed outward XB-9g fluences through squares R=8 and 16. No source
on either cut. Account separately for exterior and interior energy on
every step, including annular storage. Check by direct whole-grid shadow
and field momentum at multiples of 40 including the endpoint. Require
exact norm, charge continuity, Gauss law, zero net b, Faraday and Ampere,
nonnegative balances, work and joint energy and impulse closure every
tick, using exact identities between direct checks. Require 0 < turn <=
pi/16 (unloaded n=11,14 both below the smallest XB-8b guide angle),
2H <= 1/10000 in physical units throughout, including the new controls.
H is the staggered excess energy. This is a low-angle window chosen
here in response to TM, not a conversion between two different guides.
TQ motivates the full guard and smooth weights. No exponent or narrow
spectral leakage test. No extrapolation to high fields.

At both n run all 240 ticks of each control. Neutral removes charge
and background. Frozen retains actual charged transfers but clamps
E,b to zero with a coincident cancelling current and charge. Demand
nontrivial frozen mobile current, zero net current in both, zero work,
zero field and exactly unchanged k. Powered supplies an initial one
extra unit at the pivot and routes W to it instead, keeping k=1.
All three must follow the same unloaded spinor exactly. Powered must
build positive final H paid entirely from support. Verify that the
unpowered live spinor, probabilities and current all depart from powered.
As a separate compatibility control, in the old supported Grover
sector (no new register) call the unchanged XB-9 ON law in frame A,
q=16,32, L=96, 124 steps. Require both exact ledger hashes over 125
heights, respectively
9180e0ae7c07bd54291963ca0ac284538b55d6e92626c1a8bd27d3b6ae2b8f90
and 659629c7fdbe6c0eb59b691090434f146b89b7b5b9e7bd20f27904a1350ef0c8.
This reproduction is outside the weak-window forecast.

## Forecast and decision

Let phi start at zero. The ideal leaf probabilities are
(1-cos phi,1-sin phi)/4. The two link currents in quadrature have
peak A=sin(w/2)/2 in units g at constant angular frequency w. Use
XB-9g below the saddle, F=sin(w)/(4 AGM(1,1-4 sin²(w/2))).
The crossed term integrates to zero. Forecast outgoing energy per
tick P=2 A² F in units g². Cross-check both unloaded powers against
the extended-source shell with 256 panels to 1e-10 relative.

For chirp include the electrostatic energy of displacement
(x,y)=((1-cos phi)/4,-sin phi/4) from launch,
L=(x²+y²)/4+(1/2-1/pi)xy. Use the infinite square-lattice longitudinal
projector. Treat the remaining stored reactive energy and launch
transient as zero. Initialize radiated energy R=0. Predict each turn
w=2 atan(h/(256n)) by rounding 256(1-R-L) as in the rule, then
advance R by P and phi by w. Use binary64 for this prospective
observer only. No trajectory inputs. Print numerical predictions
before the first run. Never substitute observed frequencies.

For length m use normalized weights sin^4(pi(j+1/2)/m), j=0..m-1.
Predict orbit-averaged loss as weighted mean P over all 240 ticks
times g². Compare with the same weighted mean of signed actual
g²(k_old-k_new). No subtraction of near energy from the measurement.
Also report raw endpoint rate, and forecast including the difference
of L as a diagnostic only. Read measured positive turns by atan2 of
cross and dot of successive (1-4p_x,1-4p_y) from the actual charges.
Early and late angular frequencies are weighted means over ticks
1..160 and 81..240 respectively. Drift is late minus early in rad/tick.
Use those exact windows on predicted w too.

Per guide, funding PASS requires completion with no support work,
positive endpoint mechanical loss, positive fluence at BOTH cuts
and observed return to matter (departure from powered as above).
Forecast PASS requires funding PASS, positive weighted rate within
15% relative of the outgoing prediction, both frequencies within 2%
relative of their forecasts, negative predicted AND measured drift
with relative error at most 25% (absolute error / absolute forecast).
Bounds inclusive. Each overall decision is the AND of both guides.
A control, weak-window, forecast validation or invariant failure
invalidates the affected result. Overdraw is funding and forecast FAIL.
Report the decisions separately even if one is negative. Also require
at least 12 individually applied behavioural mutants killed by the
full new test file. A test infrastructure failure is not a kill.
The experiment concerns a bound packet with an extra mechanical
degree of freedom, not a freely translating Grover particle or QED.
