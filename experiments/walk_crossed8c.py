"""XB-8c. Central Floquet lines versus finite-window integer currents."""

from __future__ import annotations

import argparse
from hashlib import sha256
from pathlib import Path

import numpy as np

from simtheory.contracts.walk_crossed import Q
from simtheory.contracts.walk_waves import require

if __package__:
    from experiments import walk_crossed8b as gd
else:
    import walk_crossed8b as gd  # type: ignore[no-redef]

ROOT = Path(__file__).resolve().parents[1]
PLAN = ROOT / "runs/2026-12-27_walk_crossed8c_REGISTRATION.md"
PIN = "068806c9f82875c4de6887860afe4a9f23cb3746fdfeda73a257393d26b188b5"
RULE_PIN = "5a215de67c02f72b3d664a9ab1b2aa7d80323b2435ef29e520df6b5b35fcc827"
CASES = (
    (4, 64, 90, (10,)),
    (8, 64, 90, (10,)),
    (8, 32, 90, (14, 28)),
    (16, 48, 100, (12,)),
    (16, 16, 90, (16, 20, 24)),
    (32, 8, 90, (28,)),
)
TAU = 2 * np.pi
TOL = 1e-8
NAMES = ("delta", "A", "D")
DY = np.array([0, 1, 0, -1])[:, None]


def freeze():
    require(sha256(PLAN.read_bytes()).hexdigest() == PIN, "XB-8c registration")
    rule = ROOT / "src/simtheory/contracts/walk_crossed.py"
    require(sha256(rule.read_bytes()).hexdigest() == RULE_PIN, "Crossed source")
    gd.freeze()


def label(key):
    n, b, scale, w = key
    return f"L={n} b={b} e={b // 8} s%={scale} w={w}"


def launch(n, b, scale):
    """Direct B-frame formula, x transformed. No call to the propagator."""
    y, x = np.indices((n, n)) - n // 2
    beta = TAU * b / Q
    _, m, levels = gd.design(b, scale)
    amp = np.array([[gd.amplitude(b, scale, int(t)) for t in row] for row in x * x + y * y])
    f = amp * np.exp(-0.5j * beta * x * y)
    a = np.zeros((4, n, n), complex)
    for h, (cr, ci) in zip((gd.M * f, m * (x - 1j * y) * f), levels, strict=True):
        shifted = np.stack((
            np.roll(h, -1, axis=1) * np.exp(1j * beta * y),
            np.roll(h, -1, axis=0),
            np.roll(h, 1, axis=1) * np.exp(-1j * beta * y),
            np.roll(h, 1, axis=0),
        ))
        a += gd.M * h - complex(cr, ci) * shifted
    a = np.fft.fft(a, axis=-1, norm="ortho")
    return a / np.linalg.norm(a)


def coin(a):
    return 0.5 * a.sum(axis=0) - a


def stream(out, p):
    east, north, west, south = out
    z = np.exp(1j * p)[:, None]
    return np.stack((west * z, np.roll(south, -1, 0), east * z.conj(), np.roll(north, 1, 0)))


def symbols(p, beta):
    """Three departure multipliers in the order delta, A, D."""
    eps = beta / 8
    r = 8 * np.sin(eps) / np.sin(beta)
    after = p + eps + beta * DY
    return np.stack((
        np.broadcast_to(1 + 8 * DY, after.shape),
        r * (1 - np.cos(after)) + 8 * DY * (1 - np.cos(p)),
        8 * (np.sin(after) - np.sin(p)) / np.sin(beta),
    )).reshape(3, -1)


