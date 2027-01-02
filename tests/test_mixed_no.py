"""Native-free checks for the RM-36f NO ledger and incident measure."""

from __future__ import annotations

import math
import random
from collections import Counter
from pathlib import Path

import pytest

from experiments import mixed_no as no
from simtheory import mixed_paths as mp
from simtheory.contracts import reactive_bend as b

Edges = tuple[tuple[int, int], ...]
PAIR = ((0, 1),)
WAIT = math.ceil(5 / mp.DT)


def fixture(sp: no.Key, *rows: tuple[int, Edges]) -> mp.Trace:
    return mp.Trace(sp, [t for t, _ in rows], [mp.adjacency(len(sp), edges) for _, edges in rows])


@pytest.mark.parametrize(("third", "edge", "channel"), [(2, (0, 2), "N+NO"), (0, (1, 2), "H+NO"), (1, (1, 2), "O+NO")])
def test_consumption(third: int, edge: tuple[int, int], channel: str) -> None:
    trace = fixture((2, 1, third), (0, ()), (600, PAIR), (800, (edge,)))
    (event,) = no.events(trace, 4, (2, -1, 4))
    assert event["exit_kind"] == channel and event["incoming"] == 2 and event["free_before"] == 1
    assert event["strict_out"] and event["source"] == "N+O"
    assert no.accounting([event], 799)["live"] == 1
    assert no.accounting([event], 800)["live"] == 0


def test_residence_partition_and_precedence() -> None:
    trace = fixture((2, 1, 2, 0, 0), (0, ()), (510, PAIR), (514, ()), (1100, ((0, 2),)), (1200, ((0, 2), (3, 4))))
    assert not no.histories(trace, 514, 514 + WAIT - 1, (0, 1))
    assert no.histories(trace, 514, 514 + WAIT, (0, 1))[0][2] == "free"
    (event,) = no.events(trace, 5, (4, -1, 2, -1, -1))
    assert event["exit_kind"] == "N+NO" and event["begin"] == 1100
    assert "free" in event["qualifying"] and event["strict_out"]


def test_third_atom_does_not_start_free() -> None:
    trace = fixture((2, 1, 2, 0), (0, ()), (600, ((0, 1), (2, 3))), (700, ((0, 2), (2, 3))), (800, ((0, 2),)))
    (event,) = no.events(trace, 4, (2, -1, 4, -1))
    assert event["match"] == "N+NO" and not event["free_before"]
    assert event["outside"] and not event["strict_out"]


def test_gap_is_not_loss_and_censor_is_not_survival() -> None:
    trace = fixture((2, 1), (0, ()), (700, PAIR), (710, ()), (1500, PAIR), (mp.END - 1, ()))
    rows = no.events(trace, 4, (2, -1))
    assert [(r["entry"], r["exit_kind"]) for r in rows] == [("new", "gap"), ("return", "censored")]
    assert rows[0]["match"] == "free"
    assert no.accounting(rows, 1200)["in_gap"] == 1
    assert no.accounting(rows, 1500)["in_gap"] == 0
    assert no.accounting(rows, mp.END)["live"] == 0


def test_swap_and_free_history() -> None:
    trace = fixture((2, 1, 2), (0, ()), (520, PAIR), (2000, ((1, 2),)))
    rows = no.events(trace, 4, (2, -1, 2))
    assert [r["exit_kind"] for r in rows] == ["swap-out", "live"]
    # A known free precursor in the lookback wins over swap history.
    assert rows[1]["source"] == "N+O"
    assert no.accounting(rows, mp.END)["live"] == 1
    flows, states = no.nitrogen(trace, 4, (2, -1, 2))
    assert flows[0]["after"] == "NO"
    assert Counter(r["state"] for r in states) == Counter(free=3, NO=3)
    late = fixture((2, 1, 2), (0, ()), (520, PAIR), (12000, ((1, 2),)))
    assert no.events(late, 4, (2, -1, 2))[1]["source"] == "swap-in"


def test_flux_share_of_kinetic_energy() -> None:
    # Flux sampling gives shape 2 to the incident motion, Maxwell gives
    # 3/2 to the internal motion. Check the order and which gets the draw.
    class Split(random.Random):
        def betavariate(self, alpha: float, beta: float) -> float:
            assert (alpha, beta) == (2.0, 1.5)
            return 0.75

    rng = Split(360698)
    for limit in (0.0, 2.18, 1.47):
        _, _, beam, internal = no.draw_energy(rng, limit)
        assert internal > 0 and math.isclose(beam, 3 * internal)


