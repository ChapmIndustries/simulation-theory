# VERIFY | SA-SD collection | Claude | 2026-12-29 12 PM ET run

Base: main d7b6b78; collection commit ada99f7 on claude/project-thread-iqm0jy. All 37 ChatGPT files matched their SHA-256 lines (SA 15, SB 7, SC 7, SD 8). Only existing file touched: tests/test_reactive_md_v04.py (one test added, pure addition). SE (Roadmap/WP) was not collected: ChatGPT's own Drive approval check blocked the save and the file exists only as a chat attachment; TE redoes it.

Container: Python 3.13, venv from requirements/ci.lock, libgmp-dev; native _rm8 and _rm9 built with the run notes' g++ lines.

| Item | Re-run | Result |
|---|---|---|
| SA RM-9 | registration 7d60484b and forecast 9434690e hashes match; `experiments/rm9.py` trials, both sides, native kernel | see RM-9 line below |
| SB RM-10 | registration 5594b159 matches; prepare, molecules, fresh v6/v7, ignited v6/v7, score | every JSON line (minus CPU fields) identical to the handoff (48/48); score: M PASS, B PASS, P FAIL, overall FAIL (ignited deltas H2O 0, HO2 +1.125) |
| SC clean-room | `experiments/sc_clean_room.py 291207` (RM-7 key 291207, 4,161 rows) | stdout SHA-256 54a7b02c... identical to the handoff; 0 mismatched rows; PASS |
| SD QuantumH2 | `python -m simtheory.quantum.h2_curve` | minimum 0.73486521 A, -1.1373060512 Eh, depth 5.55499639 eV, overbinding 16.95% vs rounded experiment, all as handed off; E(0.74144 A) = -1.137270 Eh agrees with the textbook STO-3G FCI value |
| Tests | 7 new/changed test files | 147 passed; ruff clean on new .py; mypy src clean |

RM-9: all 160 trial checkpoint lines (both sides: counts, kinetic energy, defect, ledger root) identical to the handoff apart from CPU columns; `finish` rewrote runs/2026-12-29_rm9_R.json (333e3eff), _P.json (31fc053a) and _receipts.json (0a4fa5bc) byte-identical to the delivered files. Gates Q, I, E, T PASS; C and W FAIL; endpoint gap 32, late gap 31.669; registered FAIL reproduced (R ends 46 H2O with 77 H2, P ends 78 H2O). 4,529 trajectory CPU s here.

Reviews collected: Grok UH (RA-RD: A 8.5, B 8.2, C 8.5, D 8.7; survivors bath_forecast2 `i <= cut`, reactive_fast bin `2*Q+2` -> TD), Gemini UI (RM-7 5, RM-8 8, XB-17 9, WHOLE 7; P0 refit v0.7 against ATcT -> TA; P1 two-qubit H2 hardware test -> TC; RM-8 speedup caveat: native forced-8 control is 1.44x, not 3.94x).

No score change: the chemistry runs are honest FAILs (start dependence persists over 52 ps; v0.7 HO2 terms change little), the clean-room adds independent confirmation of existing laws, and QuantumH2 has no hardware run yet.
