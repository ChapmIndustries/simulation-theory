"""Differential tests for the RM-9 specialization and the complete bath step."""
from __future__ import annotations

import json
from dataclasses import replace
from hashlib import sha256
from pathlib import Path
from random import Random

import pytest

from simtheory import mixture_shell as mix
from simtheory import water_census as wc
from simtheory.contracts import heat_bath2 as h
from simtheory.contracts import reactive_bend as b
from simtheory.reactive_fast import forces
from simtheory.rm9_bath import LAW, draw, initial, mask

native = pytest.importorskip("simtheory._rm9")
from experiments import rm9


def test_product() -> None:
    r, p = (initial(side).gas for side in "RP")
    assert r == mix.genesis()
    assert r.species == p.species and r.p == p.p and r.momentum() == p.momentum() == b.ZERO
    assert p.root().hex() == "f1ec001fb2efd87e9eec48d456f0f9466d8864ede9c392eaf2edea4423a16939"
    f = rm9.force(p.species, p.x)
    assert f.potential == -5327650273006865502 * 128
    c, waters, _ = wc.census(p.species, f.bonds)
    assert len(waters) == c[5] == 128
    assert c[6:] == (0, 0, 0, 0)
    assert f == forces(p)
    with pytest.raises(ValueError):
        initial("A")


def test_plan(monkeypatch: pytest.MonkeyPatch, tmp_path) -> None:
    from simtheory import rm9_bath
    target = tmp_path / "bad.md"
    target.write_bytes(rm9_bath.PLAN.read_bytes() + b" ")
    monkeypatch.setattr(rm9_bath, "PLAN", target)
    with pytest.raises(ValueError):
        initial("P")


def compare(s: b.State) -> None:
    ref = forces(s)
    assert rm9.force(s.species, s.x, 0) == ref
    assert rm9.force(s.species, s.x, 1) == ref


