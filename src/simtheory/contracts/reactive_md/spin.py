"""Spin-labelled isolated encounters. See PROPOSAL_SPIN_WEIGHTED_HHO2.

The launch order defines the prepared entrance channel, not the products.
The label is attached to the incoming site. Its contact tick makes the
first-contact transition exactly invertible even inside a block.
"""

from __future__ import annotations

from dataclasses import dataclass
from fractions import Fraction
from hashlib import blake2b
from typing import ClassVar

from simtheory.contracts import reactive_bend as b
from simtheory.contracts import reactive_subcycle as sub
from simtheory.contracts.reactive_md import blocks as blk
from simtheory.contracts.reactive_md.coordination import Graph, Species, _change
from simtheory.contracts.reactive_md.transfer import _at, _fall, _mul, _occ, _radius

DOMAIN = b"st-chem-v13"
RULESET = 0x434D000D
PREPARED = (b.H, b.H, b.O, b.O)


def _unsigned(x: int, length: int) -> bytes:
    if type(x) is not int or not 0 <= x < 1 << (8 * length):
        raise ValueError("unsigned field")
    return x.to_bytes(length, "little")


def draw(seed: int, counter: int = 0) -> int:
    key = _unsigned(seed, 16)
    word = blake2b(_unsigned(counter, 8), key=key, person=DOMAIN, digest_size=32).digest()
    return 1 if word[0] & 3 == 0 else 3


def touching(frame: b.State) -> bool:
    return frame.species == PREPARED and any(
        i == 0 and b.dot(d, d) <= (2 * b.Q) ** 2
        for (i, _), d in b.neighbours(frame.box, frame.x).items()
    )


def _check(sp: Species, spin: int) -> None:
    if type(spin) is not int or spin not in (0, 1, 3) or (spin and sp != PREPARED):
        raise ValueError("multiplicity or launch roles")


def _patch(edges: Graph, spin: int) -> int:
    if (2, 3) not in edges:
        return 0
    gate = _fall(_radius(edges[2, 3]), 160, 200)
    if not gate:
        return 0

    def weight(i: int, j: int) -> int:
        if (i, j) not in edges:
            return 0
        return _at(_occ(int(j >= 2), edges[i, j]), b.S)

    if spin == 1:
        return _mul(_mul(_at(265, 1000), gate), _mul(weight(0, 1), weight(1, 2) + weight(1, 3)))
    return _mul(_mul(_at(5105, 1000), gate), weight(0, 2) + weight(0, 3))


def potential(sp: Species, edges: Graph, spin: int = 0) -> int:
    _check(sp, spin)
    return blk.TRANSFER.potential(sp, edges) + (_patch(edges, spin) if spin else 0)


def forces(frame: b.State, spin: int = 0) -> b.Evaluation:
    _check(frame.species, spin)
    base = blk.TRANSFER.forces(frame)
    if not spin:
        return base
    edges: Graph = b.neighbours(frame.box, frame.x)
    if (2, 3) not in edges:
        return base
    kick = [list(v) for v in base.kick]
    for e, d in edges.items():
        i, j = e
        for k in range(3):
            edges[e] = _change(d, k, -1)
            left = _patch(edges, spin)
            edges[e] = _change(d, k, 1)
            diff = left - _patch(edges, spin)
            kick[i][k] += diff
            kick[j][k] -= diff
        edges[e] = d
    return b.Evaluation(base.potential + _patch(edges, spin), tuple((x, y, z) for x, y, z in kick), base.bonds)


@dataclass(frozen=True)
class SpinState:
    boundary: blk.Boundary
    seed: int
    counter: int
    contact: int
    spin: int

    def __post_init__(self) -> None:
        if type(self.boundary) is not blk.Boundary:
            raise ValueError("physical boundary")
        frame = self.boundary.cycle.frame
        _unsigned(self.seed, 16)
        _unsigned(self.counter, 8)
        _check(frame.species, self.spin)
        if type(self.contact) is not int or not -1 <= self.contact <= frame.tick:
            raise ValueError("contact time")
        if self.contact < 0:
            if self.spin or touching(frame):
                raise ValueError("missing contact")
        elif self.spin != draw(self.seed, self.counter) or frame.species != PREPARED:
            raise ValueError("wrong spin")
        elif self.contact == frame.tick and not touching(frame):
            raise ValueError("false first contact")

    def root(self) -> str:
        h = blake2b(b"state" + _unsigned(RULESET, 8), person=DOMAIN, digest_size=32)
        h.update(bytes.fromhex(self.boundary.root()))
        h.update(_unsigned(self.seed, 16) + _unsigned(self.counter, 8))
        h.update(blk._integer(self.contact) + bytes([self.spin]))
        return h.hexdigest()


