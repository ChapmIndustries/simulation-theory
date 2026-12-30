# RM-19 | YA | 30 December 2026 | protocol freeze

Base 4fb88418eb35f95c3ad24e1b964102db3a013d3e. Prior RM-15 and RM-17
results and review UQ known. No new dynamics run. Freeze this protocol
before even the descriptive replay. Diagnose TRANSFER first. Then freeze a
second file with the exact v0.11 interaction before evaluating COUPLED.
No outcome-dependent adjustment or stopping. Hypothesis for COUPLED is
more channel 4 events and a higher 4:5 event ratio. Predict the absolute
branch hurdle will be harder than the six points. Failure is reportable.

Use the complete unchanged RM-17 plan runs/2026-12-30_rm17_plan.tsv
SHA-256 9d373878e0a2d40a3eb0e933ffbf067509849f4e276a9b7b763baf4814ae4733
interpreting 910 as paired TRANSFER (9) and COUPLED (11) for RM-19.
Use the original RM-15 sampling, seeds, rates and observer (registration
238d4351822739e9e787a998705ced50617279bc1541627b1751b2a11ce1b0a4).
N=8, 300 fs start deadline from first 2 Å contact, 2.2 Å separation,
reset at 2 Å, 200 fs uninterrupted hold. All starts count, no bath or
spin weighting. Include 1000 and 2000 K descriptively. The 1500 K case
counts are 12000, 18000, 6000, 3300 and 1450 per law. The matched
control may reuse the exact short records of this task's case 3 replay
and exact RM-15 regression overlaps. One path may serve both laws where
the new interaction cannot contribute including all coordinate probes
and both endpoints. Matching by stoichiometry is sufficient in cases
0, 1 and 2 for a four-site HOOH term. Replay on these seeds measures
sensitivity on a known sample. It cannot validate generalization.

Primary PASS iff at 1500 K law 11 has >=6/7 point k/reference ratios
in [1/3,3], ratio 4 >=1/3 and hits4>0 with hits4>=2*hits5. No precision
gate. Use kinetics_reference.k where in range (1,2,3,6,7 here, 6 high-T
only, 7 as a capture scale against k_inf only). XB's 4 and 5 expire at
1000 K and FFCM validity is unverified. Above 1000 K use the existing
in-range rm15_score.sensitivity for both (Tsang & Hampson 1986, NIST
218 and 217 respectively, 300-2500 K). Use XB at 1000 K for 4 and 5.
At 1000 K use the Hong combined alternative for 6, at 2000 K label 7
extrapolated. Also show the RM-17 Baulch-only score with extrapolations,
Wilson 95% limits, paired and cutoff checks. No alternate gate can rescue
a failure. Do not interpret a residence as stabilization.

Separate descriptive analysis, no predictive threshold. For TRANSFER
case 3 rerun all RM-17 starts, including the nested RM-15 prefix once.
Preserve the original observation and log the loose outer graph of each
deadline. Observe longer with the same partner clocks for 2OH and H2+O2,
add H2O+O and allow returns and censoring. Extend the separation start
limit to 2000 fs after contact. A live clock may finish afterwards as
in the original design. Tabulate start times of successful clocks. Keep
these outcomes out of all gate estimates. Report still-connected graphs
separately from any other unresolved endpoints. Never assign ambiguous
or returned paths to a product to close the totals.
