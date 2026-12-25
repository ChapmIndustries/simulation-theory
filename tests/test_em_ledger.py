"""UE. A claimed state may pass both conservation audits yet be unreachable."""

import hashlib
import struct
from dataclasses import replace
from random import Random

import pytest

from experiments import em_ledger_chain as demo
from impl import lattice_em_ref2 as ref
from simtheory import em_ledger as EL
from simtheory import em_pos as EP
from simtheory import ledger as L
from simtheory import rollback as RB
from simtheory import verify_tool as V
from simtheory.contracts import lattice_em as em


@pytest.fixture(params=[2, 0x454D0002], ids=["drift", "plasma"])
def case(request):
    s = em.EMState.vacuum(7, 5, request.param)
    for y in range(s.height):
        for x in range(s.width):
            s.pos[y][x] = s.neg[y][x] = em.MASS // 2
    s.ex[0][0], s.bz[1][1] = 4, 9  # nonzero initial G
    chain = EL.Chain.start(s)
    b = chain.advance()
    return s, chain.blocks[0], b, chain.world


def test_accepted_from_external_state(case):
    s, p, b, nxt = case
    assert type(b) is L.Block and len(b.encode()) == 148
    assert b.parent_hash == p.hash() and b.state_root == nxt.state_root()
    assert p.state_root == s.state_root() and p.ruleset == s.ruleset == b.ruleset
    assert any(any(row) for row in s.gauss_residuals())
    assert nxt.gauss_residuals() == s.gauss_residuals()
    assert EL.validate(s, p, b, nxt) == L.validate(s, p, b) == s.step()
    assert EL.replay(s, [p, b]) == nxt
    assert EL.validate(s, p, b, nxt) is not nxt
    with pytest.raises(L.InvalidBlock, match="seed"):
        L.validate(s, p, b, bytes(32))


def test_flipped_field_fails_A3_even_rehashed(case):
    s, p, b, bad = case
    bad.bz[0][0] ^= 1
    with pytest.raises(L.InvalidBlock, match="claimed state root"):
        EL.validate(s, p, b, bad)
    forged = replace(b, state_root=bad.state_root())
    EL.check_claim(s, p, forged, bad)  # A1 and A2 genuinely pass
    with pytest.raises(L.InvalidBlock, match="A3 replay"):
        EL.validate(s, p, forged, bad)
    with pytest.raises(L.InvalidBlock, match="A3 replay"):
        L.validate(s, p, forged)


def test_moved_token_fails_A2_even_rehashed(case):
    s, p, b, bad = case
    bad.neg[0][1] -= 1
    bad.neg[0][2] += 1
    assert bad.token_totals() == s.token_totals()
    with pytest.raises(L.InvalidBlock, match="A2 Gauss"):
        EL.validate(s, p, replace(b, state_root=bad.state_root()), bad)


def test_created_token_fails_A1_even_rehashed(case):
    s, p, b, bad = case
    bad.neg[0][0] += 1
    with pytest.raises(L.InvalidBlock, match="A1 token totals"):
        EL.validate(s, p, replace(b, state_root=bad.state_root()), bad)


def test_wrong_predecessor_fails_link(case):
    s, p, b, nxt = case
    with pytest.raises(L.InvalidBlock, match="parent hash"):
        EL.validate(s, p, replace(b, parent_hash=p.state_root), nxt)
    # Substitute another parent at the same height and rehash its child.
    s.bz[0][0] ^= 1
    with pytest.raises(L.InvalidBlock, match="predecessor root"):
        EL.validate(s, p, replace(b, parent_hash=EL.genesis(s).hash()), nxt)
    with pytest.raises(L.InvalidBlock, match="genesis mismatch"):
        EL.replay(s, [p, b])


def test_wrong_ruleset_fails_before_step(case):
    s, p, b, nxt = case
    for other in (1, 3, 99, 2 if b.ruleset != 2 else 0x454D0002):
        with pytest.raises(L.InvalidBlock, match="ruleset"):
            EL.validate(s, p, replace(b, ruleset=other), nxt)


