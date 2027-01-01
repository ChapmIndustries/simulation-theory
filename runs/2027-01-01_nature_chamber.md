# Natural-abundance chamber | demonstration, not registered

1 January 2027 · Claude · requested by Chris. Script `experiments/nature_chamber.py`
(uses the RM-36 native kernel `experiments/_rm36.so`; build line in
[RM-36](2026-12-31_rm36.md)). Law 23 MIXED_CHEMISTRY, 18 Å periodic box,
exact 2000 K bath, separate atoms at genesis, 6,291,456 fine ticks (62.55 ps).

| Chamber | Atoms | Final (62.5 ps) | Peak energy defect |
|---|---|---|---:|
| cosmic (true solar ratio of H/C/N/O) | 256 H | 128 H₂ | 0.0053 eV |
| heavy (solar O:C:N, ~275x enriched) | 208 H, 28 O, 16 C, 4 N | 70 H₂, 23 H₂O, 14 CH, 4 NH, 1 CO₂, 1 CHO₂, 1 OH, 2 H | 0.0045 eV |

Heavy chamber, mean of the last 31 ps: H₂ 70.0, H₂O 24.6, CH 13.9, NH 4.0,
CO₂ 1.1, CO 0.8. No CH₄, NH₃ or N₂ formed. Static check of the law
(tetrahedral H at 1.09 Å, unrelaxed): binding CH 3.63, CH₂ 2.73, CH₃ 1.09,
CH₄ −0.93 eV; NH 3.55, NH₂ 3.37, NH₃ 2.58; OH 4.15, H₂O 8.91 eV. Carbon and
nitrogen hold only one hydrogen under the current bond-order rule.

Series and final frames: `2027-01-01_nature_chamber_{cosmic,heavy}_{series,metadata}.json`.
Report: deliverables/2027-01-01/RUN_NaturalAbundanceChamber_2027-01-01.pdf (project files).

## Re-run with law 27 (carbon valence 4, nitrogen valence 3)

Same heavy chamber, law 27 VALENCE_CHEMISTRY
([contract](../docs/contracts/CONTRACT_ValenceChemistry_v0.1.md)), four
independent replicas (seeds 20270102 + 1000 r, r = 0..3; replica 0 has the
law-23 run's seed and genesis), 12,582,912 fine ticks (125.1 ps) each, run in
parallel on the cloud container (about 6,400 CPU s each). First run under
the provisional number law 24; regenerated after renumbering to law 27
(0x434D001A): every series is identical, only frame roots changed.

    python experiments/nature_chamber.py heavy OUT 12582912 27 R

Molecules per chamber, mean of the last 62.5 ps, averaged over replicas:

| | Law 23 (1 chamber) | Law 27 (mean of 4) |
|---|---:|---:|
| H₂ | 70.0 | 49.4 |
| H₂O | 24.6 | 17.0 |
| **CH₄** (of 16 C) | 0 | **12.2** |
| **NH₃** (of 4 N) | 0 | **3.4** |
| OH | 0.2 | 7.4 |
| CH₂O | 0 | 1.4 |
| CH | 13.9 | 0 |
| NH | 4.0 | 0 |
| CO / CO₂ | 0.8 / 1.1 | 0.3 / 0.3 |

Final counts summed over the four chambers: 197 H₂, 71 H₂O, 50 CH₄, 27 OH,
13 NH₃, 10 H, 3 CH₂O, and one or two each of CHO₂, CH₃, CO, HCN, CHO, CO₂,
NH₂. No N₂ forms (4 N per chamber, each grabbed by hydrogen first). Peak
energy defect per replica 0.0050, 0.0206, 0.0056, 0.0086 eV; every block's
native kick and energy matched the Python law exactly.

Reading: with valence fixed, a hydrogen-rich mix sends most carbon to methane
and nitrogen to ammonia, as expected for dense H-rich gas; methane pulls
hydrogen from H₂ and some oxygen ends up as OH. Limits are in the contract
(heavy–heavy pairs are still diatomic curves; H/O fitted to D0 favours CH₄
by about 0.5 eV). Series and final frames:
`2027-01-01_nature_chamber_v27_heavy_r{0..3}_{series,metadata}.json`.
Report: deliverables/2027-01-01/RUN_ValenceChemistry_MethaneAmmonia_2027-01-01.pdf.
