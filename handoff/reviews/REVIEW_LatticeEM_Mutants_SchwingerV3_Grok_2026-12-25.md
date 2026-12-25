# SF review: lattice EM mutants + Schwinger v3 outside read 1 (Grok, 2026-12-25)

Saved by Claude from https://grok.com/c/cbdaf3ef-5074-4fa4-a7f7-b1e4ef981f45 (condensed; numbers as Grok reported them). Base commit 5eb2f00.

## Part 1: lattice EM v0.1
- Adversarial states (3x3 up to ~2^60 in the pure path, forced ties with 100 tokens/node, 150+ random 3x3/5x5, 10^12 tokens): A1 and A2 held every tick. (Claude: TA later found two NumPy-only overflow cases at 2^62-2^63; fixed by exact arithmetic + atomic rejection.)
- Six real mutants applied in place, all killed: round half-up (3 failed), Ampere before Faraday (2), flipped +x current sign (3), reversed tie order (1, vectorised match), wrong periodic roll in step_arrays curl (2), flipped Ampere sign on ey (4).
- Re-ran experiments/lattice_em_run.py: dispersion, anisotropy (1.0002 to 1.0517), energy drift (+0.00384/10k at amp 5000), capacitor (no overshoot) all match the run note.
- Scores: contract 9, code 9, tests 9, physics claims 8 (quantify the energy lost to moving tokens: now booked as derived heat A4/A5, and v0.2 adds inertia).

## Part 2: Schwinger n4-v3 registration draft
- All checks, margins and decision rules fixed before data; probes cannot change the primary verdict (test_no_diagnostic_overrides_primary); one submission, partial = INVALID; nothing loosened vs v1/v2.
- Tests: 14 passed, 14 skipped (no qiskit in its sandbox).
- Recommendation: FREEZE, no required edits.
