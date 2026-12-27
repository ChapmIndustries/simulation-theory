"""Independent angular checks, spectral conventions and transcript verification."""

from __future__ import annotations

import re
import sys
from hashlib import sha256
from pathlib import Path

import numpy as np
import pytest

from experiments import walk_crossed8c as hc
from experiments import walk_crossed8c_diagnosis as diag
from simtheory.contracts.walk_crossed import Crossed

# Documented before the experiment. This is never imported by the predictor.
PREDICTIONS = {
    (4, 64, 90, 10): (0.7701282977, 1.1924740452, 0.0106391006),
    (8, 64, 90, 10): (1.1763087288, 1.6328095435, 0.0001765318),
    (8, 32, 90, 14): (0.4462481283, 0.4456391133, -0.0086932923),
    (8, 32, 90, 28): (0.6978768259, 0.7397540751, -0.0067312288),
    (16, 48, 100, 12): (0.8887742015, 1.0778080949, -0.0274292523),
    (16, 16, 90, 16): (-0.0099439303, 0.0059694225, -0.0175918069),
    (16, 16, 90, 20): (0.0295435684, 0.0163149119, 0.0136641638),
    (16, 16, 90, 24): (0.0102960333, 0.0101027305, -0.0010437223),
    (32, 8, 90, 28): (0.0192796283, 0.0041307822, 0.0127808986),
}


def test_freeze(tmp_path, monkeypatch):
    hc.freeze()
    broken = tmp_path / "plan"
    broken.write_bytes(hc.PLAN.read_bytes() + b" ")
    monkeypatch.setattr(hc, "PLAN", broken)
    with pytest.raises(ValueError, match="registration"):
        hc.freeze()


def test_cases():
    assert list(PREDICTIONS) == [(n, b, s, w) for n, b, s, ws in hc.CASES for w in ws]
    assert sum(6 * max(ws) for _, _, _, ws in hc.CASES) == 672
    for n, b, s, _ in hc.CASES:
        assert n not in hc.gd.BOXES.get(b, ()) or s not in (80, 100, 125)


def test_principal_endpoint():
    p = np.array([-129, -128, 127, 128, 129, 384])
    np.testing.assert_array_equal(diag.principal(p), [127, -128, 127, -128, -127, -128])


@pytest.mark.parametrize("n,b,s,ws", hc.CASES)
def test_launch_two_frames(n, b, s, ws):
    a = diag.launch(n, b, s)
    physical = np.fft.fftshift(np.fft.ifft(a, axis=-1, norm="ortho"), axes=-1)
    y, x = np.indices((n, n)) - n // 2
    frame = np.exp(-1j * hc.TAU * b * x * y / 256)
    expected = np.fft.fft(physical * frame, axis=-1, norm="ortho")
    np.testing.assert_allclose(hc.launch(n, b, s), expected, rtol=0, atol=1e-13)


