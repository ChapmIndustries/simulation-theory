"""Independent launch, one-mode, finite-range and blind lag checks for XB-8b."""

from math import cos, exp, factorial, fsum, sin, sqrt, tau

import numpy as np
import pytest

from experiments import walk_crossed8b as gd
from simtheory.contracts.walk_crossed import Crossed

F = 1 << 100


def test_freeze(monkeypatch, tmp_path):
    assert (gd.F, gd.GUARD) == (F, 1 << 30)
    gd.freeze()
    damaged = tmp_path / "changed.md"
    damaged.write_bytes(gd.PLAN.read_bytes() + b" ")
    monkeypatch.setattr(gd, "PLAN", damaged)
    with pytest.raises(ValueError):
        gd.freeze()


def deposit(poly, exponent, re, im):
    for k, coeff in ((exponent, re), (exponent + 64, im)):
        half, i = divmod(k, 128)
        poly[i] += -coeff if half % 2 else coeff


def launch_oracle(n, b, percent):
    """Use binary64 on small inputs for the design, then scatter integer monomials."""
    state = np.zeros((4, n, n, 128), dtype=object)
    if b:
        beta, size = tau * b / 256, 10**6
        roots = []
        for u in (beta / 2, 3 * beta / 2):
            c = fsum((-u) ** j / factorial(2 * j) for j in range(11))
            roots.append((c, sqrt(1 - c * c)))
        slope = round(size * sqrt(beta / 2) * roots[0][1] / roots[1][1])
        lambdas = [(round(size * c), round(size * d)) for c, d in roots]
    else:
        size = 1 << 30
        lambdas = [(round(size / sqrt(8)), round(size * sqrt(7 / 8)))]
    for row, col in np.ndindex(n, n):
        x, y = col - n // 2, row - n // 2
        if b:
            rr = x * x + y * y
            if b * b * rr >= 128**2:
                continue
            a = int(2**20 * exp(-beta * rr / (4 * (percent / 100) ** 2)))
            phase, terms = b * x * y // 2, [(a * size, 0), (a * slope * x, -a * slope * y)]
        else:
            phase, terms = 32 * x + 64 * y, [(1, 0)]
        for (p, q), (r, s) in zip(terms, lambdas, strict=True):
            for d, (dx, dy) in enumerate(((1, 0), (0, 1), (-1, 0), (0, -1))):
                deposit(state[d, row, col], phase, size * p, size * q)
                dest = state[(d + 2) % 4, (row + dy) % n, (col + dx) % n]
                deposit(dest, phase + dy * b * x, s * q - r * p, -r * q - s * p)
    return state


