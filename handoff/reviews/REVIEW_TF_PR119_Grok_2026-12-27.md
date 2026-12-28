# REVIEW TF: PR 119 (Grok, grok.com), saved by Claude

Chat: https://grok.com/c/dcbc39ae-935b-495e-9914-6407d85cef4a (thought 17m 19s). Reviewed commit 9adeaa0 (branch claude/project-thread-rgppd6). Environment Python 3.11.2 + NumPy 2.3.5; every expected stdout SHA-256 matched.

## Reproductions (stdout SHA-256 / exit), all match the expect list
- walk_magnetic_differential.py 8deadb9e... / 0; 20/20 mutants, 0 diffs on 3864 transitions / 2048 frames.
- walk_light_chiral.py 3d5e7f13... / 0 (DB sweep PASS, max |pole| 3.04e-7); chiral mutants e9ede38c... 30/30.
- walk_plasma3 946a29bb..., walk_plasma4 e52ef87b..., walk_light5 ff134816..., walk_light6 52c38502...: all PASS, exit 0.
- spectral_xb34 c9e8521f... / 1 (P2 and BC_strict FAIL as registered).
- walk_light5_mutants 25/25, walk_light6_mutants 34/34. No survivors.

## WE-AB-1 recount from raw.json (RuntimeDecoder)
X_0 8093/99, X_pi 368/7824, single_0 4415/3777, all0 8121/71, all1 238/7954. Matches the run note (contrast 7725/8192, PPP). Origin UNVERIFIED as stated.

## XB-6 instability map re-run
64x64 grid, unstable fraction 0.837/0.846/0.866 at s=1/2/3; registered values (U1 0.05391, U2 0.04619, U3 0.07133, gamma(0.01,0)=0.0229) match exactly.

## Scores
Physics 9, Exactness 9, Engineering 8.5, Tests 9, Clarity 8.5, Honesty of limits 9. **WHOLE 8.7.**
P0 none. P1 none. P2: spectral_xb34 BC_strict FAIL (registered known limit, keep visible); Python 3.11 vs 3.12 note only.
