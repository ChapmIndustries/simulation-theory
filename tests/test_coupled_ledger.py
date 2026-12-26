"""YC-1. Rehashed false successors, header validity, replay, sampling and CLI."""

from dataclasses import replace
from struct import pack
from typing import Any

import pytest

from experiments import coupled_ledger_chain as demo
from experiments import predict_coupled_ledger as predict
from simtheory import coupled_ledger as CL
from simtheory import coupled_pos as CP
from simtheory import ledger as L
from simtheory import verify_tool as V
from simtheory.contracts.backreaction import BackreactingBlock
from simtheory.contracts.closed_system import ClosedBlock
from simtheory.contracts.lattice_em import MASS, RULESET_PLASMA, EMState
from simtheory.contracts.quantum_walk import ZERO
from simtheory.contracts.quantum_walk_gauge import Layer

EAST = ((1, 0), ZERO, ZERO, ZERO)
WEST = (ZERO, ZERO, (1, 0), ZERO)
STREAM = Layer()


def small(closed):
    em = EMState.vacuum(4, 3, RULESET_PLASMA)
    em.pos = [[MASS] * 4 for _ in range(3)]
    em.neg = [[MASS] * 4 for _ in range(3)]
    cells = {(0, 0): EAST}
    if closed:
        return ClosedBlock.start(em, cells, {(0, 0): WEST}, units=16)
    return BackreactingBlock.start(em, cells, -1, units=-16)


@pytest.fixture(params=[False, True], ids=["v02", "v03"])
def case(request):
    src = small(request.param)
    chain = CL.Chain.start(src)
    block = chain.advance()
    return src, chain.blocks[0], block, chain.world


def test_dispatch_and_independent_wire(case):
    src, parent, block, after = case
    closed = isinstance(src, ClosedBlock)
    direct = src.step(STREAM, STREAM) if closed else src.step(STREAM)
    law = 0x43420003 if closed else 0x43420002
    pre = L.H(b"st-cb-genesis", pack("<I", law) + src.state_root())
    assert parent.encode() == pre + pack("<QI", 0, law) + src.state_root() + bytes(72)
    assert block.encode() == parent.hash() + pack("<QI", 1, law) + direct.state_root() + bytes(72)
    assert len(block.encode()) == 148
    assert L.validate(src, parent, block) == direct == after
    assert CL.replay(src, [parent, block]) == direct
    assert CL.replay(src, [parent]) == src
    chain = CL.Chain.start(src)
    chain.accept(block, after)
    assert chain.world == after and chain.world is not after
    assert chain.blocks == [parent, block]
    for blocks in ([], [block], [parent, parent], [parent, block, block]):
        with pytest.raises(L.InvalidBlock):
            CL.replay(src, blocks)
    with pytest.raises(L.InvalidBlock):
        L.validate(src, parent, block, L.ZERO32)
    with pytest.raises(L.InvalidBlock):
        CL.genesis_bytes(after)
    with pytest.raises(L.InvalidBlock):
        CL.genesis(after)


def refused(chain, header, claim=None):
    """All rejection paths leave the authenticated objects and header list intact."""
    state = chain.world
    digest = state.state_root()
    headers = [b.encode() for b in chain.blocks]
    with pytest.raises(L.InvalidBlock):
        chain.accept(header, claim)
    assert state is chain.world and chain.world.state_root() == digest
    assert [b.encode() for b in chain.blocks] == headers


@pytest.mark.parametrize(
    "change",
    [
        dict(parent_hash=L.ZERO32),
        dict(height=2),
        dict(height=True),
        dict(ruleset=RULESET_PLASMA),
        dict(state_root=L.ZERO32),
        dict(mass=1),
        dict(momentum=(0, 1)),
        dict(obstacle_impulse=(-1, 0)),
        dict(producer=b"p" * 32),
        dict(momentum=(False, 0)),
        dict(mass=0.0),
        dict(producer=bytearray(32)),
    ],
)
def test_header_matrix(case, change):
    src, parent, block, after = case
    bad = replace(block, **change)
    if "ruleset" in change:
        bad = replace(block, ruleset=CL.V03 if block.ruleset == CL.V02 else CL.V02)
    refused(CL.Chain.start(src), bad, after)
    with pytest.raises(L.InvalidBlock):
        L.validate(src, parent, bad)


