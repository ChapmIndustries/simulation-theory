"""Independent RM-27 observer on short Python replays, including threshold cases."""

from __future__ import annotations

import csv
import math
from fractions import Fraction
from itertools import combinations, groupby
from pathlib import Path
from random import Random

import pytest

from experiments import carbon as ex
from simtheory import qct
from simtheory.contracts.reactive_md import carbon as c
from simtheory.contracts.reactive_md import hoco_path as hp

NATIVE = pytest.mark.skipif(
    not Path(ex.__file__).with_name("_carbon.so").is_file(), reason="build experiments/_carbon.so"
)

Edge = tuple[int, int]
Point = tuple[float, float]
EDGES = tuple(combinations(range(4), 2))
INNER = (150, 150, 140, 160, 130, 130)
OUTER = (200, 200, 190, 200, 180, 180)
ORIGINAL = {(0, 1), (2, 3)}
OCO = {(0, 1), (0, 2)}
M = (12288, 16383, 16383, 1032)


def _fixture(h: Point, o1: float = -1.16, o2: float = 1.16, dx: float = 0.0) -> c.Frame:
    """Give H approximately dx Å per tick, with the opposite momentum on C."""
    mid = 2048 * c.Q
    sites = ((0.0, 0.0), (o1, 0.0), (o2, 0.0), h)
    x = tuple((mid + round(a * c.Q), mid + round(b * c.Q), mid) for a, b in sites)
    impulse = round(dx * c.Q * 128 * M[3])
    p = ((-impulse, 0, 0), (0, 0, 0), (0, 0, 0), (impulse, 0, 0))
    return c.Frame(4096 * c.Q, (3, 1, 1, 0), x, p)


def _separating(f: c.Frame, oxygen: int) -> bool:
    def center(pair: Edge, axis: int) -> Fraction:
        return Fraction(sum(M[i] * f.x[i][axis] for i in pair), sum(M[i] for i in pair))

    co, oh = (0, oxygen), (3 - oxygen, 3)
    return sum(
        (center(co, k) - center(oh, k)) * sum(f.p[i][k] for i in co) for k in range(3)
    ) > 0


def _oracle(f: c.Frame, limit: int, wait: int) -> tuple[tuple[int, ...], c.Frame]:
    links: set[Edge] = set()
    contact = -1
    occupied: list[bool] = []
    product: list[bool] = []
    energies: list[int] = []
    for tick in range(4 * limit + 1):
        radius2 = {
            (i, j): sum((100 * (a - b)) ** 2 for a, b in zip(f.x[i], f.x[j], strict=True))
            for i, j in EDGES
        }
        links = {
            e for e, on, off in zip(EDGES, INNER, OUTER, strict=True)
            if radius2[e] < ((off if e in links else on) * c.Q) ** 2
        }
        if contact == -1 and min(radius2[e] for e in EDGES if e not in ORIGINAL) <= (200 * c.Q) ** 2:
            contact = tick
        occupied.append(any(links == OCO | {(o, 3)} for o in (1, 2)))
        product.append(links == OCO and all(radius2[i, 3] > (220 * c.Q) ** 2 for i in range(3)))
        forces = f.forces()
        potential = forces.potential // (1 << 19)
        energies.append(potential + sum(
            round(Fraction(p * (p + 2 * j), mass * 2**29))
            for row, kick, mass in zip(f.p, forces.kick, M, strict=True)
            for p, j in zip(row, kick, strict=True)
        ))
        if tick >= wait and all(product[-(wait + 1):]):
            status = 1
            break
        if any(
            links == {(0, o), (3 - o, 3)}
            and all(radius2[e] > (410 * c.Q) ** 2 for e in EDGES if e not in links)
            and _separating(f, o)
            for o in (1, 2)
        ):
            status = 0
            break
        if contact >= 0 and tick >= contact + limit:
            status = 2
            break
        if contact < 0 and tick >= 3 * limit:
            status = 3
            break
        f = f.step()
    else:
        raise AssertionError("missing terminal state")
    spells = [len(list(run)) for yes, run in groupby(occupied) if yes]
    values = (
        tick, status, contact, sum(occupied), max(spells, default=0), len(spells),
        spells[0] if spells else 0, spells[-1] if occupied[-1] else 0,
        sum(1 << i for i, e in enumerate(EDGES) if e in links),
        potential, max(abs(e - energies[0]) for e in energies),
    )
    return values, f


def _compare(f: c.Frame, limit: int = 4, wait: int = 4) -> tuple[int, ...]:
    actual = ex.native(f, mode=0, limit=limit, wait=wait)
    assert actual == _oracle(f, limit, wait)
    return actual[0]


@NATIVE
def test_product_needs_intervals_and_wins_tie_with_timeout() -> None:
    assert _compare(_fixture((4.0, 0.0)))[:3] == (4, 1, 0)


@pytest.mark.parametrize("h", [(-3.3, 0.0), (3.3, 0.0), (0.0, 2.15)])
@NATIVE
def test_every_hydrogen_clearance_matters(h: Point) -> None:
    assert _compare(_fixture(h), wait=1)[1] == 2


@pytest.mark.parametrize("sign", [-1, 1])
@NATIVE
def test_first_spell_still_running_at_timeout(sign: int) -> None:
    out = _compare(_fixture((sign * 2.13, 0.0)))
    assert out[:8] == (4, 2, 0, 5, 5, 1, 5, 5)


