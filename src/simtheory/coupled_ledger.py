"""Joint v0.2/v0.3 checkpoints and transitions. See runs/2026-12-26_coupled_ledger.md.

Both rulesets fix identity streaming and zero temporal exponent. There is no
uncommitted caller-selected program. The block root is the contract's joint
root verbatim. Gas accounting slots and producer are always zero.
"""

from __future__ import annotations

from collections.abc import Sequence
from dataclasses import dataclass, replace
from struct import Struct
from struct import error as StructError
from types import MappingProxyType

from simtheory import em_ledger, ledger as L
from simtheory.contracts.backreaction import BackreactingBlock
from simtheory.contracts.closed_system import Accounts, ClosedBlock
from simtheory.contracts.coupled_block import CoupledBlock
from simtheory.contracts.lattice_em import RULESET_PLASMA, EMState
from simtheory.contracts.quantum_walk_gauge import EMPTY, Coin, GaugeWalk, Layer, Links, Site

State = BackreactingBlock | ClosedBlock
V02, V03 = 0x43420002, 0x43420003
_STREAM = Layer()
_INVALID = (TypeError, ValueError, OverflowError, StructError, AttributeError, LookupError)
_HEAD = Struct("<IqqQQ")
_CELL = {V02: Struct("<7qBB8q"), V03: Struct("<7qBB16q")}


def _plain(obj: object, cls: type) -> None:
    if type(obj) is not cls or vars(obj).keys() != vars(cls)["__dataclass_fields__"].keys():
        raise L.InvalidBlock(f"expected plain {cls.__name__} fields")


def _unpack(core: CoupledBlock) -> tuple[EMState, GaugeWalk]:
    # Public .em copies rows, potentially normalizing a malformed input.
    # Inspect both actual private slices before accepting any checkpoint.
    _plain(core, CoupledBlock)
    em = core._em
    em_ledger.validated_root(em)
    w = core.walk
    _plain(w, GaugeWalk)
    _plain(w.links, Links)
    if type(w.cells) is not MappingProxyType:
        raise L.InvalidBlock("expected frozen channels")
    walk = GaugeWalk(Links(w.links.ax, w.links.ay), dict(w.cells), w.charge, w.t, w.mixes, w.n0)
    if len(walk.cells) != len(w.cells):
        raise L.InvalidBlock("noncanonical empty coin")
    return em, walk


def _snapshot(state: State) -> State:
    """Reconstruct from typed data. Never step a supplied instance directly."""
    try:
        if isinstance(state, BackreactingBlock):
            _plain(state, BackreactingBlock)
            em, walk = _unpack(state._core)
            return BackreactingBlock(em, walk, state.units, state.background)
        _plain(state, ClosedBlock)
        em, plus = _unpack(state._positive)
        other, minus = _unpack(state._negative)
        if em != other:
            raise L.InvalidBlock("different EM slices for the two signs")
        # None is a convenience at construction, never a stored origin.
        if type(state.origin) is not tuple:
            raise L.InvalidBlock("missing stored origin")
        a = state.accounts
        _plain(a, Accounts)
        accounts = Accounts(a.w_plus, a.w_minus, a.plasma, a.support_x, a.support_y)
        return ClosedBlock(em, plus, minus, state.units, accounts, state.origin)
    except _INVALID as exc:
        raise L.InvalidBlock(f"invalid coupled snapshot: {exc}") from exc


def validated_root(state: State) -> bytes:
    return _snapshot(state).state_root()


def _law(state: State) -> int:
    return V02 if isinstance(state, BackreactingBlock) else V03


def check_header(block: L.Block) -> None:
    _plain(block, L.Block)
    L.check_block(block)
    if block.ruleset not in _CELL:
        raise L.InvalidBlock("unknown coupled ruleset")
    if block.mass or block.momentum != (0, 0) or block.obstacle_impulse != (0, 0) or block.producer != L.ZERO32:
        raise L.InvalidBlock("nonzero reserved coupled header field")


def _block(state: State, parent: L.Block | None) -> L.Block:
    law = _law(state)
    tick = state.walk.t if isinstance(state, BackreactingBlock) else state.plus.t
    root = state.state_root()
    if parent is None:
        if tick:
            raise L.InvalidBlock("expected coupled genesis tick zero")
        link = L.H(b"st-cb-genesis", L.u32(law) + root)
    else:
        link = parent.hash()
    return L.Block(link, tick, law, root, 0, (0, 0), (0, 0))


def genesis(state: State) -> L.Block:
    return _block(_snapshot(state), None)


def _checkpoint(state: State, trusted: L.Block) -> State:
    check_header(trusted)
    clean = _snapshot(state)
    if trusted.ruleset != _law(clean) or trusted.height != clean.em.tick:
        raise L.InvalidBlock("parent height or ruleset mismatch")
    if trusted.state_root != clean.state_root():
        raise L.InvalidBlock("parent root mismatch")
    if not trusted.height and trusted != _block(clean, None):
        raise L.InvalidBlock("bad genesis commitment")
    return clean


def validate_checkpoint(state: State, trusted: L.Block) -> None:
    """Above height zero the caller must already trust this header."""
    _checkpoint(state, trusted)


