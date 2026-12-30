"""RM-14 diagnostics on complete graph components, with exact periodic distances.

Only the observer sees global nearest distances. Nothing returns to the force,
integrator, bath or ledger. The fast path uses the project's NumPy extra.
"""

from __future__ import annotations

from dataclasses import dataclass
from functools import lru_cache
from itertools import chain

import numpy as np
from numpy.typing import NDArray

from simtheory.bond_events import Elements, Graph
from simtheory.contracts.reactive_bend import Q, State, Vector
from simtheory.ho2_episodes import components

Triple = tuple[int, int, int]
Partner = tuple[int, ...]
Near = tuple[Partner, int] | None
Contact = tuple[Triple, Partner]
CUTOFF2 = (5 * Q // 2) ** 2


@dataclass(frozen=True)
class Snapshot:
    """H, OH, HO2 nearest in order. Distances squared in lattice units.

    Missing neighbors are None. Ties favor the lexicographically first
    partner. Contacts at <=2.5 Å include both directions of HO2 pairs.
    Capture gives free H + O2 opportunities (H, lower O, higher O), not
    outcomes. All distances are minima over distinct component atoms.
    """

    nearest: dict[Triple, tuple[Near, Near, Near]]
    contacts: set[Contact]
    capture: set[Triple]


@dataclass(frozen=True)
class _Layout:
    hoo: tuple[Triple, ...]
    rows: list[int]  # HO2 atoms then O2 atoms
    cols: list[int]  # H then OH then HO2 atoms
    partners: tuple[Partner, ...]
    nh: int
    first_hoo: int


@lru_cache(maxsize=2)
def _layout(species: Elements, bonds: Graph) -> _Layout:
    parts = components(species, bonds)
    triples = tuple((h, c, o) for h, c, o in parts["HO2"])
    rows = [i for group in triples + parts["O2"] for i in group]
    groups = parts["H"] + parts["OH"] + triples
    cols = [i for group in groups for i in group]
    partners = tuple(group for group in groups for _ in group)
    return _Layout(triples, rows, cols, partners, len(parts["H"]), len(cols) - 3 * len(triples))


def _distance2(x: Vector, y: Vector, box: int) -> int:
    a, b, c = abs(x[0] - y[0]), abs(x[1] - y[1]), abs(x[2] - y[2])
    a, b, c = min(a, box - a), min(b, box - b), min(c, box - c)
    return a * a + b * b + c * c


def _lower(frame: State, layout: _Layout, shift: int) -> NDArray[np.int64]:
    # Components fit in 30 bits after coarsening, so three squares fit
    # in int64. RM-10's unscaled squares would overflow even uint64.
    x = np.fromiter(chain.from_iterable(frame.x), dtype=np.int64, count=3 * len(frame.x)).reshape(-1, 3).T
    a, b = x[:, layout.rows], x[:, layout.cols]
    result = np.zeros((len(layout.rows), len(layout.cols)), dtype=np.int64)
    for axis in range(3):
        delta = a[axis, :, None] - b[axis, None, :]
        np.abs(delta, out=delta)
        np.minimum(delta, frame.box - delta, out=delta)
        delta >>= shift
        np.square(delta, out=delta)
        result += delta
    return result


def scan(frame: State, bonds: Graph) -> Snapshot:
    """Inspect one fine phase, including all eligible pairs at the cutoff."""
    layout = _layout(frame.species, bonds)
    hoo, rows, cols = layout.hoo, layout.rows, layout.cols
    n, nh, start = 3 * len(hoo), layout.nh, layout.first_hoo
    nearest: dict[Triple, tuple[Near, Near, Near]] = {}
    contacts: set[Contact] = set()
    capture: set[Triple] = set()
    if not n and not (rows and nh):
        return Snapshot(nearest, contacts, capture)

    shift = max(0, (frame.box // 2).bit_length() - 30)
    d = _lower(frame, layout, shift)
    cutoff = CUTOFF2 >> (2 * shift)
    for i in range(0, n, 3):
        d[i : i + 3, start + i : start + i + 3] = 1 << 62  # exclude the whole focal molecule
    candidates = d[:n] <= cutoff
    # With K = largest possible low component, the exact scaled distance
    # squared is between the lower bound and lower + 3(2K+1). Refine every
    # potential minimum (including ties) and every possible contact.
    margin = 6 * (frame.box // 2 >> shift) + 3
    for lo, hi in ((0, nh), (nh, start), (start, len(cols))):
        if lo < hi:
            group = d[:n, lo:hi].reshape(len(hoo), 3, hi - lo)
            limit = group.min(axis=(1, 2)) + margin
            candidates[:, lo:hi] |= group.reshape(n, hi - lo) <= limit.repeat(3)[:, None]

    best: list[list[tuple[int, Partner] | None]] = [[None, None, None] for _ in hoo]
    rr, cc = np.nonzero(candidates)
    for i, j in zip(rr.tolist(), cc.tolist(), strict=True):
        owner, partner = i // 3, layout.partners[j]
        if hoo[owner] == partner:
            continue
        dist = _distance2(frame.x[rows[i]], frame.x[cols[j]], frame.box)
        if dist <= CUTOFF2:
            contacts.add((hoo[owner], partner))
        k = len(partner) - 1
        old = best[owner][k]
        if old is None or (dist, partner) < old:
            best[owner][k] = dist, partner
    for ids, choices in zip(hoo, best, strict=True):
        h, oh, other = (None if item is None else (item[1], item[0]) for item in choices)
        nearest[ids] = h, oh, other

    rr, cc = np.nonzero(d[n:, :nh] <= cutoff)
    for i, j in zip(rr.tolist(), cc.tolist(), strict=True):
        if _distance2(frame.x[rows[n + i]], frame.x[cols[j]], frame.box) <= CUTOFF2:
            k = n + 2 * (i // 2)
            capture.add((cols[j], rows[k], rows[k + 1]))
    return Snapshot(nearest, contacts, capture)
