"""Atomic eight-kick blocks, with optional certified free flight.

All laws use the same signed integer encoding and boundary root.
Scheduled receipts bind the counts and all interior values to a specific
force law. The optional native implementation covers only the bend stencil.
"""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass
from fractions import Fraction
from functools import cache
from hashlib import blake2b
from importlib import import_module
from itertools import product
from types import ModuleType
from typing import ClassVar, Generic, TypeVar

from simtheory import reactive_fast
from simtheory.contracts import reactive_bend as b
from simtheory.contracts import reactive_subcycle as sub
from simtheory.contracts.reactive_md import coordination, ho2oh

BOUNDARY_RULESET = 0x434D0004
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
class Boundary:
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
    def genesis(cls, cycle: sub.Subcycle, band: int | Fraction) -> Boundary:
        """Accept an already staggered RM-3 initial condition, including offline rotations."""
        if type(cycle) is not sub.Subcycle or cycle.n != N or cycle.frame.tick != 0:
            raise ValueError("invalid genesis")
        forces = cycle.frame.forces()
        return cls(cycle, cycle.numerator(forces), _band(band))

    @classmethod
    def start(cls, original: b.State, band: int | Fraction) -> Boundary:
        if type(original) is not b.State:
            raise ValueError("expected original frame")
        return cls.genesis(sub.Subcycle.start(original, N), band)

    @property
    def height(self) -> int:
        return self.cycle.frame.tick // N

    def root(self) -> str:
        h = blake2b(digest_size=32, person=b"st-chem-v04")
        h.update(BOUNDARY_RULESET.to_bytes(8, "little"))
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
class BlockAudit:
    state: Boundary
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


def _synchronized(state: Boundary, *, fast: bool = True) -> BlockAudit:
    """No observer, committed prefix or caller-supplied force cache."""
    if type(state) is not Boundary or type(fast) is not bool:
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
    return BlockAudit(Boundary(s, state.reference, state.band), tuple(energies), tuple(bounds))


def _apply_synchronized(state: Boundary, *, fast: bool = True) -> Boundary:
    return _synchronized(state, fast=fast).state


@dataclass(frozen=True)
class SynchronizedLaw:
    """Every atom advances eight times before a boundary is committed."""

    RULESET = BOUNDARY_RULESET
    N = N
    DEN = DEN
    FACTOR = FACTOR
    MAX_BAND = MAX_BAND
    State = Boundary
    Receipt = BlockAudit
    fast_forces = staticmethod(fast_forces)
    _integer = staticmethod(_integer)
    audit_block = staticmethod(_synchronized)
    apply_block = staticmethod(_apply_synchronized)


SYNCHRONIZED = SynchronizedLaw()


SKIN = b.Q // 8
_RADIUS = 2 * b.Q + 1 + 2 * SKIN
_CANDIDATE = tuple((p[4] * b.Q + 100 * (1 + 2 * SKIN)) ** 2 for p in b.PARAM)
_STENCIL = tuple((p[4] * b.Q + 100) ** 2 for p in b.PARAM)
Ints = tuple[int, ...]
Pairs = tuple[b.Edge, ...]
Evolution = tuple[sub.Vecs, sub.Vecs, Ints, Ints]

_rm8: ModuleType | None
try:
    _rm8 = import_module("simtheory._rm8")
except ModuleNotFoundError as exc:
    if exc.name != "simtheory._rm8":
        raise
    _rm8 = None


def native_available() -> bool:
    return _rm8 is not None


@cache
def _tables() -> tuple[object, ...]:
    return tuple(b.table(i) for i in range(3))


def _free(r: b.Vector, e: int) -> b.Vector:
    m = 2 * N * N * b.MASS[e]
    return b.nearest(r[0], m), b.nearest(r[1], m), b.nearest(r[2], m)


