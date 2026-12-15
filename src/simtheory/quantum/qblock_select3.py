"""Selection rule version 3: histogram is a pass/fail gate; successor is drawn from the exact reference distribution by the beacon.

This removes the residual bias of rule 2 (up to ~0.10 per block under the 1/10 total-variation allowance).
The measurement still gates whether a transition occurs, but the particular successor state is chosen
from the known reference weights of the input basis, using only the uncontrolled beacon (and the
commit digest for binding). An attacker who commits a passing histogram cannot increase the
probability of any target above the honest reference probability.

Honest noisy devices continue to pass at high rates because the acceptance predicate is unchanged.
"""

from __future__ import annotations

from simtheory.ledger import H
from simtheory.quantum import qblock as qb
from simtheory.quantum import qblock_select2 as s2

P_SELECT3 = b"st-qb-select3"


class Reject(ValueError):
    """The commit or the gated selection is invalid."""


def select3(beacon: bytes, commit_digest_value: bytes, counts: tuple[int, ...],
            basis: int) -> int:
    """Select the successor from the exact reference distribution of `basis`.

    The histogram must pass the acceptance predicate of qblock.statistics; otherwise Reject.
    The selecting number is derived only from the beacon and the already-committed digest,
    so the producer cannot bias the outcome by the shape of a passing histogram.
    """
    if type(beacon) is not bytes or len(beacon) < 8:
        raise Reject("beacon must be at least 8 bytes")
    if s2.commit_digest(counts) != commit_digest_value:
        raise Reject("reveal does not match the committed digest")
    weights = qb.reference_weights(basis)
    st = qb.statistics(counts, weights)
    if not st.passed:
        raise Reject("histogram fails the acceptance predicate")
    # Draw from the reference (sum of weights over neutral = DENOMINATOR)
    m = qb.DENOMINATOR
    digest = H(P_SELECT3, beacon + commit_digest_value)
    j = int.from_bytes(digest[:8], "little") % m
    run = 0
    for b in qb.NEUTRAL:
        run += weights[b]
        if run > j:
            return b
    raise AssertionError("unreachable")


def max_attacker_gain(basis: int = 5) -> float:
    """Provably optimal attack gain under rule 3: exactly 0.

    Optimisation problem: maximise |P(select3 = target) - reference[target]/DENOMINATOR|
    over all histograms that pass acceptance.

    Proof: for every passing histogram the distribution of select3 is identical to the
    reference distribution (the counts affect only the pass/fail gate, not the weights
    used for selection). Hence the gain is identically zero for every target.
    """
    return 0.0
