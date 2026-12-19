# Ledger overhead: result against the registration

Run 2026-12-18 8:30 PM ET (2026-12-19 UTC) by Claude for Chris. Registration
`runs/2026-12-19_ledger_overhead_registration.md` (written by ChatGPT, SHA-256
cc8ed413...e2a5d) was committed to the branch at 7282b84 before any run here.
Runner `experiments/ledger_overhead.py`, test `tests/test_ledger_overhead.py`
(both ChatGPT, hashes match its manifest). Output `runs/ledger_overhead_default.json`.

This is the first complete default run; no rerun, no interruption, all validation
checks passed (B, C and D final bytes equal the scalar ledger replay; every
scheduled commitment equals the scalar state root; final root 708b2ad0...0d28d).

Machine: cloud container, 4 vCPU Intel Xeon @ 2.10 GHz, load average about 0.2
before the run, nothing else running. Disclosed deviation: the registration names
`python3.12`; this container has Python 3.13.18 (NumPy 2.4.6).

| Arm | What is timed | Median ms/tick | Min | Max |
|---|---|---:|---:|---:|
| A | NumPy step, SplitMix PRF ties on the full grid | 1.011 | 0.916 | 1.059 |
| B | NumPy step, lazy BLAKE2b ruleset-1 ties | 4.559 | 4.459 | 4.600 |
| C | B plus a state root after every tick (100 roots) | 95.669 | 93.344 | 96.389 |
| D | B plus a state root every 16 ticks (6 roots) | 9.920 | 9.866 | 10.226 |

| Comparison | Registered interval | Measured | Verdict |
|---|---|---:|---|
| C over B (primary) | +1,500% to +3,000% | +1,998% | inside |
| D over B | +90% to +180% | +118% | inside |
| B over A | +300% to +800% | +351% | inside |

All three registered predictions hold.

## What it means

- Committing the full 256 x 256 state after every tick costs about 91 ms per root
  in the reference implementation, about 20 times the physics step it records. The
  physics, including the hash-based collision choices, is now the small part; the
  scalar Python Merkle tree (131,072 BLAKE2b calls per root) is the dominant cost.
- Committing every sixteenth tick cuts the added cost to about 1.2 times the
  physics, at the price of leaving fifteen of every sixteen states without their
  own root (replay from the last root is needed to audit them).
- The hash-based tie bits cost about 4.5 times the fast pseudorandom source on this
  machine (B against A), but A follows a different trajectory and generates a full
  grid; this is an implementation comparison, not a ledger cost.
- This measures one implementation of state-root commitment only. Block assembly,
  validation, storage, network, audit and settlement are not in the clock (see
  white paper Appendix F, question 5, for those). It is not a lower bound: a
  vectorised or incremental Merkle tree that reproduces the same roots byte for
  byte is the obvious next experiment.