def _plan(frame: b.State) -> tuple[Ints, Pairs]:
    """One periodic bin halo. A pair promotes just its two endpoints."""
    if type(frame) is not b.State:
        raise ValueError("invalid frame")
    box = frame.box
    n = box // _RADIUS  # n >= 3 even at the minimum permitted box
    half = box // 2
    cells: dict[b.Vector, list[int]] = {}
    pairs: list[b.Edge] = []
    counts = [1] * len(frame.x)
    for j, (x, y, z) in enumerate(frame.x):
        e = frame.species[j]
        d = _free(frame.p[j], e)
        if N * N * b.dot(d, d) > SKIN * SKIN:
            counts[j] = N
        home = x * n // box, y * n // box, z * n // box
        axes = [((q - 1) % n, q, (q + 1) % n) for q in home]
        for key in product(*axes):
            for i in cells.get(sub.vector(*key), ()):
                u, v, w = frame.x[i]
                dx = (u - x + half) % box - half
                dy = (v - y + half) % box - half
                dz = (w - z + half) % box - half
                if 10000 * (dx * dx + dy * dy + dz * dz) <= _CANDIDATE[e + frame.species[i]]:
                    counts[i] = counts[j] = N
                    pairs.append((i, j))
        cells.setdefault(home, []).append(j)
    return tuple(counts), tuple(sorted(pairs))


def schedule(frame: b.State) -> Ints:
    return _plan(frame)[0]


@dataclass(frozen=True)
class ScheduledReceipt:
    state: Boundary
    parent: str
    counts: Ints
    energies: Ints
    bounds: Ints
    ruleset: ClassVar[int]
    domain: ClassVar[bytes]

    def root(self) -> str:
        """Commit to both boundary roots, the schedule and the entire audit."""
        _shape(self, type(self))
        h = blake2b(digest_size=32, person=self.domain)
        h.update(self.ruleset.to_bytes(8, "little"))
        h.update(bytes.fromhex(self.parent))
        h.update(bytes.fromhex(self.state.root()))
        h.update(len(self.counts).to_bytes(8, "little"))
        h.update(bytes(self.counts))
        for value in self.energies + self.bounds:
            h.update(_integer(value))
        return h.hexdigest()


@dataclass(frozen=True)
class AdaptiveReceipt(ScheduledReceipt):
    ruleset = 0x434D0006
    domain = b"st-chem-v06"


@dataclass(frozen=True)
class PeroxideReceipt(ScheduledReceipt):
    ruleset = 0x434D0007
    domain = b"st-chem-v07"


@dataclass(frozen=True)
class AtctReceipt(ScheduledReceipt):
    ruleset = 0x434D0008
    domain = b"st-chem-v08"


@dataclass(frozen=True)
class TransferReceipt(ScheduledReceipt):
    ruleset = 0x434D0009
    domain = b"st-chem-v09"


@dataclass(frozen=True)
class SaddleReceipt(ScheduledReceipt):
    ruleset = 0x434D000A
    domain = b"st-chem-v10"


@dataclass(frozen=True)
class CoupledReceipt(ScheduledReceipt):
    ruleset = 0x434D000B
    domain = b"st-chem-v11"


@dataclass(frozen=True)
class Ho2ohReceipt(ScheduledReceipt):
    ruleset = 0x434D000C
    domain = b"st-chem-v12"


def _shape(r: ScheduledReceipt, expected: type[ScheduledReceipt]) -> None:
    # bool, float and Fraction can compare equal to an integer.
    allowed = (AdaptiveReceipt, PeroxideReceipt, AtctReceipt, TransferReceipt, SaddleReceipt, CoupledReceipt, Ho2ohReceipt)
    if type(r) is not expected or expected not in allowed or type(r.state) is not Boundary:
        raise ValueError("invalid receipt or child")
    if type(r.parent) is not str or len(r.parent) != 64 or any(c not in "0123456789abcdef" for c in r.parent):
        raise ValueError("invalid parent")
    for row, size in ((r.counts, len(r.state.cycle.frame.x)), (r.energies, N + 1), (r.bounds, N)):
        if type(row) is not tuple or len(row) != size or any(type(x) is not int for x in row):
            raise ValueError("invalid audit shape or type")
    if any(c not in (1, N) for c in r.counts) or any(h < 0 for h in r.bounds):
        raise ValueError("invalid count or bound")


