"""AC. A well-formed commitment alone cannot prove a correct transition."""

from dataclasses import replace
from typing import Any

import pytest

from simtheory import ledger as L
from simtheory import rphase_ledger as R
from simtheory.contracts.rational_phase_walk import PHASE_OFF, Orbit, RationalPhaseWalk as Walk


def test_header():
    start = Walk.start(1)
    chain = R.Chain.start(start)
    parent, child = chain.blocks[0], chain.advance()
    change: Any
    for change in (
        dict(height=2), dict(height=True), dict(ruleset=1), dict(parent_hash=L.ZERO32),
        dict(mass=1), dict(momentum=(0, -1)), dict(obstacle_impulse=(1, 0)),
        dict(producer=b"x" * 32), dict(mass=False), dict(state_root=bytearray(child.state_root)),
    ):
        with pytest.raises(L.InvalidBlock):
            R.validate(start, parent, replace(child, **change))
    fake = replace(parent, parent_hash=L.ZERO32)
    with pytest.raises(L.InvalidBlock):
        R.validate(start, fake, replace(child, parent_hash=fake.hash()))
    object.__setattr__(child, "hash", child.hash)
    with pytest.raises(L.InvalidBlock):
        R.validate(start, parent, child)


def test_checkpoint():
    chain = R.Chain.start(Walk.start(1))
    parent, before = chain.advance(), chain.world
    child = chain.advance()
    R.validate_checkpoint(before, parent)
    for bad in (replace(parent, height=2), replace(parent, state_root=L.ZERO32)):
        linked = replace(child, height=bad.height + 1, parent_hash=bad.hash())
        with pytest.raises(L.InvalidBlock):
            R.validate(before, bad, linked)
    with pytest.raises(L.InvalidBlock):
        R.validate(before, parent, child, Walk.start(2).step().step())
    # Genesis weights equal one. Python considers True == 1.
    for key, value in (("B", 0), ("B", True), ("weights", (1, 1, 1, 2)), ("weights", (True, 1, 1, 1))):
        state = Walk.start(1)
        header = R.genesis(state)
        object.__setattr__(state if key == "B" else state.orbit, key, value)
        assert state.state_root() == header.state_root
        with pytest.raises(L.InvalidBlock):
            R.validate_checkpoint(state, header)
        with pytest.raises(L.InvalidBlock):
            R.validated_root(state)


def test_witness():
    chain = R.Chain.start(Walk.start(1))
    h = chain.advance()
    data = R.snapshot_bytes(chain.world)
    assert R.read_snapshot(data, h) == chain.world
    with pytest.raises(L.InvalidBlock):
        R.read_snapshot(data, replace(h, state_root=L.ZERO32))
    fields = []
    pos = 0
    for _ in range(32):
        end = pos + 5 + int.from_bytes(data[pos + 1:pos + 5], "little")
        fields.append(data[pos:end])
        pos = end
    assert pos == len(data) and fields[22] == bytes(5)
    faults = [data + b"\0", data[:-1], b"", bytes(200_001), b"\0" + b"\xff" * 4 + data[5:]]
    for i, altered in (
        (22, b"\1" + bytes(4)),  # negative zero
        (23, b"\0\1" + bytes(4)),  # padded zero
        (15, fields[16]),  # wrong initial normalization
        (17, bytes(5)),  # clocks disagree
        (24, bytes(5)),  # wrong amplitude
        (21, b"\2" + fields[21][1:]),  # invalid sign on a negative value
    ):
        faults.append(b"".join([*fields[:i], altered, *fields[i + 1:]]))
    for bad in faults:
        bound = replace(h, state_root=L.H(b"st-rphase-v01", bad))
        with pytest.raises(L.InvalidBlock):
            R.read_snapshot(bad, bound)


def test_chain():
    start = Walk.start(1)
    host, guest = R.Chain.start(start), R.Chain.start(start)
    first = host.advance()
    guest.accept(first, host.world)
    assert guest.world == host.world and guest.world is not host.world
    assert guest.blocks == host.blocks and guest.blocks[-1] is not first
    saved, headers = guest.world, guest.blocks.copy()
    second = host.advance()
    # Recommit a phase flip. This conserves all weights and accounts.
    psi: Any = tuple((-u, -v) for u, v in host.world.orbit.psi)
    fake = replace(host.world, orbit=Orbit(psi))
    forged = replace(second, state_root=R.validated_root(fake))
    with pytest.raises(R.ReplayMismatch):
        guest.accept(forged)
    assert guest.world is saved and guest.blocks == headers
    guest.accept(second)
    assert R.replay(start, guest.blocks) == host.world == guest.world
    assert R.replay(start, guest.blocks[:1]) == start
    for invalid in ([], [replace(headers[0], parent_hash=L.ZERO32)], [first], [*headers, forged]):
        with pytest.raises(L.InvalidBlock):
            R.replay(start, invalid)


def test_terminal():
    # Synthetic fine-resolution phase-off checkpoint at the even tick cap.
    t = 1024
    den = 1 << (64 * t)
    k = den << (t // 2)
    orbit = Orbit(((k, 0), (0, -k), (k, 0), (0, -k)))
    end = Walk(1, 1 << 31, 17, PHASE_OFF, t, den, k * k, 0, 0, 0, orbit)
    head = replace(R.genesis(Walk.start(1, end.Q, 17, PHASE_OFF)), height=t, state_root=end.state_root())
    assert R.read_snapshot(R.snapshot_bytes(end), head) == end
    chain = R.Chain(end, [head])
    with pytest.raises(L.InvalidBlock):
        chain.advance()
    assert chain.world is end and chain.blocks == [head]
