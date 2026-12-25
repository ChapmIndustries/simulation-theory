"""VC. Advance each implementation from genesis, never resync from a successor."""

import hashlib
import random
from dataclasses import replace
from fractions import Fraction
from importlib.util import find_spec
from itertools import pairwise

import pytest

from impl import coupled_block_ref as ref
from simtheory.contracts import lattice_em as em
from simtheory.contracts.coupled_block import CoupledBlock
from simtheory.contracts.quantum_walk_gauge import GaugeWalk, Layer, Links

M = ref.M
ARRAYS = find_spec("numpy") is not None
EMPTY = ((0, 0),) * 4
REJECT = (TypeError, ValueError, OverflowError)


def _rows(a, w):
    return tuple(a[i : i + w] for i in range(0, len(a), w))


def _flat(grid):
    return tuple(v for row in grid for v in row)


def _plasma(s):
    obj = em.EMState.vacuum(s.width, s.height, ruleset=em.RULESET_PLASMA)
    obj.tick = s.tick
    for name in ref.PLANES:
        setattr(obj, name, [list(row) for row in _rows(getattr(s, name), s.width)])
    obj.validate()
    return obj


def _check_em(s, obj):
    assert (obj.width, obj.height, obj.tick, obj.ruleset) == (s.width, s.height, s.tick, ref.PLASMA)
    for name in ref.PLANES:
        assert tuple(map(tuple, getattr(obj, name))) == _rows(getattr(s, name), s.width), (s.tick, name)
    assert obj.state_root() == s.state_root(), s.tick


def _em_history(initial, sheets):
    # The optional array implementation also advances a separate trajectory.
    s, obj = initial, _plasma(initial)
    arrays = em.to_arrays(obj) if ARRAYS else None
    _check_em(s, obj)
    if ARRAYS:
        _check_em(s, em.from_arrays(arrays, s.tick))
    yield s
    for sheet in sheets:
        source = None if sheet is None else em.SheetDrive(sheet.column, sheet.increment)
        s = s.step(sheet)
        obj = obj.step(sheet=source)
        _check_em(s, obj)
        if ARRAYS:
            arrays = em.step_arrays(arrays, sheet=source)
            _check_em(s, em.from_arrays(arrays, s.tick))
        yield s