def _positions(frame: b.State, active: tuple[int, ...], x: sub.Vecs, free: dict[int, b.Vector], k: int) -> sub.Vecs:
    out = list(frame.x)
    for i, pos in zip(active, x, strict=True):
        out[i] = pos
    for i, (a, c, d) in free.items():
        u, v, w = frame.x[i]
        out[i] = (u + k * a) % frame.box, (v + k * c) % frame.box, (w + k * d) % frame.box
    return tuple(out)


def _separation(frame: b.State, x: sub.Vecs, counts: Ints) -> None:
    """On a lost displacement certificate, test actual ownership before accepting."""
    for (i, j), d in b.neighbours(frame.box, x).items():
        if counts[i] != counts[j] and 10000 * b.dot(d, d) <= _STENCIL[frame.species[i] + frame.species[j]]:
            raise ValueError("contact with free flight")


def _active_steps(
    state: Boundary,
    counts: Ints,
    evaluate: Callable[[b.State], b.Evaluation],
    *,
    check_genesis: bool,
) -> Evolution:
    """Advance the interacting subset. Keep spectator energy in the same units."""
    frame = state.cycle.frame
    active = tuple(i for i, c in enumerate(counts) if c == N)
    free = {i: _free(frame.p[i], frame.species[i]) for i, c in enumerate(counts) if c == 1}
    offset = sum((sub.BASE // b.MASS[frame.species[i]]) * b.dot(frame.p[i], frame.p[i]) for i in free)

    species = tuple(frame.species[i] for i in active)
    start = b.State(frame.box, species, tuple(frame.x[i] for i in active), tuple(frame.p[i] for i in active), frame.tick)
    cycle = sub.Subcycle(N, start)
    momentum = start.momentum()
    moved = (b.ZERO,) * len(active)
    f = evaluate(start)
    energies = [offset + cycle.numerator(f)]
    bounds: list[int] = []
    if check_genesis and frame.tick == 0 and energies[0] != state.reference:
        raise ValueError("genesis reference")
    for k in range(1, N + 1):
        cycle, shifts = cycle._advance(f)
        now = cycle.frame
        if cycle.n != N or now.tick != start.tick + k or now.box != start.box:
            raise ValueError("clock or box")
        if now.species != species or now.momentum() != momentum:
            raise ValueError("species or momentum")
        if free:
            moved = b.plus(moved, shifts)
            if any(b.dot(d, d) > SKIN * SKIN for d in moved):
                _separation(frame, _positions(frame, active, now.x, free, k), counts)
        g = evaluate(now)
        value = offset + cycle.numerator(g)
        bounds.append(_increment(f, g, now, shifts, value - energies[-1]))
        energies.append(value)
        f = g
    p = list(frame.p)
    for i, r in zip(active, cycle.frame.p, strict=True):
        p[i] = r
    return _positions(frame, active, cycle.frame.x, free, N), tuple(p), tuple(energies), tuple(bounds)


def _bend_steps(state: Boundary, counts: Ints) -> Evolution:
    frame = state.cycle.frame
    if all(c == N for c in counts):
        full = _synchronized(state)
        end = full.state.cycle.frame
        return end.x, end.p, full.energies, full.bounds
    if all(c == 1 for c in counts):
        free = {i: _free(r, frame.species[i]) for i, r in enumerate(frame.p)}
        offset = sum((sub.BASE // b.MASS[frame.species[i]]) * b.dot(frame.p[i], frame.p[i]) for i in free)
        return _positions(frame, (), (), free, N), frame.p, (offset,) * (N + 1), (0,) * N
    return _active_steps(state, counts, fast_forces, check_genesis=False)


def _reverse(end: Boundary, evaluate: Callable[[b.State], b.Evaluation]) -> Boundary:
    """Invert the physical map. Each law then verifies its own forward schedule."""
    s = end.cycle.frame
    if s.tick < N:
        raise ValueError("no predecessor")
    for _ in range(N):
        x = sub.wrap(s.x, sub.drift(s.p, s.species, N), s.box, -1)
        prev = b.State(s.box, s.species, x, s.p, s.tick - 1)
        p = b.plus(s.p, sub.scale(evaluate(prev).kick, 2), -1)
        s = b.State(s.box, s.species, x, p, prev.tick)
    return Boundary(sub.Subcycle(N, s), end.reference, end.band)


def _audit(state: Boundary, fast: bool, force: bool) -> AdaptiveReceipt:
    if type(state) is not Boundary or type(fast) is not bool:
        raise ValueError("invalid block argument")
    frame = state.cycle.frame
    counts, pairs = _plan(frame)
    if force:
        counts = (N,) * len(frame.x)
    result: Evolution | None = None
    if fast and _rm8 is not None:
        result = _rm8.evolve(frame.box, frame.species, frame.x, frame.p, counts, pairs, _tables())
    if result is None:
        # No resolution change. Rebuild active neighborhoods on every fine step.
        result = _bend_steps(state, counts)
    x, p, energies, bounds = result
    end = b.State(frame.box, frame.species, x, p, frame.tick + N)
    if end.momentum() != frame.momentum():
        raise ValueError("momentum")
    child = Boundary(sub.Subcycle(N, end), state.reference, state.band)
    receipt = AdaptiveReceipt(child, state.root(), counts, energies, bounds)
    _shape(receipt, AdaptiveReceipt)
    if frame.tick == 0 and energies[0] != state.reference:
        raise ValueError("genesis reference")
    limit = state.band.numerator * DEN
    for value in energies:
        if abs(value - state.reference) * state.band.denominator > limit:
            raise ValueError("energy band")
    for k, bound in enumerate(bounds):
        if 8 * abs(energies[k + 1] - energies[k]) > FACTOR * bound:
            raise ValueError("increment bound")
    return receipt


@dataclass(frozen=True)
class AdaptiveLaw:
    """Certify free flight and otherwise use the synchronized bend stencil."""

    RULESET = AdaptiveReceipt.ruleset
    State = Boundary
    Receipt = AdaptiveReceipt
    N = N
    DEN = DEN
    SKIN = SKIN
    schedule = staticmethod(schedule)
    native_available = staticmethod(native_available)

    def audit_block(self, state: Boundary, *, fast: bool = True) -> AdaptiveReceipt:
        return _audit(state, fast, False)

    def apply_block(self, state: Boundary, *, fast: bool = True) -> Boundary:
        return self.audit_block(state, fast=fast).state

    def forced_fine(self, state: Boundary) -> AdaptiveReceipt:
        """Timing control only. Verification always derives counts from the parent."""
        return _audit(state, True, True)

    def verify(self, state: Boundary, receipt: AdaptiveReceipt) -> Boundary:
        _shape(receipt, AdaptiveReceipt)
        if type(state) is not Boundary or receipt.parent != state.root():
            raise ValueError("wrong parent")
        replay = self.audit_block(state, fast=False)
        if receipt != replay:
            raise ValueError("block replay mismatch")
        return replay.state

    def undo(self, receipt: AdaptiveReceipt) -> Boundary:
        _shape(receipt, AdaptiveReceipt)
        parent = _reverse(receipt.state, fast_forces)
        self.verify(parent, receipt)
        return parent


ADAPTIVE = AdaptiveLaw()


_Receipt = TypeVar("_Receipt", bound=ScheduledReceipt)


class _CoordinatedLaw(Generic[_Receipt]):
    """A shared block and inverse. Subclasses bind the force and receipt domain."""

    Receipt: type[_Receipt]
    State = Boundary
    N = N
    DEN = DEN
    schedule = staticmethod(schedule)

    @staticmethod
    def forces(frame: b.State) -> b.Evaluation:
        raise NotImplementedError

    def genesis(self, cycle: sub.Subcycle, band: int | Fraction) -> Boundary:
        if type(cycle) is not sub.Subcycle or cycle.n != N or cycle.frame.tick:
            raise ValueError("genesis")
        return Boundary(cycle, cycle.numerator(self.forces(cycle.frame)), _band(band))

    def start(self, original: b.State, band: int | Fraction) -> Boundary:
        if type(original) is not b.State or original.tick:
            raise ValueError("initial frame")
        j = self.forces(original).kick
        p = b.plus(sub.scale(original.p, 2 * N), sub.scale(j, N - 1))
        frame = b.State(original.box, original.species, original.x, p)
        return self.genesis(sub.Subcycle(N, frame), band)

    def audit_block(self, state: Boundary) -> _Receipt:
        if type(state) is not Boundary:
            raise ValueError("state")
        frame = state.cycle.frame
        counts = self.schedule(frame)
        x, p, energies, bounds = _active_steps(state, counts, self.forces, check_genesis=True)
        if any(abs(a - state.reference) * state.band.denominator > DEN * state.band.numerator for a in energies):
            raise ValueError("energy band")
        end = b.State(frame.box, frame.species, x, p, frame.tick + N)
        if end.momentum() != frame.momentum():
            raise ValueError("momentum")
        child = Boundary(sub.Subcycle(N, end), state.reference, state.band)
        receipt = self.Receipt(child, state.root(), counts, energies, bounds)
        _shape(receipt, self.Receipt)
        return receipt

    def apply_block(self, state: Boundary) -> Boundary:
        return self.audit_block(state).state

    def verify(self, state: Boundary, receipt: _Receipt) -> Boundary:
        _shape(receipt, self.Receipt)
        if type(state) is not Boundary or receipt.parent != state.root() or receipt != self.audit_block(state):
            raise ValueError("block replay mismatch")
        return receipt.state

    def undo(self, receipt: _Receipt) -> Boundary:
        _shape(receipt, self.Receipt)
        parent = _reverse(receipt.state, self.forces)
        self.verify(parent, receipt)
        return parent


@dataclass(frozen=True)
class PeroxideLaw(_CoordinatedLaw[PeroxideReceipt]):
    RULESET = PeroxideReceipt.ruleset
    Receipt = PeroxideReceipt
    potential = staticmethod(coordination.potential)
    forces = staticmethod(coordination.forces)


@dataclass(frozen=True)
class AtctLaw(_CoordinatedLaw[AtctReceipt]):
    RULESET = AtctReceipt.ruleset
    Receipt = AtctReceipt
    potential = staticmethod(coordination.potential8)
    forces = staticmethod(coordination.forces8)


@dataclass(frozen=True)
class TransferLaw(_CoordinatedLaw[TransferReceipt]):
    RULESET = TransferReceipt.ruleset
    Receipt = TransferReceipt
    potential = staticmethod(coordination.transfer_potential)
    forces = staticmethod(coordination.transfer_forces)


@dataclass(frozen=True)
class SaddleLaw(_CoordinatedLaw[SaddleReceipt]):
    RULESET = SaddleReceipt.ruleset
    Receipt = SaddleReceipt
    potential = staticmethod(coordination.saddle_potential)
    forces = staticmethod(coordination.saddle_forces)


@dataclass(frozen=True)
class CoupledLaw(_CoordinatedLaw[CoupledReceipt]):
    RULESET = CoupledReceipt.ruleset
    Receipt = CoupledReceipt
    potential = staticmethod(coordination.coupled_potential)
    forces = staticmethod(coordination.coupled_forces)


@dataclass(frozen=True)
class Ho2ohLaw(_CoordinatedLaw[Ho2ohReceipt]):
    RULESET = Ho2ohReceipt.ruleset
    Receipt = Ho2ohReceipt
    potential = staticmethod(ho2oh.potential)
    forces = staticmethod(ho2oh.forces)
    graph = staticmethod(ho2oh.graph)

    @staticmethod
    def schedule(frame: b.State) -> Ints:
        # The TRANSFER free-flight certificate cannot see this longer OH support.
        ho2oh.check(frame)
        return (N,) * len(frame.x)


COUPLED = CoupledLaw()
HO2OH_SADDLE = Ho2ohLaw()
TRANSFER_SADDLE = SaddleLaw()
PEROXIDE = PeroxideLaw()
ATCT = AtctLaw()
TRANSFER = TransferLaw()