def _transition(before: State) -> State:
    try:
        after: State
        pairs: tuple[tuple[GaugeWalk, GaugeWalk], ...]
        if isinstance(before, BackreactingBlock):
            after = _snapshot(before.step(_STREAM))
            if not isinstance(after, BackreactingBlock) or after.background != before.background:
                raise L.InvalidBlock("countercharge changed")
            pairs = ((before.walk, after.walk),)
        else:
            after = _snapshot(before.step(_STREAM, _STREAM))
            if not isinstance(after, ClosedBlock) or after.origin != before.origin:
                raise L.InvalidBlock("closed origin changed")
            pairs = ((before.plus, after.plus), (before.minus, after.minus))
        a, b = before.em, after.em
        if (a.width, a.height, a.tick + 1, before.units) != (b.width, b.height, b.tick, after.units):
            raise L.InvalidBlock("geometry, clock or charge changed")
        if a.pos != b.pos or a.token_totals() != b.token_totals():
            raise L.InvalidBlock("fixed ions or species totals changed")
        for old, new in pairs:
            if (old.charge, old.n0, old.mixes) != (new.charge, new.n0, new.mixes):
                raise L.InvalidBlock("stream metadata changed")
        return after
    except _INVALID as exc:
        raise L.InvalidBlock(f"invalid coupled transition: {exc}") from exc


def validate(before: State, parent: L.Block, block: L.Block, claimed: State | None = None) -> State:
    """Bind to a trusted parent, recompute one tick and return only local data."""
    clean = _checkpoint(before, parent)
    check_header(block)
    if block.ruleset != parent.ruleset or block.height != parent.height + 1:
        raise L.InvalidBlock("wrong successor law or height")
    if block.parent_hash != parent.hash():
        raise L.InvalidBlock("wrong parent link")
    expected = _transition(clean)
    if block.state_root != expected.state_root():
        raise L.InvalidBlock("coupled replay mismatch")
    if claimed is not None and _snapshot(claimed) != expected:
        raise L.InvalidBlock("claimed snapshot mismatch")
    return expected


def replay(initial: State, blocks: Sequence[L.Block]) -> State:
    if not blocks:
        raise L.InvalidBlock("missing genesis")
    state = _snapshot(initial)
    check_header(blocks[0])
    if blocks[0] != _block(state, None):
        raise L.InvalidBlock("genesis mismatch")
    for n in range(1, len(blocks)):
        state = L.validate(state, blocks[n - 1], blocks[n])
    return state


@dataclass
class Chain:
    world: State
    blocks: list[L.Block]

    @classmethod
    def start(cls, initial: State) -> Chain:
        clean = _snapshot(initial)
        return cls(clean, [_block(clean, None)])

    def advance(self) -> L.Block:
        parent = self.blocks[-1]
        after = _transition(_checkpoint(self.world, parent))
        block = _block(after, parent)
        self.blocks.append(replace(block))
        self.world = after
        return block

    def accept(self, block: L.Block, claimed: State | None = None) -> None:
        after = validate(self.world, self.blocks[-1], block, claimed)
        self.blocks.append(replace(block))
        self.world = after


def _channels(w: GaugeWalk, p: Site) -> tuple[int, ...]:
    return tuple(v for pair in w.cells.get(p, EMPTY) for v in pair)


def genesis_bytes(state: State) -> bytes:
    """Encode only independent tick-zero data. Derived accounts, norms etc. are implicit."""
    state = _snapshot(state)
    law = _law(state)
    em = state.em
    if em.tick:
        raise L.InvalidBlock("expected genesis tick zero")
    walk = state.walk if isinstance(state, BackreactingBlock) else state.plus
    data = bytearray(_HEAD.pack(law, state.units, walk.charge, em.width, em.height))
    for y in range(em.height):
        for x in range(em.width):
            extra = _channels(state.minus, (x, y)) if isinstance(state, ClosedBlock) else ()
            data.extend(
                _CELL[law].pack(
                    *(g[y][x] for g in em.grids()),
                    walk.links.ax[y][x],
                    walk.links.ay[y][x],
                    *_channels(walk, (x, y)),
                    *extra,
                )
            )
    return bytes(data)


def _coin(v: tuple[int, ...]) -> Coin:
    return (v[0], v[1]), (v[2], v[3]), (v[4], v[5]), (v[6], v[7])


def read_genesis(data: bytes, trusted_root: bytes) -> State:
    """Check exact length before allocation. ROOT must come from an independent source."""
    if type(data) is not bytes or len(data) < _HEAD.size:
        raise L.InvalidBlock("short coupled genesis")
    if type(trusted_root) is not bytes or len(trusted_root) != 32:
        raise L.InvalidBlock("bad trusted root")
    law, units, charge, w, h = _HEAD.unpack_from(data)
    if law not in _CELL or (law == V03 and charge != 1) or min(w, h) < 3:
        raise L.InvalidBlock("bad coupled genesis parameters")
    record = _CELL[law]
    if len(data) != _HEAD.size + w * h * record.size:
        raise L.InvalidBlock("bad coupled genesis size")
    em = EMState.vacuum(w, h, RULESET_PLASMA)
    ax, ay = [[0] * w for _ in range(h)], [[0] * w for _ in range(h)]
    first: dict[Site, Coin] = {}
    second: dict[Site, Coin] = {}
    for i, v in enumerate(record.iter_unpack(memoryview(data)[_HEAD.size :])):
        y, x = divmod(i, w)
        for g, n in zip(em.grids(), v[:7], strict=True):
            g[y][x] = n
        ax[y][x], ay[y][x] = v[7:9]
        first[x, y] = _coin(v[9:17])
        if law == V03:
            second[x, y] = _coin(v[17:])
    try:
        links = Links(tuple(map(tuple, ax)), tuple(map(tuple, ay)))
        state: State
        if law == V02:
            state = BackreactingBlock.start(em, first, charge, units=units, links=links)
        else:
            state = ClosedBlock.start(em, first, second, units=units, links=links)
    except _INVALID as exc:
        raise L.InvalidBlock(f"invalid coupled genesis: {exc}") from exc
    if genesis(state).state_root != trusted_root:
        raise L.InvalidBlock("untrusted coupled genesis")
    return state
