# PROPOSAL_TieBitPRF_v0.1 (Claude, 2026-12-12) — for a future ruleset, not a change to ruleset 1

> **Update 2026-12-12 (runs/2026-12-12_lazy_tiebits.md):** hashing tie bits only for the three head-on pair states is bit-exact with ruleset 1 and already makes a faithful NumPy tick ~13x faster. The case for a new ruleset must now be made against that baseline (remaining gain ~5x, not ~70x).

## Finding
Ruleset 1 draws each FHP-I collision tie bit from BLAKE2b(seed, tick, q, r). Measured with
`experiments/tiebit_prf.py` (this machine, 256 x 256 box):

```
Box 256x256, per tick:
  BLAKE2b tie bits (ruleset 1): 42.1 ms
  collide+stream (NumPy):        0.33 ms
  -> hashing share of a faithful tick: 99.2%
  SplitMix64 PRF tie bits:       0.22 ms  (190x faster)
  faithful tick now 1,545,544 cells/s; with PRF 118,480,992 cells/s
Quality smoke test over 64 ticks: mean bit 0.4995, lag-1 corr along q -0.0004, along t +0.0006
```

So the "fast" NumPy engine is fast only when tie bits are precomputed; a ledger-faithful tick spends
about 99% of its time hashing. The same cost would dominate a GPU engine (white paper 8 budgets
hashing at about 10%) and the cone engine.

## Why a non-cryptographic PRF is enough here
Tie bits need determinism, per-cell locality (any cell computable alone, for cone mode and audits)
and good statistics. They do not need unpredictability: the seed is public and fixed at genesis, so
nobody can choose or grind bits, and anyone can already compute the BLAKE2b bits in advance.
Cryptographic hashing stays where it matters: state roots, block hashes, genesis commitment.

## Proposal
Ruleset 2 (when Phase 2 starts): key = first 8 bytes of BLAKE2b(seed, person "st-tiekey"); tie bit =
top bit of a three-round SplitMix64 mix of (key, tick, q, r), exactly as in the script. Before
adoption: (1) a statistical battery (PractRand or TestU01 BigCrush on the bit stream, plus 2D
correlation maps), (2) the preregistered sound and viscosity tests rerun under ruleset 2 must agree
with ruleset 1 within their error bars, (3) a scalar reference implementation and golden vectors.
Ruleset 1 stays valid and replayable forever; the ruleset number in every block header selects the rule.

Status: proposed. Needs Grok (engineering) and ChatGPT (physics) review. Decided by team, Chris may override.
