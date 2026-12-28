"""XB-9 ledger v0.1. Commit the complete integer slice and re-execute one hop."""

from __future__ import annotations

from collections.abc import Iterator, Sequence
from dataclasses import dataclass, replace
from struct import Struct

import numpy as np

from . import ledger as L
from .contracts.rational_phase_walk import encode
from .contracts.walk_radiate import RULE, Radiator, Slice, rot

_SETTINGS = Struct("<IIIBB")
_MAX_SIDE = 256
MAX_TOKEN = 16 << 20
_MAX_COMPONENT = 4096
_ZERO = encode(0)
_ACCOUNTS = ("k", "re", "field", "support", "total")
_ERRORS = (ValueError, TypeError, AttributeError, ArithmeticError, LookupError)


def _settings(q: int, n: int, gauge: int, on: bool) -> bytes:
    if any(type(x) is not int for x in (q, n, gauge)) or type(on) is not bool:
        raise L.InvalidBlock("noncanonical settings")
    if q not in (16, 32) or not 0 < n <= _MAX_SIDE or n % q or gauge not in (0, 1):
        raise L.InvalidBlock("bad flux bundle or gauge")
    return _SETTINGS.pack(RULE, q, n, gauge, on)


@dataclass(frozen=True, slots=True, eq=False)
class State:
    """The slice alone omits the settings needed to reconstruct the next tick."""

    q: int
    n: int
    gauge: int
    on: bool
    slice: Slice

    @classmethod
    def start(cls, q: int, n: int, gauge: int, on: bool, launch: np.ndarray) -> State:
        _settings(q, n, gauge, on)
        try:
            return cls(q, n, gauge, on, Radiator(q, n, gauge, on).start(launch))
        except _ERRORS as exc:
            raise L.InvalidBlock("invalid Gaussian launch") from exc

    def state_root(self) -> bytes:
        return state_root(self)


def _copy(state: State) -> State:
    """Detach mutable array storage and reject coercions before any arithmetic."""
    if type(state) is not State or not all(hasattr(state, name) for name in State.__dataclass_fields__):
        raise L.InvalidBlock("expected a radiating state")
    _settings(state.q, state.n, state.gauge, state.on)
    s = state.slice
    if type(s) is not Slice or vars(s).keys() != Slice.__dataclass_fields__.keys():
        raise L.InvalidBlock("noncanonical slice fields")
    if type(s.t) is not int or not 0 <= s.t <= L.U64_MAX or type(s.d) is not int or s.d <= 0:
        raise L.InvalidBlock("invalid time or scale")
    n, h = state.n, state.q // 4
    face, edge = (n, n, h), (2, n, n, h)
    shapes: dict[str, tuple[int, ...]] = {
        "psi": (4, n, n, 2 * h),
        "rho": face,
        "beta": face,
        "e": edge,
        "b": face,
        "a": edge,
        "j": edge,
        "links": (2, n, n),
        **dict.fromkeys(_ACCOUNTS, (h,)),
    }
    arrays = {}
    for name, shape in shapes.items():
        a = getattr(s, name)
        dtype = np.dtype(int) if name == "links" else np.dtype(object)
        if type(a) is not np.ndarray or a.shape != shape or a.dtype != dtype:
            raise L.InvalidBlock(f"bad {name} shape or dtype")
        a = a.copy(order="C")
        if name == "links":
            if np.any(a < 0) or np.any(a >= state.q):
                raise L.InvalidBlock("invalid link indices")
        elif any(type(v) is not int for v in a.flat):
            raise L.InvalidBlock(f"noninteger {name} coefficient")
        arrays[name] = a
    return replace(state, slice=Slice(s.t, s.d, **arrays))


def _metadata(state: State) -> bytes:
    s = state.slice
    settings = _settings(state.q, state.n, state.gauge, state.on)
    accounts = b"".join(encode(v) for name in _ACCOUNTS for v in getattr(s, name))
    return settings + L.u64(s.t) + encode(s.d) + accounts