@dataclass(frozen=True)
class SpinReceipt:
    state: SpinState
    parent: str
    counts: blk.Ints
    energies: blk.Ints
    bounds: blk.Ints
    ruleset: ClassVar[int] = RULESET
    domain: ClassVar[bytes] = DOMAIN

    def root(self) -> str:
        if type(self.state) is not SpinState or type(self.parent) is not str or len(self.parent) != 64:
            raise ValueError("receipt")
        if any(c not in "0123456789abcdef" for c in self.parent):
            raise ValueError("parent")
        n = len(self.state.boundary.cycle.frame.x)
        for row, size in ((self.counts, n), (self.energies, blk.N + 1), (self.bounds, blk.N)):
            if type(row) is not tuple or len(row) != size or any(type(v) is not int for v in row):
                raise ValueError("audit vector")
        if self.counts != (blk.N,) * n or any(v < 0 for v in self.bounds):
            raise ValueError("audit bounds or schedule")
        h = blake2b(b"receipt" + _unsigned(self.ruleset, 8), person=self.domain, digest_size=32)
        h.update(bytes.fromhex(self.parent) + bytes.fromhex(self.state.root()))
        h.update(_unsigned(n, 8) + bytes(self.counts))
        for value in self.energies + self.bounds:
            h.update(blk._integer(value))
        return h.hexdigest()


@dataclass(frozen=True)
class SpinWeightedLaw:
    ID = 14
    RULESET = RULESET
    State = SpinState
    Receipt = SpinReceipt
    N = blk.N
    DEN = blk.DEN
    forces = staticmethod(forces)
    potential = staticmethod(potential)
    draw = staticmethod(draw)

    def genesis(self, cycle: sub.Subcycle, band: int | Fraction, seed: int, counter: int = 0) -> SpinState:
        if type(cycle) is not sub.Subcycle or cycle.n != self.N or cycle.frame.tick:
            raise ValueError("genesis")
        hit = touching(cycle.frame)
        spin = draw(seed, counter) if hit else 0
        ref = cycle.numerator(forces(cycle.frame, spin))
        return SpinState(blk.Boundary(cycle, ref, blk._band(band)), seed, counter, 0 if hit else -1, spin)

    def start(self, original: b.State, band: int | Fraction, seed: int, counter: int = 0) -> SpinState:
        if type(original) is not b.State or original.tick:
            raise ValueError("initial frame")
        spin = draw(seed, counter) if touching(original) else 0
        j = forces(original, spin).kick
        p = b.plus(sub.scale(original.p, 2 * self.N), sub.scale(j, self.N - 1))
        frame = b.State(original.box, original.species, original.x, p)
        return self.genesis(sub.Subcycle(self.N, frame), band, seed, counter)

    def audit_block(self, state: SpinState) -> SpinReceipt:
        if type(state) is not SpinState:
            raise ValueError("spin state")
        contact, spin = state.contact, state.spin

        def evaluate(frame: b.State) -> b.Evaluation:
            nonlocal contact, spin
            if contact < 0 and touching(frame):
                contact, spin = frame.tick, draw(state.seed, state.counter)
            return forces(frame, spin)

        start = state.boundary
        frame = start.cycle.frame
        # Fixed full schedule preserves launch roles through long free flights.
        counts = (self.N,) * len(frame.x)
        x, p, energies, bounds = blk._active_steps(start, counts, evaluate, check_genesis=True)
        if any(abs(a - start.reference) * start.band.denominator > self.DEN * start.band.numerator for a in energies):
            raise ValueError("energy band")
        end = b.State(frame.box, frame.species, x, p, frame.tick + self.N)
        if end.momentum() != frame.momentum():
            raise ValueError("momentum")
        boundary = blk.Boundary(sub.Subcycle(self.N, end), start.reference, start.band)
        child = SpinState(boundary, state.seed, state.counter, contact, spin)
        return SpinReceipt(child, state.root(), counts, energies, bounds)

    def apply_block(self, state: SpinState) -> SpinState:
        return self.audit_block(state).state

    def verify(self, state: SpinState, receipt: SpinReceipt) -> SpinState:
        if type(state) is not SpinState or type(receipt) is not SpinReceipt:
            raise ValueError("spin receipt")
        receipt.root()
        if receipt.parent != state.root() or receipt != self.audit_block(state):
            raise ValueError("block replay mismatch")
        return receipt.state

    def undo(self, receipt: SpinReceipt) -> SpinState:
        if type(receipt) is not SpinReceipt:
            raise ValueError("spin receipt")
        receipt.root()
        end = receipt.state

        def evaluate(frame: b.State) -> b.Evaluation:
            return forces(frame, end.spin if 0 <= end.contact <= frame.tick else 0)

        start = blk._reverse(end.boundary, evaluate)
        known = 0 <= end.contact <= start.cycle.frame.tick
        parent = SpinState(start, end.seed, end.counter, end.contact if known else -1, end.spin if known else 0)
        self.verify(parent, receipt)
        return parent


SPIN_WEIGHTED = SpinWeightedLaw()
