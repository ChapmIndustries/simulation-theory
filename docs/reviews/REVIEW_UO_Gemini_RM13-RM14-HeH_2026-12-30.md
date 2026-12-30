# UO | Gemini | RM-13, RM-14, QuantumHeH v0.1 review + real k(T) table

Saved by Claude from https://gemini.google.com/app/32840a65bc18cb65
(2026-12-30 12:20 AM ET). Condensed.

## Scores
| Run | science | gate discipline | reproducibility | overall |
|---|---|---|---|---|
| RM-13 | 7 | 9 | 9 | 8 |
| RM-14 | 8 | 8 | 9 | 8 |
| QuantumHeH v0.1 | 8 | 10 | 9 | 9 |
| **WHOLE** | 8 | 9 | 9 | **8** |

## k(T) table (cm^3 molecule^-1 s^-1), Gemini's verified rows
| Reaction | source | 1000 K | 1500 K | 2000 K |
|---|---|---|---|---|
| H2 + OH -> H2O + H | FFCM-1 / Baulch 2005 | 2.16e-12 | 7.07e-12 | 1.46e-11 |
| O + H2 -> OH + H | Baulch 2005 | 2.10e-13 | 2.78e-12 | 1.26e-11 |
| H + O2 -> OH + O | Hong 2011 | 7.79e-14 | 1.02e-12 | 3.67e-12 |
| H + O2 -> HO2 (k_inf) | Troe 2000 | 1.61e-10 | 1.93e-10 | 2.19e-10 |
H + HO2 (both channels) and OH + HO2: A factors UNVERIFIED by Gemini.
Claude note: the four verified 1500 K values agree with RM-15's frozen
references (7.589e-12, 2.787e-12, 1.092e-12, 1.934e-10) within 7%.

## Main points
- RM-13: TRANSFER raised, not lowered, the H2+OH and O+H2 crests relative
  to its ATCT control, so expecting more H2 consumption was backwards.
  Crests sit at r_HH = 0.74144 A (patch boundary), not at the stretched
  true saddles (Kraka/Gauss/Cremer 1993; Zanchet arXiv:1906.01497).
- RM-14: 78% of late HO2 comes from triples present at t=0; recrossing
  dominates graph losses; bath period P is confounded with gas T.
- QCT rate comparison is the right next test, on isolated encounters
  (no bath redraws, strict >2.5 A exit) — this is what WA/RM-15 did.
- HeH: offline HOLD correct; realistic mitigation in 20 QPU s is TREX,
  optionally 2-point ZNE; PEC/QESEM unrealistic.

## P0 / P1 / P2
- P0 refit saddle geometry (stretched H-H) before more bath runs.
- P0 isolated bimolecular QCT vs the table (done by WA in parallel).
- P0 do not submit QuantumHeH v0.1.
- P1 decouple bath period from temperature; P1 pull FFCM-1 A factors for
  H+HO2 and OH+HO2; P1 model the HO2+OH submerged saddle (0.191 eV,
  Liu et al. DOI 10.1021/jacs.9b12467).
- P2 keep STO-3G HeH+ out of ReactiveMD.
