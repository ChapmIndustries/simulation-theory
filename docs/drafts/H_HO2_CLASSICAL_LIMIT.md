## H + HO₂ at 1500 K | A limit of the tested laws

**The branching failure stands. Its cause is still open.** In
[RM-25](../../runs/2026-12-30_rm25.md), singlet attraction raised the
split count from 25 to 66 in 3,300 encounters. Law 17 gave 66/58 = 1.138
for 2OH relative to H₂ + O₂, below the registered 1.944–7.776 band.
[RM-29](../../runs/2026-12-31_rm29.md) followed the four unresolved
encounters to 20 ps. All four made water + O. The paired 1,100-launch
subset gave 22/21 at both deadlines. This rules out late splits from
those four cases. The potential itself gives competing channels very
different relative energies from the published surfaces. The ratio
cannot establish a general limit of classical dynamics.

### FC stationary-point audit

Energies in kcal/mol relative to separated H + HO₂ on the same surface.
H₀ approaches H₁–O₂–O₃, where subscripts label atoms in this sentence.
Pulling off H₁ breaks O–H and forms H₂. Attacking the distal O breaks
O–O to give 2OH. Attacking the H-bearing O can give water + O.
The two labels are fixed during the interaction. Law 14 activates at
contact. Law 17 adds attraction on the singlet surface from launch.
Their labelled triplet potentials coincide.

The benchmark is [Jasper et al. (2022), Table 1 and Fig. 1](https://doi.org/10.3389/fphy.2022.1003010),
ANL1 electronic energies without zero-point energy (ZPE), except for
the multireference singlet H-abstraction saddle, which uses MRCI+Q/CBS.
The model's [short-range wells](../../runs/2026-12-29_rm13.md) use
0 K atomization energies (D₀). We evaluated the actual model potential
without adding ZPE. This is a comparison of the surfaces used for
dynamics. Its differences include an energy-convention mismatch and
are unsuitable as precision electronic errors. The benchmark was
already known when [law 14 was designed](PROPOSAL_SPIN_WEIGHTED_HHO2.md).

| Spin and structure | Law 14 | Law 17 | Published | What was located |
| --- | ---: | ---: | ---: | --- |
| Triplet H abstraction → H₂ + ³O₂ | +3.64 | +3.64 | +2.3 | One downhill mode, two flat directions |
| Triplet distal O attack → 2OH | +31.11 | +31.11 | +16.0 | First-order saddle |
| Triplet near O attack → H₂O + O(³P) | +36.05 | +36.05 | +15.3 | One downhill mode, one flat direction |
| Singlet capture → HOOH | 0 | 0 | Barrierless | Sampled entrance maximum, no assigned saddle |
| Singlet HOOH minimum | −86.15 | −91.00 | −93.6 | Six positive curvatures |
| Singlet H abstraction → H₂ + ¹O₂ | +7.64 | +3.25 | +8.4 | Two flat directions in 14. Bent first-order saddle in 17, see below |
| Either label, separated 2OH | −37.40 | −37.40 | −39.2 | Singlet rise from HOOH is 48.75 / 53.60 versus 54.4 |
| Triplet H₂ + ³O₂ | −55.23 | −55.23 | −54.9 | Separated limit |
| Singlet H₂ + ¹O₂ | −55.23 | −55.23 | −32.7 | Same model products as triplet |
| Triplet H₂O + O(³P) | −53.34 | −53.34 | −57.9 | Separated limit |
| Singlet H₂O + O(¹D) | −53.34 | −53.34 | −12.5 | Same model products as triplet |

**Connectivity matters.** Following the unstable mode downhill on both
sides gave the entrance and indicated products for each triplet row
and law 14 H abstraction. In law 17 the +3.25 singlet structure relaxed
to HOOH on one side and H₂ + O₂ on the other. A separate sampled route
from H + HO₂ through that structure to H₂ + O₂ also peaked at +3.25.
This establishes an accessible low path on the grid, with no claim
that this is the analogue of the published direct saddle or the lowest
possible path. The +3.33 and +6.72 planar alternatives have two and
three negative curvatures respectively. A planar search alone would
misclassify them. The force and curvature tests use six internal degrees
of freedom.

Two independent triplet geometry checks help separate position from
height. Distances in Å use 0.529177210903 Å per bohr. Each published
geometry was also evaluated on law 17 without relaxation.

| Check | Published distances | Model stationary distances | Model energy at published geometry | Largest absolute reduced gradient (eV/Å) |
| --- | --- | --- | ---: | ---: |
| [Walch & Jaffe, Table I](https://ntrs.nasa.gov/api/citations/19910004193/downloads/19910004193.pdf#page=146), H–H / breaking O–H / O–O | 1.184 / 1.054 / 1.303 | 1.027 / 1.097 / 1.322 | +3.13 | 0.94 |
| [Conforti et al. (2010), Fig. 1, TS5](https://doi.org/10.1063/1.3475564), forming O–H / O–O | 1.498 / 1.550 | 1.452 / 1.741 | +21.70 | 5.43 |

The first geometry is trans with HOO 107.1° and HHO 176.2°. TS5 has
resident OH 1.83 bohr, HOH 1.67 rad and HOO 1.76 rad in plane. Its
paper takes O + water as reference. The energies here use the same
model H + HO₂ zero throughout. Neither published geometry is stationary
on this law.

**Exit competition.** On the triplet surface the 2OH saddle sits
27.47 above H abstraction, versus 13.7 in the benchmark. On the singlet
surface, water lies 15.94 *below* 2OH in the model and 26.7 *above* it
in the benchmark. A sampled near-O approach and O–O separation reaches
water without rising above the entrance. The reference describes an
indirect singlet water route via peroxide, with a HOOH → H₂OO saddle
at −41.1 and H₂OO at −47.6. The sampled model cut does not identify
either stationary point. Both labels lose the 22.2 and 45.4 kcal/mol
electronic splittings of the H₂ and water product channels. A single
ZPE correction to a shared product cannot restore these splittings.

**Crossing.** On a collinear extension of the relaxed O–H bond with
OO = 1.331 Å, OH = 0.96966 Å and cos(HOO) = −0.250380004, the law-17
singlet minus triplet gap changes from +0.000029 to −0.000144 kcal/mol
as HH goes from 1.25950 to 1.25951 Å. This brackets a change in ordering
on one cut. Neither law models spin coupling, a hopping probability or
a physical minimum-energy crossing. No spin change follows from the sign
change. The isolated simulations also omit quantized vibration and
third-body stabilization.

**Interpretation.** RM-25 recorded 48 of the 58 abstractions on triplet
launches and all 66 splits on singlets. Of 229 singlet HOOH visits
(counting each launch once), 65 split and 63 made water by 2 ps.
These counts make the singlet exit ordering particularly relevant.
The static audit cannot apportion the shortfall among the surface,
capture, energy redistribution, spin dynamics and other effects.
The next discriminating check is to benchmark spin-specific exit
energetics and off-axis configurations before another branching test.

See the [FC run note](../../runs/2026-12-31_fc.md) for paths and
[integer fixtures](../../tests/test_hho2_stationary.py) for the
stationarity and curvature checks.
