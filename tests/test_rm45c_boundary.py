"""Signed wall impulse, finite-frequency load and RM-45c report decisions."""

from csv import DictReader
from dataclasses import replace
from fractions import Fraction as F
from math import isclose, pi, sqrt
from pathlib import Path

import pytest

from experiments import rm39_capture as r


def test_signed_wall_support() -> None:
    """Only one uncut B, no ions, and every curl divisible by four."""
    n = 12
    a = r.EMState.vacuum(n, n)
    a.ex[0][0], a.ey[0][0], a.bz[0][0] = 12, 20, 8
    p = r.Resistive()
    p.start(r.Mesh(n, 2))
    # Signed wall charge is div E. Keep it off the mobile token grids.
    p.wall[0], p.wall[1], p.wall[n] = 32, -12, -20
    b = a.step()
    jx = [[0] * n for _ in range(n)]
    jy = [[0] * n for _ in range(n)]
    p.terminate(a, b, r.EMState.vacuum(n, n), jx, jy)
    assert not any(map(any, a.gauss_residuals())) and not any(map(any, b.gauss_residuals()))
    assert (jx[0][0], jy[0][0], b.bz[0][0]) == (7, 6, 10)
    # Field momentum 4 B (Ey_left+Ey_right, -Ex_bottom-Ex_top)
    # goes from 32 (20,-12) to 40 (4+10,-15+10). The wall gets the loss.
    assert (p.ledger[-1].sx, p.ledger[-1].sy) == (80, -184)


def test_midpoint_reflectance() -> None:
    # k=pi/3 gives sin(omega/2)=1/4, midpoint admittance 2/sqrt(15).
    # The incident normal admittances are sqrt(3)/4 and sqrt(7)/4.
    normal = (31 - 12 * sqrt(5)) / (31 + 12 * sqrt(5))
    diagonal = (23 - 2 * sqrt(105)) / (23 + 2 * sqrt(105))
    assert isclose(r.reflectance(pi / 3, 0), normal, rel_tol=1e-13)
    assert isclose(r.reflectance(pi / 3, 45), diagonal, rel_tol=1e-13)


def test_wave_report_thresholds(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    # Feed the reporter summary statistics. Isolate the integer and spectral
    # 45-degree gates independently, keeping normal incidence at its limit.
    pulses = {n: (F(1, 50), 1) for n in r.BOXES}
    diagonal_mean = 0.05

    def spectrum(count: int, angle: int) -> tuple[float, float, float]:
        return (diagonal_mean if angle else 0.02), 0.9, 0.01

    monkeypatch.setattr(r, "spectrum_45c", spectrum)
    for flux, expected in ((-5, True), (-6, False)):
        strip = r.Oblique(100, flux, 100 - abs(flux), 0, 0, 0)
        assert r.wave_report(tmp_path, pulses, strip) == (True, expected)
        with (tmp_path / "2027-01-02_rm45c_waves.tsv").open(encoding="ascii") as stream:
            (row,) = (z for z in DictReader(stream, delimiter="\t") if z["probe"] == "integer_flux")
        assert F(row["fraction"]) == F(abs(flux), 100)
        assert row["pass"] == str(int(expected))
    diagonal_mean = 0.06
    assert r.wave_report(tmp_path, pulses, r.Oblique(100, 1, 99, 0, 0, 0)) == (True, False)


def test_dynamics_closed_budget(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """Synthetic single-box report input. Keep the actual 720-tick capture classifier."""
    box, p = r.Mesh(12, 2), r.Resistive()
    (sample,) = r.capture(box, r.LOW, True, probe=p, limit=0)
    monkeypatch.setattr(r, "BOXES", (box.n,))
    monkeypatch.setattr(r, "END_45B", r.LIMIT)
    rb, top = r.barrier(box.k)
    base = replace(sample, r=rb - F(1, 5), bonded=True, pair=top - r.LOW, fluence=2 * r.LOW, p=0, kinetic=F())
    data = [base]
    zero = (0, 0)
    for t in range(1, r.LIMIT + 1):
        p.motion.append(r.Motion(t, zero, zero, zero, zero, 0, zero))
        p.book(r.Wall(1, 0, 0, 0, 0))
        p.current.append(F())
        p.aligned[t] = 0
        radius = base.r + (F(1, 10) if t in (293, 500) else F())
        data.append(replace(base, tick=t, r=radius, drift=-p.sink[t]))
    trial = r.Trial(box.n, box.k, F(), data, p)
    limit = F(1, 100000)
    for closed, expected in ((limit, True), (limit + r.UNIT, False)):
        data[310] = replace(data[310], drift=closed - p.sink[310])
        assert r.dynamics_45c([trial], tmp_path) is expected
        with (tmp_path / "2027-01-02_rm45c_cases.tsv").open(encoding="ascii") as stream:
            (row,) = DictReader(stream, delimiter="\t")
        assert (row["closed_tick"], row["pass"]) == ("310", str(int(expected)))
