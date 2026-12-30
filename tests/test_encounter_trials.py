"""RM-16 artificial examples only. No empirical template or trial seed."""

from dataclasses import replace
from fractions import Fraction
from hashlib import sha256
from math import hypot

import pytest

from simtheory import encounter_trials as e
from simtheory import ignited
from simtheory.contracts import reactive_bend as b
from simtheory.contracts import reactive_subcycle as sub
from simtheory.contracts.reactive_md import ATCT, TRANSFER


def point(x: float, y: float = 0.0) -> b.Vector:
    return round(x * b.Q) % e.BOX, round(y * b.Q) % e.BOX, 0


X = (point(-0.37), point(0.37), point(2.0), point(2.97))


def test_exact_incidence_kinetics() -> None:
    # Equal A velocities, stationary B. Incoming x, transverse y in ratio 4:3.
    n = (1 << 22) * e.MH
    u = ((4 * n, 3 * n, 0),) * 2 + (b.ZERO, b.ZERO)
    offset = 2 * b.Q + Fraction(X[3][0] - X[2][0]) * e.MH / e.B
    velocity = Fraction(n, e.MH)
    r2, v2, rv = e.incidence(X, u)
    assert r2 == (e.AB * offset) ** 2
    assert v2 == 25 * (e.AB * velocity) ** 2
    assert rv == -4 * e.AB**2 * offset * velocity
    assert e.incident_bin(r2, v2, rv) == 1
    got = e.geometry(X, u)
    reduced = Fraction(e.A * e.B, e.A + e.B)
    scale = reduced * velocity**2 / (1024 * b.U)
    assert got["Krel_eV"] == float(25 * scale)
    assert got["Kparallel_eV"] == float(16 * scale)
    assert got["r_A"] == pytest.approx(float(offset / b.Q))
    assert got["b_A"] == pytest.approx(float(3 * offset / (5 * b.Q)))
    # The OH now straddles the seam instead. Add a common velocity too.
    x = tuple(((a - 5 * b.Q // 2) % e.BOX, c, d) for a, c, d in X)
    drifted = tuple((a, c, d + 31 * b.MASS[k]) for (a, c, d), k in zip(u, e.SP, strict=True))
    assert e.incidence(x, drifted) == (r2, v2, rv)


def test_incident_bins() -> None:
    assert [e.incident_bin(k, 4, -k) for k in (4, 3, 2, 1)] == [0, 1, 2, 3]
    assert e.incident_bin(100, 100, -1) == 3
    assert e.incident_bin(10, 10, 0) == e.incident_bin(10, 10, 3) == -1
    assert e.incident_bin(0, 0, 0) == -1


@pytest.mark.parametrize("bucket", range(4))
def test_redraw(bucket: int) -> None:
    fresh, elapsed = e.draw(X, 17, bucket)
    gas = replace(fresh, p=(b.ZERO,) * 4)
    for i in range(elapsed + 1):
        raw = ignited.redraw(gas, gas.p, 17, i)
        assert (e.incident_bin(*e.incidence(X, raw.p)) == bucket) == (i == elapsed)
    assert raw == fresh
    with pytest.raises(ValueError, match="incidence bin"):
        e.draw(X, 17, -1)


def test_recrossing_identity_and_dwell() -> None:
    tracker = e.Outcome()
    tracker.update(0, e.INITIAL, X)
    tracker.update(1, ((1, 2),), X)
    tracker.update(2, ((0, 1), (1, 3)), X)
    assert tracker.label() == "non-reactive"
    assert tracker.report()["unresolved"] == 1 and tracker.first_product is None
    tracker.update(3, e.INITIAL, X)
    tracker.update(4, e.PRODUCTS[0], X)
    tracker.update(5, e.INITIAL, X)
    assert tracker.first_cross == 1 and tracker.restore == 3 and tracker.first_product == 4
    assert tracker.label() == "recrossing" and tracker.terminal == 0
    assert tracker.report()["endedProduct"] == 1 and tracker.report()["unresolved"] == 0
    for t in range(6, 16):
        tracker.update(t, e.PRODUCTS[0], X)
    for t in range(16, 143):
        tracker.update(t, e.PRODUCTS[1], X)
    assert tracker.longest == tracker.terminal == 127 and tracker.label() == "recrossing"
    tracker.update(143, e.PRODUCTS[1], X)
    assert tracker.longest == 128 and tracker.label() == "reactive"
    tracker.update(144, (), X)
    assert tracker.label() == "recrossing" and tracker.longest == 128
    assert tracker.terminal == 0 and tracker.report()["unresolved"] == 1


def test_geometric_reach_is_not_a_bond() -> None:
    tracker = e.Outcome()
    tracker.update(0, e.INITIAL, X)
    tracker.update(1, e.INITIAL, (point(0), point(0.7), point(-1.42, -0.1), point(-1.8)))
    tracker.update(2, e.INITIAL, (point(0), point(0.7), point(-1.4, -0.1), point(-1.8)))
    assert tracker.label() == "non-reactive" and tracker.first_cross is None
    report = tracker.report()
    assert report["first168"] == 0 and report["first142061"] == 2
    assert report["minOH_A"] == pytest.approx(hypot(1.4, 0.1))
    assert report["cosOHH"] == pytest.approx(-1.4 / hypot(1.4, 0.1))
    assert report["incoming"] == 0 and report["t_minOH"] == 2


def test_restore_compressed_ids() -> None:
    p = ((128 * e.MH, 0, 0), b.ZERO, b.ZERO, b.ZERO)
    frame = b.State(e.BOX, e.SP, X, p)
    part = b.State(e.BOX, e.SP[1:], X[1:], p[1:])
    views = [(replace(part, tick=k), ((1, 2),)) for k in range(9)]
    expanded = list(e.lift(frame, (1, 8, 8, 8), views))
    assert expanded[8][0][0][0] == (X[0][0] + 8) % e.BOX
    assert expanded[8][1] == ((2, 3),)
    with pytest.raises(ValueError, match="missing observation"):
        list(e.lift(frame, (1, 8, 8, 8), views[:-1]))


def test_receipts_and_stagger() -> None:
    centered, _ = e.draw(X, 8, 1)
    starts = []
    for version, law in ((8, ATCT), (9, TRANSFER)):
        f = law.forces(centered)
        r = b.plus(centered.p, f.kick, -1)
        s = law.genesis(sub.Subcycle(8, replace(centered, p=r)), ignited.BAND)
        starts.append(s.root())
        receipt = law.audit_block(s)
        row = e.branch(centered, version, 8)
        assert row["startRoot"] == s.root() and row["finalRoot"] == receipt.state.root()
        assert row["trace"] == sha256(bytes.fromhex(receipt.root())).hexdigest()
        assert row["outcome8"] == "non-reactive"
    assert starts[0] != starts[1]
    with pytest.raises(ValueError, match="isolated template"):
        e.branch(replace(centered, x=(point(10), *X[1:])), 8, 8)
