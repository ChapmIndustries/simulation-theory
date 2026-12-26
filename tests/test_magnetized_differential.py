"""WC differential replay. From the repository root run

    PYTHONPATH=src python3 -m pytest -q -s tests/test_magnetized_differential.py

The project and reference share initial values only. They never exchange
successors. Each random case has its own integer seed and no retry loop.
"""

from copy import deepcopy
from dataclasses import replace
from hashlib import sha256
from math import gcd
from pathlib import Path
from random import Random

import pytest

from impl import lattice_em_magnetized_ref as ref
from simtheory.contracts import lattice_em_magnetized as project

M = 2**32
FREE, Y, XY = 0, 2, 3
REG = Path(__file__).resolve().parents[1] / "runs/2026-12-25_magnetized_plasma_REGISTRATION.md"
REG_SHA = "c60179eab047fe434b095cdb10d3919d34d4507a1b3f4d4c62d56e8ac6942755"
# Separate, project-only reconstruction from the registration after engine freeze.
ROW_MANIFEST = "206271e1932c4643992339d46d6c647d46d5ceea583d4ce7512b6a0acb5e0f59"
SEED = 0x57435F2026122500
COUNT = 192
KINDS = ("uneven", "scarce", "sparse", "ties", "short_y", "short_xy", "uniform", "wide")
HEAD = ("width", "height", "tick", "bz0", "circuit")
PLANES = ("ex", "ey", "bz", "pos", "neg", "px", "py", "scale")


def _peer(s):
    """Construct disjoint lists, without asking the project to normalize anything."""
    return project.MagnetizedState(**{key: deepcopy(getattr(s, key)) for key in HEAD + PLANES})


def _compare(a, b, label):
    ra, rb = a.state_root(), b.state_root()
    where = f"{label}, tick {a.tick}, ref {ra.hex()}, project {rb.hex()}"
    assert len(ra) == len(rb) == 32, where
    for key in HEAD:
        assert getattr(a, key) == getattr(b, key), f"{where}, header {key}"
    for key in PLANES:
        left, right = getattr(a, key), getattr(b, key)
        if left != right:
            i, j = next((i, j) for i, j in a.sites() if left[j][i] != right[j][i])
            pytest.fail(f"{where}, {key}[{j}][{i}]")
    assert ra == rb, f"{where}, codec only"
    return ra


def _walk(label, initial, steps):
    """Emit (state, root, project audit) for every checkpoint including genesis."""
    a, b = initial, _peer(initial)
    root = _compare(a, b, label)
    h = ref.shadow(a)
    yield a, root, None
    for _ in range(steps):
        x, y = a.step(), b.step()
        assert a.state_root() == b.state_root() == root, f"{label}, mutated predecessor"
        root = _compare(x, y, label)
        ref.audit_block(a, x)
        audit = project.audit_block(b, y)
        after = ref.shadow(x)
        terms = ref.defects(a, x)
        assert after - h == sum(terms), (label, x.tick, "reference balance")
        assert (h, after) == (audit.before, audit.after), (label, x.tick, "shadow")
        assert terms == (audit.faraday, audit.flux, audit.circuit), (label, x.tick, "defects")
        a, b, h = x, y, after
        yield a, root, audit


def _fill(s, **values):
    for key, value in values.items():
        for row in getattr(s, key):
            row[:] = [value] * s.width
    return s


def _uniform(w, h, n, guide, circuit, x, **kw):
    return _fill(ref.MagnetizedState.vacuum(w, h, guide, circuit), pos=n, neg=n, px=x, **kw)


# (signed eighths of t, sixteenths of u). C4 uses dynamic B instead of the guide.
UNIFORM = {
    "C1": (1, 4), "C2": (2, 4), "C3": (-2, 4), "C4": (4, 4), "C5": (8, 4),
    "U1": (0, 4), "U2": (1, 1), "U3": (2, 4), "U4": (-2, 4),
    "U5": (2, 8), "U6": (4, 16), "U7": (4, 4), "F1": (2, 4), "F2": (-4, 8),
}


