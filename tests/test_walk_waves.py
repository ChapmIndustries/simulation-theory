"""Small hand witnesses for the v0.2 contract. Mutants target real assertions here."""

from dataclasses import replace
from hashlib import blake2b
from math import prod
from struct import pack
from typing import Any

import pytest

from simtheory.contracts.rational_phase_walk import FEEDBACK_OFF, FULL, PHASE_OFF, Orbit
from simtheory.contracts.walk_waves import (
    D,
    LIMIT,
    Mesh,
    Setup,
    audit,
    flux,
    phase,
    ternary,
    transport,
)


def config(mode: int = FULL) -> Setup:
    return Setup(Mesh(4, 4), 14, 3, mode, ((1, 0),) * 16, 1, ((1, -2),) + ((0, 0),) * 15)


def test_digits() -> None:
    assert D == prod(9**j + 1 for j in range(6, 18))
    assert LIMIT == 265720
    assert ternary(0) == (D, 0)
    for j in range(6, 18):
        for sign in (-1, 1):
            r = 3**j
            unit = D // (r * r + 1)
            assert ternary(sign * 3 ** (17 - j)) == ((r * r - 1) * unit, sign * 2 * r * unit)
    for a in (2, 7, 8139, LIMIT):
        x, y = ternary(a)
        assert x * x + y * y == D * D and ternary(-a) == (x, -y)
        with pytest.raises(ValueError, match="overflow"):
            ternary((LIMIT + 1) * (-1 if a % 2 else 1))


def test_bins() -> None:
    for u, expected in ((-5, -2), (-3, -2), (-1, 0), (1, 0), (3, 2), (5, 2)):
        assert phase(0, 904 * u, 3**17) == (ternary(expected), D)
    assert phase(0, -355, 1 << 14) == (ternary(-1548), D)


def test_geometry() -> None:
    m = Mesh(8, 4)
    assert m.near[0] == (1, 8, 7, 24)
    assert m.near[31] == (24, 7, 30, 23)
    assert Mesh(8, 8, 1).near[0] == (1, 7, 7, 1)
    a = tuple((2 * i + 1, 3 * i + 2) for i in range(32))
    assert m.div(a, 0) == 1 - 15 + 2 - 74
    assert m.curl(a, 0) == 5 - 2 - 17 + 1
    b = tuple(range(32))
    assert m.dual(b, 0) == (-24, 7)
    dual = tuple(m.dual(b, i) for i in range(32))
    assert all(m.div(dual, i) == 0 for i in range(32))


def test_hop() -> None:
    # Four distinct sending sites, all four coin signs and opposite link conjugations.
    psi = tuple(Orbit(((i, 1), (2, 3), (i + 2, -1), (1, 2))) for i in range(16))
    links = tuple((((3, 4), (4, -3)) if i == 0 else ((0, -5), (0, 5))) for i in range(16))
    hit = transport(psi, links, Mesh(4, 4).near[0], 0)
    # (5+4i)(-5i), (10-2i)(5i), (4+i)(3-4i), (5-3i)(4+3i)
    assert hit.psi == ((20, -25), (10, 50), (16, -13), (29, 3))


def test_crossings() -> None:
    psi = tuple(Orbit(((i, 1), (i, 2), (i, 3), (i, 4))) for i in range(16))
    j = flux(psi, Mesh(4, 4), 9)
    assert j[0] == (9 * (2 - 9), 9 * (20 - 16))
    assert j[15] == (9 * (145 - 234), 9 * (13 - 241))


def test_kick() -> None:
    cfg = config()
    for mode, gain in ((FULL, 355), (FEEDBACK_OFF, 355), (PHASE_OFF, 0)):
        g = replace(cfg, mode=mode).start()
        h, links, den = g.kick()
        assert den == D and h[0] == (-gain, 2 * gain)
        assert links[0] == (ternary(-1548 if gain else 0), ternary(3095 if gain else 0))
        assert all(x == ((D, 0), (D, 0)) for x in links[1:])


def test_frames() -> None:
    frames = ((3, 4), (4, -3)) + ((5, 0),) * 14
    g = replace(config(PHASE_OFF), frames=frames, F=5).start()
    assert g.psi[0].psi == ((3, 4), (4, -3), (3, 4), (4, -3))
    assert g.psi[1].psi[0] == (3, 4)
    _, links, den = g.kick()
    assert den == 25 * D
    assert links[0] == ((0, -25 * D), (15 * D, -20 * D))
    assert links[3][0] == (15 * D, 20 * D)


