# IC | Secondary convention check

27 December 2026. This is a post-inspection diagnostic, registered before
any trajectories or comparisons. Primary registration SHA-256
e73acf4f9e4f7e16a862281de8ef31dddd3760e2bc35e1b24fe503cbe0ec902e.
Frozen implementation SHA-256
1c1987551abddf5e991edffe0450dca9bd071850c347490179c147d05b45b0b1.

Code inspection exposed a discrepancy between the supplemental worksheet
in the ledger text and the named XB-9 implementation's total account.
The worksheet requests H + DK. The implementation stores H + DK + S.
Keep the primary untouched, including that first convention, and score
all heights even after any disagreement. At each height also encode a
second, separately chained header from the reference slice with just
total replaced by reference total + reference support. No bytes from
the production state, hashes, or accounts may enter that prediction.
Use the same launches, order, heights and hash functions. Require zero
state, block and header discrepancies on this diagnostic only. Predict
the original wire discrepancy first appears with nonzero support.
Independently check both 96-square account-stream SHA-256 values against
the project example targets, with and without support. Record any
exceptions. Count separately from the primary result. On the seam use
each side's honest local header and claim as its own positive control,
then identical bit positions for the eight specified tamper trials so
a pre-existing root difference cannot make a false rejection look good.
Also test false claims and a changed checkpoint independently. Treat
a validator exception unrelated to the changed field as a test error.
