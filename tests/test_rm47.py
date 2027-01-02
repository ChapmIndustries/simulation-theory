"""Native-free law 29 fixtures, accounting checks and RM-47 gate tests."""

from __future__ import annotations

import ctypes as ct
import math
from dataclasses import replace
from fractions import Fraction
from types import SimpleNamespace
from typing import Any
from unittest.mock import patch

import pytest

import rm47_replay as rm
from simtheory import mixed_native as mb
from simtheory.contracts import reactive_bend as b
from simtheory.contracts import reactive_subcycle as sub
from simtheory.contracts.reactive_md import ABSTRACTION as law, abstraction as ab, bond_order as bo, carbon, mixed

H, O, C, Q, U, F = b.H, b.O, carbon.C, b.Q, b.U, carbon.F
BOX = rm.me.BOX
CHH = (C, H, H)
CHO = (C, H, O)


def place(*coords: b.Vector) -> sub.Vecs:
    return tuple(sub.vector(*(BOX // 2 + b.nearest(z * Q, 1000) for z in p)) for p in coords)


def delta(sp: tuple[int, ...], pts: sub.Vecs) -> int:
    g = mixed.neighbours(BOX, pts)
    new = ab.evaluate(sp, g)
    old = bo.evaluate(sp, g)
    assert new.bonds == old.bonds
    assert law.potential(sp, g) == new.potential
    return new.potential - old.potential


def test_three_half_contacts() -> None:
    # At y=1/2 the atomic bell is 16/27 of its maximum, water is half.
    base = [(0, 0, 0), (1060, 0, 0)]
    for sp, tail, expected in (
        (CHH, [(2460, 0, 0)], -1.191 * 16 / 27),
        (CHO, [(2610, 0, 0)], -0.343 * 16 / 27),
        ((*CHO, H), [(2610, 0, 0), (3579, 0, 0)], 0.932 / 2),
    ):
        assert math.isclose(delta(sp, place(*base, *tail)) / U, expected, abs_tol=2e-8)
    assert delta(CHH, place(*base, (2761, 0, 0))) == 0
    assert delta(CHO, place(*base, (2861, 0, 0))) == 0
    assert delta(CHH, place(*base, (0, 1010, 0))) == 0


@pytest.mark.parametrize(
    "sp,coords",
    [
        (CHH, ((0, 0, 0), (1624, 60, -50), (2910, 87, 29))),
        (CHO, ((0, 0, 0), (1055, 0, 0), (1360, 1470, 10))),
        ((*CHO, H), ((0, 0, 0), (1070, 0, 0), (2440, 562, 180), (3780, 967, -120))),
        ((*CHO, H), ((0, 0, 0), (1140, 0, 0), (1850, 1240, 110), (2800, 1240, 110))),
    ],
)
def test_gradient_and_order(sp: tuple[int, ...], coords: sub.Vecs) -> None:
    pts = place(*coords)
    edges = mixed.neighbours(BOX, pts)
    ev = ab.evaluate(sp, edges)
    old = bo.evaluate(sp, edges)
    assert ev != old
    assert all(sum(k) == 0 for k in zip(*ev.kick, strict=True))
    rev = ab.evaluate(sp[::-1], mixed.neighbours(BOX, pts[::-1]))
    assert rev.kick[::-1] == ev.kick and ev.potential == rev.potential
    step = Q >> 14
    for i, p in enumerate(pts):
        for axis in range(3):

            def energy(d: int, i: int = i, axis: int = axis, p: b.Vector = p) -> int:
                shifted = list(pts)
                shifted[i] = sub.vector(*(v + (d if k == axis else 0) for k, v in enumerate(p)))
                return delta(sp, tuple(shifted))

            fd = (energy(-step) - energy(step)) * Q / (2 * step * U)
            impulse = (ev.kick[i][axis] - old.kick[i][axis]) / (1 << 28)
            assert math.isclose(impulse, fd, abs_tol=3e-5, rel_tol=3e-5)


def test_noninteracting_fragments_and_ids() -> None:
    x = place((0, 0, 0), (1060, 0, 0), (2530, 10, 0))
    far = place((7800, 0, 0), (8800, 0, 0))
    a = ab.evaluate(CHO, mixed.neighbours(BOX, x))
    c = bo.evaluate((H, O), mixed.neighbours(BOX, far))
    both = ab.evaluate((*CHO, H, O), mixed.neighbours(BOX, x + far), ids=(11, 2, 5, 18, 19))
    assert both.potential == a.potential + c.potential and both.kick == a.kick + c.kick
    assert ab.evaluate((C, H), {}).potential == 0


def test_receipts_and_reversal() -> None:
    assert (law.ID, law.RULESET, law.DOMAIN) == (29, 0x434D001C, b"st-chem-v28")
    args = BOX, CHO, place((0, 0, 0), (1060, 0, 0), (2580, 20, 0)), (b.ZERO,) * 3
    f = ab.Frame(*args, seed=18, temperature=2500)
    old = bo.Frame(*args, seed=18, temperature=2500)
    assert f.root() != old.root() and f == f.step().undo()
    state = law.start(f, Fraction(1, 10))
    assert isinstance(state.frame, ab.Frame)
    assert state.frame.seed == 18 and state.frame.temperature == 2500
    r = law.audit_block(state)
    assert law.verify(state, r) == r.state and law.undo(r) == state
    assert r.root() != state.root()
    assert state.frame.momentum() == r.state.frame.momentum()
    for wrong in (f.step(), old):
        with pytest.raises(ValueError):
            law.start(wrong, 1)
    with pytest.raises(ValueError):
        law.verify(state, replace(r, parent="0" * 64))


def test_registration_and_gates() -> None:
    rm.check()
    assert rm.gate(1 / 3, 70, 100) == (True, True)
    assert rm.gate(3, 130, 100) == (True, True)
    assert rm.gate(3.001, 69.999, 100) == (False, False)
    assert rm.gate(1, rm.lb.activation([0.0, 1.0, 2.0]), 1) == (True, False)
    keys = [k for w in range(20) for k in rm.keys(w)]
    assert len(set(keys)) == len(keys) == 24320
    assert {a[1:] for a in keys if a[0] == 29} == {a[1:] for a in keys if a[0] == 28}
    assert min(a[-1] for a in keys) == 50000
    assert max(a[-1] for a in keys) < 95047


@pytest.mark.parametrize("tag", [28, 29])
def test_ffi_dispatch_without_native_code(tag: int) -> None:
    # A stub provides only a zero-step wire. The actual kernel is compared
    # to 64 Python steps by the explicit parity command.
    f, *_ = rm.launch(tag, 0, 1, 95048)
    ev = f.forces()

    def zero(*args: Any) -> None:
        kick, wire, stat, _, params = args[-5:]
        assert stat[8] == tag - 23
        assert list(params)[13:16] == [b.nearest(m * F, 1000) for m in ab.MEV]
        for k, v in enumerate(a for p in ev.kick for a in p):
            kick[k] = v
        ct.memmove(wire, mb.energy(f, ev).to_bytes(16, "little", signed=True), 16)

    with patch.object(mb, "library", return_value=(SimpleNamespace(mixed_segment=zero), None, None, None)):
        u, v, raw, _ = mb.advance(f, 0)
        assert u == f and v == ev and len(raw) == 32


def test_path_energies_and_panel_release() -> None:
    import csv

    with (rm.RUNS / f"{rm.PREFIX}_barriers.tsv").open() as f:
        rows = list(csv.DictReader(f, delimiter="\t"))
    assert len(rows) == 6
    for row in rows:
        c = next(t for t in rm.me.CHANNELS if t.name == row["X"])
        pt = rm.me.Image(*(int(row[k]) for k in ("r_Q", "s_Q", "w_Q")))
        model = rm.MODELS[int(row["law"])]
        g = mixed.neighbours(BOX, rm.me.points(c, pt))
        value = model.evaluate(rm.me.CH4 + c.reagent, g).potential
        assert math.isclose((value - int(row["zero_U"])) / U * rm.me.KCAL, float(row["peak"]), abs_tol=1e-8)
        if model is bo:
            with rm.surface(bo):
                terms = rm.diagnose(c, pt, int(row["zero_U"]))
                assert math.isclose(sum(terms[3:7]), float(row["peak"]), abs_tol=1e-8)
    baseline = (rm.RUNS / "2027-01-01_rm44.tsv").read_text().splitlines()[1:51]
    new = (rm.RUNS / f"{rm.PREFIX}_panel.tsv").read_text().splitlines()[1:]
    assert len(new) == 50
    assert all(x[2:] == y[2:] and y.startswith("29\t") for x, y in zip(baseline, new, strict=True))


def test_ethane_recheck() -> None:
    import csv

    with (rm.RUNS / f"{rm.PREFIX}_holdouts.tsv").open() as f:
        rows = list(csv.DictReader(f, delimiter="\t"))
    assert {r["X"] for r in rows} == {"OH", "H"}
    for row in rows:
        c = next(t for t in rm.me.CHANNELS if t.name == row["X"])
        w, cc = int(row["w_Q"]), int(row["CC_Q"])
        zero = rm.eth_endpoint(c, rm.ethane(c, w, 3 * Q, w, cc), False)
        prod = rm.eth_endpoint(c, rm.ethane(c, 3 * Q, c.product_s, w, cc), True)
        assert math.isclose((prod - zero) / U * rm.me.KCAL, float(row["product"]), abs_tol=1e-8)
        xy = rm.ethane(c, int(row["CH_Q"]), int(row["HX_Q"]), w, cc)
        peak = (rm.eth_eval(rm.ETH + c.reagent, xy).potential - zero) / U * rm.me.KCAL
        assert math.isclose(peak, float(row["peak"]), abs_tol=1e-8)
        assert (abs(peak - float(row["ref"])) <= 3) == (row["result"] == "PASS")


def test_scores_from_paired_counts() -> None:
    import csv

    def read(which: str) -> list[dict[str, str]]:
        with (rm.RUNS / f"{rm.PREFIX}_{which}.tsv").open() as f:
            return list(csv.DictReader(f, delimiter="\t"))

    pairs, rates, scores = read("pairs"), read("rates"), read("scores")
    assert len(scores) == 6 and len(rates) == 18
    assert sum(int(r["n"]) for r in pairs) * 2 == sum(int(w["rows"]) for w in read("waves"))
    for score in scores:
        j = rm.lb.NAMES.index(score["X"])
        ks: list[float] = []
        for t in rm.lb.TEMPS:
            cell = [r for r in pairs if r["X"] == score["X"] and int(r["K"]) == t]
            num = sum(int(r["n"]) for r in cell)
            hits = sum(int(r["n"]) for r in cell if r["fate" + score["law"]] == "hit")
            rate = next(r for r in rates if r["law"] == score["law"] and r["X"] == score["X"] and int(r["K"]) == t)
            assert num == int(rate["n"]) and hits == int(rate["hits"])
            ks.append(hits * rm.lb.scale(j, t) / num)
            assert math.isclose(ks[-1], float(rate["k"]), rel_tol=1e-9)
        target = rm.lb.activation([rm.lb.reference(j, t) for t in rm.lb.TEMPS])
        assert target is not None
        ea = rm.lb.activation(ks)
        ok, slope = rm.gate(ks[1] / rm.lb.reference(j, 1500), ea, target)
        assert score["rate"] == rm.lb.result(ok) and score["slope"] == rm.lb.result(slope)
        assert score["joint"] == rm.lb.result(ok and slope)
        if ea is None:
            assert score["Ea_kJmol"] == "NA"
        else:
            assert math.isclose(ea, float(score["Ea_kJmol"]), rel_tol=1e-9)
