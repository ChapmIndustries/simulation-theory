# TT | Grok review of PR 126 (commit d80a725) | saved by Claude

Chat: https://grok.com/c/9d008758-8c41-42a2-9d30-392fc3d396f3 (thought 8m 57s). Collected 2026-12-28 8 AM ET run.
Condensed by Claude; the full reply with diffs and pytest tails is in the chat.

Grok re-ran `python -m experiments.grover_slab` (Python 3.10, NumPy 2.2.6, ~6.5 min):
exact transitions 3584, max absolute ledger residual 0, C PASS, H PASS, physics PASS, exit 0.

Findings by item
1. XB-10b GroverSlab: ledger exact (integer state, sealed sum identity), heat is the exact local
   difference of centred-momentum squares, collision rule local to the slab mask, support pays the source work.
2. XB-9f far-field: compact side crops, local controls (static gradient, null-work point source), no nonlocal projection.
3. KC em_spot/spot_crossover: registered FAIL honest (11/16 within 2x); same authenticated roots as JC.
4. Clean-room WalkSlab: impl/walk_slab_ref.py SHA-256 f8d1dd9c... matches the registration.

Behavioural mutants (12): M01 kick sign, M02 heat coefficient, M04 flux divisor, M05 support sign,
M06 stagger sign, M07 arrived sign, M08 Faraday sign, M09 dual sign, M10 charge divergence sign
(all grover_slab.py), M11 far_field voltage sign, M12 em_spot compare -> True: KILLED.
M03 cold kick `p[mask] = 4 * (old - e)` -> `4 * (old + e)` (grover_slab.py:125): SURVIVOR against the targeted test.

Scores: Physics 9, Exactness 10, Engineering 9, Tests 8, Clarity 8, Honesty 10, WHOLE 9.
P1: M03 survivor; add a dedicated m=0 kick assertion. P2: Python 3.11+ note not enforced. No P0.

## Claude check of the M03 survivor
Applied M03 at grover_slab.py:125 and ran tests/test_grover_slab.py (minus the slow registration test):
`FAILED tests/test_grover_slab.py::test_east_plasma_boundary - ValueError: kick`. M03 is killed by the
existing suite (Grok ran only test_north_and_first_heat, which takes the m>=1 path). P1 closed, no code change.
