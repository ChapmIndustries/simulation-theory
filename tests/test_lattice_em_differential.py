"""TA: clean-room replay and directed checks for CONTRACT_LatticeEM_v0.1."""

import hashlib
from dataclasses import replace
from fractions import Fraction
from itertools import product
from random import Random

import pytest

from impl import lattice_em_ref2 as ref
from simtheory.contracts import lattice_em as em

SIZES = (
    (3, 3), (3, 4), (4, 3), (4, 4), (5, 7), (7, 5), (3, 13), (17, 3),
    (6, 8), (8, 6), (9, 9), (10, 7), (7, 11), (12, 10), (11, 12),
    (13, 8), (14, 11), (15, 12), (16, 13), (17, 13),
)
BASE = 20261225


def seeded_state(seed, w, h):
    rng = Random(seed)

    def plane(low, high):
        return tuple(rng.randint(low, high) for _ in range(w * h))

    return ref.State(w, h, plane(-50, 50), plane(-50, 50), plane(-50, 50),
                     plane(0, 4), plane(0, 4))


# SHA-256 of the consecutive 32-byte roots, frozen before reading the engine.
TRANSCRIPT = "e354e2fe7bdb157fef10bc9083201f5dedad20e38626a288fbd82a18106d8c9a"


def _scalar(s):
    def grid(plane):
        return [list(plane[k:k + s.width]) for k in range(0, len(plane), s.width)]

    return em.EMState(s.width, s.height, s.tick, grid(s.ex), grid(s.ey),
                      grid(s.bz), grid(s.pos), grid(s.neg))


def _flat(g):
    return tuple(x for row in g for x in row)


def _assert_same(s, actual, label):
    expected_root, actual_root = ref.state_root(s), actual.state_root()
    assert (s.width, s.height, s.tick) == (actual.width, actual.height, actual.tick), label
    for name in ref.PLANES:
        plane, grid = getattr(s, name), getattr(actual, name)
        assert len(grid) == s.height and all(len(row) == s.width for row in grid), label
        values = _flat(grid)
        if values != plane:
            k = next(k for k, v in enumerate(values) if v != plane[k])
            pytest.fail(f"{label} {name}({k % s.width},{k // s.width}): "
                        f"ref2={plane[k]} actual={values[k]}, "
                        f"roots={expected_root.hex()}/{actual_root.hex()}")
    assert expected_root == actual_root, f"{label} A3 encoding differs with identical planes"
    return expected_root


@pytest.mark.parametrize("engine", ["scalar", "arrays"])
def test_seeded_replay(engine):
    """Evolve independent copies. Never feed one engine's result to the other."""
    if engine == "arrays":
        pytest.importorskip("numpy")
    trace = hashlib.sha256()
    checks = 0
    for offset, (w, h) in enumerate(SIZES):
        seed = BASE + offset
        s = seeded_state(seed, w, h)
        totals, g = (sum(s.pos), sum(s.neg)), ref.gauss(s)
        actual = _scalar(s)
        if engine == "arrays":
            arrays = em.to_arrays(actual)
            actual = em.from_arrays(arrays, 0)
        for tick in range(101):
            if tick:
                s = ref.step(s)
                if engine == "arrays":
                    arrays = em.step_arrays(arrays)
                    actual = em.from_arrays(arrays, tick)
                else:
                    actual = actual.step()
                checks += 1
            label = f"{engine} seed={seed} size={w}x{h} tick={tick}"
            assert s.tick == tick, label
            trace.update(_assert_same(s, actual, label))
            assert actual.token_totals() == (sum(s.pos), sum(s.neg)) == totals, label
            assert min(s.pos) >= 0 and min(s.neg) >= 0, label
            assert _flat(actual.gauss_residuals()) == ref.gauss(s) == g, label
    assert checks == 2000
    assert trace.hexdigest() == TRANSCRIPT
    print(f"{engine}: {len(SIZES)} starts + {checks} steps, 0 differences, SHA-256 {trace.hexdigest()}")


