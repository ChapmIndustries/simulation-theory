"""RM-45b planar impulses, conservation and limits, no native build required."""

from csv import DictReader
from dataclasses import replace
from fractions import Fraction as F

import pytest

from experiments import rm39_capture as r

ce = r.ce


def test_original_offset_against_full_planar_solver() -> None:
    """Full particle currents, fresh field planes and both gathers at old positions."""
    r.verify_45b()
    n, w = 24, 4
    box = r.Mesh(n, 2)
    frame = r.incident(box, r.LOW)
    a = box.snapshot()
    labels = (1, -1)
    a.pos, a.neg = ce.deposit(frame, labels)
    probe, ref = r.PlanarProbe(w), r.Probe(32, w)
    rows = r.capture(box, r.LOW, True, probe=probe, limit=52)
    assert probe.rejection == "22 transverse kick provisional column=12 Ey=14332025 impulse=1"
    assert probe.motion[21].predicted == (0, 0)
    assert probe.motion[22].predicted == (1, 1)
    assert probe.motion[22].applied == (0, 0)
    assert probe.motion[23].py == (64, 64)
    support = (0, 0)
    for prev, z, rec in zip(rows[:-1], rows[1:], probe.motion, strict=True):
        old = ce._electric(a, frame, labels)
        test, _, _ = ce._subcycle(frame, old)
        pred = ce._advance(a, test, labels, *ce.current(frame, test, labels))
        r.Probe(32, w).correct(a, pred)
        guess = ce._electric(pred, frame, labels)
        kick = tuple((round(F(i+j, 2)), round(F(k+l, 2)), 0)
                     for (i, k, _), (j, l, _) in zip(old, guess, strict=True))
        moved, electric, chemical = ce._subcycle(frame, kick)
        jx, jy = ce.current(frame, moved, labels)
        assert not any(map(any, jy))
        b = ce._advance(a, moved, labels, jx, jy)
        ref.correct(a, b)
        support, delivered, defect = ce._exchange(a, b, jx, jy, kick, support)
        assert not any(map(any, b.gauss_residuals()))
        assert ce._momentum(b, moved, support, ce.P_SCALE) == (0, 0)
        assert support == z.support
        assert z.elec-prev.elec == electric and z.chem-prev.chem == chemical
        assert z.delivered-prev.delivered == r.UNIT*delivered
        assert z.faraday-prev.faraday == r.UNIT*defect
        assert z.kinetic == ce._products(moved, moved.p, moved.p)/ce.P_SCALE**2
        assert rec.py == (moved.p[0][1], moved.p[1][1])
        assert rec.applied == (kick[0][1], kick[1][1])
        assert rec.old == (old[0][1], old[1][1])
        assert rec.predicted == (guess[0][1], guess[1][1])
        assert rec.tick == z.tick == moved.tick
        assert z.r == r.separation(moved) and z.p == moved.p[0][0]
        frame, a = moved, b
    assert probe.sink == ref.sink
    assert box.snapshot().grids()[:3] == a.grids()[:3]
    assert rec.py == (-709824, 970432)
    before = box.a[:]
    with pytest.raises(ValueError, match="needs y transport"):
        r.planar_flight(box, frame, probe)
    assert box.a == before and len(probe.motion) == 52


def test_guard_at_exact_half_and_above() -> None:
    b = r.Mesh(24, 2)
    z = r.incident(b, r.LOW)
    p = r.PlanarProbe(4)
    p.rejection = "old collinear mode already inapplicable"
    h = ce.P_SCALE*ce.SUBSTEPS*r.md.MASS[0]//2
    for sign in (-1, 1):
        q = replace(z, p=((z.p[0][0], sign*h, 0), z.p[1]))
        nxt, _, _, receipt = r.planar_flight(b, q, p)
        assert receipt.peak_half == h and q.x[0][1] == nxt.x[0][1]
        with pytest.raises(ValueError, match="needs y transport"):
            r.planar_flight(b, replace(z, p=((z.p[0][0], sign*(h+1), 0), z.p[1])), p)
        with pytest.raises(ValueError, match="symmetry|horizontal"):
            r.binding(q)


