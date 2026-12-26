"""XB-2. Controls, arithmetic boundaries, orientation, replay and the original miss."""

from __future__ import annotations

import hashlib
import os
import subprocess
import sys
from dataclasses import replace
from pathlib import Path

import pytest

from experiments import walk_plasma2 as yb
from simtheory.contracts.backreaction import BackreactingBlock
from simtheory.contracts.closed_system import ClosedBlock
from simtheory.contracts.lattice_em import RULESET_PLASMA, EMState
from simtheory.contracts.quantum_walk_gauge import EMPTY, Layer

STDOUT = "252df25728671ca956657e1bf60282731b337c723c595c8ca93e2ec18ef2e7b0"
ROOT = Path(__file__).resolve().parents[1]


def test_two_frozen_files(tmp_path):
    yb.freeze(yb.REGISTRATION, yb.SUPPLEMENT)
    f = tmp_path / "changed.md"
    f.write_bytes(yb.REGISTRATION.read_bytes() + b" ")
    with pytest.raises(yb.InvalidRun, match="registration"):
        yb.freeze(f)
    f.write_bytes(yb.SUPPLEMENT.read_bytes()[:-1])
    with pytest.raises(yb.InvalidRun, match="supplement"):
        yb.freeze(yb.REGISTRATION, f)


def test_exhaustive_counts():
    # Weight-one pair = two choices of channel, four units. Only k=2 is low.
    assert len(set(yb.ROUTES)) == 24
    assert yb.local_check() == (15360, 2 * 4 * 16 * 24, 0, 2304)
    assert yb.full_check() == (110592, 4 * 4 * 32 * 24, 0, 7680, 7680)


def test_match_witness():
    # At tick two both arms are +i. Removing either half of the loop leaves 1,i.
    histories = []
    for mode in ("full", "source-off", "phase-off"):
        roots = bytearray()
        h = yb.measure(yb.boundary(1, 1, 1, mode), roots)
        assert len(roots) == 128
        histories.append(h)
    h, off, blind = histories
    assert [yb.detector(t) for t in histories] == [(4, 0), (2, 2), (2, 2)]
    assert h[1].em.ex[0] == blind[1].em.ex[0] == [0, -4, 0, 0]
    assert off[1].em.ex[0] == [0] * 4
    assert yb.walks(h[2])[0].cells[(2, 0)] == ((0, 1), (0, 1), (0, 0), (0, 0))
    assert h[2].units * yb.walks(h[2])[0].site_weight((2, 0)) == 4


@pytest.mark.parametrize("b", range(4))
@pytest.mark.parametrize("d", range(4))
def test_residue_table(b, d):
    # Tabulate the detector against a wave from the opposite incident direction.
    for q in (-1, 0, 1, 2):
        h = yb.measure(yb.boundary(b, d, q, "full"), bytearray())
        expected = ((4, 0), (2, 2), (0, 4), (2, 2))[(b - q * d) % 4]
        assert yb.detector(h) == expected
        assert h[1].em.ex[0][1] == (0, -4, -8, 4)[d]


def test_control_switches():
    for fn, k in ((lambda mode: yb.boundary(3, 2, 1, mode), 2), (lambda mode: yb.stripes(1, mode, 8), 8)):
        assert [(fn(m).k, fn(m).q) for m in yb.MODES] == [(k, 1), (0, 1), (k, 0)]
    with pytest.raises(yb.InvalidRun):
        yb.stripes(1, "phase_off")
    with pytest.raises(yb.InvalidRun):
        yb.boundary(4, 1, 1, "full")


def test_closed_edge_and_controls():
    # The minus walker crosses the periodic seam. Its signed current there is +8. At x=0 both currents add.
    full = yb.measure(yb.stripes(1, "closed", 8), bytearray())
    pos = yb.measure(yb.stripes(1, "source-off", 8), bytearray())
    neg = yb.measure(yb.stripes(1, "negative-probe", 8), bytearray())
    assert full[1].em.ex[0] == [-16, -8, 0, 0, 0, 0, 0, -8]
    assert pos[1].em.ex[0] == neg[1].em.ex[0] == [0] * 8
    assert yb.detector(full) == (0, 4) and yb.detector(pos) == (4, 0)
    for i in range(4):
        w = yb.walks(full[i])[1]
        assert w.charge == -1 and w.mixes == 0
        assert [w.site_weight((x, 0)) for x in range(8)] == [int((x + i) % 8 in (0, 1)) for x in range(8)]
        assert all(w.site_weight((x, 0)) == yb.walks(neg[i])[0].site_weight((x, 0)) for x in range(8))
    with pytest.raises(ValueError, match="positive int64"):
        replace(yb.stripes(1, "closed", 8), k=0).start()


