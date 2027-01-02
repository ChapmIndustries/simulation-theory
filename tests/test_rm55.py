"""Native-free RM-55 collider launches and asymptotic classifications."""

from __future__ import annotations

import math

from experiments import rm52 as rm
from simtheory.contracts import reactive_bend as b
from simtheory.contracts.reactive_md import nitrogen_recombination as nr


def test_collider_mass_metric() -> None:
    v = [1.0, 2.0, -3.0, 4.0, -5.0, 6.0]
    for rho in (2.0, nr.MASS[nr.AR] / nr.MASS[rm.N]):
        a, z, c = rm._inverse_three(v, rho)
        for k in range(3):
            assert math.isclose(a[k] + z[k] + rho * c[k], 0.0, abs_tol=1e-13)
            assert math.isclose((a[k] - z[k]) / math.sqrt(2), v[k], rel_tol=1e-13)
            y = math.sqrt(2 * rho / (2 + rho)) * ((a[k] + z[k]) / 2 - c[k])
            assert math.isclose(y, v[k + 3], rel_tol=1e-13)
        kinetic = sum(x * x for x in a + z) + rho * sum(x * x for x in c)
        assert math.isclose(kinetic, sum(x * x for x in v), rel_tol=1e-13)


def test_collider_entrances() -> None:
    for j in (6, 7):
        for i in range(32):
            seed = 550000000000000000 + j * 10000000 + i
            f, impact, energy, status = rm.collider(j, seed)
            assert 0 <= impact <= 5 and energy > 0
            if f is None:
                assert status in ("miss", "launch_guard")
                continue
            assert status == "" and f.seed == seed and f.momentum() == b.ZERO
            assert f.species == ((rm.N,) * 4 if j == 6 else (rm.N, rm.N, nr.AR))
            assert f.forces().bonds == (((2, 3),) if j == 6 else ())
            assert rm.collider_exit(j, f) == ""
            center = tuple(sum(x[k] for x in f.x[2:]) / len(f.x[2:]) for k in range(3))
            radius = 3.60 if j == 6 else 4.60
            gaps = [math.dist(x, center) / b.Q - radius for x in f.x[:2]]
            gaps.append(math.dist(f.x[0], f.x[1]) / b.Q - 2.55)
            assert math.isclose(min(gaps), 0.0, abs_tol=2e-9)
            again, b2, e2, label = rm.collider(j, seed)
            assert again == f and label == status
            assert math.isclose(b2, impact) and math.isclose(e2, energy)
            break
        else:
            raise AssertionError("no incoming beam in fixed prefix")


def _collider_line(x20: tuple[int, ...], px: tuple[int, ...]) -> nr.Frame:
    """Line positions in twentieths of an angstrom and momenta in units Q."""
    sp = (rm.N, rm.N, nr.AR) if len(x20) == 3 else (rm.N,) * 4
    x = tuple((b.nearest(a * b.Q, 20), 13 * b.Q, 13 * b.Q) for a in x20)
    p = tuple((a * b.Q, 0, 0) for a in px)
    return nr.Frame(26 * b.Q, sp, x, p, seed=413)


def test_two_dimer_exit() -> None:
    x = (109, 131, 229, 251)
    away = (-1, -1, 1, 1)
    assert rm.collider_exit(6, _collider_line(x, away)) == "N2+N2"
    assert rm.collider_exit(6, _collider_line((109, 229, 131, 251), (-1, 1, -1, 1))) == "N2+N2"
    # High COM energy does not break a bond. High relative energy does.
    assert rm.collider_exit(6, _collider_line(x, (-2048, -2048, 2048, 2048))) == "N2+N2"
    assert rm.collider_exit(6, _collider_line(x, (-2049, 2047, 1, 1))) == ""
    assert rm.collider_exit(6, _collider_line(x, (1, 1, -1, -1))) == ""
    assert rm.collider_exit(6, _collider_line(x, (0, 0, 0, 0))) == ""
    for positions in (
        (120, 120, 229, 251),  # coincident sites
        (109, 131, 153, 251),  # two candidate bonds share an atom
        (109, 131, 181, 203),  # intergroup contact in the halo
        (109, 131, 187, 209),  # separated but only 3.9 angstroms COM
    ):
        assert rm.collider_exit(6, _collider_line(positions, away)) == ""
    assert rm.collider_exit(6, _collider_line((109, 131, 189, 211), away)) == "N2+N2"


