# UE | LatticeEM ledger registration | 2026-12-25

Base 93e00cb7e85c28c54c7e22994297c171cf6225e2. Local pre-run freeze.
Hash these UTF-8 bytes with SHA-256 before any physics, test or timing run.
No threshold on speed and no hardware job. This tests an implementation.

1. On each of rulesets 2 and 0x454D0002, build genesis plus 1,000 successors
   using the scalar integer contract. Use a periodic 12 by 10 box, tick zero,
   uniform pos = neg = 8 for drift or 2^30 for plasma, ex = 4 everywhere,
   bz[5][6] = 128, all other entries zero. Predict 1,000 accepted transitions
   per law, both species totals unchanged, fixed plasma ions, every Gauss
   residual unchanged, every header reproduced from external genesis, and
   the same final state and header on replay. Report both tip digests and
   wall time per successor for construction and independent forward checking.
2. On each law a one-bit bz alteration with an updated root must survive
   A1/A2 but fail A3 replay. Moving one electron with an updated root must
   preserve totals but fail A2. Creating an extra token must fail A1.
   A wrong predecessor must fail the link or the trusted state check, a
   wrong ruleset must fail the ruleset check, and an old block at a later
   position must fail height. Also try TA finding 6's distinct predecessors
   with the same successor. Expect rejection of a substituted predecessor.
3. Sample a region using the existing post-commit challenge and deterministic
   test beacons. Predict exact equality of every checked field with the full
   step on both laws using only a wrapped Manhattan radius-two input halo
   for the local physics. Expect detection of a re-committed wrong magnetic
   field in a sampled region. An unsampled error can escape a spot check.
   Expect a radius-one counterexample, and repaired histories equal to honest
   forward replay following a corrected state.
4. Expect the pre-existing gas regression tests and golden roots to remain
   unchanged. Report any failure or coverage limitation. Timings are
   descriptive, measured with perf_counter_ns, outside all commitments.