def _blank(w=3, h=3, **overrides):
    z = (0,) * (w * h)
    return replace(ref.State(w, h, z, z, z, z, z), **overrides)


def _one(k, value, size=9):
    return (0,) * k + (value,) + (0,) * (size - k - 1)


def _checked_step(s):
    t = ref.step(s)
    assert (sum(t.pos), sum(t.neg)) == (sum(s.pos), sum(s.neg))
    assert ref.gauss(t) == ref.gauss(s)
    _assert_same(t, _scalar(s).step(), f"directed tick {t.tick}")
    return t


def test_non_square_encoding_vector():
    s = _blank(3, 4, tick=0x0102030405060708,
               ex=_one(0, -2, 12), ey=_one(11, 3, 12), bz=_one(5, -5, 12),
               pos=_one(8, 4, 12), neg=_one(3, 1, 12))
    root = _assert_same(s, _scalar(s), "A3 vector")
    assert root.hex() == "4da1f77c794ad4b3f12c624970de8f5ffe0898003d6c67ac9222addba11d9d38"


def test_signed_rounding():
    for base in (0, 2**53, -(2**53), 2**65 - 10, -(2**65) + 10):
        for n in range(base - 8, base + 9):
            assert ref.round_quarter(n) == em.round_half_even_div(n, 4) == round(Fraction(n, 4))


def test_every_small_outward_tuple():
    # At (0,0) west and south wrap. Four of each species can each spend at most one.
    stock = _one(0, 4)
    for a, b, c, d in product(range(-3, 4), repeat=4):
        s = _blank(ex=(a, 0, -c) + (0,) * 6, ey=(b,) + (0,) * 5 + (-d, 0, 0),
                   pos=stock, neg=stock)
        t = _checked_step(s)
        for sign, plane in ((1, t.pos), (-1, t.neg)):
            best, dest = 1, None
            for k, strength in zip((1, 3, 2, 6), (a, b, c, d), strict=True):
                if sign * strength > best:
                    best, dest = sign * strength, k
            want = list(stock)
            if dest is not None:
                want[0] -= 1
                want[dest] += 1
            assert plane == tuple(want), (sign, a, b, c, d)


def _converging(count):
    # Four positive arrivals and one negative departure. Jx(0,0) = -2.
    return _blank(ex=(-2, 0, 2, 0, 0, 0, 0, 0, 0),
                  ey=(-2, 0, 0, 0, 0, 0, 2, 0, 0),
                  pos=(count, 4, 4, 4, 0, 0, 4, 0, 0), neg=_one(0, 1))


def test_saturated_arrivals_and_wide_totals():
    s = _converging(ref.MAX_I64 - 4)
    t = _checked_step(s)
    assert (t.pos[0], t.neg[0], t.neg[1], t.ex[0]) == (ref.MAX_I64, 0, 1, 0)
    assert sum(t.pos) == ref.MAX_I64 + 12
    assert (t.pos[0] - t.neg[0]) - (s.pos[0] - s.neg[0]) == 5
    assert ref.gauss(s)[0] == -ref.MAX_I64 - 3 < ref.MIN_I64


def test_two_anchored_predecessors_can_share_a_successor():
    a = _blank(ex=_one(0, 2), pos=_one(0, 2), neg=_one(1, 2))
    pairs = (1, 1) + (0,) * 7
    b = _blank(pos=pairs, neg=pairs)
    assert ref.gauss(a) == ref.gauss(b) == (0,) * 9
    assert ref.state_root(a) != ref.state_root(b)
    assert _checked_step(a) == _checked_step(b) == replace(b, tick=1)