def test_first_curl() -> None:
    cfg = replace(config(), pulse=((1, 0),) + ((0, 0),) * 15)
    g = cfg.start().step()
    unit = g.B >> 16
    assert (g.L, g.B) == (D, (D * D) << 15)
    assert g.b == (-unit,) + (0,) * 11 + (unit, 0, 0, 0)
    assert g.e[0] == (2 * unit, unit) and g.e[1] == (0, -unit)
    assert g.e[4] == (unit, 0) and g.e[12] == (unit, -unit)
    assert not any(x or y for x, y in g.j)
    assert g.v[0] == (-355 * 2 * D**2, 0)
    assert g.rho == (9 * (g.B >> 6),) * 16


def test_charge_and_controls() -> None:
    for mode in (FULL, FEEDBACK_OFF, PHASE_OFF):
        g = config(mode).start()
        for _ in range(4):
            old, g = g, g.step()
            mesh = g.cfg.mesh
            for i in range(16):
                delta = g.rho[i] - 2 * D * D * old.rho[i]
                assert delta + mesh.div(g.j, i) == 0
                net = g.rho[i] - 9 * (g.B >> 6)
                counter = -net if mode == FEEDBACK_OFF else 0
                assert mesh.div(g.e, i) == net + counter + mesh.div(g.cfg.pulse, i) * (g.B >> 14)
        assert any(x or y for x, y in g.j) == (mode != PHASE_OFF)
        assert any(x != 9 * (g.B >> 6) for x in g.rho) == (mode != PHASE_OFF)


def test_locality() -> None:
    cfg = Setup(Mesh(8, 8), 16, 3, FULL, ((1, 0),) * 64, 1, ((0, 0),) * 64)
    a = cfg.start().step()
    b = replace(cfg, pulse=((1, 0),) + cfg.pulse[1:]).start().step()
    assert a.b != b.b and a.psi != b.psi
    for i in range(64):
        if i % 8 in range(2, 7) or i // 8 in range(2, 7):
            assert (a.e[i], a.b[i], a.v[i], a.psi[i], a.j[i]) == (b.e[i], b.b[i], b.v[i], b.psi[i], b.j[i])


def test_guards() -> None:
    cfg = config()
    for val in (True, 1.0, "1"):
        bad: Any = val
        with pytest.raises(TypeError):
            replace(cfg, s=bad)
        with pytest.raises(TypeError):
            replace(cfg, pulse=((bad, 0),) * 16)
    with pytest.raises(ValueError, match="frame"):
        replace(cfg, F=2)
    with pytest.raises(ValueError, match="shape"):
        replace(cfg, pulse=cfg.pulse[1:])
    with pytest.raises(ValueError):
        Mesh(3, 4)
    with pytest.raises(ValueError):
        Mesh(8, 4, 1)
    with pytest.raises(ValueError):
        replace(cfg, mode=3)
    with pytest.raises(ValueError):
        replace(cfg, q=1)
    with pytest.raises(ValueError, match="overflow"):
        replace(cfg, pulse=((1 << 14, 0),) * 16).start().step()
    g = cfg.start().step()
    with pytest.raises(ValueError, match="scale"):
        replace(g, L=D + 1)
    with pytest.raises(ValueError, match="budget"):
        replace(g, t=137)
    with pytest.raises(ValueError, match="Gauss"):
        replace(g, e=((1, 2),) + g.e[1:])
    with pytest.raises(ValueError, match="norm"):
        replace(g, psi=(cfg.initial()[0],) + g.psi[1:])
    with pytest.raises(ValueError, match="Faraday"):
        audit(cfg.start(), replace(g, b=(1,) * 16), 2 * D**2)
    with pytest.raises(ValueError, match="Ampere"):
        audit(cfg.start(), replace(g, e=tuple((x + 1, y) for x, y in g.e)), 2 * D**2)


def test_root() -> None:
    g = config().start().step()
    data = [0x52500002, 4, 4, 0, 14, 3, 0, 0, 1, 1, D]
    for i in range(16):
        for z in ((1, 0), g.cfg.pulse[i], g.e[i], g.v[i], *g.psi[i].psi):
            data.extend(z)
        data.append(g.b[i])
    raw = bytearray()
    for v in data:
        body = abs(v).to_bytes((v.bit_length() + 7) // 8, "little")
        raw.extend(pack("<?I", v < 0, len(body)) + body)
    expected = blake2b(raw, digest_size=32, person=b"st-rphase-wave02").digest()
    assert g.state_root() == expected == config().start().step().state_root()
    assert replace(g, b=tuple(-x for x in g.b)).state_root() != expected


def test_unrounded_angle_audit() -> None:
    src = config().start()
    g = src.step()
    w = ((g.v[0][0] + 1, g.v[0][1]),) + g.v[1:]
    with pytest.raises(ValueError, match="unrounded kick"):
        audit(src, replace(g, v=w), 2 * D**2)
