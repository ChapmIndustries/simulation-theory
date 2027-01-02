"""Late return windows, constrained motion and loss receipts without a compiler."""

from csv import DictReader
from dataclasses import replace
from fractions import Fraction as F
from pathlib import Path

import pytest

from experiments import rm39_capture as r


def test_registered_boundaries() -> None:
    r.verify_45()
    assert [t for t in range(285, 303) if r.timing_45(t, False)] == list(range(288, 299))
    assert [t for t in range(285, 303) if r.timing_45(t, True)] == [293]
    with pytest.raises(ValueError, match="panel"):
        r.report_45([], r.PLAN_45.parent)
    with pytest.raises(ValueError, match="sponge"):
        r.Probe(32, 0, centered=True)


def test_centered_cut_and_local_sink() -> None:
    a = r.EMState.vacuum(12, 12)
    a.bz[4][1], a.bz[4][-1] = 100, -100
    a.ex[7][0], a.ey[0][7] = 77, 88
    b = a.step()
    p = r.Probe(32, 2, centered=True)
    p.correct(a, b)
    assert (b.bz[4][1], b.bz[4][-1]) == (60, -60)
    assert (b.ex[7][0], b.ey[0][7]) == (77, 88)
    assert p.sink == [0, r.UNIT*2*160**2]
    assert b.gauss_residuals() == a.gauss_residuals()


def test_rejected_step_is_never_counted() -> None:
    box = r.Mesh(24, 2)
    p = r.Probe(32, 4)
    with pytest.raises(r.TransverseKick, match="transverse kick") as info:
        r.capture(box, r.LOW, True, probe=p, limit=54)
    accepted = info.value.prefix
    assert len(accepted) == len(p.current) == len(p.sink) < 55
    assert accepted[-1].tick == len(accepted)-1
    # Same preparation and local guard. This boundary has reflection symmetry.
    q = r.Probe(32, 4, centered=True)
    result = r.capture(box, r.LOW, True, probe=q, limit=54)
    assert len(result) == len(q.current) == 55 and q.sink[-1] > 0
    assert [z.p for z in result[:10]] == [z.p for z in accepted[:10]]


def test_paired_return_is_strict_and_uses_fixed_windows() -> None:
    z, = r.capture(r.Mesh(12, 2), r.LOW, True, limit=0)
    a = [z]*2257
    b = a.copy()
    b[1535] = replace(z, r=z.r+1)
    b[1536] = replace(z, r=z.r+F(1, 10**6))
    assert not r.contrast_45(a, b)[1]
    b[2256] = replace(z, r=z.r+F(2, 10**6))
    assert r.contrast_45(a, b)[1]
    b[1000] = replace(z, r=z.r+F(2, 10**7))
    assert not r.contrast_45(a, b)[1]
    assert not r.contrast_45(a, b[:-1])[1]


def test_published_windows() -> None:
    with r.PLAN_45.with_name("2027-01-01_rm45_cases.tsv").open(encoding="ascii") as stream:
        rows = list(DictReader(stream, delimiter="\t"))
    assert len(rows) == 7
    assert {z["case"] for z in rows} == {"768_periodic"} | {
        f"{n}_{edge}" for n in (768, 1152, 1536) for edge in ("offset", "centered")
    }
    for z in rows:
        n = int(z["case"].split("_")[0])
        last, h = int(z["last"]), int(z["H"])
        assert last <= h == 2*n+720
        assert (z["rejection"] == "-") == (last == h)
        assert z["prefix_ok"] == "1" and z["capture720"] == "capture"
        assert int(z["T"]) == int(z["outer"].split(",")[0]) == 293
        assert all(len(z[key]) == 64 for key in ("prefix_sha256", "trace_sha256", "diagnostics_sha256"))
        periodic = z["case"].endswith("periodic")
        assert (F(z["end_D_meV"]) == 0) == periodic
        assert F(z["Phi_T_meV"]) > F(7, 20)
        late = [int(x) for x in z["outer"].split(",") if int(x) >= 2*n]
        assert z["late_outer"] == (",".join(map(str, late)) or "-")
        assert (z["post_max_r_A"] == "-") == (last < 2*n)
        complete = last == h and bool(late) and int(z["first_cross"]) < 0
        assert (z["pass"] == "1") == (complete and F(z["peak_abs_closed_meV"]) < F(7, 80))


