# What can a HOCO* lifetime benchmark actually test?

GE · 31 December 2026 · [RM-27e](../../runs/2026-12-31_rm27e.md)

**I could verify a binary rate benchmark and derive a conditional
branching estimate at all three temperatures. I could not verify a
published median for the first geometric HOCO episode at any of them.**
The recalled 0.5–3 ps at 1000 K has no verified attribution in this
search. It provides no basis to revise RM-27d or pass RM-27e.

## What is being compared?

Sample an isolated CO + OH collision with the thermal incident flux.
Start the clock on the first tick with exactly two CO and one OH links.
Stop it on the first tick outside that state, even if the complex later
re-forms. The denominator for both median and branching is **all**
launches that ever met that criterion. Count one ultimate retained
H + CO₂ per such launch at most. Selecting only the eventual H + CO₂
channel or only complexes left after 1.2 ps changes the distribution.
A link can break before the products separate.

| T (K) | Published matched median | Direct matched H + CO₂ fraction | Inferred H + CO₂ | Inferred CO + OH |
| ---: | --- | --- | ---: | ---: |
| 1000 | unverified | unverified | 4.6330% | 95.3670% |
| 1500 | unverified | unverified | 3.9710% | 96.0290% |
| 2000 | unverified | unverified | 3.8446% | 96.1554% |

The last two columns are calculated from limiting rate fits with
assumptions below. They have no status as direct measurements.
A missing value here describes the limits of this search.

## Numerical evidence and its scope