@NATIVE
def test_extra_ch_link_excludes_hoco() -> None:
    out = _compare(_fixture((1.16, 0.75)), limit=1)
    assert out[3:8] == (0,) * 5
    assert out[8] == 39


@NATIVE
def test_hysteretic_oh_release_then_product() -> None:
    out = _compare(_fixture((2.13, 0.0), dx=0.7), wait=1)
    assert out[:8] == (3, 1, 0, 2, 2, 1, 2, 0)


@NATIVE
def test_recrossing_keeps_first_and_longest_separate() -> None:
    out = _compare(_fixture((-1.16, 1.15), dx=0.37), limit=9)
    assert out[5] == 2 and 0 < out[6] < out[4] == out[7]
    assert out[3] == out[6] + out[7]


@pytest.mark.parametrize("a,b", [(-1.125, 6.0), (6.0, -1.125)])
@NATIVE
def test_outgoing_either_oxygen_pairing(a: float, b: float) -> None:
    assert _compare(_fixture((6.97, 0.0), a, b, 0.001))[:2] == (0, 0)


@pytest.mark.parametrize("dx", [-0.001, 0.0])
@NATIVE
def test_nonreceding_reagents_reach_guard(dx: float) -> None:
    assert _compare(_fixture((6.97, 0.0), -1.125, 6.0, dx))[:3] == (12, 3, -1)


@NATIVE
def test_outgoing_requires_all_cross_distances_clear() -> None:
    assert _compare(_fixture((4.97, 0.0), -1.125, 4.0, 0.001))[:3] == (12, 3, -1)


@NATIVE
def test_contact_inclusive_at_exact_cutoff() -> None:
    assert _compare(_fixture((2.97, 0.0), -1.125, 2.0))[:3] == (4, 2, 0)


@NATIVE
def test_bond_formation_strict_at_exact_inner_radius() -> None:
    assert _compare(_fixture((4.2, 0.0), o2=1.5), limit=1, wait=1)[1] == 2


@pytest.mark.parametrize("index,status", [(1652, 0), (1719, 1)])
@NATIVE
def test_full_hoco_paths(index: int, status: int) -> None:
    # Post-run validation paths chosen for short replay, one return and one product.
    ex.check_pin()
    f = ex.launch(1000, index)[0]
    obs = _compare(f, ex.LIMIT, ex.WAIT)
    assert obs[1] == status and obs[5] == 1


def test_ea_registration_and_launch() -> None:
    ex.check_ea()
    assert ex.EA_PLAN == {1000: 24000, 1500: 16000, 2000: 12000}
    for t, n in ex.EA_PLAN.items():
        for i in (0, n-1):
            seed = 272202612310000000 + 1000*t + i
            assert ex.ea_seed(t, i) == seed
            g = Random(seed)
            f, impact, energy = ex.launch(t, i, path=True)
            assert type(f) is hp.PathFrame and f.momentum() == (0, 0, 0) and not f.tick
            assert impact == 4.1 * math.sqrt(g.random())
            assert energy == pytest.approx(-t*qct.KB*math.log((1-g.random())*(1-g.random())))
            assert f.root() == ex.launch(t, i, path=True)[0].root()
        for bad in (-1, n, False):
            with pytest.raises(ValueError):
                ex.ea_seed(t, bad)
    with pytest.raises(ValueError):
        ex.launch(1500, 1, path=True, saddle=True)


def test_ea_decision_components() -> None:
    assert ex.first_median([]) is None
    assert ex.first_median([(5, True), (6, True)]) is None
    assert ex.first_median([(5, True), (5, False), (9, False), (10, True)]) == 9*qct.DT
    assert ex.first_median([(i, False) for i in range(1, 101)]) == 50*qct.DT
    k = {t: Fraction(ex.evaluated(t)) for t in (1000, 1500, 2000)}
    m: dict[int, float | None] = {1000: 100., 1500: 220., 2000: 1000.}
    for factor in (Fraction(1, 3), Fraction(3)):
        assert ex.ea_gate({**k, 1500: factor*k[1500]}, m)[-4:] == (1, 1, 1, "PASS")
    assert ex.ea_gate({**k, 1500: k[1500]/4}, m)[-4:] == (0, 1, 1, "FAIL")
    # Doubling only the hot endpoint keeps its ratio acceptable, but steepens the secant too far.
    hot = ex.ea_gate({**k, 2000: 2*k[2000]}, m)
    assert hot[2] == pytest.approx(-2000*math.log(2*k[2000]/k[1000]))
    assert hot[-4:] == (1, 0, 1, "FAIL")
    zero = ex.ea_gate({**k, 1000: Fraction(0)}, m)
    assert zero[2] is None and zero[4] is None and zero[-4:] == (0, 0, 1, "FAIL")
    for bad in (99., 1001., None):
        assert ex.ea_gate(k, {**m, 1500: bad})[-4:] == (1, 1, 0, "FAIL")


