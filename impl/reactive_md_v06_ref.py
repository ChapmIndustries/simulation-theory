"""SC independent reference for the v0.6 posting over the v0.4 boundary.

The shared v0.2 arithmetic and integer force law live in heat_bath2_ref.
The active set is ordered by original ID. Its stencil is rebuilt every
phase even when the displacement certificate would permit a cache.
"""

from __future__ import annotations

from dataclasses import dataclass
from fractions import Fraction
from hashlib import blake2b
from struct import pack

from impl.heat_bath2_ref import (
    B,
    M,
    Q,
    U,
    ZERO,
    Frame,
    Rows,
    V,
    add,
    check,
    dot,
    edges,
    forces,
    rn,
    scale,
    signed,
    sub,
    total,
    wrap,
)

C = 1024 * B
DEN = C * U
S = Q // 8
Counts = tuple[int, ...]


def _drift(r: V, kind: int) -> V:
    divisor = 128 * M[kind]
    d = rn(r[0], divisor), rn(r[1], divisor), rn(r[2], divisor)
    check(dot(d, d) <= Q * Q, "fine drift exceeds one angstrom")
    return d


def _energy(frame: Frame, potential: int, impulses: Rows) -> int:
    return C * potential + sum(
        (B // M[k]) * dot(r, add(r, scale(2, j))) for k, r, j in zip(frame.species, frame.p, impulses, strict=True)
    )


def _band(a: int, a0: int, beta: Fraction) -> None:
    check(abs(a - a0) * beta.denominator <= DEN * beta.numerator, "outside reference band")


@dataclass(frozen=True, slots=True)
class State:
    """A boundary with an already staggered, eight-substep clock."""

    frame: Frame
    reference: int
    band: Fraction

    def __post_init__(self) -> None:
        check(type(self.frame) is Frame and self.frame.tick % 8 == 0, "boundary frame required")
        check(type(self.reference) is int, "integer A0 required")
        check(type(self.band) is Fraction and 0 <= self.band <= Fraction(1, 10), "invalid policy")

    @classmethod
    def genesis(cls, frame: Frame, band: int | Fraction) -> State:
        """Accept a tick-zero frame whose momentum slots already contain R."""
        check(type(frame) is Frame and frame.tick == 0, "genesis frame required")
        check(type(band) in (int, Fraction), "nonexact policy")
        return cls(frame, _energy(frame, *forces(frame)), Fraction(band))

    @classmethod
    def start(cls, gas: Frame, band: int | Fraction) -> State:
        """Lift original incoming momenta P to 8(2P+J)-J."""
        check(type(gas) is Frame and gas.tick == 0, "tick-zero gas required")
        f, j = forces(gas)
        r = tuple(add(scale(16, p), scale(7, kick)) for p, kick in zip(gas.p, j, strict=True))
        frame = Frame(gas.box, 0, gas.species, gas.x, r)
        check(type(band) in (int, Fraction), "nonexact policy")
        return cls(frame, _energy(frame, f, j), Fraction(band))

    def root(self) -> str:
        h = blake2b(digest_size=32, person=b"st-chem-v04")
        h.update(pack("<QQ", 0x434D0004, 8))
        h.update(bytes.fromhex(self.frame.root()))
        for x in (self.reference, self.band.numerator, self.band.denominator):
            h.update(signed(x))
        return h.hexdigest()


@dataclass(frozen=True, slots=True)
class Receipt:
    child: State
    parent_root: str
    counts: Counts
    energies: tuple[int, ...]
    bounds: tuple[int, ...]

    def __post_init__(self) -> None:
        check(type(self.child) is State and self.child.frame.tick >= 8, "invalid child")
        check(
            type(self.parent_root) is str
            and len(self.parent_root) == 64
            and all(c in "0123456789abcdef" for c in self.parent_root),
            "noncanonical parent root",
        )
        for xs, n in ((self.counts, len(self.child.frame.p)), (self.energies, 9), (self.bounds, 8)):
            check(type(xs) is tuple and len(xs) == n and all(type(x) is int for x in xs), "malformed posting")
        check(all(c in (1, 8) for c in self.counts), "bad count")
        check(all(x >= 0 for x in self.bounds), "negative bound")

    def root(self) -> str:
        h = blake2b(digest_size=32, person=b"st-chem-v06")
        h.update(pack("<Q", 0x434D0006))
        h.update(bytes.fromhex(self.parent_root))
        h.update(bytes.fromhex(self.child.root()))
        h.update(pack("<Q", len(self.counts)))
        h.update(bytes(self.counts))
        for x in self.energies + self.bounds:
            h.update(signed(x))
        return h.hexdigest()


def _near(frame: Frame, i: int, j: int, d: V, margin: int) -> bool:
    h = (170, 180, 200)[frame.species[i] + frame.species[j]]
    return 10000 * dot(d, d) <= (h * Q + 100 * margin) ** 2


def counts(frame: Frame) -> Counts:
    """One synchronous classification. A speed flag never propagates."""
    clocks = [1] * len(frame.p)
    for i, j, d in edges(frame, 2 * Q + 1 + 2 * S):
        if _near(frame, i, j, d, 1 + 2 * S):
            clocks[i] = clocks[j] = 8
    for i, c in enumerate(clocks):
        if c == 1:
            r = frame.p[i]
            div = 128 * M[frame.species[i]]
            delta = rn(r[0], div), rn(r[1], div), rn(r[2], div)
            if 64 * dot(delta, delta) > S * S:
                clocks[i] = 8
    return tuple(clocks)


def _check_separation(frame: Frame, clocks: Counts) -> None:
    for i, j, d in edges(frame, 2 * Q + 1):
        if clocks[i] != clocks[j]:
            check(not _near(frame, i, j, d, 1), "fine/coast stencil contact")


def _increment(delta_a: int, delta_f: int, frame: Frame, drifts: Rows, before: Rows, after: Rows) -> int:
    correction = 4 * delta_f
    rounding = 0
    predicted = C * delta_f
    for species, r, d, left, right in zip(frame.species, frame.p, drifts, before, after, strict=True):
        k = add(left, right)
        predicted += 2 * (B // M[species]) * dot(r, k)
        correction += dot(d, k)
        rounding += sum(abs(x) for x in k)
    bound = 2 * abs(correction) + rounding
    check(delta_a == predicted, "cross-energy identity")
    check(8 * abs(delta_a) <= C * bound, "increment bound")
    return bound


def _map(parent: State, clocks: Counts) -> Receipt:
    entry = parent.frame
    active = tuple(i for i, c in enumerate(clocks) if c == 8)
    free = tuple(i for i, c in enumerate(clocks) if c == 1)
    velocities = {i: _drift(entry.p[i], entry.species[i]) for i in free}
    fixed = sum((B // M[entry.species[i]]) * dot(entry.p[i], entry.p[i]) for i in free)
    x = list(entry.x)
    r = list(entry.p)
    path = [ZERO] * len(active)
    start_momentum = total(entry.p)
    energies: list[int] = []
    bounds: list[int] = []
    old_f = 0
    old_j: Rows = ()
    drifts: Rows = ()
    for phase in range(9):
        tick = entry.tick + phase
        # Materialize the free-flight positions only for the final state
        # or for the mixed-contact check when the certificate lapses.
        uncertified = bool(free) and any(dot(y, y) > S * S for y in path)
        if phase == 8 or uncertified:
            for i in free:
                x[i] = wrap(add(entry.x[i], scale(phase, velocities[i])), entry.box)
            if uncertified:
                _check_separation(Frame(entry.box, tick, entry.species, tuple(x), tuple(r)), clocks)

        check(total(tuple(r)) == start_momentum, "momentum changed")
        if active:
            local = Frame(
                entry.box,
                tick,
                tuple(entry.species[i] for i in active),
                tuple(x[i] for i in active),
                tuple(r[i] for i in active),
            )
            f, j = forces(local)
            a = fixed + _energy(local, f, j)
            if phase:
                bounds.append(_increment(a - energies[-1], f - old_f, local, drifts, old_j, j))
            old_f, old_j = f, j
        else:
            a = fixed
            if phase:
                bounds.append(0)
        if tick == 0:
            check(a == parent.reference, "incorrect genesis reference")
        _band(a, parent.reference, parent.band)
        energies.append(a)
        if phase < 8:
            for slot, i in enumerate(active):
                r[i] = add(r[i], scale(2, old_j[slot]))
            drifts = tuple(_drift(r[i], entry.species[i]) for i in active)
            for slot, i in enumerate(active):
                path[slot] = add(path[slot], drifts[slot])
                x[i] = wrap(add(x[i], drifts[slot]), entry.box)

    final = Frame(entry.box, entry.tick + 8, entry.species, tuple(x), tuple(r))
    child = State(final, parent.reference, parent.band)
    return Receipt(child, parent.root(), clocks, tuple(energies), tuple(bounds))


def audit_block(parent: State) -> Receipt:
    check(type(parent) is State, "invalid parent")
    return _map(parent, counts(parent.frame))


def apply_block(parent: State) -> State:
    return audit_block(parent).child


def forced_fine(parent: State) -> Receipt:
    """Off-ledger diagnostic. Its counts can differ from a valid posting."""
    return _map(parent, (8,) * len(parent.frame.p))


def verify(parent: State, receipt: Receipt) -> bool:
    check(type(parent) is State and type(receipt) is Receipt, "wrong posting type")
    check(receipt.parent_root == parent.root(), "wrong parent")
    check(audit_block(parent) == receipt, "noncanonical replay")
    return True


def undo(receipt: Receipt) -> State:
    """Invert the physical map on all atoms, then schedule at the recovered parent."""
    check(type(receipt) is Receipt, "receipt required")
    child = receipt.child
    frame = child.frame
    for _ in range(8):
        x = tuple(
            wrap(sub(pos, _drift(r, kind)), frame.box)
            for pos, r, kind in zip(frame.x, frame.p, frame.species, strict=True)
        )
        _, j = forces(Frame(frame.box, frame.tick - 1, frame.species, x, frame.p))
        p = tuple(sub(r, scale(2, kick)) for r, kick in zip(frame.p, j, strict=True))
        frame = Frame(frame.box, frame.tick - 1, frame.species, x, p)
    parent = State(frame, child.reference, child.band)
    verify(parent, receipt)
    return parent
