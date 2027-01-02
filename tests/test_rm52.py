"""Independent checks of RM-52 off-ledger sampling, labels and stock accounting."""

import math
import random
from dataclasses import replace
from hashlib import sha256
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


def test_ternary_registered_flux_draws() -> None:
    # The registered stream includes analytic misses. Check the inverse
    # five-ball CDF, not just the range of radii conditional on launching.
    for i in range(64):
        seed = 520000000000000000 + i
        _, radius, energy, _ = r.ternary(seed)
        rng = random.Random(seed)
        for _ in range(6):
            rng.gauss(0, 1)
        expected = rng.gammavariate(7 / 2, box.KT)
        for _ in range(6):
            rng.gauss(0, 1)
        assert math.isclose(energy, expected, rel_tol=1e-13)
        assert math.isclose((radius / 5) ** 5, rng.random(), rel_tol=1e-13)


def test_earliest_incoming_crossing(monkeypatch: pytest.MonkeyPatch) -> None:
    # Collinear line: atoms 0 and 1 have opposite velocities. Atom 2
    # stays at -8/sqrt(6) Å. All three pairs cross the contact sphere.
    class Line:
        def __init__(self, seed: int) -> None:
            self.draws = iter((1, 0, 0, 0, 0, 0, 0, 0, 0, 1, 0, 0))

        def gauss(self, mean: float, sigma: float) -> int:
            return next(self.draws)

        def gammavariate(self, shape: float, scale: float) -> float:
            return scale

        def random(self) -> float:
            return (4 / 5) ** 5

    with monkeypatch.context() as patch:
        patch.setattr(r.random, "Random", Line)
        f, radius, _, status = r.ternary(520000000000000000)
    assert f is not None and status == "" and math.isclose(radius, 4)
    assert abs(f.x[2][0] - r.MID + 8 * r.Q / math.sqrt(6)) <= 1
    assert abs(f.x[0][0] - f.x[2][0] + 2.55 * r.Q) <= 2
    assert f.x[0][0] < f.x[2][0] < f.x[1][0]
    assert f.p[0][0] > f.p[2][0] > f.p[1][0]
    assert f.momentum() == r.b.ZERO
    assert not r.mixed.neighbours(f.box, f.x)


# Stream, bonds, fragment containing atom 0, label, credited. Both
# hydrogens in H2 can transfer, and either H can survive in HNO.
@pytest.mark.parametrize(
    "j,bonds,left,label,hit",
    [
        (1, ((0, 1),), (0, 1), "NH+H", True),
        (1, ((0, 2),), (0, 2), "NH+H", True),
        (2, ((0, 2),), (0, 2), "N+H2", True),
        (2, ((0, 1),), (0, 1), "exchange", False),
        (3, ((0, 1),), (0, 1), "NO+H", True),
        (3, ((0, 2),), (0, 2), "N+OH", False),
        (4, ((0, 2), (1, 3)), (0, 2), "NO+H2", True),
        (4, ((0, 1), (0, 3)), (0, 1, 3), "N+H2O", True),
        (4, ((0, 2), (1, 2)), (0, 1, 2), "H+HNO", True),
        (4, ((0, 2), (2, 3)), (0, 2, 3), "H+HNO", True),
        (4, ((0, 1), (0, 2)), (0, 1, 2), "H+HON", False),
        (4, ((1, 2), (2, 3)), (0,), "O+NH2", False),
        (4, ((0, 3), (1, 2)), (0, 3), "exchange", False),
        (5, ((0, 1),), (0, 1), "NO+H", True),
        (5, ((0, 2),), (0, 2), "NH+O", False),
    ],
)
def test_binary_products(
    j: int, bonds: tuple[tuple[int, int], ...], left: tuple[int, ...], label: str, hit: bool
) -> None:
    species = r.LEFT[j] + r.RIGHT[j]
    n = len(species)
    # Supply the explicit graph to the real COM and separation checks.
    x = tuple(((8 if k in left else 18) * r.Q, (10 + k) * r.Q, r.MID) for k in range(n))
    p = tuple((len(left) - n if k in left else len(left), 0, 0) for k in range(n))
    f = nc.Frame(26 * r.Q, species, x, p)
    assert f.momentum() == r.b.ZERO
    assert r.binary_exit(j, f, bonds) == label
    assert (label in r.HITS[j]) is hit
    approaching = replace(f, p=tuple((-v, 0, 0) for v, _, _ in p))
    assert r.binary_exit(j, approaching, bonds) == ""


def test_portable_wire_preserves_receipts() -> None:
    row = dict(
        j="0",
        i="1",
        seed="41",
        b_A="2.1234567885",
        E_eV="0.1234567895",
        initial="-",
        tick="0",
        peak="0",
        terminal="-",
        status="miss",
    )
    expected = (
        b"j\ti\tseed\tb_A\tE_eV\tinitial\ttick\tpeak\tterminal\tstatus\n"
        b"0\t1\t41\t2.123456788\t0.123456790\t-\t0\t0\t-\tmiss\n"
    )
    assert r.portable_batch([row]) == expected
    assert row["b_A"] == "2.1234567885" and row["E_eV"] == "0.1234567895"
    near = dict(row, b_A="2.1234567880000001", E_eV="0.1234567899999999")
    assert r.portable_batch([near]) == expected
    for key in row:
        replacement = "1.00000001" if key in ("b_A", "E_eV") else "changed"
        assert r.portable_batch([{**row, key: replacement}]) != expected
    with pytest.raises(ArithmeticError, match="scalar"):
        r.portable_batch([dict(row, E_eV="NaN")])


def test_score_emits_separate_manifests(tmp_path: Path) -> None:
    # Score real 512-address prefixes with synthetic receipts. Rounding the
    # first hit before scoring would move it into the outer annulus.
    for j in range(6):
        rows = [
            dict(
                j=j,
                i=i,
                seed=520000000000000000 + j * 10000000 + i,
                b_A=r.DISKS[j] - 0.25000000001,
                E_eV=0.456789123045,
                initial="a" * 64,
                tick=2048,
                peak=0,
                terminal="b" * 64,
                status=r.HITS[j][0] if not i else "return",
            )
            for i in range(512)
        ]
        box.write_table(tmp_path / f"j{j}_00000.tsv", rows)
    r.score(tmp_path, tmp_path)
    raw, portable, rates = (
        src.read(tmp_path / (r.STEM + k + ".tsv")) for k in ("batches", "batches_portable", "rates")
    )
    assert len(raw) == len(portable) == len(rates) == 6
    for a, b, rate in zip(raw, portable, rates, strict=True):
        f = tmp_path / a["file"]
        assert a["sha256"] == src.digest(f) != b["sha256"]
        data = r.portable_batch(src.read(f))
        assert b == dict(a, size=str(len(data)), sha256=sha256(data).hexdigest())
        assert rate["hits"] == "1" and rate["outer_hits"] == "0"