def test_line_matches_offset_lattice() -> None:
    n, w = 20, 3
    e = [17*(i-7) for i in range(n)]
    b = [(i+1)**3 for i in range(n-1)]+[0]
    a = r.EMState.vacuum(n, n)
    a.ex, a.bz = [[k]*n for k in e], [[k]*(n-1)+[0] for k in b]
    z = a.step()
    r.Probe(32, w).correct(a, z)
    x, y = r.line_step(e, b, w)
    assert x == [row[n//2] for row in z.ex]
    assert y == [row[n//2] for row in z.bz]
    assert y[-1] == 0
    with pytest.raises(ValueError, match="pulse geometry"):
        r.line_step(e, b, n//2)


def test_inward_is_ordered_and_windowed() -> None:
    z, = r.capture(r.Mesh(12, 2), r.LOW, True, limit=0)
    data = [replace(z, tick=i, fluence=F(v)) for i, v in enumerate((10, -1, 5, 4, 2, 5, 2))]
    assert r.inward_45b(data, 1) == (3, 2, 4)
    assert r.inward_45b(data, 0) == (11, 0, 1)
    assert r.inward_45b(data, 6) == (0, 6, 6)
    with pytest.raises(ValueError, match="missing return"):
        r.inward_45b(data, len(data))
    with pytest.raises(ValueError, match="panel"):
        r.report_45b([], {}, r.PLAN_45B.parent)


def test_registered_offset_results() -> None:
    def table(stem: str) -> list[dict[str, str]]:
        with r.PLAN.with_name(f"2027-01-01_{stem}_cases.tsv").open(encoding="ascii") as f:
            return list(DictReader(f, delimiter="\t"))

    rows = table("rm45b")
    pins = {z["case"]: z["sha256"] for z in table("rm42")}
    old = {z["case"]: z for z in table("rm45")}
    assert [int(z["n"]) for z in rows] == [768, 1152, 1536]
    for z in rows:
        n = int(z["n"])
        ref = old[f"{n}_offset"]
        assert z["prefix_sha256"] == pins[f"{n}_32_128"]
        assert z["old_prefix_sha256"] == ref["trace_sha256"]
        assert z["legacy_rejection"] == str(int(ref["last"])+1)+" "+ref["rejection"]
        assert int(z["last"]) == 4000 and int(z["T"]) == 293
        assert all(len(z[k+"_sha256"]) == 64 for k in ("trace", "diagnostics", "motion"))
        assert int(z["peak_abs_half"]) <= 1056768
        assert int(z["first_cross"]) == -1 and z["capture720"] == "capture"
        assert any(2*n <= int(t) <= 2*n+720 for t in z["late_outer"].split(","))
        assert F(z["peak_closed_meV"]) < F(7, 80) and F(z["Phi_T_meV"]) > F(7, 20)
        assert F(z["end_D_meV"]) > 0 and z["dynamics"] == "1"
        assert 2*n-516 <= int(z["from"]) <= int(z["to"]) <= 4000
        assert (z["inward_pass"] == "1") == (F(z["inward_meV"]) < F(7, 20))
        assert (z["pulse_pass"] == "1") == (F(z["echo_fraction"]) < F(1, 20))


def test_measured_pulse_is_separate_from_net_flux() -> None:
    with r.PLAN.with_name("2027-01-01_rm45b_cases.tsv").open(encoding="ascii") as stream:
        cases = list(DictReader(stream, delimiter="\t"))
    assert [int(row["echo_tick"]) for row in cases] == [1159, 1928, 2696]
    for row in cases:
        assert (row["dynamics"], row["inward_pass"], row["pulse_pass"]) == ("1", "1", "0")
        assert F(row["inward_meV"]) == 0
        assert F(61, 1000) < F(row["echo_fraction"]) < F(62, 1000)
        assert row["pred_y"] == row["applied_y"] == "0,0"
        assert int(row["first_kick"]) > int(row["legacy_rejection"].split()[0])


def test_both_transverse_signs_and_integer_half_ties() -> None:
    box = r.Mesh(24, 2)
    z = r.incident(box, r.LOW)
    n = box.n
    k = n*n+(n+1)*(n//2)
    half = r.R//(2*ce.IMPULSE)
    assert half == 7340032
    for sign in (-1, 1):
        for plus in (0, 1):
            box.a[k] = box.a[k+1] = sign*(half+plus)
            kicks, _ = r.ion_gather(box, z)
            assert (kicks[0][1], kicks[1][1]) == (sign*plus, -sign*plus)