def test_replayed_old_block_fails_height(case):
    s, p, b, nxt = case
    with pytest.raises(L.InvalidBlock, match="height mismatch"):
        EL.replay(s, [p, b, b])
    with pytest.raises(L.InvalidBlock, match="height mismatch"):
        L.validate(nxt, b, replace(b, parent_hash=b.hash()))


def test_ta6_same_successor_different_predecessors():
    a = em.EMState.vacuum(3, 3)
    b = a.copy()
    a.ex[0][0] = a.pos[0][0] = a.neg[0][1] = 2
    b.pos[0][:2] = b.neg[0][:2] = [1, 1]
    assert a.gauss_residuals() == b.gauss_residuals()
    assert a.token_totals() == b.token_totals() == (2, 2)
    ca, cb = EL.Chain.start(a), EL.Chain.start(b)
    ba, bb = ca.advance(), cb.advance()
    assert ca.world == cb.world and ba.state_root == bb.state_root
    assert ba.hash() != bb.hash() and a.state_root() != b.state_root()
    with pytest.raises(L.InvalidBlock, match="predecessor root"):
        L.validate(b, ca.blocks[0], ba)
    with pytest.raises(L.InvalidBlock, match="parent hash"):
        L.validate(a, ca.blocks[0], bb)
    stale = replace(a, tick=1)
    with pytest.raises(L.InvalidBlock, match="A3"):
        EL.validate(a, ca.blocks[0], replace(ba, state_root=stale.state_root()), stale)


def test_plasma_pinned_ions_and_momentum_are_both_committed():
    s = em.EMState.vacuum(4, 4, em.RULESET_PLASMA)
    s.pos[0][:2] = s.neg[0][:2] = [5, 5]
    chain = EL.Chain.start(s)
    b = chain.advance()
    p = chain.blocks[0]
    bad = chain.world.copy()
    bad.px[0][0] += 1
    with pytest.raises(L.InvalidBlock, match="A3"):
        EL.validate(s, p, replace(b, state_root=bad.state_root()), bad)
    bad.py[0][0] += 1
    with pytest.raises(L.InvalidBlock, match="inactive"):
        EL.validate(s, p, b, bad)
    bad = chain.world.copy()
    for grid in (bad.pos, bad.neg):
        grid[0][:2] = [6, 4]
    assert bad.gauss_residuals() == s.gauss_residuals()
    with pytest.raises(L.InvalidBlock, match="A1 fixed ions"):
        EL.validate(s, p, replace(b, state_root=bad.state_root()), bad)


def test_every_header_field_is_checked(case):
    s, p, b, _ = case
    for changes in (dict(height=True), dict(ruleset=float(b.ruleset)), dict(state_root=bytearray(b.state_root)),
                    dict(parent_hash=bytes(31)), dict(mass=False), dict(momentum=(0.0, 0)),
                    dict(obstacle_impulse=[0, 0]), dict(producer=bytes(33))):
        with pytest.raises(L.InvalidBlock):
            L.validate(s, p, replace(b, **changes))
    for changes in (dict(mass=1), dict(momentum=(1, 0)), dict(obstacle_impulse=(0, -1)),
                    dict(producer=b"x" * 32)):
        with pytest.raises(L.InvalidBlock, match="reserved"):
            L.validate(s, p, replace(b, **changes))
    with pytest.raises(L.InvalidBlock, match="genesis commitment"):
        EL.validate_checkpoint(s, replace(p, parent_hash=bytes(32)))
    with pytest.raises(L.InvalidBlock, match="predecessor height"):
        EL.validate_checkpoint(s, replace(p, height=1))
    with pytest.raises(L.InvalidBlock, match="predecessor ruleset"):
        EL.validate_checkpoint(s, replace(p, ruleset=2 if s.ruleset != 2 else em.RULESET_PLASMA))
    with pytest.raises(L.InvalidBlock, match="expected ledger.Block"):
        L.validate(s, p, b.encode())
    with pytest.raises(L.InvalidBlock, match="missing genesis"):
        EL.replay(s, [])


