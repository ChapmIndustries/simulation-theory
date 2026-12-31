"""Analytical, differential and mutation checks for RM-26."""

from __future__ import annotations

import hashlib
import inspect
import math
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


def test_dd_registered_counts_and_thresholds() -> None:
    assert r.dd_seed(7) == 31261007
    assert len(r.DD_SP) == 1022 and r.DD_SP.count(a.N) == 444
    for count, verdict in ((0, "FAIL"), (16, "FAIL"), (17, "PASS"), (66, "PASS"), (67, "FAIL")):
        d = r.dd_score((count,) + (0,) * 7)
        assert d["decision"] == verdict and d["observed_NO"] == count
        assert d["expected_NO"] == pytest.approx(33.35669863499141, rel=1e-14)
        assert d["model_per_cm3_s"] == pytest.approx(2.4412026149609e31, rel=1e-14)
        assert d["s6"] == pytest.approx(1.2822402761100236e24, rel=1e-14)
        assert d["s7"] == pytest.approx(2.4412024867368723e31, rel=1e-14)
        assert d["sample_variance"] == count**2 / 8
        assert d["measured_per_cm3_s"] * d["exposure_cm3_s"] == pytest.approx(count)
        assert d["low_per_cm3_s"] <= d["measured_per_cm3_s"] < d["high_per_cm3_s"]
    for counts in ((1,) * 7, (1,) * 9, (-1,) * 8, (445,) * 8, (True,) * 8):
        with pytest.raises(ValueError):
            r.dd_score(counts)


