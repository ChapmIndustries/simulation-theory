"""Supplemental XB-9c calculation. Complex walk, scalar wave, boundary mask.

Set PYTHONPATH=src:. and run from the repository root. This check cannot
supply or change any of the registered runner's measurements or decisions.
"""

from hashlib import sha256
from pathlib import Path

import numpy as np

from experiments.walk_landau7 import angles, packet

PIN = "35232089fc8cce5123ffa1343c3bf81529e55c809ae85fd9cee9d4c4b31081ff"


def shifted(a, dx, dy):
    return np.roll(a, (dy, dx), axis=(-2, -1))


def adjoint(f):
    return np.stack((f - shifted(f, 0, 1), shifted(f, 1, 0) - f), axis=-3)


def run():
    plan = Path(__file__).resolve().parents[1] / "runs/2026-12-27_walk_radiate9c_REGISTRATION.md"
    if sha256(plan.read_bytes()).hexdigest() != PIN:
        raise ValueError("registration drift")
    n = 384
    q = np.array([2, 3, 4])
    y, x = np.indices((n, n)) - n // 2
    phase = np.exp(2j * np.pi * (x % 16) / 16)
    p = packet(16, angles(1, 16))
    a = p[..., 0].astype(float) + 1j * p[..., 4].astype(float)
    psi = np.zeros((4, n, n), complex)
    psi[:, 184:200, 184:200] = a / np.sqrt(np.sum(abs(a) ** 2))
    # Boundary as the transpose of curl applied to an indicator.
    boundaries, masks = [], []
    for r in (22, 30):
        mask = ((-r <= x) & (x < r) & (-r <= y) & (y < r)).astype(float)
        boundary = adjoint(mask)
        if np.count_nonzero(boundary) != 8 * r:
            raise ValueError("edge count")
        boundaries.append(boundary)
        masks.append(mask)
    lam = 2 - 2 * np.cos(2 * np.pi * np.fft.fftfreq(n))
    symbol = lam[:, None] + lam[None, : n // 2 + 1]
    symbol[0, 0] = np.inf
    # Post-verdict diagnostic at q=4 only. Edge weights count half the
    # adjacent annulus faces, independent of the runner's face sums.
    ann = masks[1] - masks[0]
    weight = np.stack((ann + shifted(ann, 0, 1), ann + shifted(ann, 1, 0))) / 2
    amounts = np.zeros(5)
    endpoints = []

    def transverse_from_curl(rot):
        return adjoint(np.fft.irfft2(np.fft.rfft2(rot) / symbol, s=(n, n), axes=(-2, -1)))

    integral = np.zeros((3, 2))
    prev = b = np.zeros((3, n, n))
    norm_error = 0.0
    for t in range(1, 181):
        east, north, west, south = 0.5 * psi.sum(axis=0) - psi
        jx = abs(east) ** 2 - shifted(abs(west) ** 2, -1, 0)
        jy = abs(north) ** 2 - shifted(abs(south) ** 2, 0, -1)
        psi = np.stack(
            (
                shifted(west, -1, 0),
                phase.conj() * shifted(south, 0, -1),
                shifted(east, 1, 0),
                phase * shifted(north, 0, 1),
            )
        )
        norm_error = max(norm_error, abs(np.sum(abs(psi) ** 2) - 1))
        # b_0=b_1=0. Eliminate E entirely from the forced Maxwell pair.
        rot = shifted(jy, -1, 0) - jy - shifted(jx, 0, -1) + jx
        neighbours = shifted(b, 1, 0) + shifted(b, -1, 0) + shifted(b, 0, 1) + shifted(b, 0, -1)
        nxt = b - prev + (neighbours + q[:, None, None] * rot) / 4
        if t in (101, 180):
            edge = transverse_from_curl(4 * (b[-1] - nxt[-1]))
            endpoints.append(np.sum(weight * edge**2) / 2 + 2 * np.sum(ann * b[-1] * nxt[-1]))
        if t >= 102:
            # C M = -2(b_{t+1}-b_{t-1}).  M_T = C* (C C*)^+ C M.
            potential = np.fft.irfft2(np.fft.rfft2(2 * (prev - nxt)) / symbol, s=(n, n), axes=(-2, -1))
            shared = np.stack((b + shifted(b, 0, 1), b + shifted(b, 1, 0)), axis=1) / 2
            mid = adjoint(potential)
            product = mid * shared
            # Resolve the projected source term in the local work identity.
            j = 4 * np.stack((jx, jy))
            jt = transverse_from_curl(4 * rot)
            j0 = j.mean(axis=(1, 2), keepdims=True)
            jl = j - jt - j0
            wm = weight * mid[-1]
            amounts += [np.sum(wm * j), np.sum(abs(wm * j)), -np.sum(wm * jl), -np.sum(wm * j0), np.sum(wm * jt)]
            for i, boundary in enumerate(boundaries):
                integral[:, i] += np.sum(product * boundary, axis=(1, 2, 3))
        prev, b = b, nxt
    if not np.isfinite(integral).all() or norm_error > 1e-10:
        raise ValueError("crosscheck numeric error")
    print(f"Supplementary scalar-wave check L={n} ticks=180 window=102..180 max_norm_error={norm_error:.3e}")
    for charge, (a22, a30) in zip(q, integral, strict=True):
        print(f"q={charge} I22={a22:.12f} I30={a30:.12f}")

    direct, absolute, remove_l, remove_h, work = amounts
    delta = endpoints[1] - endpoints[0]
    residual = integral[-1, 0] - integral[-1, 1] - delta - work
    if not np.isfinite([*amounts, delta, residual]).all() or abs(residual) > 1e-10:
        raise ValueError("crosscheck balance")
    print("Post-verdict annulus analysis q=4")
    print(f"MT.J={direct:+.12e} sum_abs={absolute:.12e} -MT.JL={remove_l:+.12e} -MT.J0={remove_h:+.12e}")
    print(
        f"H101={endpoints[0]:.12f} H180={endpoints[1]:.12f} D={delta:+.12f} W_A={work:+.12f} residual={residual:+.3e}"
    )


if __name__ == "__main__":
    run()
