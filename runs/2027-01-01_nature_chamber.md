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
