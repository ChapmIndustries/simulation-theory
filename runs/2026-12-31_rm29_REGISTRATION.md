# RM-29 | Late products in isolated H + HO₂ | DC | 2026-12-31

Base 8ca7460f88b832d4475a3c7854bc6b3858e4d163, brief c7c3bc0.
Local SHA-256 freeze before the first test, force call or trajectory here.
No independent timestamp. The published RM-21 and RM-25 counts and CG
review are known. This is one bounded diagnostic, with no fitting, early
termination of the campaign, ZPE cuts or new law.

**Prediction.** Extending the latest eligible separation from 2 to 20 ps
will leave both ratios below 1.94, with very few changes in fates. The
primary question is whether law 17 moves from below the target into
[1.94, 7.78] on the same subsample. A rescue requires positive n5 at both
times, n4/n5 below 1.94 at 2 ps and inside that closed interval at 20 ps.
Report the point classification at each time using integer comparisons,
the RM-25 unrounded band [1.944, 7.776] as a sensitivity, and law 14 as
a control. n5 = 0 leaves branching undefined. Give 95% Wilson intervals
for the split fraction among channels 4 and 5, transformed to odds.
These describe sampling uncertainty only. One retained split counts once.
No second spin weight. Neither interval overlap nor a different subsample
baseline counts as late rescue.

## Sample and checks

Use all i = 0, 3, 6, ..., 3297 (1,100 consecutive triples, first index
of each) from RM-25 case 3, T = 1500 K, 4.5 Å flux disk, including
misses. Regenerate both laws with qct.sample, seed 2120261233000000+i.
Require identical launch tuples and preparation draws. Law 14 engages
the label at first contact and law 17 at launch. Integrate both from
scratch, including triplets. Check every launch digest, b, E, draw
and law-17 short outcome against runs/2026-12-30_rm25_raw.tsv, SHA-256
60723a1b5f04d10e0b12a86ce2922803d6a963fb2d946d88919261b37030b9aa.
Check resolved short exits against their long records, endpoint momentum
exactly, valid clocks and coverage. Report max absolute endpoint cross
energy defects with Subcycle(8) and full surface forces. Reject invalid,
incomplete, duplicate or guard-exhausted evidence.

As a separate completeness check within this same run, include every
law-17 RM-25 censor outside that sample, paired with law 14, flagged as
supplemental. Never add supplemental rows to the primary counts or bins.
Publish the fate of all four original law-17 censors. With the absorbing
observer only those four can change the 3,300-start ratio 66/58. Report
the full-cohort update by substitution and its best possible bound
70/58. This is a conditional update of historical data.

## Two absorbing judges, unchanged dynamics

Use the RM-21 case-3 all-exit Window in experiments/rm15.cpp twice on
each path. Allow this specific tagged 2/20 ps pairing in the native
driver. Latest eligible start after first ≤2 Å cross contact is
floor(D/qct.DT) = 201168 or 2011687 ticks for D = 2000 or 20000 fs.
Preserve the 301750-tick precontact guard, original escape test every
16 ticks, independent partner clocks, separation above 2.2 Å and reset
on graph loss or return to ≤2 Å. Allow ceil(200/qct.DT) = 20117 more
ticks for confirmation. Stop each judge on first confirmed exit, escape
or censoring. No propagation of separated fragments after absorption.
Code 0 censored, 1 escape, 2 H + HO₂ return, 3 invalid guard, 4 two OH,
5 H₂ + O₂, 6 H₂O + O. Report paired transitions and counts, keeping
all other outcomes outside the ratio.

## Product internal energies

At each confirmed product stop (4, 5, 6) identify partners from final
hysteretic links. Count two OH, one H₂ and one O₂, or one H₂O (free O
has no internal modes), respectively. For each molecular fragment F
use centered P = R + full-law kick and integer masses m = b.MASS.
In eV compute with rational arithmetic

    [sum_F |P_i|²/m_i − |sum_F P_i|²/sum_F m_i] / (1024 b.U)
    + isolated TRANSFER potential(F)/b.U + D_F.

D_F in eV is OH 4.411, H₂ 4.478, O₂ 5.117, H₂O 9.513, the nominal
model well offsets. Retain rotation and vibration. Exclude translation
and interfragment potential. These are classical energies at confirmation,
without quantum state assignment. Bin by law, time and molecule using
left-closed edges at 0, 0.25, 0.5, 1, 2, 3, 4, 5 eV, with underflow and
overflow. Require histogram totals to match product multiplicities.
Use floats only for inherited launch sampling and off-ledger reporting.
