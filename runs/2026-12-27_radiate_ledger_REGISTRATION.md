# HD | Radiating walker on the reference ledger | 27 December 2026

Base 4ea780eb4521ae047cc98f67e29d63a30f29d300. Brief at
3ac7ed84a872bdd25e8d63cb95498bf8e434bd0d. Freeze these LF bytes and
log their SHA-256 before running predictions, including tests and timings.
The unmodified walk_radiate.py SHA-256 is
32b9c7c2db69114eabc5b305f7307f8d954127cb435875df908c4ab9155ce6e9.
This is an engineering check of rule 0x52500008. XB-9's damping result
stands. Its published ledger_sha256 covers 125 energy records only.
No full-state Merkle targets were found. The new roots are outputs.

## Decisions fixed before execution

* Use an exact integer commitment to the settings, clock, scale, every
  local array and all five account vectors. Use domain-separated BLAKE2b-256
  leaves and nodes, promoting an odd last item. Use the existing block
  bytes, zero reserved fields and producer, and a separately trusted
  genesis root. Regenerate genesis from the ungauged Gaussian launch.
  Validate parents and re-execute one tick before accepting a child.
* Reproduce the 96 by 96 XB-9 launch in gauge A, feedback ON, at q=16
  and 32 through tick 32. For each, compare every root including genesis
  with a separate bare Radiator trajectory. Require accepted replay,
  launch norms 1099510193681 and 1099511862742, respectively, first link
  changes at ticks 11 and 16, and agreement at the printed precision of
  the four tick-31 account entries for each ON case in the XB-9 run note.
* Also run 32 ticks on a 16-square torus, q=16, gauge B, feedback ON,
  with the seam launch from test_walk_radiate9_oracle.py. Require exact
  agreement with a scalar calculation of local fields, spinor and
  accounts at every height. Require two fresh Python processes with
  different hash seeds to produce byte-identical 33-header text.
  Check the verifier on honest and altered input.
* Reject edits to a spinor coefficient, link, support, ordering, law,
  checkpoint, reserved fields, anchor or canonical representation.
  Include rehashed false children and false claims under good headers.
  Require failed acceptance to leave state and history untouched.
* Run existing ledger and verification tests, Ruff on src, tests and
  experiments, and mypy on src. Compare tracked files to the base,
  except for the ledger and CLI integrations. Check old dispatch paths
  and protected dependencies. Keep all old physics, registrations and
  transcripts byte-identical. Distinguish source and stored-byte checks
  from any actual stream regenerations. No live hardware or IBM access.

## Timing

Use the same 16-square seam case for five paired 32-tick runs, alternating
bare first and ledger first after a warm-up. Use perf_counter_ns, exclude
genesis construction, and compare tips outside the timers. Report medians
per tick for bare step, block production and verifying the same headers,
with differences and ratios to bare. These are descriptive local timings
without a threshold. No timing or floating observation enters a root.

All correctness checks are required. Preserve failures and describe any
implementation fixes without changing this plan. The hash and local
ordering are reproducibility records without external timestamping.
