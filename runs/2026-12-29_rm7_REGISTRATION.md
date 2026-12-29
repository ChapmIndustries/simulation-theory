# RM-7 | Does staged local cooling put most oxygen in water?

RA, 2026-12-29. Base d17d6736d990cbc0e51366a867e35a068f46c80a.
Seal this file with SHA-256 before evaluating the forecast or running
RM-7. Seal the exact extended forecast JSON before starting either MD
run. The driver must check both hashes. These are local commitments,
without a third-party timestamp. No tuning or selection on RM-7 output.

## Forecast before MD

Use the RM-5 labelled disjoint-cluster approximation at 1500 K with
256 H, 128 O, V = 24³ Å³ and kB = 8617333262 / 10^14 eV/K.
Retain the HH, OH, OO marked pair integrals, core subtraction and
Mayer shells (10000 midpoint nodes per Å). Use the v0.2 isolated
potential on rounded lattice geometries for marked clusters. Add
strict H-O-O and H-O-O-H paths to strict H-O-H. Require exactly the
indicated bonds, including the inner cut and order >1/2, and no
others. Use multiplicities 1, 2, 2 respectively for water, HO2,
H2O2 per labelled atom set. The two possible hydrogen assignments
on the peroxide oxygens count once each. For s atoms use the relative
integral divided by V^(s−1). Use a finite labelled partition recurrence,
mark expectations by removing the chosen subset and balance singles.
Other element counts are zero by truncation. No fit to trajectory data.

For each trimer use Gauss–Legendre on two bond radii and their cosine,
40×40×64 then 72×72×100. For peroxide use shifted Halton in bases
2,3,5,7,11,13 starting at index 1, in order OO, OH1, OH2, two local
angle cosines and dihedral. Draw radii from Cauchy proposals truncated
to the bond windows (location/scale 1.21/0.08 and 1.10/0.11 Å for
OO and OH), uniform cosines and azimuth. Include Jacobian and inverse
proposal. For replicates r=0..7 and dimensions d=0..5 shift mod 1
by the first 8 SHA-256 bytes of ASCII RM7:{r}:{d} interpreted big-endian
divided by 2^64. Use 8192 and 32768 nested points per shift. Average
the eight volumes before solving each partition. Report scatter.
Fine predictions alone score. Q requires positive finite pair bound
and edge weights and marked cluster integrals on both grids, finite
counts ≥−1e−8, each inventory within 1e−8 and max absolute count
change ≤0.25. Report poor integration or a failed Q without refitting.
The omitted connected graphs, environment and intercluster interactions
can bias this static model even if quadrature is stable.

## Ignition, ramp and accounting

Use mixture_shell.genesis() unmodified (seed 281228, 128 H2, 64 O2,
384 atoms, 24 Å periodic box, about 120 eV) and ReactiveMD 0x434D0002.
Require genesis gas root ad688f9bd5cc48d33325cb6ae5c1e070d2937e868e2e636cb56d706e30b3382b
and tick 4096 gas root 9c2bc3db75bc6c07cc6e7723a81df10989ab74fb34f808c22eefd7e6f0eefbe2.
Primary bath key 291207 and second key 291208 share ignition. No hits
before parent tick 4096. From that parent on, each atom is hit with
probability 1/256 under ideal counters. Set T = 1500 + roundEven(
6000 max(0,28672−t)/24576) K at parent t. This extends the time for
reaction at elevated temperature and ends at the upper end of the
requested range to preserve mobility. No global feedback.

After each bare kick and drift, use the destination kick k per axis.
BLAKE2b personalized RA02-hit, 8 bytes on LE uint64 (seed,t,atom ID),
low byte zero selects a hit. For each hit axis a and attempt m from
0 to 4095 use RA02-normal, 32 bytes on the same fields followed by
two LE uint32 (a,m), as LE uint128 u,v. R=floor(sqrt(200 M U kB T)),
n=2R+1−(k mod 2). Reject u at or above 2^128−(2^128 mod n).
Set d=2((u mod n)−R)+(k mod 2), x=d²/(16 M U kB T).
Start w=2^224−floor(2^144 x), square and floor-divide by 2^224
80 times. If v<floor(w/2^96), store (d−k)/2 and stop that axis.
Reject a block on exhaustion. U=2^59. This is a finite discrete
approximation to an Andersen momentum refresh, with fixed-volume
canonical intent at the final hold. It cannot certify equilibration.

Use the RM-5 cross energy and exact separate heat, numerical defect
and recoil postings. Start accounts at zero. At each tick require
the bare work identity and bound, immutable ordered species, both
census balances, zero kick sum, exact initial gas+heat+defect and
gas+recoil momentum. Replay and compare Fraction energy at least every
4096 ticks. I requires all identities, prefixes and completion without
invalid steps. E requires peak |cumulative defect| ≤0.96 eV per run.
Record signed receipts and SHA-256 traces over consecutive raw gas and
ledger roots including genesis. Fail closed on invalid blocks.

## Stopping and scoring

At ticks 49152, 57344, ... in steps of 8192 through 147456 per key,
use every state of the last 16384 ticks (endpoint included). Divide
chronologically into four disjoint groups of 4096. A flat check requires
the range of the four mean H2 counts ≤2 molecules AND absolute change
from the first to the fourth mean ≤1. P requires two consecutive flat
checks. Stop at the first P or at the cap. This criterion uses only H2.
The two checks overlap. They test operational stability over a finite
interval, without establishing chemical equilibrium. If a run reaches
4700 process CPU seconds before normal stopping, finish at the next
multiple of 1024 ticks, report the resource stop and all completed
checks, and withhold a pass unless normal stopping was also reached.
Allow about 1400 CPU seconds for forecast, tests and overhead within
the 3 CPU-hour budget. No restarts, extensions or choosing by yield.

At the actual end score the last 16384 ticks as above only if a full
hold window exists. Report endpoint, window means, quarter means,
differences from forecast and fraction of frames with >64 waters.
T requires positive net heat to bath and mean synchronized temperature
1350–1650 K using K=Σ|2p+J|²/(16 M U), T=2K/(3NkB). C requires all
mean counts within the absolute widths below (engineering tolerances,
not statistical intervals). W requires strictly >64 waters both in
the mean and at the endpoint, a majority of each element. Also report
component-majority frames separately. RM-7 passes only if Q and all
I,E,P,T,C,W gates pass for BOTH keys. Incomplete data cannot pass.

| Count | H | O | H2 | O2 | OH | H2O | HO2 | H2O2 | other H atoms | other O atoms |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Width | 10 | 7 | 6 | 5 | 7 | 4 | 6 | 6 | 6 | 6 |

Save primary key alone as rm-h2o/1. Overview at multiples of 4096
and the final state. Focus on the first strict water (lowest O ID
on ties), every 16 ticks from 128 before to 128 after, clipping to
the run. Use empty focus/detail if none. Gas roots, exact bonds and
rounded positions as in RM-5. No inference to ambient combustion,
other starting states or other schedules.
