# FB | Prospective exact comparison of the XB-8 walk | 2026-12-27

Local freeze before first execution. Base 2688319f0f1e4514d2fa229800e6a20cd03a5aea.
The FB brief is at 8f0c29a463bca2f8db3108327d9b746eb359176d.
SHA-256 of runs/2026-12-27_walk_crossed8_REGISTRATION.md
eaf6f44c8177d5f5db7c05c57292d96006c49522c2c323bae30ef8d255e228b4
SHA-256 of impl/walk_crossed_ref.py
82edee0a66d6aa60f156025ed07558bf44f99a6ee25ef21e788f92a4f66dd3e3

The reference was written from the XB-8 registration. Before freezing,
project reading was restricted to that specification, permitted QuantumWalk
and LatticeEM contract text and extracted walk_magnetic rule docstrings.
Neither walk_crossed.py nor walk_crossed8.py was opened. No trial, import,
packet preparation or evolution. Hash this record before crossing that
boundary. Record both hashes outside this file and pin them in the harness.
Never amend this record or the reference to resolve a disagreement.

## State prediction

In table order use (L,e,b,w) equal to

    16  1  16 20
    16  2  16 20
    16 -1  16 20
    16  1 -16 20
    32  1   8 28
    16  0  16 20
    32  0   8 28
    16  1   0 20
    16  0   0 20

Expect identity at launch and after each of 6w hops in A and B. Each
implementation prepares its own initial data. Use a fixed adapter for
production storage and API conventions only. Origin is the centre. Use
increasing X east and Y north, E,N,W,S, coefficients 0 through 127 with
i=z^64, a unit in each slot of V delta and no scaling of V. Apply the
single exact floor. Interpret the launch as an unnormalised sum with the
pure reversing shift, then transform the complete A packet into B. Use
the old tick for the link and the common implicit divisor 2^t. Advance
both gauges separately without resets, correction or phase alignment.

Compare every signed coefficient, zeros included, without tolerance or
hash substitution. Count mismatching slices, transitions whose output
differs, and unequal coefficients. On disagreement keep counting through
the terminal slice and report a first witness with location and both
values. Reject missing rows, shape errors and incomplete comparisons.
Also check exact B=z^(-bXY)A on every reference slice pair. Expect
2,352 gauge-specific transitions, 18 launches, 2,370 compared slices,
4,503,552 channel polynomials and 576,454,656 scalar comparisons with
zero differences, plus 1,185 gauge checks. This is a dynamics check,
independent of the original drift thresholds or physical interpretation.

## Sensitivity and preservation

Use one independent edit at a time to the frozen reference in memory.
Exercise at least 12 distinct faults against production with the same
exact comparator and clean matched prefixes. Probe preparation (radial
floor, chirality, phase, level constants or shift), coin, reversal,
transport (electric sign, timing, suppression, both magnetic links,
conjugation, seam), gauge and ring signs. A kill requires a value
difference on a valid slice. An exception, structural error or timeout
cannot kill. Prefixes may stop at first difference. Report survivors.
Test signed powers, a raw basis/seam hop, the b=0 third arrival,
coverage and the comparator itself. Engineering PASS requires clean
agreement, gauge identity, passing focused tests and at least 12 kills
with no survivors or errors in the selected suite.

Keep all existing files unchanged. Where available, replay XB-3 through
XB-8, DB and EA and check stdout against archived bytes. Distinguish the
original scientific verdicts from replay integrity. Use local CPU only.
