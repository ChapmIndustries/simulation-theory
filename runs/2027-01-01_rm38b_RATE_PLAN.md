# RM-38b | Independent 3500 K rate diagnostic

Local prospective supplement to the immutable main registration
f75a8a304a21bbc0dba01dd908da9236bbc5221c1c70bff54a60e337b488f990.
The 2500 and 4500 K campaign is running. Its trial counters and some
control bins have been inspected for throughput. No new 3500 K
simulation has run. The historical RM-38 discrepancy and sensitivity
to time cuts are known. This check cannot change any gate.

Question: with the same collision and censoring rules but fixed numbers
of eligible selections, does K6 remain 43% above JANAF? Expect both
case 6 and net K closer to JANAF than the historical prefix in absolute
log distance. Give the ratios and counting errors regardless of sign.
Measure all four directions separately without fitting any equilibrium
constraint. This is a diagnostic on law 22, not another cell verdict.

Take 32 independent blocks for each c in order +6,+7,-6,-7 (index d
starting at 0). Each block has respectively 320, 1, 1, 16 batches of
65536 eligible selections at 3500 K. Reset to a fresh ordered triad
on every selection. All twenty slot labels address the same triad
(0,1,2), so there are no inert slots, adaptive exposures or changes
of composition. Include every null and every outcome. Preserve exact
active thinning, full RA02, speed selection, energy screening, tag-zero
conditional sheet, disk, endpoint checks and observer of the cell.
Do not stop a batch at a product. No paired reuse of the main runs.

Block b=0..31 uses key 7100000000+32*d+b, then Random(2*key) and
Random(2*key+1) as in the main plan. First nonce = 256 times
((12582912+32*d+b)*2^32 + one-based trial within block). Commit
each block's raw flight TSV by SHA-256. Report exposures, hits, rates,
ratios, propagated independent binomial log errors and master mean.
No raw trajectory table goes in the repository.

If enough CPU remains after cell production, run from a fresh directory
via python -u -m experiments.thermal_no OUT --rm38b --stage contacts
--jobs 9. Prioritize the two main arms. Require at least 3300 CPU s
available before launching this optional diagnostic. Stop on the
specified aggregate CPU limit with >=400 s left for checks. No
inference from partial blocks, no replacement or top-up.