def _registered(row):
    if row in UNIFORM:
        t8, u16 = UNIFORM[row]
        guide = t8 * M // 16
        amp = 40 * 2**20 if row == "U7" else 2**26
        circuit = {"C": XY, "U": Y, "F": FREE}[row[0]]
        return _uniform(4, 3, u16 * M // 16, 0 if row == "C4" else guide,
                        circuit, amp, bz=M // 4 if row == "C4" else 0), 256
    if row == "D1":
        a = ref.MagnetizedState.vacuum(5, 4)
        for i, j in a.sites():
            k = i + 5 * j
            a.pos[j][i] = (2 + k % 3) * 2**28
            a.ex[j][i] = (k % 5 - 2) * 100003
            a.ey[j][i] = (k % 7 - 3) * 131071
            a.bz[j][i] = (k % 9 - 4) * 2**23
            a.px[j][i] = (k % 4 - 2) * 700001
            a.py[j][i] = (k % 6 - 3) * 900001
        for i, j in a.sites():
            a.neg[j][i] = (a.pos[j][i] - a.ex[j][i] + a.ex[j][i - 1]
                           - a.ey[j][i] + a.ey[j - 1][i])
        return a, 12
    assert row == "D2"
    a = _fill(ref.MagnetizedState.vacuum(3, 3), pos=M)
    a.neg[1][1] = 5
    a.px[1][1] = a.py[1][1] = 2
    a.px[1][0] = a.py[0][1] = -2
    return a, 1


def test_registered_rows():
    assert sha256(REG.read_bytes()).hexdigest() == REG_SHA
    records = []
    compared = 0
    for label in (*UNIFORM, "D1", "D2"):
        initial, steps = _registered(label)
        digest, h0 = sha256(), ref.shadow(initial)
        bent = caps = 0
        maxbits = 1
        for a, root, audit in _walk(label, initial, steps):
            digest.update(root)
            compared += 1
            maxbits = max(maxbits, max(q.bit_length() for row in a.scale for q in row))
            if audit is None:
                continue
            caps += audit.capped
            bent += audit.bent
            if label in UNIFORM:
                for name in PLANES:
                    g = getattr(a, name)
                    assert all(v == g[0][0] for row in g for v in row)
                assert (a.neg, a.bz) == (initial.neg, initial.bz)
                assert audit.circuit == 0 and abs(audit.after - h0) * 20000 <= h0
                if label[0] in "CU":
                    assert a.ey == initial.ey
                if label[0] == "C":
                    assert a.ex == initial.ex
                if label[0] == "C" or label == "U7":
                    assert audit.after == h0
                if label == "U7" and a.tick <= 6:
                    unit = (6, -4, -10, -6, 4, 10)[a.tick - 1]
                    assert a.px[0][0] == unit * (4 * 2**20) * a.scale[0][0]
                if (label, a.tick) in (("C5", 4), ("U7", 6)):
                    assert all(getattr(a, n) == getattr(initial, n) for n in PLANES)
            elif label == "D1":
                assert all(a.gauss(i, j) == 0 for i, j in a.sites())
            else:
                assert a.neg == [[0, 0, 0], [1, 0, 2], [0, 2, 0]]
                assert (a.ex[1][1], a.ey[1][1], a.ex[1][0], a.ey[0][1]) == (2, 2, -1, 0)
        assert a.tick == steps
        assert caps == (2 if label == "D2" else 0)
        if label == "D1":
            assert bent > 0 and a.bz != initial.bz
        line = f"{label} {root.hex()} {digest.hexdigest()}\n"
        print(f"REG {steps} {caps} {maxbits} {line}", end="")
        records.append(line)
    assert (len(records), compared) == (16, 3613)
    assert sha256("".join(records).encode("ascii")).hexdigest() == ROW_MANIFEST


def _primitive(x, y, q):
    d = gcd(x, y, q)
    return x // d, y // d, q // d


def _random_box(kind, seed):
    r = Random(seed)
    w, h = r.randint(3, 7), r.randint(3, 6)
    guide, tick = r.randint(-M, M), r.getrandbits(63)
    circuit = {"short_y": Y, "short_xy": XY}.get(kind, FREE)
    if kind == "uniform":
        circuit = (FREE, Y, XY)[seed % 3]
    if kind in ("scarce", "ties"):
        guide = 0
    if kind == "wide":
        tick = 2**64 - 4
        guide = r.choice([-2**63, 2**63 - 1])
    a = replace(ref.MagnetizedState.vacuum(w, h, guide, circuit), tick=tick)
    if kind == "uniform":
        x, y, q = _primitive(r.randint(-M, M), r.randint(-M, M), r.randint(1, 103))
        n = r.randint(1, M)
        return _fill(a, pos=n, neg=n, px=x, py=y, scale=q, bz=r.randint(-M, M),
                     ex=r.randint(-999, 999), ey=r.randint(-999, 999))
    if kind == "short_xy":
        # Zero total B. Independent circulating rows and columns, nonzero initial E.
        _fill(a, pos=M, neg=M, bz=-guide, ex=r.randint(1, 5), ey=r.randint(-5, -1))
        rows = [r.randint(-500, 500) for _ in range(h)]
        columns = [r.randint(-500, 500) for _ in range(w)]
        for i, j in a.sites():
            a.px[j][i], a.py[j][i] = rows[j], columns[i]
        return a
    if kind == "scarce":
        _fill(a, pos=M)
        for i, j in a.sites():
            a.neg[j][i] = r.randrange(8)
            a.px[j][i], a.py[j][i] = r.randint(-16, 16), r.randint(-16, 16)
        i, j = r.randrange(w), r.randrange(h)
        a.neg[j][i] = r.randint(1, 7)
        a.px[j][i] = a.py[j][i] = 2
        a.px[j][i - 1] = a.py[j - 1][i] = -2
        return a
    if kind == "ties":
        _fill(a, pos=M // 2, neg=M // 2)
        for i, j in a.sites():
            a.px[j][i], a.py[j][i] = 2 * r.randrange(-30, 30) + 1, 2 * r.randrange(-30, 30) + 1
        return a

    for i, j in a.sites():
        n = r.choice([1, M, r.randint(1, M)])
        a.pos[j][i] = 0 if kind == "sparse" and r.randrange(3) == 0 else n
        a.neg[j][i] = r.choice([0, r.randrange(30), r.randrange(2 * M)])
        for field in (a.ex, a.ey, a.bz):
            field[j][i] = r.randint(-2**26, 2**26)
    if kind == "sparse":
        a.pos[0][0], a.pos[0][1], a.pos[1][0] = M, 0, M
    for i, j in a.sites():
        nx = min(a.pos[j][i], a.pos[j][(i + 1) % w])
        ny = min(a.pos[j][i], a.pos[(j + 1) % h][i])
        if kind == "wide":
            x, y, q = r.getrandbits(384), -r.getrandbits(513), r.getrandbits(191) + 1
        else:
            x, y, q = r.randint(-2 * M, 2 * M), r.randint(-2 * M, 2 * M), r.randint(1, 97)
        a.px[j][i], a.py[j][i], a.scale[j][i] = _primitive(x if nx else 0, y if ny else 0, q)
    if kind == "short_y":
        # Translational symmetry along y survives caps and nonzero curls.
        for key in PLANES:
            g = getattr(a, key)
            for j in range(1, h):
                g[j] = g[0][:]
    return a


@pytest.mark.parametrize("kind", KINDS)
def test_random(kind):
    first = SEED + COUNT * KINDS.index(kind)
    digest = sha256()
    roots = caps = 0
    for seed in range(first, first + COUNT):
        label = f"{kind} seed={seed:#x}"
        try:
            for _, root, audit in _walk(label, _random_box(kind, seed), 3):
                roots += 1
                digest.update(root)
                if audit is not None:
                    caps += audit.capped
        except Exception as exc:
            exc.add_note(label)
            raise
    assert roots == 4 * COUNT
    print(f"RAND {kind} {first:#x} {COUNT} {roots} {caps} {digest.hexdigest()}")


def _one(a):
    return list(_walk("directed", a, 1))[-1][0]


def test_contract_examples_and_handedness():
    a = _uniform(4, 3, M // 4, M // 4, FREE, 20)
    b = _one(a)
    for i, j in b.sites():
        assert (b.px[j][i], b.py[j][i], b.scale[j][i], b.ex[j][i], b.ey[j][i]) == (12, 16, 1, 3, 4)
    # Valid wrong-law states: change guide during proposal only, then restore
    # the committed guide. Norm, Gauss, arrivals and Ampere still agree.
    for engine, s in ((ref, a), (project, _peer(a))):
        for guide in (-M // 4, 0):
            fake = replace(replace(s, bz0=guide).step(), bz0=s.bz0)
            assert fake.px[0][0]**2 + fake.py[0][0]**2 == 400
            assert fake.state_root() != b.state_root()
            with pytest.raises(ValueError, match="signed push|Lorentz"):
                engine.audit_block(s, fake)
    cycle = _uniform(4, 3, M // 4, M // 4, Y, 40)
    rows = [(40, 0, 0), (24, 32, 6), (-16, 36, 2), (-40, 8, -8),
            (-24, -24, -14), (16, -28, -10), (40, 0, 0)]
    for t, root, _ in _walk("six-cycle", cycle, 6):
        assert ref.shadow(t) == 4800 * M
        for i, j in t.sites():
            assert (t.px[j][i], t.py[j][i], t.ex[j][i]) == rows[t.tick]
            assert (t.scale[j][i], t.ey[j][i]) == (1, 0)
        if t.tick == 0:
            assert root.hex() == "546d7225e2608c38ca318c35536c099794ae34c86573d676b14b36c7e6243b52"
        if t.tick == 6:
            assert root.hex() == "dfc407d72e5b26c730c8bf08912c0a489d7c2e8990987e6943ca23873a0a1e87"


def test_radius_four_and_old_budget():
    a = _fill(ref.MagnetizedState.vacuum(7, 7), pos=M)
    a.neg[1][0], a.py[0][0], a.py[1][-1] = 1, -1, M
    assert _one(a).neg[0][0] == 1
    a.ex[2][-2] = 8
    assert _one(a).neg[0][0] == 0
    a = _fill(ref.MagnetizedState.vacuum(5, 5), pos=M)
    a.px[0][0], a.py[0][0], a.px[0][-1], a.py[-1][0] = 3, 2, -4, -7
    a.px[0][1] = 5
    for budget in range(17):
        a.neg[0][0] = budget
        b = _one(a)
        assert b.ex[0][1] == 0  # The arrival cannot be spent in this tick.
        assert (b.ex[0][0], b.ey[0][0], b.ex[0][-1], b.ey[-1][0]) == (
            min(budget, 3), min(max(budget - 3, 0), 2),
            -min(max(budget - 5, 0), 4), -max(budget - 9, 0))


def test_ties_and_one_closed_link():
    for sign in (-1, 1):
        for k, even in ((2, 0), (6, 2), (10, 2), (14, 4)):
            a = _uniform(3, 3, M // 4, 0, FREE, sign * k)
            assert _one(a).ex[0][0] == sign * even
            a = _fill(ref.MagnetizedState.vacuum(3, 3), bz=1)
            a.ex[0][0] = sign * k
            b = _one(a)
            assert (b.bz[0][0], b.bz[-1][0]) == (1 - sign * even, 1 + sign * even)
    a = _uniform(3, 3, M, M // 4, FREE, 0, ex=3, ey=5)
    a.pos[1][0] = 0
    a.px[0][0], a.scale[0][0] = 1, 7
    b = _one(a)
    assert (b.px[0][0], b.py[0][0], b.scale[0][0]) == (-20, 0, 7)


def _reject(s, *, invalid=False):
    for obj in (s, _peer(s)):
        original = deepcopy(obj)
        if invalid:
            with pytest.raises((ValueError, TypeError, OverflowError)):
                obj.state_root()
        else:
            obj.state_root()
        with pytest.raises((ValueError, TypeError, OverflowError)):
            obj.step()
        assert obj == original


def test_returns_are_per_axis_and_use_grants():
    # One closed square with zero total divergence but open individual axes.
    a = _uniform(3, 3, M, 0, XY, 0)
    a.px[0][0] = a.py[0][1] = 1
    a.px[1][0] = a.py[0][0] = -1
    _reject(a)
    _reject(replace(a, circuit=Y))
    _fill(a, neg=0)
    assert _one(a).neg == a.neg  # Irregular requests, all grants zero.
    a = _uniform(3, 3, M, 0, Y, 0)
    a.px[0][0] = 3
    assert _one(a).ex[0][0] == 3
    _reject(replace(a, circuit=XY))
    # A transient Ampere subtotal outside int64 is cancelled by the return.
    a = _uniform(3, 3, M, 0, XY, 2**63, ex=2**63 - 1)
    assert _one(a).ex == a.ex


def test_boundaries_and_atomic_failure():
    for guide in (-2**63, 2**63 - 1):
        a = replace(ref.MagnetizedState.vacuum(3, 3, guide), tick=2**64 - 2)
        _reject(_one(a))
    for change in ({"tick": -1}, {"tick": 2**64}, {"tick": False}, {"bz0": -2**63 - 1},
                   {"bz0": 2**63}, {"circuit": 1}, {"circuit": False}, {"width": 2},
                   {"height": 2**63}, {"ex": ()}, {"scale": [[1]]}):
        _reject(replace(ref.MagnetizedState.vacuum(3, 3), **change), invalid=True)
    for key, value in (("px", True), ("py", 1), ("ex", False), ("ey", 2**63),
                       ("bz", -2**63 - 1), ("pos", M + 1), ("neg", -1),
                       ("neg", 2**63), ("scale", 0), ("scale", 2), ("scale", -1)):
        a = ref.MagnetizedState.vacuum(3, 3)
        getattr(a, key)[0][0] = value
        _reject(a, invalid=True)
    a = _fill(ref.MagnetizedState.vacuum(3, 3), bz=2**63 - 1)
    a.ex[0][0] = -4
    _reject(a)
    a = _fill(ref.MagnetizedState.vacuum(3, 3), ex=2**63 - 1)
    a.bz[0][0] = 1
    _reject(a)
    a = _uniform(3, 3, M, 0, FREE, 0)
    a.px[0][0], a.neg[0][1] = 1, 2**63 - 1
    _reject(a)


def test_cap_applies_after_reduction():
    q = 1 << 65535
    a = _uniform(3, 3, M, M // 4, FREE, 0)
    a.px[0][0], a.scale[0][0] = 5, q
    b = _one(a)
    assert (b.px[0][0], b.py[0][0], b.scale[0][0]) == (3, 4, q)
    a.px[0][0] = 1
    _reject(a)  # Reduced denominator 5q exceeds the cap.
    a.scale[0][0] = 2 * q
    _reject(a, invalid=True)
    a.scale[0][0] = 1
    a.px[0][0] = -2 * q
    _reject(a, invalid=True)


def test_fixed_metadata_and_storage():
    a = ref.MagnetizedState.vacuum(3, 3)
    a.ex[2] = a.ex[1]  # Equal lists may also be aliases on input.
    for engine, s in ((ref, a), (project, _peer(a))):
        t = s.step()
        for bad in (replace(t, bz0=1), replace(t, circuit=XY), replace(t, tick=2)):
            assert bad.state_root() != t.state_root()
            with pytest.raises(ValueError):
                engine.audit_block(s, bad)
        t.ex[1][0] = 9
        assert s.ex[1][0] == t.ex[2][0] == 0


def test_unequal_weights_and_inverse():
    # Nx=M, Ny=M/2 at the origin. Static uniform B and zero E during
    # each push. Restore E between pushes to isolate the local inverse.
    for x, expected in ((9, (7, 8, 1)), (1, (7, 8, 9))):
        a = _uniform(3, 3, M, M // 4, FREE, 0)
        a.pos[1][0] = a.neg[1][0] = M // 2
        a.px[0][0] = x
        b = _one(a)
        assert (b.px[0][0], b.py[0][0], b.scale[0][0]) == expected
        c = _one(replace(b, bz0=-a.bz0, ex=deepcopy(a.ex), ey=deepcopy(a.ey)))
        assert (c.px, c.py, c.scale) == (a.px, a.py, a.scale)


def test_signed_header_and_python_types():
    for engine in (ref, project):
        for w, h in ((True, 3), (3, 3.0), (3, 2), (2**63, 3)):
            with pytest.raises((ValueError, TypeError)):
                engine.MagnetizedState.vacuum(w, h)
    a = ref.MagnetizedState.vacuum(3, 3)
    a.ey[0] = (0, 0, 0)
    _reject(a, invalid=True)
    a = _uniform(3, 3, M, 0, FREE, 0)
    a.px[0][0], a.py[0][0], a.scale[0][0] = 2, -4, 6
    _reject(a, invalid=True)
    # Both signed extremes of the base codec in one encodable state.
    a = _fill(ref.MagnetizedState.vacuum(3, 3), ex=-2**63, ey=2**63 - 1)
    assert _one(a).ex == a.ex