@pytest.mark.parametrize("side", ["R", "P"])
def test_core(side: str) -> None:
    s = initial(side).gas
    rng = Random(291209)
    for span in (1, 10000, b.Q//25, b.Q//8, b.Q//2, 2*b.Q):
        rows = [[(v+rng.randint(-span, span)) % s.box for v in a] for a in s.x]
        compare(replace(s, x=tuple((x, y, z) for x, y, z in rows)))


def tiny(kinds: tuple[int, ...], xyz: list[b.Vector]) -> b.State:
    # Pad to 384 with isolated spectator atoms. Force code depends only on
    # the local element, not on the overall stoichiometry.
    from itertools import product
    rest = [(u*b.Q, v*b.Q, w*b.Q) for u, v, w in product(range(1, 24, 3), repeat=3)
            if min(u, 24-u) >= 5 or min(v, 24-v) >= 5 or min(w, 24-w) >= 5]
    n = mix.N-len(kinds)
    return b.State(mix.BOX, kinds+(b.H,)*n, tuple(xyz+rest[:n]), (b.ZERO,)*mix.N)


@pytest.mark.parametrize("kind", range(3))
def test_cutoffs(kind: int) -> None:
    species = ((0, 0), (0, 1), (1, 1))[kind]
    for centi in (100, *b.PARAM[kind][3:]):
        for eps in (-2, -1, 0, 1, 2):
            d = centi * b.Q // 100 + eps
            compare(tiny(species, [b.ZERO, (mix.BOX-d, 0, 0)]))


def test_screens() -> None:
    # Probe well inside the onset taper too. At a few lattice units
    # from its zero the pair contribution can already round to zero.
    for delta in (-b.Q//25, -3, -1, 0, 1, 3):
        x = 135*b.Q//200 + delta
        compare(tiny((1, 0, 0), [b.ZERO, (x, b.Q//2, 0), (mix.BOX-x, b.Q//2, 0)]))
    # Two competing O centres, then a short unscreened HH contact.
    compare(tiny((0, 1, 1, 0), [(0, 0, 0), (b.Q//2, 0, 0), (b.Q//2, b.Q, 0), (b.Q, 0, 0)]))


def test_mask() -> None:
    for t in (4095, 4096, 9021, 28672, 97777, 655359):
        assert mask(t) == tuple(i for i in range(384) if h._draw(LAW, t, i, 1, b.ZERO) is not None)


@pytest.mark.parametrize("side", ["R", "P"])
def test_step(side: str) -> None:
    s = initial(side).gas
    for t in (0, 4096, 9156, 28672, 531264):
        s = replace(s, tick=t)
        f = forces(s)
        x, p, data, m, recoil, total = native.run(rm9.TABLE, s.species, s.x, 1, s.p, f.kick, t, mask(t), draw)
        defect, value = rm9.audit(h.energy(s, f), f.potential, data[0], m)
        g = b.Evaluation(*data)
        next_gas = b.State(s.box, s.species, x, p, t+1)
        child = h.Ledger(next_gas, LAW, m[5], defect, recoil, len(mask(t)))
        assert h.advance(h.Ledger(s, LAW)) == child
        assert total == next_gas.momentum()
        assert g == forces(next_gas)
        assert next_gas.energy(g) * h.DEN == value
        assert m[6] == sum(h.FACTOR[e]*b.dot(z, z) for e, z in
                           zip(s.species, b.plus(b.plus(p, p), g.kick), strict=True))
        s = child.gas


def test_bad_step() -> None:
    s = initial("P").gas
    f = forces(s)
    args = (rm9.TABLE, s.species, s.x, 1)
    with pytest.raises(ValueError):
        native.run(*args, ((1 << 46, 0, 0), *s.p[1:]), f.kick, 0, (), draw)
    with pytest.raises(ValueError):
        native.run(*args, s.p, f.kick, 0, (384,), draw)
    with pytest.raises(ArithmeticError):
        native.run(*args, s.p, f.kick, 0, (1,), draw)
    for metric in ((1, 0, 10, 0, 0, 0, 0), (0, 0, 0, 0, 1, 0, 0), (1, 0, 0, 1, 1, 0, 0)):
        with pytest.raises(ArithmeticError):
            rm9.audit(0, 0, 0, metric)


@pytest.mark.parametrize("side", ["R", "P"])
def test_movie(side: str) -> None:
    path = Path(f"runs/2026-12-29_rm9_{side}.json")
    doc = json.loads(path.read_bytes())
    wc.validate_movie(doc)
    s = initial(side).gas
    assert doc["overview"][0] == json.loads(rm9.encode(rm9.frame(s, forces(s))))
    if side == "R":
        old = json.loads(Path("runs/2026-12-29_rm7.json").read_bytes())
        assert doc["detail"] == old["detail"]
        assert doc["overview"][:len(old["overview"])] == old["overview"]
    else:
        assert doc["detail"][0] == doc["overview"][0]


def test_receipts() -> None:
    data = json.loads(Path("runs/2026-12-29_rm9_receipts.json").read_bytes())
    assert data["plan_sha256"] == rm9.PLAN_SHA and data["forecast_sha256"] == rm9.FORECAST_SHA
    assert data["denominator"] == h.DEN and data["block"] == 4096
    assert tuple(data["labels"]) == wc.LABELS
    assert rm9.score(data["R"], data["P"], rm9.checks()) == data["gates"]
    for side in "RP":
        a = data[side]
        raw = Path(f"runs/2026-12-29_rm9_{side}.json").read_bytes()
        assert sha256(raw).hexdigest() == a["movie_sha256"]
        frames = json.loads(raw)
        rows = a["checkpoints"]
        assert len(rows) == 1 + a["tick"]//4096
        trace = sha256()
        for row, frame in zip(rows, frames["overview"], strict=True):
            trace.update(bytes.fromhex(row["ledger_root"]))
            assert row["gas_root"] == frame["root"] and row["tick"] == frame["t"]
            counts = wc.census(tuple(frames["species"]), tuple(map(tuple, frame["bonds"])))[0]
            assert list(counts) == row["counts"]
            assert row["heat"] + row["defect"] + row["final"] == a["initial"]
            assert all(u == -v for u, v in zip(row["momentum"], row["recoil"], strict=True))
        assert trace.hexdigest() == a["checkpoint_trace"]
        assert all(x == a[k] for k, x in rows[-1].items() if k != "sums")
        assert sum(r["sums"][11] for r in rows[1:]) == a["major"]
        for j in range(4):
            span = rows[-16:][4*j:4*j+4]
            assert [sum(r["sums"][k] for r in span) for k in range(12)] == a["quarters"][j]
