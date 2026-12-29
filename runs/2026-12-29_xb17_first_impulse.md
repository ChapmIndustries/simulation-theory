# XB-17 | When the first impulse arrives and why its value changes

[Registration](2026-12-29_xb17_first_impulse_REGISTRATION.md) ·
[Predictor](../src/simtheory/first_impulse.py) ·
[Replay](../experiments/xb17_first_impulse.py) ·
[Tests](../tests/test_xb17_first_impulse.py) ·
[XB-16](2026-12-29_xb16_momentum_ledger.md)

Registration SHA-256 `c93bdeeb92e83a1a68ffbf989441869e219cd39f719bdf4973aeae978f7037ca`.
Base d17d6736d990cbc0e51366a867e35a068f46c80a. RD, 2026-12-29.

**PASS.** The first signed boundary impulse arrived at R+2 in all
48 charged rows. Both components matched exactly. The old common-value
rule missed all 16 live and frozen comparisons at the four original
radii. The time prediction in XB-16 was already correct. Moving the
charge on stroke three changes one factor of the stress product at
that same time.

## Scope and prior information

This is a re-prediction of published histories. XB-16 provided the even
radii, pulse numerators, rounded differences and a formula using measured
third current. Those comparisons are replications. We locked exact
rational shifts from settings alone, together with four additional
radii, before running the histories. The extra cuts sample the same
deterministic waves. They are neither independent trials nor new launch
conditions. XB-16's recorded group-2 miss remains a miss.

## From the motion to the prediction

Take the first two pivot currents (u,v)=(1,-11)/244 and
(a,d)=(181,-649)/14884. The particle momentum after two transitions
is the negative of the field momentum. The first displacement is
therefore toward negative x and y. In units of 2^-24 the deposit grid
reads (-12,-24) for Q=4 and (-3,-6) for Q=8. Write the corresponding
positive fractions of a cell as A,B. A factor of four in these fractions
comes from the moving mass 16Q².

The first two turns give a complex direction proportional to (60,11).
Multiply by (45056,h3) as complex numbers to get (c,b). The third
east and north heads are (U,V)=(b²,-cb)/(2(c²+b²)). Live4 uses 4095
for h3. Frozen4, live8 and frozen8 use 4096. Pulse releases and both
heads vanish. The predictor changes the pivot currents first. Then it
moves each signed charge w by sending -Aw west on the oriented x link,
and -ABw and -(1-A)Bw south on the two oriented y links. This predicts
the full signed third current before measuring it.

The magnetic recurrence is

    B(t+1) = (I + sum of four axial shifts/4) B(t) - B(t-1) + curl J(t)/4.

The outer face first receives the front from B(2). The inner face in its pressure product is one site nearer the
source. The displaced third current reaches that inner face on the same
transition. For h=curl J3 the terms at (-2,0),(1,0),(1,-1) are
(-ABV,0,B(1-A)U). Exchanging axes reverses the curl sign and gives
(0,0,AV). Substitution in the XB-16 surface formula yields

    16^R Phi_first =
        (-2233-549R, -16511-6039R)/3631696
        + (2B[u(1-A)U-vAV], 2vAV).

The first line is the pulse. The second is independent of R after
scaling. The leading electric input is likewise common,
(-12,-132)/59536 after scaling. Only the magnetic pressure changes here.
The measured J3 is used for verification only. Tail bounds on all later
currents were met. An origin at coordinate 1 on stroke four or 2 on
stroke five is at least one propagation step too late for the inner
product. No later stroke can arrive sooner.

## Row decisions

Each charged cell gives the observed t and the joint verdict for time,
exact vector, electric/magnetic split and size. The column heading
gives R and predicted t. A dash means predicted and observed absence
through t=13, requiring both neutral flux parts to vanish throughout.
All cuts are fixed [-R,R)² squares. Positive flux means input, in q²
units. The detection rule is the first nonzero signed vector, with no
threshold.

| History | R4 / 6 | R6 / 8 | R8 / 10 | R10 / 12 |
|---|---|---|---|---|
| pulse4 | 6 HIT | 8 HIT | 10 HIT | 12 HIT |
| pulse8 | 6 HIT | 8 HIT | 10 HIT | 12 HIT |
| live4 | 6 HIT | 8 HIT | 10 HIT | 12 HIT |
| live8 | 6 HIT | 8 HIT | 10 HIT | 12 HIT |
| frozen4 | 6 HIT | 8 HIT | 10 HIT | 12 HIT |
| frozen8 | 6 HIT | 8 HIT | 10 HIT | 12 HIT |
| neutral4 | – HIT | – HIT | – HIT | – HIT |
| neutral8 | – HIT | – HIT | – HIT | – HIT |

| History | R5 / 7 | R7 / 9 | R9 / 11 | R11 / 13 |
|---|---|---|---|---|
| pulse4 | 7 HIT | 9 HIT | 11 HIT | 13 HIT |
| pulse8 | 7 HIT | 9 HIT | 11 HIT | 13 HIT |
| live4 | 7 HIT | 9 HIT | 11 HIT | 13 HIT |
| live8 | 7 HIT | 9 HIT | 11 HIT | 13 HIT |
| frozen4 | 7 HIT | 9 HIT | 11 HIT | 13 HIT |
| frozen8 | 7 HIT | 9 HIT | 11 HIT | 13 HIT |
| neutral4 | – HIT | – HIT | – HIT | – HIT |
| neutral8 | – HIT | – HIT | – HIT | – HIT |

The residual observed minus predicted was (0,0) on every charged row.
The [locked numerator and shift tables](2026-12-29_xb17_first_impulse_REGISTRATION.md)
therefore give the exact measured vectors as well. For example at R=4
the scaled pulse was (-4429,-40667)/3631696. Live4 added exactly
(1728682962149571627/4086554612888189377055817728,
16257874400955/1948621088451475800064). Omitting the shift scores
8/24 originally and 16/48 overall, with hits only for pulse.

All 104 direct field audits and 104 source checks passed. The 832
cut transitions had exactly zero kick error, field error, routing
and combined remainder. The original observer and evolution law are
unchanged. Only integer and rational values enter the decisions.

## Supplemental check after scoring

We separately drove a zero 35×35 mesh with the three predicted currents,
then kept current zero and left any residual charge in place. A second
calculation concentrated the third current on its two pivot links,
preserving its component sums. Both omit subsequent currents. We
checked a quiet guard and computed negative exterior field momentum
directly from the staggered density, without the stress observer.
This quantity is the first net input when prior exterior momentum
vanishes. Both versions had zero exterior momentum before R+2.
All 48 moving-source results matched the full calculation. All 48
centred results matched the pulse expression, changing 32 values and
zero times. These prescribed-current calculations isolate the mechanism.
They do not represent extra closed particle trajectories or change the
registered decision.

## Reproduce from the repository root

    PYTHONPATH=src python -m experiments.xb17_first_impulse
    python -m pytest -q tests/test_momentum_ledger.py tests/test_xb17_first_impulse.py

The runner prints both exact scaled vectors, timing, equality, split,
band, common-value comparison and joint verdict per row. A MISS under
common is expected for each live and frozen radius. On the recorded
environment the first and final full replay stdout streams both hash to
`7de569f070249fe5f022f341df9f5635a5314a13f455eb09b1875aa4e8afda99`.
