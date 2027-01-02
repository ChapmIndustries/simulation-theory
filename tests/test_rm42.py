"""Scalar checks of the RM-42 clocks, absorber, retardation and publication."""

from csv import DictReader
from fractions import Fraction as F
from math import isclose, pi

import pytest

from experiments import rm39_capture as r


def test_registration_and_strict_spreads() -> None:
    r.verify_42()
    assert r.spread_42([F(100), F(104)]) == (F(1, 25), True)
    assert r.spread_42([F(105), F(100)]) == (F(1, 20), False)
    assert not r.spread_42([F(1), F()])[1]
    assert not r.spread_42([])[1]


@pytest.mark.parametrize("s", (16, 32, 64))
def test_physical_clock_and_micro_work(s: int) -> None:
    box = r.Mesh(12, 2)
    frame = r.incident(box, r.LOW, scale=2*s)
    # Remove the initial velocity to isolate two equal, opposite electric impulses.
    at_rest = r.replace(frame, p=(r.md.ZERO, r.md.ZERO))
    kick = 4096*r.md.MASS[0]
    end, we, wm = r.microflight(at_rest, kick, s)
    assert end.p[0][0] == 2*s*kick and end.momentum() == r.md.ZERO
    assert wm == 0 and we == F(kick**2, r.DEN)
    assert end.x[0][0]-frame.x[0][0] == 2048
    if s == 32:
        assert (end, we, wm) == r.ce._subcycle(at_rest, ((kick, 0, 0), (-kick, 0, 0)))


def test_registered_sponge_width_limit() -> None:
    # Use the registered width directly so changing the cap cannot change this test.
    p = r.Probe(32, 128)
    p.absorb(128**2)
    assert p.sink == [0, r.UNIT]
    for width in (-1, 129):
        with pytest.raises(ValueError, match="clock or layer"):
            r.Probe(32, width)


def test_sponge_local_loss_and_wrap_cut() -> None:
    field = r.EMState.vacuum(12, 12)
    field.bz[4][0] = 100
    field.bz[5][1] = -68
    field.ex[2][-1] = 77
    field.ey[-1][4] = 88
    p = r.Probe(32, 2)
    updated = field.step()
    p.correct(field, updated)
    assert updated.bz[4][0] == 60 and updated.bz[5][1] == -60
    assert p.sink == [0, r.UNIT*(160**2+128**2//4)]
    assert updated.ex[2][-1] == 77 and updated.ey[-1][4] == 88
    assert updated.gauss_residuals() == field.gauss_residuals()
    with pytest.raises(ValueError, match="sink"):
        p.absorb(-1)


def test_detector_timing_current_and_sign() -> None:
    box = r.Mesh(12, 2)
    p = r.Probe(32, 0)
    p.start(box)
    assert {z[3] for z in p.faces} == {5, 6}
    k, b, sign, lag, _ = p.faces[0]
    box.a[k] += 11
    box.a[b] = 13
    p.observe(box, lag+1, sign*143, F(1, 4))
    assert p.current[-1] == -F(1, 28) and p.aligned[1] == sign*143
    with pytest.raises(ValueError, match="face replay"):
        p.observe(box, lag+2, 0, F())


def test_history_kernel_normalization_and_memory() -> None:
    # A constant slope a from zero gives integral 2 a sqrt(u).
    # For J=t over two ticks the exact time mean is g/(2 pi c²).
    estimate = r.planar_mean([F(), F(1), F(2)], 16)
    assert isclose(estimate, 98/pi, rel_tol=1e-14)
    # A constant current over the second tick has a nonzero inherited tail.
    one = r.planar_mean([F(), F(1)], 16)
    tail = r.planar_mean([F(), F(1), F(1)], 16)
    assert one/2 < tail < one
    with pytest.raises(ValueError, match="current segment"):
        r.planar_mean([F(1), F(2)], 16)


def test_rm42_tables() -> None:
    def table(name: str) -> list[dict[str, str]]:
        with r.PLAN_42.with_name(f"2027-01-01_rm42_{name}.tsv").open(encoding="ascii") as fp:
            return list(DictReader(fp, delimiter="\t"))

    rows = table("cases")
    assert len(rows) == 10
    assert {z["case"] for z in rows} == {"768_32_0"} | {
        f"{n}_{s}_128" for n in (768, 1152, 1536) for s in (16, 32, 64)
    }
    for row in rows:
        assert row["pass"] == "1" and int(row["T"]) == int(row["outer"].split(",")[0])
        assert F(row["peak_abs_closed_meV"]) < F(7, 80) and F(row["depth_meV"]) > F(7, 40)
        assert len(row["sha256"]) == len(row["diagnostic_sha256"]) == 64
    for field in ("T", "Phi_meV"):
        vals = [F(z[field]) for z in rows]
        assert min(vals) > 0 and 20*max(vals) < 21*min(vals)
    events = table("events")
    assert len(events) == 20
    for event in events:
        vals_e = [F(event[k+"_meV"]) for k in ("pair_loss", "Phi", "bare_loss", "full_flux",
                                               "interior_change", "open_drift", "D", "closed_drift")]
        loss, phi, bare, full, inside, drift, sink, closed = vals_e
        assert abs(loss-phi) < F(7, 80) and abs(bare-full-inside) < F(7, 80)
        assert abs(drift+sink-closed) < F(1, 10**12)
    power = table("power")
    assert len(power) == 10
    for z in power:
        ratio = float(z["aligned_meV_tick"])/float(z["planar16_meV_tick"])
        assert isclose(ratio, float(z["measured_over_predicted"]), rel_tol=1e-12)
    assert F(table("pulse")[1]["removed_fraction"]) > 0
