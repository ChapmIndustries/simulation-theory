"""RM-58 analytical, boundary and local source checks without a native build."""

import csv
import math
from fractions import Fraction as F

import pytest

from experiments import rm58 as r
from simtheory.contracts import chemistry_em as ce
from simtheory.contracts import chemistry_em_3d as law
from simtheory.contracts import reactive_bend as md


@pytest.mark.parametrize(("energy", "rho"), [(32e-6, 1220.0), (0.01, 10000.0)])
def test_integrate_power_over_hyperbola(energy: float, rho: float) -> None:
    # Include a highly eccentric orbit to distinguish the full integral
    # from the strong-focusing limit. Integrate in angle by midpoint rule.
    a = ce.A / md.Q
    k = ce.G * a / (4 * math.pi)
    mu = md.MASS[md.H] * md.Q**2 / (4 * md.U)
    gamma = 0.96 * 2 * k / (3 * (a / 2) ** 3)
    h = rho * math.sqrt(2 * energy / mu)
    p = mu * h**2 / k
    ecc = math.sqrt(1 + 2 * energy * p / k)
    end = math.acos(-1 / ecc)
    step = end / 4096
    radii = (p / (1 + ecc * math.cos((i + 0.5) * step)) for i in range(4096))
    total = 2 * step * math.fsum(gamma * (k / (mu * x**2)) ** 2 * x**2 / h for x in radii)
    assert math.isclose(r.loss(energy, rho), total, rel_tol=1e-10)


def test_registered_radii_and_area_slope() -> None:
    radii: list[float] = []
    for u, expected in [(32, 1220.627075012), (64, 751.384313700), (128, 462.531497484)]:
        e = u / 1_000_000
        b = r.prediction(e)
        assert math.isclose(b, expected, rel_tol=1e-10)
        assert r.loss(e, 0.999 * b) > e > r.loss(e, 1.001 * b)
        radii.append(b)
    assert math.isclose(r.slope(radii), -1.399998978, abs_tol=1e-9)
    assert math.isclose(r.slope([4.0, 2.0, 1.0]), -2.0)


def test_sorted_positive_boundary() -> None:
    grid = [F(0), F(1, 3), F(1, 2), F(1)]
    # A bisection appends points out of order.
    labels = {grid[i]: "CCSS"[i] for i in [0, 3, 2, 1]}
    assert r.bracket(labels) == (grid[1], grid[2])
    for calls in ("CSSS", "CCCC", "SSSS", "CSCS", "CC?S", "SCCC"):
        assert r.bracket(dict(zip(grid, calls, strict=True))) is None


def test_oblique_ion_packet() -> None:
    p = (1 << 39, -(1 << 35), 1 << 36)
    f = r.frame(16, p)
    assert f.p[0] == p and f.momentum() == md.ZERO
    assert f.x[1][0] - f.x[0][0] == 6 * md.Q
    nxt, _, _ = law.subcycle(f, (md.ZERO, md.ZERO))
    links = law.current(f, nxt, (1, -1))
    data = r.packet(f, nxt, links)
    assert len(data) == 32 and sum(data[:8]) == 0
    assert all(any(data[i : i + 8]) for i in (8, 16, 24))
    assert r.packet(f, None, {}) == data[:8] + [0] * 24
    broken = links.copy()
    broken[next(iter(links))] += 1
    with pytest.raises(ValueError):
        r.packet(f, nxt, broken)


def test_bisect_open_and_reversed() -> None:
    q = [F(0), F(1, 2), F(1)]
    assert r.refinements(dict(zip(q, "SSS", strict=True))) == [F(1, 4)]
    assert r.refinements(dict(zip(q, "CCC", strict=True))) == [F(3, 4)]
    assert r.refinements(dict(zip(q, "CSC", strict=True))) == [F(1, 4), F(3, 4)]
    assert r.refinements(dict(zip(q, "C?S", strict=True))) == []
    assert r.get_key(32, 5802, F(0)) == (32, 5801, F(0))
    assert r.get_key(32, 5802, F(1)) == (32, 5802, F(1))


