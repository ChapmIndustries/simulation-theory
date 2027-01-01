"""Native-free tests for the registered pair, its receipts and its controls."""

from dataclasses import replace
from fractions import Fraction as F

import pytest

from experiments import rm39_capture as r
from simtheory.contracts import chemistry_em as ce


@pytest.fixture(scope="module")
def mesh() -> r.Mesh:
    r.verify()
    return r.Mesh(10, 2)


def test_quiet_launch(mesh: r.Mesh) -> None:
    f = r.launch(mesh, r.LOW)
    old = mesh.snapshot()
    old.pos, old.neg = ce.deposit(f, (1, -1))
    state = ce.State(f, (1, -1), old, r.BAND)
    rb, top = r.barrier(mesh.k)
    assert F(14, 10) < rb < F(17, 10) < r.START == r.separation(f)
    assert old.token_totals() == (r.R, r.R)
    assert mesh.f0 == state.energy.field
    assert r.binding(f) == old.divergence(5, 5) == -old.divergence(6, 6)
    assert (mesh.gather(r.START), 0, 0) == state.electric[0]
    assert abs(state.energy.total - mesh.background - top - r.LOW) < F(1, 10**9)
    assert state.energy.potential == 0
    with pytest.raises(ValueError, match="pair symmetry"):
        r.binding(replace(f, x=f.x[::-1]))
    with pytest.raises(ValueError, match="left horizontal"):
        r.binding(replace(f, x=((f.x[0][0], 1, 0), f.x[1])))
    with pytest.raises(ValueError, match="geometry"):
        r.Mesh(9, 2)


def test_trace_against_original_blocks(mesh: r.Mesh) -> None:
    data = r.run(mesh, r.LOW, True, 20)
    f = r.launch(mesh, r.LOW)
    em = mesh.snapshot()
    em.pos, em.neg = ce.deposit(f, (1, -1))
    s = ce.State(f, (1, -1), em, r.BAND)
    flux = F()
    assert len(data) == 21 and data[0].fluence == data[0].rad == 0
    for a, b in zip(data, data[1:], strict=False):
        new, w = s.step()
        audit = r.scalar_receipt(s, new, em, mesh.radius)
        flux += audit.flux * r.UNIT
        assert (b.r, b.p, b.bonded) == (r.separation(new.frame), new.frame.p[0][0], bool(new.chemical.bonds))
        assert (b.kinetic, b.v, b.field) == (new.energy.kinetic, new.energy.potential, new.energy.field)
        assert b.drift == new.energy.total - s.reference
        assert b.fluence == flux
        assert b.support == new.support
        assert b.delivered - a.delivered == w.delivered
        assert b.faraday - a.faraday == w.rounding
        assert b.chem - a.chem == w.chemical and b.elec - a.elec == w.electric
        assert b.exterior - a.exterior == r.UNIT * (audit.flux + audit.error)
        assert b.rad == data[0].pair - b.pair + b.drift
        s = new
    assert data[-1].mag > 0 and flux > 0
    assert r.trace(data) == r.trace(r.run(mesh, r.LOW, True, 20))


@pytest.mark.parametrize(("name", "error"), [("flux", "detector"), ("delivered", "Yee work"), ("px", "momentum")])
def test_receipt_tamper(mesh: r.Mesh, monkeypatch: pytest.MonkeyPatch, name: str, error: str) -> None:
    advance = mesh.advance

    def altered(*args) -> r.Receipt:
        row = advance(*args)
        return row._replace(**{name: getattr(row, name) + 1})

    monkeypatch.setattr(mesh, "advance", altered)
    with pytest.raises(ValueError, match=error):
        r.run(mesh, r.LOW, True, 2)


def test_gauss_tamper(mesh: r.Mesh) -> None:
    frame = r.launch(mesh, r.LOW)
    mesh.a[0] += 1
    with pytest.raises(ValueError, match="Gauss"):
        mesh.advance(frame, frame, (0, 0), F())
    mesh.reset()


def test_control_and_failed_gates(mesh: r.Mesh) -> None:
    quiet = r.run(mesh, r.LOW, False)
    inner, outer = r.turns(quiet)
    assert len(inner) == 1 and not outer and quiet[-1].r >= r.START
    assert any(z.bonded for z in quiet)
    assert all(z.fluence == z.mag == z.rad == 0 for z in quiet)
    fake = r.score(mesh, {"low": quiet, "hot": quiet, "static": quiet})
    assert fake["static_escape"] and not any(fake[k] for k in ("retention", "transfer", "detector", "timing"))


def test_reported_failure_and_energy_partition() -> None:
    """Recheck the published rounded table without a compiler or large run."""
    from csv import DictReader

    with r.PLAN.with_name("2026-12-31_rm39_summary.tsv").open(encoding="utf-8") as stream:
        rows = list(DictReader(stream, delimiter="\t"))
    check = [row for row in rows if row["row"] == "low"]
    assert [int(z["tick"]) for z in check if z["event"] == "outer"] == [294, 505, 701]
    start = F(check[0]["P_minus_barrier_eV"])
    for z in check:
        gain = F(z["delta_field_eV"])
        rad = F(z["Hrad_eV"])
        drift = F(z["drift_eV"])
        assert abs(F(z["P_minus_barrier_eV"]) - start + rad - drift) < F(1, 10**10)
        assert abs(gain - F(z["U_eV"]) + F(check[0]["U_eV"]) - rad) < F(1, 10**10)
        assert abs(F(z["exterior_eV"]) - F(z["fluence_eV"])) < F(1, 10**10)
        if int(z["tick"]) in (294, 720):
            assert rad > r.LOW and F(z["fluence_eV"]) > r.LOW
            assert abs(drift) > r.LOW / 4
            assert F(z["P_minus_barrier_eV"]) < -r.LOW / 2
    assert int(check[-1]["tick"]) == r.LIMIT
    assert all(F(z["r_A"]) >= r.START for z in rows if z["event"] == "end" and z["row"] != "low")