def test_both_snapshot_boundaries_reject_bad_encodings(case):
    s, p, b, nxt = case
    for original in (s, nxt):
        for value in (0.0, False, 1 << 63, -1):
            bad = original.copy()
            bad.neg[0][0] = value
            with pytest.raises(L.InvalidBlock):
                EL.validate(bad if original is s else s, p, b, bad if original is nxt else nxt)
        bad = original.copy()
        bad.ey[0].append(bad.ey[1].pop())
        with pytest.raises(L.InvalidBlock, match="shape"):
            EL.validate(bad if original is s else s, p, b, bad if original is nxt else nxt)
    with pytest.raises(L.InvalidBlock, match="list"):
        EL.validate(s, p, b, replace(nxt, ey=None))
    with pytest.raises(L.InvalidBlock, match="successor tick"):
        EL.validate(s, p, b, replace(nxt, tick=0))
    with pytest.raises(L.InvalidBlock, match="dimensions"):
        EL.validate(s, p, b, replace(em.EMState.vacuum(5, 7, s.ruleset), tick=1))


@pytest.mark.parametrize("fault,reason", [("create", "A1"), ("move", "A2")])
def test_replay_audits_local_engine_even_without_supplied_child(case, monkeypatch, fault, reason):
    s, p, b, bad = case
    bad.neg[1][1] += 1
    if fault == "move":
        bad.neg[1][2] -= 1
    forged = replace(b, state_root=bad.state_root())
    monkeypatch.setattr(em.EMState, "step", lambda self: bad)
    with pytest.raises(L.InvalidBlock, match=reason):
        L.validate(s, p, forged)
    chain = EL.Chain.start(s)
    with pytest.raises(L.InvalidBlock, match=reason):
        chain.advance()
    assert chain.world == s and chain.blocks == [p]


def test_large_totals_and_atomic_failure():
    s = em.EMState.vacuum(3, 3)
    s.pos[0] = [L.I64_MAX] * 3
    chain = EL.Chain.start(s)
    assert chain.world.token_totals()[0] > L.U64_MAX
    chain.advance()
    assert EL.replay(s, chain.blocks) == chain.world
    s.ex[0][0] = 1
    assert chain.world.ex[0][0] == 0
    chain.world.ex[0][0] = 2
    with pytest.raises(L.InvalidBlock, match="predecessor root"):
        chain.advance()
    assert len(chain.blocks) == 2
    s = em.EMState.vacuum(3, 3)
    s.bz[0][0] = 1
    for row in s.ex:
        row[:] = [L.I64_MAX] * 3
    chain = EL.Chain.start(s)
    with pytest.raises(L.InvalidBlock, match="transition"):
        chain.advance()
    assert chain.blocks == [EL.genesis(s)] and chain.world == s


@pytest.mark.parametrize("law,limit", [(2, L.I64_MAX), (em.RULESET_PLASMA, L.U64_MAX)])
def test_tick_limits(law, limit):
    s = em.EMState.vacuum(3, 3, law)
    old = EL.genesis(s)
    s.tick = limit - 1
    chain = EL.Chain(s, [replace(old, height=s.tick, state_root=s.state_root())])
    assert chain.advance().height == limit
    with pytest.raises(L.InvalidBlock):
        chain.advance()
    assert len(chain.blocks) == 2 and chain.world.tick == limit


