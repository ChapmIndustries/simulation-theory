# AC | UT mutation tests and local force replay | 2026-12-30

Base d04067ec5874ba95161eaaa8f4c809d154cbdb26. Local SHA-256 freeze.
The published RM-20 and RM-21 results and the UT survivor list are known.
This is an implementation check. No new inference on rates or adoption.

* Expect clean passes without a native kernel and one or more behavioural
  failures for each isolated M8, M9 and M11 change in the brief. Require
  at least 90% simtheory coverage on the CI pytest invocation. Disclose
  missing history or environment limitations separately.
* Implement the two additional energies and their endpoint differences
  from the proposals alone, including primitives those texts incorporate
  by reference. Freeze before opening either production implementation.
  Compare integer energy and every kick component with zero tolerance.
  Expect zero differences for each law. Check both spin labels, selection,
  and first contact. TRANSFER is shared and cancels in the force comparison.
  Record any underdetermined rounding choices. Retain the blind reading
  and all its disagreements even if a clarified rule also gets tested.
* Use independent reproducible random streams from integer seeds 2026123020
  and 2026123021. At least 2,048 geometries per law, including deliberately
  in-support geometries, arbitrary orientations or permutations, wraps,
  and out-of-support controls. Include both spin multiplicities per geometry.
  Additional diagnostics do not replace these draws.
* Replay at 1500 K. RM-20 law 12 case 4, the first 32 retained channel-6
  events and first 32 other contacted launches in archived index order.
  RM-21 law 14 case 3, first 16 contacted launches of each multiplicity
  in registered index order, using the long observer. These are stress
  samples. No rates estimated. Include every fine step up to the original
  stopping tick, including the approach. An exact zero proof outside the
  entire probe support may stand in for evaluating a zero correction.
  Compare both implementations on the same production path even if they
  disagree. Check launches, contact, label, each update and the end state.
  A shared exact base integrator, native instrumentation and parallel
  execution are allowed. Require exact equality, no optional stopping.
* Preserve reproducible mismatch locations and values, classify cause
  and propose precise wording where needed. An independently timestamped
  registration and a new kinetic test are outside this exercise.