def test_outcome_prefers_channel_then_free_then_swap_then_other() -> None:
    # Four consecutive eligible partitions in increasing priority.
    # A new N on the old O is a swap. A bonded carbon is unnamed.
    sp = (2, 1, 2, 3)
    exits: tuple[Edges, ...] = (((0, 3),), ((1, 2),), (), ((0, 2),))
    for count, expected in enumerate(("other-out", "swap-out", "free", "N+NO"), 1):
        rows = [(2 * WAIT + j * WAIT, edges) for j, edges in enumerate(exits[:count])]
        tr = fixture(sp, (0, ()), (WAIT, PAIR), *rows)
        event = no.events(tr, 4, (2, -1, 4, -1))[0]
        assert event["match"] == expected
        assert event["begin"] == (count + 1) * WAIT
        assert len(event["qualifying"].split(";")) == count


def test_rate_gate_edges() -> None:
    for ratio in (1 / 3, 1.0, 3.0):
        assert no.rate_gate(ratio) == "PASS"
    for ratio in (math.nextafter(1 / 3, 0), math.nextafter(3.0, math.inf), 3.5, 4.0):
        assert no.rate_gate(ratio) == "FAIL"


def test_masses_and_reference() -> None:
    no.freeze()
    assert math.isclose(no.mass(0, 8192), 1.0)
    for s, expected in enumerate((6.26600343949e-16, 2.96314509305e-16, 3.5e-11)):
        assert math.isclose(no.target(s), expected, rel_tol=1e-10)
    for cut, mass in ((2.18, 0.00149183063), (1.47, 0.0308128746)):
        assert math.isclose(no.mass(cut, 8192), mass, rel_tol=1e-7)
    assert math.isclose(no.survival(1), 0.9598403687301016)
    assert no.survival(8) > no.survival(9) > 0
    rng = random.Random(4242)
    for lim in no.LIMITS:
        for _ in range(15):
            _, gap, e, k = no.draw_energy(rng, lim)
            assert gap + e + k >= lim - 1e-12


@pytest.mark.parametrize("j", range(6))
def test_launch(j: int) -> None:
    f, r = no.launch(j, 7)
    assert type(f) is no.ao.FluxFrame and f.identity[-2:] == (0x434D0018, 25)
    assert f.momentum() == b.ZERO and f.forces().bonds == ((1, 2),)
    assert r["mark"] in (2, 4)
    assert r["A"] >= no.LIMITS[j] - 1e-12 and abs(r["offset"]) < 0.01
    assert no.launch(j, 7)[0] == f
    if j == 5:
        assert f.seed % 2 == 0
    assert no.fate(f.species[0], (1, 2)) == "return"
    edge = (0, 1) if f.species[0] == 2 else (0, 2)
    assert no.fate(f.species[0], edge) == "product"
    assert no.fate(f.species[0], (0, 3 - edge[1])) == ("NH+O" if f.species[0] == 0 else "swap")


def read(name: str) -> list[dict[str, str]]:
    return no.src.read(Path(__file__).resolve().parents[1] / "runs" / (no.STEM + name + ".tsv"))


def test_address_and_literature_gates() -> None:
    summary = read("qct")
    assert [int(row["stream"]) for row in summary if row["primary"] == "1"] == [3, 4, 5]
    assert sum(int(r["N"]) for r in summary) == 135168
    assert len(read("batches")) == 66
    for j, r in enumerate(summary):
        size = int(r["N"])
        assert size == no.SIZES[j] and size == sum(
            int(x["count"]) for x in read("batches") if x["batch"].startswith(f"s{j}_")
        )
        hits = int(r["product"])
        assert hits == sum(int(x["hit"]) for x in read("batches") if x["batch"].startswith(f"s{j}_"))
        assert hits + sum(int(r[k]) for k in ("returned", "swap", "NH_O", "guard", "open")) == size
        coefficient = float(r["probability"]) * float(r["flux"]) * hits / size
        assert math.isclose(coefficient / no.target(no.INCIDENT[j]), float(r["ratio"]))
        assert (1 / 3 <= float(r["ratio"]) <= 3) == (r["gate"] == "PASS")
        assert (float(r["ratio_lo"]) > 3) == (r["flag"] == "high")
    assert [r["flag"] for r in summary] == ["high", "none", "none", "none", "none", "high"]
    initial, retry, _, corrected = read("address")
    assert (int(initial["N"]), int(initial["hits"])) == (4085, 586)
    assert retry["N"] == retry["closed"] and 0.45 < float(corrected["closed"]) / int(corrected["N"]) < 0.55