def test_ea_synthetic_censor_and_rates(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """One miss without HOCO, one early censor, two first exits. No native integration."""
    monkeypatch.setattr(ex, "EA_PLAN", {1000: 4, 1500: 4, 2000: 4})
    raw = tmp_path / "mock.tsv"
    with raw.open("w", newline="", encoding="ascii") as out:
        writer = csv.writer(out, delimiter="\t")
        writer.writerow(ex.RAW)
        for t in ex.EA_PLAN:
            for i, (status, first, running, links) in enumerate(((0, 0, 0, 33), (2, 1001, 1001, 35),
                                                              (1, 20000, 0, 3), (0, 40000, 0, 33))):
                writer.writerow((t, i, ex.ea_seed(t, i), 1, .2, f"{t+i:064x}", 100 + ex.LIMIT,
                                 status, 100, first, first, int(bool(first)), first, running,
                                 links, 0, 0, 0, f"{t+i+10:064x}"))
    ex.ea_score(raw, tmp_path/"mock")
    with (tmp_path/"mock_outcomes.tsv").open(encoding="ascii") as stream:
        rows = list(csv.DictReader(stream, delimiter="\t"))
    assert len(rows) == 3
    for t, row in zip(ex.EA_PLAN, rows, strict=True):
        assert row["ever_HOCO"] == "3" and row["first_censored"] == "1"
        assert float(row["first_KM_median_fs"]) == 20000*qct.DT
        assert float(row["empirical_min_fs"]) == 20000*qct.DT
        assert float(row["empirical_max_fs"]) == 40000*qct.DT
        assert row["hits_via_HOCO"] == "1"
        assert float(row["k_raw"]) == pytest.approx(ex.flux(t)*ex.electronic(t)/4, abs=0)
        assert float(row["all_unresolved_ratio"]) == pytest.approx(2*float(row["ratio"]))


FA_NATIVE = pytest.mark.skipif(
    not Path(ex.__file__).with_name("_carbon_fa.so").is_file(), reason="build experiments/_carbon_fa.so"
)


def test_fa_freeze_and_input_guard(tmp_path: Path) -> None:
    ex.check_fa()
    assert list(ex._first_km([(1, True), (1, False), (3, False)])) == [
        (1, 3, 1, 1, Fraction(2, 3)), (3, 1, 1, 0, Fraction(0)),
    ]
    assert ex.FA_STAGES == (1200, 20000, 100000, 500000, 2000000, 5000000)
    assert math.floor(ex.FA_STAGES[-1]/qct.DT) <= 510000000
    path = tmp_path / "short.tsv"
    path.write_bytes(b"T\tindex\n")
    with pytest.raises(ValueError, match="raw digest"):
        ex.fa_extend(path, tmp_path/"mock", 1)
    with pytest.raises(ValueError, match="cohort"):
        ex.fa_cohort({1000: []})
    with pytest.raises(ValueError, match="checkpoint"):
        ex.fa_segment(_fixture((2.13, 0.0)), ex.LIMIT)


def test_fa_accounting(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """Include a return via re-entry, one late product, one OFF timeout and one early hit."""
    monkeypatch.setattr(ex, "FA_COUNTS", {t: (2, 1) for t in ex.EA_PLAN})
    groups: dict[int, list[ex.Row]] = {}
    for t in ex.EA_PLAN:
        groups[t] = [
            dict(T=str(t), index=str(i), start_root=str(i), status=str(status), contact="0",
                 spells=str(spells), first=str(first), running=str(running), ticks=str(ex.LIMIT),
                 drift_Q40="0", delta_eV="0")
            for i, (status, spells, first, running) in enumerate((
                (2, 1, 10000, 10000), (2, 2, 15000, 2000), (2, 0, 0, 0), (1, 1, 30000, 0),
            ))
        ]
    chosen = ex.fa_cohort(groups)
    assert [r["index"] for r in chosen] == ["0", "1"] * 3
    assert ex.first_spell(chosen[0]) == (9999, True)
    assert ex.first_spell(chosen[1]) == (15000, False)
    full = [dict(r, status="1" if r["index"] == "0" else "0", running="0",
                 first="20000" if r["index"] == "0" else r["first"], ticks=str(ex.LIMIT+30000))
            for r in chosen]
    with pytest.raises(ValueError, match="branch count"):
        ex._fa_summary(groups, [full[0], full[0], *full[2:]], 20000)
    stages = ex._fa_summary(groups, full, 20000)
    for stage in stages:
        assert stage[2:10] == (2, 1, 1, 0, 1., .5, .5, .5)
        assert stage[10:] == (3, 0, 20000*qct.DT, 60000)
    ex.fa_score(groups, stages, tmp_path/"mock")
    with (tmp_path/"mock_outcomes.tsv").open(encoding="ascii") as stream:
        for row in csv.DictReader(stream, delimiter="\t"):
            t = int(row["T"])
            assert (row["N"], row["hit"], row["return"], row["timeout"]) == ("4", "2", "1", "1")
            scale = ex.flux(t)*ex.electronic(t)
            assert float(row["k_raw"]) == pytest.approx(scale/2, abs=0)
            assert float(row["lo95"]) == pytest.approx(scale*0.15003898915214947, abs=0)
            assert float(row["hi95"]) == pytest.approx(scale*0.8499610108478506, abs=0)


@FA_NATIVE
@pytest.mark.parametrize("h", [(2.13, 0.0), (-2.13, 0.0), (4., 0.0)])
def test_fa_observe_boundary_once(h: Point) -> None:
    f = _fixture(h)
    start = hp.PathFrame(f.box, f.species, f.x, f.p)
    saved, mid = ex.fa_segment(start, 2, wait=6)
    assert saved[:3] == (2, 2, 0)
    assert saved[11] == (0 if h[0] == 4. else -1)
    out, end = ex.fa_segment(mid, 6, saved, wait=6)
    assert (out[:11], end) == _oracle(start, 6, 6)
    assert (out, end) == ex.fa_segment(start, 6, wait=6)
    with pytest.raises(ArithmeticError):
        ex.fa_segment(mid, 2, saved, wait=6)
    with pytest.raises(ArithmeticError):
        ex.fa_segment(mid, 6, (*saved[:9], saved[9]+1, *saved[10:]), wait=6)


@FA_NATIVE
@pytest.mark.parametrize("swap", [False, True])
@pytest.mark.parametrize("arm", [0.95, 1.18, 1.42, 1.43])
def test_fa_plateau_integer_oracle(arm: float, swap: bool) -> None:
    # A bent O-C-O-H motif, including both sides of the r window.
    m = 2048*c.Q
    sites = [(-0.6*arm, 0.8*arm), (1.34, 0.)]
    if swap:
        sites.reverse()
    x = tuple((m+round(a*c.Q), m+round(b*c.Q), m) for a, b in [(0., 0.), *sites, (1.64, -0.91)])
    f = hp.PathFrame(qct.BOX, ex.SP, x, ((0, 0, 0),)*4)
    out, end = ex.fa_segment(f, 8)
    assert (out[:11], end) == _oracle(f, 8, ex.WAIT)


@FA_NATIVE
@pytest.mark.parametrize("i,spells", [(170, 1), (11996, 2)])
def test_fa_real_checkpoint_and_reentry(i: int, spells: int) -> None:
    start = ex.launch(1000, i, path=True)[0]
    prior, frame = ex.fa_segment(start, ex.LIMIT)
    assert prior[1] == 2 and prior[5] == spells and prior[7] > 0
    assert prior[11] == -1
    if i == 11996:
        assert frame.root() == "dc863294876c35eb1494e6ccc68af7b58801aedb42a2cd68cacf0a74792ea581"
    full = ex.fa_segment(start, ex.LIMIT+31)
    split = ex.fa_segment(frame, ex.LIMIT+31, prior)
    assert split == full
    assert split[0][6] == prior[6] + (31 if spells == 1 else 0)
    for _ in range(31):
        frame = frame.step()
    assert frame == split[1]


def test_ge_freeze_seed_and_law(monkeypatch: pytest.MonkeyPatch) -> None:
    ex.check_ge()
    assert ex.GE_PLAN == {1000: 24000, 1500: 16000, 2000: 12000}
    assert ex.GE_STAGES == (1200, 20000, 100000, 500000)
    seeds = {ex.ge_seed(t, i) for t, n in ex.GE_PLAN.items() for i in range(n)}
    assert len(seeds) == 52000
    for t, n in ex.GE_PLAN.items():
        for i in (0, n-1):
            value = 274202612310000000 + 1000*t + i
            assert ex.ge_seed(t, i) == value
            assert ex.ea_seed(t, i) not in seeds
            frame, impact, energy = ex.launch(t, i, path=True, fresh=True)
            rng = Random(value)
            assert type(frame) is hp.PathFrame and frame.momentum() == (0, 0, 0)
            assert impact == 4.1*math.sqrt(rng.random())
            assert energy == pytest.approx(-t*qct.KB*math.log((1-rng.random())*(1-rng.random())))
        for bad in (-1, n, True):
            with pytest.raises(ValueError):
                ex.ge_seed(t, bad)
    with pytest.raises(ValueError):
        ex.launch(1500, 0, fresh=True)
    monkeypatch.setattr(ex, "GE_BRANCH_PIN", "0"*64)
    with pytest.raises(ValueError, match="pin"):
        ex.check_ge()


def test_ge_limits_and_missing_reference() -> None:
    assert ex._ge_band(Fraction(1, 3)) == ex._ge_band(Fraction(3)) == "PASS"
    assert ex._ge_band(Fraction(1, 3)-Fraction(1, 10**20)) == "FAIL"
    assert ex._ge_band(Fraction(3)+Fraction(1, 10**20)) == "FAIL"
    assert ex._ge_band(None) == "UNKNOWN"
    assert ex._ge_joint("PASS", "UNKNOWN", "PASS") == "INCONCLUSIVE"
    assert ex._ge_joint("INCONCLUSIVE", "FAIL") == "FAIL"
    assert ex._ge_joint("PASS", "PASS") == "PASS"
    with pytest.raises(ValueError):
        ex._ge_joint("unknown")
    for t, b in zip((1000, 1500, 2000), (.04633031352748, .03970998611824, .03844648546389), strict=True):
        assert ex.evaluated(t)/ex.ge_association(t) == pytest.approx(b, rel=1e-11)


def test_ge_rotor_counts_and_mixture() -> None:
    # Single 100 cm^-1 oscillator. K = ±1 costs 4 cm^-1 on the prolate top.
    ts = ex._ge_counts(12, (100.0,), (6., 2., 2.), False)
    origin, counts = next(ts)
    assert origin == 12
    assert [counts[i] for i in (0, 99, 100, 200)] == [1, 1, 2, 3]
    origin, counts = next(ts)
    assert origin == 16
    assert [counts[i] for i in (0, 3, 4, 100, 104)] == [1, 1, 3, 4, 6]
    origin, counts = next(ex._ge_counts(0, (100.0,), (6., 2., 2.), True))
    assert origin == -50
    assert [counts[i] for i in (99, 100, 101, 199, 200, 201)] == [1, 2, 1, 1, 2, 1]
    k = math.log(2)/10
    assert ex._ge_mixture([(0, 1, k, .2), (0, 1, k, .8)], 1000) == pytest.approx((10., .5), abs=1e-8)
    # At t=10 fs the two subpopulations have survival 1/4 and 3/4.
    cells = [(0, 1, math.log(4)/10, .05), (0, 1, math.log(4/3)/10, .25)]
    assert ex._ge_mixture(cells, 2000) == pytest.approx((10., .15), abs=1e-8)
    with pytest.raises(ArithmeticError):
        ex._ge_mixture([(0, 1, 0., .2)], 1500)


def test_ge_rotor_decimal_half_even() -> None:
    # At J=50, (A-Bbar) K² = 8610.5 exactly for the two highest |K| states.
    # A single vibrational ground state isolates the rotational staircase.
    seq = ex._ge_counts(0, (50000.,), (3.6640, .2264, .2132), False)
    for _ in range(50):
        next(seq)
    _, counts = next(seq)
    assert counts[8609:8612] == [99, 101, 101]


def _ge_fake(t: int, i: int) -> ex.Row:
    # A bypass product, a first-spell censor, a late product from OFF at 1200 fs,
    # a return after re-entry and a no-contact guard.
    z = math.floor(500000/qct.DT)
    status, contact, tick, spells, first, running, links, stage, mask, on = (
        (1, 0, ex.WAIT+2, 0, 0, 0, 3, 1200, 0, 0),
        (2, 0, z, 1, 51, 51, 35, 500000, 15, 8),
        (1, 0, ex.LIMIT+100, 1, 200, 0, 3, 20000, 1, 0),
        (0, 0, ex.LIMIT+5000, 2, 300, 0, 18, 20000, 1, 1),
        (3, -1, 3*ex.LIMIT, 0, 0, 0, 33, 1200, 0, 0),
    )[i]
    data = (t, i, ex.ge_seed(t, i), 1, .2, f"{t+i:064x}", tick, status, contact, first+max(0, spells-1),
            first, spells, first, running, links, 0, 0, 0, f"{t+i+10:064x}", stage, mask, on)
    return dict(zip(ex.GE_FIELDS, map(str, data), strict=True))


@pytest.mark.parametrize(("key", "bad"), [("timeout_mask", "3"), ("resident_mask", "2"),
                                          ("deadline_fs", "1200"), ("running", "2"), ("ticks", "10")])
def test_ge_timeout_validation(key: str, bad: str) -> None:
    row = _ge_fake(1500, 2)
    ex._ge_validate(row)
    row[key] = bad
    with pytest.raises(ValueError, match="observer"):
        ex._ge_validate(row)


def test_ge_score_population(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(ex, "GE_PLAN", dict.fromkeys(ex.EA_PLAN, 5))
    path = tmp_path / "raw.tsv"
    rows = [_ge_fake(t, i) for t in ex.GE_PLAN for i in range(5)]
    with path.open("w", newline="", encoding="ascii") as f:
        writer = csv.DictWriter(f, ex.GE_FIELDS, delimiter="\t")
        writer.writeheader()
        writer.writerows(rows)
    monkeypatch.setattr(ex, "ge_proxy", lambda: {t: (200*qct.DT, 1/3) for t in ex.GE_PLAN})
    ex.ge_score(path, tmp_path / "unit")

    def read(name: str) -> list[ex.Row]:
        with (tmp_path / f"unit_{name}.tsv").open(encoding="ascii") as f:
            return list(csv.DictReader(f, delimiter="\t"))

    for t, row in zip(ex.GE_PLAN, read("branches"), strict=True):
        assert [int(row[k]) for k in "ever_HOCO forward back open bypass reentries first_censored".split()] == [
            3, 1, 1, 1, 1, 1, 1]
        assert float(row["B"]) == 1/3 and float(row["B_all_open_hit"]) == 2/3
        assert float(row["KM_median_fs"]) == 200*qct.DT
        assert float(row["k_ever_HOCO"]) == ex.flux(t)*ex.electronic(t)*3/5
    assert [r["timeout"] for r in read("deadlines")][:4] == ["3", "1", "1", "1"]
    assert [r["resident"] for r in read("deadlines")][:4] == ["1", "0", "0", "1"]
    assert [r["lifetime"] for r in read("gate")] == ["UNKNOWN", "PASS", "PASS"]
    assert [r["branch"] for r in read("gate")] == ["UNKNOWN", "PASS", "FAIL"]
    assert all(r["joint"] == "FAIL" for r in read("gate"))
    assert [r["hit_per_N"] for r in read("outcomes")] == ["0.4"]*3
    assert [int(r["ticks"]) for r in read("km")][:3] == [50, 200, 300]
    path.write_text(path.read_text().replace(str(ex.ge_seed(1000, 0)), str(ex.ea_seed(1000, 0))))
    with pytest.raises(ValueError, match="order"):
        ex.read_raw(path, ge=True)


def test_ge_resume_off_and_on(monkeypatch: pytest.MonkeyPatch) -> None:
    """Script only the observer boundaries. The first timeout is OFF and must continue."""
    prior: list[tuple[int, ...]] = []

    def advance(frame: c.Frame, limit: int, old: tuple[int, ...]) -> tuple[tuple[int, ...], c.Frame]:
        assert old == (prior[-1] if prior else ())
        j = len(prior)
        assert limit == math.floor(ex.GE_STAGES[j]/qct.DT)
        active = int(j == 1)
        seen = int(j > 0)
        # Return the same physical frame to isolate driver logic from integration.
        stats = (limit, 2 if j < 2 else 0, 0, seen, seen, seen, seen, active,
                 35 if active else 33, 0, 0, -1, 9)
        prior.append(stats)
        return stats, frame

    monkeypatch.setattr(ex, "fa_segment", advance)
    result = ex._ge_job((1500, 0))
    assert len(prior) == 3 and result[-3:] == (100000, 3, 2)
    assert result[7] == 0


def test_ge_empty_complex_and_zero_rate(tmp_path: Path) -> None:
    groups = {t: [_ge_fake(t, 4)] for t in ex.GE_PLAN}
    ex.ge_tables(groups, {t: (100., .1) for t in groups}, tmp_path / "empty")
    with (tmp_path/"empty_gate.tsv").open(encoding="ascii") as f:
        rows = list(csv.DictReader(f, delimiter="\t"))
    assert len(rows) == 3 and all(r["joint"] == "FAIL" and not r["slope_K"] for r in rows)
    assert rows[1]["lifetime"] == rows[1]["branch"] == "INCONCLUSIVE"


@FA_NATIVE
def test_ge_real_row(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(ex, "GE_PLAN", dict.fromkeys(ex.EA_PLAN, 1))
    path = tmp_path / "ge.tsv"
    ex.ge_run(path, 1)
    groups = ex.read_raw(path, ge=True)
    for t, rows in groups.items():
        row = rows[0]
        frame = ex.launch(t, 0, path=True, fresh=True)[0]
        raw, end = ex.fa_segment(frame, math.floor(500000/qct.DT))
        assert row["start_root"] == frame.root() and row["end_root"] == end.root()
        assert tuple(int(row[k]) for k in ex.RAW[6:17]) == raw[:11]
    with pytest.raises(ValueError, match="new"):
        ex.ge_run(path, 1)


def test_ie_freeze_and_core(monkeypatch: pytest.MonkeyPatch) -> None:
    ex.check_ie()
    assert ex.IE_GRAINS == (315, 370, 425) and ex.IE_N == 320
    seeds = {ex.ie_seed(g, i) for i in range(320) for g in ex.IE_GRAINS}
    assert len(seeds) == 960 and min(seeds) > ex.ge_seed(2000, 11999)
    for bad in (-1, 320, True):
        with pytest.raises(ValueError):
            ex.ie_seed(315, bad)
    for grain in ex.IE_GRAINS:
        f, draws = ex.ie_launch(grain, 0)
        assert draws > 0 and f.momentum() == (0, 0, 0) and type(f) is hp.PathFrame
        assert ex.ie_seed(grain, 0) == 275202612310000000 + 1000*grain
        d = [math.dist(f.x[i], f.x[j])/c.Q for i, j in EDGES]
        assert .96 <= d[0] <= 1.41 and 1.01 <= d[1] <= 1.499 and .71 <= d[5] <= 1.099
        assert d[2] >= 1.611 and d[3] >= 1.981 and d[4] >= 1.651
        cm = (float(f.energy()) + 15.86602142 + 104.62/96.48533212331002)*8065.543937
        assert abs(cm - 35*(grain+.5)) < .01
        assert f.step().undo() == f
        assert ex.ie_angular(f) > 0
    monkeypatch.setattr(ex, "IE_PIN", "0"*64)
    with pytest.raises(ValueError, match="registration"):
        ex.check_ie()


def test_ie_branch_interval_and_rate() -> None:
    # At .10 the inclusive band is [.05, .15]. Either exit assignment is allowed.
    ref = Fraction(1, 10)
    assert ex.ie_branch(5, 10, 100, ref) == "PASS"
    assert ex.ie_branch(4, 1, 100, ref) == "INCONCLUSIVE"
    assert ex.ie_branch(15, 1, 100, ref) == "INCONCLUSIVE"
    assert ex.ie_branch(4, 0, 100, ref) == ex.ie_branch(16, 20, 100, ref) == "FAIL"
    with pytest.raises(ValueError):
        ex.ie_branch(1, 3, 3, ref)
    rows = [dict(status=str(i), occupied=str(t), first="3", spells="2", ticks="100")
            for i, t in enumerate((10, 20, 30))]
    summary, k = ex._ie_summary(rows)
    assert k == 2/(60*Fraction(str(qct.DT))/1000)
    assert summary[0:5] == (3, 1, 1, 1, 300)
    assert summary[7] == 3 and summary[10] == .5 and summary[-3:] == (1/3, 2/3, 1/3)
    only_open, zero = ex._ie_summary(rows[2:])
    assert zero == 0 and only_open[10:13] == (None, None, None)


def test_ie_mesmer_channels(tmp_path: Path) -> None:
    source = tmp_path / "a.test"
    text = "".join(f"k_f(e) grains for {r}:\n{{\n" +
                   "".join(f"{35*g+17} {k}\n" for g in ex.IE_GRAINS) + "}\n"
                   for r, k in (("R6", "1e11"), ("R5", "9e11")))
    source.write_text(text, encoding="ascii")
    ex.ie_reference(source, source, tmp_path / "ref")
    ref = tmp_path / "ref_reference.tsv"
    assert ex._ie_targets(ref) == dict.fromkeys(ex.IE_GRAINS, (1, Fraction(1, 10)))
    ref.write_text(ref.read_text().replace("1e11", "1.02e11", 1))
    with pytest.raises(ValueError, match="consistency"):
        ex._ie_targets(ref)
    for bad in (text + text, text.replace("R6", "R5"), text.replace("1e11", "nan"),
                text.replace("11042", "11043", 1), text.replace("11042", "10000")):
        source.write_text(bad, encoding="ascii")
        with pytest.raises(ValueError):
            ex._ie_extract(source)


def test_ie_raw_validation(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(ex, "IE_N", 1)
    data: list[tuple[object, ...]] = []
    for g in ex.IE_GRAINS:
        v = ex.ie_energy(g)
        data.append((g, 0, ex.ie_seed(g, 0), 1, f"{g:064x}", v, 40., ex.IE_LIMIT, 2, 0,
                     ex.IE_LIMIT+1, ex.IE_LIMIT+1, 1, ex.IE_LIMIT+1, ex.IE_LIMIT+1, 35, 0, 0, -1,
                     round(v*c.F), 0., "f"*64))
    path = tmp_path / "raw.tsv"
    ex._tsv(path, " ".join(ex.IE_FIELDS), data)
    row = ex.ie_read(path)[315][0]
    for key, value in (("ticks", "1"), ("drift_Q40", "-1"), ("energy_eV", "nan"),
                       ("delta_eV", ".2"), ("L_hbar", "inf"), ("spells", "2"), ("first", "0"),
                       ("seed", "1"), ("links", "3"), ("end_root", "0"), ("status", "02")):
        with pytest.raises(ValueError):
            ex._ie_validate({**row, key: value}, 315, 0)
    ex._tsv(path, " ".join(ex.IE_FIELDS), data[:-1])
    with pytest.raises(ValueError):
        ex.ie_read(path)


def test_ie_published_input_replay(tmp_path: Path) -> None:
    raw = Path(f"{ex.IE}_raw.tsv")
    ref = Path(f"{ex.IE}_reference.tsv")
    out = tmp_path / "ie"
    ex.ie_score(raw, out, ref)
    for table in ("gate", "angular"):
        with (Path(f"{out}_{table}.tsv").open(encoding="ascii") as a,
              Path(f"{ex.IE}_{table}.tsv").open(encoding="ascii") as b):
            for actual, saved in zip(csv.reader(a, delimiter="\t"), csv.reader(b, delimiter="\t"), strict=True):
                for value, expected in zip(actual, saved, strict=True):
                    if value != expected:
                        assert float(value) == pytest.approx(float(expected), rel=1e-12, abs=1e-15)
    altered = tmp_path / "altered.tsv"
    altered.write_bytes(ref.read_bytes().replace(b"1.8402", b"1.2402"))
    with pytest.raises(ValueError, match="digest"):
        ex.ie_score(raw, out, altered)


@FA_NATIVE
def test_ie_initial_plateau_against_python() -> None:
    for g in ex.IE_GRAINS:
        f, _ = ex.ie_launch(g, 0)
        stats, end = ex.fa_segment(f, 16)
        assert stats[:9] == (16, 2, 0, 17, 17, 1, 17, 17, 35)
        for _ in range(16):
            f = f.step()
        assert end == f


JE_NATIVE = pytest.mark.skipif(
    not all(Path(ex.__file__).with_name(n).exists() for n in ("_escape.so", "_escape_ref.so")),
    reason="optional fast and reference RM-27g libraries"
)


def test_je_addresses_and_shell(monkeypatch: pytest.MonkeyPatch) -> None:
    ex.check_je()
    assert ex.JE_LIMIT == math.floor(16000/qct.DT) == 1609350
    assert ex.EA_PLAN == {1000: 24000, 1500: 16000, 2000: 12000}
    assert ex.je_seed(315, 0) == 276202701010315000
    assert ex.je_seed(2000, 11999) == 277202701012011999
    for job in ((315, 320), (316, 0), (1500, 16000), (315, True), (True, 0)):
        with pytest.raises(ValueError):
            ex.je_seed(*job)
    with pytest.raises(ValueError):
        ex.launch(1000, 0, path=True, escape=True)
    f, _, _ = ex.launch(1000, 0, escape=True)
    assert type(f) is ex.he.EscapeFrame and f.momentum() == (0, 0, 0)
    for grain in ex.IE_GRAINS:
        start, draws = ex._shell(grain, ex.je_seed(grain, 0), ex.he.EscapeFrame)
        assert start.momentum() == (0, 0, 0) and draws >= 1
        assert math.isclose(float(start.energy()), ex.ie_energy(grain), rel_tol=0., abs_tol=1.e-4)
        assert start.step().undo() == start
        with pytest.raises(ValueError):
            ex.je_segment(start, ex.IE_LIMIT)
    monkeypatch.setattr(ex, "JE_PIN", "0"*64)
    with pytest.raises(ValueError, match="RM-27g registration"):
        ex.check_je()


def test_je_slope_is_sole_thermal_vote(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """Tiny synthetic tables. Thermal k and residence deliberately miss."""
    monkeypatch.setattr(ex, "IE_N", 20)
    monkeypatch.setattr(ex, "EA_PLAN", {1000: 10, 1500: 10, 2000: 10})
    micro, thermal, out = (tmp_path / x for x in ("micro", "thermal", "summary"))
    rows: list[tuple[object, ...]] = []
    for i in range(20):
        for g, rate in zip(ex.IE_GRAINS, (.19654, 1.26255, 3.54223), strict=True):
            h = i == 0
            v = ex.ie_energy(g)
            duration = round(1000/(rate*qct.DT))
            rows.append((g, i, ex.je_seed(g, i), 1, f"{g*100+i:064x}", v, 41.,
                         duration+(ex.WAIT if h else 1), int(h), 0, duration, duration, 1, duration, 0,
                         3 if h else 33, 0, 0, duration if h else -1, round(v*c.F), 0., f"{g*100+i+1:064x}"))
    ex._tsv(micro, " ".join(ex.IE_FIELDS), rows)
    with pytest.raises(ValueError):
        ex.ie_read(micro)
    data: list[tuple[object, ...]] = []
    for t, n in ex.EA_PLAN.items():
        for i in range(n):
            h = i < (2 if t == 2000 else 1)
            data.append((t, i, ex.je_seed(t, i), 2., .1, f"{t+i:064x}", ex.WAIT+2, int(h), 1,
                         0, 0, 0, 0, 0, 3 if h else 33, 0, 0, 0., f"{t+10+i:064x}"))
    ex._tsv(thermal, " ".join(ex.RAW), data)
    assert ex.je_score(micro, thermal, out) == "PASS"
    with (tmp_path/"summary_thermal_gate.tsv").open() as f:
        diagnostic = next(csv.DictReader(f, delimiter="\t"))
    assert diagnostic["slope_ok"] == "1" and diagnostic["verdict"] == "FAIL"
    assert diagnostic["rates_ok"] == diagnostic["residence_ok"] == "0"
    for field, value in ((14, 99), (6, 4*ex.LIMIT+1), (15, 1 << 63), (5, "x"*64),
                         (5, rows[0][4]), (2, ex.ea_seed(1000, 0))):
        bad = [*data]
        bad[0] = (*data[0][:field], value, *data[0][field+1:])
        ex._tsv(thermal, " ".join(ex.RAW), bad)
        with pytest.raises(ValueError):
            ex.je_score(micro, thermal, out)
    data[0] = (*data[0][:7], 0, *data[0][8:14], 33, *data[0][15:])
    ex._tsv(thermal, " ".join(ex.RAW), data)
    assert ex.je_score(micro, thermal, out) == "FAIL"
    ex._tsv(thermal, " ".join(ex.RAW), data[:-1])
    with pytest.raises(ValueError):
        ex.je_score(micro, thermal, out)


def test_je_saved_adducts(tmp_path: Path) -> None:
    """Validate all archived addresses, durations, uncertainty estimates and decisions."""
    ex.check_je()
    raw = Path(f"{ex.JE}_raw.tsv")
    groups = ex.ie_read(raw, escape=True)
    with pytest.raises(ValueError):
        ex.ie_read(raw)
    ref = ex._ie_targets(Path(f"{ex.IE}_reference.tsv"))
    prefix = tmp_path / "je"
    ex._decay_tables(groups, prefix, ref, escape=True)
    ex.je_elapsed(raw, prefix)
    for suffix in ("gate", "angular", "elapsed"):
        with (Path(f"{prefix}_{suffix}.tsv").open(encoding="ascii") as f,
              Path(f"{ex.JE}_{suffix}.tsv").open(encoding="ascii") as saved):
            for a, b in zip(csv.reader(f, delimiter="\t"), csv.reader(saved, delimiter="\t"), strict=True):
                for x, y in zip(a, b, strict=True):
                    if x != y:
                        assert math.isclose(float(x), float(y), rel_tol=1e-12, abs_tol=1e-30)


@JE_NATIVE
def test_je_integer_replay() -> None:
    for g in ex.IE_GRAINS:
        start, _ = ex._shell(g, ex.je_seed(g, 3), ex.he.EscapeFrame)
        stats, end = ex.je_segment(start, ex.JE_LIMIT, 16)
        assert (stats, end) == ex.je_segment(start, ex.JE_LIMIT, 16, True)
        for _ in range(16):
            start = start.step()
        assert end == start
    # Probe the correction, including the s > 2 A tail and both assignments.
    rng = Random(270101)
    for i in range(100):
        r, s, h = rng.uniform(.81, 1.63), rng.uniform(.95, 2.05), rng.uniform(.60, 1.35)
        sites = ((0., 0.), (-.6*r, .8*r), (s, 0.), (s+.6*h, -.8*h))
        shift = qct.BOX//2
        x = tuple((shift+round(sites[k][0]*c.Q), shift+round(sites[k][1]*c.Q), shift)
                  for k in ((0, 1, 2, 3) if i%2 else (0, 2, 1, 3)))
        f = ex.he.EscapeFrame(qct.BOX, ex.SP, x, ((0, 0, 0),)*4)
        fast = ex.je_segment(f, ex.LIMIT, 1)
        assert fast == ex.je_segment(f, ex.LIMIT, 1, True)
        assert fast[1] == f.step()
