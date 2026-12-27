"""Fast acceptance and rejection paths for the XB-9c observer."""

from dataclasses import replace

import pytest

np = pytest.importorskip("numpy")

from experiments import walk_radiate9c as hb
from experiments import walk_radiate9c_mutants as mutants


def test_registration_and_causal_bound(tmp_path, monkeypatch):
    hb.freeze()
    changed = tmp_path / "plan.md"
    changed.write_bytes(hb.PLAN.read_bytes() + b" ")
    with pytest.raises(ValueError, match="registration drift"):
        hb.freeze(changed)
    assert (hb.SIZE, hb.FIRST, hb.STOP, hb.COUNT) == (384, 102, 180, 79)
    assert (hb.M, hb.RADII, hb.LOADS) == (16, (22, 30), (2, 3, 4))
    monkeypatch.setattr(hb, "SIZE", 368)
    with pytest.raises(ValueError, match="image bound"):
        next(hb.trajectory())


def test_zero_exterior_is_exact_across_resize(monkeypatch):
    monkeypatch.setattr(hb, "SIZE", 48)
    for small, full in zip(hb.trajectory(8), hb.trajectory(8, compact=False), strict=True):
        assert small.b.shape[0] == (32 if small.t <= 6 else 48)
        assert (small.t, small.d) == (full.t, full.d)
        for key in ("k", "re", "support", "total", "field"):
            np.testing.assert_array_equal(getattr(small, key), getattr(full, key))
        for key in ("psi", "rho", "beta", "e", "j", "a", "b"):
            axis = int(key in ("psi", "e", "j", "a"))
            np.testing.assert_array_equal(hb.pad(getattr(small, key), 48, axis), getattr(full, key))
    leak = small.e.copy()
    leak[1, -2, 5, 2] = 1
    with pytest.raises(ValueError, match="support guard"):
        hb.guard(replace(small, e=leak))


def test_signed_charge_scan_needs_every_row_and_radius():
    a = np.outer([4, 9, 16], [1.0, 1.01])
    assert hb.scales(a)
    assert not hb.scales(-a)
    assert not hb.scales(np.zeros_like(a))
    for i, j in np.ndindex(a.shape):
        bad = a.copy()
        bad[i, j] *= 1.0000001
        assert not hb.scales(bad)
    with pytest.raises(ValueError, match="scan"):
        hb.scales(a[:2])
    a[2, 0] = np.nan
    with pytest.raises(ValueError, match="scan"):
        hb.scales(a)


def test_budget_is_stricter_than_conservation():
    assert all(hb.radius_gate(79, 76, 2, 1).values())
    assert all(hb.radius_gate(79, 82, -2, -1).values())
    # Exact telescoping can hide large opposite terms.
    bad = hb.radius_gate(79, 79, 3, -3)
    assert bad["radius"] and bad["annulus"] and not bad["storage"] and not bad["work"]
    assert not hb.radius_gate(79, 75.99, 3, 0.01)["radius"]
    assert not hb.radius_gate(79, 78, 0, 0)["annulus"]


def test_wave_is_signed_clean_and_on_frequency():
    sides = np.ones(4)
    times = np.arange(hb.COUNT)[:, None]
    b = np.sin(2 * np.pi * times / hb.metrics.XB7[hb.M][0]) * np.ones((1, 8))
    j = np.zeros_like(b)
    gates, _, _, f = hb.wave_gate(sides, b, j, 4)
    assert all(gates.values()) and abs(f - 0.05066) < 0.001
    assert not hb.wave_gate(np.array([-1, 2, 1, 1]), b, j, 4)[0]["outward"]
    assert not hb.wave_gate(sides * 1e-6, b, j, 4)[0]["outward"]
    assert not hb.wave_gate(sides, b, b * 0.02, 4)[0]["clean"]
    assert not hb.wave_gate(sides, j, j, 4)[0]["clean"]
    assert not hb.wave_gate(sides, np.cos(times), j, 4)[0]["frequency"]
    b[1, 0] = np.nan
    with pytest.raises(ValueError, match="finite wave"):
        hb.wave_gate(sides, b, j, 4)


def test_window_and_volume_accounting(monkeypatch, capsys):
    monkeypatch.setattr(hb, "SIZE", 32)
    monkeypatch.setattr(hb, "RADII", (2, 4))
    monkeypatch.setattr(hb, "FIRST", 2)
    channel = hb.Load(4)
    states = list(hb.trajectory(5))
    for s in states[1:]:
        channel.advance(s.t, *(hb.embed(v, s.d) for v in (s.j, s.rho + s.beta, s.e, s.b)))
        if s.t == 1:
            np.testing.assert_array_equal(channel.start, channel.energy)
    assert max(channel.errors.values()) < hb.TOL
    assert len(channel.rows[2]) == 4
    assert any(row[3] != 0 for row in channel.rows[4])
    with pytest.raises(ValueError, match="incomplete window"):
        channel.report()
    assert "audits=PASS" in capsys.readouterr().out
    with pytest.raises(ValueError, match="nonfinite"):
        channel.audit("split", np.inf)


def test_all_faults_change_named_audits(capsys):
    n = mutants.run()
    lines = capsys.readouterr().out.splitlines()
    names = {line.split()[1] for line in lines if line.startswith("KILL ")}
    assert len(names) == n >= 12
    assert all("SURVIVE" not in line for line in lines)
