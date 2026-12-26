"""XA-1. From the repo root, run PYTHONPATH=src python experiments/closed_system.py."""

from __future__ import annotations

import hashlib
from math import comb
from pathlib import Path

from simtheory.contracts.closed_system import Accounts, ClosedBlock
from simtheory.contracts.lattice_em import MASS, RULESET_PLASMA, EMState, Grid
from simtheory.contracts.quantum_walk_gauge import Coin, Layer

REGISTRATION = Path(__file__).resolve().parents[1] / "runs/2026-12-25_closed_system_REGISTRATION.md"
DIGEST = "25fbc7ef13c5290a429b7ee51b6617383d724c531104b813fcaa87413e0f61ae"
L, X, Y, TAU, K = 33, 16, 16, 3, 4**12
EAST: Coin = ((1, 0), (0, 0), (0, 0), (0, 0))


def require(ok: bool, label: str) -> None:
    if not ok:
        raise ValueError(f"FAIL XA-1 {label}")


def histories() -> list[list[ClosedBlock]]:
    runs = []
    for s in (1, -1, 0):
        em = EMState.vacuum(L, L, RULESET_PLASMA)
        packets = {(13, 16): EAST}
        path = [ClosedBlock.start(em, packets, packets, units=K)]
        turn = Layer(routes={(X, Y): (2, 1, 0, 3)})
        plus, minus = turn if s == 1 else Layer(), turn if s == -1 else Layer()
        for _ in range(16):
            path.append(path[-1].step(plus, minus))
        runs.append(path)
    em = EMState.vacuum(4, 3, RULESET_PLASMA)
    for y in range(3):
        for x in range(4):
            em.pos[y][x] = em.neg[y][x] = 1
            em.ex[y][x], em.px[y][x], em.py[y][x] = 4, 2 * MASS + 4, MASS // 2
    start = ClosedBlock.start(em, {(0, 0): EAST}, {(0, 0): EAST}, units=4)
    runs.append([start, start.step(Layer(), Layer())])
    return runs


