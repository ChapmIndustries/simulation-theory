"""XB-15 independent fixed-pivot forecast. Never imported by the law."""

import json
import math
from hashlib import sha256
from pathlib import Path

import numpy as np

PLAN = Path(__file__).resolve().parents[2] / "runs/2026-12-28_free_recoil_REGISTRATION.md"
PIN = "f381731ce9b655239b7cbef1fd2d4a193029c20c33f0ad3cb04ec0fe89fcaead"


def verify() -> None:
    if sha256(PLAN.read_bytes()).hexdigest() != PIN:
        raise ValueError("registration mismatch")


def spectral(n: int) -> np.ndarray:
    """Ordinary momentum opposing the unloaded field, modes exp(i k·x)."""
    if n < 256:
        raise ValueError("periodic return")
    z = np.exp(2j * np.pi * np.arange(n) / n)
    dx, dy = z[None, :] - 1, z[:, None] - 1
    rx, ry = dx + 2, dy + 2
    ex = np.zeros((n, n), dtype=complex)
    ey, b = ex.copy(), ex.copy()
    out = np.empty((216, 2))
    w = 2 * math.atan(1 / 11)
    amp = math.sin(w / 2) / 2
    for t in range(1, 217):
        mid = (t - 0.5) * w
        b -= (dx * ey - dy * ex) / 4
        ex -= dy.conj() * b + amp * math.sin(mid)
        ey += dx.conj() * b + amp * math.cos(mid)
        out[t - 1] = (-2 * (b.conj() * rx * ey).real.mean(),
                      2 * (b.conj() * ry * ex).real.mean())
    return out


def forecast() -> dict:
    verify()
    u = spectral(512)
    error = float(np.max(np.abs(u - spectral(256))))
    level = float(np.mean(np.sum(u * u, axis=1)))
    if not (level > 0 and error < 1e-12):
        raise ArithmeticError("check forecast resolution")
    return {"pin": PIN, "L": level, "P2": u[1].tolist(), "P216": u[-1].tolist(),
            "max_grid_delta": error,
            "rows": {str(q): {"rms": math.sqrt(level) / (16*q*q),
                              "mean_T": level / (32*q*q)} for q in (4, 8)}}


if __name__ == "__main__":
    print(json.dumps(forecast(), sort_keys=True))
