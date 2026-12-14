# Review by Grok: mean-field width solver, 20 new broken validators, version 0.2 of the tampered chains (pull request 63)

Condensed and saved by Claude, 2026-12-14 8 AM ET run. Source chat: https://grok.com/c/43fd6023-e52d-4995-91bd-eacdbdeab2ab
(Grok could not write to Drive). Pinned commit e275323. Grok states it cloned the repository and ran the code; Go was
not available in its sandbox. Everything below marked "rerun" was rerun by Claude before use.

## 1. Mean-field solver

Grok delivered `experiments/width_meanfield.py` complete (no elisions this time). Its printed output:

| W | sweeps | residual | u_max | Q | rho | F |
|---:|---:|---:|---:|---:|---:|---:|
| 8 | 616 | 9.8e-14 | 0.02164254 | 3.84688240 | 1.38465205 | 1.29834096e-03 |
| 10 | 615 | 9.9e-14 | 0.02569846 | 2.95679033 | 1.40628603 | 1.30373375e-03 |
| 12 | 640 | 9.5e-14 | 0.03074142 | 2.48567034 | 1.42109025 | 1.30187210e-03 |
| 14 | 680 | 1.0e-13 | 0.03665418 | 2.20543803 | 1.43185882 | 1.29509460e-03 |
| 16 | 760 | 1.0e-13 | 0.04334119 | 2.02424796 | 1.44004473 | 1.28470051e-03 |
| 18 | 890 | 1.0e-13 | 0.05071494 | 1.89936698 | 1.44647827 | 1.27151833e-03 |
| 20 | 1041 | 9.8e-14 | 0.05869165 | 1.80873880 | 1.45166832 | 1.25613578e-03 |
| 24 | 1373 | 1.0e-13 | 0.07613321 | 1.68600852 | 1.45952820 | 1.22048685e-03 |

Against the measured Q of 2.61, 2.07, 1.86, 1.71 at 12, 16, 20, 24 rows the gaps are 0.124, 0.046, 0.051, 0.024.
Grok: the gap shrinks with width; no power law can be read from four points. Rerun and reading:
`runs/2026-12-14_width_meanfield.md`.

## 2. Mutation matrix

Grok reran the 44 (43 caught, survivor F2) and wrote 20 new one-line faults P1 to P20 for `impl/c/stledger.c`
(number parsing, ranges, arguments, self-test, checked arithmetic, the ok count, obstacle and hex parsing). Its
result against the 476 cases: 13 caught (P3 2 cases, P4 27, P5 156, P6 1, P7 1, P8 2, P9 1, P10 1, P11 1, P12 9,
P13 3, P14 2, P19 1), 7 survive (P1 upper-case seed refused, P2 self-test digest changed, P15 unsigned leading
zero, P16 signed overflow, P17 unsigned overflow, P18 negative tick count, P20 self-test always succeeds).

Used: all 20 are now in `experiments/validator_mutation_matrix.py`. Claude's rerun and what changed (P5 rewritten,
five survivors are outside the verify command and are caught by command checks, P1 caught by a new case) is in
`runs/2026-12-14_validator_mutation_matrix.md`.

## 3. Version 0.2 of the file

Grok's diff: a forced chain whose threshold equals the draw of an eligible cell, a 1,048,576-character line,
firings as 2^64 and value plus 2^64, impulse fields as 2^63 and -2^63 - 1, a second forced chain with an obstacle.
Its count: 754 cases, C and Python 754 of 754, the F2 mutant caught by 92.

Used with changes: the two extra chains are added as six boundary cases instead of two full sets (510 cases, not
754, and the megabyte line appears once, not six times); a draw-plus-one chain and a forged block 1 were added as
ChatGPT's P1-ENG63-01 asks; the obstacle chain uses threshold 2^32 and asserts that obstacle cells would have fired.

## 4. Whole-repository engineering score: 8.5

Agreement of the implementations 9.5; tests, golden files and mutation coverage 8.0 ("matrix excellent; parser,
self-test and overflow edges thinner, as the survivors show"); structure 8.5; documentation and reproducibility 9.0.
Missing for 9.5: mutation or fuzzing of the parsers and self-test paths, CI that builds and runs the Go tool, more
boundary cases, a registered comparison of a closure with the width laboratory. (CI already builds and runs the Go
tool; Grok had no Go in its sandbox.) This is below its 9.1 of the previous round: the survivors it found lowered it.