@pytest.mark.parametrize(
    "n,b,percent",
    [(4, 64, 100), (8, 64, 100), (8, 32, 100), (16, 16, 80), (16, 16, 100), (16, 16, 125), (8, 0, 100)],
)
def test_packets_and_wrapping(n, b, percent):
    got = gd.packet(Crossed(n, b // 8 if b else 1, b, 0), percent)
    assert got.dtype == object and all(type(c) is int for c in got.flat)
    assert np.array_equal(got, launch_oracle(n, b, percent))


def test_padding_holds_scalar_seed_fixed():
    # The radius-two open disk plus one hop has support within [-2,2].
    a, b = (gd.packet(Crossed(n, 8, 64, 0)) for n in (8, 16))
    assert np.array_equal(np.pad(a, ((0, 0), (4, 4), (4, 4), (0, 0))), b)


@pytest.mark.parametrize("e", [-1, 0, 1])
def test_electric_fibre(e):
    """Evolve a single four-component Bloch mode without any grid or links."""
    walk = Crossed(8, e, 0, 0)
    a = gd.packet(walk)
    z = np.exp(1j * tau * np.arange(128) / 256)
    lam = (round(2**30 / sqrt(8)) + 1j * round(2**30 * sqrt(7 / 8))) / 2**30
    v = 1 - lam * np.exp(1j * tau * np.array([1, 2, -1, -2]) / 8)
    norm = np.vdot(v, v).real
    for t in range(6):
        k = tau * (32 + t * e) / 256
        u = v.sum() / 2 - v
        v = u[[2, 3, 0, 1]] * np.array([np.exp(1j * k), 1j, np.exp(-1j * k), -1j])
        a = walk.step(a, t)
        at_origin = a[:, 4, 4].astype(float) @ z / 2 ** (31 + t)
        np.testing.assert_allclose(at_origin, v, atol=1e-13, rtol=0)
        if t == 0:
            j = (abs(v[2]) ** 2 - abs(v[0]) ** 2) / norm
            assert j == pytest.approx(-1 / sqrt(7), abs=1e-9)


@pytest.mark.parametrize("b", [8, 16, 24, 32, 64])
def test_term_caps(b):
    a = b * tau / 256
    s = 1 - 8 * sin(a / 8) / sin(a)
    c, d = a * a / 4, a**1.5 / 5
    t = 8 * sin(a / 16) ** 2 * sqrt(a) / sin(a)
    v = sin(a / 2) ** 2 * sqrt(a) / sin(a)
    net = min(abs(s) + c + d + t + v, 1 / 3, a**1.5 / 2)
    assert tuple(x / F for x in gd.envelope(b)) == pytest.approx((s, c, d, t, v, net), abs=1e-14, rel=0)


def test_group_velocity_full_turn():
    for k in range(-256, 257):
        angle = k * tau / 256
        ref = -sin(angle) / sqrt(4 - cos(angle) ** 2)
        assert abs(gd.curve(k) / F - ref) < 2e-15


@pytest.mark.parametrize(
    "relative,ok",
    [
        ((64, 16, 8, 2), True),
        ((64, 16, 16, 2), False),  # plateau, despite a slope inside the interval
        ((64, 8, 12, 2), False),
        ((8, 4, 2, 1), False),  # inward guards exclude the exact endpoints
        ((64, 16, 4, 1), False),
        ((64, 16, 8, 0), False),
        ((32, 16, 8, 7), False),
        ((128, 16, 4, 1), False),
    ],
)
def test_power_law(relative, ok):
    errors = tuple(v * (F // 1024) for v in relative)
    success, p, _ = gd.rate(errors)
    assert success == ok
    if ok:
        assert float(p) == pytest.approx(1.6)


@pytest.mark.parametrize("h", [191, 253, 254, 256, 258, 259, 310])
def test_blind_lag(h):
    j = [round(F * 0.4 * sin(tau * t / h)) for t in range(512)]
    best, defect, ok = gd.period(j)
    assert best == h
    assert defect == max(abs(x - y) for x, y in zip(j[:256], j[256:], strict=True))
    assert ok == (254 <= h <= 258)


def test_tied_lags_and_late_defect():
    assert gd.period([F // 2] * 512) == (128, 0, False)
    # This sample is outside the best lag's fitting interval but inside the defect check.
    j = [(i % 256) * (F // 1024) for i in range(512)]
    j[-1] += F // 8
    assert gd.period(j) == (256, F // 8, True)


def complex_readout(n, b, scale, e, ticks):
    """Supplementary binary64 oracle. Track departures and reconstruct H via J-Re Km."""
    z = np.exp(1j * tau * np.arange(128) / 256)
    psi = launch_oracle(n, b, scale).astype(float) @ z
    psi /= np.linalg.norm(psi)
    angle, kick = b * tau / 256, e * tau / 256
    vertical = np.exp(1j * angle * (np.arange(n) - n // 2))
    data = []
    for t in range(ticks):
        out = psi.mean(axis=0) * 2 - psi
        weights = np.sum(np.abs(out) ** 2, axis=(1, 2))
        x, y = (weights[:2] - weights[2:]).tolist()
        east = np.exp(-1j * t * kick)
        overlaps = np.sum(out.conj() * np.roll(out, 1, axis=-1), axis=(1, 2)) * east
        psi[0] = np.roll(out[2], -1, axis=1) * east.conjugate()
        psi[1] = np.roll(out[3], -1, axis=0) * vertical.conj()
        psi[2] = np.roll(out[0], 1, axis=1) * east
        psi[3] = np.roll(out[1], 1, axis=0) * vertical
        if not b:
            data.append([x, y])
            continue
        cp = np.vdot(psi, np.roll(psi, 1, axis=2)) * np.exp(-1j * (t + 1) * kick)
        h = y - (overlaps[1] - overlaps[3]).real
        divisor = sin(angle)
        data.append(
            [
                x,
                y,
                -sin(kick) * cp.real / divisor,
                (overlaps.sum() - cp).imag / divisor,
                (1 - cos(kick)) * cp.imag / divisor,
                (cos(angle) - 1) * (overlaps[1] + overlaps[3]).imag / divisor,
                h,
            ]
        )
    return np.array(data)


def oracle_velocity(data, w):
    # Convolution on hop velocities, without integrated displacement or centre subtraction.
    weights = np.convolve(np.convolve(np.ones(w), np.ones(w)), np.ones(4 * w))
    return weights @ data[: len(weights)] / weights.sum()


def test_whole_magnetic_budget():
    direct = complex_readout(4, 64, 100, 8, 8)
    measured = [[x / F, y / F, *(v / F for v in terms)] for t, x, y, terms, _ in gd.trajectory(4, 8, 64, 100, 8) if t]
    np.testing.assert_allclose(direct, measured, rtol=0, atol=2e-14)


def audit_stdout(stream):
    """Independently check printed velocities, split, rates and electric current samples."""
    import re
    from math import log2

    values = {}
    windows = {64: 10, 32: 14, 24: 16, 16: 20, 8: 28}
    for b, boxes in ((64, (4, 8, 16, 32)), (32, (8, 16, 32)), (24, (32,)), (16, (16, 32)), (8, (32,))):
        for n in boxes:
            for s in [100, 80, 125] if b == n == 16 else [100]:
                data = complex_readout(n, b, s, b // 8, 168 if s == 100 else 120)
                lengths = {windows[b]}
                if s == 100:
                    lengths.add(28)
                    if n == b == 16:
                        lengths.update([16, 24])
                for w in sorted(lengths):
                    x, y, first, d, t, l, h = oracle_velocity(data, w)
                    sine = 1 - 8 * sin(tau * b / 2048) / sin(tau * b / 256)
                    loss = 1 + 8 * first - sine
                    delta = 8 * (y + 0.125)
                    values[n, b, s, w] = (
                        x,
                        y,
                        delta,
                        delta - 8 * d,
                        sine,
                        loss + 8 * h,
                        8 * d,
                        8 * t,
                        8 * l,
                        loss,
                        8 * h,
                    )

    def numbers(line):
        return [float(v) for v in re.findall(r"-?\d+\.\d+", line)]

    lines = stream.splitlines()
    seen = set()
    drives = set()
    for idx, line in enumerate(lines):
        if line.startswith("b="):
            b = int(line.split()[0][2:])
        elif line.startswith(" L="):
            n, s = map(int, re.findall(r"\d+", line)[:2])
        elif line.startswith("  w="):
            w = int(line.split()[0][2:])
            key = n, b, s, w
            assert key not in seen
            actual = numbers(line) + numbers(lines[idx + 1])
            np.testing.assert_allclose(actual, values[key], rtol=0, atol=5.01e-9)
            seen.add(key)
        elif line.startswith("electric "):
            e = int(line.split()[3].split("=")[1])
            assert e not in drives
            drives.add(e)
            j = complex_readout(8, 0, 100, e, 512)[:, 0]
            np.testing.assert_allclose(numbers(lines[idx + 1]), [*j[::32], min(j), max(j)], rtol=0, atol=5.01e-9)
            err = max(
                abs(x + sin(a) / sqrt(4 - cos(a) ** 2))
                for x, a in zip(j, tau * (32 + e * np.arange(512)) / 256, strict=True)
            )
            np.testing.assert_allclose(numbers(lines[idx + 2]), [j[32] - j[0], err], rtol=0, atol=5.01e-9)
            if e:
                lag = min(range(128, 321), key=lambda h: np.linalg.norm(j[:192] - j[h : h + 192]))
                assert f"current_period={lag} " in line
                assert abs(numbers(line)[0] - max(abs(j[:256] - j[256:]))) < 5.01e-9
    assert seen == set(values) and drives == {-1, 0, 1}
    rates = 0
    for series in ("diagonal", "L32"):
        for mode in ("matched", "w28"):
            for dim, name in enumerate(("raw", "minusD"), start=2):
                sample = [
                    values[256 // b if series == "diagonal" else 32, b, 100, windows[b] if mode == "matched" else 28]
                    for b in (64, 32, 16, 8)
                ]
                errors = [abs(row[dim]) for row in sample]
                p = -np.polyfit(np.arange(4), np.log2(errors), 1)[0]
                line = next(line for line in lines if line.startswith(f"rate {series} {mode} {name} "))
                pairs = [log2(x / y) for x, y in zip(errors, errors[1:])]
                np.testing.assert_allclose(numbers(line), [*errors, p, *pairs], rtol=0, atol=5.01e-7)
                rates += 1
    print(f"Independent complex readout PASS magnetic_windows={len(seen)} rates={rates} electric_traces={len(drives)}")


def test_optional_gmp_replay(tmp_path):
    """Opt-in so the normal project tests have no compiler or GMP dependency."""
    import os
    import subprocess

    from experiments import walk_crossed8b_replay as fast

    if os.environ.get("GD_TEST_GMP") != "1":
        pytest.skip("set GD_TEST_GMP=1 to check the optional GMP replay")
    exe = tmp_path / "gd"
    subprocess.run(
        [
            "c++",
            "-std=c++17",
            "-O2",
            "-Wall",
            "-Wextra",
            "-Werror",
            str(fast.SOURCE),
            "-o",
            str(exe),
            "-lgmpxx",
            "-lgmp",
        ],
        check=True,
    )
    for args in [(4, 8, 64, 100, 40), (8, 4, 32, 100, 18), (8, 1, 0, 100, 24), (8, -1, 0, 100, 24), (8, 0, 0, 100, 6)]:
        reference = list(gd.trajectory(*args))
        assert list(fast.replay(gd, exe, *args)) == reference


if __name__ == "__main__":
    import sys
    from pathlib import Path

    audit_stdout(Path(sys.argv[1]).read_text(encoding="utf-8"))
