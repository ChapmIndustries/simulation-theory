# Which H + HO2 comparison can RM-15 support?

The published coefficients check out. Their domains matter. At 1500 K
TRANSFER has 23 accepted 2OH events and 30 H2 + O2 events in 1150
H + HO2 launches. Conditional on one of these two outcomes, its 2OH
share is 23/53 = **0.434** (descriptive 95% Wilson interval 0.310–0.567).
The extrapolated RM-15 comparison gives **0.840** and the FFCM-1 release
gives **0.723**. The model favours H2 + O2 more strongly than either
comparison. Neither comparison establishes a measured 1500 K branch
fraction. The Wilson interval accounts for sampling of accepted outcomes
alone. Reference, classification, potential and launch errors remain.

## Frozen evaluation table

The implementation is in src/simtheory/kinetics_reference.py. Each rate
is the sum of A T^n exp(−(E/R)/T) terms, T in K, with a common printed
scale retained for row 7. A carries the rate units times K^(−n).
The source locator gives the reaction and product line in the printed
table, including the domain and uncertainty columns. k0 values are
third-body limits in Ar. Multiply by the Ar number density for the
low-pressure effective coefficient. A different collider would require
its own data. The two high-pressure limits cannot be applied at arbitrary
density without a falloff treatment.

| ID | Reaction or limit | A, n, E/R in K | K range | Uncertainty factor | Source |
|---:|---|---|---|---|---|
| 1 | OH + H2 → H2O + H | 3.6e−16, 1.52, 1740 | 250–2500 | 1.26 to 2.00 | B05 4.1 p.782 |
| 2 | O + H2 → OH + H | 6.34e−12, 0, 4000 plus 1.46e−9, 0, 9650 | 298–3300 | 1.58 | B05 4.1 p.777 |
| 3 | H + O2 → OH + O | 3.43e−10, −0.097, 7560 | 800–3500 | 1.26 to 1.58 | B05 4.1 p.780 |
| 4 | H + HO2 → 2OH | 7.4e−10, 0, 700 | 250–1000 | 1.41 | B05 4.1 p.780 |
| 5 | H + HO2 → H2 + O2 | 1.75e−10, 0, 1030 | 250–1000 | 2.00 | B05 4.1 p.780 |
| 6 | OH + HO2 → H2O + O2, high T | 1.54e−8, 0, 8810 | 1300–2000 | 3.16 | B05 4.1 p.783 |
| 7 | H + O2 → HO2, k∞ | 3.2e−12, 0.56, 0 plus 2.9e−7, −1.7, 0 | 298–1500 | 3.16 | B05 4.2 p.797 |
| 8 | H + H + Ar → H2 + Ar, k0 | 1.8e−30, −1, 0 | 200–2500 | 3.16 | B05 4.2 p.797 |
| 9 | O + O + Ar → O2 + Ar, k0 | 5.2e−35, 0, −900 | 200–4000 | 1.3 | TH86 §2 p.1091 row 5,5 |
| 10 | H + OH + Ar → H2O + Ar, k0 | 2.3e−26, −2, 0 | 300–3000 | 2.00 | B05 4.2 p.797 |
| 11 | H2O2 → 2OH, k∞ | 3.0e14, 0, 24400 | 1000–1500 | 3.16 | B05 4.3 p.800 |

Units of k are cm³ molecule⁻¹ s⁻¹ (1–7), cm⁶ molecule⁻² s⁻¹ (8–10)
and s⁻¹ (11). For identical reactants these are event coefficients.
Count two atoms lost per recombination event. Row 7 is only a proxy
for the two-body HO2* residence observable. Row 11 also has an Ar
low-pressure companion, stored separately with its own second-order
units. Row 6's 250–400 K alternative is disjoint from the high-T fit.
No interpolation is sanctioned in the gap. The default lookup rejects
out-of-range T. The exported 1000/1500/2000 K grid flags extrapolations.

