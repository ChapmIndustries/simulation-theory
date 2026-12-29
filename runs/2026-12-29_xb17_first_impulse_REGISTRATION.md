# XB-17 | Moving third stroke and the first boundary impulse

RD, 2026-12-29. Base d17d6736d990cbc0e51366a867e35a068f46c80a.
Hash this complete LF file before simulation, probes or tests. No fitting,
retiming, dropping rows or changing bounds. Use XB15-CIC24-R4096-M16-DRIFT-1
and the unchanged XB-16 observer. This is a registered re-prediction.
The XB-16 note, including the even-radius results, retrospective formula
and rounded offsets, was available. The earlier strict common-value miss
stands. Odd radii below extend that table within the same histories.

## Locked targets

Use unmodified start(Q, mode) for Q in {4,8} and mode in {pulse, live,
frozen, neutral}. Run every transition t=1..13, including after a hit.
Cut fixed face anchors [-R,R)^2 about launch. Units are the ledger's q²,
positive means net input. Use the transition ending at t and signed
Phi = Balance.flux, never a single side, a kick, a magnitude threshold
or a cumulative sum. The first t with either component nonzero counts.

| R | 4 | 6 | 8 | 10 | 5 | 7 | 9 | 11 |
|---|---|---|---|----|---|---|---|----|
| first t in all six charged histories | 6 | 8 | 10 | 12 | 7 | 9 | 11 | 13 |
| pulse x numerator | -4429 | -5527 | -6625 | -7723 | -4978 | -6076 | -7174 | -8272 |
| pulse y numerator | -40667 | -52745 | -64823 | -76901 | -46706 | -58784 | -70862 | -82940 |

Divide the two numerators by 3631696 and add the following exact
history-specific shifts to obtain **16^R times the first impulse**.
Use each pair at every radius. Divide back by 16^R for raw Phi.

| history | dx | dy |
|---|---|---|
| pulse4, pulse8 | 0 | 0 |
| live4 | 1728682962149571627/4086554612888189377055817728 | 16257874400955/1948621088451475800064 |
| frozen4 | 51527106969/121789305406701436928 | 3876477/464589330317312 |
| live8, frozen8 | 206112899481/1948628886507222990848 | 3876477/1858357321269248 |

For every charged first arrival, also predict the scaled electric input
(-12,-132)/59536, magnetic input equal to the scaled total minus that
electric vector and 1/10000 <= max(abs(scaled components)) <= 1/10.
Both neutral histories have no arrival through 13, both flux parts zero
at all times. These are finite-window controls.

## Predicting the displacement without using a replay

At pivot the first currents are (u,v)=(1,-11)/244 and (a,d)=(181,-649)/14884.
The field momentum at 2 is (660,1331)/3631696. The centre has its negative.
X3=P2/(16 Q²), as the first drift with nonzero P. Write -X3 rounded to
the deposition grid as (A,B). In units of 1/2^24 predict (12,24) for Q=4
and (3,6) for Q=8, including pulse. The live rotation bins follow from
H1=1/976 and H2=((u+a)^2+(v+d)^2)/2 - ((2u-v)a+(2v-u)d)/8,
T2=|P2|²/(32 Q²). Round 4096 times (1-(H+T)/Q²) to nearest for the
next turn. h1=h2=4096. Predict h3=4095 in live4, 4096 in live8 and both
frozen rows, -1 at pulse release. For continued rotation put

    c = 60*45056 - 11*h3,  b = 11*45056 + 60*h3
    U = b²/[2(c²+b²)],  V = -cb/[2(c²+b²)].

These are the new east and north head charges. Use U=V=0 for pulse.
With old heads (u+a,v+d), change the two pivot links first. Move the
three new signed charges (-U-V,U,V) from (0,0),(1,0),(0,1) west by
fraction A then south by fraction B, splitting the south links between
the old and west columns. Predict the entire J3 this way. For h=curl J3
the x profiles at (-2,0),(1,0),(1,-1) are (-ABV,0,B(1-A)U).
The y profiles use minus the transpose, giving (0,0,AV).
The XB-16 front expansion therefore gives

    16^R Phi = (-2233-549R, -16511-6039R)/3631696
               + (2B[u(1-A)U-vAV], 2vAV).

Outer B comes from J1. The adjacent factor already includes J3 with
two fewer propagation steps. Require current tails at t=4 in [-1,1]^2
and t=5..13 in [-1,2]^2. Later currents then cannot reach those factors
at the registered time. Zeroing A,B predicts the pulse value for all
charged histories. Score that fixed comparator separately, expecting 16
matches and 32 misses in 48, including 8 matches and 16 misses in the
24 original comparisons. It changes no production trajectory.

## Decisions

Report every row with predicted and observed first time and exact vector
comparison. Timing requires all earlier totals exactly zero. A missing
charged event is a miss. The strict value test requires the exact pair at
the first arrival. Score the split and original size band separately.
A charged row passes only with all four gates. Require the neutral rule
on every neutral row. Require all rows, comparator counts, charged source
predictions and support checks for overall success. Never use measured
J3, bins, X or pulse as prediction inputs. Check each transition with
the direct field audit and at each cut require zero kick error, field
error, routing and combined remainder. Any audit failure invalidates
a pass. Use integer or Fraction comparisons throughout. Budget 7200 CPU
seconds for RD. No inference about other launches or a continuum law.
