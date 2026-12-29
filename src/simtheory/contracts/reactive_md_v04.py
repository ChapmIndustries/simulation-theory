"""ReactiveMD 0x434D0004. One atomic admission spans eight synchronized kicks."""

from __future__ import annotations

from dataclasses import dataclass
from fractions import Fraction
from hashlib import blake2b
from itertools import product

from simtheory import reactive_fast
from simtheory.contracts import reactive_bend as b
from simtheory.contracts import reactive_subcycle as sub

RULESET = 0x434D0004
N = 8
FACTOR = 16 * N**2 * sub.BASE
DEN = FACTOR * b.U
MAX_BAND = Fraction(1, 10)


def _integer(v: int) -> bytes:
    """Sign, u64 little-endian magnitude length, then minimal little-endian magnitude."""
    size = (abs(v).bit_length() + 7) // 8
    return bytes([int(v < 0)]) + size.to_bytes(8, "little") + abs(v).to_bytes(size, "little")


def _band(value: int | Fraction) -> Fraction:
    if type(value) not in (int, Fraction) or not 0 <= value <= MAX_BAND:
        raise ValueError("invalid exact band")
    return Fraction(value)


@dataclass(frozen=True)
class State:
    """At a committed boundary. Reference is a numerator at denominator DEN."""

    cycle: sub.Subcycle
    reference: int
    band: Fraction

    def __post_init__(self) -> None:
        if type(self.cycle) is not sub.Subcycle or self.cycle.n != N or self.cycle.frame.tick % N:
            raise ValueError("wrong clock or subdivision")
        if type(self.reference) is not int or type(self.band) is not Fraction:
            raise ValueError("invalid policy")
        _band(self.band)

    @classmethod
    def genesis(cls, cycle: sub.Subcycle, band: int | Fraction) -> State:
        """Accept an already staggered RM-3 initial condition, including offline rotations."""
        if type(cycle) is not sub.Subcycle or cycle.n != N or cycle.frame.tick != 0:
            raise ValueError("invalid genesis")
        forces = cycle.frame.forces()
        return cls(cycle, cycle.numerator(forces), _band(band))

    @classmethod
    def start(cls, original: b.State, band: int | Fraction) -> State:
        if type(original) is not b.State:
            raise ValueError("expected original frame")
        return cls.genesis(sub.Subcycle.start(original, N), band)

    @property
    def height(self) -> int:
        return self.cycle.frame.tick // N

    def root(self) -> str:
        h = blake2b(digest_size=32, person=b"st-chem-v04")
        h.update(RULESET.to_bytes(8, "little"))
        h.update(self.cycle.n.to_bytes(8, "little"))
        h.update(self.cycle.frame.root())
        for value in (self.reference, self.band.numerator, self.band.denominator):
            h.update(_integer(value))
        return h.hexdigest()


def fast_forces(frame: b.State) -> b.Evaluation:
    """Run the sparse stencil only on a home cell and its periodic halo."""
    count = frame.box // (7 * b.Q)
    if count <= 3:
        return reactive_fast.forces(frame)

    cells: dict[b.Vector, list[int]] = {}
    for i, p in enumerate(frame.x):
        key = sub.vector(*(a * count // frame.box for a in p))
        cells.setdefault(key, []).append(i)

    potential = 0
    kicks = [b.ZERO] * len(frame.x)
    bonds: list[b.Edge] = []
    for key, home in cells.items():
        axes = [tuple((a + j) % count for j in (-1, 0, 1)) for a in key]
        ids = sorted(i for k in product(*axes) for i in cells.get(sub.vector(*k), ()))
        owned = set(home)
        owners = {j for j, i in enumerate(ids) if i in owned}
        species = tuple(frame.species[i] for i in ids)
        x = tuple(frame.x[i] for i in ids)
        local = b.State(frame.box, species, x, (b.ZERO,) * len(ids))
        stencil = reactive_fast._Stencil(local)
        f = stencil.evaluate()
        for j in owners:
            kicks[ids[j]] = f.kick[j]
        bonds.extend((ids[i], ids[j]) for i, j in f.bonds if i in owners)
        edges = {e: d for e, d, _, _ in stencil.edges}
        potential += b.terms(species, edges, stencil.raw, owners)[0]
    return b.Evaluation(potential, tuple(kicks), tuple(sorted(bonds)))


@dataclass(frozen=True)
class Receipt:
    state: State
    energies: tuple[int, ...]  # nine cross numerators, denominator DEN
    bounds: tuple[int, ...]  # eight increment bounds, denominator 8U


def _increment(before: b.Evaluation, after: b.Evaluation, shared: b.State, shifts: sub.Vecs, change: int) -> int:
    delta = after.potential - before.potential
    work = 0
    for e, r, j, k in zip(shared.species, shared.p, before.kick, after.kick, strict=True):
        work += (sub.BASE // b.MASS[e]) * (b.dot(r, j) + b.dot(r, k))
    if change != FACTOR * delta + 2 * work:
        raise ValueError("cross-energy identity")
    bound = sub.bound8(delta, shifts, before.kick, after.kick)
    if 8 * abs(change) > FACTOR * bound:
        raise ValueError("increment bound")
    return bound


def audit_block(state: State, *, fast: bool = True) -> Receipt:
    """No observer, committed prefix or caller-supplied force cache."""
    if type(state) is not State or type(fast) is not bool:
        raise ValueError("invalid block argument")
    s = state.cycle
    start = s.frame
    momentum = start.momentum()
    evaluate = fast_forces if fast else b.State.forces
    f = evaluate(start)
    energies = [s.numerator(f)]
    bounds: list[int] = []
    limit = state.band.numerator * DEN
    multiplier = state.band.denominator
    if start.tick == 0 and energies[0] != state.reference:
        raise ValueError("genesis reference")
    if abs(energies[0] - state.reference) * multiplier > limit:
        raise ValueError("initial energy band")
    for index in range(1, N + 1):
        s, shifts = s._advance(f)
        frame = s.frame
        if s.n != N or frame.tick != start.tick + index or frame.box != start.box:
            raise ValueError("clock or box")
        if frame.species != start.species or frame.momentum() != momentum:
            raise ValueError("species or momentum")
        g = evaluate(frame)
        value = s.numerator(g)
        bounds.append(_increment(f, g, frame, shifts, value - energies[-1]))
        if abs(value - state.reference) * multiplier > limit:
            raise ValueError("endpoint energy band")
        energies.append(value)
        f = g
    return Receipt(State(s, state.reference, state.band), tuple(energies), tuple(bounds))


def apply_block(state: State, *, fast: bool = True) -> State:
    return audit_block(state, fast=fast).state