* B05 is Baulch et al., JPCRD 34 (2005), [10.1063/1.1748524](https://doi.org/10.1063/1.1748524).
  The [NIST reprint](https://srd.nist.gov/jpcrdreprint/1.1748524.pdf)
  gives base-10 log error limits. Factors above are rounded from 10^Δ.
  For rising limits the code stores both endpoints, without interpolating.
  These subjective estimates do not define Gaussian confidence intervals.
* TH86 is Tsang and Hampson, JPCRD 15 (1986),
  [10.1063/1.555759](https://doi.org/10.1063/1.555759). See the
  [NIST reprint](https://srd.nist.gov/jpcrdreprint/1.555759.pdf), pp.1091
  and 1112, for the Ar-specific O recombination coefficient and factor.

## Disputed pre-exponentials

The numbered rows belong to the Stanford [FFCM-1 trial table](https://web.stanford.edu/group/haiwanglab/FFCM1/pages/trialrates.html).
The [distributed mechanism](https://web.stanford.edu/group/haiwanglab/FFCM1/download/mech-FFCM1)
identifies itself as draft v1.0c, dated 2016-05-31. The row order agrees,
but optimization changes A. The primary data below are the actual trial
and release rows, with their own units. No DOI for the mechanism itself
was verified. The cited papers are the background references named by the
trial table. Their DOIs do not identify the release values.

| Trial row | Product | A trial | A release | n | E cal/mol | Trial f | Background |
|---:|---|---:|---:|---:|---:|---:|---|
| 16 | H2 + O2 | 3.68e6 | 2.945e6 | 2.087 | −1455 | 2 | MSH00 |
| 17 | 2OH | 7.08e13 | 5.888e13 | 0 | 300 | 2 | MKY99 |
| 18 | O + H2O | 1.45e12 | 1.632e12 | 0 | 0 | 3 | B05 |
| 20 | H2O + O2 | 7.00e12 | 7.347e12 | 0 | −1093 | 1.6 | HLS13 |
| 21 | H2O + O2 | 4.50e14 | 4.534e14 | 0 | 10930 | 1.35 | HLS13 |

Rows 16–18 consume H + HO2. Rows 20 and 21 consume OH + HO2 and
are added as duplicates. Evaluate with R = kB NA / 4.184 in cal/mol/K
then divide the bimolecular molar coefficient by NA. Constants follow
[BIPM SI Brochure, Table 1](https://www.bipm.org/en/measurement-units/si-defining-constants/)
and [NIST SP 811, Appendix B.8, calorie_th](https://www.nist.gov/pml/special-publication-811/nist-guide-si-appendix-b-conversion-factors/nist-guide-si-appendix-b8).
Using the rounded ChemKin energies is intentional. The rounded activation
temperatures in RM-15's existing sensitivity need not give identical last digits.

MSH00 is Michael et al., [10.1016/S0082-0784(00)80543-3](https://doi.org/10.1016/S0082-0784(00)80543-3),
on the reverse initiation reaction. MKY99 is Mueller et al.,
[10.1002/(SICI)1097-4601(1999)31:2<113::AID-KIN5>3.0.CO;2-0](https://doi.org/10.1002/%28SICI%291097-4601%281999%2931%3A2%3C113%3A%3AAID-KIN5%3E3.0.CO%3B2-0).
HLS13 is Hong et al., [10.1016/j.proci.2012.06.108](https://doi.org/10.1016/j.proci.2012.06.108).
Forward validity intervals for those specific mechanism rows and optimized
uncertainty factors remain unverified. Trial factors belong only to the
trial expressions. In particular, B05 lists H2O + O at 298 K alone.
Do not extend that point into a third B05 branch across this grid.

| T (K) | B05 2OH among rows 4+5 | FFCM trial 17/(16+17) | FFCM release 17/(16+17) | Release 17/(16+17+18) |
|---:|---:|---:|---:|---:|
| 1000 | 0.85469 | 0.81349 | 0.81925 | 0.79817 |
| 1500 | 0.84049* | 0.71525 | 0.72301 | 0.70733 |
| 2000 | 0.83298* | 0.61486 | 0.62393 | 0.61250 |

An asterisk marks B05 extrapolation. These are event shares, with no factor
of two for the 2OH product. Normalizing over the same two measured outcomes
matters more than small changes in physical constants. At 1500 K the
TRANSFER model/reference ratios in channels 4, 5 and 6 are respectively
0.156, 1.074 and 2.086 under the frozen comparison. Against the distributed
FFCM-1 expressions they become 0.820, 2.792 and 2.453. The apparent size
of the channel 4 miss depends strongly on the reference. The branching
imbalance persists. Use these differences as sensitivity evidence only.

## Reproduction

Run with PYTHONPATH=src:. from the repository root.

    python3 experiments/rm15_score.py --reference-audit

This prints the grid in runs/2026-12-30_rm18_references.tsv and leaves the
archived files alone. Normal scoring uses the first seven B05 rows, with
the registered out-of-range conventions. The primary and precision raw
tables reproduced all four archived TSV outputs byte for byte in separate
scratch files. A separate 50-digit decimal calculation agreed across all
33 primary grid entries within 1.4e−15 relative error.