def test_wide_curl_with_representable_result():
    v = 1 << 62
    s = _blank(4, 3, ey=(v, -v) * 6)
    assert _checked_step(s) == _blank(4, 3, bz=(v // 2, -(v // 2)) * 6, tick=1)


def test_minimum_int64_in_signed_decisions():
    s = _blank(ex=(ref.MIN_I64,) * 9, pos=_one(0, 1), neg=_one(0, 1))
    t = _checked_step(s)
    assert t.pos == _one(2, 1) and t.neg == _one(1, 1)
    assert t.ex[0] == t.ex[2] == ref.MIN_I64 + 1


def test_halo_witnesses():
    # Vacuum: a diagonal dependency through Faraday then Ampere.
    t = _checked_step(_blank(5, 5, ey=_one(21, 4, 25)))
    assert t.bz[20] == -1 and t.ex[0] == 1
    # A token can depend on a field two columns away, then advance each tick.
    w, h = 15, 3
    a = _blank(w, h, ex=((-2,) + (2,) * (w - 1)) * h, pos=_one(1, 1, w * h))
    b = replace(a, ex=(-3, *a.ex[1:]))
    for k in range(1, 7):
        a, b = _checked_step(a), _checked_step(b)
        assert a.pos[k + 1] == 1 and b.pos[k + 1] == 0


def test_rounded_transverse_mode_is_stationary():
    s = _blank(4, 3, ey=(1, -1) * 6)
    assert _checked_step(s) == replace(s, tick=1)


def test_ref2_rejects_unencodable_results_atomically():
    m = ref.MAX_I64
    for s in (_converging(m), _blank(tick=m), _blank(ex=(m,) * 9, bz=_one(0, 1)),
              _blank(ex=_one(0, -4), bz=_one(0, m))):
        original = ref.state_root(s)
        with pytest.raises(OverflowError):
            ref.step(s)
        assert ref.state_root(s) == original


def test_ref2_rejects_invalid_input():
    for changes in ({"pos": _one(0, -1)}, {"tick": -1}, {"ex": (0,) * 8}, {"width": 2}):
        with pytest.raises(ValueError):
            _blank(**changes)
    with pytest.raises(TypeError):
        _blank(neg=_one(0, True))
    with pytest.raises(OverflowError):
        _blank(ey=_one(0, 1 << 63))


def test_conservation_does_not_replace_replay():
    # Suppressing all currents passes A1/A2 in this example, even if G starts at zero.
    start = _blank(ex=_one(0, 2), pos=_one(0, 2), neg=_one(1, 2))
    stale = replace(start, tick=1)
    actual = _checked_step(start)
    assert ref.gauss(stale) == ref.gauss(actual)
    assert (sum(stale.pos), sum(stale.neg)) == (sum(actual.pos), sum(actual.neg))
    assert ref.state_root(stale) != ref.state_root(actual)


def test_no_relay_of_arrivals_in_one_tick():
    s = _blank(5, 3, ex=(2,) * 15, pos=_one(0, 4, 15))
    t = _checked_step(s)
    assert t.pos == (3, 1) + (0,) * 13


def test_current_signs_and_periodic_wrap_on_both_axes():
    pytest.importorskip("numpy")
    for axis, target in (("ex", 2), ("ey", 6)):
        for sense in (1, -1):
            tail, head = (target, 0) if sense == 1 else (0, target)
            s = _blank(**{axis: _one(target, 2 * sense)},
                       pos=_one(tail, 1), neg=_one(head, 1))
            t = _checked_step(s)
            assert t.pos == s.neg and t.neg == s.pos
            assert t.ex == t.ey == t.bz == (0,) * 9
            arrays = em.step_arrays(em.to_arrays(_scalar(s)))
            _assert_same(t, em.from_arrays(arrays, 1), f"{axis} crossing {sense}")


def test_v01_tick_header_limit_matches_independent_engine() -> None:
    """Codex P2 on PR 108: a v0.1 step from tick 2^63 - 1 must be rejected by both engines."""
    s = em.EMState.vacuum(3, 3)
    s.tick = 2**63 - 1
    with pytest.raises(ValueError):
        s.step()
    z = (0,) * 9
    with pytest.raises(OverflowError):
        ref.step(ref.State(3, 3, z, z, z, z, z, 2**63 - 1))