def test_dressing_divergence_and_dc() -> None:
    np = pytest.importorskip("numpy")
    n = 16
    g = r.green(n)
    f = r.frame(n, (1 << 41, -(1 << 37), 1 << 38))
    e = r.electrostatic(g, r.SOURCE)
    b = r.comoving(g, f)
    assert np.any(b) and np.max(np.abs(r.curl(e, True))) * 10**6 < ce.R
    # Independent Fourier projection of the launch cloud with DC removed.
    s = np.sin(np.pi * np.arange(n) / n) ** 2
    yz = s[:, None] + s[None, :]
    form = (1 - s[:, None]) * (1 - s[None, :])
    stiffness = math.fsum(float(np.sum(t * form / (t + yz))) for t in s[1:]) / n**3
    static = float(np.sum((e.astype(float) / ce.R) ** 2)) * ce.G / 2
    assert math.isclose(static, 18 * stiffness, abs_tol=1e-10, rel_tol=0)
    x, y, z = f.p[0]
    reverse = r.comoving(g, r.frame(n, (-x, -y, -z)))
    # Four rounded links per component and four components per curl stencil.
    assert np.max(np.abs(b + reverse)) <= 16
    assert not np.any(sum(np.roll(b[i], -1, 2 - i) - b[i] for i in range(3)))
    nxt = law.subcycle(f, (md.ZERO, md.ZERO))[0]
    data = r.packet(f, nxt, law.current(f, nxt, r.LABELS))
    s = [a - j for a, j in zip(r.SOURCE, data[8:], strict=True)]
    new = r.electrostatic(g, s)
    for a, state in [(e, f), (new, nxt)]:
        pos, neg = law.deposit(state, r.LABELS)
        div = sum(a[i] - np.roll(a[i], 1, 2 - i) for i in range(3))
        assert np.array_equal(div, np.array(pos) - np.array(neg))
    for i in range(3):
        assert sum(map(int, (e[i] - new[i]).flat)) == sum(data[8 + i * 8 : 16 + i * 8])


def test_published_accounts_and_grid() -> None:
    r.verify()
    with (r.ROOT / "runs/2027-01-02_rm58_summary.tsv").open(newline="") as f:
        rows = list(csv.DictReader(f, delimiter="\t"))
    r.validate_grid([dict(a, n=int(a["n"]), ueV=int(a["ueV"]), seed=int(a["seed"])) for a in rows])
    for row in rows:
        e = F(int(row["ueV"]), 10**6)
        q = F(row["q"])
        rho = q * r.PRED[int(row["ueV"])]
        px, py, pz = map(int, row["P64"].split(","))
        assert F(row["rho_A"]) == rho
        assert abs(F(py**2 + pz**2, r.DEN) - e * (rho / 6) ** 2) <= F(1, 10**9)
        k0 = F(row["K0_eV"])
        assert k0 == F(px**2 + py**2 + pz**2, r.DEN)
        excess = k0 + int(row["Hf0_units"]) * law.UNIT - r.HINF
        assert excess == F(row["excess_eV"]) and abs(excess - e) <= F(1, 10**9)
        dk = F(row["K_eV"]) - k0
        dh = int(row["Hf_units"]) - int(row["Hf0_units"])
        assert dk == F(row["We_eV"]) + F(row["Wm_eV"])
        assert dh == int(row["L_units"]) - int(row["W_units"])
        drift = dk + dh * law.UNIT + F(row["V_eV"])
        assert drift == F(row["drift_eV"]) and abs(drift) <= F(row["peak_eV"]) <= r.BAND
        assert int(row["divB_max"]) == 0 and len(bytes.fromhex(row["trace"])) == 32
        d = int(row["D_units"]) * law.UNIT
        if row["call"] != "?":
            assert row["call"] == ("C" if d > e else "S")
            assert row["adjusted"] == ("C" if d > excess + drift else "S")