def magnetic_step(older: Grid, old: Grid, s: int, m: int) -> Grid:
    """Independent vacuum recurrence. Use the prescribed trajectories, never measured E or J."""
    numer = [
        [
            4 * (old[y][x] - older[y][x]) + old[y - 1][x] + old[(y + 1) % L][x] + old[y][x - 1] + old[y][(x + 1) % L]
            for x in range(L)
        ]
        for y in range(L)
    ]
    for x in (X - 1 - m, X + m):
        numer[Y][x] -= s * K
        numer[Y - 1][x] += s * K
    require(all(v % 4 == 0 for row in numer for v in row), f"recurrence division s={s} m={m}")
    return [[v // 4 for v in row] for row in numer]


def paths(a: int, u: int, v: int) -> int:
    p, q = a + u + v, a + u - v
    if p % 2 or q % 2 or not (0 <= p <= 2 * a and 0 <= q <= 2 * a):
        return 0
    return comb(a, p // 2) * comb(a, q // 2)


def fixed_probe(s: int, n: int, x: int, y: int) -> int:
    """Direct path sum for the half-speed crossing, independent of the time recurrence."""
    result = 0
    for m in range(n):
        lag = n - 1 - m
        for j in range(lag // 2 + 1):
            h = lag - 2 * j
            for a in range(h + 1):
                scale, rem = divmod(K, 4 ** (a + 1))
                require(rem == 0, "path division")
                count = sum(paths(a, x - col, y - Y + 1) - paths(a, x - col, y - Y) for col in (X - 1 - m, X + m))
                result += s * (-1) ** j * comb(lag - j, j) * comb(h, a) * scale * count
    return result


def probes(s: int, t: int, before: EMState, em: EMState) -> None:
    n = t - TAU - 1
    label = f"s={s} t={t}"
    for d in range(12):
        if n <= d + 1:
            hit = n == d + 1
            value = s * (K // 4 ** (d + 1)) if hit else 0
            for x in (X - 1, X):
                pair = em.bz[Y + d][x], em.bz[Y - 1 - d][x]
                require(pair == (-value, value), f"first B {label} x={x} d={d} got {pair}")
            flux = -MASS * sum(em.bz[Y + d][x] * (before.ex[Y + d + 1][x] + em.ex[Y + d + 1][x]) for x in range(L))
            require(flux == 2 * MASS * value**2, f"cut flux {label} d={d} got {flux}")
        if d <= 5 and n == 2 * d + 1:
            for x in (X - 1, X):
                for y in (Y + d, Y - 1 - d):
                    require(em.bz[y][x] == fixed_probe(s, n, x, y), f"binomial {label} {(x, y)}")
    if n >= 1:
        u = [sum(em.bz[y]) - sum(before.bz[y]) for y in range(L)]
        d1, d3 = (sum((2 * (y - Y) + 1) ** j * u[y] for y in range(L)) for j in (1, 3))
        require((d1, d3) == (-s * K * n, -s * K * n**3), f"moments {label} got {(d1, d3)}")
        if s:
            require(d1 != 0 and d3 == n**2 * d1, f"radius {label}")


def reversal(s: int, path: list[ClosedBlock], fields: list[EMState]) -> None:
    older = old = [[0] * L for _ in range(L)]
    for t, (state, em) in enumerate(zip(path, fields, strict=True)):
        label = f"s={s} t={t}"
        require(state.origin == (0, 4 * K, 0), f"vacuum totals {label}")
        require(all(not any(map(any, g)) for g in (em.pos, em.neg, em.px, em.py)), f"vacuum {label}")
        if not s or t <= TAU:
            require(em.energy2() == 0 and state.accounts == Accounts(0, 0, 0, 0, 0), f"null {label}")
        elif t == TAU + 1:
            ex = [[0] * L for _ in range(L)]
            ex[Y][X - 1] = ex[Y][X] = s * K
            require(em.ex == ex and not any(map(any, em.ey)) and em.energy2() == 2 * K**2, f"launch {label}")
            work = -MASS * K**2
            require(state.accounts == Accounts(work, work, 0, 4 * K, 0), f"launch accounts {label}")
        if t >= TAU + 2:
            older, old = old, magnetic_step(older, old, s, t - TAU - 2)
        require(em.bz == old, f"full magnetic recurrence {label}")
        for y in range(L):
            mirror = (2 * Y - 1 - y) % L
            require(em.bz[y] == [-b for b in em.bz[mirror]], f"odd reflection {label} row={y}")
        if t:
            probes(s, t, fields[t - 1], em)
    if s:
        first = [fields[TAU + 2 + d].bz[Y + d][X] for d in range(12)]
        crossing = [fields[TAU + 2 + 2 * d].bz[Y + d][X] for d in range(6)]
        print(f"R1 s={s:+d} north x={X} first t=5..16 {first}")
        print(f"R1 s={s:+d} north x={X} n=1,3,5,7,9,11 {crossing}")
    else:
        print("R1 s=0 both sources active, zero fields and accounts at all 17 ticks")


def limited(path: list[ClosedBlock], fields: list[EMState]) -> None:
    for t, em in enumerate(fields):
        expected = (4 + t, 0, 0, 1, 1, 2 * MASS + 4 * (1 - t), MASS // 2)
        for g, v in zip(em.grids(), expected, strict=True):
            require(g == [[v] * 4 for _ in range(3)], f"E1 t={t} expected uniform {v}")
    require(path[1].accounts == Accounts(36 * MASS, -36 * MASS, 108 * MASS, 96, 0), "E1 accounts")
    print(f"E1 Ex=5 {path[1].accounts}")


def audit(state: ClosedBlock, em: EMState, s: int | None, t: int) -> None:
    label = f"s={s} t={t}"
    require(em.tick == t and state.units == (4 if s is None else K), f"clock/units {label}")
    require(state.totals() == state.origin and not any(map(any, state.gauss_residuals())), f"totals/Gauss {label}")
    if not t:
        require(state.accounts == Accounts(0, 0, 0, 0, 0), f"initial accounts {label}")
    for sign, w in ((1, state.plus), (-1, state.minus)):
        require((w.t, w.charge, w.mixes, w.n0, w.weight()) == (t, sign, 0, 1, 1), f"packet {label}")
        if not t:
            require(not any(map(any, w.links.ax + w.links.ay)), f"initial links {label}")
        turned = s == sign and t > TAU
        site = (t, 0) if s is None else (X - (t - TAU) if turned else 13 + t, Y)
        require(set(w.cells) == {site}, f"trajectory {label} q={sign}")
        re, im = w.cells[site][2 if turned else 0]
        require(re**2 + im**2 == 1, f"direction {label} q={sign}")


def main() -> None:
    require(hashlib.sha256(REGISTRATION.read_bytes()).hexdigest() == DIGEST, "registration digest")
    require(MASS == 2**32 and (L, X, Y, TAU, K) == (33, 16, 16, 3, 16777216), "parameters")
    print(f"XA-1 registration SHA-256 {DIGEST}")
    runs = histories()
    require([len(path) for path in runs] == [17, 17, 17, 2], "case lengths")
    roots = hashlib.sha256()
    snapshots = 0
    fields = [[state.em for state in path] for path in runs]
    for s, path, replay, planes in zip((1, -1, 0, None), runs, histories(), fields, strict=True):
        for t, (state, other, em) in enumerate(zip(path, replay, planes, strict=True)):
            audit(state, em, s, t)
            root = state.state_root()
            require(state == other and len(root) == 32 and root == other.state_root(), f"replay s={s} t={t}")
            roots.update(root)
            snapshots += 1
        if s is None:
            limited(path, planes)
        else:
            reversal(s, path, planes)
    for a, b in zip(fields[0], fields[1], strict=True):
        for g, h in ((a.ex, b.ex), (a.ey, b.ey), (a.bz, b.bz)):
            require(g == [[-v for v in row] for row in h], f"field sign reversal t={a.tick}")
    require((len(runs), snapshots - len(runs), snapshots) == (4, 49, 53), "coverage")
    print(f"SHA-256 of {snapshots} joint roots {roots.hexdigest()}")
    print("PASS XA-1 | 4 histories | 49 transitions | 53 snapshots | exact replay")


if __name__ == "__main__":
    main()
