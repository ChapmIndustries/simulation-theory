"""Exact contract witnesses for XB-3. See also the independent 16-site oracle."""

from dataclasses import replace
from hashlib import blake2b
from struct import pack
from typing import Any

import pytest

from simtheory.contracts.rational_phase_walk import (
    FEEDBACK_OFF,
    FULL,
    PHASE_OFF,
    Orbit,
    RationalPhaseWalk,
    balance,
    encode,
    link,
    nearest_even,
    tick_cap,
)

Q = 2**30
start = RationalPhaseWalk.start


def test_rounding() -> None:
    assert [nearest_even(n, 2) for n in range(-7, 8, 2)] == [-4, -2, -2, 0, 0, 2, 2, 4]
    huge = 1 << 4096
    for sign in (-1, 1):
        assert nearest_even(sign * (huge + 1), 2 * huge) == sign
        assert nearest_even(sign * (huge - 1), 2 * huge) == 0
    with pytest.raises(ValueError):
        nearest_even(1, 0)


def test_unit_circle() -> None:
    for q in (Q, 2 * Q):
        for a in (0, 1, 3217, q // 256):
            b, c, d = link(q, a)
            assert (b, c, d) == (4 * q * q - a * a, 4 * q * a, 4 * q * q + a * a)
            assert link(q, -a) == (b, -c, d)
            assert b * b + c * c == d * d


def test_angle_guard() -> None:
    w = start(1).step()
    for sign in (-1, 1):
        with pytest.raises(ValueError, match="outside pilot"):
            link(Q, sign * (Q // 256 + 1))
        # Synthetic local checkpoint at the last bin, with an outward next kick.
        edge = replace(w, U=-sign * w.U, V=sign * 904 * w.B // 256)
        with pytest.raises(ValueError, match="outside pilot"):
            edge.step()
        with pytest.raises(ValueError, match="unreachable"):
            replace(w, V=sign * 904 * w.B // 255)


def test_first_kicks() -> None:
    for q, p, a in ((Q, 17, -3217), (2 * Q, 17, -6434), (Q, 18, -1608)):
        b, c, d = 4 * q * q - a * a, 4 * q * a, 4 * q * q + a * a
        w = start(3, q, p).step()
        assert (w.L, w.U, w.V) == (d, 2 * d * d, -710 * d * d)
        assert w.site(0, 0) == ((c - b, -b - c), (c - b, b + c), (b + c, b - c), (b + c, c - b))
        assert w.current == (0, 0)
        w = w.step()
        assert w.current[0] * 64 * d * d == -9 * b * c * w.B > 0


def test_balance_signs() -> None:
    balance(-6, 7, -2, 3, -4)
    with pytest.raises(ValueError, match="local balance"):
        balance(-5, 7, -2, 3, -4)


def test_charge_and_work() -> None:
    for s in (1, 2, 3):
        w = start(s, Q, 18)
        for _ in range(12):
            before, w = w, w.step()
            f, r = divmod(w.B, before.B)
            j, y = w.current
            assert r == 0 and f * before.rho == w.rho == -w.background == s * s * w.B // 64
            e, n, west, south = w.site(0, 0)
            dx = sum(v * v for v in e) - sum(v * v for v in west)
            dy = sum(v * v for v in n) - sum(v * v for v in south)
            assert (j, y) == (1024 * s * s * dx, 1024 * s * s * dy)
            assert j == -y == f * before.U - w.U
            assert w.W - f * f * before.W == (f * before.U + w.U) * j
            assert w.I == -j == f * (before.I + before.current[0]) - j
            assert sum(w.orbit.weights) == 4 * (1 << w.t) * w.L**2


def test_controls() -> None:
    live, probe, silent = (start(2, mode=m) for m in (FULL, FEEDBACK_OFF, PHASE_OFF))
    for _ in range(4):
        live, probe, silent = live.step(), probe.step(), silent.step()
        assert probe.U << 17 == probe.B and silent.U << 17 == silent.B
        assert probe.W == silent.W == silent.V == silent.current[0] == 0
        assert probe.V < 0 and silent.L == 1 << (62 * silent.t)
    assert probe.current[0] != 0 and live.U << 17 != live.B
    assert live.current[0] * probe.B != probe.current[0] * live.B


@pytest.mark.parametrize("args", [(0,), (4,), (1, Q + 1), (1, 2 * Q, 18), (1, Q, 17, 3)])
def test_bad_parameters(args: tuple[int, ...]) -> None:
    with pytest.raises(ValueError):
        start(*args)


def test_integer_domain() -> None:
    for bad in (True, 1.0, "1"):
        value: Any = bad
        with pytest.raises(TypeError):
            start(value)
        with pytest.raises(TypeError):
            Orbit(((value, 0), (0, -1), (1, 0), (0, -1)))
        with pytest.raises(TypeError):
            encode(value)


def test_checkpoints() -> None:
    w = start(2)
    with pytest.raises(ValueError, match="injection"):
        replace(w, U=-1)
    with pytest.raises(ValueError, match="reflection"):
        replace(w.step(), orbit=w.orbit)
    with pytest.raises(ValueError, match="norm"):
        replace(w.step().step(), orbit=w.orbit)
    a = w.step().step()
    for key in ("W", "I"):
        with pytest.raises(ValueError):
            replace(a, **{key: getattr(a, key) + 1})
    with pytest.raises(ValueError, match="denominator length"):
        replace(a, L=-a.L)
    with pytest.raises(ValueError, match="denominator envelope"):
        replace(a, L=3 << 123)
    with pytest.raises(ValueError, match="control field"):
        replace(a, mode=FEEDBACK_OFF)


def test_storage_cap() -> None:
    assert (tick_cap(Q), tick_cap(2 * Q)) == (1057, 1024)
    # Exact phase-off solution at t=1024 (multiple of the eight-tick spinor period).
    den = 1 << 65536
    m = den << 512
    orbit = Orbit(((m, 0), (0, -m), (m, 0), (0, -m)))
    w = RationalPhaseWalk(1, 2 * Q, 17, PHASE_OFF, 1024, den, m * m, 0, 0, 0, orbit)
    with pytest.raises(ValueError, match="tick budget"):
        w.step()
    with pytest.raises(ValueError, match="tick budget"):
        replace(w, t=1025)


def test_root_and_replay() -> None:
    assert encode(0) == bytes(5) and encode(-256) == bytes.fromhex("01020000000001")
    w, copy = start(3), start(3)
    assert w.state_root().hex() == "df42fc81645b9648019a8cda9939577a61b6896c5f69cb8612d8b6c8fa009a85"
    assert len({start(3, mode=m).state_root() for m in range(3)}) == 3
    for t in range(12):
        parameters = (0x52500001, 4, 4, 355, 904, 256, 65544, 3, Q, 17, 0, 9, 256, -9, 64, 4, 64)
        snapshot = (t, t, w.L, w.U, w.V, w.W, w.I, *(v for pair in w.site(0, 0) for v in pair))
        data = bytearray()
        for v in parameters + snapshot:
            raw = abs(v).to_bytes((abs(v).bit_length() + 7) // 8, "little")
            data.extend(pack("<?I", v < 0, len(raw)) + raw)
        assert w == copy and w is not copy
        assert w.state_root() == copy.state_root() == blake2b(data, digest_size=32, person=b"st-rphase-v01").digest()
        w, copy = w.step(), copy.step()