def test_argon_exit() -> None:
    away = (-1, -1, 2)
    assert rm.collider_exit(7, _collider_line((109, 131, 240), away)) == "N2+Ar"
    assert rm.collider_exit(7, _collider_line((109, 131, 240), (1, 1, -2))) == ""
    assert rm.collider_exit(7, _collider_line((109, 131, 230), away)) == ""  # COM only 5.5
    assert rm.collider_exit(7, _collider_line((109, 131, 210), away)) == ""  # still interacting
    assert rm.collider_exit(7, _collider_line((60, 180, 360), (-1, 0, 1))) == "scatter"


def test_collider_scatter_and_exchange() -> None:
    assert rm.collider_exit(6, _collider_line((60, 380, 209, 231), (-1, 1, 0, 0))) == "scatter"
    assert rm.collider_exit(6, _collider_line((209, 380, 231, 60), (0, 1, 0, -1))) == "exchange"
    assert rm.collider_exit(6, _collider_line((60, 180, 300, 420), (-3, -1, 1, 3))) == "scatter"
    assert rm.collider_exit(6, _collider_line((60, 180, 300, 420), (-3, 1, -1, 3))) == ""


def test_registered_scales_and_uncertainty() -> None:
    rm.box.freeze_55()
    assert rm.address(6, 512, True) == 550000000060000512
    assert math.isclose(rm.scale(6) / rm.scale(0), 3 * (2 / 3) ** 1.5)
    assert math.isclose(rm.scale(7) / rm.scale(0), 3 * ((1 + 2 * 14339 / 40907) / 3) ** 1.5)
    assert math.isclose(rm.target(6), 1.6994116628998403e-33)
    assert math.isclose(rm.target(7), 8.641876986949634e-34)
    assert rm.gate(2, 4096, 61, 0, True)["screen"] == "incomplete"
    assert rm.gate(6, 16384, 47, 0, True)["screen"] == "pass"
    assert rm.gate(6, 16384, 47, 1100, True)["screen"] == "indeterminate"
    assert rm.gate(7, 16384, 0, 0, True)["screen"] == "slow"


def test_ar_wire_energy() -> None:
    f = _collider_line((109, 131, 194), (-4, 3, 1))
    assert rm.box.energy(f, f.forces()) == f.energy() * rm.denominator(7)


def test_static_path_and_pair() -> None:
    from experiments import rm55_surface as surface

    for law, r, s, peak in ((30, 1.063226, 1.306423, 60.27619), (33, 1.115003, 1.181523, 27.229314)):
        energy = surface.potential(law, surface.NHH, r, s)
        assert math.isclose((energy + 4.478) * surface.KCAL, peak, abs_tol=0.0001)
        assert math.isclose(surface.potential(law, (2, 2), 1.097685), -9.90518, abs_tol=1e-6)
    assert surface.potential(33, surface.NHH, 1.115003, 1.181523, 120) > energy


def test_partial_panel_never_fills_a_terminal_read() -> None:
    from experiments import nitrogen_competition as experiment

    sp = (2,) * 32
    bound = tuple((i, i + 1) for i in range(0, 16, 2))
    original = experiment.mp.adjacency(len(sp), bound)
    combined = experiment.mp.adjacency(len(sp), (*bound, (16, 17)))
    early, middle, _ = rm.box.POINTS
    tr = experiment.mp.Trace(sp, [0, early + 1, middle + 1], [original, combined, original])
    rows, starts = experiment.profile(tr, (2,) * 32, 33, 11, through=middle)
    assert [(r["tick"], r["N"], r["loss"], r["net_N2_atoms"]) for r in rows] == [
        (early, 16, 0, 0),
        (middle, 14, 2, 2),
    ]
    assert len(starts) == 1 and starts[0]["product"] == "N2"
