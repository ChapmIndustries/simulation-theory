"""Post-commit audit of one *block*. No child snapshot or earlier states required."""

from __future__ import annotations

from collections.abc import Sequence

from simtheory import coupled_ledger as CL
from simtheory import ledger as L
from simtheory import pos


def pick_height(tip: L.Block, beacon: bytes) -> int:
    """Pick in 1..N after fixing the terminal header. Constant storage."""
    CL.check_header(tip)
    if not tip.height:
        raise L.InvalidBlock("no transition to sample")
    if type(beacon) is not bytes or len(beacon) != 32:
        raise ValueError("expected 32 fresh beacon bytes")
    challenge = pos.challenge(tip.hash(), [L.H(b"st-cb-sample", L.u64(tip.height))], beacon)
    # Rejection sampling avoids modulo bias even at u64 heights.
    n = tip.height
    limit = (1 << 256) // n * n
    draw = int.from_bytes(challenge, "little")
    while draw >= limit:
        challenge = L.H(b"st-cb-redraw", challenge)
        draw = int.from_bytes(challenge, "little")
    return 1 + draw % n


def recheck(before: CL.State, parent: L.Block, child: L.Block) -> CL.State:
    """Exactly one replay given an independently authenticated header pair."""
    CL.check_header(child)
    return L.validate(before, parent, child)


def spot_check(before: CL.State, headers: Sequence[L.Block], committed_tip: L.Block, beacon: bytes) -> CL.State:
    """Authenticate the selected pair via a suffix, then recheck just that transition.

    The tip must be fixed independently before revealing the beacon. Only
    headers from the selected parent to the tip are accessed. This establishes
    membership, not validity of earlier or later transitions. The supplied
    parent state must match that parent. The existing roots are flat, hence
    a single block audit still traverses all sites, in local substeps.
    """
    height = pick_height(committed_tip, beacon)
    if len(headers) != committed_tip.height + 1:
        raise L.InvalidBlock("wrong chain length")
    link = committed_tip.hash()
    for i in range(committed_tip.height, height, -1):
        header = headers[i]
        CL.check_header(header)
        if header.height != i or header.ruleset != committed_tip.ruleset or header.hash() != link:
            raise L.InvalidBlock("unbound suffix")
        link = header.parent_hash
    child = headers[height]
    CL.check_header(child)
    if child.height != height or child.ruleset != committed_tip.ruleset or child.hash() != link:
        raise L.InvalidBlock("unbound sampled header")
    # The replay checks the parent hash against the authenticated child.
    return recheck(before, headers[height - 1], child)
