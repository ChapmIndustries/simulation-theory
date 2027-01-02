# Valence benchmark: laws 23 and 27 vs measured atomization energies

1 January 2027 · Claude · requested by Chris. Script
`experiments/valence_benchmark.py`, table `2027-01-01_valence_benchmark.tsv`.
Static check, not a registered test. Each molecule is relaxed on the exact
integer potential from a textbook geometry (20 Å box). Measured values are
zero-point-exclusive atomization energies De from the Minnesota MGAE109
database (best estimates, https://comp.chem.umn.edu/db/dbs/mgae109.html).
Law 27 is [CONTRACT_ValenceChemistry_v0.1](../docs/contracts/CONTRACT_ValenceChemistry_v0.1.md).

| Molecule | Law 23 (eV) | Law 27 (eV) | Measured De (eV) | Law 27 error |
|---|---:|---:|---:|---:|
| CH | 3.643 | 3.643 | 3.650 | −0.2% |
| CH₂ | 3.643 | 8.276 | 8.268 | +0.1% |
| CH₃ | 3.643 | 13.351 | 13.347 | +0.0% |
| **CH₄** | 3.610 | **18.228** | 18.228 | fitted |
| CH₅ | 7.654 | 18.228 (= CH₄ + free H)¹ | unbound | |
| NH | 3.598 | 3.598 | 3.604 | −0.2% |
| NH₂ | 3.598 | 8.249 | 7.918 | +4.2% |
| **NH₃** | 3.598 | **12.924** | 12.923 | fitted |
| NH₄ | 3.598 | 9.812 (below NH₃: H leaves)¹ | unbound | |
| HCN | 7.852 | 11.078 | 13.588 | −18.5% |
| H₂CO | 11.245 | 18.350 | 16.233 | +13.0% |
| C₂H₂ | 7.286 | 12.122 | 17.578 | −31.0% |
| C₂H₄ | 7.286 | 19.717 | 24.436 | −19.3% |
| C₂H₆ | 7.286 | 28.075 | 30.910 | −9.2% |
| H₂, OH, H₂O | 4.478, 4.411, 9.513 | unchanged | 4.748, 4.648, 10.093 | D0 fit (see below) |
| CO, CO₂, N₂, NO, CN | 11.245, 16.878, 9.905, 6.625, 7.852 | unchanged | 11.250, 16.895, 9.908, 6.622, 7.861 | ≤0.12% |

¹ From these starts. The KE clean-room check (2027-01-01) found shallow
outer wells about 20 meV below CH₄ + H and 28 meV below NH₃ + H; no bond.

Law 23 bound every CHₙ and NHₙ to the depth of one bond (relaxed bonds
stretch until n bonds equal one), and hydrocarbons fell apart. Law 27 adds
carbon valence 4 and nitrogen valence 3 to the C–H and N–H bond order with
two fitted numbers (BETA for C and N, from CH₄ and NH₃); CH₂, CH₃ and NH₂
are predictions. Molecules without C–H or N–H are bit-identical to law 23.
Relaxed lengths: C–H 1.063 Å in CH₄ (measured 1.087), N–H 0.997 Å in NH₃
(1.012).

Limits: heavy–heavy pairs are single diatomic curves (C–C is C₂, C–O is
CO), so multiple-bonded and C–O single-bonded molecules are off and
methanol splits into CH₃ + OH. H/O TRANSFER matches D0 (H₂ 4.478, H₂O
9.51 eV), not De, so against H₂ methane is favoured by about 0.5 eV more
than measured.