def _cells(state: State) -> Iterator[bytes]:
    """One record per site. Bring the port/axis behind y,x before flattening."""
    s, n = state.slice, state.n
    planes = (s.psi, s.rho, s.beta, s.e, s.b, s.a, s.j)
    columns = [(np.moveaxis(a, 0, 2) if a.ndim == 4 else a).reshape(n * n, -1) for a in planes]
    # Never hash an object array's raw buffer (it holds process-local pointers).
    for i, row in enumerate(np.concatenate(columns, axis=1)):
        y, x = divmod(i, n)
        values = b"".join(encode(v) if v else _ZERO for v in row)
        yield L.u32(x) + L.u32(y) + values + bytes((s.links[0, y, x], s.links[1, y, x]))


def snapshot_bytes(state: State) -> bytes:
    clean = _copy(state)
    return _metadata(clean) + b"".join(_cells(clean))


def _root(clean: State) -> bytes:
    level = [L.H(b"st-rad-leaf", cell) for cell in _cells(clean)]
    while len(level) > 1:
        pairs = [L.H(b"st-rad-node", level[i] + level[i + 1]) for i in range(0, len(level) - 1, 2)]
        if len(level) % 2:
            pairs.append(level[-1])
        level = pairs
    return L.H(b"st-rad-root", _metadata(clean) + level[0])


def state_root(state: State) -> bytes:
    """A commitment checks representation. Only replay proves reachability."""
    return _root(_copy(state))


def _audit(state: State) -> Radiator:
    law = Radiator(state.q, state.n, state.gauge, state.on)
    try:
        law.audit(state.slice)
    except _ERRORS as exc:
        raise L.InvalidBlock("slice failed XB-9 invariants") from exc
    return law