def test_closed_drift_is_strict_in_centered_report(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    # Supply a centered case that passes every other check. Offset and
    # periodic cases only provide the required matched prefix and control.
    monkeypatch.setattr(r, "BOXES", (r.N,))
    monkeypatch.setattr(r.Echo, "diagnostics", lambda self: b"")
    sample, = r.capture(r.Mesh(12, 2), r.LOW, True, limit=0)
    data = [
        replace(sample, tick=t, r=F(11, 10) if t in (293, 296, 2*r.N) else F(1),
                bonded=True, pair=F(-10), fluence=2*r.LOW, drift=F())
        for t in range(2*r.N + r.LIMIT + 1)
    ]
    for closed, expected in ((r.LOW/8, True), (r.LOW/4, False), (r.LOW/2, False)):
        panel: list[r.Echo] = []
        for edge in ("offset", "centered", "periodic"):
            probe = r.Probe(32, 0 if edge == "periodic" else r.WIDTH, centered=edge == "centered")
            probe.sink = [F()] * len(data)
            if probe.width:
                probe.sink[-1] = closed
            panel.append(r.Echo(r.N, F(), F(), data, probe, ""))
        assert r.report_45(panel, tmp_path)[1] is expected
def test_full_pre_return_contrast() -> None:
    z, = r.capture(r.Mesh(12, 2), r.LOW, True, limit=0)
    a = [replace(z, tick=t) for t in range(2257)]
    for early in (1001, 1328, 1535):
        b = a.copy()
        b[early] = replace(a[early], r=z.r+F(1, 10**4))
        b[1536] = replace(a[1536], r=z.r+F(1, 1000))
        assert r.contrast_45(a, b)[1]
        assert not r.strict_contrast(a, b)[1]
        b[-1] = replace(b[-1], r=b[1536].r+F(1, 10**10))
        assert r.strict_contrast(a, b)[1]
    with pytest.raises(ValueError, match="coverage"):
        r.strict_contrast(a, b[:-1])
    with pytest.raises(ValueError, match="coverage"):
        r.strict_contrast(a, a[:1328]+[a[1329]]+a[1329:])


def test_report_45_drift_and_panel_decisions(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """Run the actual reporter on a passing fixture, then isolate NF M21."""
    box = r.Mesh(12, 2)
    z, = r.capture(box, r.LOW, True, limit=0)
    rb, top = r.barrier(box.k)
    z = replace(z, bonded=True, pair=top-r.LOW, fluence=2*r.LOW, r=rb-F(1, 5))
    data = [replace(z, tick=t, r=z.r+(F(1, 10) if t in (293, 501, 1609) else F())) for t in range(2257)]
    # Only fixture inputs are redirected. All frozen registration checks still run.
    plan = tmp_path/r.PLAN.name
    plan.write_bytes(r.PLAN.read_bytes())
    monkeypatch.setattr(r, "PLAN", plan)
    monkeypatch.setattr(r, "BOXES", (768,))
    digest = r.sha256(r.trace(data[:721])).hexdigest()
    (tmp_path/"2027-01-01_rm42_cases.tsv").write_text(
        f"case\tsha256\n768_32_128\t{digest}\n768_32_0\t{digest}\n", encoding="ascii")
    panel: list[r.Echo] = []
    for width, centered in ((128, False), (128, True), (0, False)):
        probe = r.Probe(32, width, centered=centered)
        probe.faces = [(0, 0, 0, len(data), 0)]
        probe.sink = [F()]*len(data)
        probe.current = [F()]*len(data)
        row = data.copy()
        if width:
            probe.sink[-1] = r.LOW/100
        else:
            row[-1] = replace(row[-1], r=z.r+F(1, 1000))
        panel.append(r.Echo(768, box.k, F(), row, probe, ""))
    assert r.report_45(panel, tmp_path) == (True, True, True)
    panel[1].data[1328] = replace(data[1328], drift=-r.LOW/4)
    assert r.report_45(panel, tmp_path) == (True, False, True)
    with (tmp_path/"2027-01-01_rm45_cases.tsv").open(encoding="ascii") as stream:
        flags = {x["case"]: x["pass"] for x in DictReader(stream, delimiter="\t")}
    assert flags == {"768_offset": "1", "768_centered": "0", "768_periodic": "1"}
    panel[1].data[1328] = replace(data[1328], drift=r.LOW/4-F(1, 10**10))
    panel[0].data[1328] = replace(data[1328], drift=r.LOW/2)
    panel[2].data[-1] = data[-1]
    assert r.report_45(panel, tmp_path) == (False, True, False)
