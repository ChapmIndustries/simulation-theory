"""Native-free tests of the 3D EM checkpoint, block and text-verifier boundaries."""

import hashlib
import struct
from dataclasses import replace
from pathlib import Path

import pytest

from simtheory import em_ledger as EL
from simtheory import ledger as L
from simtheory import rollback, verify_tool
from simtheory.contracts.lattice_em import EMState
from simtheory.contracts.lattice_em_3d import LAWS_3D, RULESET_EDGE_CURL_3D, RULESET_LATTICE_EM_3D, EMState3D


def _box() -> EMState3D:
    s = EMState3D.vacuum(5, 4, 3)
    s.ex[2][1][0], s.ey[0][2][3], s.ez[1][3][4] = -6, 8, 9
    s.bx[1][0][0], s.by[2][3][1], s.bz[0][0][1] = -1, 5, 11
    s.pos[1][3][4], s.neg[0][1][2] = 7, 3
    return s


def _commit(raw: bytes) -> bytes:
    return hashlib.blake2b(raw, digest_size=32, person=b"st-em3d-root").digest()


@pytest.mark.parametrize("law", LAWS_3D)
def test_three_dimensional_preimage_and_replay(tmp_path: Path, law: int) -> None:
    s = replace(_box(), ruleset=law)
    fields = s.ex, s.ey, s.ez, s.bx, s.by, s.bz, s.pos, s.neg
    raw = struct.pack("<5Q", law, 5, 4, 3, 0) + b"".join(
        struct.pack("<q", field[z][y][x])
        for field in fields for z in range(3) for y in range(4) for x in range(5)
    )
    assert EL.genesis_bytes(s) == raw
    anchor = _commit(raw)
    assert EL.read_genesis(raw, anchor) == s
    chain = EL.Chain.start(s)
    assert chain.blocks[0].state_root == anchor
    assert chain.blocks[0].parent_hash == L.H(b"st-em-genesis", anchor)
    assert chain.world is not s
    for n in range(1, 5):
        old, parent = chain.world, chain.blocks[-1]
        b = chain.advance()
        assert b.height == n and b.ruleset == law and len(b.encode()) == 148
        assert b.parent_hash == parent.hash() and b.state_root == chain.world.state_root()
        assert chain.world == L.validate(old, parent, b) == EL.validate(old, parent, b, chain.world)
        assert chain.world.gauss_residuals() == s.gauss_residuals()
        assert chain.world.token_totals() == (7, 3)
    assert EL.replay(s, chain.blocks) == chain.world
    assert EL.genesis_bytes(s) == raw

    path = tmp_path / "start.bin"
    path.write_bytes(raw)
    args = ["--verify", "--em", str(path), anchor.hex()]
    lines = [verify_tool.format_block(b).encode() for b in chain.blocks]
    assert verify_tool.verdict(args, b"\n".join(lines)) == (0, "ok 4")
    forged = chain.world.copy()
    forged.bx[2][2][2] ^= 1
    lines[-1] = verify_tool.format_block(replace(chain.blocks[-1], state_root=forged.state_root())).encode()
    assert verify_tool.verdict(args, b"\n".join(lines)) == (4, "reject 4")
    path.write_bytes(raw[:-1] + bytes([raw[-1] ^ 1]))
    with pytest.raises(verify_tool.Unusable, match="untrusted"):
        verify_tool.verdict(args, lines[0])


@pytest.mark.parametrize("law", LAWS_3D)
def test_bad_genesis_even_with_matching_hash(law: int) -> None:
    s = EMState3D.vacuum(3, 3, 1, law)
    raw = EL.genesis_bytes(s)
    assert EL.read_genesis(raw, _commit(raw)) == s
    for bad in (raw[:39], raw[:-8], raw + bytes(8), raw[:24] + bytes(8) + raw[32:],
                raw[:24] + b"\xff" * 8 + raw[32:], raw[:32] + L.u64(1) + raw[40:], raw[:-8] + L.i64(-1)):
        with pytest.raises(L.InvalidBlock):
            EL.read_genesis(bad, _commit(bad))
    with pytest.raises(L.InvalidBlock, match="untrusted"):
        EL.read_genesis(raw, L.H(b"st-em-root", raw))


