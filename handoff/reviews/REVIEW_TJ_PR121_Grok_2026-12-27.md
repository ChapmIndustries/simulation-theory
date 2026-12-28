# REVIEW TJ: PR 121 (Grok), saved by Claude 2026-12-27

Chat: https://grok.com/c/4de3be03-b990-489f-b60b-fa7e9df84d92 (brief at ffa969f handoff/briefs/BRIEF_TJ_ReviewPR121_Grok_2026-12-27c.md).
Environment: Python 3.11.2 + NumPy 2.3.5, ~2 GiB sandbox. Saved by Claude from the chat; condensed, numbers copied verbatim.

## Re-runs
- walk_radiate9.py (parallel): pool killed (OOM / BrokenProcessPool) after the 150 B header; sequential copy still running at report time. Full e448baa4 stream NOT reproduced by Grok (Claude reproduced it in the 8 AM run).
- FB crossed differential (experiments.walk_crossed_differential): completed, 2461 B, five pin lines verified, all nine cases both gauges `coefficient_diffs=0 gauge_diffs=0`, "FB differential PASS".
- Explorer: node tests/walk_crossed_lab.test.js exit 0 (3403 B c731644f...), node tests/walk_light_turn.test.js exit 0 (1783 B d542b842...), pytest tests/test_explorer_fd.py 6 passed.
- walk_instability.py: not re-run to completion (memory). The 3.10 hash difference stays open (GB explains it, see GB handoff).

## XB-9 verdict
FAIL is the correct verdict against the frozen text; no bug in walk_radiate.py or radiate_metrics.py fabricates it. The prediction is the weak point: K + H + support is conserved but the support account can supply energy, so signed-K loss is not implied.

## Mutants of impl/walk_crossed_ref.py
Eight single-expression mutants (no wrap negation, arrival slot, seed phase sign, unsigned return link, identity coin, swapped directions, doubled electric, skipped reframe) compared on L=16 e=1 b=16 launch + one step. Six differ immediately; mut6 (swapped directions) shows 0 diffs on that slice (symmetry), mut7 differs only for t>=1. NOT run through the full differential harness; Claude treats these as unconfirmed kills (no surviving mutant claimed).

## WE-AB-2
Addendum closes FE's barrier NO-GO. Before live: live-mode path, bound QASM/calibration hashes, software pin, barrier rule inside the frozen text. (GA delivers all four.)

## Scores
Physics 7, Exactness 9 (9-10 after FB differential), Engineering 8, Tests 8, Clarity 8, Honesty of limits 9, WHOLE 8.

## Findings
- P1 runners using ProcessPoolExecutor with object-dtype spinors (walk_radiate9.py:188 etc.) die on ~2 GiB machines; offer a sequential/low-memory mode.
- P2 XB-9 energy prediction not implied by K + H + support conservation; future registrations must price the support or drop the damping claim.
- P2 WE-AB-2 frozen text must include barrier rule, live mode, QASM/calibration pins.
- No P0.