def _sparse(cells, w):
    return {(i % w, i // w): site for i, site in enumerate(cells) if site != EMPTY}


def _block(s, auto=False):
    w = s.em.width
    links = None if auto else Links(_rows(s.ax, w), _rows(s.ay, w))
    cells = _sparse(s.cells, w)
    if not s.em.tick:
        return CoupledBlock.start(_plasma(s.em), cells, s.charge, links=links)
    assert links is not None
    return CoupledBlock(_plasma(s.em), GaugeWalk(links, cells, s.charge, s.em.tick, s.mixes, s.n0))


def _check_joint(s, obj):
    _check_em(s.em, obj.em)
    a = obj.walk
    assert (a.charge, a.t, a.mixes, a.n0) == (s.charge, s.em.tick, s.mixes, s.n0)
    assert (a.links.width, a.links.height) == (s.em.width, s.em.height)
    assert _flat(a.links.ax) == s.ax and _flat(a.links.ay) == s.ay
    assert dict(a.cells) == _sparse(s.cells, s.em.width), s.em.tick
    assert a.weight() == s.n0 << s.mixes
    assert obj.state_root() == s.state_root(), s.em.tick


def _joint_history(initial, steps, *, auto=False):
    w = initial.em.width
    s, obj = initial, _block(initial, auto)
    _check_joint(s, obj)
    yield s
    for mix, routes, temporal in steps:
        layer = Layer(mix, {(i % w, i // w): p for i, p in routes.items()})
        t = None if temporal is None else _rows(temporal, w)
        s = s.step(mix, routes, temporal)
        obj = obj.step(layer, temporal=t)
        _check_joint(s, obj)
        yield s


_DIMS = ((3, 3), (3, 4), (5, 3), (4, 5), (6, 4), (3, 7), (7, 3), (5, 6))


def _trial(i):
    rng = random.Random(0x56430000 + i)
    q = (1, -1, 0, 2)[i % 4]
    w, h = _DIMS[(i // 4) % len(_DIMS)]
    size = w * h
    sites = range(size)
    depth = 3 if (i // 64) % 4 == 0 else 1

    def z4():
        return tuple(rng.randrange(4) for _ in sites)

    def noise(unit):
        return tuple(unit * rng.randint(-19, 19) for _ in sites)

    east = tuple(i + 1 if (i + 1) % w else i + 1 - w for i in sites)
    north = tuple((i + w) % size for i in sites)
    if depth == 3:
        # Powers of four buy three exact steps. Flat connections can still
        # carry arbitrary holonomy around each noncontractible loop.
        g = z4()
        wx, wy = rng.randrange(4), rng.randrange(4)
        ax = tuple((g[east[i]] - g[i] + wx * (east[i] < i)) % 4 for i in sites)
        ay = tuple((g[north[i]] - g[i] + wy * (north[i] < i)) % 4 for i in sites)
        pos = neg = (M,) * size
        ex, ey, bz, px, py = noise(64), noise(64), noise(16), noise(16), noise(16)
    else:
        ax, ay = z4(), z4()
        bz = tuple(ax[j] + ay[east[j]] - ax[north[j]] - ay[j] + b for j, b in enumerate(noise(4)))
        ex, ey = noise(4), noise(4)
        # Force an insulating node and a capped +x request from node 1 to 2.
        pos = (0, M, M) + tuple(rng.choice((0, 1, M // 2, M, rng.randrange(M))) for _ in range(size - 3))
        neg = (7, 1, 0) + tuple(rng.randrange(12) for _ in range(size - 3))
        px = tuple(p if pos[j] and pos[east[j]] else 0 for j, p in enumerate(noise(1)))
        px = (0, ex[1] + 5) + px[2:]
        py = tuple(p if pos[j] and pos[north[j]] else 0 for j, p in enumerate(noise(1)))
    plasma = ref.Plasma(w, h, ex, ey, bz, pos, neg, px, py)
    cells = tuple(
        tuple((rng.randint(-3, 3), rng.randint(-3, 3)) for _ in range(4)) if j == 0 or rng.randrange(3) else EMPTY
        for j in sites
    )
    joint = ref.Joint.start(plasma, cells, q, links=(ax, ay))
    chi = tuple(z4() for _ in range(depth + 1))
    steps, transformed = [], []
    for k in range(depth):
        mix = bool((i // 32 + k) % 2)
        routes = {j: tuple(rng.sample(range(4), 4)) for j in sites if rng.randrange(2)}
        t = z4() if (i // 128 + k) % 2 else (0,) * size
        steps.append((mix, routes, t))
        transformed.append((mix, routes, tuple((t[j] + chi[k + 1][j] - chi[k][j]) % 4 for j in sites)))

    # Standalone EM has no quarter-turn restriction. Drive and free use
    # identical starting data and diverge on the very first step.
    raw = replace(plasma, ex=noise(1), ey=noise(1))
    sheets = tuple(ref.SheetDrive(rng.randrange(w), rng.choice((-1, 1)) * rng.randint(1, 257)) for _ in range(2))
    return joint, chi, steps, transformed, raw, sheets


@pytest.mark.parametrize("i", range(1024))
def test_seeded_differential(i):
    joint, chi, steps, transformed, raw, sheets = _trial(i)
    original = _joint_history(joint, steps)
    changed = _joint_history(joint.gauge(chi[0]), transformed)
    for a, b, g in zip(original, changed, chi, strict=True):
        assert a.gauge(g) == b
        assert a.em.state_root() == b.em.state_root()
    _, free, _ = _em_history(raw, (None, None))
    _, driven, _ = _em_history(raw, sheets)
    assert driven == replace(
        free,
        ey=tuple(v + (sheets[0].increment if j % raw.width == sheets[0].column else 0) for j, v in enumerate(free.ey)),
    )


def _vacuum(w=3, h=3):
    z = (0,) * (w * h)
    return ref.Plasma(w, h, z, z, z, z, z, z, z)


def _one(em_state, q=1, d=0):
    site = tuple((int(j == d), 0) for j in range(4))
    return ref.Joint.start(em_state, (site,) + (EMPTY,) * (len(em_state.ex) - 1), q)


def test_default_lift_and_route_convention():
    # Nonzero flux in Z, zero in Z4. Include the seam and a non-involution.
    s = _one(replace(_vacuum(), bz=(1, 2, 3, 3, 4, -3, 1, -2, -1)))
    assert ref.Joint.start(s.em, _sparse(s.cells, 3), 1) == s
    assert s.ax == (0, 0, 0, 0, 0, 2, 0, 0, 2)
    assert s.ay == (0, 1, 3, 0, 3, 3, 0, 1, 3)
    _, after = _joint_history(s, [(False, {0: (1, 2, 0, 3)}, None)], auto=True)
    assert after.cells[2][2] == (1, 0)
    bad = replace(s.em, bz=(1,) + (0,) * 8)
    with pytest.raises(REJECT):
        _one(bad)
    with pytest.raises(REJECT):
        CoupledBlock.start(_plasma(bad), _sparse(s.cells, 3))


def test_winding_and_signed_charge():
    vacuum = replace(_vacuum(5, 3), ey=(4,) * 15)
    roots = set()
    for q in (1, -1, 0, 2, 3, 4, -5, -(1 << 63), (1 << 63) - 1):
        _, new = _joint_history(_one(vacuum, q, 3), [(False, {}, None)], auto=True)
        assert new.ay == (3,) * 15 and new.em.bz == (0,) * 15
        assert new.cells[10][3] == ((1, 0), (0, 1), (-1, 0), (0, -1))[q % 4]
        roots.add(new.state_root())
    assert len(roots) == 9


def test_clock_boundaries():
    s = _one(_vacuum())
    top = (1 << 64) - 1
    for tick in ((1 << 63) - 1, 1 << 63, top - 1):
        loaded = replace(s, em=replace(s.em, tick=tick))
        _, new = _joint_history(loaded, [(False, {}, None)])
        assert new.em.tick == tick + 1
    last = replace(s, em=replace(s.em, tick=top))
    obj = _block(last)
    with pytest.raises(REJECT):
        last.step()
    with pytest.raises(REJECT):
        obj.step(Layer())
    _check_joint(last, obj)


def test_joint_rejection_is_atomic():
    # Admissibility is tested at entry even for q=0 and on empty sites.
    s = _one(replace(_vacuum(), ey=(4, 0, 0) * 3), q=0)
    obj = _block(s)
    digest = s.state_root()
    for bad in (True, -1, 4):
        temporal = (0,) * 8 + (bad,)
        with pytest.raises(REJECT):
            s.step(temporal=temporal)
        with pytest.raises(REJECT):
            obj.step(Layer(), temporal=_rows(temporal, 3))
    with pytest.raises(REJECT):
        s.step(routes={8: (1, 1, 2, 3)})
    with pytest.raises(REJECT):
        obj.step(Layer(routes={(2, 2): (1, 1, 2, 3)}))
    _check_joint(s, obj)
    assert s.state_root() == digest
    s, obj = s.step(), obj.step(Layer())
    assert s.em.ey == (2, 1, 1) * 3
    _check_joint(s, obj)
    digest = s.state_root()
    with pytest.raises(REJECT):
        s.step()
    with pytest.raises(REJECT):
        obj.step(Layer())
    _check_joint(s, obj)
    assert s.state_root() == digest


@pytest.mark.parametrize("sign", [-1, 1])
def test_narrow_only_after_sheet(sign):
    limit = (1 << 63) - 1 if sign > 0 else -(1 << 63)
    s = replace(_vacuum(), ey=(limit,) * 9, bz=(-sign, 0, 0) * 3)
    obj = _plasma(s)
    with pytest.raises(OverflowError):
        s.step()
    with pytest.raises(OverflowError):
        obj.step()
    if ARRAYS:
        with pytest.raises(OverflowError):
            em.step_arrays(em.to_arrays(obj))
    _check_em(s, obj)
    _, new = _em_history(s, [ref.SheetDrive(0, -sign)])
    assert new.ey == (limit, limit - sign, limit) * 3


def test_sheet_domain():
    s = _vacuum()
    obj = _plasma(s)
    for col, inc in ((-1, 0), (3, 0), (True, 1), (1, False), (0, 1 << 63), (0, -(1 << 63) - 1)):
        with pytest.raises(REJECT):
            s.step(ref.SheetDrive(col, inc))
        with pytest.raises(REJECT):
            obj.step(sheet=em.SheetDrive(col, inc))
        if ARRAYS:
            with pytest.raises(REJECT):
                em.step_arrays(em.to_arrays(obj), sheet=em.SheetDrive(col, inc))
    with pytest.raises(REJECT):
        s.step((1, 2))
    with pytest.raises(REJECT):
        obj.step(sheet=(1, 2))
    _check_em(s, obj)
    # The separate five-grid engine may not accept even a zero sheet.
    drift = em.EMState.vacuum(3, 3)
    with pytest.raises(REJECT):
        drift.step(sheet=em.SheetDrive(0, 0))
    if ARRAYS:
        with pytest.raises(REJECT):
            em.step_arrays(em.to_arrays(drift), sheet=em.SheetDrive(0, 0))
    _, a = _em_history(s, [None])
    _, b = _em_history(s, [ref.SheetDrive(2, 0)])
    assert a == b
    for inc in (-(1 << 63), (1 << 63) - 1):
        _, c = _em_history(s, [ref.SheetDrive(2, inc)])
        assert c.ey == (0, 0, inc) * 3


def test_walk_codec_limits_and_checkpoint():
    s = _one(_vacuum())
    # The unsigned initial weight can use its high bit.
    high = (((1 << 31, 1 << 31),) + EMPTY[1:],) + (EMPTY,) * 8
    valid = ref.Joint.start(s.em, high, 1)
    assert valid.n0 == 1 << 63
    _, mixed = _joint_history(valid, [(True, {}, None)])
    assert mixed.n0 << mixed.mixes == 1 << 64
    too_much = (((1 << 32, 0),) + EMPTY[1:],) + (EMPTY,) * 8
    with pytest.raises(REJECT):
        ref.Joint.start(s.em, too_much, 1)
    with pytest.raises(REJECT):
        CoupledBlock.start(_plasma(s.em), _sparse(too_much, 3))

    # Consistent checkpoint, no assertion about reachability. Each input
    # component fits, but either sign of a doubled component is forbidden.
    for sign in (-1, 1):
        cells = (((sign * (1 << 62), 0),) * 4,) + (EMPTY,) * 8
        loaded = replace(s, em=replace(s.em, tick=126), cells=cells, mixes=126)
        obj = _block(loaded)
        _check_joint(loaded, obj)
        with pytest.raises(OverflowError):
            loaded.step(mix=True)
        with pytest.raises(OverflowError):
            obj.step(Layer(mix=True))
        _check_joint(loaded, obj)


def test_contention_with_sheet():
    # A depleted donor cannot borrow incoming credits. Input p is retained
    # even where a request is refused. The sheet crosses the y seam too.
    z, ions = (0,) * 9, (M,) * 9
    px, py = (2, 2, -2) + (0,) * 6, (2, 0, 0, 0, 0, 0, -2, 0, 0)
    s = ref.Plasma(3, 3, z, z, z, ions, (5,) + (0,) * 8, px, py)
    _, out = _em_history(s, [ref.SheetDrive(0, -3)])
    assert out.ex == (2, 0, -1) + (0,) * 6
    assert out.ey == (-1, 0, 0, -3, 0, 0, -3, 0, 0)
    assert out.neg == (0, 2, 1, 2, 0, 0, 0, 0, 0)
    assert (out.px, out.py) == (px, py)


# UA-1. Predict the two arms algebraically, independently of the hopping code.
_UA_MODES = ((2, 1, 0), (-1, -1, -2), (-2, 0, -1), (1, 2, 1), (2, 1, 0))
_UA_SIGN = ((1,) * 4 + (-1,) * 4) * 2
_UA_ZERO = (0,) * 16


def _ua_turn(z, k):
    a, b = z
    return ((a, b), (-b, a), (-a, -b), (b, -a))[k % 4]


def _ua_targets(source, q, gauge):
    r, v = {"X": ((1, 0), (0, 0)), "Y": ((1, 0), (0, -1)), "K": ((1, 1), (0, -1))}[source]
    left = _ua_turn((r[0] + v[0], r[1] + v[1]), -q)
    right = r[0] - v[0], r[1] - v[1]
    east = _ua_turn((right[0] + left[0], right[1] + left[1]), 2 * q)
    north = right[0] - left[0], right[1] - left[1]
    arms = (
        (0, r, 0, v),
        (1, left, 4, right),
        (5, right, 5, left),
        (6, east, 9, north),
        (7, _ua_turn(east, -q), 13, north),
    )
    for t, (ie, e, jn, n) in enumerate(arms):
        cells = [[(0, 0)] * 4 for _ in range(16)]
        cells[ie][0] = _ua_turn(e, -gauge * q * t * (ie % 4))
        cells[jn][1] = _ua_turn(n, -gauge * q * t * (jn % 4))
        yield tuple(map(tuple, cells))


def _ua_em(t):
    a, c, u = _UA_MODES[t]
    ex, bz, px = (tuple(k * s for s in _UA_SIGN) for k in (4 * a, 2 * c, 4 * u))
    return ref.Plasma(4, 4, ex, _UA_ZERO, bz, (M,) * 16, (M,) * 16, px, _UA_ZERO, t)


def _ua_transition(old, new):
    fx = tuple(new.ex[i] - old.ex[i] - new.bz[i] + new.bz[i - 4] for i in range(16))
    fy = tuple(new.ey[i] - old.ey[i] - new.bz[i - 1 if i % 4 else i + 3] + new.bz[i] for i in range(16))
    assert (fx, fy) == (new.px, new.py)
    assert sum(map(abs, fx + fy)) == (128, 64, 64, 0)[new.tick - 1]
    assert M * sum(new.px) == M * sum(new.py) == 0
    shadow = sum(4 * b * b + e * f + p * p for b, e, f, p in zip(new.bz, old.ex, new.ex, new.px))
    assert M * shadow == 768 * M  # y fields and momenta vanish on this orbit


def _ua_detectors(cells):
    weights = [sum(v * v for z in site for v in z) for site in cells]
    return weights[6], weights[9], sum(weights)


def _ua_controls(history, steps, gauge):
    # Give the wrong walk frozen links, previous links, or new links but no temporal rotation.
    controls = [((0, 0, 0), (0, 4, 4)), ((0, 1, 2), (4, 0, 4))]
    if gauge:
        controls = [((1, 2, 3), (4, 0, 4))]
    for indices, expected in controls:
        cells = history[0].cells
        for t, index in enumerate(indices, 1):
            mix, routes, _ = steps[t - 1]
            links = history[index]
            cells = ref.hop(4, 4, cells, 1, links.ax, links.ay, mix, routes, _UA_ZERO)
            if gauge and t == 1:
                assert cells == history[t].cells
            if gauge and t == 2:
                assert cells[5][:2] == ((-1, 0), (-1, 0))
                assert history[t].cells[5][:2] == ((-1, 0), (0, 1))
        assert _ua_detectors(cells) == expected


@pytest.mark.parametrize(
    "source,q,detectors",
    [
        ("X", 1, (2, 2, 4)),
        ("X", -1, (2, 2, 4)),
        ("X", 0, (4, 0, 4)),
        ("X", 2, (0, 4, 4)),
        ("Y", 1, (0, 8, 8)),
        ("Y", -1, (8, 0, 8)),
        ("Y", 0, (4, 4, 8)),
        ("Y", 2, (4, 4, 8)),
        ("K", 1, (2, 10, 12)),
        ("K", -1, (10, 2, 12)),
        ("K", 0, (8, 4, 12)),
        ("K", 2, (4, 8, 12)),
    ],
)
@pytest.mark.parametrize("gauge", [0, 1])
def test_ua_registered(source, q, detectors, gauge):
    targets = tuple(_ua_targets(source, q, gauge))
    temporal = tuple(-i % 4 for i in range(16)) if gauge else None
    swap = (1, 0, 2, 3)
    steps = [(True, {}, temporal), (False, {1: swap, 4: swap}, temporal), (True, {}, temporal), (False, {}, temporal)]

    def replay():
        links = tuple(s % 4 for s in _UA_SIGN), _UA_ZERO
        initial = ref.Joint.start(_ua_em(0), targets[0], q, links=links)
        return tuple(_joint_history(initial, steps))

    history = replay()
    assert len(history) == 5
    assert [s.state_root() for s in history] == [s.state_root() for s in replay()]
    for t, state in enumerate(history):
        assert state.em == _ua_em(t)
        assert not any(state.em.gauss())
        assert state.ax == tuple((s * _UA_MODES[t][1] - gauge * t) % 4 for s in _UA_SIGN)
        assert state.ay == _UA_ZERO
        assert state.cells == targets[t]
        assert state.mixes == (0, 1, 1, 2, 2)[t]
        assert _ua_detectors(state.cells)[2] == (detectors[2] // 4) << state.mixes
        if t:
            _ua_transition(history[t - 1].em, state.em)
    assert _ua_detectors(history[3].cells) == detectors
    if source == "X" and q == 1:
        _ua_controls(history, steps, gauge)


def test_ua_archived_digest():
    # Same algebraic targets checked above, serialized in the archived order.
    digest = hashlib.sha256()
    for source, n0 in (("X", 1), ("Y", 2), ("K", 3)):
        for q in (1, -1, 0, 2):
            for gauge in (0, 1):
                for t, cells in enumerate(_ua_targets(source, q, gauge)):
                    ax = tuple((s * _UA_MODES[t][1] - gauge * t) % 4 for s in _UA_SIGN)
                    expected = ref.Joint(_ua_em(t), ax, _UA_ZERO, cells, q, (0, 1, 1, 2, 2)[t], n0)
                    digest.update(expected.state_root())
    assert digest.hexdigest() == "997ca0fefe250bbf39b8a2e9f44ad818130e4ac1bf3c3cc43a82b471816841c8"


# UB registration. Q is the first quadrant of round(2**22 cos(2 pi j/64)).
def _ub_q(j):
    quadrant = (
        4194304,
        4174107,
        4113712,
        4013699,
        3875032,
        3699046,
        3487436,
        3242241,
        2965821,
        2660838,
        2330230,
        1977181,
        1605091,
        1217542,
        818268,
        411114,
        0,
    )
    j = min(j % 64, -j % 64)
    return quadrant[j] if j <= 16 else -quadrant[32 - j]


def _ub_ring(density, e, p, b):
    w = len(e)
    zero, counts = (0,) * (3 * w), (density,) * (3 * w)
    return ref.Plasma(w, 3, zero, e * 3, b * 3, counts, counts, zero, p * 3)


# Post-run fixtures from runs/2026-12-25_light_in_plasma.md, including genesis.
_UB_DIGEST = {
    (M // 16, 2): "0bd7429deb5c546d6ddf547bb484c2e47abbef1bd4f6eaa252721866a6cdec73",
    (M // 16, 4): "d2a513a0f8309a34e30b3a9286d928bf0f7fff34eaa503ce6f506334e6c3f1d3",
    (M // 16, 8): "36f8a63e35a3f771af888acbaaa35fba13fb61efc0c67a742b92b998cc5b0319",
    (M // 16, 16): "58bfa3b10d995eb8d2fddbe1522d7ce6357640b3a17a94c3dbf87123f41cdb6e",
    (M // 16, 24): "8647c7ca4e75fc5c9b1547c4a2ee3e03d77102d7a2e3659c62ac446cf48a4c39",
    (M // 16, None): "ed226972a6f1cd532324e1c6590d5aecf9f4a16d056c20340179477c6943c17a",
    (M // 4, 2): "8790a5327387c8053367ce814cf17005e16c8a567a03c2322fe2f036c826805f",
    (M // 4, 4): "94fae13f6b2929a42b6a97915edd038b76bf88c1dc88831af1adde7cd812ed86",
    (M // 4, 8): "ebef15c0d1b5d67a7affa62075ce28633784731f7e5681d6abeb92ecec49e126",
    (M // 4, 16): "0475456424b69d73b5213230e624fafa6f7a3b61acbd6f2cb4819c3ff1397b3f",
    (M // 4, 24): "e9a9ebd90dd26bc99dac37742b7ca730a9bdb808c1469996c1c580450a0b2f07",
    (M // 4, None): "dfa946b5e3dfcfd6de20311f0326c3df5adf2e40763e9d16899cdfc5de89c4da",
}


@pytest.mark.parametrize("density", [M // 16, M // 4])
@pytest.mark.parametrize("mode", [2, 4, 8, 16, 24, None])
def test_ub_registered(density, mode):
    sheets: tuple[ref.SheetDrive | None, ...]
    if mode is None:
        zero = (0,) * 48
        start = _ub_ring(density, zero, zero, zero)
        half = (0, 1605091, 2965821, 3875032, 4194304, 3875032, 2965821, 1605091)
        drive = half + tuple(-v for v in half)
        sheets = tuple(ref.SheetDrive(0, v) for v in drive) * 256
    else:
        phases = range(0, 64 * mode, mode)
        e = tuple(_ub_q(t) for t in phases)
        p = tuple(round(Fraction(_ub_q(t) + 4 * _ub_q(t - 16), 2)) for t in phases)
        b = tuple(round(Fraction(_ub_q(t + mode) - _ub_q(t) + 3 * _ub_q(t + mode // 2), 8)) for t in phases)
        start = _ub_ring(density, e, p, b)
        sheets = (None,) * 512

    # Once row equality is checked, one row suffices for the exact work and defect sums.
    w = start.width
    prev_d = [0] * w
    first = peak = drift = cumulative = prev_h = prev_source = 0
    digest = hashlib.sha256(start.state_root())
    assert not any(start.gauss())
    pairs = pairwise(_em_history(start, sheets))
    for n, (sheet, (old, new)) in enumerate(zip(sheets, pairs, strict=True)):
        digest.update(new.state_root())
        assert new.pos == new.neg == start.pos
        assert new.ex == new.px == start.ex
        for plane in (new.ey, new.py, new.bz):
            assert plane == plane[:w] * 3
        source = sheet.increment if sheet is not None else 0
        h = correction = 0
        d = []
        for x in range(w):
            field, mag, kick = old.ey[x], new.bz[x], new.py[x]
            assert kick == old.py[x] - field
            delta = mag - old.bz[x]
            defect = old.ey[(x + 1) % w] - field + 4 * delta
            assert abs(defect) < 2 or (abs(defect) == 2 and delta % 2 == 0)
            grant = new.ey[x] - field + mag - new.bz[(x - 1) % w] - (source if x == 0 else 0)
            assert abs(grant) <= density
            d.append(M * grant - density * kick)
            assert 2 * abs(d[x]) < M or (2 * abs(d[x]) == M and grant % 2 == 0)
            h += M * (4 * mag**2 + field * new.ey[x]) + density * kick**2
            correction += M * (mag + old.bz[x]) * defect + field * (d[x] + prev_d[x])
        h *= 3
        if n == 0:
            first = h
        else:
            work = 3 * M * old.ey[0] * (source + prev_source)
            assert h - prev_h == 3 * correction + work
            cumulative += work
        peak = max(peak, abs(h))
        drift = max(drift, abs(h - first - cumulative))
        prev_d, prev_h, prev_source = d, h, source
    scale = peak if mode is None else first
    assert scale > 0 and 1000 * drift <= scale
    assert digest.hexdigest() == _UB_DIGEST[density, mode]


@pytest.mark.parametrize("transpose", [False, True])
def test_ub_cycle(transpose):
    e, p, b = (8, 0, -8, 0), (4, 0, -4, 0), (-1, -1, 1, 1)
    start = _ub_ring(M // 2, e, p, b)
    field, momentum, sign = "ey", "py", 1
    if transpose:

        def columns(row):
            return tuple(v for v in row for _ in range(3))

        zero = (0,) * 12
        start = ref.Plasma(
            3, 4, columns(e), zero, columns(tuple(-v for v in b)), start.pos, start.neg, columns(p), zero
        )
        field, momentum, sign = "ex", "px", -1
    targets = [(4, -4, 1), (-4, -8, 2), (-8, -4, 1), (-4, 4, -1), (4, 8, -2), (8, 4, -1)]
    history = list(_em_history(start, (None,) * 6))
    for target, (old, new) in zip(targets, pairwise(history), strict=True):
        electric, carrier = getattr(new, field), getattr(new, momentum)
        assert (electric[0], carrier[0], sign * new.bz[0]) == target
        shadow = sum(4 * z**2 + u * v for z, u, v in zip(new.bz, getattr(old, field), electric))
        assert M * shadow + M // 2 * sum(k**2 for k in carrier) == 288 * M
    for name in ("ex", "ey", "bz", "pos", "neg", "px", "py"):
        assert getattr(history[-1], name) == getattr(start, name)


def test_ub_front_and_rounding():
    zero = (0,) * 17
    cold = _ub_ring(M // 4, zero, zero, zero)
    for n, state in enumerate(_em_history(cold, (ref.SheetDrive(0, 4096),) + (None,) * 5)):
        for i, field in enumerate(state.ey):
            x = i % 17
            r = min(x, 17 - x)
            if r == n - 1:
                assert field == 4096 // 4**r
            elif r >= n:
                assert field == state.bz[i] == state.py[i] == 0
    weak = _ub_ring(M // 16, (1, -1) * 2, (0,) * 4, (0,) * 4)
    before, after = _em_history(weak, (None,))
    assert after.ey == before.ey and after.bz == before.bz