@pytest.mark.parametrize("n,b,s", [(4, 64, 90), (8, 32, 90), (16, 48, 100)])
def test_two_blocks_against_contract(n, b, s):
    wa, wb = (Crossed(n, b // 8, b, g) for g in range(2))
    state = wa.frame()(hc.gd.packet(wa, s))
    z = np.exp(1j * hc.TAU * np.arange(128) / 256)
    transformed = hc.launch(n, b, s)
    blocks = [hc.operators(n, b, hc.TAU * k / n)[0] for k in range(n)]
    for t in range(17):
        if t % 8 == 0:
            physical = state.astype(float) @ z
            physical = np.roll(physical, t // 8, 1)
            actual = np.fft.fft(physical / np.linalg.norm(physical), axis=-1, norm="ortho")
            np.testing.assert_allclose(transformed, actual, rtol=0, atol=1e-12)
            for k, block in enumerate(blocks):
                transformed[:, :, k] = (block @ transformed[:, :, k].ravel()).reshape(4, n)
        if t < 16:
            state = wb.step(state, t)


@pytest.mark.parametrize("w", [10, 12, 14, 16, 20, 24, 28])
def test_box_phase_and_support(w):
    freqs = np.array([0.0, 1e-13, -0.217, 0.318, hc.TAU / w, np.pi])
    hops = np.exp(1j * np.arange(6 * w)[:, None] * freqs)
    path = np.vstack((np.zeros(len(freqs)), hops.cumsum(axis=0)))
    indices = np.add.outer(np.arange(w), np.arange(w))
    direct = (path[indices + 4 * w] - path[indices]).mean(axis=(0, 1)) / (4 * w)
    np.testing.assert_allclose(hc.box(w, freqs) ** 2 * hc.box(4 * w, freqs), direct, rtol=0, atol=2e-14)


@pytest.mark.parametrize("omega", [-0.56, -0.25, 0.0, 0.13, 0.54, 0.79, 1.7, 3.0])
def test_single_line_including_aliases(omega):
    # A synthetic pair with one nonzero sideband. Expect exactly zero outside.
    gap = np.array([[np.angle(np.exp(8j * omega))]])
    mat = np.exp(1j * omega * np.arange(8))[:, None, None, None] * np.ones((8, 3, 1, 1))
    windows = (10, 28)
    for w, value in zip(windows, hc.central(gap, mat, windows), strict=True):
        want = 0j
        if abs(omega) < hc.TAU / w:
            want = np.prod([np.exp(1j * omega * np.arange(m)).mean() for m in (w, w, 4 * w)])
        np.testing.assert_allclose(value, want, atol=2e-14, rtol=0)


@pytest.mark.parametrize("n,b,s,ws", hc.CASES)
def test_prediction_receipt(n, b, s, ws):
    target = [PREDICTIONS[n, b, s, w] for w in ws]
    np.testing.assert_allclose(hc.predict(n, b, s, ws), target, rtol=0, atol=hc.TOL)


def test_derived_multipliers():
    obs = next(hc.measure(4, 64, 90, (10,)))
    direct = diag.filtered(diag.history(4, 64, 90, 60), 10)
    for key, v in zip(("Vx", "Vy", *hc.NAMES), obs[1] + obs[2], strict=True):
        assert abs(direct[key] - v / hc.gd.F) < 1e-12


def test_guard_and_sign():
    assert hc.misses((0.005 - hc.TOL / 2, -0.0051, -0.00499)) == ["delta", "A"]
    assert hc.misses((0, np.nan, np.inf)) == ["A", "D"]
    rows = {k: round(v[0] * hc.gd.F) for k, v in PREDICTIONS.items()}
    assert all(hc.contrasts(rows).values())
    f, g = hc.gd.F, hc.gd.GUARD
    rows[4, 64, 90, 10] = f - g
    rows[8, 64, 90, 10] = f + g
    rows[16, 16, 90, 16] = rows[16, 16, 90, 20] - 3 * f // 200 - 2 * g
    assert {k for k, ok in hc.contrasts(rows).items() if not ok} == {"L4_interval", "L8_reversal", "window"}


def test_scientific_failure_not_hidden(monkeypatch, capsys):
    predicted = {k: np.array(v) for k, v in PREDICTIONS.items()}

    def fake(n, b, s, windows):
        for w in windows:
            key = (n, b, s, w)
            value = predicted[key].copy()
            if b == 48:
                value[2] += 0.006
            yield key, (0, 0), tuple(round(x * hc.gd.F) for x in value)

    monkeypatch.setattr(hc, "measure", fake)
    assert not hc.score(predicted)
    output = capsys.readouterr().out
    assert "FAIL:D" in output and "26/27 scientific=FAIL" in output


def verify(filename):
    """Read a complete stdout. Independently check the nine signed measurements."""
    hc.freeze()
    raw = Path(filename).read_bytes()
    prefix = raw.split(b"spectral checks PASS\n", 1)[0] + b"spectral checks PASS\n"
    receipt = "c3d335d7b3837be02801bce74c496ef6840f6f9b8f474ecd113839067e98f8fd"
    assert sha256(prefix).hexdigest() == receipt
    rows = [line for line in raw.decode("ascii").splitlines() if " V=" in line]
    assert len(rows) == 9
    peak = 0.0
    n_checked = 0
    for n, b, s, windows in hc.CASES:
        history = diag.history(n, b, s, 6 * max(windows))
        for w in windows:
            key = (n, b, s, w)
            line = rows[n_checked]
            assert line.startswith(hc.label(key) + " V=")
            data = diag.filtered(history, w)
            values = [data[k] for k in ("Vx", "Vy", *hc.NAMES)]
            printed = [float(z) for z in re.findall(r"[+-]?\d+\.\d+", line)]
            assert len(printed) == 8
            peak = max(peak, np.max(np.abs(np.array(values) - printed[:5])))
            errors = np.array(values[2:]) - PREDICTIONS[key]
            np.testing.assert_allclose(errors, printed[5:], atol=1.1e-10, rtol=0)
            assert line.endswith("PASS" if not hc.misses(errors) else "FAIL:" + ",".join(hc.misses(errors)))
            n_checked += 1
    assert peak < 5.1e-9
    print(f"forecast prefix PASS, Fourier A cross-check windows={n_checked} values=45 max_abs={peak:.4e}, residuals=27")


if __name__ == "__main__":
    verify(sys.argv[1])
