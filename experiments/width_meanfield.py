#!/usr/bin/env python3
"""Mean-field (factorised) solution of the driven FHP-I channel of the width laboratory.

Written by Grok (review of pull request 63, 2026-12-14); retyped and rerun by Claude, numbers identical.

The channel of viewer/make_width_lab.js and viewer/stledger.js with every cell's six channels treated as
independent probabilities (the Boltzmann closure): the collision table with both tie bits averaged,
bounce-back wall rows, the body force (direction 0, threshold 2^24, so probability 1/256), in the order
collide, stream, force. W fluid rows between two wall rows, uniform along the flow. Iterated until the
largest change per sweep is below 1e-13. u_max comes from the same free quadratic fit the laboratory
uses (make_channel_reference.js, freeFit.centre_quad) and Q = 8 rho u_max / (F W^2) with W = rows * sqrt(3)/2.

    python experiments/width_meanfield.py        # about two minutes; prints one line per width

It answers one question: how much of the laboratory's measured Q(W) does the closure that ignores all
correlations between particles already give? Results and reading: runs/2026-12-14_width_meanfield.md.
Standard library plus numpy only.
"""
import math

import numpy as np

OFFSETS = np.array([[1, 0], [0, 1], [-1, 1], [-1, 0], [0, -1], [1, -1]], dtype=int)
CHANNEL_MASK = 0x3F


def rot(ch, k):
    k = ((k % 6) + 6) % 6
    return ((ch << k) | (ch >> (6 - k))) & CHANNEL_MASK


TABLE = []
for s in range(64):
    o0 = s
    o1 = s
    for i in range(3):
        pair = (1 << i) | (1 << (i + 3))
        if s == pair:
            o1 = rot(pair, 1)
            o0 = rot(pair, -1)
    if s == 0b010101:
        o0 = o1 = 0b101010
    elif s == 0b101010:
        o0 = o1 = 0b010101
    TABLE.append((o0, o1))


def collide_meanfield(f):
    out = np.zeros(6)
    for s in range(64):
        p = 1.0
        for i in range(6):
            bit = (s >> i) & 1
            p *= f[i] if bit else (1.0 - f[i])
        o0, o1 = TABLE[s]
        for o in (o0, o1):
            for i in range(6):
                if (o >> i) & 1:
                    out[i] += p * 0.5
    return out


def bounce_collide(f):
    out = np.zeros(6)
    for i in range(6):
        out[i] = f[(i + 3) % 6]
    return out


P_FORCE = float(1 << 24) / float(1 << 32)
K = 0
SRC = (K + 3) % 6


def apply_force(f):
    g = f.copy()
    delta = P_FORCE * g[SRC] * (1.0 - g[K])
    g[K] += delta
    g[SRC] -= delta
    return g


def collide_and_stream(f):
    H = f.shape[0]
    post = np.zeros_like(f)
    for r in range(H):
        if r == 0 or r == H - 1:
            post[r] = bounce_collide(f[r])
        else:
            post[r] = collide_meanfield(f[r])
    streamed = np.zeros_like(f)
    for r in range(H):
        for i in range(6):
            rr = (r - OFFSETS[i][1]) % H
            streamed[r, i] = post[rr, i]
    return streamed


def one_sweep(f):
    H = f.shape[0]
    streamed = collide_and_stream(f)
    new_f = streamed.copy()
    for r in range(1, H - 1):
        new_f[r] = apply_force(streamed[r])
    return new_f


def px2_of(f_row):
    p1 = sum(f_row[i] * OFFSETS[i, 0] for i in range(6))
    p2 = sum(f_row[i] * OFFSETS[i, 1] for i in range(6))
    return 2 * p1 + p2


def free_quad_umax(u):
    n = len(u)
    m = np.zeros((3, 3))
    v = np.zeros(3)
    for i in range(n):
        x = np.array([1.0, float(i), float(i * i)])
        v += x * u[i]
        m += np.outer(x, x)
    for a in range(3):
        d = m[a, a]
        if abs(d) < 1e-30:
            return float("nan")
        m[a] /= d
        v[a] /= d
        for r in range(3):
            if r != a:
                fac = m[r, a]
                m[r] -= fac * m[a]
                v[r] -= fac * v[a]
    c0, c1, c2 = v
    if abs(c2) < 1e-30:
        return float("nan")
    return c0 - c1 * c1 / (4 * c2)


def run_for_W(W, max_iter=100000, tol=1e-13):
    H = W + 2
    f = np.zeros((H, 6))
    f[1:H - 1] = 0.25
    residual = 1.0
    iters = 0
    while residual >= tol and iters < max_iter:
        new_f = one_sweep(f)
        residual = float(np.max(np.abs(new_f - f)))
        f = new_f
        iters += 1
    streamed = collide_and_stream(f)
    u = []
    masses = []
    rates = []
    for r in range(1, H - 1):
        m = float(np.sum(f[r]))
        masses.append(m)
        u.append(px2_of(f[r]) / (2.0 * m) if m > 0 else 0.0)
        g = streamed[r]
        rates.append(g[SRC] * (1.0 - g[K]))
    F = 2.0 * P_FORCE * float(np.mean(rates))
    rho = float(np.mean(masses))
    u_max = free_quad_umax(np.array(u))
    W_phys = W * math.sqrt(3) / 2.0
    Q = 8 * rho * u_max / (F * W_phys * W_phys) if F > 0 else float("nan")
    return iters, residual, u_max, Q, rho, F


def main():
    print("W iters residual u_max Q rho F")
    for W in [8, 10, 12, 14, 16, 18, 20, 24]:
        iters, res, umax, Q, rho, F = run_for_W(W)
        print(f"{W} {iters} {res:.6e} {umax:.8f} {Q:.8f} {rho:.8f} {F:.8e}", flush=True)


if __name__ == "__main__":
    main()
