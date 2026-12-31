"""Analytical, differential and mutation checks for RM-26."""

from __future__ import annotations

import hashlib
import inspect
from dataclasses import replace
from fractions import Fraction as F
from pathlib import Path
from random import Random
from typing import Any

import pytest

from experiments import thermal_no as r
from experiments import zeldovich as old
from simtheory import hot_air as h
from simtheory import zeldovich_core as core
from simtheory.contracts import heat_bath as bath
from simtheory.contracts import reactive_bend as b
from simtheory.contracts.reactive_md import nitrogen as a

Q = b.Q
NATIVE = pytest.mark.skipif(not Path("experiments/_air_box.so").is_file(), reason="build air_box.cpp")


def _bins(fn: Any) -> None:
    for t in r.TEMPS:
        for sp, c in ((a.ONN, 6), (a.NOO, 7)):
            n, one, both = fn(sp, t)
            assert F(one, n) == old.factor(c, t)
            assert F(both - one, n) == (F(1, 3) if c == 7 else 0)
            assert 0 < one <= both < n


def _labels(fn: Any) -> None:
    for t in r.TEMPS:
        assert [fn(a.NOO, t, w) for w in range(24)] == [2, 2, 4, 4, 4, 4, 0, 0, 0, 0, 0, 0] * 2
        for sp in (a.ONN, a.NOO):
            n, k, _ = a.surface_bins(sp, t)
            last = ((1 << 128) // n) * n - 1
            assert fn(sp, t, last) == 0 and fn(sp, t, last + 1) is None
            assert fn(sp, t, k - 1) == (3 if sp == a.ONN else 2)
            assert fn(sp, t, k) == (0 if sp == a.ONN else 4)


def _moving(fn: Any) -> None:
    for sp in (a.NOO, a.ONN):
        for speed, y in ((1 << 38, 0), (1 << 41, 0), (1 << 42, 1 << 42), (1 << 43, 0)):
            x = ((67 * Q, 0, 0), (0, Q // 2, 0), (0, 70 * Q - Q // 2, 0))
            pair = (-speed // 2, -y // 2, 0)
            f = a.Frame(70 * Q, sp, x, ((speed, y, 0), pair, pair))
            f = replace(f, p=b.plus(f.p, f.forces().kick, -1))
            e, b2 = a._entrance(f)
            expected = e, b2, a.channels(f)
            for boost in (0, 1700717):
                p = tuple(
                    (u + a.MASS[s] * boost, v - a.MASS[s] * boost, w) for (u, v, w), s in zip(f.p, sp, strict=True)
                )
                assert fn(sp, (-6 * Q, 0, 0), p) == expected


def _score(fn: Any) -> None:
    assert [fn(F(k, 100)) for k in (0, 49, 50, 100, 200, 201)] == ["FAIL", "FAIL", "PASS", "PASS", "PASS", "FAIL"]


def _forecast(fn: Any) -> None:
    d = fn(2500, "k", 0, F(1, 4))
    assert abs(d["initial_per_s"] - 22938569.1941144) < 1e-4
    assert abs(d["Nss"] - 0.00192939425423628) < 1e-14
    assert abs(d["expected_NO"] - 1.86911406843659e-6) < 1e-15
    assert abs(d["late_over_ss"] - 0.25 / d["Nss"]) < 1e-10
    assert 0 < d["expected_late_N"] < d["expected_N"] < d["Nss"]
    assert d["measured_per_cm3_s"] == 0 and d["ratio"] == 0
    other = fn(3000, "ref", 1, F(0))
    assert abs(other["initial_per_s"] - 599032378.759292) < 1e-4
    assert 4.68e31 < other["measured_per_cm3_s"] < 4.69e31
    assert other["decision"] == "comparison"


def _heat(fn: Any) -> None:
    zero = (0,) * 14

    def allowed(row: h.Row, acc: h.Row) -> bool:
        try:
            fn(row, zero, acc)
            return True
        except ArithmeticError:
            return False

    # Nonzero, opposed species accounts and the last representable passing residual.
    delta = (123, -5, 4, 3, 2, 1, 0, -1)
    row = (a.DEN // 10 - 118, 0, 0, -5, -3, -1, 0, 0, 0, 0, 0, 0, 0, 0)
    assert allowed(row, delta)
    assert not allowed((row[0] + 1, *row[1:]), delta)
    assert not allowed((-a.DEN // 10 - 119, *row[1:]), delta)
    assert not allowed(row, (*delta[:-1], 0))


def _contact(fn: Any) -> None:
    sp = (1, 2)
    vectors = ((12, 11, 1), (-1, -4, 15))
    j = ((1, -2, 3), (11, 1, -3))
    d = ((10, 0, 20), (-13, 21, -4))

    def raw(rows: Any) -> bytes:
        return b"".join(h.Axes.pack(*v) for v in rows)

    frame = h.Snapshot(2, bytes(48) + raw(vectors) + raw(j), ())
    for full in (False, True):
        p, acct = fn(frame, sp, raw(d), full)
        p1 = tuple(h.iter_unpack("<qqq", p))
        target = tuple(v if full else bath._radial(u, v) for u, v in zip(b.plus(vectors, j), d, strict=True))
        assert b.plus(p1, j) == target
        for i, s in enumerate(sp):
            u = b.plus(vectors, j)[i]
            assert acct[i] == h.FACTOR[s] * (sum(z * z for z in u) - sum(z * z for z in target[i]))
            assert acct[2 + i * 3 : 5 + i * 3] == b.plus(vectors, p1, -1)[i]


MUTANTS = [
    ("triplet_double", a.surface_bins, "3 * 10**12, 3 * 10**12", "6 * 10**12, 6 * 10**12", _bins),
    ("quartet_width", a.surface_bins, "12, 2, 6", "12, 2, 4", _bins),
    ("activate_sextet", a.surface_label, "r < stop", "r < n", _labels),
    ("bin_inclusive", a.surface_label, "r < first", "r <= first", _labels),
    ("biased_remainder", a.surface_label, "word >=", "word >", _labels),
    ("lose_boost", a.moving_entry, "- m * (y + z)", "+ m * (y + z)", _moving),
    ("wrong_mu", a.moving_entry, "m * 2 * n * total", "m * n * total", _moving),
    ("orbital_sign", a.moving_entry, "- dot * dot", "+ dot * dot", _moving),
    ("swap_sheet", a.moving_entry, "(2, DOUBLE)", "(4, DOUBLE)", _moving),
    ("lower_gate", r.decision, "<= ratio", "< ratio", _score),
    ("upper_gate", r.decision, "ratio <=", "ratio <", _score),
    ("qss_at_start", r.forecast, 'data["6"] * O', '2 * data["6"] * O', _forecast),
    ("wrong_sink", r.forecast, 'data["7"] * O2', 'data["7"] * N2', _forecast),
    ("wrong_NO", r.forecast, "- transient", "+ transient", _forecast),
    ("heat_sign", h.audit, "+ account[1]", "- account[1]", _heat),
    ("band_narrow", h.audit, "<= air.DEN", "<= air.DEN - 10", _heat),
    ("ignore_recoil", h.audit, "+ b2 for", "+ 0 for", _heat),
    ("drop_stagger", h.contact, "r[0] + j[0]", "r[0]", _contact),
    ("always_full", h.contact, "if full else", "if True else", _contact),
    ("wrong_mass", h.contact, "FACTOR[s]", "FACTOR[1]", _contact),
    ("reverse_kick", h.contact, "u[a] - v[a]", "v[a] - u[a]", _contact),
]


@pytest.mark.parametrize("name,fn,old_text,new_text,oracle", MUTANTS, ids=[x[0] for x in MUTANTS])
def test_mutation(name: str, fn: Any, old_text: str, new_text: str, oracle: Any) -> None:
    oracle(fn)
    src = inspect.getsource(fn)
    assert src.count(old_text) == 1, name
    ns = fn.__globals__.copy()
    exec(compile(src.replace(old_text, new_text), f"<{name}>", "exec"), ns)
    with pytest.raises(AssertionError):
        oracle(ns[fn.__name__])


def test_surface_replay_and_frequency() -> None:
    for sp, t in ((a.ONN, 2500), (a.ONN, 3000), (a.NOO, 2500)):
        marks = [a.crossing_draw(2026, i, (2, 1, 3), sp, t)[0] for i in range(4096)]
        assert marks == [a.crossing_draw(2026, i, (2, 1, 3), sp, t)[0] for i in range(4096)]
        for label, expected in [(3, old.factor(6, t))] if sp == a.ONN else [(2, F(1, 6)), (4, F(1, 3))]:
            assert abs(marks.count(label) / 4096 - float(expected)) < 0.035
        assert any(marks[i] != a.crossing_draw(2026, i, (4, 1, 3), sp, t)[0] for i in range(32))
    for ids in ((0, 1, 1), (3, 2, 1), (0, 1, False)):
        with pytest.raises(ValueError):
            a.crossing_draw(0, 1, ids, a.ONN, 2500)


def test_draw_compatibility() -> None:
    law = bath.SpeciesRadialLaw(27, 256, 3000, 2500)
    for i in (0, 23, 77):
        for t in (0, 16, 256):
            u = (3, -2, 5)
            assert law.synced(t, i, b.O, u) == law.synced_mass(t, i, a.MASS[b.O], 2500, u)
            assert law.synced(t, i, b.O, u) != law.synced_mass(t, i, a.MASS[a.N], 2500, u)
    for mass in (0, -1, False):
        with pytest.raises(ValueError):
            law.synced_mass(0, 0, mass, 2500, (0, 0, 0))


def test_exact_ra02_brackets() -> None:
    # Recreate the original all-80-squares comparator on and off grid.
    for k in (0, 1, 511, 512, 1024, 8001, 25599):
        for offset in (0, 1, (1 << 134) + 27, (1 << 135) - 1):
            x = (k << 135) + offset
            w = (1 << 224) - x
            for _ in range(80):
                w = w**2 // (1 << 224)
            limit = w >> 96
            for u in (0, limit - 1, limit, (1 << 128) - 1):
                assert bath._accepted(x, u) == (u < limit)


@NATIVE
def test_buffer_and_seam_clock() -> None:
    # An initially unlinked NO crossing does not become a product until the
    # 33rd uninterrupted inner sample. Both atoms are on a periodic seam.
    f = a.Frame(64 * Q, (1, 2), ((64 * Q - 3 * Q // 2 - 1, 0, 0), (0, 0, 0)), ((2**39, 0, 0), (0, 0, 0)))
    box = h.Engine(f, 3000, 1)
    rows = [row for _ in range(5) for row in box.run().rows[1:]]
    box.close()
    assert rows[0][11] == 1
    assert all(row[9:11] == (0, 1) for row in rows[:32])
    assert rows[32][9:11] == (1, 0)


def test_pins_and_decision() -> None:
    r.require_pins()
    for t in r.TEMPS:
        for count in (0, 1, 2):
            d = r.forecast(t, "k", count, F(0))
            assert d["decision"] == "FAIL" and d["one_count_ratio"] > 30000


@NATIVE
def test_wire_and_differential() -> None:
    rng = Random(125)
    for i in range(10):
        x = tuple((k * (Q + rng.randrange(Q // 3)), rng.randrange(Q // 8), rng.randrange(Q // 4)) for k in range(4))
        if i == 0:
            x = ((0, 0, 0), (0, 0, 0), (Q, 0, 0), (3 * Q + 1, 0, 0))
        if i == 1:
            x = ((0, 0, 0), (Q, 0, 0), (2 * Q, 0, 0), (4 * Q + 1, 0, 0))
        f = a.Frame(64 * Q, (1, 2, 1, 2), x, ((0, 0, 0),) * 4)
        engine = h.Engine(f, 2500, 0)
        s = engine.run(0 if i < 2 else 8)
        engine.close()
        for k, row in enumerate(s.rows):
            assert a._numerator(f) == row[0] and f.momentum() == h.total_p(row)
            if k < len(s.rows) - 1:
                f = f.step()
        assert tuple(s.vectors(0)) == f.x and tuple(s.vectors(1)) == f.p and tuple(s.vectors(2)) == f.forces().kick

        def root(events: list[h.Row], s: h.Snapshot = s) -> bytes:
            return h.commit(hashlib.sha256(b"test").digest(), 8, s, events, (0,) * 8, ())

        assert root([]) != root([(1, 2, 3)])
        assert root([]) != root([], replace(s, wire=s.wire + b"0"))


def embedded(case: int, index: int) -> a.Frame:
    # Undo once to put a known isolated launch just outside the sphere.
    # Center the target at the seam, changing only the box and translation.
    f = core.launch(case, index)[0]
    prev = replace(f, tick=1).undo()
    return a.Frame(
        64 * Q,
        f.species,
        tuple(((x - 2048 * Q) % (64 * Q), (y - 2048 * Q) % (64 * Q), (z - 2048 * Q) % (64 * Q)) for x, y, z in prev.x),
        prev.p,
    )


@NATIVE
def test_reactive_control_and_closed_passage() -> None:
    # RM-23 launch 6/100 is a known reactive positive, not a thermal replicate.
    f = embedded(6, 100)
    opened = [s for s in range(100) if all(a.crossing_draw(s, t, (0, 1, 2), a.ONN, 2500)[0] == 3 for t in (1, 2))]
    closed = [s for s in range(100) if all(a.crossing_draw(s, t, (0, 1, 2), a.ONN, 2500)[0] == 0 for t in (1, 2))]
    for active, seed in ((True, opened[0]), (False, closed[0])):
        engine = h.Engine(f, 2500, seed)
        events: list[h.Row] = []
        s = engine.run(0)
        origin = s.end
        seen = False
        steps = 24888 if active else 8000
        for _ in range(steps // 8):
            s = engine.run(8)
            for row in s.rows:
                h.audit(row, origin, (0,) * 8)
                seen |= row[9] > 0
            events.extend(engine.events)
        engine.close()
        hits = [e for e in events if e[1] == 0]
        assert len(hits) == 1 and hits[0][8] == int(active)
        assert sum(e[1] == 1 for e in events) == 1
        assert seen == active
        assert s.end[9:11] == ((1, 1) if active else (0, 0))
        if not active:
            assert tuple(s.vectors(1))[0] == f.p[0]
            assert any(e[1] == 2 for e in events)


@NATIVE
def test_closed_doublet_and_remote_spectator() -> None:
    f = embedded(7, 0)
    seed = next(s for s in range(1000) if all(a.crossing_draw(s, t, (0, 1, 2), a.NOO, 3000)[0] == 2 for t in (1, 2)))
    far = replace(f, species=f.species + (b.O,), x=(*f.x, (32 * Q, 32 * Q, 32 * Q)), p=(*f.p, (3, 4, 5)))
    traces = []
    for trial in (f, far):
        e = h.Engine(trial, 3000, seed)
        snap = e.run()
        traces.append((e.events, tuple(snap.vectors(1))[:3], tuple(snap.vectors(0))[:3]))
        e.close()
        assert e.events[0][5:9] == (7, 2, 0, 0)
    assert traces[0] == traces[1]
