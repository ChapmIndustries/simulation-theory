"""Shared XB-11 controls, launch geometries and time evolution for the echo trial."""

from __future__ import annotations

from hashlib import sha256
from pathlib import Path

import numpy as np

from simtheory import grover_slab as ka
from simtheory.contracts import walk_radiate as xb
from simtheory.contracts import walker_magnetized_plasma as law
from simtheory.contracts.walk_waves import require

PLAN = Path(__file__).resolve().parents[2] / "runs/2026-12-28_walker_magnetized_plasma_REGISTRATION.md"
PIN = "1f9a5fc5f5d62d58330e907ecd778cf0d44cc81d540ad2332b55fe871eeab2d6"
# Pin the relocated Grover launch and observer, not the CLI wrapper.
BASELINE = "88365a0d67260d05591bfa2706e1339239a3f442898696348d61532dd8b59093"
WALK = "32b9c7c2db69114eabc5b305f7307f8d954127cb435875df908c4ab9155ce6e9"
TILTS = (np.pi / 4, -np.pi / 4)
MEDIA = [(a, m) for a in (8, 4) for m in (8, 4)]
VAC = 1e-8 * np.array([[3.8466581, 3.8455125], [5.4103448, 5.4116249], [11.363953, 11.364055], [2.1083823, 2.1100313]])
COLD = {
    3: np.array(
        [[0.95783526, 0.04191328], [0.87243709, 0.12776445], [0.02342727, 0.97657341], [0.25183011, 0.74848532]]
    ),
    5: np.array(
        [[0.99765188, 0.00208489], [0.98222670, 0.01798596], [0.08211205, 0.91788801], [0.09349931, 0.90601932]]
    ),
}
JOBS = [("C", l) for l in (0, 3, 5)] + [("O", i) for i in (0, 1)] + [("S", *a) for a in MEDIA] + [("P",)]


def freeze(plan=PLAN):
    for path, pin in ((plan, PIN), (Path(xb.__file__), WALK), (Path(ka.__file__), BASELINE)):
        require(sha256(path.read_bytes()).hexdigest() == pin, path.name)
    require(27 + 512 + 2 < 558 and 8 + 48 < 62, "guard budget")


def patch(idx):
    x, y = [(-2, -2), (1, 0)][idx]
    p = np.zeros((4, 128, 128, 8), object)
    h = (1, 3, 4, 3, 1)
    for i in range(-2, 3):
        for j in range(-2, 3):
            ports = (2 + i, 1 - j, -1 + i + j, 3 - i) if idx == 0 else (1 + j, 2 - i + j, 3 + j, -2 + i)
            p[:, 64 + y + j, 64 + x + i, 0] = [h[2 + i] * h[2 + j] * v for v in ports]
    return p


def setup(job):
    group = job[0]
    if group == "O":
        return law.Grid(128, 4, 4, 0, 3, True), patch(job[1]), 48
    if group == "C":
        return law.Grid(1120, 4, 0, 23, job[1]), ka.launch(), 512
    a, m = job[1:] if group == "S" else (4, 4)
    return law.Grid(1120, a, m, -560, 1120), ka.launch(group == "P"), 192


def boundary(g):
    x = np.arange(g.n)[None, :] - g.n // 2

    def edge(v):
        return abs(v) >= g.n // 2 - 2

    if not g.diagonal:
        return edge(x)
    return edge(x) | edge(x.T) | edge((x + x.T + 64) % 128 - 64)


def guard(g, s, mask):
    for a in (s.rho, s.beta, s.b, s.charge):
        require(not a[mask].any(), "scalar guard")
    for a in (s.psi, s.j, s.e, s.a, s.p):
        require(not a[:, mask].any(), "vector guard")
    law.same(s.links[:, mask], g.bias[:, mask], "link guard")


def project(s, t, theta):
    # Within each l, take x=0..127 modulo N. theta*N is a multiple of 2pi.
    x = np.arange(128)
    y = (x[:, None] - x) % 128
    w = np.exp(-1j * theta * x)

    def vector(a, den):
        return (ka.values(a, den)[:, y, x] @ w).T

    return vector(s.e, s.den), vector(s.p, s.den), ka.values(s.b, s.den)[y, x] @ w, vector(t.j, t.d)


def evolve(job):
    freeze()
    g, p, end = setup(job)
    s = law.start(g, p)
    edge = boundary(g)
    guard(g, s, edge)
    trace: list[tuple | list | np.ndarray] = []
    switches = 0
    bent = overlap = False
    for n in range(end):
        t = law.step(g, s)
        guard(g, t, edge)
        switches += int(np.count_nonzero(t.links != s.links))
        if g.guide and not bent:
            bent = bool((t.p[:, g.paired] + g.factor * s.p[:, g.paired]).any())
        if not overlap:
            overlap = bool((g.paired & t.rho.any(-1) & t.p.any((0, 3))).any())
        if job[0] == "P":
            law.same(t.psi, 2 * s.psi, "pin moved")
            require(not any(a.any() for a in (t.e, t.a, t.b, t.p, t.charge, t.j, t.k, t.support)), "pinned")
        if job[0] == "O":
            trace.append(project(s, t, TILTS[0]))
        if job[0] == "C" and n >= ka.FIRST:
            trace.append(ka.observe(s, t))
        if job[0] == "S":
            trace.append([ka.values(a[:, 0], d) for a, d in ((s.e, s.den), (s.p, s.den), (t.j, t.d))])
        s = t
    if job[0] == "O":
        trace.append(project(s, s, TILTS[0]))
        data: tuple[np.ndarray, ...] | np.ndarray = tuple(
            np.array(a)[: 48 if k == 3 else 49] for k, a in enumerate(zip(*trace, strict=True))
        )
    elif job[0] == "S":
        data = np.array(trace).transpose(1, 0, 2, 3)
    else:
        data = np.array(trace)
    amounts = ka.values(np.stack(law.balances(g, s)), 16 * s.den**2)
    require(np.isfinite(amounts).all() and all(np.isfinite(a).all() for a in data), "finite")
    h = sha256()
    for a in vars(s).values():
        ka.fingerprint(h, np.asarray(a, dtype=object))
    return end, switches, bent, overlap, amounts, h.hexdigest(), data
