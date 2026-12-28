"""HD. Verify the bytes independently, then challenge replay and the wire boundary."""

import os
import subprocess
import sys
from dataclasses import replace
from hashlib import blake2b
from pathlib import Path
from struct import pack
from typing import Any

import pytest

np = pytest.importorskip("numpy")

from simtheory import ledger as L
from simtheory import radiate_ledger as R
from simtheory.radiate_ledger_fixtures import seam
from simtheory import verify_tool as V
from simtheory.contracts.walk_radiate import RULE, Radiator

ROOT = Path(__file__).resolve().parents[1]
ANCHOR = "eefd8be4df8103f716deb63c3def4cbb44afbb5ce1f7d64b6bffb1d2dbed397e"
TIP = "957239a2f1eb55ac8f7bbe322e21ec56fd899478b1753d873f783a3495d588f4"


def wire(v):
    mag = abs(v).to_bytes((abs(v).bit_length() + 7) // 8, "little")
    return pack("<BI", v < 0, len(mag)) + mag


def digest(tag, buf):
    return blake2b(buf, digest_size=32, person=tag).digest()


def reference(world):
    # No production encoder, flatten, Merkle builder or hash helper.
    n, s = world.n, world.slice
    head = pack("<IIIBBQ", 0x52500008, world.q, n, world.gauge, world.on, s.t) + wire(s.d)
    head += b"".join(wire(v) for a in (s.k, s.re, s.field, s.support, s.total) for v in a)
    cells = []
    for y in range(n):
        for x in range(n):
            fields = (s.psi[:, y, x], s.rho[y, x], s.beta[y, x], s.e[:, y, x], s.b[y, x], s.a[:, y, x], s.j[:, y, x])
            buf = pack("<II", x, y) + b"".join(wire(v) for field in fields for v in field.flat)
            cells.append(buf + pack("<BB", *s.links[:, y, x]))
    level = [digest(b"st-rad-leaf", cell) for cell in cells]
    while len(level) > 1:
        level = [digest(b"st-rad-node", a + b) for a, b in zip(level[::2], level[1::2])] + (
            level[-1:] if len(level) % 2 else []
        )
    return head + b"".join(cells), digest(b"st-rad-root", head + level[0])


@pytest.mark.parametrize("q,n,gauge,on", [(16, 48, 0, False), (32, 32, 1, True)])
def test_wire(q, n, gauge, on):
    # A 48-square layer eventually has nine nodes. Exercise promotion.
    p = np.zeros((4, n, n, q // 2), object)
    p[2, -1, 0, 0] = -(1 << 145)
    p[3, 0, 0, q // 4] = 33
    world = R.State.start(q, n, gauge, on, p)
    token = pack("<IIIBB", 0x52500008, q, n, gauge, on) + b"".join(wire(x) for x in p[..., :: q // 4].flat)
    assert R.genesis_bytes(world) == token
    g = R.genesis(world)
    fresh = R.read_genesis(token, g.state_root)
    assert g.encode() == digest(b"st-rad-genesis", token) + pack("<QI", 0, RULE) + reference(fresh)[1] + bytes(72)
    chain = R.Chain.start(world)
    child = chain.advance()
    buf, root = reference(chain.world)
    assert buf == R.snapshot_bytes(chain.world)
    assert child.encode() == digest(b"st-block", g.encode()) + pack("<QI", 1, RULE) + root + bytes(72)
    assert R.snapshot_bytes(L.validate(world, g, child)) == buf
    assert R.snapshot_bytes(R.replay(fresh, chain.blocks)) == buf


def change(world, name):
    a = getattr(world.slice, name).copy()
    if name == "links":
        a.flat[0] ^= 1
    else:
        a.flat[0] += 1
    return replace(world, slice=replace(world.slice, **{name: a}))


def refuse(chain, block, claimed=None):
    before = chain.world
    original = R.snapshot_bytes(before)
    headers = [b.encode() for b in chain.blocks]
    with pytest.raises(L.InvalidBlock):
        chain.accept(block, claimed)
    assert chain.world is before and R.snapshot_bytes(before) == original
    assert [b.encode() for b in chain.blocks] == headers


@pytest.mark.parametrize("name", "psi rho beta e b a j links k re field support total".split())
def test_recommitted_false_child_and_false_claim(name):
    sender = R.Chain.start(seam())
    receiver = R.Chain.start(seam())
    receiver.accept(sender.advance())
    child = sender.advance()
    fake = change(sender.world, name)
    forged = replace(child, state_root=fake.state_root())
    assert child.hash() != forged.hash()
    refuse(receiver, forged)
    refuse(receiver, child, fake)
    receiver.accept(child, sender.world)
    assert receiver.blocks[-1] is not child
    assert not np.shares_memory(receiver.world.slice.psi, sender.world.slice.psi)
    assert receiver.world.state_root() == child.state_root


def test_balanced_forgery_and_binding():
    chain = R.Chain.start(seam())
    parent = chain.advance()
    before = chain.world
    child = chain.advance()
    s = chain.world.slice
    # Both edits survive the contract's instantaneous accounting checks.
    for bad in (replace(s, psi=-s.psi), replace(s, support=s.support + 1, total=s.total + 1)):
        Radiator(16, 16, 1, True).audit(bad)
        fake = replace(chain.world, slice=bad)
        with pytest.raises(L.InvalidBlock, match="replay"):
            L.validate(before, parent, replace(child, state_root=fake.state_root()))
    for stale in (change(before, "re"), replace(before, on=False), replace(before, gauge=0)):
        with pytest.raises(L.InvalidBlock, match="checkpoint"):
            L.validate(stale, parent, child)
    with pytest.raises(L.InvalidBlock):
        L.validate(before, parent, child, L.ZERO32)  # type: ignore[call-overload]


def test_headers_order_and_anchors():
    source = R.Chain.start(seam())
    guest = R.Chain.start(seam())
    gen = source.blocks[0]
    first, second = source.advance(), source.advance()
    edit: Any
    for edit in (
        dict(ruleset=1),
        dict(height=True),
        dict(height=2),
        dict(mass=False),
        dict(mass=1),
        dict(momentum=(0, -1)),
        dict(obstacle_impulse=(1, 0)),
        dict(parent_hash=L.ZERO32),
        dict(state_root=bytearray(first.state_root)),
        dict(producer=b"x" * 32),
    ):
        refuse(guest, replace(first, **edit))
    refuse(guest, second)
    for history in ([], [first], [gen, second, first], [gen, first, first], [gen, first, replace(second, ruleset=0)]):
        with pytest.raises(L.InvalidBlock):
            R.replay(seam(), history)
    wrong = replace(gen, parent_hash=L.ZERO32)
    with pytest.raises(L.InvalidBlock):
        L.validate(seam(), wrong, replace(first, parent_hash=wrong.hash()))
    with pytest.raises(L.InvalidBlock):
        L.validate(seam(), replace(gen, ruleset=2), first)
    object.__setattr__(first, "hash", first.hash)
    refuse(guest, first)
    with pytest.raises(L.InvalidBlock):
        R.genesis(source.world)


def test_bad_states_and_detached_inputs():
    initial = seam()
    clean = R.Chain.start(initial)
    s = initial.slice
    assert R.snapshot_bytes(initial) == R.snapshot_bytes(
        replace(initial, slice=replace(s, psi=np.asfortranarray(s.psi)))
    )
    for value in (False, 0.0, np.int64(0)):
        psi = s.psi.copy()
        psi.flat[0] = value
        with pytest.raises(L.InvalidBlock):
            R.state_root(replace(initial, slice=replace(s, psi=psi)))
    for bad in (
        replace(s, d=True),
        replace(s, t=1 << 64),
        replace(s, e=s.e[0]),
        replace(s, links=s.links.astype(float)),
        replace(s, links=s.links + 16),
    ):
        with pytest.raises(L.InvalidBlock):
            R.state_root(replace(initial, slice=bad))
    with pytest.raises(L.InvalidBlock):
        R.genesis(change(initial, "re"))
    with pytest.raises(L.InvalidBlock):
        R.state_root(replace(initial, gauge=True))
    s.psi.flags.writeable = True
    s.psi.flat[0] = 9
    assert clean.world.state_root().hex() == ANCHOR
    with pytest.raises(L.InvalidBlock):
        R.validate_checkpoint(initial, clean.blocks[0])


def test_malformed_claim_and_local_failure_are_atomic(monkeypatch):
    guest = R.Chain.start(seam())
    host = R.Chain.start(seam())
    child = host.advance()
    object.__delattr__(host.world, "slice")
    refuse(guest, child, host.world)

    def broken(law, s):
        # Even a failing local transition receives detached storage.
        s.psi.flags.writeable = True
        s.psi.flat[0] = 13
        raise ValueError("broken step")

    monkeypatch.setattr(Radiator, "step", broken)
    refuse(guest, child)
    with pytest.raises(L.InvalidBlock, match="transition"):
        guest.advance()
    assert len(guest.blocks) == 1 and guest.world.state_root().hex() == ANCHOR


def test_token_limit(tmp_path):
    path = tmp_path / "large"
    with path.open("wb") as f:
        f.truncate(R.MAX_TOKEN + 1)
    with pytest.raises(V.Unusable, match="genesis size"):
        V.verdict(["--verify", "--radiate", str(path), ANCHOR], b"")


def test_token_and_settings():
    initial = seam()
    root = initial.state_root()
    raw = R.genesis_bytes(initial)
    assert raw[14:19] == bytes(5)
    # Negative zero, padding, bad sign, unbounded length, invalid settings and wrong anchors.
    for bad in (
        raw[:-1],
        raw + b"x",
        b"",
        bytes(4) + raw[4:],
        raw[:8] + bytes([255]) * 4 + raw[12:],
        raw[:13] + b"\x02" + raw[14:],
        raw[:14] + b"\1" + raw[15:],
        raw[:14] + b"\2" + raw[15:],
        raw[:14] + b"\0\1\0\0\0\0" + raw[19:],
        raw[:15] + bytes([255]) * 4 + raw[19:],
    ):
        with pytest.raises(L.InvalidBlock):
            R.read_genesis(bad, root)
    for anchor in (root[:-1], L.ZERO32, replace(initial, on=False).state_root()):
        with pytest.raises(L.InvalidBlock):
            R.read_genesis(raw, anchor)
    with pytest.raises(L.InvalidBlock):
        R.State.start(16, 16, 1, True, np.zeros_like(initial.slice.psi))


def test_replay_two_processes_and_cli(tmp_path):
    def run(module, args, seed, data=b""):
        env = dict(
            os.environ,
            PYTHONPATH=os.pathsep.join((str(ROOT / "src"), str(ROOT), os.environ.get("PYTHONPATH", ""))),
            PYTHONHASHSEED=seed,
        )
        return subprocess.run([sys.executable, "-m", module, *args], cwd=ROOT, input=data, capture_output=True, env=env)

    files = [tmp_path / "a.bin", tmp_path / "b.bin"]
    a, b = (run("experiments.radiate_ledger_check", ["--emit", str(f)], seed) for seed, f in zip(("0", "159"), files))
    assert a.returncode == b.returncode == 0 and a.stderr == b.stderr == b""
    assert files[0].read_bytes() == files[1].read_bytes() and a.stdout == b.stdout
    rows = a.stdout.splitlines(keepends=True)
    assert len(rows) == 33 and rows[-1].split()[2].decode() == TIP
    args = ["--verify", "--radiate", str(files[0]), ANCHOR]
    result = run("simtheory.verify_tool", args, "41", a.stdout)
    assert (result.returncode, result.stdout, result.stderr) == (0, b"ok 32\n", b"")
    assert V.verdict(args, rows[0] + rows[2] + rows[1]) == (4, "reject 1")
    assert V.verdict(args, rows[0] + rows[1].replace(rows[1].split()[2], b"0" * 64)) == (4, "reject 1")
    assert V.verdict(args, rows[0]) == (0, "ok 0")
    assert V.verdict(args, b"") == (4, "reject 0")
    result = run("simtheory.verify_tool", [*args[:-1], "0" * 64], "41", a.stdout)
    assert result.returncode == 2 and result.stdout == b"" and b"untrusted genesis" in result.stderr


def test_reserved_fields_and_component_bound():
    # Grok TN (PR 123) mutants: the reserved-field check and the 4096-byte
    # coefficient bound were only covered indirectly. Pin both directly.
    first = R.Chain.start(seam()).advance()
    R.check_header(first)
    for edit in (dict(mass=1), dict(momentum=(1, 0)), dict(obstacle_impulse=(0, 1)), dict(producer=b"p" * 32)):
        with pytest.raises(L.InvalidBlock, match="reserved"):
            R.check_header(replace(first, **edit))
    initial = seam()
    root = initial.state_root()
    raw = R.genesis_bytes(initial)
    assert raw[14:19] == bytes(5)

    def sized(size: int) -> bytes:
        return raw[:14] + b"\0" + size.to_bytes(4, "little") + b"\1" * size + raw[19:]

    with pytest.raises(L.InvalidBlock, match="invalid coefficient size"):
        R.read_genesis(sized(4097), root)
    with pytest.raises(L.InvalidBlock, match="untrusted genesis"):
        R.read_genesis(sized(4096), root)