def test_text_verifier_and_external_anchor(case, tmp_path, monkeypatch):
    s, p, b, nxt = case
    with pytest.raises(L.InvalidBlock, match="genesis tick zero"):
        EL.genesis(nxt)
    path = tmp_path / "start.bin"
    path.write_bytes(EL.genesis_bytes(s))
    args = ["--verify", "--em", str(path), p.state_root.hex()]
    lines = [V.format_block(h).encode() for h in (p, b)]
    payload = b"\n".join(lines)
    assert V.verdict(args, payload) == (0, "ok 1")
    assert V.verdict(args, lines[0] + b"\n") == (0, "ok 0")
    assert V.verdict(args, b"") == (4, "reject 0")
    assert V.verdict(args, payload + b"\n" + lines[1]) == (4, "reject 2")
    nxt.bz[0][0] ^= 1
    for forged in (replace(b, state_root=nxt.state_root()), replace(b, ruleset=3),
                   replace(b, parent_hash=L.ZERO32), replace(b, mass=1)):
        assert V.verdict(args, lines[0] + b"\n" + V.format_block(forged).encode()) == (4, "reject 1")
    for suffix in (b" ", b"\r\n", b"\n\n", b"\xff", b" producer=" + b"11" * 32):
        assert V.verdict(args, payload + suffix) == (4, "reject 2" if suffix == b"\n\n" else "reject 1")
    for unusable in (args[:-1], [*args[:-1], "a"], [*args[:-1], "00" * 32]):
        with pytest.raises(V.Unusable):
            V.verdict(unusable, payload)
    raw = path.read_bytes()
    assert EL.read_genesis(raw, p.state_root) == s
    for broken in (raw[:30], raw + b"x", raw[:-1], bytes(8) + raw[8:], raw[:8] + b"\xff" * 8 + raw[16:]):
        with pytest.raises(L.InvalidBlock):
            EL.read_genesis(broken, L.H(b"st-em-root", broken))
    # A fault in the scalar codec must fail even when the input bytes are authentic.
    monkeypatch.setattr(em.EMState, "state_root", lambda self: bytes(32))
    with pytest.raises(L.InvalidBlock, match="decoded EM genesis root"):
        EL.read_genesis(raw, p.state_root)


def test_repair_uses_two_hops_and_reproduces_full_history(case):
    s, p, _, _ = case
    # Correct one corner. Its 13 distinct dependents wrap along both axes.
    honest = [s]
    damaged = [s.copy()]
    damaged[0].bz[0][0] ^= 16
    for _ in range(4):
        honest.append(honest[-1].step())
        damaged.append(damaged[-1].step())
    repaired, report = RB.repair_em(damaged, 0, s, p)
    assert repaired == honest and damaged[0] != s and damaged[-1] != honest[-1]
    assert 0 < report.cells_recomputed < report.box_replay_cells == 4 * 7 * 5
    assert report.changed_per_tick[0] == 1
    assert RB.repair_em(damaged[:2], 0, s, p)[1].cells_recomputed == 13
    assert RB.repair_em(honest, 0, s, p)[1].cells_recomputed == 0
    with pytest.raises(L.InvalidBlock, match="predecessor root"):
        RB.repair_em(damaged, 0, damaged[0], p)
    with pytest.raises(L.InvalidBlock, match="nonconsecutive"):
        RB.repair_em(damaged[::2], 0, s, p)
    with pytest.raises(ValueError):
        RB.repair_em(damaged, -1, s, p)


def test_spot_challenge_parameters(case):
    for tile, beacon in ((0, bytes(32)), (True, bytes(32)), (1, bytes(31)), (1, bytearray(32))):
        with pytest.raises(ValueError):
            EP.spot_check(*case, tile, beacon)


