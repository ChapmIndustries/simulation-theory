# Q4 pilot result: collision tie bits show no agreement beyond chance | 2026-12-20

Registration: `runs/2026-12-20_tiebit_correlation_map_REGISTRATION.md` (written by ChatGPT, pushed in
commit 2b0f872 before any pilot run; Grok's registration review: FREEZE AS IS, soundness 9/10, extra
tests in `tests/test_registration_review_grok.py`). Code: `experiments/tiebit_prf.py --correlation-map pilot`.

Run by Claude on 2026-12-19 8:13 PM ET (2026-12-20 01:13 UTC) at commit 49d1394, once, after the
control. Python 3.13.18 and NumPy 2.4.6 (the registration asked for Python 3.12; the map uses only
SHA-256, BLAKE2b and integer NumPy operations, so the version cannot change a bit, but we record the
deviation). Elapsed 1.8 s.

| Item | Result |
|---|---|
| Copied-bit control (offset (1,0,0), excess must be +0.5) | PASS |
| Inputs | 8 seeds x 64 ticks x 64 x 64 cells (2,097,152 tie bits) |
| Cells in the family | 64 offsets, 802,816 to 1,048,576 disjoint pairs each |
| Alarms (outside the simultaneous 95% Hoeffding-Bonferroni limit) | 0 of 64 |
| Largest departure | offset (tick 8, r 8, q -8): excess -0.00138 against limit 0.00221 (0.63 of the limit) |
| Mean of abs(excess)/limit over the 64 cells | 0.21 |
| **Status** | **PASS** |

What this shows: at the 64 registered separations in space and time, the ledger's collision choices
agree as often as fair independent coins would, to within about 0.2 percentage points per cell.
What it does not show (from the registration): general statistical independence, or anything about
effects on viscosity. Full per-cell data: `runs/2026-12-20_tiebit_correlation_map_pilot.json`.
