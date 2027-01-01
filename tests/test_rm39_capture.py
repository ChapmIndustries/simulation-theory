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


@pytest.mark.parametrize("factor", [1, 2])
def test_rm39b_exact_accounts(factor: int) -> None:
    r.verify_b()
    box = r.Mesh(10, 2, factor=factor)
    start = r.incident(box, r.LOW)
    assert r.pair_binding(start, factor) == r.charge(r.START)
    assert sum(box.links.values()) == 4*factor
    assert box.background == r.UNIT * 100 * (r.BIAS//factor)**2
    data = r.capture(box, r.LOW, True, limit=16)
    assert data[0].r == r.START and data[0].rad == 0
    assert abs(data[0].pair-r.barrier(box.k)[1]-r.LOW) < F(1, 10**10)
    assert data[-1].mag > 0 and data[-1].fluence > 0
    assert data == r.capture(box, r.LOW, True, limit=16)
    for z in data:
        assert z.pair + z.rad == data[0].pair + z.drift
        assert z.drift == z.faraday + z.elec-z.delivered + z.chem + z.v
        assert data[0].kinetic-z.kinetic-z.v-z.full_flux-z.inside == z.outside_round-z.drift
        assert z.support == (0, 0)
    assert not any(r.similarity(data, data).values())
    quiet = r.Mesh(10, 2, factor=factor, biased=False)
    assert quiet.dipole == box.dipole and quiet.background == 0
    u = r.capture(quiet, r.LOW, True, fixed=data[0].p, limit=2)
    assert u[0].kinetic == data[0].kinetic
    assert u[0].u-data[0].u == 3*r.START/2


@pytest.mark.parametrize(("index", "reason"), [(1, "full Poynting"), (2, "full Poynting"), (3, "full Poynting")])
def test_full_flux_independent_receipts(index: int, reason: str, monkeypatch: pytest.MonkeyPatch) -> None:
    actual = r.advance_b

    def tamper(*args):
        rec, a, b, c = actual(*args)
        return rec, a + int(index == 1), b + int(index == 2), c + int(index == 3)

    monkeypatch.setattr(r, "advance_b", tamper)
    with pytest.raises(ValueError, match=reason):
        r.capture(r.Mesh(8, 2), r.LOW, True, limit=1)


def test_critical_thresholds() -> None:
    box = r.Mesh(10, 2)
    origin = r.capture(box, r.LOW, True, limit=0)[0]

    def cycle(t: int, flux: F) -> list[r.Reading]:
        return [replace(origin, tick=i, r=radius, pair=origin.pair-(flux if i else 0), fluence=flux)
                for i, radius in enumerate([r.START, F(1, 2), *([F(3, 2)]*(t-1)), F(1)])]

    low = cycle(10, r.LOW)
    assert r.similarity(low, cycle(17, 7*r.LOW/10)) == {"time": True, "fluence": True}
    assert r.similarity(low, cycle(23, 13*r.LOW/10)) == {"time": True, "fluence": True}
    assert not any(r.similarity(low, cycle(24, 14*r.LOW/10)).values())
    rows = {"low": low, "hot": low, "static": low}
    assert r.score_b(box, rows)["poynting"]
    low[-1] = replace(low[-1], fluence=5*r.LOW/4)
    assert not r.score_b(box, rows)["poynting"]


def test_rm39b_rejects_uncancelled_transverse_columns() -> None:
    # Extra 8x8 check. Even when the interpolated field may cancel, this
    # longitudinal specialization rejects nonzero rounded column kicks.
    box = r.Mesh(8, 2, factor=2)
    with pytest.raises(ValueError, match="transverse kick"):
        r.local_kick(box, r.START, True)


def test_rm39b_reported_gates() -> None:
    from csv import DictReader

    with r.PLAN_B.with_name("2027-01-01_rm39b_summary.tsv").open(encoding="ascii") as stream:
        rows = list(DictReader(stream, delimiter="\t"))
    with r.PLAN_B.with_name("2027-01-01_rm39b_traces.tsv").open(encoding="ascii") as stream:
        manifest = {v["case"]: v for v in DictReader(stream, delimiter="\t")}
    assert len(manifest) == 10 and sum(int(v["ticks"]) for v in manifest.values()) == 5188
    assert all(len(v["sha256"]) == 64 for v in manifest.values())
    times: list[int] = []
    signals: list[F] = []
    for factor in (1, 2):
        name = f"x{factor}_low"
        low = [z for z in rows if z["case"] == name]
        assert int(low[-1]["tick"]) == factor*r.LIMIT
        assert F(manifest[name]["peak_abs_drift_meV"]) < 1000*r.LOW/4
        first = next(z for z in low if "outer" in z["event"])
        assert F(first["P_minus_surface"]) < -r.LOW/2
        times.append(int(first["tick"]))
        signals.append(F(first["fluence"]))
        for z in (first, low[-1]):
            assert abs(F(z["drift"])) < r.LOW/4 and F(z["Hrad"]) > r.LOW
            assert abs(F(z["pair_loss"])-F(z["fluence"])) < r.LOW/4
            closure = F(z["bare_loss"])-F(z["full_flux"])-F(z["delta_inside"])+F(z["drift"])-F(z["L_out"])
            assert abs(closure) < F(1, 10**13)
    assert times == [293, 592] and 17*times[0] <= 10*times[1] <= 23*times[0]
    assert 7*signals[0] <= 10*signals[1] <= 13*signals[0]
    for z in rows:
        if "end" in z["event"] and not z["case"].endswith("_low"):
            assert (F(z["r_A"]) < r.START) == (z["case"] == "weak_live")

@pytest.mark.parametrize("subcycle", [False, True])
@pytest.mark.parametrize("sign", [-1, 1])
def test_registered_live_band(subcycle: bool, sign: int, monkeypatch: pytest.MonkeyPatch) -> None:
    """Bracket each actual guard to one field unit, independently of BAND."""
    box = r.Mesh(10, 2)
    cap = F(1, 10)
    step = ce.State.step

    def checked(state: ce.State):
        assert state.band == cap
        return step(state)

    monkeypatch.setattr(ce.State, "step", checked)

    def boundary() -> F:
        runner = r.capture if subcycle else r.run
        return runner(box, r.LOW, True, limit=1)[-1].drift

    baseline = boundary()
    units = (cap-sign*baseline) // r.UNIT
    original, original_b = box.advance, r.advance_b

    # Inject a synthetic signed field offset into matching receipt entries.
    # The independent Yee, work-split and full-flux identities still hold.
    def shifted(rec: r.Receipt) -> r.Receipt:
        return rec._replace(field=rec.field+sign*units, rounding=rec.rounding+sign*units)

    def old_step(*args):
        return shifted(original(*args))

    def new_step(*args):
        rec, full, inside, leak = original_b(*args)
        return shifted(rec), full, inside+sign*units, leak

    monkeypatch.setattr(box, "advance", old_step)
    monkeypatch.setattr(r, "advance_b", new_step)
    assert cap-r.UNIT < sign*boundary() <= cap
    units += 1
    with pytest.raises(ValueError, match="^band 1$"):
        boundary()


def test_quarter_grid_cloud_and_full_balance() -> None:
    r.verify_40()
    box = r.Mesh(16, 3, factor=4)
    first = 6*16+6
    assert box.links == {first+j*16+i: w for j, w in enumerate((1, 2, 2, 2, 1)) for i in range(4)}
    assert sum(box.links.values()) == box.divisor*8
    frame = r.incident(box, r.LOW)
    assert r.pair_binding(frame, 4) == r.charge(r.START)
    h = frame.box//2
    outside = replace(frame, x=((h-r.A//8, h, 0), (h+r.A//8, h, 0)))
    with pytest.raises(ValueError, match="fine footprint"):
        r.pair_binding(outside, 4)
    data = r.capture(box, r.LOW, True, limit=30)
    assert data[0].p > 0 and data[-1].fluence > 0
    for z in data:
        assert data[0].kinetic-z.kinetic-z.v-z.full_flux-z.inside == z.outside_round-z.drift
        assert data[0].pair-z.pair == z.rad-z.drift



def test_seeded_excess_and_score_interval() -> None:
    from math import isclose

    draws = [r.excess_40(i) for i in range(r.DRAWS)]
    assert len(draws) == len(set(draws)) == 48
    assert draws[0] == F(5867516361, 1000*2**32)
    assert all(0 < x < F(2, 1000) and (x*1000*2**32) % 2 == 1 for x in draws)
    assert (r.LOSS_2D-r.DEPTH)*500 == r.FORECAST == F(247, 400)
    assert len(r.cases_40(1)) == 51 and len(r.cases_40(4)) == 3
    with pytest.raises(ValueError, match="index"):
        r.excess_40(48)
    lo, hi, inside = r.wilson(0, 48)
    assert isclose(lo, 0, abs_tol=1e-15)
    assert isclose(hi, 1.96**2/(48+1.96**2))
    assert not inside and r.wilson(30, 48)[2] and not r.wilson(48, 48)[2]


def test_ratios_require_all_four_positive_observables() -> None:
    base = r.Observables(100, F(1), F(3), F(2))
    for t, value in ((190, F(9, 10)), (210, F(11, 10))):
        fine = r.Observables(t, value, value*3, value*2)
        assert r.converges(r.ratios_40(base, fine))
    for tick in (189, 211):
        assert not r.converges(r.ratios_40(base, base._replace(tick=tick)))
    good = base._replace(tick=200)
    for row in (None, good._replace(first=F()), good._replace(first=F(111, 100)),
                good._replace(rad=F(23, 10)), good._replace(end=F(269, 100))):
        assert not r.converges(r.ratios_40(base, row))


def test_ensemble_rejects_shallow_and_transient_returns() -> None:
    box = r.Mesh(10, 2)
    start = r.capture(box, r.LOW, True, limit=0)[0]
    rb, top = r.barrier(box.k)
    radii = [r.START, F(1), F(3, 2), F(1), *([F(7, 5)]*(r.LIMIT-3))]
    data = [replace(start, tick=t, r=x, bonded=t == 1, pair=top-r.LOW) for t, x in enumerate(radii)]
    assert r.status_40(box.k, 1, data) == "capture"
    assert r.status_40(box.k, 1, data[:-1]) == "other"
    data[2] = replace(data[2], pair=top-r.LOW/2)
    assert r.status_40(box.k, 1, data) == "shallow"
    data[4] = replace(data[4], r=rb)
    assert r.status_40(box.k, 1, data) == "other"
    data[-1] = replace(data[-1], r=r.START)
    assert r.status_40(box.k, 1, data) == "returned"


def test_registered_tables_40() -> None:
    from csv import DictReader

    def read(tag: str) -> list[dict[str, str]]:
        path = r.PLAN_40.with_name(f"2027-01-01_rm40_{tag}.tsv")
        with path.open(encoding="ascii") as fp:
            return list(DictReader(fp, delimiter="\t"))

    cases = read("cases")
    assert len(cases) == len({row["case"] for row in cases}) == 57
    assert all(len(row["sha256"]) == 64 and int(row["bytes"]) > 0 for row in cases)
    draws = [row for row in cases if row["case"].startswith("draw")]
    assert len(draws) == 48
    for i, row in enumerate(draws):
        assert row["case"] == f"draw{i:02d}"
        assert F(row["target_meV"]) == 1000*r.excess_40(i)
        assert int(row["forecast"]) == int(F(row["target_meV"]) < F(247, 200))
        assert abs(F(row["actual_meV"])-F(row["target_meV"])) < F(1, 10**7)
        assert F(row["peak_drift_meV"]) < F(7, 80)
        if row["outcome"] == "capture":
            assert int(row["ticks"]) == 720 and F(row["first_depth_meV"]) > F(7, 40)
            assert int(row["first_HH"]) < int(row["outer"].split(",")[0]) and "," in row["inner"]
    events = read("events")
    obs: list[r.Observables] = []
    for m in (1, 2, 4):
        low = [z for z in events if z["case"] == f"x{m}_low"]
        assert int(low[-1]["tick"]) == 720*m
        at = next(z for z in low if "outer" in z["event"])
        for z in (at, low[-1]):
            bare = F(z["bare_loss"])-F(z["full_flux"])-F(z["delta_inside"])
            assert abs(bare-F(z["L_out"])+F(z["drift"])) < F(1, 10**13)
            assert abs(bare) < r.LOW/4
            assert abs(F(z["pair_loss"])-F(z["fluence"])) < r.LOW/4
        obs.append(r.Observables(int(at["tick"]), F(at["fluence"]), F(low[-1]["fluence"]), F(at["Hrad"])))
    for i, ratios in enumerate(read("ratios")):
        observed = r.ratios_40(obs[i], obs[i+1])
        for label, column in zip(r.Observables._fields, ("tick", "Phi_first", "Phi_end", "Hrad_first"), strict=True):
            assert abs(observed[label]-F(ratios[column])) < F(1, 10**12)
        assert int(ratios["pass"]) == int(r.converges(observed))
