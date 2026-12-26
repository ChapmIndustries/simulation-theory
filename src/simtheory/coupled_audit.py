"""Sampled YC transitions. Full flat-root authentication, local physics.

Use a tip fixed before a fresh independent 32-byte beacon. A positive
result is evidence for the sampled outputs, never ledger acceptance.
No worker-supplied choices of sites or transition program.
"""

from __future__ import annotations

from collections.abc import Sequence
from dataclasses import dataclass
from hashlib import sha256

from . import coupled_ledger as CL
from . import ledger as L
from .contracts.backreaction import _scale
from .contracts.closed_system import ClosedBlock
from .contracts.lattice_em import DEN, MASS
from .contracts.quantum_walk import norm2
from .contracts.quantum_walk_gauge import Site
from .coupled_cone import ReactiveCone, check_constants, read_owner
from .coupled_publication import bind


@dataclass(frozen=True)
class Sample:
    height: int
    centers: tuple[Site, ...]
    input_cells: int


class SampleMismatch(L.InvalidBlock):
    def __init__(self, sample: Sample, wrong: tuple[Site, ...]) -> None:
        super().__init__(f"wrong outputs at height {sample.height}: {wrong}")
        self.sample = sample
        self.wrong = wrong


class AccountMismatch(L.InvalidBlock):
    """One or both signed work sums disagree with the claimed transition."""


def draw(
    tip_hash: bytes, child: L.Block, beacon: bytes, width: int, height: int, k: int,
) -> tuple[Site, ...]:
    """Partial Fisher-Yates over row-major owner indices, O(k) sparse storage."""
    CL.check_header(child)
    if any(type(v) is not bytes or len(v) != 32 for v in (tip_hash, beacon)):
        raise ValueError("expected a 32-byte header hash and beacon")
    if any(type(n) is not int or not 3 <= n < 1 << 64 for n in (width, height)):
        raise ValueError("bad dimensions")
    count = width * height
    if type(k) is not int or not 1 <= k <= count:
        raise ValueError("k outside 1..N")
    prefix = b"ZC-1/cones\x00" + tip_hash + child.hash() + beacon
    swap: dict[int, int] = {}
    sites = []
    counter = 0
    for n in range(count, count - k, -1):
        limit = (1 << 256) // n * n
        while True:
            word = sha256(prefix + counter.to_bytes(32, "little")).digest()
            counter += 1
            value = int.from_bytes(word, "big")
            if value < limit:
                break
        j = value % n
        index = swap.get(j, j)
        swap[j] = swap.get(n - 1, n - 1)
        sites.append((index % width, index // width))
    return tuple(sites)


def _work(before: ClosedBlock, after: ClosedBlock) -> None:
    """Check both crossing sums. Strict totals and a fixed origin constrain the rest.

    This reduction conditions on the claimed E'. It neither computes E'
    globally nor proves that all of its unsampled values are correct.
    """
    a, b = before._positive._em, after._positive._em
    expected = [before.accounts.w_plus, before.accounts.w_minus]
    for i, w in enumerate((before.plus, before.minus)):
        scale = w.charge * _scale(before.units, w.mixes)
        for (x, y), here in w.cells.items():
            # Only forward departures belong to the current owner.
            # Include reverse departures even when the adjacent owner is empty.
            l, d = (x - 1) % a.width, (y - 1) % a.height
            east, north, west, south = map(norm2, here)
            expected[i] += MASS * scale * (
                (a.ex[y][x] + b.ex[y][x]) * east + (a.ey[y][x] + b.ey[y][x]) * north
                - (a.ex[y][l] + b.ex[y][l]) * west - (a.ey[d][x] + b.ey[d][x]) * south
            )
    if tuple(expected) != (after.accounts.w_plus, after.accounts.w_minus):
        raise AccountMismatch("signed crossing work mismatch")


def _audit_step(
    before: CL.State, after: CL.State, child: L.Block, tip_hash: bytes, beacon: bytes, k: int,
) -> Sample:
    check_constants(before, after)
    em = before.em
    if any(e % DEN for grid in (em.ex, em.ey) for row in grid for e in row):
        raise L.InvalidBlock("electric link must be divisible by four")
    if isinstance(before, ClosedBlock) and isinstance(after, ClosedBlock):
        _work(before, after)
    sites = draw(tip_hash, child, beacon, em.width, em.height, k)
    cone = ReactiveCone(before)
    try:
        predicted = cone.render(sites, child.height)
    except (ValueError, OverflowError) as exc:
        raise L.InvalidBlock("invalid sampled transition") from exc
    sample = Sample(child.height, sites, cone.stats.checkpoint_cells)
    wrong = tuple(p for p in sites if predicted[p] != read_owner(after, p))
    if wrong:
        raise SampleMismatch(sample, wrong)
    return sample


def audit(
    states: Sequence[CL.State], headers: Sequence[L.Block], tip_hash: bytes,
    beacon: bytes, k: int, *, start: int = 0,
) -> tuple[Sample, ...]:
    """Check k distinct one-tick cones on every transition in a committed range.

    Supply a snapshot per header, including the initial checkpoint. A
    nonzero start explicitly requests a suffix and assumes that checkpoint
    is trusted. Headers and strict snapshots are detached before use.
    """
    chain = bind(headers, tip_hash)
    if type(start) is not int or chain[0].height != start:
        raise L.InvalidBlock("wrong initial checkpoint")
    if len(chain) < 2 or len(states) != len(chain):
        raise L.InvalidBlock("expected one snapshot per header and at least one step")
    before = CL._checkpoint(states[0], chain[0])
    reports = []
    for i in range(1, len(chain)):
        after = CL._checkpoint(states[i], chain[i])
        reports.append(_audit_step(before, after, chain[i], tip_hash, beacon, k))
        before = after
    return tuple(reports)
