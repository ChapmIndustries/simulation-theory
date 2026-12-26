"""VA contract examples, mutation controls and independent small-box checks."""

import hashlib
import math
import struct
from array import array
from fractions import Fraction
from random import Random

import pytest

from simtheory.contracts import lattice_em as em
from simtheory.contracts import lattice_em_magnetized as mag

M = em.MASS
# Post-run regression vector. The registration fixes the physics gates.
TRANSCRIPT = "7cfeee22dfba84fdf87f5e2d0201b1c238f02fad72588b922b010676d8e15ca2"


def uniform(bz0=M // 4, circuit=mag.FREE, amplitude=20, density=M // 4):
    s = mag.MagnetizedState.vacuum(4, 3, bz0=bz0, circuit=circuit)
    for j in range(3):
        s.pos[j] = [density] * 4
        s.neg[j] = [density] * 4
        s.px[j] = [amplitude] * 4
    return s


def test_electron_handedness():
    s = uniform()
    t = s.step()
    assert (t.px[0][0], t.py[0][0], t.scale[0][0]) == (12, 16, 1), "electron turn"
    assert (t.ex[0][0], t.ey[0][0]) == (3, 4)
    assert mag.audit_block(s, t).delta == 0


@pytest.mark.parametrize("factor", [-1, 0], ids=["flip-v-cross-B", "drop-rotation"])
def test_mutants_fail_signed_witness(monkeypatch, factor):
    original = mag.push

    def mutant(p, ex, ey, nx, ny, b8):
        return original(p, ex, ey, nx, ny, factor * b8)

    monkeypatch.setattr(mag, "push", mutant)
    with pytest.raises(AssertionError, match="electron turn"):
        test_electron_handedness()
    s = uniform()
    t = s.step()
    assert t.token_totals() == s.token_totals() and t.gauss_residuals() == s.gauss_residuals()
    assert t.px[0][0] ** 2 + t.py[0][0] ** 2 == 400
    with pytest.raises(ValueError, match="Lorentz"):
        mag.audit_block(s, t)


def test_upper_hybrid_exact_cycle():
    s = uniform(circuit=mag.RETURN_Y, amplitude=40)
    start = s.copy()
    for x, y, e in [(24, 32, 6), (-16, 36, 2), (-40, 8, -8), (-24, -24, -14), (16, -28, -10), (40, 0, 0)]:
        t = s.step()
        assert (t.px[0][0], t.py[0][0], t.scale[0][0], t.ex[0][0], t.ey[0][0]) == (x, y, 1, e, 0)
        assert mag.audit_block(s, t).delta == 0
        s = t
    assert s.grids() == start.grids()
    assert start.state_root().hex() == "546d7225e2608c38ca318c35536c099794ae34c86573d676b14b36c7e6243b52"
    assert s.state_root().hex() == "dfc407d72e5b26c730c8bf08912c0a489d7c2e8990987e6943ca23873a0a1e87"


def test_signed_quarter_turn_and_zero_guide_cancellation():
    s = uniform(M // 2, mag.RETURN_XY, 13)
    for p in [(0, 13), (-13, 0), (0, -13), (13, 0)]:
        t = s.step()
        assert (t.px[0][0], t.py[0][0]) == p
        assert mag.audit_block(s, t).delta == 0
        s = t
    s.bz = [[-s.bz0] * 4 for _ in range(3)]
    assert s.step().grids() == s.grids()


def test_dynamic_b_includes_new_faraday_value_and_wrap():
    # Only Q_left of (0,0) is nonzero among samples there. A unit (+y)
    # electric difference of 4 at x=3 gives B'[3,0]=+1 and B'[2,0]=-1.
    s = uniform(0, amplitude=1)
    s.ey[0][3] = 4
    t = s.step()
    assert t.bz[0] == [0, 0, -1, 1]
    d = 4 * M
    assert (t.px[0][0], t.py[0][0], t.scale[0][0]) == (d * d - 1, 2 * d, d * d + 1)
    mag.audit_block(s, t)


def test_push_exact_inverse_and_local_norm():
    rng = Random(454004)
    for _ in range(200):
        x, y, q = rng.randrange(-99, 99), rng.randrange(-99, 99), 101
        if not x and not y:
            q = 1
        ex, ey, b = rng.randrange(-20, 20), rng.randrange(-20, 20), rng.randrange(-8 * M, 8 * M)
        nx, ny = rng.randrange(1, M + 1), rng.randrange(1, M + 1)
        a, c, r = mag.push((x, y, q), ex, ey, nx, ny, b)
        assert mag.push((a, c, r), -ex, -ey, nx, ny, -b) == (x, y, q)
        assert (nx * (2 * a + r * ex) ** 2 + ny * (2 * c + r * ey) ** 2) * q * q == (
            nx * (2 * x - q * ex) ** 2 + ny * (2 * y - q * ey) ** 2
        ) * r * r


def test_flat_zero_b_reduces_to_plasma_with_hole_and_even_ties():
    old = em.EMState.vacuum(5, 3, em.RULESET_PLASMA)
    s = mag.MagnetizedState.vacuum(5, 3)
    for box in (s, old):
        box.pos = [[M // 2] * 5 for _ in range(3)]
        box.neg = [[M // 2] * 5 for _ in range(3)]
        box.px[0] = [1, 3, -1, -3, 5]
        box.pos[1][2] = 0
        box.ex[2] = [4] * 5
        box.ex[1] = [4] * 5
        box.ex[0] = [4] * 5
    t = s.step()
    assert t.grids()[:7] == old.step().grids()
    assert t.scale == s.scale and t.state_root() != old.step().state_root()
    mag.audit_block(s, t)


def test_clipped_old_donor_and_no_respending():
    s = mag.MagnetizedState.vacuum(3, 3)
    s.pos = [[M] * 3 for _ in range(3)]
    s.neg[1][1] = 5
    s.px[1][1], s.py[1][1], s.px[1][0], s.py[0][1] = 2, 2, -2, -2
    s.px[1][2] = 7
    t = s.step()
    assert t.neg == [[0, 0, 0], [1, 0, 2], [0, 2, 0]]
    assert (t.ex[1][1], t.ey[1][1], t.ex[1][0], t.ey[0][1], t.ex[1][2]) == (2, 2, -1, 0, 0)
    a = mag.audit_block(s, t)
    assert a.capped == 3 and a.flux != 0


def test_return_rejects_open_current_and_books_work():
    s = uniform(0, mag.RETURN_Y, 0, M)
    s.py[0][0] = 3
    with pytest.raises(ValueError, match="return"):
        s.step()
    s.py = [[3] * 4 for _ in range(3)]
    s.ey = [[1] * 4 for _ in range(3)]
    t = s.step()
    a = mag.audit_block(s, t)
    assert a.circuit == a.delta == -48 * M


def test_codec_independent_and_input_purity():
    s = uniform(-5, mag.RETURN_XY, -(1 << 91))
    s.scale[0][0] = 3
    # Only codec and deep-copy tests on the nonuniform scale.
    root = _reference_root(s)
    assert s.state_root() == root
    for attr, value in [("bz0", 0), ("circuit", mag.FREE), ("tick", 1)]:
        changed = s.copy()
        setattr(changed, attr, value)
        assert changed.state_root() != root
    s.copy().scale[0][0] = 1
    assert s.state_root() == root
    s = uniform()
    original = s.copy()
    assert s.step() == s.step() and s == original
    assert all(type(v) is int for g in s.step().grids() for row in g for v in row)


@pytest.mark.parametrize(
    "attr,value", [("bz0", 2**63), ("bz0", False), ("tick", -1), ("ruleset", em.RULESET_PLASMA), ("circuit", 1)]
)
def test_reject_headers(attr, value):
    s = uniform()
    setattr(s, attr, value)
    with pytest.raises((TypeError, ValueError, OverflowError)):
        s.step()


@pytest.mark.parametrize(
    "name,value",
    [
        ("neg", -1),
        ("pos", M + 1),
        ("pos", 0),
        ("scale", 0),
        ("scale", 2),
        ("scale", -1),
        ("ex", 2**63),
        ("py", True),
        ("px", 1.0),
    ],
)
def test_reject_grid(name, value):
    s = uniform()
    getattr(s, name)[0][0] = value
    with pytest.raises((TypeError, ValueError, OverflowError)):
        s.state_root()


def test_atomic_overflow():
    s = uniform(0, amplitude=0, density=0)
    s.bz[0][0], s.bz[2][0] = (1 << 63) - 1, -1
    r = s.state_root()
    with pytest.raises(OverflowError):
        s.step()
    assert r == s.state_root()
    s = uniform()
    s.tick = 2**64 - 1
    with pytest.raises((ValueError, OverflowError)):
        s.step()


def test_invalid_receipts_even_if_gauss_and_totals_match():
    s = uniform()
    for plane in ("px", "py", "bz", "ex", "ey"):
        t = s.step()
        setattr(t, plane, [[v + 1 for v in row] for row in getattr(t, plane)])
        assert t.gauss_residuals() == s.gauss_residuals() and t.token_totals() == s.token_totals()
        with pytest.raises(ValueError):
            mag.audit_block(s, t)


def test_registration_and_estimators():
    from experiments import lattice_em_magnetized as va

    assert hashlib.sha256(va.PLAN.read_bytes()).hexdigest() == va.PLAN_SHA256
    assert va.cyclotron([1, -1j, -1, 1j, 1]) == pytest.approx(-1.5707963267948966)
    with pytest.raises((ValueError, RuntimeError)):
        va.circular([1j] * 30)
    with pytest.raises((ValueError, RuntimeError)):
        va.upper_hybrid([1] * 30)


def _reference_root(s):
    buf = bytearray(struct.pack("<4QqQ", 0x454D0004, s.width, s.height, s.tick, s.bz0, s.circuit))
    for g in (s.ex, s.ey, s.bz, s.pos, s.neg):
        for row in g:
            buf.extend(struct.pack(f"<{s.width}q", *row))
    for g in (s.px, s.py, s.scale):
        for row in g:
            for v in row:
                raw = abs(v).to_bytes((abs(v).bit_length() + 7) // 8, "little")
                buf.extend(struct.pack("<BI", v < 0, len(raw)) + raw)
    return hashlib.blake2b(buf, digest_size=32, person=b"st-em-root").digest()


def _reference_step(s):
    """Fraction midpoint solve, sorted requests and a separate update of the fields."""
    mass, w, h, guide = 1 << 32, s.width, s.height, s.bz0
    sites = [(i, j) for j in range(h) for i in range(w)]
    clipped = False
    field, q, requests = {}, {}, []
    left = {(i, j): s.neg[j][i] for i, j in sites}
    counts = left.copy()
    for i, j in sites:
        curl = s.ey[j][(i + 1) % w] - s.ey[j][i] + s.ex[j][i] - s.ex[(j + 1) % h][i]
        field[i, j] = s.bz[j][i] - round(Fraction(curl, 4))
        q[i, j] = field[i, j] + s.bz[j][i]

    t = s.copy()
    t.tick += 1
    for i, j in sites:
        right, up = (i + 1) % w, (j + 1) % h
        nx = min(s.pos[j][i], s.pos[j][right])
        ny = min(s.pos[j][i], s.pos[up][i])
        local_b = 8 * guide + 2 * q[i, j] + q[(i - 1) % w, j] + q[i, (j - 1) % h]
        g = Fraction(min(nx, ny) * local_b, 4 * mass)
        a, b = g / (nx or 1), g / (ny or 1)
        x, y = (Fraction(p[j][i], s.scale[j][i]) for p in (s.px, s.py))
        u = x - Fraction(s.ex[j][i] if nx else 0, 2)
        v = y - Fraction(s.ey[j][i] if ny else 0, 2)
        mx = (u - a * v) / (1 + a * b)
        my = v + b * mx
        px, py = 2 * mx - x, 2 * my - y
        d = math.lcm(px.denominator, py.denominator)
        t.px[j][i] = int(d * px)
        t.py[j][i] = int(d * py)
        t.scale[j][i] = d
        t.bz[j][i] = field[i, j]
        for axis, end, wanted in ((0, (right, j), nx * px), (1, (i, up), ny * py)):
            n = round(wanted / mass)
            donor, dest = ((i, j), end) if n >= 0 else (end, (i, j))
            requests.append((donor, axis + 2 * (n < 0), dest, (i, j), n))

    flux = {}
    for donor, direction, dest, tail, n in sorted(requests):
        sent = min(abs(n), left[donor])
        clipped |= sent != abs(n)
        left[donor] -= sent
        counts[donor] -= sent
        counts[dest] += sent
        flux[tail, direction % 2] = sent if n >= 0 else -sent
    for i, j in sites:
        t.neg[j][i] = counts[i, j]
        fx, fy = flux[(i, j), 0], flux[(i, j), 1]
        if s.circuit == 3:
            assert fx == flux[((i - 1) % w, j), 0]
            fx = 0
        if s.circuit in (2, 3):
            assert fy == flux[(i, (j - 1) % h), 1]
            fy = 0
        t.ex[j][i] = s.ex[j][i] + field[i, j] - field[i, (j - 1) % h] + fx
        t.ey[j][i] = s.ey[j][i] + field[(i - 1) % w, j] - field[i, j] + fy
    return t, clipped


def test_fraction_midpoints_and_sorted_donor_requests():
    """Independent free-box oracle, including depleted donors and insulating edges."""
    rng = Random(0x454D0004)
    mass, w, h = 1 << 32, 5, 4
    sites = [(i, j) for j in range(h) for i in range(w)]
    for guide in (0, -mass // 7, mass // 5):
        s = mag.MagnetizedState.vacuum(w, h, bz0=guide)
        for i, j in sites:
            s.pos[j][i] = rng.randrange(1, mass) if i or j else 0
            s.neg[j][i] = rng.randrange(10)
            for plane in (s.bz, s.ex, s.ey):
                plane[j][i] = rng.randrange(-mass, mass)
        for i, j in sites:
            if s.pos[j][i] and s.pos[j][(i + 1) % w]:
                s.px[j][i] = rng.randrange(-mass, mass)
            if s.pos[j][i] and s.pos[(j + 1) % h][i]:
                s.py[j][i] = rng.randrange(-mass, mass)

        clipped = False
        for _ in range(4):
            t = s.step()
            expected, limited = _reference_step(s)
            clipped |= limited
            assert t == expected
            assert t.state_root() == _reference_root(expected)
            mag.audit_block(s, t)
            s = t
        assert clipped


def test_reject_buffer_rows_before_copying():
    s = mag.MagnetizedState.vacuum(3, 3)
    s.ey[0][1] = 4
    view = memoryview(array("q", [0, 0, 0]))
    s.bz = [view, [0, 0, 0], [0, 0, 0]]  # type: ignore[list-item]
    with pytest.raises(TypeError):
        s.step()
    assert list(view) == [0, 0, 0]


def test_canonical_scale_limit_rejects_without_truncation():
    s = uniform(amplitude=1)
    s.scale[0][0] = 1 << (mag.MAX_BITS - 1)
    old = s.state_root()
    # The 3/5,4/5 rotation multiplies this power-of-two scale by five.
    with pytest.raises(OverflowError, match="momentum codec"):
        s.step()
    assert s.state_root() == old
    s.scale[0][0] *= 2
    with pytest.raises(OverflowError, match="momentum codec"):
        s.state_root()


def test_periodic_four_link_cone():
    n = 13
    a = mag.MagnetizedState.vacuum(n, n, bz0=M // 7)
    a.pos = [[M // 2] * n for _ in range(n)]
    a.neg = [[3] * n for _ in range(n)]
    a.py = [[-10] * n for _ in range(n)]
    b = a.copy()
    b.ey[0][0] = 1 << 24
    t, u = a.step(), b.step()
    mag.audit_block(a, t)
    mag.audit_block(b, u)
    assert t.px[0][-1] != u.px[0][-1] or t.scale[0][-1] != u.scale[0][-1]
    for i in range(n):
        for j in range(n):
            if min(i, n - i) + min(j, n - j) > 4:
                assert all(g[j][i] == h[j][i] for g, h in zip(t.grids(), u.grids(), strict=True))


def test_registered_runs_and_root_transcript(capsys):
    from experiments import lattice_em_magnetized as va

    va.main()
    output = capsys.readouterr().out
    assert "PASS 16 rows, 3597 blocks" in output
    assert TRANSCRIPT in output


def test_four_links_are_necessary_under_contention():
    s = mag.MagnetizedState.vacuum(7, 7)
    s.pos = [[M] * 7 for _ in range(7)]
    s.neg[1][0] = 1
    s.py[0][0] = -1
    s.py[1][-1] = M
    # From (-2,2) via B'(-2,1), request at (-1,1), donor (0,1),
    # to (0,0). A new -x request takes priority over the -y request.
    for field, expected in [(0, (-1, 1, 0)), (16, (0, 0, 1))]:
        s.ex[2][-2] = field
        t = s.step()
        assert (t.ey[0][0], t.neg[0][0], t.neg[1][-1]) == expected
        mag.audit_block(s, t)


def test_reference_transcript_from_same_geneses():
    """Use only scenario setup and container copies from production, no step or root calls."""
    from experiments import lattice_em_magnetized as va

    h = hashlib.sha256()
    cases = [(va.launch(*row), 256) for row in va.ROWS]
    cases.extend([(va.stress("D1"), 12), (va.stress("D2"), 1)])
    for s, steps in cases:
        h.update(_reference_root(s))
        for _ in range(steps):
            s, _clipped = _reference_step(s)
            h.update(_reference_root(s))
    print(f"reference transcript SHA-256 {h.hexdigest()}")
    assert h.hexdigest() == TRANSCRIPT
