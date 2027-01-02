"""Independent checks of RM-52 off-ledger sampling, labels and stock accounting."""

import math
from dataclasses import replace
from pathlib import Path

import pytest

from experiments import rm52 as r
from simtheory import mixed_box_core as box, mixed_paths as mp, mixed_sources_core as src
from simtheory.contracts.reactive_md import nitrogen_competition as nc


def test_registered_targets_and_gates() -> None:
    r.freeze()
    assert math.isclose(r.target(0), 7.267220926874317e-32)
    assert math.isclose(r.target(1), 4.884672694170066e-13)
    assert math.isclose(r.target(5), 3.9361034661958e-11)
    # 5-ball volume times the mean chi_6 speed combines to pi^(5/2)/sqrt(2).
    speed_unit = math.sqrt(box.KT / (r.qct.AMU * r.mu(0)))
    assert math.isclose(r.scale(0), math.sqrt(3 / 8) * math.pi**2.5 * 5**5 * speed_unit * 1e-33)
    assert r.gate(5, 4096, 0, 0)["screen"] == "slow"
    assert r.gate(5, 4096, 130, 0)["screen"] == "pass"
    assert r.gate(5, 4096, 130, 500)["screen"] == "indeterminate"
    assert r.gate(5, 4096, 1200, 0)["screen"] == "fast"
    assert r.gate(5, 512, 0, 0)["screen"] == "incomplete"
    with pytest.raises(ArithmeticError):
        r.gate(5, 512, 2, 511)


def test_six_dimensional_transform() -> None:
    q = [1.5, 2.0, -1.0, 3.0, -1.5, 2.5]
    x = r.jacobi(q)
    assert math.isclose(sum(v * v for row in x for v in row), sum(v * v for v in q))
    assert all(math.isclose(sum(col), 0, abs_tol=1e-14) for col in zip(*x, strict=True))
    f, _, _, _ = r.ternary(520000000000000000)
    assert f is not None and f.momentum() == r.b.ZERO
    assert not r.mixed.neighbours(f.box, f.x)
    assert f.forces().potential == 0
    d = min(math.dist(f.x[i], f.x[j]) for i, j in ((0, 1), (1, 2), (0, 2)))
    assert math.isclose(d / r.Q, 2.55, abs_tol=2 / r.Q)


def test_three_body_escape_needs_binding() -> None:
    q = r.Q
    f = nc.Frame(26 * q, (2, 2, 2), ((8 * q, 0, 0), (9 * q, 0, 0), (16 * q, 0, 0)), ((-1, 0, 0), (-1, 0, 0), (2, 0, 0)))
    boundary = 6 * box.FAC[2]
    assert r.n3_exit(f, boundary - 1) == "N2+N"
    assert not r.n3_exit(f, boundary)
    assert not r.n3_exit(replace(f, p=((1, 0, 0), (1, 0, 0), (-2, 0, 0))), boundary - 1)


@pytest.mark.parametrize("j", range(1, 6))
def test_binary_launch(j: int) -> None:
    seed = 520000000000000000 + j * 10000000
    f, impact, e = r.binary(j, seed)
    assert type(f) is nc.Frame and f.momentum() == r.b.ZERO
    assert 0 <= impact <= r.DISKS[j] and e > 0
    assert not r.binary_exit(j, f, f.forces().bonds)
    if j == 5:
        prior, _, _ = box.atom_launch("N+OH", seed)
        assert (prior.x, prior.p) == (f.x, f.p)


def test_four_atom_isomers_and_exchange() -> None:
    # O,H,N,H, with the final H leaving.
    q = r.Q
    f = nc.Frame(
        26 * q,
        (1, 0, 2, 0),
        ((9 * q, 0, 0), (11 * q, 0, 0), (10 * q, 0, 0), (19 * q, 0, 0)),
        ((-1, 0, 0), (0, 0, 0), (0, 0, 0), (1, 0, 0)),
    )
    assert r.binary_exit(4, f, ((0, 2), (1, 2))) == "H+HNO"
    assert r.binary_exit(4, f, ((0, 2), (0, 1))) == "H+HON"
    assert not r.binary_exit(4, f, ((0, 2),))
    g, _, _ = r.binary(2, 520000000020000000)
    assert r.binary_exit(2, replace(g, x=f.x[:2] + f.x[3:], p=f.p[:2] + f.p[3:]), ((0, 1),)) == "exchange"


