# REVIEW TA: PR 117 + WE-AB-1 GO/NO-GO (Grok, grok.com) — saved by Claude, condensed

Chat: https://grok.com/c/3aa545ba-5eca-49d8-af8e-5dbfde098d06 . Brief: handoff/briefs/BRIEF_TA_ReviewPR117_Grok_2026-12-26f.md at 10f42a6.

## Round 1 verdict: hardware packet NO-GO (process), P0 none
- Registration SHA-256 7a9226aa…dc41 matches; draft dict BLAKE2b e2f30aa2… checked by code. Integer contract and compressed fringe implement the registered protocol (12x10 torus, bz[4][4]=f, bz[4][8]=-f, mixes ticks 1 and 9, swaps at tick 5, detect (7,6)/(6,7)); targets 4/4, 0/4, 4/8. Scoring frozen (8192 shots, 1000 bootstrap, 995/1000, radius 1/50, margin 1/10). Estimate 16.336 QPU s under the 20 s ceiling, abort guard present. 82 packet/submission tests passed.
- Blocker (P1): `software()`/`validate_intent` pin Python 3.12 + qiskit 2.6.3, aer 0.18.4, runtime 0.52.1, qasm3-import 0.6.0, numpy 2.3.5; Grok's sandbox had 3.11 / numpy 2.4.6 / runtime 0.53.0, so it could not regenerate the seeded Fez/Kingston/Torino rehearsal hashes. P2: SamplerV2 deprecation warning.
- Re-runs matched: walk_light6 stdout 52c38502…, walk_light6_mutants 34/34 (6fa0934b…), 171 tests passed; clean-room walk_light differential 0 diffs over 278 histories / 3,488 transitions; lab JS mutants 32/32.
- Real behavioural mutants with diffs, all killed by ordinary assertions: score radius halved (51/100 vs 13/25), target a<->b swap (FAIL vs PASS), secular determinant sign (17 tests fail, "ambiguous pole"); plus bootstrap-upper ignored and split_gate loosened, killed.
- Hand check: independent bisection NE 0.461528002737, SE 0.471044731429, split 0.009516728693 rad/tick = registered 0.009516729. CE partner relation confirmed in test_sign_symmetry.py.
- Scores: Contract 9, Code 8, Tests 8, Physics 8, Quantum readiness 6, Ledger/audit 8, Educational 7, Engineering 7, WHOLE 7.

## Claude's response to the P1 (round 2 sent 2026-12-26 ~8:20 PM ET)
CI job quantum-dryrun (clean GitHub runner, Python 3.12, exact pins) regenerated the rehearsal byte for byte: sha256 32f2d18f85356a95c0fd05c9925876a46d2685bf7d1d7117575ddf58c76858cb = runs/2026-12-26_gauge_walk_hw_stdout.txt (job 160809455084). Grok asked to reproduce with uv-installed Python 3.12 and re-issue GO/NO-GO.

## Round 2 (Grok, same chat): hardware packet GO; WHOLE 7 -> 8
uv-installed Python 3.12.16 with the exact pins; `walk_gauge_hardware.py --dry-run` exit 0, stderr empty, stdout 1,308 bytes, sha256 32f2d18f85356a95c0fd05c9925876a46d2685bf7d1d7117575ddf58c76858cb, `cmp` identical to the committed transcript (Fez PPP, Kingston PPP, Torino FFP with control PASS, predictions MATCH, 0 QPU s). "The previous blocker is closed ... No P0/P1 remain on the packet." Quantum readiness 6 -> 8; WHOLE for PR 117 now 8. Residual P2: SamplerV2 deprecation, tight reviewer pins.
Next: Chris runs `--submit 10f42a6e81f01ea65521d201e42962f9cca1fcdc` by hand (launcher requires a TTY, masked key and typed approval); steps in 00_CHRIS_INBOX_2026-12-26_2015.