@pytest.mark.parametrize("mode", ["full", "closed"])
def test_scaling_and_false_alias(mode):
    h1, h2, h3 = [yb.measure(yb.stripes(s, mode, 8), bytearray()) for s in (1, 2, 3)]
    yb.verify_alias(h1, h3)
    assert [yb.detector(h) for h in (h1, h2, h3)] == [(0, 4), (16, 0), (0, 36)]
    with pytest.raises(yb.InvalidRun, match="alias channels"):
        yb.verify_alias(h1, h2)
    with pytest.raises(yb.InvalidRun, match="length"):
        yb.verify_alias(h1[:-1], h3[:-1])
    with pytest.raises(yb.InvalidRun, match="three hops"):
        yb.detector(h2[:-1])


def test_fractional_scale():
    # Common factors in all amplitudes never buy an additional mix.
    em = EMState.vacuum(3, 3, RULESET_PLASMA)
    cells = {(0, 0): ((2, 0), *EMPTY[1:])}
    a = BackreactingBlock.start(em, cells, units=1)
    before = a.state_root()
    with pytest.raises(ValueError, match="fractional charge"):
        a.step(Layer(True))
    assert a.state_root() == before
    b = ClosedBlock.start(em, cells, cells, units=1)
    with pytest.raises(ValueError, match="fractional charge"):
        b.step(Layer(), Layer(True))


def test_no_subquantum_electric_step():
    em = EMState.vacuum(3, 3, RULESET_PLASMA)
    em.ex = [[2] * 3 for _ in range(3)]
    a = BackreactingBlock.start(em, {(1, 0): ((1, 0), *EMPTY[1:])}, units=2)
    before = a.state_root()
    with pytest.raises(ValueError, match="divisible"):
        a.step(Layer())
    assert a.state_root() == before


def test_signed_endpoint_is_not_an_injection():
    em = EMState.vacuum(3, 3, RULESET_PLASMA)
    with pytest.raises(OverflowError, match="int64"):
        BackreactingBlock.start(em, {(0, 0): ((1, 0), *EMPTY[1:])}, units=-(1 << 63))


def test_audit_catches_uniform_defect():
    # A uniform field defect can preserve pointwise Gauss. Verify Ampere separately.
    trial = yb.boundary(2, 1, 1, "full")
    a = trial.start()
    assert isinstance(a, BackreactingBlock)
    b = a.step(Layer())
    em = b.em
    em.ex = [[x + 4 for x in row] for row in em.ex]
    defect = BackreactingBlock(em, b.walk, b.units, b.background)
    assert not any(map(any, defect.gauss_residuals()))
    with pytest.raises(yb.InvalidRun, match="x Ampere"):
        yb.audit(trial, 1, defect, a)


def test_replay_checks_roots(monkeypatch):
    real = BackreactingBlock.state_root
    calls = 0

    def corrupt(self):
        nonlocal calls
        calls += 1
        return bytes(32) if calls == 6 else real(self)

    monkeypatch.setattr(BackreactingBlock, "state_root", corrupt)
    with pytest.raises(yb.InvalidRun, match="replay t=2"):
        yb.measure(yb.boundary(0, 1, 1, "full"), bytearray())


def test_stdout_preserves_miss():
    result = subprocess.run(
        [sys.executable, "-O", "experiments/walk_plasma2.py"],
        cwd=ROOT,
        env={**os.environ, "PYTHONPATH": str(ROOT / "src"), "PYTHONHASHSEED": "69"},
        capture_output=True,
        check=True,
        timeout=180,
    )
    assert b"original_numerical_gate=FAIL supplement=PASS" in result.stdout
    assert b"sqrt_n=UNTESTED" in result.stdout
    assert hashlib.sha256(result.stdout).hexdigest() == STDOUT


def test_vertical_negative_current():
    # Both injected species stream in the same prescribed vacuum in the disconnected twin.
    em = EMState.vacuum(3, 3, RULESET_PLASMA)
    plus = {(x, y): ((0, 0), (1, 0), (0, 0), (0, 0)) for y in range(3) for x in range(3)}
    minus = {p: ((0, 0), (0, 0), (0, 0), (1, 0)) for p in plus}
    a = ClosedBlock.start(em, plus, minus, units=4)
    b = a.step(Layer(), Layer())
    assert b.em.ey == [[-8] * 3 for _ in range(3)]
    for cells, q in ((plus, 1), (minus, -1)):
        free = BackreactingBlock.start(em, cells, charge=q, units=0).step(Layer())
        assert free.em.ey == [[0] * 3 for _ in range(3)]
