"""Checks of the registered local laws independent of the production walk."""

from fractions import Fraction
from pathlib import Path
import sys

import pytest

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from impl import walk_magnetic_ref as ref  # noqa: E402
from experiments import walk_magnetic_differential as diff  # noqa: E402


def test_seams_by_hand():
    o, u, i = (0, 0), (1, 0), (0, 1)
    m, j = (-1, 0), (0, -1)
    launch = {(1, 1): (u, o, o, o)}
    a = ref.step(ref.start(4, 1, ref.H, "A", launch))
    b = ref.step(ref.start(4, 1, ref.H, "B", launch))
    assert a.den2 == b.den2 == 2
    assert a.sites == {(-2, 1): (u, o, o, o), (1, -2): (o, i, o, o)}
    assert b.sites == {(-2, 1): (m, o, o, o), (1, -2): (o, j, o, o)}
    g = ref.step(ref.start(4, 1, ref.G, "A", {(1, 1): (o, o, u, o)}))
    assert g.den2 == 4
    assert g.sites == {
        (-2, 1): (o, o, u, o), (1, -2): (o, o, o, i),
        (0, 1): (m, o, o, o), (1, 0): (o, j, o, o),
    }


def _reduce_terms(q, terms):
    # First accumulate in Z[C_q], then identify antipodes with opposite signs.
    counts = [0] * q
    for k, value in terms:
        counts[k % q] += value
    return tuple(a - b for a, b in zip(counts, counts[q // 2:]))


def _norm(state):
    return _reduce_terms(state.q, (
        (j - k, x * y) for row in state.sites.values() for a in row
        for j, x in enumerate(a) for k, y in enumerate(a)
    ))


@pytest.mark.parametrize("rule,factor", [(ref.H, 2), (ref.G, 4)])
@pytest.mark.parametrize("q", [4, 8, 16, 32])
def test_exact_norm_and_frame(q, rule, factor):
    launch = {
        (x, y): tuple(tuple(3 * x + c - y * k for k in range(q // 2))
                      for c in range(4))
        for x, y in [(-q // 2, 1), (q // 2 - 1, 2 - q // 2), (1, -1)]
    }
    a, b = (ref.start(q, -3, rule, gauge, launch) for gauge in "AB")
    base = _norm(a)
    for t in range(6):
        if t:
            a, b = ref.step(a), ref.step(b)
        assert a.tick == b.tick == t
        assert a.den2 == b.den2 == factor**t
        assert _norm(a) == _norm(b) == tuple(v * factor**t for v in base)
        assert b.sites == {
            (x, y): tuple(_reduce_terms(q, enumerate(port, 3 * x * y))
                          for port in row)
            for (x, y), row in a.sites.items()
        }


def test_rational_launch_and_h_diagonal():
    v = ref.gaussian(8, Fraction(1, 6), Fraction(-3, 10))
    o = (0,) * 4
    a = ref.start(8, 1, ref.H, "A", {(0, 0): (v, v, o, o)})
    assert a.sites[0, 0][0] == (5, 0, -9, 0)
    for t in range(17):
        if t:
            a = ref.step(a)
        assert a.den2 == 900 * 2**t
        assert a.sites
        for (x, y), row in a.sites.items():
            assert (x + y - t) % 8 == 0
            assert row[2:] == (o, o)


@pytest.mark.parametrize("p", [0, 8])
def test_g_ballistic_beyond_int64(p):
    o = (0,) * 4

    def line(t):
        v = (2**t, 0, 0, 0)
        return {(x, y): (o, o, v, v) for x in range(-4, 4)
                for y in range(-4, 4) if (x + y - t) % 8 == 0}

    state = ref.start(8, p, ref.G, "B", line(0))
    for t in range(1, 73):
        state = ref.step(state)
        assert state.sites == line(t)
        assert state.den2 == 4**t


@pytest.mark.parametrize("rule", [ref.H, ref.G])
def test_one_site_change_on_dense_tile(rule):
    launch = {(x, y): (ref.gaussian(8, x, y),) * 4
              for x in range(-4, 4) for y in range(-4, 4)}
    before = ref.start(8, 3, rule, "B", launch)
    launch[3, -4] = tuple(ref.gaussian(8, n) for n in (1, 2, 4, 8))
    after = ref.start(8, 3, rule, "B", launch)
    left, right = ref.step(before).sites, ref.step(after).sites
    changed = {s for s in left.keys() | right.keys() if left.get(s) != right.get(s)}
    assert changed == {(-4, -4), (2, -4), (3, -3), (3, 3)}


@pytest.mark.parametrize("q", diff.SIZES)
def test_signed_basis_and_all_oriented_faces(q):
    a = tuple(range(1, q // 2 + 1))
    for power in range(-2*q, 2*q+1):
        assert ref.times_z(a, power) == _reduce_terms(q, enumerate(a, power))
    h = q // 2
    for p in (0, 1, 3, q):
        for gauge in "AB":
            for x in range(-h, h):
                for y in range(-h, h):
                    xp = -h if x == h-1 else x+1
                    yp = -h if y == h-1 else y+1
                    curl = (ref.link(p, gauge, x, y, 0) + ref.link(p, gauge, xp, y, 1)
                            + ref.link(p, gauge, xp, yp, 2) + ref.link(p, gauge, x, yp, 3))
                    assert curl % q == p % q


def test_reject_lossy_or_ambiguous_launch():
    z = (0, 0)
    row = ((1, 0), z, z, z)
    for site, spin in (((2, 0), row), ((0, 0), row[:3]),
                       ((0, 0), (z, z, z, z)), ((0, 0), ((1,), z, z, z))):
        with pytest.raises(ValueError):
            ref.start(4, 1, ref.G, "A", {site: spin})
    for value in (True, 1.0, 1j):
        with pytest.raises(TypeError):
            ref.start(4, 1, ref.H, "B", {(0, 0): ((1, value), z, z, z)})


def test_freeze_and_matrix():
    diff.verify_inputs()
    assert diff.SIZES == (4, 8, 16, 32)
    assert diff.RULES == (("H", 0x52500004), ("G", 0x52500005))
    sizes = {4: (13, 72), 8: (15, 138), 16: (15, 258), 32: (15, 498)}
    for q in diff.SIZES:
        jobs = list(diff.cases(q))
        assert (len(jobs), sum(c.ticks for c in jobs)) == sizes[q]
        primary = [c for c in jobs if c.p == 1]
        assert len({tuple(sorted(c.launch.items())) for c in primary}) == 9
        assert all(c.ticks >= q for c in primary)
        assert {0, 1, 2, 3, q} <= {c.p for c in jobs}


@pytest.mark.parametrize("rule", [ref.H, ref.G])
@pytest.mark.parametrize("q", diff.SIZES)
def test_differential_both_gauges(q, rule):
    case = next(c for c in diff.cases(q) if c.name == "edges" and c.p == 1)
    result = diff.run_case(q, rule, diff.Case(case.name, case.p, 3, case.launch))
    assert result.ok(), result.first
    assert (result.starts, result.transitions, result.frames) == (2, 6, 4)


def test_checker_sees_a_ghost_and_scale():
    case = next(diff.cases(8))
    walks, _ = diff.operators(8, 1, ref.H)
    state = ref.start(8, 1, ref.H, "A", case.launch)
    psi = diff.encode_launch(8, case.launch)
    args = (psi, walks[0], 8, 1, ref.H, "A", 0)
    assert diff.discrepancy(state, *args) is None
    assert "metadata" in diff.discrepancy(state._replace(den2=4), *args)
    psi[-1, -1, -1, -1] = 1
    assert "X=3 Y=3 slot=S k=3" in diff.discrepancy(state, *args)


def test_differential_continues_after_transient_error(monkeypatch):
    # Perturb the production step at one slice only, then restore the path
    # from a clean copy. A final-state-only checker would miss the difference.
    case = next(diff.cases(4))
    walks, _ = diff.operators(4, 1, ref.H)
    step = walks[1].step
    history = []

    def transient(psi):
        clean = step(history[-1] if history else psi)
        history.append(clean)
        sent = clean.copy()
        if len(history) == 2:
            sent[0, 0, 0, 0] += 1
        return sent

    monkeypatch.setattr(walks[1], "step", transient)
    stats = diff.run_case(4, ref.H, case)
    assert not stats.ok() and "gauge=B tick=2" in stats.first
    assert stats.transitions == 2 * case.ticks
    assert stats.differences == stats.frame_errors == 1


def test_mutants_fail_on_transitions():
    results = list(diff.mutation_trials())
    assert len({name for name, *_ in results}) == len(diff.MUTANTS) >= 12
    assert {label for _, label, _, _ in results} == {"H", "G"}
    for name, _, killed, witness in results:
        assert killed and "tick=0 " not in witness, (name, witness)
    assert sum("slot=" in w for *_, w in results) >= 12
    assert any("tick=5 " in w for *_, w in results)


@pytest.mark.parametrize("rule", [ref.H, ref.G])
@pytest.mark.parametrize("gauge", ["A", "B"])
def test_zero_and_one_quantum_have_identical_amplitudes(rule, gauge):
    case = next(c for c in diff.cases(8) if c.name == "edges")
    a, b = (ref.start(8, p, rule, gauge, case.launch) for p in (0, 8))
    for t in range(17):
        if t:
            a, b = ref.step(a), ref.step(b)
        assert (a.p, b.p) == (0, 8)
        assert (a.tick, a.den2, a.sites) == (b.tick, b.den2, b.sites)