@pytest.mark.parametrize("law", [em.RULESET_LATTICE_EM_V0, em.RULESET_PLASMA])
@pytest.mark.parametrize("w,h", [(3, 3), (3, 5), (7, 4), (8, 9)])
def test_spot_cells_match_full_box(law, w, h):
    rng = Random(20261225)
    s = em.EMState.vacuum(w, h, law)
    for j in range(h):
        for i in range(w):
            s.ex[j][i], s.ey[j][i], s.bz[j][i] = (rng.randint(-20, 20) for _ in range(3))
            s.pos[j][i] = rng.choice([0, em.MASS // 2, em.MASS]) if s.px else rng.randrange(4)
            s.neg[j][i] = rng.randrange(4)  # force competing requests and donor limits
    if s.px:
        for j in range(h):
            for i in range(w):
                nx, ny = s.link_densities(i, j)
                s.px[j][i] = rng.randint(-20, 20) if nx else 0
                s.py[j][i] = rng.randint(-20, 20) if ny else 0
    for _ in range(3):
        nxt = s.step()
        for j in range(h):
            for i in range(w):
                assert EP.recompute_cell(s, (i, j)) == tuple(g[j][i] for g in nxt.grids())
        s = nxt


@pytest.mark.parametrize("law", [em.RULESET_LATTICE_EM_V0, em.RULESET_PLASMA])
def test_spot_reads_only_wrapped_diamond(law):
    s = em.EMState.vacuum(9, 7, law)
    s.ey[-1][1] = 4  # B' below the origin changes ex'(0,0) by +1
    assert EP.recompute_cell(s, (0, 0))[0] == s.step().ex[0][0] == 1
    # Guard the old values with sparse lookups. Reading any other cell fails.
    for g in s.grids():
        for y, row in enumerate(g):
            sparse = {x: v for x, v in enumerate(row) if min(x, 9 - x) + min(y, 7 - y) <= 2}
            g[y] = sparse  # intentionally replace a row with a read guard
    assert EP.recompute_cell(s, (0, 0))[0] == 1


def test_spot_needs_second_axial_neighbour():
    # A donor at x=-1 would move right, unless a stronger westward link wins.
    s = em.EMState.vacuum(7, 5)
    s.pos[0][-1], s.ex[0][-1] = 1, 2
    assert EP.recompute_cell(s, (0, 0))[3] == s.step().pos[0][0] == 1
    s.ex[0][-2] = -3
    assert EP.recompute_cell(s, (0, 0))[3] == s.step().pos[0][0] == 0

    # The electron donor at x=1 grants west unless x=2 can take its only token first.
    s = em.EMState.vacuum(7, 5, em.RULESET_PLASMA)
    s.pos[0][0] = s.pos[0][1] = em.MASS
    s.neg[0][1], s.px[0][0], s.ex[0][1] = 1, -1, -1
    assert EP.recompute_cell(s, (0, 0))[4] == s.step().neg[0][0] == 1
    s.pos[0][2] = em.MASS
    assert EP.recompute_cell(s, (0, 0))[4] == s.step().neg[0][0] == 0


def test_spot_checks_only_output_range():
    s = em.EMState.vacuum(7, 7)
    for row in s.ex:
        row[:] = [L.I64_MAX] * 7
    assert EP.recompute_cell(s, (0, 0))[0] == s.step().ex[0][0] == L.I64_MAX
    s.bz[0][0] = 1
    with pytest.raises(L.InvalidBlock, match="overflow"):
        EP.recompute_cell(s, (0, 0))


@pytest.mark.parametrize("law", [em.RULESET_LATTICE_EM_V0, em.RULESET_PLASMA])
def test_spot_committed_error_and_blind_spot(law, monkeypatch):
    s = em.EMState.vacuum(5, 4, law)
    s.bz[0][0] = 7
    chain = EL.Chain.start(s)
    b = chain.advance()
    p, good = chain.blocks[0], chain.world
    bad = good.copy()
    bad.bz[3][4] ^= 1  # last cell of the clipped fourth tile
    forged = replace(b, state_root=bad.state_root())
    monkeypatch.setattr(em.EMState, "step", lambda self: pytest.fail("whole-box step"))
    with pytest.raises(L.InvalidBlock, match="root"):
        EP.spot_check(s, p, b, bad, 3, bytes(32))
    honest, missed = set(), set()
    caught = 0
    for i in range(32):
        beacon = L.H(b"test-beacon", L.u64(i))
        honest.add(EP.spot_check(s, p, b, good, 3, beacon))
        try:
            missed.add(EP.spot_check(s, p, forged, bad, 3, beacon))
        except L.InvalidBlock as err:
            assert "EM spot mismatch in region 3 at (4, 3)" in str(err)
            caught += 1
    assert honest == {0, 1, 2, 3} and missed == {0, 1, 2} and caught > 0


# Independent reproduction of the registered demo, including all 148 header bytes.
# The two transcript SHA-256s below are regression fixtures measured after registration.
def _digest(domain, raw):
    return hashlib.blake2b(raw, person=domain, digest_size=32).digest()


def _planes(law):
    zero = (0,) * 120
    bz = tuple(128 if k == 66 else 0 for k in range(120))
    stock = (8 if law == 2 else 1 << 30,) * 120
    start = ((4,) * 120, zero, bz, stock, stock)
    if law == 2:
        state = ref.State(12, 10, *start)
        while True:
            yield state.ex, state.ey, state.bz, state.pos, state.neg
            state = ref.step(state)
    else:
        np = pytest.importorskip("numpy")
        arrays = tuple(np.asarray(g, dtype=np.int64).reshape(10, 12) for g in (*start, zero, zero))
        while True:
            yield tuple(a.ravel().tolist() for a in arrays)
            arrays = em.step_arrays(arrays)


@pytest.mark.parametrize("law,name,transcript", [
    (2, "drift", "14a22f63b929db69ae5130a16c0b76906e1fd2d55f4100280fae43fc2e00aafc"),
    (0x454D0002, "plasma", "cefa8f7656ae5a2f79889e56891a74d0a33111df2436fb4116e057411a007a7d"),
], ids=["drift", "plasma"])
def test_1000_blocks_independent(law, name, transcript, tmp_path):
    demo.run(law, 1000, tmp_path)
    chain = (tmp_path / f"{name}.chain").read_bytes()
    lines = chain.splitlines(keepends=True)
    assert len(lines) == 1001
    state_seq = _planes(law)
    for n, actual in enumerate(lines):
        grids = next(state_seq)
        ex, ey, _, pos, neg = grids[:5]
        assert sum(pos) == sum(neg) == 120 * (8 if law == 2 else 1 << 30)
        if law != 2:
            assert all(x == 1 << 30 for x in pos)
        assert all(ex[k] - ex[k - 1 if k % 12 else k + 11] + ey[k] - ey[k - 12] == pos[k] - neg[k]
                   for k in range(120))
        raw = struct.pack("<4Q", law, 12, 10, n) + b"".join(struct.pack("<120q", *g) for g in grids)
        root = _digest(b"st-em-root", raw)
        if n == 0:
            assert raw == (tmp_path / f"{name}.bin").read_bytes()
            link = _digest(b"st-em-genesis", root)
        header = struct.pack("<32sQI32sQ4q32s", link, n, law, root, 0, 0, 0, 0, 0, bytes(32))
        assert len(header) == 148
        link = _digest(b"st-block", header)
        assert actual == f"{n} {link.hex()} {root.hex()} 0 0 0 0 0\n".encode("ascii")
    assert hashlib.sha256(chain).hexdigest() == transcript
    print(f"{name} matched all {len(lines)} lines, genesis bytes and A1/A2, SHA-256 {transcript}")


def test_substituted_instance_method_is_not_checkpoint_data(case):
    s, p, b, nxt = case
    s.bz[1][1] ^= 8
    s.state_root = lambda: p.state_root
    s.step = lambda: nxt
    with pytest.raises(L.InvalidBlock, match="plain EMState"):
        L.validate(s, p, b)


def test_repair_propagates_second_neighbour_from_late_tick(monkeypatch):
    initial = em.EMState.vacuum(7, 5)
    initial.pos[0][0] = 1
    for row in initial.ex:
        row[:] = [2] * 7
    chain = EL.Chain.start(initial)
    checkpoint = chain.advance()
    good = chain.world
    bad = good.copy()
    bad.ex[0][0] = -3
    history = [initial, bad, bad.step()]
    expected = good.step()
    assert history[-1].pos[0][2] == 0 and expected.pos[0][2] == 1
    monkeypatch.setattr(em.EMState, "step", lambda self: pytest.fail("whole-box step"))
    result, _ = RB.repair_em(history, 1, good, checkpoint)
    assert result == [initial, good, expected]