def test_endpoint_accounting() -> None:
    events = read("events")
    assert len(events) == 139
    assert len(read("receipts")) == 8
    losses = read("endings")
    assert len(losses) == 13
    assert len({(e["draw"], e["product"], e["outlet_tick"]) for e in losses if e["match"] == "N+NO"}) == 6
    assert sum(e["claims"] == "2" for e in losses) == 2
    for row in read("balance"):
        t = int(row["tick"])
        held = row["arm"] == "held25"
        pieces = [e for e in events if (int(e["draw"]) >= 4) == held and int(e["tick"]) <= t]
        assert len(pieces) == int(row["entries"])
        assert sum(int(e["exit_excl"]) > t for e in pieces) == int(row["live"])
        assert int(row["births"]) - int(row["losses"]) - int(row["in_gap"]) == int(row["live"])
        terms = [e for e in read("routes") if e["arm"] == row["arm"] and int(e["tick"]) == t]
        assert sum(int(e["sign"]) * int(e["count"]) for e in terms) == int(row["live"])
        for k in ("gap_signed", "exposure_part", "remainder"):
            assert math.isclose(sum(float(e[k]) for e in terms), float(row[k]), abs_tol=1e-10)


def test_nitrogen_census() -> None:
    for d in range(8):
        for t in no.box.POINTS:
            pool = [r for r in read("nitrogen") if int(r["draw"]) == d and int(r["tick"]) == t]
            assert len({r["N"] for r in pool}) == 32
            assert all(r["mark"] != "6" for r in pool if r["state"] == "NO")
            states = Counter(r["state"] for r in pool)
            (row,) = [r for r in read("draws") if int(r["draw"]) == d and int(r["tick"]) == t]
            assert states["NO"] == int(row["live"])
            assert sum(int(v) for k, v in row.items() if k.startswith("Natoms_")) == 32
            if t == mp.END:
                assert states["N2"] == 2 * sum(int(r["draw"]) == d for r in read("n2"))
        assert sum(int(r["draw"]) == d and r["start"] == "0" for r in read("free")) == 16


def test_empty_spans_and_prior_validation() -> None:
    tr = fixture((2, 1), (0, ()), (700, PAIR))
    assert no.spans_for(tr, 700, 700, (0, 1)) == []
    with pytest.raises(ValueError, match="old NO spells"):
        no.events(tr, 0, (2, -1))
    # Law 30 reuses draw numbers, but has its own histories.
    assert no.events(tr, 0, (2, -1), compare_prior=False)[0]["entry"] == "new"


def test_launch_rejects_zero_radius_and_exhausted_addresses(monkeypatch: pytest.MonkeyPatch) -> None:
    class ZeroFirst(random.Random):
        zero = True

        def random(self) -> float:
            if self.zero:
                self.zero = False
                return 0.0
            return super().random()

    p, _, _, _ = no.draw_energy(ZeroFirst(17), 0.0)
    assert b.dot(p, p) > 0
    monkeypatch.setattr(no.ao, "flux_marks", lambda *args: (2, 6, -1))
    with pytest.raises(ValueError, match="mark address"):
        no.launch(5, 7)


def test_impact_area_measure() -> None:
    # Each address seeds one launch. b²/R² is uniform on [0, 1] for
    # uniform beam area. Uniform radius instead would give mean 1/3.
    fractions: list[float] = []
    for j in range(6):
        for i in range(64):
            f, row = no.launch(j, i)
            _, y, z = f.x[0]
            mid = f.box // 2
            impact = math.hypot(y - mid, z - mid) / b.Q
            assert math.isclose(impact, row["b_A"], rel_tol=0, abs_tol=1 / b.Q)
            assert 0 <= row["b_A"] <= no.RADIUS
            fractions.append((impact / no.RADIUS) ** 2)
    mean = math.fsum(fractions) / len(fractions)
    assert 0.44 <= mean <= 0.56


def test_events_ignore_triplet_flag_but_reject_closed_n() -> None:
    # N is site 1, not the first site. Bit 3 selects the N+NO channel
    # and must not change the N+O2 label in the historical event ledger.
    trace = fixture((1, 2), (0, ()), (600, PAIR))
    for label in (2, 4):
        (plain,) = no.events(trace, 4, (-1, label))
        (flagged,) = no.events(trace, 4, (-1, label | 8))
        assert plain["N_mark"] == label and flagged == plain
    for closed in (6, 14):
        with pytest.raises(ValueError, match="closed N made NO"):
            no.events(trace, 4, (-1, closed))