def operators(n, b, k):
    """Return the moving-frame monodromy and eight within-period probes."""
    eye = np.eye(4 * n, dtype=complex)
    state = eye.reshape(4, n, -1)
    beta = TAU * b / Q
    records = []
    for j in range(8):
        p = k + beta * (np.arange(n) - n // 2 + j / 8)
        out = coin(state)
        records.append((out.reshape(4 * n, -1), symbols(p, beta)))
        state = stream(out, p)
    block = np.roll(state, 1, axis=1).reshape(4 * n, -1)
    require(np.max(np.abs(block.conj().T @ block - eye)) < TOL, "unitarity")
    return block, records


def pairs(block, records, a):
    values, basis = np.linalg.eig(block)
    require(np.linalg.cond(basis) < 1e7, "eigenbasis")
    require(np.max(np.abs(block @ basis - basis * values)) < TOL, "eigenpairs")
    vectors = basis * np.linalg.solve(basis, a)
    require(np.max(np.abs(vectors.sum(axis=1) - a)) < TOL, "launch reconstruction")
    # (j, multiplier, bra, ket). No assumption of orthogonal degenerate vectors.
    matrices = []
    for probe, weight in records:
        v = probe @ vectors
        matrices.append(v.conj().T @ (weight[:, :, None] * v))
    gap = np.angle(values.conj()[:, None] * values[None, :])
    return gap, np.array(matrices)


def box(w, omega):
    """Normalized one-sided box with a removable singularity at zero."""
    u = omega / TAU
    return np.exp(0.5j * (w - 1) * omega) * np.sinc(w * u) / np.sinc(u)


def central(gap, matrices, windows):
    """Only the central interval of the repeated box; never sum all aliases."""
    require(min(windows) >= 10, "alias range")
    result = np.zeros((len(windows), 3), complex)
    # gap in [-pi,pi]. For w>=10 all other aliases have |omega|>=3 pi/8.
    for alias in (-1, 0, 1):
        omega = (gap + TAU * alias) / 8
        mask = np.abs(omega) < TAU / min(windows)
        freq = omega[mask]
        lines = sum(
            h[:, mask] * np.exp(-1j * j * freq) for j, h in enumerate(matrices)
        ) / 8
        for i, w in enumerate(windows):
            keep = np.abs(freq) < TAU / w
            om = freq[keep]
            result[i] += lines[:, keep] @ (box(w, om) ** 2 * box(4 * w, om))
    return result


def predict(n, b, scale, windows):
    initial = launch(n, b, scale)
    total = np.zeros((len(windows), 3), complex)
    for k in range(n):
        block, probes = operators(n, b, TAU * k / n)
        gap, matrices = pairs(block, probes, initial[:, :, k].ravel())
        total += central(gap, matrices, windows)
    require(np.all(np.isfinite(total)) and np.max(np.abs(total.imag)) < TOL, "prediction")
    return total.real


def forecasts():
    print(f"XB-8c registration_sha256={PIN} target=-0.12500000")
    print("Central lines only |omega|<2pi/w. Signed forecasts in target-speed units.")
    rows = {}
    for n, b, scale, windows in CASES:
        predictions = predict(n, b, scale, windows)
        for w, pred in zip(windows, predictions, strict=True):
            key = (n, b, scale, w)
            print(label(key), " ".join(f"{k}={v:+.10f}" for k, v in zip(NAMES, pred, strict=True)))
            rows[key] = pred
    require(len(rows) == 9, "forecast count")
    print("spectral checks PASS")
    return rows


def measure(n, b, scale, windows):
    """Crossed.step in both gauges. Keep GD readout, not GD acceptance tests."""
    path = [(0,) * 7]
    for t, vx, vy, terms, _ in gd.trajectory(n, b // 8, b, scale, 6 * max(windows)):
        if t:
            path.append(tuple(a + z for a, z in zip(path[-1], (vx, vy, *terms), strict=True)))
    require(len(path) == 6 * max(windows) + 1, "incomplete history")
    for w in windows:
        v = gd.xb.velocity(gd.xb.centres(path, w), w)
        delta, _, _, _, parts, _ = gd.split(b, v)
        yield (n, b, scale, w), v[:2], (delta, parts[1], parts[2])


def contrasts(rows):
    """Direct integer comparisons. Charge one guard for each observed delta."""
    d4 = rows[4, 64, 90, 10]
    d8 = rows[8, 64, 90, 10]
    d16 = rows[16, 16, 90, 20]
    d32 = rows[32, 8, 90, 28]
    f, g = gd.F, gd.GUARD
    return {
        "L4_interval": f // 2 + g < d4 < f - g,
        "L8_reversal": d8 > f + g,
        "b32_w14": rows[8, 32, 90, 14] > f // 4 + g,
        "b32_w28": rows[8, 32, 90, 28] > f // 4 + g,
        "fine16": 25 * (abs(d16) + g) < 2 * f,
        "fine32": 25 * (abs(d32) + g) < 2 * f,
        "window": 200 * (d16 - rows[16, 16, 90, 16] - 2 * g) > 3 * f,
    }


def misses(errors):
    return [k for k, v in zip(NAMES, errors, strict=True) if not abs(v) + TOL <= 0.005]


def score(predicted):
    deltas = {}
    passed = 0
    error_sum = baseline = 0.0
    peaks = np.zeros(3)
    for case in CASES:
        for key, velocity, observation in measure(*case):
            deltas[key] = observation[0]
            value = np.array([v / gd.F for v in observation])
            errors = value - predicted[key]
            failed = misses(errors)
            passed += 3 - len(failed)
            error_sum += abs(errors[0])
            baseline += abs(value[0])
            peaks = np.maximum(peaks, np.abs(errors))
            verdict = "FAIL:" + ",".join(failed) if failed else "PASS"
            print(label(key), f"V={gd.vec(velocity)} delta,A,D={gd.vec(observation)}",
                  "obs-pred=(" + ",".join(f"{e:+.10f}" for e in errors) + ")", verdict)
        print(f" hops/frame={6 * max(case[3])} links,frame,trace,norm,identity=PASS")
    require(deltas.keys() == predicted.keys() and len(deltas) == 9, "case coverage")
    checks = contrasts(deltas)
    checks["improvement"] = error_sum + 9 * (TOL + 2 * gd.GUARD / gd.F) < baseline
    print("max_abs(delta,A,D)=" + ",".join(f"{v:.10f}" for v in peaks),
          f"sum_abs_delta_error={error_sum:.10f} zero_model={baseline:.10f}")
    print(" ".join(f"{k}={gd.status(v)}" for k, v in checks.items()))
    ok = passed == 27 and all(checks.values())
    print(f"XB-8c predictions={passed}/27 scientific={gd.status(ok)}")
    return ok


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--forecast-only", action="store_true")
    args = parser.parse_args()
    freeze()
    predicted = forecasts()
    if not args.forecast_only:
        score(predicted)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
