# Lazy tie bits: hash only head-on pair states (2026-12-12)

Command: `PYTHONPATH=src python experiments/lazy_tiebits.py` (Linux container, Python 3.11+, NumPy).

| box | faithful tick, all tie hashes | faithful tick, lazy tie hashes | speed-up | cells hashed |
|---|---|---|---|---|
| 128x128 | 11.1 ms | 0.8 ms | 13.1x | 5.89% |
| 256x256 | 44.3 ms | 3.3 ms | 13.5x | 5.97% |

Theory: fraction of cells in a head-on pair state at density 0.25 = 3 d^2 (1-d)^4 = 5.93%

## What this shows (Claude, 2026-12-12, about 00:40 ET)

- The tie bit changes the outcome only for the three head-on pair states, so a faithful engine needs the BLAKE2b
  tie hash for only ~6% of cells at density 1/4 (measured 5.9-6.0%, theory 3d²(1-d)⁴ = 5.93%).
- Skipping the other hashes is bit-exact with ruleset 1 (tests/test_fast.py) and makes a faithful NumPy tick
  about 12-13x faster. This recovers a large part of the ~70x that PROPOSAL_TieBitPRF_v0.1 sought from a new
  ruleset, with no consensus change. The PRF proposal should be re-justified against this baseline.
- It does not change the audit-overhead ratio from runs/2026-12-12_pos_audit.md: workers and auditors both
  hash only tie-state sources, so spot audits still cost about 6k/n of a region's tie hashes in expectation.
- Idea from ChatGPT's (GPT-6.2) review of PRs #10/#11.