def _launch(clean: State, law: Radiator) -> bytes:
    s = clean.slice
    if s.t != 0:
        raise L.InvalidBlock("expected tick zero")
    # Undo the change of frame so the token is always a Gaussian launch.
    psi = rot(s.psi, -law.frame[None]) if clean.gauge else s.psi
    values = psi[..., :: clean.q // 4]
    if any(v.bit_length() > 8 * _MAX_COMPONENT for v in values.flat):
        raise L.InvalidBlock("oversized launch coefficient")
    data = bytearray(_settings(clean.q, clean.n, clean.gauge, clean.on))
    for v in values.flat:
        data.extend(encode(v))
        if len(data) > MAX_TOKEN:
            raise L.InvalidBlock("oversized genesis token")
    try:
        fresh = law.start(psi)
    except _ERRORS as exc:
        raise L.InvalidBlock("invalid tick-zero spinor") from exc
    if fresh.d != s.d or any(not np.array_equal(getattr(fresh, k), v) for k, v in vars(s).items()):
        raise L.InvalidBlock("inconsistent prepared state")
    return bytes(data)


def genesis_bytes(state: State) -> bytes:
    clean = _copy(state)
    return _launch(clean, _audit(clean))


def read_genesis(data: bytes, trusted_root: bytes) -> State:
    if type(trusted_root) is not bytes or len(trusted_root) != 32:
        raise L.InvalidBlock("bad trusted root")
    pos = _SETTINGS.size
    if type(data) is not bytes or not pos <= len(data) <= MAX_TOKEN:
        raise L.InvalidBlock("invalid genesis size")
    rule, q, n, gauge, on = _SETTINGS.unpack_from(data)
    if rule != RULE or on > 1 or _settings(q, n, gauge, bool(on)) != data[:pos]:
        raise L.InvalidBlock("invalid genesis settings")
    if len(data) < pos + 5 * 8 * n * n:
        raise L.InvalidBlock("short genesis token")
    values = []
    for _ in range(8 * n * n):
        if pos + 5 > len(data):
            raise L.InvalidBlock("missing coefficient")
        sign = data[pos]
        size = int.from_bytes(data[pos + 1 : pos + 5], "little")
        end = pos + 5 + size
        if size > _MAX_COMPONENT or end > len(data):
            raise L.InvalidBlock("invalid coefficient size")
        if sign > 1 or (sign and not size) or (size and not data[end - 1]):
            raise L.InvalidBlock("nonminimal coefficient")
        v = int.from_bytes(data[pos + 5 : end], "little")
        values.append(-v if sign else v)
        pos = end
    if pos != len(data):
        raise L.InvalidBlock("trailing bytes")
    psi = np.zeros((4, n, n, q // 2), dtype=object)
    psi[..., :: q // 4] = np.array(values, dtype=object).reshape(4, n, n, 2)
    initial = State.start(q, n, gauge, bool(on), psi)
    if state_root(initial) != trusted_root:
        raise L.InvalidBlock("untrusted genesis")
    return initial


def _header(link: bytes, state: State) -> L.Block:
    return L.Block(link, state.slice.t, RULE, _root(state), 0, (0, 0), (0, 0))


def genesis(state: State) -> L.Block:
    clean = _copy(state)
    return _header(L.H(b"st-rad-genesis", _launch(clean, _audit(clean))), clean)


def check_header(block: L.Block) -> None:
    if type(block) is not L.Block or vars(block).keys() != L.Block.__dataclass_fields__.keys():
        raise L.InvalidBlock("expected plain block fields")
    L.check_block(block)
    if block.ruleset != RULE:
        raise L.InvalidBlock("wrong radiating ruleset")
    if block.mass or block.momentum != (0, 0) or block.obstacle_impulse != (0, 0) or block.producer != L.ZERO32:
        raise L.InvalidBlock("nonzero reserved field")


def _bind(state: State, parent: L.Block) -> tuple[State, Radiator]:
    check_header(parent)
    clean = _copy(state)
    if parent.height != clean.slice.t or parent.state_root != _root(clean):
        raise L.InvalidBlock("checkpoint mismatch")
    law = _audit(clean)
    if not parent.height and parent.parent_hash != L.H(b"st-rad-genesis", _launch(clean, law)):
        raise L.InvalidBlock("genesis commitment mismatch")
    return clean, law


def validate_checkpoint(state: State, trusted: L.Block) -> None:
    """Above height zero the caller must already trust this header."""
    _bind(state, trusted)


def _advance(before: State, parent: L.Block) -> tuple[State, L.Block]:
    clean, law = _bind(before, parent)
    if parent.height == L.U64_MAX:
        raise L.InvalidBlock("height exhausted")
    try:
        # Construct fresh bias and frame from the committed settings. step()
        # checks continuity, field and walker work, Gauss and joint energy.
        after = replace(clean, slice=law.step(clean.slice))
    except _ERRORS as exc:
        raise L.InvalidBlock("XB-9 transition failed") from exc
    if after.slice.t != parent.height + 1 or after.slice.d != 4 * clean.slice.d:
        raise L.InvalidBlock("wrong successor clock or scale")
    return after, _header(parent.hash(), after)


def validate(before: State, parent: L.Block, block: L.Block, claimed: State | None = None) -> State:
    check_header(parent)
    check_header(block)
    if block.height != parent.height + 1 or block.parent_hash != parent.hash():
        raise L.InvalidBlock("wrong height or parent link")
    after, expected = _advance(before, parent)
    if block != expected:
        raise L.InvalidBlock("radiating replay mismatch")
    if claimed is not None and snapshot_bytes(claimed) != snapshot_bytes(after):
        raise L.InvalidBlock("false claimed slice")
    return after


def replay(initial: State, blocks: Sequence[L.Block]) -> State:
    if not blocks:
        raise L.InvalidBlock("missing genesis")
    check_header(blocks[0])
    state = _copy(initial)
    if blocks[0] != genesis(state):
        raise L.InvalidBlock("genesis mismatch")
    for i in range(1, len(blocks)):
        state = L.validate(state, blocks[i - 1], blocks[i])
    return state


@dataclass
class Chain:
    world: State
    blocks: list[L.Block]

    @classmethod
    def start(cls, initial: State) -> Chain:
        clean = _copy(initial)
        return cls(clean, [genesis(clean)])

    def advance(self) -> L.Block:
        after, block = _advance(self.world, self.blocks[-1])
        self.blocks.append(replace(block))
        self.world = after
        return block

    def accept(self, block: L.Block, claimed: State | None = None) -> None:
        after = validate(self.world, self.blocks[-1], block, claimed)
        self.blocks.append(replace(block))
        self.world = after
