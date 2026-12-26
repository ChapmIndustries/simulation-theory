# XE-1 | Independent CoupledBlock v0.2 replay | 2026-12-25

This is a prospective equivalence check of known laws and WA-1 targets. No
XE dynamics or tests have run. Record the SHA-256 of these UTF-8 LF bytes
before execution. Keep this registration and the reference fixed on failure.
The engine was frozen before reading the project engine, tests or WA-1.
Only the adapter, tests and reporting may use project code after the freeze.

- User pin dfe5e537db9f6ac7384b47ecdf3ab6af032477c1.
- Reference impl/backreaction_ref.py SHA-256
  b70d16bd284e87f5024c150e0851cce53c12f2ad17fd76e435a1018310732237
- Project src/simtheory/contracts/backreaction.py SHA-256
  84c8773081e721490c982921ce96dcfe0f506bc0e3f3e9951a64fa0d75f9e581
- Incorporate all WA-1 inputs and gates in
  runs/2026-12-25_walk_backreaction_REGISTRATION.md SHA-256
  1c29edbe6b4f3bab5376d28d41c71df98df625e36fbaee0270c542f01838802f

## Prediction and decision

From identical inputs the two histories agree exactly. For each old field
use B' = B - curl(E)/4 and A' = A - E/4 + grad(T) mod 4. After rotation,
mix and permutation, each directed departure carries (K/2^m') |z|^2.
Net the opposing departures. Predict equality with J from the arriving
channels on each positive edge. With N the minimum adjacent ion count and
M = 2^32, p' = p-E on conductors and zero otherwise. Grant the signed
nearest-even requests N p'/M from old donor stocks in E,N,W,S order.
Predict E' = E + curl^T(B') + F - J and neg' = neg - div F. Compare F to
the value implied by the project Ampere update, including clipped grants.

Require zero pointwise joint Gauss and continuity errors, exact norm n0 2^m,
mobile charge K n0, unchanged ions, beta and species totals. Check
U = M (E.E + 4 B.B - B.curl(E)) + sum N p (p-E) and
U' - U = (E+E').[M(F-J)-N p'] with no tolerance. Compare every decoded
field, header, link and channel, K, beta, EM root, inner v0.1 root and joint
v0.2 root including genesis. Use native digest bytes in each domain.
Replay both histories fresh from inputs and require identical states and
roots. Never restore a successor from the other engine. Report SHA-256 of
concatenated raw v0.2 roots by group in the order below, ticks increasing,
first pass only. No fitted constants. Any discrepancy, missing case,
unexpected rejection or skipped tick fails. Report the first divergent
input and step, reduce to a minimal witness if found. No seed replacement.

## Frozen plan

1. WA-1 in its runner order. Strip size 5, density 0 then M, q=1 then -1,
   K=8q then 0, four steps. Packet size 15, vacuum, q=1, K=1024 then 0,
   six steps. Base then changed gauge per case, chi_t = xy+(t+1)x+t^2 y+1
   modulo four. Demand all 20 histories, 88 transitions, 108 snapshots,
   7000 site transitions and 54 v0.1 control snapshots before replay. Require
   gauge covariance, detector weights (1,9) versus (9,1) over 50, origin
   B4 = -11q versus zero, packet B_t = K/4^(t-1) at (4,6+t-2) for t=2..6
   and U_t = t M K^2. Check all other WA-1 targets with its unchanged runner.
2. Exactly 2400 valid independent random starts, Python random.Random with
   individual seed 0x58450000+i for i=0..2399, widths and heights 3..7.
   Stratum i mod 6, 400 per stratum. One step each for heterogeneous dense
   ions, dilute capped donors with insulators, half-density ties, and
   vacuum with general flux. Four steps each for scaled vacuum and full
   density. Thus 4800 transitions, 7200 snapshots, excluding replay.
   Independently draw Gaussian pairs, local permutations, temporal grids,
   signed phase charges and source strengths, including zeros. Use both
   supplied and lifted links. For general B use curl(A)+4r. For low-stock
   and vacuum use E proportional to curl^T of a scalar. Else set
   neg = pos - div E with sufficient stock. Keep E divisible by 4, and
   K divisible by 2 per scheduled mix. For four-step cases use initial
   E,B,p multiples of 4^4, flat Z4 links and K a multiple of 4^4 * 2^4.
   At most one factor four is lost per tick. Demand actual clipping,
   half ties, both signs of K, K=0, mixes, routing and both link modes.
   Fix generator code and record its digest before the run.
3. Additional checks outside those counts. Require the three worked examples
   in CoupledBlock v0.2 section 5, rejection of the seventh sourced packet
   step without parent change, signed rounding, limiting, wide cancellation,
   equal counterflows and nonzero circulation. Require agreement on
   nonintegral scaling, invalid phase/route, nondivisible input and true
   overflow rejections. Missing or failed checks fail XE.
4. Require the named clean project regression suites and XE tests green,
   the unchanged WA-1 runner green and at least five actual source mutants
   caught by the project's backreaction_mutants.py after clean witnesses.
   Also probe XE directly with edited copies, separately from version guards.
   No import, digest or collection failure counts as a kill.

## Commands from repository root

    PYTHONPATH=src python -m experiments.backreaction_differential
    PYTHONPATH=src python experiments/walk_backreaction.py
    python -m pytest -q tests/test_{backreaction,backreaction_oracle,backreaction_ref,backreaction_differential,coupled_block,coupled_block_differential,lattice_em,lattice_em_differential,plasma_work,quantum_walk,quantum_walk_gauge}.py
    python experiments/backreaction_mutants.py
    PYTHONPATH=src python -m experiments.backreaction_differential --mutants

Use Python 3.11+ and the repository dev and fast extras for regression tests.
The XE engine and command-line differential use the standard library only.
The shell brace expansion above assumes Bash. This check establishes finite
agreement on the tested histories, with no claim of a general proof.
