"""AC. Independent wire construction and the first two kicks from the worked law."""

from dataclasses import replace
from hashlib import blake2b
from struct import pack
from typing import Any

import pytest

from simtheory import ledger as L
from simtheory import rphase_ledger as R
from simtheory import verify_tool as V
from simtheory.contracts.rational_phase_walk import RationalPhaseWalk as Walk

LAW, Q = 0x52500001, 1 << 30


def test_genesis_codec():
    for s in (1, 2, 3):
        for q, p in ((Q, 17), (2 * Q, 17), (Q, 18)):
            for mode in range(3):
                initial = Walk.start(s, q, p, mode)
                raw = pack("<5I", LAW, s, q, p, mode)
                assert R.genesis_bytes(initial) == raw
                assert R.read_genesis(raw, initial.state_root()) == initial
    src = Walk.start(3)
    root = bytes.fromhex("df42fc81645b9648019a8cda9939577a61b6896c5f69cb8612d8b6c8fa009a85")
    raw = R.genesis_bytes(src)
    assert R.genesis(src).state_root == root
    # Each invalid field must fail even with a plausible independent root.
    bad: Any
    for bad in (b"", raw[:-1], raw + b"\0", bytearray(raw), R.genesis_bytes(Walk.start(1))):
        with pytest.raises(L.InvalidBlock):
            R.read_genesis(bad, root)
    for i, value in enumerate((1, 0, 2**32 - 1, 16, 3)):
        with pytest.raises(L.InvalidBlock):
            R.read_genesis(raw[:4 * i] + pack("<I", value) + raw[4 * i + 4:], root)
    for bad in (bytes(32), root[:-1], bytearray(root)):
        with pytest.raises(L.InvalidBlock):
            R.read_genesis(raw, bad)
    with pytest.raises(L.InvalidBlock):
        R.genesis_bytes(src.step())
    with pytest.raises(L.InvalidBlock):
        R.genesis(src.step())


def _root(t, den, field, angle, work, impulse, amplitudes):
    fixed = (LAW, 4, 4, 355, 904, 256, 65544, 1, Q, 17, 0, 1, 256, -1, 64, 4, 64)
    h = blake2b(digest_size=32, person=b"st-rphase-v01")
    for v in (*fixed, t, t, den, field, angle, work, impulse, *amplitudes):
        n = (abs(v).bit_length() + 7) // 8
        h.update(pack("<BI", int(v < 0), n) + abs(v).to_bytes(n, "little"))
    return h.digest()


def test_wire():
    # No first current, so the unrounded second kick doubles the angle.
    a, z = -3217, -6434
    b, c, d = 4 * Q**2 - a**2, 4 * Q * a, 4 * Q**2 + a**2
    r, j, f = 4 * Q**2 - z**2, 4 * Q * z, 4 * Q**2 + z**2
    x, y = c - b, b + c
    pulse = 4 * (d * f)**2
    current = -(1 << 9) * 16 * b * c * f**2
    field = pulse - current
    roots = (
        _root(0, 1, 1, 0, 0, 0, (1, 0, 0, -1, 1, 0, 0, -1)),
        _root(1, d, 2 * d**2, -710 * d**2, 0, 0, (x, -y, x, y, y, -x, y, x)),
        _root(2, d * f, field, -710 * pulse, pulse**2 - field**2, -current,
              tuple(2 * v for v in (x*j, -x*r, y*r, -y*j, y*j, y*r, -x*r, -x*j))),
    )
    chain = R.Chain.start(Walk.start(1))
    raw = pack("<5I", LAW, 1, Q, 17, 0)
    link = blake2b(raw, digest_size=32, person=b"st-rp-genesis").digest()
    for t, root in enumerate(roots):
        block = chain.advance() if t else chain.blocks[0]
        wire = link + pack("<QI", t, LAW) + root + bytes(72)
        link = blake2b(wire, digest_size=32, person=b"st-block").digest()
        assert len(wire) == 148 and block.encode() == wire
        assert block.hash() == link and chain.world.state_root() == root
        assert V.format_block(block) == f"{t} {link.hex()} {root.hex()} 0 0 0 0 0"


def test_dispatch():
    src = Walk.start(1)
    chain = R.Chain.start(src)
    parent, child = chain.blocks[0], chain.advance()
    assert L.validate(src, parent, child) == src.step() == chain.world
    seed: Any = bytes(32)
    with pytest.raises(L.InvalidBlock):
        L.validate(src, parent, child, seed)
    for law in (1, 0x43420003):
        with pytest.raises(L.InvalidBlock):
            L.validate(src, parent, replace(child, ruleset=law))
    with pytest.raises(L.InvalidBlock):
        L.validate(Walk.start(2), parent, child)


def test_cli(tmp_path):
    src = Walk.start(1)
    chain = R.Chain.start(src)
    chain.advance()
    chain.advance()
    path = tmp_path / "genesis.bin"
    raw = R.genesis_bytes(src)
    path.write_bytes(raw)
    args = ["--verify", "--rphase", str(path), src.state_root().hex()]
    first, middle, last = [V.format_block(b).encode() for b in chain.blocks]
    prefix = first + b"\n" + middle + b"\n"
    assert V.verdict(args, prefix) == (0, "ok 1")
    assert V.verdict(args, prefix + last) == (0, "ok 2")
    assert V.verdict(args, prefix + last + b"\n") == (0, "ok 2")
    assert V.verdict(args, b"") == (4, "reject 0")
    assert V.verdict(args, middle) == (4, "reject 0")
    rehashed = V.format_block(replace(chain.blocks[-1], state_root=src.state_root())).encode()
    faults = [rehashed, last.upper(), b"0" + last, last + b" ", last + b"\r", last + b" producer=" + b"01" * 32]
    for i in range(8):
        fields = last.split()
        fields[i] = b"0" * 64 if i in (1, 2) else b"9"
        faults.append(b" ".join(fields))
    for bad in faults:
        assert V.verdict(args, prefix + bad + b"\n") == (4, "reject 2")
    for cmd in (args[:-1], args + ["extra"], args[:-1] + ["A" * 64], args[:-1] + ["0" * 64],
                args[:2] + [str(tmp_path / "missing"), args[-1]], ["--verify", "--em", *args[2:]]):
        with pytest.raises(V.Unusable):
            V.verdict(cmd, prefix)
    path.write_bytes(raw + b"\0")
    with pytest.raises(V.Unusable):
        V.verdict(args, prefix)