def test_parent_authentication(case):
    src, parent, block, _ = case
    wrong = replace(parent, parent_hash=L.ZERO32)
    with pytest.raises(L.InvalidBlock):
        CL.validate(src, wrong, replace(block, parent_hash=wrong.hash()))
    for changes in (dict(state_root=L.ZERO32), dict(height=1), dict(ruleset=3), dict(mass=False)):
        with pytest.raises(L.InvalidBlock):
            CL.validate_checkpoint(src, replace(parent, **changes))
    object.__setattr__(block, "encode", block.encode)
    refused(CL.Chain.start(src), block)


@pytest.mark.parametrize("plane", ["ex", "ey", "bz", "pos", "neg", "px", "py"])
def test_every_plane(case, plane):
    src, _, block, after = case
    cores = (after._positive, after._negative) if isinstance(after, ClosedBlock) else (after._core,)
    for core in cores:
        getattr(core._em, plane)[1][2] += -4 if plane == "pos" else 4
    fake = replace(block, state_root=after.state_root())
    assert fake.state_root != block.state_root
    chain = CL.Chain.start(src)
    refused(chain, block, after)
    refused(chain, fake)
    refused(chain, fake, after)


@pytest.mark.parametrize("field", ["w_plus", "w_minus", "plasma", "support_x", "support_y"])
def test_each_account(field):
    chain = CL.Chain.start(small(True))
    assert isinstance(chain.world, ClosedBlock)
    claim = chain.world.step(STREAM, STREAM)
    header = replace(chain.blocks[0], parent_hash=chain.blocks[0].hash(), height=1, state_root=claim.state_root())
    a = claim.accounts
    object.__setattr__(claim, "accounts", replace(a, **{field: getattr(a, field) + 1}))
    forged = replace(header, state_root=claim.state_root())
    assert forged != header
    refused(chain, header, claim)
    refused(chain, forged, claim)


def test_work_transfer_passes_totals_but_fails_replay():
    src = small(True)
    s = src.step(STREAM, STREAM)
    a = s.accounts
    shifted = replace(a, w_plus=a.w_plus - 1, w_minus=a.w_minus + 1)
    fake = ClosedBlock(s.em, s.plus, s.minus, s.units, shifted, s.origin)
    assert fake.totals() == s.totals() and fake.gauss_residuals() == s.gauss_residuals()
    chain = CL.Chain.start(src)
    honest = CL.Chain.start(src).advance()
    assert CL.validated_root(fake) != honest.state_root
    refused(chain, honest, fake)
    refused(chain, replace(honest, state_root=fake.state_root()), fake)
    object.__setattr__(fake, "origin", (s.origin[0] + 1, *s.origin[1:]))
    refused(chain, honest, fake)


@pytest.mark.parametrize("fault", ["amplitude", "ax", "ay", "units", "charge", "clock", "mixes"])
def test_walk_and_links(case, fault):
    src, _, block, s = case
    closed = isinstance(s, ClosedBlock)
    core = s._negative if closed else s._core
    w = core.walk
    if fault == "amplitude":
        # Phase only. Leave every weight, Gauss residual and work term unchanged.
        cells = {p: tuple((-r, -i) for r, i in c) for p, c in w.cells.items()}
        object.__setattr__(core, "walk", replace(w, cells=cells))
        assert CL.validated_root(s) != block.state_root
    elif fault in ("ax", "ay"):
        g = getattr(w.links, fault)
        # A flat holonomy change has zero curl. Change both signs' links.
        a = tuple(tuple((k + 1) % 4 for k in row) for row in g)
        links = replace(w.links, **{fault: a})
        for c in (s._positive, s._negative) if closed else (s._core,):
            object.__setattr__(c, "walk", replace(c.walk, links=links))
        assert CL.validated_root(s) != block.state_root
    elif fault == "units":
        object.__setattr__(s, "units", s.units * 2)
    else:
        attr = "t" if fault == "clock" else fault
        object.__setattr__(w, attr, getattr(w, attr) + 1)
    forged = replace(block, state_root=s.state_root())
    assert forged.state_root != block.state_root
    chain = CL.Chain.start(src)
    refused(chain, block, s)
    refused(chain, forged, s)


