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
