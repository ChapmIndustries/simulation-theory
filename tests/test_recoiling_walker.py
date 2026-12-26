"""YA worked examples, mechanical boundaries, atomic rejection, codec and replay."""

import hashlib
import os
import subprocess
import sys
from dataclasses import replace
from pathlib import Path

import pytest

from simtheory.contracts import recoiling_walker as law
from simtheory.contracts.lattice_em import MASS, RULESET_PLASMA, EMState
from simtheory.contracts.quantum_walk_gauge import Links
from simtheory.contracts.recoiling_walker import G, Body, RecoilBlock

Z = (0, 0)
EAST = ((1, 0), Z, Z, Z)
WAVE = {(3, 3): EAST}
COST = 64 * (1 << 64)
LINK = (1 << 66) * 16**2


def box():
    return EMState.vacuum(7, 7, RULESET_PLASMA)


def launch(mass=64, **kwargs):
    return RecoilBlock.start(box(), WAVE, WAVE, units=16, site=(3, 3), mass=mass, **kwargs)


def restore(state, **changes):
    values = {k: getattr(state, k) for k in ("em", "plus", "minus", "units", "select", "tag", "grains", "origin")}
    return RecoilBlock(**(values | changes))


def rejected(a, message, error=ValueError, *args):
    before = a.state_root(), a.em, a.tag, a.grains
    with pytest.raises(error, match=message):
        a.step(*args)
    assert before == (a.state_root(), a.em, a.tag, a.grains)


def test_contact_and_coast():
    a = launch(tag_fuel=4 * COST)
    b = a.step()
    assert b.em.ex[3] == [0, 0, 16, 16, 0, 0, 0]
    assert b.tag == Body(4, 3, 64, 3 * COST, 64, 0, -64)
    assert b.plus.cells == {(2, 3): (Z, Z, (1, 0), Z)} and b.minus.cells == {(4, 3): EAST}
    assert b.select == -1 and b.mechanical()[1:] == (64, 0)
    c = b.step()
    assert c.tag == Body(5, 3, 64, 0, 128, 0, -64) and c.select == 1
    assert set(c.minus.cells) == {(3, 3)}
    d = c.step()
    assert d.tag == replace(c.tag, x=6)
    assert (d.em.bz[3][4], d.em.bz[2][4]) == (-1, 1)
    assert d.totals() == a.origin
    rejected(d, "divisible")


def test_no_hop_no_second_contact():
    a = launch(1024)
    b = a.step().step().step()
    assert (b.tag.x, b.tag.px, b.tag.rx, b.select) == (3, 64, 192, -1)
    assert set(b.minus.cells) == {(6, 3)}
    assert b.em.bz[3][4] == -5
    z = launch(64, select=0).step()
    assert z.plus.cells == z.minus.cells and z.em.energy2() == 0
    assert z.tag.px == 0 and z.select == 0


def test_finite_local_energy():
    b = launch(tag_fuel=COST, grain_fuel=LINK).step()
    assert b.tag.fuel == b.grains[23].fuel == b.grains[24].fuel == 0
    assert b.tag.kinetic() == COST and b.grains[25].fuel == LINK
    rejected(b, "insufficient")
    rejected(launch(tag_fuel=COST - 1), "insufficient")
    rejected(launch(grain_fuel=LINK - 1), "insufficient")
    rejected(launch(16), "speed")


def test_centered_ties_refund_and_wrap():
    a = Body(0, 2, 8, 100 * G)
    b = a.advance(5, 3, -8, 8, 0)
    assert (b.x, b.y, b.rx, b.ry) == (0, 0, -8, -8)
    c = b.advance(5, 3, 0, 0, 0)
    assert (c.x, c.y, c.rx, c.ry, c.px, c.py) == (4, 0, 0, 0, -8, 8)
    assert c.advance(5, 3, 8, -8, 0) == replace(a, x=4, y=0)
    with pytest.raises(TypeError):
        a.advance(5, 3, True, 0, 0)
    with pytest.raises(ValueError, match="domain"):
        a.advance(5, 2, 0, 0, 0)


def test_zero_net_impulse_still_scatters():
    both = {(3, 3): ((1, 0), Z, (0, 1), Z)}
    a = RecoilBlock.start(box(), both, both, units=16, site=(3, 3), mass=64)
    b = a.step()
    assert (b.tag, b.select) == (a.tag, 1)
    assert b.plus.cells[4, 3][0] == b.minus.cells[2, 3][2] == (0, 1)
    assert b.plus.cells[2, 3][2] == b.minus.cells[4, 3][0] == (1, 0)