def test_background_and_parent_rebinding():
    s = small(False)
    chain = CL.Chain.start(s)
    b = chain.advance()
    parent = chain.world
    object.__setattr__(parent, "background", tuple(tuple(0 for _ in range(4)) for _ in range(3)))
    assert parent.state_root() != b.state_root
    with pytest.raises(L.InvalidBlock):
        chain.advance()
    assert len(chain.blocks) == 2
    # A different well-formed checkpoint cannot be paired with b.
    other = small(False).step(Layer(True))
    with pytest.raises(L.InvalidBlock):
        CL.validate_checkpoint(other, b)


def test_codec(case):
    src, parent, block, after = case
    raw = CL.genesis_bytes(src)
    root = parent.state_root
    closed = isinstance(src, ClosedBlock)
    assert len(raw) == 36 + 12 * (186 if closed else 122)
    assert CL.read_genesis(raw, root) == src
    assert CL.genesis_bytes(CL.read_genesis(raw, root)) == raw
    assert CL.read_genesis(raw, root).state_root() == root
    data: Any  # Intentionally include non-bytes.
    anchor: Any
    for data in (
        b"",
        raw[:-1],
        raw + b"\0",
        bytes(4) + raw[4:],
        raw[:20] + b"\xff" * 16 + raw[36:],
        raw[:92] + b"\x04" + raw[93:],
        raw[:-1] + b"\x01",
        bytearray(raw),
    ):
        with pytest.raises(L.InvalidBlock):
            CL.read_genesis(data, root)
    for anchor in (L.ZERO32, block.state_root, root[:-1], bytearray(root)):
        with pytest.raises(L.InvalidBlock):
            CL.read_genesis(raw, anchor)
    if closed:
        with pytest.raises(L.InvalidBlock):
            CL.read_genesis(raw[:12] + pack("<q", -1) + raw[20:], root)


def test_verifier(case, tmp_path):
    src, parent, block, _ = case
    path = tmp_path / "start.bin"
    raw = CL.genesis_bytes(src)
    path.write_bytes(raw)
    args = ["--verify", "--coupled", str(path), parent.state_root.hex()]
    first, last = (V.format_block(b).encode() for b in (parent, block))
    prefix = first + b"\n"
    assert V.verdict(args, prefix) == (0, "ok 0")
    assert V.verdict(args, prefix + last) == (0, "ok 1")
    assert V.verdict(args, prefix + last + b"\n") == (0, "ok 1")
    assert V.verdict(args, b"") == (4, "reject 0")
    assert V.verdict(args, last) == (4, "reject 0")
    edits = [
        last + b" ",
        last + b"\r",
        last.upper(),
        b"0" + last,
        last + b"\xff",
        first,
        V.format_block(replace(block, state_root=L.ZERO32)).encode(),
        last + b" producer=" + b"ab" * 32,
    ]
    fields = last.split()
    for i in range(8):
        f = fields.copy()
        f[i] = b"0" * 64 if i in (1, 2) else b"9"
        edits.append(b" ".join(f))
    for forged in edits:
        assert V.verdict(args, prefix + forged + b"\n") == (4, "reject 1")
    assert V.verdict(args, prefix + last + b"\n\n") == (4, "reject 2")
    for cmd in (
        args[:-1],
        args + ["extra"],
        args[:-1] + ["0" * 64],
        args[:-1] + ["A" * 64],
        args[:2] + ["missing", args[-1]],
    ):
        with pytest.raises(V.Unusable):
            V.verdict(cmd, prefix + last)
    path.write_bytes(raw + b"\0")
    with pytest.raises(V.Unusable):
        V.verdict(args, prefix)


