# CE-v1 three-particle closure at density 1/4: registered result | 2026-12-22

**Verdict: CONFIRM.** The degree-three (three-particle) closure of the FHP-I collision vertex predicts
the running shear-stress excess over the Boltzmann value at both K = 16 and K = 64 in a periodic
64 x 64 box at channel density 1/4, within the registered margins. No parameter was fitted.

Registration: [runs/2026-12-21_triplet_closure_REGISTRATION.md](2026-12-21_triplet_closure_REGISTRATION.md),
frozen with its code at c4f6493 before the run. Reviews before freezing: Grok FREEZE (independent
recomputation at L = 4, 6, 8; registration 9), Gemini FREEZE WITH EDITS (edits made). Code:
experiments/fhp_triplet_closure.py on the shared library src/simtheory/fhp_closure.py (ChatGPT HA
refactor; smoke JSON byte-identical to the reviewed pre-refactor code).

Output: [runs/2026-12-22_triplet_closure_registered.json](2026-12-22_triplet_closure_registered.json)
holds every summary field plus each seed's two excess errors. The full stdout (both 65-entry curves for
every seed, 12,333,594 bytes, SHA-256 59b1fe714870736822ccdc8c246805b08fcb34f7a1b171fc21450410023736db)
is in the project's shared folder as data/ce_v1_triplet_closure_stdout_2026-12-22.json.gz.

## Execution

Run once at c4f6493, Linux, Python 3.13.18, NumPy 2.5.3, GCC 13.3.0, four AVX-512 cores,
ST_FHP_NATIVE=1, BLAS threads 1. Smoke first (SMOKE, two records, byte-identical to the
pre-refactor smoke). Registered run: exit 0, wall 20 min 7 s, user+system 80 min 3 s
(4,803 CPU s, within the 27,760 CPU s cap).

## Result

| Quantity | K = 16 | K = 64 |
|---|---:|---:|
| Pair (degree two) prediction | 0.020102148 | 0.033029868 |
| Degree-three target | 0.020450990 | 0.033830703 |
| Measured mean E_K | 0.020463922 | 0.033875139 |
| Mean error m | +0.0000129 | +0.0000444 |
| Half-width h = 2.25 x SD / 64 (SD 0.002308, 0.004318) | 0.0000811 | 0.0001518 |
| abs(m) + h vs margin | 0.0000941 <= 0.00017 | 0.0001962 <= 0.00038 |

Gates: 4,096 records (CE-v1/0000..4095, 4,000,000 updates each), finite, conservation of mass and
both axial momenta in every seed, early-lag gate pass (largest deviation from (175/256)^t / 4 at
t = 0, 1, 2 is 0.0000077 against 0.001). Both endpoints CONFIRM, so the joint verdict is CONFIRM.

## What this does and does not show

Three registered tests now agree at density 1/4 in this box: CC-v1 (pair closure, first 64 ticks),
CD-v1 (pair closure, later-time contrast) and CE-v1 (three-particle closure, both endpoints at the
tighter margins). The measured excess over the pair prediction is 0.000362 at K = 16 and 0.000845
at K = 64; degree three predicted 0.000349 and 0.000801.

Post hoc, not registered: (1) the pair prediction alone would be about 5.6 half-widths low at
K = 64, so the three-particle terms are needed and resolved. (2) ChatGPT's 8 x 8 extrapolation (GB)
suggested degree four might add about +0.00048 at K = 64; the measured error +0.000044 ± 0.000152
makes an addition that large unlikely in this box. The degree-four prediction on the full 64 x 64 box
is being computed separately (brief IA) and will be registered before any further data are taken.

This is a finite-box statement about equilibrium FHP-I at one density. CF-v1 asks the same question
at density 1/8 where the degree-three correction over the pair is much larger.