def test_snapshot_header_and_local_audits() -> None:
    s = _box()
    chain = EL.Chain.start(s)
    parent = chain.blocks[0]
    b = chain.advance()
    with pytest.raises(L.InvalidBlock, match="seed"):
        L.validate(s, parent, b, L.ZERO32)  # type: ignore[call-overload]
    with pytest.raises(L.InvalidBlock, match="reserved"):
        L.validate(s, parent, replace(b, mass=1))
    with pytest.raises(L.InvalidBlock, match="parent hash"):
        L.validate(s, parent, replace(b, parent_hash=parent.state_root))
    altered = s.copy()
    altered.bz[2][3][4] ^= 1
    with pytest.raises(L.InvalidBlock, match="predecessor root"):
        EL.validate_checkpoint(altered, parent)
    with pytest.raises(L.InvalidBlock, match="ruleset"):
        L.validate(s, parent, replace(b, ruleset=2))
    with pytest.raises(L.InvalidBlock, match="ruleset"):
        L.validate(EMState.vacuum(5, 4), parent, b)
    with pytest.raises(L.InvalidBlock, match="depth"):
        EL.audit_transition(s, replace(EMState3D.vacuum(5, 4, 2), tick=1))
    with pytest.raises(L.InvalidBlock, match="2D"):
        rollback.repair_em([s], 0, s, parent)  # type: ignore[arg-type,list-item]
    for original in (s, chain.world):
        bad = original.copy()
        vars(bad)["step"] = lambda: chain.world
        with pytest.raises(L.InvalidBlock, match="plain"):
            EL.validated_root(bad)
        bad = original.copy()
        bad.ez[2][3][4] = False
        with pytest.raises(L.InvalidBlock):
            EL.validated_root(bad)
    bad = chain.world.copy()
    bad.neg[1][0][0] += 1
    with pytest.raises(L.InvalidBlock, match="A1"):
        EL.check_claim(s, parent, replace(b, state_root=bad.state_root()), bad)
    bad.pos[1][0][0] += 1  # neutral pair preserves Gauss but changes both totals
    assert bad.gauss_residuals() == s.gauss_residuals()
    with pytest.raises(L.InvalidBlock, match="A1"):
        EL.check_claim(s, parent, replace(b, state_root=bad.state_root()), bad)
    bad = chain.world.copy()
    bad.ez[1][1][1] += 1
    with pytest.raises(L.InvalidBlock, match="A2"):
        EL.check_claim(s, parent, replace(b, state_root=bad.state_root()), bad)
    bad = chain.world.copy()
    bad.by[1][1][1] += 1
    forged = replace(b, state_root=bad.state_root())
    EL.check_claim(s, parent, forged, bad)  # passes global audits, still unreachable
    with pytest.raises(L.InvalidBlock, match="A3"):
        EL.validate(s, parent, forged, bad)
    with pytest.raises(L.InvalidBlock, match="A3"):
        L.validate(s, parent, forged)


@pytest.mark.parametrize("fault", ["faraday", "ampere", "arrival", "tick"])
@pytest.mark.parametrize("law", LAWS_3D)
def test_overflow_rejects_entire_block(fault: str, law: int) -> None:
    s = EMState3D.vacuum(3, 3, 3, law)
    if fault == "faraday":
        s.bx[0][0][0], s.ez[0][0][0] = L.I64_MAX, 4
    elif fault == "ampere":
        for plane in s.ez:
            for row in plane:
                row[:] = [L.I64_MAX] * 3
        s.by[0][0][0] = 1
    elif fault == "arrival":
        s.pos[1][0][0], s.pos[0][0][0], s.ez[0][0][0] = L.I64_MAX, 1, 2
    else:
        s.tick = L.I64_MAX
    parent = replace(EL.genesis(replace(s, tick=0)), height=s.tick, state_root=s.state_root())
    chain = EL.Chain(s.copy(), [parent])
    with pytest.raises(L.InvalidBlock, match="transition"):
        chain.advance()
    assert chain.blocks == [parent] and chain.world == s
    forged = replace(parent, height=s.tick + 1, parent_hash=parent.hash())
    with pytest.raises(L.InvalidBlock, match="transition"):
        L.validate(s, parent, forged)


def test_totals_wider_than_header() -> None:
    s = EMState3D.vacuum(3, 3, 3)
    s.neg[2][1][:] = [L.I64_MAX] * 3
    chain = EL.Chain.start(s)
    assert chain.advance().mass == 0
    assert chain.world.token_totals() == (0, 3 * L.I64_MAX)


def test_edge_claims_and_law_binding() -> None:
    old = _box()
    s = replace(old, ruleset=RULESET_EDGE_CURL_3D)
    assert s.state_root() != old.state_root()
    with pytest.raises(L.InvalidBlock, match="untrusted"):
        EL.read_genesis(EL.genesis_bytes(s), old.state_root())
    chain = EL.Chain.start(s)
    parent = chain.blocks[0]
    b = chain.advance()
    assert chain.world.magnetic_divergence() == s.magnetic_divergence()
    with pytest.raises(L.InvalidBlock, match="ruleset"):
        L.validate(s, parent, replace(b, ruleset=RULESET_LATTICE_EM_3D))
    with pytest.raises(L.InvalidBlock, match="ruleset"):
        EL.audit_transition(s, old.step())
    # Same law and fresh root, but a single damaged face violates the new audit.
    bad = chain.world.copy()
    bad.bz[1][2][3] += 1
    with pytest.raises(L.InvalidBlock, match="magnetic"):
        EL.check_claim(s, parent, replace(b, state_root=bad.state_root()), bad)
    # A closed line of changes preserves both residual grids. Replay must reject.
    bad = chain.world.copy()
    for plane in bad.bz:
        plane[2][3] += 1
    forged = replace(b, state_root=bad.state_root())
    EL.check_claim(s, parent, forged, bad)
    with pytest.raises(L.InvalidBlock, match="A3"):
        EL.validate(s, parent, forged, bad)
    with pytest.raises(L.InvalidBlock, match="A3"):
        L.validate(s, parent, forged)


@pytest.mark.parametrize("z", range(3))
@pytest.mark.parametrize("axis", ["bx", "by"])
def test_a2_checks_each_magnetic_plane(z: int, axis: str) -> None:
    before = replace(_box(), ruleset=RULESET_EDGE_CURL_3D)
    chain = EL.Chain.start(before)
    parent = chain.blocks[0]
    block = chain.advance()
    bad = chain.world.copy()
    # A tangential face changes two sites on just this slice. Bz would
    # straddle slices and accidentally exercise the plane-zero-only audit.
    getattr(bad, axis)[z][1][2] += 1
    old, new = before.magnetic_divergence(), bad.magnetic_divergence()
    assert [i for i in range(before.depth) if old[i] != new[i]] == [z]
    assert bad.gauss_residuals() == before.gauss_residuals()
    forged = replace(block, state_root=bad.state_root())
    with pytest.raises(L.InvalidBlock, match="A2 magnetic divergence"):
        EL.check_claim(before, parent, forged, bad)
