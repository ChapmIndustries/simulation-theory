# TD | Named-law refactor and UH regression checks

2026-12-29. Compare a clean checkout of ada99f7cbb07e33c69f055ef9fd7fe8e85eb10db
with the proposed source tree in separate processes. This is software verification.
The published studies and their scores remain frozen. No parameter tuning.

Before seeing new runs, require exact equality of these deterministic bytes.

- RM-4. All H0, H5, H11 and water, 65536 blocks each. SHA-256 of concatenated
  binary boundary roots 1..65536 and terminal root. Check against published data.
- RM-5 and RM-7. Both registered seeds each, ticks 0..4096 inclusive.
  Separate SHA-256 of gas and ledger root streams, terminal roots, exact postings
  and momentum. Include the uncooled boundary, with no extrapolation to later ticks.
- RM-8. M384 first 16 blocks. Projection and counts-plus-posted digest as in
  the registered runner. Require native, Python, fixed-law projection and undo checks.
- RM-9. R and P through 8192, exact gas and ledger checkpoint roots at
  0, 4096 and 8192, replay and compare deterministic checkpoint data (exclude CPU).
  R ledger at 4096 must be 4ef58b7d84440281d9e36cec892e5be4279c2ec15d876dc3b891925a8d64f5b2.
  Check the published receipts wherever checkpoint values are available.

Require unchanged forecast seals. Check regeneration separately against published
bytes where practical. Run complete touched test modules, XB-9b import coverage,
Ruff and mypy on src. Require the clean tests to pass and the UH cut and bin
mutants to fail by assertion when applied singly to isolated copies. Record failures,
environment problems and retries. A pass here makes no new physical claim.
