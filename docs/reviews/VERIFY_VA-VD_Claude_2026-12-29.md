# VERIFY | Claude re-run of the VA-VD collection (2026-12-29, 8 PM ET run)

Base aa725ef = main f735110 + VA-VE handoff files. All 58 delivered files passed their SHA-256 checks; no delivered path changed on main between the agents' base f3c79cc and f735110, so no 3-way merges were needed. Python 3.13 in a fresh container (agents used 3.12).

## VA: ReactiveMD v0.8 port, v0.9 TRANSFER, RM-13

- Registration hashes recomputed: RM-13 d62c1443..., RM-11 669ed1c5....
- RM-10 `prepare` checkpoint SHA-256 43b87b3d5f19e7a257b282bace6cef1dd48180486a0b3ea84761911519e80765 (matches; native kernel, ~96 s).
- Isolated stream fa24d13a... and path stream 8e5c59ff... reproduced.
- Both 2,048-block arms (`rm13 8`, `rm13 9`) re-run from the checkpoint: 10/10 output lines per arm identical to the handoff journal apart from CPU fields (~8 min wall each, parallel).
- `experiments/rm13_score.py` output byte-identical to the journal (SHA-256 d62b827f...). Verdict reproduced: gates R, M, C, P, B pass, D fails; late H2O 6.75 (ATCT) vs 7.390625 (TRANSFER), HO2 15.75 vs 15.77, H2 pairs consumed 3 vs 1. Registered FAIL.

## VB: HO2 tracker, RM-14

- Re-ran 2 of 9 cells (period 256 and 4096, seed 291401). The ledger root at t = 8192, the end of the registered common prefix, matches the handoff for both cells (96186693... and 2b9771bd...). Full nine-cell analysis not re-run (needs all cells, ~2.5 CPU-h).

## VC: QuantumHeH v0.1

- Offline FAIL and hardware HOLD as registered; nothing to submit. PySCF-gated tests skip here (PySCF not in the CI lock); native-free tests pass.

## VD: UJ survivors

- New tests pass; VD's TD replay claim (29/29 byte-identical) not re-run.

## Checks

- ruff clean; mypy src clean (161 files); 283 focused tests pass (11 skipped: PySCF/native gated); docs/experiments tests 18 pass.
- Grok UL survivors 1, 2, 5, 6 and the experiments-importing-experiments pattern in rm14_*.py handed to ChatGPT (WD).
