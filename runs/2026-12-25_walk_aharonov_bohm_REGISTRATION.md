# TC-AB-1 | Exact two-arm walk | 2026-12-25

Pre-execution registration for the classical reference. Base `5eb2f00191454c29583a7e6c5cc93e04e7107a13`.
The table below is derived by hand. Fix its file hash in the conversation before any walk execution.
This is a deterministic prediction check. No shots, fitting, selection of times or hardware.

## Inputs and timing

Use the same static, periodic 12 by 10 LatticeEM vacuum snapshot at EM tick 0 for all nine walk ticks
of each case. Set only `bz[4][4] = f` and `bz[4][8] = -f`, for f in 0, 1, 2, 3. Use unit positive
charge. Positive x points east and positive y north. A positive plaquette loop goes east, north,
west, south. Its link exponents sum to bz modulo four. In the gauge with all horizontal links zero
and vertical prefixes starting at x = 0, the nonzero candidate links are north from (5..8, 4),
each with exponent f. Construct links from the snapshot. Supply no flux parameter to the walk.

Inject (E,N,W,S) = (u,v,0,0) at (2,2). At ticks 1 and 9 apply the normalized Hadamard to each
ordered pair (E,N) and (W,S). Tick 5 swaps E and N at (6,2) and (2,6), leaving W and S unchanged.
Use identity elsewhere. Every tick includes a one-link shift after the coin. Two routes of length
eight meet at (6,6) in different channels, with incoming E = u-v and N = (u+v)i^f in stored units.
The two tick-9 positions are D+ = (7,6), D- = (6,7). All other positions must have zero weight.

## Fixed predictions

For each input, the integer weights are |(u-v) +/- (u+v)i^f|^2. Divide each member of the pair
by D = 4 (|u|^2 + |v|^2). K separates all four fluxes at one detector. X and Y are balanced controls.

| Input | u | v | D | f=0 (+,-) | f=1 (+,-) | f=2 (+,-) | f=3 (+,-) |
|---|---|---|---:|---|---|---|---|
| K | 1+i | -i | 12 | 8,4 | 10,2 | 4,8 | 2,10 |
| X | 1 | 0 | 4 | 4,0 | 2,2 | 0,4 | 2,2 |
| Y | 1 | -i | 8 | 4,4 | 8,0 | 4,4 | 0,8 |

## Decision and replay

Run `PYTHONPATH=src python experiments/walk_aharonov_bohm.py` from the repository root.
Require all 12 cases, both raw weights and D exactly as above, no leakage, and the following checks.

- Periodic curl agrees everywhere. The oriented loop exponent equals f modulo four.
- All electric links and all plaquettes touching any perimeter or detector vertex have raw field
  zero. The snapshot root stays unchanged. Check the actual support follows the two arms.
- At every tick including zero, weight equals the initial norm times 2 to the number of mixing
  ticks. Repeat in the static gauge chi(x,y) = (x*y + 2*x + y + 1) mod 4, transforming both links
  and input. All site and channel weights must agree and amplitudes must transform covariantly.

A complete exact match is PASS. Any mismatch is FAIL. An incomplete run cannot pass. Report any
first discrepancy and preserve these targets for any correction or replay.