def test_post_commit_sampling(monkeypatch):
    src = demo.random_state()
    chain = CL.Chain.start(src)
    snapshots: list[CL.State] = [src]
    for _ in range(7):
        chain.advance()
        snapshots.append(chain.world)
    headers = chain.blocks
    tip = headers[-1]
    beacons = {CP.pick_height(tip, L.u64(i) + bytes(24)): L.u64(i) + bytes(24) for i in range(128)}
    assert set(beacons) == set(range(1, 8))
    with pytest.raises(L.InvalidBlock):
        CP.pick_height(headers[0], L.ZERO32)
    bad: Any
    for bad in (bytes(31), bytearray(32)):
        with pytest.raises(ValueError):
            CP.pick_height(tip, bad)
    calls = []
    step = ClosedBlock.step

    def count(s, *args):
        calls.append(s.plus.t)
        return step(s, *args)

    monkeypatch.setattr(ClosedBlock, "step", count)
    for h, beacon in beacons.items():
        calls.clear()
        # No state history and no headers before the chosen parent.
        only_suffix = [replace(tip, ruleset=0)] * (h - 1) + headers[h - 1 :]
        assert CP.spot_check(snapshots[h - 1], only_suffix, tip, beacon) == snapshots[h]
        assert calls == [h - 1]
        with pytest.raises(L.InvalidBlock):
            CP.recheck(snapshots[h - 1], headers[h - 1], replace(headers[h], state_root=L.ZERO32))
        with pytest.raises(L.InvalidBlock):
            CP.spot_check(snapshots[h], headers, tip, beacon)
    with pytest.raises(L.InvalidBlock):
        CP.spot_check(snapshots[2], headers[:-1], tip, beacons[3])
    for i in range(2, 8):
        forged = headers.copy()
        forged[i] = replace(headers[i], state_root=L.ZERO32)
        with pytest.raises(L.InvalidBlock):
            CP.spot_check(snapshots[2], forged, tip, beacons[3])


def test_registration_and_endpoints(monkeypatch):
    values: list[CL.State] = [
        predict.packet(1000, 0),
        predict.packet(6, 1024),
        predict.packet(1000, 1024, True),
        predict.closed(),
    ]
    for state, (_, ticks, root) in zip(values, demo.targets(), strict=True):
        assert state.em.tick == ticks and state.state_root().hex() == root
    monkeypatch.setattr(demo, "DIGEST", "0" * 64)
    with pytest.raises(RuntimeError, match="digest"):
        demo.targets()


def test_feedback_packet_exact_limit():
    src = demo.initial("charged")
    chain = CL.Chain.start(src)
    for n in range(1, 7):
        block = chain.advance()
        assert chain.world == predict.packet(n, 1024)
        assert block.state_root == chain.world.state_root()
    assert chain.world.em.ex[11][4] == -1
    demo.terminal_test(chain)
    refused(chain, replace(block, height=7, parent_hash=block.hash()))
    assert CL.replay(src, chain.blocks) == chain.world


def test_coupled_hook_rejects_em_headers():
    from simtheory import em_ledger

    em = small(False).em
    chain = em_ledger.Chain.start(em)
    child = chain.advance()
    assert L.validate(em, chain.blocks[0], child) == chain.world
    with pytest.raises(L.InvalidBlock):
        CP.recheck(em, chain.blocks[0], child)


def test_chain_does_not_retain_the_senders_header(case):
    src, _, block, claim = case
    chain = CL.Chain.start(src)
    chain.accept(block, claim)
    object.__setattr__(block, "state_root", L.ZERO32)
    assert chain.blocks[-1].state_root == chain.world.state_root()