* **Crossed beams.** Caracciolo et al., [J. Phys. Chem. Lett. 9,
  1229–1236 (2018)](https://doi.org/10.1021/acs.jpclett.7b03439),
  [open copy](https://hdl.handle.net/11573/1122819), pp. 1230–1231.
  For ¹⁸OH + CO, higher and lower beam energies are 14.5 and 12.6
  kcal/mol. The authors give lower limits of “0.5 and 0.8 ps” from
  angular distributions and corresponding QCT averages of “0.98 and
  1.45 ps”. The lower-energy simulation uses 13.0 kcal/mol. The
  scattering measurement observes product CO₂. A mean at one collision
  energy does not specify a thermal median. Even the incident mean
  2RT here is only 3.97, 5.96 and 7.95 kcal/mol before capture selection.
* **A time-dependent master equation.** Masoumpour & Daryanavard,
  [SN Appl. Sci. 2, 481 (2020)](https://doi.org/10.1007/s42452-020-2299-x),
  §3.2 and [Figs. 3–4](https://link.springer.com/content/pdf/10.1007/s42452-020-2299-x.pdf#page=7).
  At 2000 K I read roughly 0.06–0.07 ps to half combined trans plus cis
  population in Fig. 4, starting in trans. Fig. 3 suggests a late
  H + CO₂ population near 0.013. These are approximate readings from
  separate broken-axis plots. The early and late traces are hard to
  reconcile quantitatively. Nitrogen bath, stabilization and other
  intermediate states matter. Instantaneous occupancy allows return.
  Its complement need not be CO + OH. The other time plots are at
  298 K. I used neither figure to set a threshold.
* **Different preparation.** [J. Phys. Chem. A (2025),
  doi:10.1021/acs.jpca.5c01814](https://doi.org/10.1021/acs.jpca.5c01814),
  [discussion near Fig. 12](https://pmc.ncbi.nlm.nih.gov/articles/PMC12278225/),
  quotes Golden et al. for high-pressure HOCO dissociation to OH + CO,
  “0.90 at 600 K” and “0.92 at 1000 K”. This is a secondary citation
  about thermal dissociation. Applying the 8% complement to a freshly
  energized, isolated adduct would assume equivalent populations.
* **Thermal QCT.** Li et al., [J. Chem. Phys. 136, 041103
  (2012)](https://doi.org/10.1063/1.3680256), p. 041103-3, Eq. 2 and
  Fig. 4, used 10⁵ trajectories per temperature from 300 to 3000 K,
  0.22 fs steps and a 7.26 ps cutoff for discarding nonreactive
  trajectories. The numerator and denominator in the rate estimate
  are reactive and total trajectories. The missing count is all
  captures. Kudla, Schatz & Wagner, [J. Chem. Phys. 95, 1635
  (1991)](https://doi.org/10.1063/1.461076), explicitly discuss
  “HOCO lifetime distributions” in the abstract. I could not verify
  a thermal first-spell median table or matched branching data from it.
* **RRKM and master equations.** Senosiain, Musgrave & Golden
  [doi:10.1002/kin.10144](https://doi.org/10.1002/kin.10144) describe
  an energy-resolved model. Senosiain, Klippenstein & Miller
  [doi:10.1016/j.proci.2004.07.009](https://doi.org/10.1016/j.proci.2004.07.009)
  discuss angular momentum, variational effects, trans capture and
  dissociation via cis-TS2. Their introduction gives a well energy
  ΔE₀ = −25.3 kcal/mol and their Fig. 3 discussion concerns 760 Torr.
  The accessible abstracts and excerpts do not establish the required
  conditional medians. A thermal rate by itself gives no exit clock.

## A conditional branch inferred from two limits

[Joshi & Wang, Int. J. Chem. Kinet. 38, 57–73
(2006)](https://doi.org/10.1002/kin.20137) give k₁b,₀ in the
publisher abstract, for “120 to 2500 K” below their pressure limit
P/bar = 9×10⁻¹⁷ T^5.9 exp(520/T). I checked both fits in
[Jaziri et al., Table A1, p. 2437](https://cp.copernicus.org/articles/18/2421/2022/cp-18-2421-2022.pdf#page=17),
[doi:10.5194/cp-18-2421-2022](https://doi.org/10.5194/cp-18-2421-2022).
The association fit is verified through this secondary source, which
attributes the row to Joshi & Wang. With T in K, both in cm³ molecule⁻¹ s⁻¹,

    k₁b,₀ = 1.17e−19 T^2.053 exp(+139/T) + 9.56e−12 T^(−0.664) exp(−167/T)
    k₁a,∞ = 1.52e−17 T^1.858 exp(+28.8/T) + 4.78e−8 T^(−1.851) exp(−318/T)

| K | k₁b,₀ | k₁a,∞ | B = k₁b,₀/k₁a,∞ | ×3 band for B |
| ---: | ---: | ---: | ---: | ---: |
| 1000 | 2.762895e−13 | 5.963471e−12 | 0.0463303 | 0.01544–0.13899 |
| 1500 | 4.921005e−13 | 1.239236e−11 | 0.0397100 | 0.01324–0.11913 |
| 2000 | 8.070915e−13 | 2.099259e−11 | 0.0384465 | 0.01282–0.11534 |

[Barker, Stanton & Nguyen](https://doi.org/10.1002/kin.21420),
[accepted manuscript](https://deepblue.lib.umich.edu/bitstream/handle/2027.42/163390/kin21420_am.pdf?isAllowed=y&sequence=1),
Eq. 1 relates a product rate to capture times its probability.
Eqs. 4–5 identify the infinite-pressure limit with capture in the
simplified mechanism. This inference requires all products to pass
through the counted complex, identical capture selection at the two
limits and only two collisionless exits. The explicit precursor in
Eqs. 6–8 complicates that identification. No second spin or speed
weight belongs on this probability. The rate and inferred B tests
share a numerator, so they are statistically related.

If the two exit hazards are a and b, B = b/(a+b). Multiplying both
by any positive constant preserves B while changing the exponential
median ln(2)/(a+b) by the reciprocal factor. Mixtures over energy and
angular momentum add further uncertainty. Even perfectly known
limiting rates cannot fix that median under this reduction.

## A separately registered estimate of the escape time

The [main registration](../../runs/2026-12-31_rm27e_REGISTRATION.md)
defines an independent approximation using the [Nguyen et al.
supporting information](https://pubs.acs.org/jpclcd/article-supplement/1629963/pdf/jz300443a_si_001/#page=7),
[doi:10.1021/jz300443a](https://doi.org/10.1021/jz300443a).
The FC-CCSD(T)/ANO2 rovibrational table supplies real modes and rotor
constants. Table S1 (p. 20) gives HEAT electronic energies of −123.24,
−116.08, −2.63 and +10.45 kJ/mol for trans, cis, TS1 and TS2. The
code adds harmonic zero-point offsets. Relative integer origins are
−8941, −8408, 0 and 416 cm⁻¹. These constants are independent of the
new trajectories. They have no effect on the law or launch states.

At fixed angular momentum J and energy E, rapid cis/trans equilibration
gives a pooled density of states ρ. With N₁ and N₂ the sums of states
at the entrance and product saddles, our RRKM estimate is

    λ = 2.99792458e−5 (N₁ + N₂)/ρ   per fs, for ρ per cm⁻¹
    B(E,J) = N₂/(N₁ + N₂)
    w(E,J) ∝ (2J+1) N₁ exp(−1.4387768775 E/T)

We normalize over bins with return flux and nonzero well density.
The median solves Σ w exp(−λt) = 1/2. Pooling the two isomers has
precedent in [Chen's treatment, ch. 3, §II](https://thesis.library.caltech.edu/285/4/03_Chapter3.pdf#page=6).
The present harmonic sum and discretization are our own. The model
omits hindered rotation, tunnelling, other saddles, entrance trapping,
possible direct paths and incomplete mixing. It treats chemical escape
as irreversible. A short geometric excursion can interrupt a simulated
first spell without ending the physical encounter. Disagreement would
test this whole comparison, including that definition.

### Numerical checks on the independent approximation

These are **calculated** values. The mean column illustrates the effect
of the slow tail. The registered comparison uses the median column.

| T (K) | Median (fs) | Mean (fs) | H + CO₂ | CO + OH | Median ×3 band (fs) |
| ---: | ---: | ---: | ---: | ---: | ---: |
| 1000 | 670.608 | 3675.13 | 4.196% | 95.804% | 223.54–2011.82 |
| 1500 | 214.781 | 1130.27 | 4.791% | 95.209% | 71.59–644.34 |
| 2000 | 97.048 | 462.30 | 5.291% | 94.709% | 32.35–291.14 |

An independent count using oscillator residue classes, explicit ±K
sums for every J, and a scalar root solver retained 520,793 of
568,658 bins with N₁ > 0. Empty well bins remove fractions of the
incident TS1 weight of 2.56×10⁻¹⁰, 9.74×10⁻⁸ and 1.74×10⁻⁶,
respectively. J > 420 cannot contribute on this grid. Even at K = 0
the lower well edge at J = 421 exceeds 55,000 cm⁻¹ above TS1.

For an independent check on the high-energy tail, take β = 1.4387768775/T
and Z(β) the product of the five harmonic TS1 partition factors times
the explicit rotor sum with the same J range and rounding. Each state
first opens on the midpoint grid between 0 and 19 cm⁻¹ above its
threshold, then contributes every 20 cm⁻¹. Hence the infinite-grid
unfiltered capture sum W obeys

    exp(−19β) ≤ W(1−exp(−20β))/Z(β) ≤ 1.

On the truncated grid the ratios were 0.98649, 0.99095 and 0.99320.
Bounding each omitted Boltzmann factor by
exp(−0.75β×40010) exp(−βE/4) and applying the same geometric sum
gives upper bounds on the omitted fraction of unfiltered W of
5.3×10⁻¹⁶, 1.7×10⁻⁹ and 3.1×10⁻⁶. These checks address numerical
implementation and truncation. They do not bound errors in the
molecular model or justify the recalled range.

The most useful external dataset would give contact and exit histories
for reactive and returning thermal trajectories on an ab initio
surface, with the same incident flux and a documented complex boundary.
Report survival for all captured complexes and cumulative incidence
for both exits. That would permit a prospective comparison without
assuming a single exponential or interpreting a bath population as a
first-passage curve.