def test_grain_hop_and_vacancy():
    # Large uniform E, ions only in columns 0 and 1. The active x edges kick grains by G.
    a = box()
    for y in range(7):
        a.ex[y] = [MASS // 2] * 7
        for x in (0, 1):
            a.pos[y][x] = a.neg[y][x] = MASS
        a.px[y][0] = MASS // 2
    s = RecoilBlock.start(a, WAVE, WAVE, units=16, site=(3, 3), mass=64, select=0)
    b = s.step()
    assert b.grains[0] == Body(1, 0, G, 0, G, 0, -G)
    assert b.grains[1] == s.grains[1] and b.totals() == s.origin
    rejected(b, "without a local grain")


def test_only_one_recipient():
    # Co-locate ID 0 with ID 24 at a future exchange. No work in the vacant cell.
    s = RecoilBlock.start(box(), {(2, 3): EAST}, {(2, 3): EAST}, units=16, site=(3, 3), mass=64).step()
    crowd = (replace(s.grains[0], x=3, y=3), *s.grains[1:])
    a = restore(s, grains=crowd)
    b = a.step()
    assert b.grains[0].fuel == crowd[0].fuel - LINK
    assert b.grains[24] == crowd[24] and b.totals() == a.origin


def test_gauge_and_locality():
    def chi(t):
        return tuple(tuple((x * y + t * (x + 2 * y)) % 4 for x in range(7)) for y in range(7))

    a = launch()
    b = restore(a, plus=a.plus.gauge(chi(0)), minus=a.minus.gauge(chi(0)))
    for t in range(3):
        phase = tuple(tuple((v - u) % 4 for u, v in zip(left, right)) for left, right in zip(chi(t), chi(t + 1)))
        a, b = a.step(), b.step(phase)
        assert (a.tag, a.grains, a.em, a.select) == (b.tag, b.grains, b.em, b.select)
        assert (b.plus, b.minus) == (a.plus.gauge(chi(t + 1)), a.minus.gauge(chi(t + 1)))
        assert a.state_root() != b.state_root()
    # A distant charge circulation changes the medium impulse without changing contact.
    em = box()
    em.bz[0][0] = 4
    c = RecoilBlock.start(
        em, WAVE | {(0, 0): EAST}, WAVE | {(0, 0): (Z, (1, 0), Z, Z)}, units=16, site=(3, 3), mass=64
    ).step()
    ref = launch().step()
    assert (c.tag, c.select, c.grains[24]) == (ref.tag, ref.select, ref.grains[24])
    assert c.mechanical()[1:] != ref.mechanical()[1:]


def test_independent_codec():
    s = launch().step().step()

    def wide(v):
        b = abs(v).to_bytes((abs(v).bit_length() + 7) // 8, "little")
        return bytes([int(v < 0)]) + len(b).to_bytes(8, "little") + b

    from simtheory.contracts.coupled_block import CoupledBlock

    buf = b"".join(CoupledBlock(s.em, w).state_root() for w in (s.plus, s.minus))
    buf += s.units.to_bytes(8, "little", signed=True) + s.select.to_bytes(1, "little", signed=True)
    buf += b"".join(map(wide, s.origin))
    for g in (s.tag, *s.grains):
        buf += b"".join(map(wide, (g.x, g.y, g.mass, g.fuel, g.px, g.py, g.rx, g.ry)))
    assert s.state_root() == hashlib.blake2b(buf, person=b"st-coupled-v04", digest_size=32).digest()


def test_import_and_binding():
    s = launch().step()
    assert restore(s) == s
    with pytest.raises(ValueError, match="missing"):
        restore(s, origin=None)
    with pytest.raises(TypeError, match="origin"):
        restore(s, origin=(*s.origin[:2], False))
    with pytest.raises(ValueError, match="energy or momentum"):
        restore(s, tag=replace(s.tag, fuel=s.tag.fuel + 1))
    with pytest.raises(ValueError, match="energy or momentum"):
        restore(s, tag=replace(s.tag, px=-s.tag.px))
    g, h, *rest = s.grains
    changed = (replace(g, fuel=g.fuel + 1), replace(h, fuel=h.fuel - 1), *rest)
    for other in (restore(s, grains=changed), restore(s, select=0), restore(s, tag=replace(s.tag, rx=0))):
        assert s.totals() == other.totals() and s.state_root() != other.state_root()
    em = s.em
    em.ex[0][0] = 4
    with pytest.raises(ValueError, match="Gauss"):
        restore(s, em=em)
    assert s.em.ex[0][0] == 0


@pytest.mark.parametrize("mass", [0, 3, -1, 2**65, True, 64.0])
def test_mass_domain(mass):
    with pytest.raises((ValueError, TypeError)):
        launch(mass)


def test_invalid_snapshots():
    a = launch()
    for changes in (
        dict(select=True),
        dict(select=2),
        dict(units=0),
        dict(units=True),
        dict(units=2**63),
        dict(tag=replace(a.tag, x=7)),
        dict(grains=a.grains[:-1]),
        dict(grains=a.grains[::-1]),
        dict(tag=replace(a.tag, px=1)),
        dict(tag=replace(a.tag, ry=1)),
        dict(minus=a.plus),
        dict(minus=replace(a.minus, cells={(0, 0): EAST})),
        dict(plus=replace(a.plus, mixes=1, t=1)),
    ):
        with pytest.raises(ValueError):
            restore(a, **changes)
    with pytest.raises(ValueError, match="remainder"):
        replace(a.tag, rx=64)
    with pytest.raises(TypeError, match="integer body"):
        replace(a.tag, fuel=False)
    with pytest.raises(TypeError, match="immutable"):
        restore(a, grains=list(a.grains))
    with pytest.raises(TypeError, match="gauge"):
        restore(a, minus=None)
    with pytest.raises(TypeError, match="site"):
        RecoilBlock.start(box(), WAVE, WAVE, units=16, site=[3, 3], mass=64)  # type: ignore[arg-type]
    em = box()
    em.bz[0] = tuple(em.bz[0])
    with pytest.raises(TypeError, match="list"):
        restore(a, em=em)
    shift = ((1,) * 7,) * 7
    with pytest.raises(ValueError, match="common"):
        restore(a, minus=replace(a.minus, links=Links(shift, shift)))
    rejected(a, "immutable temporal", TypeError, [[0] * 7] * 7)
    rejected(a, "temporal", ValueError, ((True,) * 7,) * 7)
    em = a.em
    em.tick = 2**64 - 1
    late = restore(a, em=em, plus=replace(a.plus, t=em.tick), minus=replace(a.minus, t=em.tick))
    rejected(late, "clock", OverflowError)


def test_local_audits(monkeypatch):
    original = law._fields

    def fault(*args):
        new, carriers, total = original(*args)
        new.bz[0][0] = 4
        return new, carriers, total

    with monkeypatch.context() as m:
        m.setattr(law, "_fields", fault)
        rejected(launch(), "site shadow")

    def broken(*args):
        new, carriers, total = original(*args)
        carriers[0][0][0] = 1
        return new, carriers, total

    with monkeypatch.context() as m:
        m.setattr(law, "_fields", broken)
        rejected(launch(), "carrier continuity")

    def kick(*args):
        new, carriers, total = original(*args)
        new.px[0][0] = 1
        return new, carriers, total

    with monkeypatch.context() as m:
        m.setattr(law, "_fields", kick)
        em = box()
        em.pos = em.neg = [[1] * 7 for _ in range(7)]
        rejected(restore(launch(), em=em), "carrier kick")


def test_registered_stdout_and_guard(tmp_path):
    root = Path(__file__).resolve().parents[1]
    script = Path("experiments/recoiling_walker.py")
    plan = Path("runs/2026-12-26_recoiling_walker_REGISTRATION.md")
    cmd = [sys.executable, "-O", str(script)]
    env = dict(os.environ, PYTHONPATH=str(root / "src"), PYTHONHASHSEED="59")
    run = subprocess.run(cmd, cwd=root, env=env, capture_output=True, timeout=120, check=True)
    assert hashlib.sha256(run.stdout.replace(b"\r\n", b"\n")).hexdigest() == (
        "34b462a96660827e3fced015d736602f846762fff09c52e7dc67cab45a7cfdec"
    )
    for p in (script, plan):
        (tmp_path / p).parent.mkdir()
        (tmp_path / p).write_bytes((root / p).read_bytes() + (b" " if p == plan else b""))
    bad = subprocess.run(cmd, cwd=tmp_path, env=env, capture_output=True, timeout=30)
    assert bad.returncode == 1 and not bad.stdout and b"FAIL YA-1 registration digest" in bad.stderr


def test_contact_and_kinetic_audits(monkeypatch):
    travel, kinetic = law._travel, Body.kinetic

    def spurious_impulse(*args):
        w, edges, dx, dy = travel(*args)
        return w, edges, dx, dy + 1

    with monkeypatch.context() as m:
        m.setattr(law, "_travel", spurious_impulse)
        rejected(launch(), "contact impulse")

    # The imported state and the old kinetic energy are unchanged. Only a moving tag is mispriced.
    with monkeypatch.context() as m:
        m.setattr(Body, "kinetic", lambda g: kinetic(g) + int(g.px != 0))
        rejected(launch(), "body work")
