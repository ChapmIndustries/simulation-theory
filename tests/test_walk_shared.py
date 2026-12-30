"""Offline checks for the shared walk observers and the scripts that call them."""

import runpy
import sys
from math import sin, tau
from pathlib import Path

import pytest

np = pytest.importorskip("numpy")

from simtheory import grover_slab as slab
from simtheory import walk_crossed8b as gd
from simtheory import walk_crossed8c as hc
from simtheory import walk_radiate9c as load
from simtheory import walker_magnetized_plasma as plasma

SCRIPTS = Path(__file__).resolve().parents[1] / "experiments"


def test_standalone_scripts(monkeypatch, tmp_path):
    """Check imports, registration pins and CLI exports without a sibling package."""
    monkeypatch.chdir(tmp_path)
    monkeypatch.setitem(sys.modules, "experiments", None)
    for name, key, helper in (
        ("walk_crossed8", "bounds", gd.xb.bounds),
        ("walk_crossed8b", "trajectory", gd.trajectory),
        ("walk_crossed8c", "pairs", hc.pairs),
        ("grover_slab", "lock", slab.lock),
        ("walker_magnetized_plasma", "evolve", plasma.evolve),
        ("stable_echo", "old", plasma),
        ("walk_radiate9c", "Load", load.Load),
    ):
        entry = runpy.run_path(str(SCRIPTS / f"{name}.py"))
        assert entry[key] is helper
        entry["freeze"]()


def test_source_pins_follow_the_relocated_observers(monkeypatch, tmp_path):
    echo = runpy.run_path(str(SCRIPTS / "stable_echo.py"))
    for module, error in ((slab, ValueError), (plasma, ArithmeticError)):
        changed = tmp_path / Path(module.__file__).name
        changed.write_bytes(Path(module.__file__).read_bytes() + b"\n")
        with monkeypatch.context() as patch:
            patch.setattr(module, "__file__", str(changed))
            with pytest.raises(error, match=changed.name):
                echo["freeze"]()


def test_magnetic_and_electric_driver_keeps_failed_gates(monkeypatch, capsys):
    """A zero-current path fails the drift requirement, even with exact phases."""
    def fixed(n, e, b, scale, stop):
        for t in range(stop + 1):
            phase = tuple(x * gd.F // gd.U for x in gd.xb.root(-32 - e * t))
            yield t, 0, 0, (0,) * 5, phase

    monkeypatch.setattr(gd, "trajectory", fixed)
    assert gd.main() == 0
    text = capsys.readouterr().out
    assert "drift=FAIL electric=FAIL conjunction=FAIL" in text
    assert "returns=[256, 512]" in text
    assert "phase=PASS return=PASS curve=FAIL" in text
    assert list(hc.measure(4, 64, 90, (10,)))[0][2][0] == gd.F


@pytest.mark.parametrize("job", [("P",), ("C", 0), ("S", 8, 4), ("O", 0)])
def test_echo_trial_first_step(monkeypatch, job):
    """Check the real registered launch and first update, with a one-tick readout."""
    grid, packet, _ = plasma.setup(job)
    monkeypatch.setattr(plasma, "setup", lambda job: (grid, packet, 1))
    monkeypatch.setattr(slab, "FIRST", 0)
    end, _, _, _, balances, digest, trace = plasma.evolve(job)
    assert end == 1 and len(bytes.fromhex(digest)) == 32
    if job[0] == "P":
        assert not balances.any() and not len(trace)
    elif job[0] == "C":
        assert trace.shape == (1, 31) and not trace.any()
    elif job[0] == "S":
        assert trace.shape == (3, 1, 2, 1120) and not trace[:2].any() and trace[2].any()
    else:
        electric, motion, magnetic, current = trace
        assert electric.shape == motion.shape == current.shape == (2, 128, 2)
        assert magnetic.shape == (2, 128) and current[0].any()


def test_annulus_report_checks_both_radii_and_larger_box(capsys):
    channel = load.Load(4)
    for radius in load.RADII:
        for t in range(load.COUNT):
            field = np.array([sin(tau * t / load.metrics.XB7[load.M][0])])
            channel.rows[radius].append((np.ones(4), field, np.zeros(1), 4, 4))
    totals, passed = channel.report()
    assert totals == [4 * load.COUNT] * 2 and passed
    row = channel.rows[load.RADII[1]][-1]
    channel.rows[load.RADII[1]][-1] = (*row[:3], 0, row[4])
    assert not channel.report()[1]
    assert "volume=FAIL" in capsys.readouterr().out