def test_dd_input_guards(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    for i in (-1, 8, True):
        with pytest.raises(ValueError):
            r.dd_seed(i)
    with pytest.raises(ValueError):
        r.run(2500, tmp_path / "trace", replica=0)
    bad = tmp_path / "bad"
    bad.write_bytes(b"x")
    monkeypatch.setattr(r, "DD_REG", bad)
    with pytest.raises(ArithmeticError, match="registration"):
        r.dd_seed(0)


def test_dd_legacy_geometry_and_replica_pins() -> None:
    assert r.geometry().root() == "f736f9de71385a75ea0fb61e99c164edcc12adda701245a76f2a793ccc19bce1"
    f = r.geometry(0)
    assert f.root() == "c28e2011a069b4ae27f6e0ac6960e7d7e883a7d7f211d2a095aa1d7350684d2d"
    assert f.species == (a.N,) * 444 + (b.O,) * 578
    assert len({f.root(), r.geometry(1).root()}) == 2
    assert f.p == (b.ZERO,) * 1022 and f.tick == 0


def test_dd_wire_components_and_admission() -> None:
    from struct import pack

    # One isolated NO, one trimer, one immature link and one isolated O2.
    links = [(0, 444, 33), (1, 445, 33), (1, 446, 33), (2, 447, 32), (448, 449, 33)]
    wire = bytes(72 * 1022) + pack("<q", len(links)) + b"".join(pack("<qqq", *e) for e in links) + bytes(8)
    row = (0,) * 9 + (1, 442, 0, 0, 573)
    snap = h.Snapshot(1022, wire, (row,))
    assert h.isolated_pairs(snap, r.DD_SP) == ((0, 444), (448, 449))
    closed = (2, 0, 0, 444, 445, 7, 2, 0, 0)
    unrelated = (4, 0, 0, 446, 447, 7, 4, 0, 1)
    e = r.dd_endpoint(snap, [closed, unrelated])
    assert e["NO_with_admission"] == 0 and e["complex_atoms"] == 3
    assert e["pair_history"] == "[[0,444,[]]]"
    for entry in ((7, 0, 0, 444, 445, 7, 4, 0, 1), (9, 0, 444, 0, 1, 6, 3, 0, 1)):
        assert r.dd_endpoint(snap, [entry])["NO_with_admission"] == 1
    for bad in (
        replace(snap, wire=wire[:-10]),
        replace(snap, rows=((0,) * 14,)),
        replace(snap, wire=wire[: 72 * 1022 + 8] + pack("<qqq", 0, 444, 34) + wire[72 * 1022 + 32 :]),
    ):
        with pytest.raises(ArithmeticError):
            h.isolated_pairs(bad, r.DD_SP)


def test_dd_poisson_limits() -> None:
    # Independent chi-square quantiles at Phi(-2) and Phi(2), divided by two.
    for count, lo, hi in (
        (0, 0.0, 3.783184333682032),
        (1, 0.023012909328963476, 5.682707562895902),
        (17, 9.78921063654819, 27.442307489139406),
        (33, 22.537416963423322, 46.63131233670271),
        (66, 50.77123913747921, 84.3493019105946),
        (3552, 3433.805460042671, 3673.2112763647674),
    ):
        assert h.poisson_2sigma(count) == pytest.approx((lo, hi), rel=1e-11)
    for bad in (-1, False):
        with pytest.raises(ValueError):
            h.poisson_2sigma(bad)


@NATIVE
def test_dd_first_block_replay() -> None:
    seed = r.dd_seed(0)
    law = bath.SpeciesRadialLaw(seed, 4096, 3000, 3000)
    f = r.geometry(0)
    vectors = h.draw_row(law, f.species, 0, 3000)
    first: list[h.Snapshot] = []
    for _ in range(2):
        engine = h.Engine(f, 3000, seed)
        try:
            start = engine.run(0)
            assert len(h.isolated_pairs(start, f.species)) == 382
            new_p, exchange = h.contact(start, f.species, vectors, True)
            block = engine.run(8, new_p)
            h.check_contact(start.end, block.rows[0], exchange)
            for row in block.rows:
                h.audit(row, block.rows[0], (0,) * 8)
            first.append(block)
        finally:
            engine.close()
    assert first[0] == first[1]


def test_dd_tables_and_hashes() -> None:
    import csv
    import json

    def read(name: str) -> list[dict[str, str]]:
        with Path(f"runs/2026-12-31_rm26b_{name}.tsv").open() as source:
            return list(csv.DictReader(source, delimiter="\t"))

    audits, series, rates = map(read, ("audit", "series", "rates"))
    assert len(audits) == 8 and len(series) == 264 and len(rates) == 1
    assert len({row["initial"] for row in audits}) == len({row["final"] for row in audits}) == 8
    for i, row in enumerate(audits):
        assert (int(row["replica"]), int(row["seed"])) == (i, r.dd_seed(i))
        assert int(row["blocks"]) == 8192 and int(row["contacts"]) == 4096
        assert int(row["peak_numerator"]) * 10 <= int(row["denominator"]) == a.DEN
        assert row["bath_sha256"] == r.DD_TAPES[i]
        assert len(bytes.fromhex(row["raw_sha256"])) == 32
        pairs = json.loads(row["pair_history"])
        assert len(pairs) == int(row["NO"])
        assert sum(bool(p[2]) for p in pairs) == int(row["NO_with_admission"])
        history = [s for s in series if int(s["replica"]) == i]
        assert [int(s["tick"]) for s in history] == list(range(0, 65537, 2048))
        assert history[0]["NO"] == "0" and history[0]["N"] == "256"
        assert all(history[-1][key] == row[key] for key in ("N", "O", "NO", "strict_NO"))
    expected = r.dd_score(tuple(int(row["NO"]) for row in audits))
    for key, val in expected.items():
        if isinstance(val, float):
            assert float(rates[0][key]) == pytest.approx(val, rel=1e-12)
        else:
            assert rates[0][key] == str(val)


def test_dd_bad_cache_rejected_before_dynamics(tmp_path: Path) -> None:
    tape = tmp_path / "truncated"
    tape.write_bytes(bytes(24))
    with pytest.raises(ArithmeticError, match="bath tape"):
        r.run(3000, tmp_path / "receipts", tape, replica=0)
    assert not (tmp_path / "receipts").exists()


@pytest.mark.skipif(not Path("experiments/_air_draw.so").is_file(), reason="build air_draw.cpp")
def test_dd_bulk_sampler_and_capacity() -> None:
    import ctypes as ct

    draw = ct.CDLL("./experiments/_air_draw.so").air_draw_batch
    draw.argtypes = [ct.c_uint64] * 6 + [ct.c_void_p]
    draw.restype = ct.c_int
    sp = (a.N, a.N, b.O)
    law = bath.SpeciesRadialLaw(123, 4096, 3000, 3000)
    buf = ct.create_string_buffer(3 * 24 * 2)
    for steps, atoms, n, size in ((32, 3, 2, 17), (32, 3, 4, 18), (31, 3, 2, 18), (32, 0, 0, 18)):
        assert draw(3000, 123, steps, atoms, n, size, buf) == -1
    assert buf.raw == bytes(len(buf))
    assert draw(3000, 123, 32, 3, 2, 18, buf) == 0
    assert buf.raw == b"".join(h.draw_row(law, sp, t, 3000) for t in (0, 16))


def test_eb_exposure_and_dual_gate() -> None:
    def score(t: int, c: int) -> dict[str, Any]:
        n = r.EB_BOXES[t]
        return r.eb_score(
            t, (c,) + (0,) * (n - 1) if c < 30 else tuple(c // n + int(i < c % n) for i in range(n)), (True,) * n
        )

    for t, mu, floor, ceiling in ((3000, 44.475595843910305, 23, 65), (2500, 43.513880130799954, 22, 66)):
        assert score(t, 0)["expected"] == pytest.approx(mu, rel=1e-13)
        assert score(t, 0)["k_lo"] == 0
        assert score(t, floor - 1)["decision"] == "FAIL"
        assert score(t, floor)["decision"] == score(t, ceiling)["decision"] == "PASS"
        assert score(t, ceiling + 1)["model_ok"] and not score(t, ceiling + 1)["ref_ok"]
    assert r.eb_score(3000, (5,) * 8, (True,) * 7 + (False,))["decision"] == "FAIL"
    assert r.eb_score(3000, (39,) + (0,) * 7, (True,) * 8)["decision"] == "FAIL"
    for row in ((True,) * 8, (2,) * 7, (-1,) * 8, (385,) * 8):
        with pytest.raises(ValueError):
            r.eb_score(3000, row, (True,) * 8)
    for temp, i in ((3000, -1), (3000, 8), (2500, 12), (2000, 0), (3000, False)):
        with pytest.raises(ValueError):
            r.eb_seed(temp, i)


def test_eb_conversion_has_three_strict_checks() -> None:
    assert h.low_conversion(100, 200, 91, 181, 9)
    for n, o, c in ((90, 181, 9), (91, 180, 9), (91, 181, 10)):
        assert not h.low_conversion(100, 200, n, o, c)
    with pytest.raises(ValueError):
        h.low_conversion(0, 200, 0, 181, 0)
    with pytest.raises(ArithmeticError):
        h.low_conversion(100, 200, 101, 181, 0)


def test_eb_passive_wire_and_simultaneous_graph() -> None:
    from struct import pack

    # IDs 0 and 1 are O, ID 2 is N. The same NO reappears after transient complexation.
    items = (
        (1, 2, 2, 0, 1, *range(18)),
        (2, 1, 0, 2),
        (2, 0, 0, 1),
        (4, 1, 0, 1),
        (5, 0, 0, 1),
        (6, 0, 0, 2),
        (7, 1, 0, 1),
        (7, 3, 0, 2),
    )
    wire = b"".join(pack("<q", v) for e in items for v in e)
    assert tuple(h.observations(wire)) == items
    graph = list(h.census_changes((b.O, b.O, a.N), ((0, 1),), items))
    assert [s.tick for s in graph] == [0, 2, 4, 5, 6, 7]
    assert graph[1].no == graph[2].no_links == {(2, 0)}
    assert not graph[2].no and not graph[2].o2 and graph[-1].o2 == {(0, 1)}
    inv = r.eb_inventory(graph, 8)
    assert (inv["N_sum"], inv["O2_sum"], inv["NO_sum"], inv["pair_exposure_sum"]) == (4, 3, 3, 3)
    assert (inv["gains"], inv["losses"], inv["first_NO"]) == (2, 2, 2)
    loss, second = r.eb_losses(graph, "test")
    assert loss["link_intact"] and loss["restored"] == 5 and loss["release"] == 6
    assert not second["link_intact"] and second["both_free"] == 6
    assert second["N_plus_O2"] == 7 and second["other_O"] == 1
    (broken,) = r.eb_breaks(graph, "test", [dict(case=7, admitted=1, tick=1, i=2, j=0, k=1)])
    assert broken["formed"] == 2 and broken["released"] == 6 and broken["free_at_release"]
    assert broken["original_target_restored"] == 7 and broken["ever_isolated"]
    for raw in (b"0", wire[:8], wire[:32], pack("<4q", 1, 4, 3, 0), wire + wire):
        with pytest.raises(ArithmeticError):
            list(h.observations(raw))
    for event in ((1, 1, 0, 1), (1, 0, 0, 2), (1, 1, 1, 3)):
        with pytest.raises(ArithmeticError):
            list(h.census_changes((b.O, b.O, a.N), ((0, 1),), (event,)))


def test_eb_stretch_and_initial_state() -> None:
    for t in r.TEMPS:
        g = Random(t)
        axes = [h.oxygen_stretch(g, t) for _ in range(256)]
        radii = [2 * b.dot(v, v) ** 0.5 / Q for v in axes]
        assert 1.17 < sum(radii) / len(axes) < 1.32 and max(radii) < 1.6
        assert min(radii) < 1.2 < max(radii)
    f = r.geometry(0, 3000)
    assert f.root() == "f8c83df54ffb85afdf26722d270518567ba945057c4129f2631035c19f29b416"
    assert f.species == r.EB_SP
    (graph,) = r.eb_graph(3000, ())
    assert len(graph.o2) == 512 and len(graph.free_n) == 384 and not graph.no
    assert {tuple(k) for k in b.neighbours(f.box, f.x)} == graph.o2


def test_eb_observer_without_native() -> None:
    import ctypes as ct
    from types import SimpleNamespace

    words = (h.L * 4)(1, 0, 1, 2)

    class Observe:
        argtypes: Any
        restype: Any

        def __call__(self, handle: Any, out: Any) -> int:
            if handle == 2:
                return 0
            ct.cast(out, ct.POINTER(h.LP))[0] = ct.cast(words, h.LP)
            return 4

    proxy: Any = SimpleNamespace(lib=SimpleNamespace(air_observe=Observe()), handle=1)
    assert h.Engine.observe(proxy) == bytes(words)
    proxy.handle = 2
    assert h.Engine.observe(proxy) == b""
    proxy.handle = None
    with pytest.raises(ValueError):
        h.Engine.observe(proxy)


@NATIVE
def test_eb_observer_seam_and_transparency() -> None:
    f = embedded(6, 100)
    seed = next(s for s in range(100) if all(a.crossing_draw(s, t, (0, 1, 2), a.ONN, 2500)[0] == 3 for t in (1, 2)))
    plain = h.Engine(f, 2500, seed)
    watched = h.Engine(f, 2500, seed)
    observations: list[h.Row] = []
    try:
        assert not watched.observe()
        for _ in range(1000):
            assert plain.run() == watched.run()
            assert plain.events == watched.events
            observations.extend(h.observations(watched.observe()))
    finally:
        plain.close()
        watched.close()
    (admitted,) = [rec for rec in observations if rec[1] == 2]
    assert admitted[2:5] == (0, 1, 2)
    for _ in range(admitted[0]):
        f = f.step()
    assert admitted[5:] == tuple(v for block in (f.x, f.p) for xyz in block for v in xyz)
    assert sum(obs[1] == 3 for obs in observations) == 1


@NATIVE
def test_eb_ledger_first_block() -> None:
    f = r.geometry(0, 3000)
    seed = r.eb_seed(3000, 0)
    law = bath.SpeciesRadialLaw(seed, 4096, 3000, 3000)
    engine = h.Engine(f, 3000, seed)
    try:
        origin = engine.run(0)
        thermal = h.draw_row(law, f.species, 0, 3000)
        p, exchange = h.contact(origin, f.species, thermal, True)
        snap = engine.run(8, p)
        h.check_contact(origin.end, snap.rows[0], exchange)
        f = replace(f, p=tuple(h.iter_unpack("<qqq", p)))
        for j, row in enumerate(snap.rows):
            if j:
                f = f.step()
            assert h.total_p(row) == f.momentum()
            assert row[0] == a._numerator(f)
        assert f.x == tuple(snap.vectors(0))
    finally:
        engine.close()


def test_eb_saved_tables() -> None:
    """Recompute the registered decisions and conditional denominators without the native engine."""
    import json

    def table(name: str) -> list[dict[str, Any]]:
        return r.eb_read(Path("runs") / f"{r.EB_NAME}_{name}.tsv")

    rows, rates, flux = table("audit"), table("rates"), table("flux")
    series, entries, losses, breaks = table("series"), table("entries"), table("losses"), table("breaks")
    assert len(rows) == 28 and len(series) == 180 and len(rates) == 2 and len(flux) == 12
    assert len({row["initial"] for row in rows}) == len({row["final"] for row in rows}) == 28
    for row in rows:
        tag = row["box"]
        assert int(row["peak_numerator"]) * 10 <= int(row["denominator"]) == a.DEN
        assert len(bytes.fromhex(row["obs_sha256"])) == len(bytes.fromhex(row["raw_sha256"])) == 32
        assert int(row["gains"]) - int(row["losses"]) == int(row["NO"])
        assert int(row["losses"]) == sum(v["box"] == tag for v in losses)
        assert int(row["link_breaks"]) == sum(v["box"] == tag for v in breaks)
        assert int(row["NO_with_admission"]) == sum(int(v["matched"]) for v in entries if v["box"] == tag)
        if tag.startswith("0_"):
            assert row["bath_sha256"] == r.DD_TAPES[int(row["replica"])]
            continue
        assert int(row["contacts"]) == 1 and json.loads(row["occupancy_sums"])[0] == int(row["NO_sum"])
        assert int(row["n6"]) == 0
        assert 8 * int(row["blocks"]) == r.EB_STEPS
        assert [int(v["tick"]) for v in series if (v["T"], v["replica"]) == (row["T"], row["replica"])] == list(
            range(0, r.EB_STEPS + 1, r.EB_STEPS // 8)
        )
    for score in rates:
        t = int(score["T"])
        boxes = [row for row in rows if row["box"].startswith(f"{t}_")]
        counts = tuple(int(v["NO"]) for v in boxes)
        small = tuple(
            h.low_conversion(r.EB_N, r.EB_O2, int(v["min_N"]), int(v["min_O2"]), int(v["max_NO"])) for v in boxes
        )
        expected = r.eb_score(t, counts, small)
        assert expected["decision"] == "PASS" and all(small)
        assert sum(counts) == {2500: 29, 3000: 51}[t]
        for key, value in expected.items():
            if isinstance(value, float):
                assert float(score[key]) == pytest.approx(value, rel=1e-12, abs=0)
            else:
                assert str(value) == score[key]
    branches = table("branches")
    admitted = {
        (e["box"], e["tick"], e["i"], e["j"], e["k"])
        for e in entries
        if e["box"].startswith("0_")
        and e["case"] == "7"
        and e["admitted"] == "1"
        and int(e["tick"]) <= r.DD_STEPS - 8192
    }
    assert len(branches) == 3 * len(admitted)
    for mode in ("DD", "radial", "free"):
        assert {(e["box"], e["tick"], e["i"], e["j"], e["k"]) for e in branches if e["mode"] == mode} == admitted
    assert all(10 * int(e["peak_numerator"]) <= a.DEN for e in branches)
def test_drift_at_one_angstrom_wraps_and_reverses() -> None:
    # An isolated nitrogen atom has no kick. Only its initial momentum drives drift.
    unit = 128 * a.MASS[a.N]
    f = a.Frame(14 * Q, (a.N,), ((13 * Q, 0, 0),), ((unit * Q, 0, 0),))
    child = f.step()
    assert child == replace(f, x=(b.ZERO,), tick=1)
    assert child.undo() == f
    # One extra transverse coordinate unit takes the squared norm to Q² + 1.
    with pytest.raises(ValueError, match="excess drift"):
        replace(f, p=((unit * Q, unit, 0),)).step()


def test_fe_equilibrium_balances_and_quotients() -> None:
    rows = r.fe_references()
    assert len(rows) == len({(result["T"], result["source"], result["closure"]) for result in rows}) == 8
    for result in rows:
        n, o, n2, o2, no = (result[s] for s in ("N", "O", "N2", "O2", "NO"))
        assert min(n, o, n2, o2, no) > 0
        assert n + 2 * n2 + no == pytest.approx(384, abs=1e-10)
        assert o + 2 * o2 + no == pytest.approx(1024, abs=1e-10)
        assert no * n / (o * n2) == pytest.approx(result["K6"], rel=1e-12)
        assert no * o / (n * o2) == pytest.approx(result["K7"], rel=1e-12)
        assert no**2 / (n2 * o2) == pytest.approx(result["K6"] * result["K7"], rel=1e-12)
        total = n + o + n2 + o2 + no
        assert result["p_bar"] == pytest.approx(total * 1.380649e-23 * result["T"] / ((64e-10) ** 3 * 1e5))
        for s in ("N", "O", "N2", "O2", "NO"):
            assert result[f"x_{s}"] == pytest.approx(result[s] / total, rel=1e-12)
        if result["closure"] == "exchange":
            assert n + o == pytest.approx(384, abs=1e-10)
            assert n2 + o2 + no == pytest.approx(512, abs=1e-10)
            assert result["bN2"] is result["bO2"] is result["bNO"] is None
        else:
            assert n2 / n**2 == pytest.approx(result["bN2"], rel=1e-12)
            assert o2 / o**2 == pytest.approx(result["bO2"], rel=1e-12)
            assert no / (n * o) == pytest.approx(result["bNO"], rel=1e-12)


@pytest.mark.parametrize("temp", [2500, 3000])
def test_fe_absolute_partition_normalization(temp: int) -> None:
    # Independent unsimplified N2 partition functions. K6/K7 alone cannot
    # detect a common factor such as a missing cm^-1 conversion or volume.
    planck, kt, volume = 6.62607015e-34, 1.380649e-23 * temp, (64e-10) ** 3
    mass = 14339 / 1024 * 1.66053906660e-27
    z_n = 4 * volume * (2 * math.pi * mass * kt / planck**2) ** 1.5
    z_n2 = volume * (4 * math.pi * mass * kt / planck**2) ** 1.5
    inertia = mass / 2 * (1.097685e-10) ** 2
    z_n2 *= 8 * math.pi**2 * inertia * kt / (2 * planck**2)
    z_n2 *= kt / (planck * 299792458 * 235857)
    z_n2 *= math.exp(9.905180 / (r.qct.KB * temp))
    model = r.fe_equilibrium(temp, "model")
    assert model["bN2"] == pytest.approx(z_n2 / z_n**2, rel=1e-12)
    ref = r.fe_equilibrium(temp, "JANAF")
    # Recover the published atomic oxygen formation free energy from activities.
    a_o = ref["x_O"] * ref["p_bar"]
    a_o2 = ref["x_O2"] * ref["p_bar"]
    g_o = -8.31446261815324 * temp * math.log(a_o / math.sqrt(a_o2)) / 1000
    assert g_o == pytest.approx({2500: 88.012, 3000: 54.327}[temp], abs=1e-10)


def test_fe_invalid_reference() -> None:
    with pytest.raises(ValueError):
        r.fe_equilibrium(2600, "JANAF")
    with pytest.raises(ValueError):
        r.fe_equilibrium(3000, "unknown")


def test_fe_canonical_tiny() -> None:
    from math import factorial

    # Independent integer partitions, including odd residual atom inventories.
    expected: dict[str, F] = {}
    z = F(0)
    for x in range(5):
        for d in range((4 - x) // 2 + 1):
            for e in range((5 - x) // 2 + 1):
                u, v = 4 - x - 2 * d, 5 - x - 2 * e
                w = F(2**d * 3**e * 5**x)
                for k in (u, v, d, e, x):
                    w /= factorial(k)
                z += w
                row = dict(
                    N=u,
                    O=v,
                    N2=d,
                    O2=e,
                    NO=x,
                    NO_N=x * u,
                    O_N2=v * d,
                    NO_O=x * v,
                    N_O2=u * e,
                    NO_falling2=x * (x - 1),
                    N2_O2=d * e,
                )
                for key, value in row.items():
                    expected[key] = expected.get(key, F(0)) + w * value
    got = r._fe_moments(4, 5, 2, 3, 5)
    assert got == pytest.approx({k: float(v / z) for k, v in expected.items()}, rel=1e-12)
    with pytest.raises(ValueError):
        r._fe_moments(4, 5, 2, 3, 0)


@pytest.mark.parametrize("temp", [2500, 3000])
@pytest.mark.parametrize("source", ["model", "JANAF"])
def test_fe_canonical_pairs(temp: int, source: str) -> None:
    eq, m = r.fe_equilibrium(temp, source), r.fe_canonical(temp, source)
    assert m["Q6"] == pytest.approx(eq["K6"], rel=1e-9, abs=0.0)
    assert m["Q7"] == pytest.approx(eq["K7"], rel=1e-9, abs=0.0)
    assert m["Q67"] == pytest.approx(eq["K6"] * eq["K7"], rel=1e-9, abs=0.0)


def test_fe_tokens_and_quotients() -> None:
    r.fe_pins()
    # One N+O2 -> NO+O then one N+NO -> N2+O.
    assert r.fe_inventory(384, 0, 0, 512, 0) == (384, 0, 0, 512, 0, 0, 0, 0, 0, 0, 196608, 0, 0)
    assert r.fe_inventory(383, 1, 0, 511, 1) == (383, 1, 0, 511, 1, 0, 0, 383, 0, 1, 383 * 511, 0, 0)
    assert r.fe_inventory(382, 2, 1, 511, 0)[5:7] == (0, 0)
    assert r.fe_inventory(381, 0, 0, 510, 2)[5:7] == (1, 2)
    for v in ((384, 0, 0, 512, 1), (381, 1, 0, 512, 0), (-1, 0, 0, 512, 0), (True, 0, 0, 512, 0)):
        with pytest.raises(ArithmeticError):
            r.fe_inventory(*v)


def test_fe_block_simultaneous_reaction_and_mutations() -> None:
    from struct import pack

    graph = {(i, i + 1) for i in range(384, 1408, 2)}
    saturated = (graph - {(384, 385)}) | {(0, 384)}
    wire = (
        bytes(9 * 1408 * 8)
        + pack("<q", 512)
        + b"".join(pack("<qqq", i, j, 33) for i, j in sorted(saturated))
        + pack("<q", 0)
    )
    before, after = (0,) * 9 + (0, 384, 0, 384, 0), (0,) * 9 + (1, 383, 1, 383, 1)
    snap = h.Snapshot(1408, wire, (before,) * 3 + (after,) * 6)
    events = pack("<8q", 3, 1, 0, 384, 3, 0, 384, 385)
    start = r.fe_inventory(384, 0, 0, 512, 0)
    end, states = r.fe_block(graph.copy(), start, events, 0, snap)
    assert end == r.fe_inventory(383, 1, 0, 511, 1)
    assert [p[4] for p in states] == [0, 0, 1, 1, 1, 1, 1, 1]
    with pytest.raises(ArithmeticError, match="phase census"):
        r.fe_block(graph.copy(), start, b"", 0, snap)
    with pytest.raises(ArithmeticError, match="outside block"):
        r.fe_block(graph.copy(), start, events, 8, snap)
    with pytest.raises(ArithmeticError, match="age extent"):
        r.fe_block(graph.copy(), start, events, 0, h.Snapshot(1408, wire[:-8], snap.rows))


def _fe_bin(i: int, no: int = 20) -> r.Record:
    # Synthetic steady tail at the stated elemental temperatures.
    den = 2 * bath.KB_DEN
    kn, ko = (round(F(3 * a.DEN * r.EB_STEPS * atoms * bath.KB_NUM * 2500, den)) for atoms in (384, 1024))
    counts = r.fe_inventory(384 - 200 - no, 1024 - 800 - no, 100, 400, no)
    point: r.Record = dict(bin=i, peak_NO=no, first_tick=1, max_defect=0)
    point.update(zip(r.FE_FIELDS, counts[:7], strict=True))
    sums = (*(v * r.EB_STEPS for v in counts), ko, kn)
    point.update(("sum_" + k, v) for k, v in zip(r.FE_SUMS, sums, strict=True))
    return point


def test_fe_stopping_and_screens() -> None:
    rows = [_fe_bin(i, 100 if i == 10 else 90) for i in range(1, 33)]
    assert not r.fe_turnover(rows[:-1]) and r.fe_turnover(rows)
    assert [r.fe_span(i) for i in (7, 9, 31, 32, 47, 48)] == [0, 8, 24, 32, 32, 48]
    s = r.fe_score(2500, rows)
    assert s["stable"] and s["thermal"] and s["positive"] and s["five_species"]
    assert s["result"] == s["point6"] == s["point7"] == "FAIL"
    assert s["Qjoint"] == pytest.approx(90 * 89 / (100 * 400))
    assert s["Q6"] == pytest.approx(90 * 94 / (134 * 100))
    assert s["Q7"] == pytest.approx(90 * 134 / (94 * 400))
    # One terminal bin above 90% is enough to censor this look.
    rows[-1] = _fe_bin(32, 91)
    assert not r.fe_turnover(rows)
    assert r.fe_score(2500, rows)["result"] == "INCONCLUSIVE"
    rows[-1] = _fe_bin(32, 1)
    assert not r.fe_score(2500, rows)["stable"]
    for row in rows[-8:]:
        row.update(sum_kin_N=0, sum_other_N=100 * r.EB_STEPS, sum_N_O2=0)
    s = r.fe_score(2500, rows)
    assert not (s["thermal"] or s["positive"] or s["five_species"])
    assert s["point7"] == "NA" and s["D7"] is None
    with pytest.raises(ValueError):
        r.fe_score(2500, rows[:7])


def test_fe_ratio_of_sums_and_transfer_boundary() -> None:
    rows = [_fe_bin(i, 100 if i == 10 else 20) for i in range(1, 33)]
    # Perturb score inputs alone to isolate the ratio test from the dynamics.
    k = r.fe_equilibrium(2500, "model")
    for i, row in enumerate(rows[-8:]):
        row.update(
            sum_NO_N=round(k["K6"] * 10**9),
            sum_O_N2=10**9,
            sum_NO_O=round(k["K7"] * 14.673 * 100),
            sum_N_O2=50 if i % 2 else 150,
        )
    s = r.fe_score(2500, rows)
    assert s["result"] == "PASS"
    assert s["D7"] == pytest.approx(14.673, rel=1e-6)
    rows[-1]["sum_NO_O"] *= 20
    assert r.fe_score(2500, rows)["result"] == "FAIL"


def test_fe_receipt_catches_wrong_tokens_and_missing_block(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    import csv
    import io

    monkeypatch.setattr(r, "EB_STEPS", 16)
    p = tmp_path / "2500.jsonl"
    ledger = io.StringIO()
    start, end = r.fe_inventory(384, 0, 0, 512, 0), r.fe_inventory(383, 1, 0, 511, 1)
    first = [8, "aa", [0] * 9, start[:7], [8 * x for x in start] + [0, 0], [], [0] * 8]
    second = [16, "bb", [0] * 9, end[:7], [5 * x + 3 * y for x, y in zip(start, end, strict=True)] + [0, 0], [], []]
    raw = h.canonical(first) + b"\n" + h.canonical(second) + b"\n"
    p.write_bytes(raw)
    row: r.Record = dict(
        T=2500,
        seed=r.eb_seed(2500, 0),
        bin=1,
        tick=16,
        chain="bb",
        raw_bytes=len(raw),
        receipt_sha256=hashlib.sha256(raw).hexdigest(),
        max_defect=0,
        last_defect=0,
        entries6=0,
        entries7=0,
        T_N=0,
        T_O=0,
    )
    row.update(zip(r.FE_FIELDS, end[:7], strict=True))
    totals = [13 * x + 3 * y for x, y in zip(start, end, strict=True)] + [0, 0]
    row.update(("sum_" + k, v) for k, v in zip(r.FE_SUMS, totals, strict=True))
    r.fe_verify(tmp_path, 2500, [row], csv.writer(ledger))
    data = list(csv.reader(io.StringIO(ledger.getvalue())))
    assert len(data) == 1 and data[0][:6] == ["16", "383", "1", "0", "511", "1"]
    assert int(data[0][10]) == 3  # three NO phases in the transition block
    for i, value, reason in (
        (3, start[:6] + (1,), "endpoint tokens"),
        (4, [0] * 15, "phase tokens"),
        (2, [a.DEN] + [0] * 8, "sequence"),
        (1, "ac", "hash"),
    ):
        bad = list(second)
        bad[i] = value
        p.write_bytes(h.canonical(first) + b"\n" + h.canonical(bad) + b"\n")
        with pytest.raises(ArithmeticError, match=reason):
            r.fe_verify(tmp_path, 2500, [row], csv.writer(ledger))
    p.write_bytes(h.canonical(second) + b"\n")
    with pytest.raises(ArithmeticError, match="sequence"):
        r.fe_verify(tmp_path, 2500, [row], csv.writer(ledger))


def test_fe_cli_references_only(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    import sys

    monkeypatch.setattr(sys, "argv", ["thermal_no", str(tmp_path), "--rm32", "--stage", "references"])
    r.main()
    for key, n in (("equilibrium", 8), ("canonical", 4)):
        data = r.eb_read(tmp_path / f"{r.FE_NAME}_{key}.tsv")
        assert len(data) == n
    for args in (
        ["--stage", "references"],
        ["--rm32", "--jobs", "0"],
        ["--rm32", "--stage", "reproduce"],
        ["--rm32", "--cache", str(tmp_path)],
    ):
        monkeypatch.setattr(sys, "argv", ["thermal_no", str(tmp_path), *args])
        with pytest.raises(SystemExit):
            r.main()


@pytest.mark.parametrize("temp", (2500, 3000))
def test_fe_archived_blocks_and_score(temp: int) -> None:
    """Rebuild all bin totals from sparse blocks without a native library or the raw JSONL."""
    prefix = "runs/" + r.FE_NAME
    rows = [v for v in r.fe_read_bins(Path(prefix + "_series.tsv")) if v["T"] == temp]
    assert len(rows) == {2500: 112, 3000: 96}[temp]
    blocks = iter(r.eb_read(Path(f"{prefix}_blocks_{temp}.tsv")))
    block = next(blocks, None)
    state: h.Row = (384, 0, 0, 512, 0, 0, 0)
    tick = 0
    for i, row in enumerate(rows, 1):
        assert row["tick"] == i * r.EB_STEPS
        assert row["max_defect"] * 10 <= a.DEN
        assert row["seed"] == r.eb_seed(temp, 0)
        assert r.fe_turnover(rows[:i]) == (i == len(rows))
        sums = [0] * 7
        while block and int(block["tick"]) <= row["tick"]:
            end = int(block["tick"])
            assert end % 8 == 0 and end > tick
            for j, v in enumerate(state):
                sums[j] += (end - tick - 8) * v
            state = r.fe_inventory(*(int(block[k]) for k in r.FE_FIELDS[:5]))[:7]
            u, v, d, e, x = (int(block["sum_" + k]) for k in r.FE_FIELDS[:5])
            subtotal = (u, v, d, e, x, 3072 - u - 2 * d - x, 8192 - v - 2 * e - x)
            assert min(subtotal) >= 0
            for j, amount in enumerate(subtotal):
                sums[j] += amount
            tick = end
            block = next(blocks, None)
        for j, k in enumerate(r.FE_FIELDS):
            assert state[j] == row[k]
            assert sums[j] + (row["tick"] - tick) * state[j] == row["sum_" + k]
        tick = row["tick"]
    assert block is None
    score = r.fe_score(temp, rows)
    (saved,) = (s for s in r.eb_read(Path(prefix + "_scores.tsv")) if int(s["T"]) == temp)
    assert {k: str(v) for k, v in score.items()} == saved
    assert score["result"] == "INCONCLUSIVE" and score["failed_screens"] == "thermal,stable"
    assert score["point6"] == score["point7"] == "FAIL"
