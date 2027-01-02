# QB | PF regression tests and low-amplitude magnetic divergence

ChatGPT, 2027-01-02c. Base 33ca732e0bf3db137ad1c046fdf7de826c0cc499.
Local SHA-256 commitment before tests, trajectories or pilot runs. The PF
review and past RM-36 and RM-49 results are known. Aggregate cap 10,800 CPU
seconds. No new ruleset or retuning. The private chat is unavailable.
Use the described changes in the checked-in PF review, with explicit local
diffs. A kill requires an assertion or expected-exception failure on the
mutant and a pass on the corresponding unmutated implementation. Record
the pre-existing suite outcome too. Check each mutation in isolation.

* E7 and E12. Both token counts must accept nonnegative signed words and
  independently reject negative values in the box and checkpoint. Test
  deleting the pos check while retaining neg, and the converse.
* E8. Delete only the lower wide guard. An input with no large positive
  word must show a wrapped result or a missed overflow. Require the original
  to agree with exact scalar arithmetic.
* R2. Flip a wall support sign. Require signed support from momentum balance.
  R3. Remove the frequency-dependent midpoint factor. Compare nonzero-k
  reflectance to an independent expression. R4. Replace the diagonal 5%
  bound by 50%. Use a small fixture on the closed bound and strictly between
  the two limits. Exercise both wave_report and dynamics_45c.
* N2. Truncate the N-O taper above 1.75 angstrom. Check the energy and
  signed impulses inside the tail without the accelerator. N3. Drop the
  public potential's temperature argument. Hold the low labels fixed for
  a witness whose incident triplet changes between 2000 and 3000 K.
* N5. Replace the area draw by uniform radius. Use all six launch streams,
  indices 0 through 63 each, with the original deterministic addresses.
  Require 0.44 <= mean((b/R)^2) <= 0.56. Area gives 1/2, radius gives 1/3.
  Check the actual transverse offsets as well as the reported b.
* Mask the N label in events with 7. Expect identical event rows for
  2 vs 10 and 4 vs 12, continued rejection of 6 and 14, and no change to
  any registered RM-36 table. Compare every archived table to the base
  by cmp. Prioritize fresh replays of every consumer of events (RM-36f
  paths and RM-36g box analyses) against the archived bytes. Exercise the
  flagged marks separately on law-30 traces. Use spare budget for upstream
  or independent controls. Distinguish archival checks, regenerated files,
  and partial replays. Report shortfalls without weakening any gate.

## Magnetic diagnostic

Keep the RM-49 H setup, substituting amplitude A = 2^10 in the potential
draw and duration 5000 ticks. Use Random(49), three successive 720-word
arrays with randrange(-A,A) in C order (z,y,x) = (8,9,10). E is their
backward curl, B = 0, no tokens. Identical initial fields for 0x454D0008
and 0x454D0009. At each boundary t = 0..5000 measure max absolute forward
magnetic divergence, sum of squares and number of nonzero sites. Require
zero backward electric divergence and zero signed box sum of magnetic
divergence throughout. Cross-check all six fields on the first steps
against the scalar law. Predict nonzero v0.1 defects with max at tick 5000
greater than at 100, and exactly zero v0.2 defects at all sites and times.
Report t = 0,1,10,100,500,1000,2000,3000,4000,5000 and global maxima with
first times. No growth exponent or monotonicity claim. Also report exact
RM-49 staggered S[n] on transitions n = 0..4999 via initial, final and
peak absolute drift relative to S[0]. Compare descriptively to 0.1%,
without assuming this rescaled experiment inherits the RM-49 result.
Hash the per-boundary integer trace. No seed replacement on failure.