def test_stock_is_independent_of_partner_swap() -> None:
    # An N from the free pool joins an N2 and releases its partner. No net loss.
    sp = (2,) * 32
    start = tuple((i, i + 1) for i in range(0, 16, 2))
    g = [mp.adjacency(32, edges) for edges in (start, ((0, 16), *start[1:]))]
    tr = mp.Trace(sp, [0, 20], g)
    ph = r.exposures(tr, 1000)
    assert ph == [16 * 15 * 14 * 1000, 0, 0, 0, 0, 0]
    snap = dict(
        tick="1000", N="16", N2="8", NH="0", NO="0", other_N="0", ph_nnn=str(ph[0]), ph_H2="0", ph_OH="0", ref_NNM="0"
    )
    result = r.stock(tr, snap, ph)
    assert result["loss"] == result["net_N2_atoms"] == 0
    assert result["free_to_N2"] == result["bound_to_N"] == 1
    edge = dict(tick="20", product="N2", pair="N0,N16", route="N+N2", strict="1")
    labels = r.labels(tr, 1000, [edge], [])
    assert labels["N2", "live", "genesis"] == 7
    assert labels["N2", "live", "N+N2"] == 1
    assert labels["N2", "strict_starts", "N+N2"] == 1


def test_score_rejects_nonprefix(tmp_path: Path) -> None:
    (tmp_path / "j0_00512.tsv").write_text("j\ti\n0\t512\n")
    with pytest.raises(ArithmeticError, match="batch order"):
        r.score(tmp_path, tmp_path)


def test_archived_rates_and_manifest() -> None:
    rates, outcomes, batches = (
        src.read(src.ROOT / (r.STEM + key + ".tsv")) for key in ("rates", "outcomes", "batches")
    )
    assert [row["channel"] for row in rates] == list(r.NAMES)
    for j, row in enumerate(rates):
        counts = {o["status"]: int(o["n"]) for o in outcomes if o["channel"] == r.NAMES[j]}
        n = sum(counts.values())
        hits = sum(counts.get(label, 0) for label in r.HITS[j])
        unresolved = sum(counts.get(label, 0) for label in r.UNKNOWN)
        assert n == int(row["n"]) == r.SIZES[j]
        chunks = [m for m in batches if int(m["stream"]) == j]
        assert [int(m["first"]) for m in chunks] == list(range(0, n, 512))
        assert all(int(m["n"]) == 512 and len(bytes.fromhex(m["sha256"])) == 32 for m in chunks)
        for k, v in r.gate(j, n, hits, unresolved).items():
            if isinstance(v, float):
                assert math.isclose(v, float(row[k]), rel_tol=1e-12)
            else:
                assert str(v) == row[k]


def test_panel_closure_and_episode_balance() -> None:
    panels, channels = (src.read(src.ROOT / (r.STEM + key + ".tsv")) for key in ("panels", "channels"))
    assert len(panels) == 9
    for row in panels:
        assert (
            64 - int(row["free_N"])
            == int(row["loss"])
            == sum(int(row[k]) for k in ("net_N2_atoms", "NH", "NO", "other"))
        )
        counts = {
            (v["product"], v["category"], v["route"]): int(v["count"])
            for v in channels
            if v["panel"] == row["panel"] and v["tick"] == row["tick"]
        }
        starts = sum(counts["NO", "starts", s] for s in r.no.FORWARD)
        ends = sum(counts["NO", "ends", s] for s in r.no.LOSSES)
        assert starts - ends - counts["NO", "tracking", "in_gap"] == int(row["NO"])
        live_n2 = sum(v for (product, k, _), v in counts.items() if product == "N2" and k == "live")
        assert 2 * (live_n2 - 32) == int(row["net_N2_atoms"])
