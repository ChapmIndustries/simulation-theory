"""YA-1. Run from the repository root with PYTHONPATH=src python experiments/recoiling_walker.py."""

from __future__ import annotations

import hashlib
from pathlib import Path
from struct import pack

from simtheory.contracts.closed_system import ClosedBlock
from simtheory.contracts.lattice_em import MASS, RULESET_PLASMA, EMState, Grid
from simtheory.contracts.quantum_walk_gauge import Coin, Layer
from simtheory.contracts.recoiling_walker import D, G, Body, RecoilBlock

PLAN = Path(__file__).resolve().parents[1] / "runs/2026-12-26_recoiling_walker_REGISTRATION.md"
DIGEST = "de41773dd5156c550b385cc5ec1d4aa50eb1efd664bcd00e0313487f89f42071"
L, X, Y, TAU, K = 33, 16, 16, 3, 4**12
HEAVY, LIGHT, A, F = 64 * K, 4 * K, 2**92, 2**128
EAST: Coin = ((1, 0), (0, 0), (0, 0), (0, 0))
CASES = ((HEAVY, 1), (HEAVY, -1), (HEAVY, 0), (LIGHT, 1), (LIGHT, -1))


def check(ok: bool, label: str) -> None:
    if not ok:
        raise ValueError(f"FAIL YA-1 {label}")


def initial(plasma: bool = False) -> tuple[EMState, dict[tuple[int, int], Coin]]:
    if not plasma:
        return EMState.vacuum(L, L, RULESET_PLASMA), {(13, 16): EAST}
    a = EMState.vacuum(4, 3, RULESET_PLASMA)
    for y in range(3):
        for x in range(4):
            a.pos[y][x] = a.neg[y][x] = 1
            a.ex[y][x], a.px[y][x], a.py[y][x] = 4, 2 * MASS + 4, MASS // 2
    return a, {(0, 0): EAST}


def path(mass: int, s: int, plasma: bool = False) -> list[RecoilBlock]:
    a, cells = initial(plasma)
    first = RecoilBlock.start(
        a,
        cells,
        cells,
        units=4 if plasma else K,
        site=(0, 0) if plasma else (X, Y),
        mass=mass,
        select=s,
        tag_fuel=A,
        grain_fuel=F,
    )
    states = [first]
    for _ in range(1 if plasma else 16):
        states.append(states[-1].step())
    return states


def reference(s: int, plasma: bool = False) -> list[ClosedBlock]:
    a, cells = initial(plasma)
    states = [ClosedBlock.start(a, cells, cells, units=4 if plasma else K)]
    swap = Layer(routes={(X, Y): (2, 1, 0, 3)})
    for _ in range(1 if plasma else 16):
        states.append(states[-1].step(swap if s == 1 else Layer(), swap if s == -1 else Layer()))
    return states


def canonical(a: EMState) -> bytes:
    values = [v for g in a.grids() for row in g for v in row]
    return pack("<4Q", a.ruleset, a.width, a.height, a.tick) + pack(f"<{len(values)}q", *values)


def track(t: int, q: int, s: int, light: bool) -> tuple[int, int]:
    """Position and channel from the predicted collision times, independent of the simulation."""
    if q == s and t > TAU:
        return X - (t - TAU), 2
    if light and q == -s and t > TAU + 1:
        return X + 1 - (t - TAU - 1), 2
    return 13 + t, 0


def predict(older: Grid, old: Grid, t: int, s: int, light: bool) -> Grid:
    """Predict B(t+2) via 4 delta² B = Laplacian B + curl J(t)."""
    num = [
        [
            4 * (old[y][x] - older[y][x]) + old[y][x - 1] + old[y][(x + 1) % L] + old[y - 1][x] + old[(y + 1) % L][x]
            for x in range(L)
        ]
        for y in range(L)
    ]
    for q in (1, -1):
        x, _ = track(t, q, s, light)
        z, _ = track(t + 1, q, s, light)
        j = q * K * (z - x)
        num[Y][min(x, z)] += j
        num[Y - 1][min(x, z)] -= j
    check(all(v % 4 == 0 for row in num for v in row), f"indivisible recurrence t={t}")
    return [[v // 4 for v in row] for row in num]


def vacuum(states: list[RecoilBlock], ref: list[ClosedBlock], mass: int, s: int) -> list[EMState]:
    light = mass == LIGHT
    fields = [st.em for st in states]
    zero = [[0] * L for _ in range(L)]
    older = old = zero
    for t, (st, a, base) in enumerate(zip(states, fields, ref, strict=True)):
        label = f"m={mass} s={s} t={t}"
        check(st.totals() == st.origin == (A + L * L * F, 4 * K, 0), f"R1 {label}")
        check((a.tick, a.width, a.height, a.ruleset, st.units) == (t, L, L, RULESET_PLASMA, K), label)
        check(all(g == zero for g in (a.pos, a.neg, a.px, a.py, st.gauss_residuals())), f"vacuum {label}")
        check(st.plus.links == st.minus.links, f"links {label}")
        for q, w in ((1, st.plus), (-1, st.minus)):
            x, d = track(t, q, s, light)
            check((w.charge, w.t, w.n0, w.mixes, w.weight()) == (q, t, 1, 0, 1), f"norm {label}")
            check(set(w.cells) == {(x, Y)} and w.cells[x, Y][d] != (0, 0), f"packet {q} {label}")
        steps = max(0, t - TAU) if s else 0
        second = light and steps >= 2
        p = 8 * K if second else 4 * K if steps else 0
        hop = steps if light else 0
        rx = -4 * K if hop else 4 * K * steps
        expected = Body(X + hop, Y, mass, A - (G // mass) * p**2, p, 0, rx, 0)
        check(st.tag == expected and st.select == (-s if steps and not second else s), f"tag {label}")
        if not steps:
            check(a.ex == a.ey == a.bz == zero and st.grains == states[0].grains, f"null {label}")
        if steps == 1:
            ex = [[0] * L for _ in range(L)]
            ex[Y][X - 1] = ex[Y][X] = s * K
            check(a.ex == ex and a.ey == a.bz == zero, f"R2 field {label}")
            check(
                (base.accounts.support_x, base.accounts.support_y) == (st.tag.px, st.tag.py) == (4 * K, 0),
                f"R2 impulse {label}",
            )
            check(st.tag.kinetic() == (2**90 if light else 2**86), f"R2 cost {label}")
            for i, g in enumerate(st.grains):
                y, x = divmod(i, L)
                cost = D * MASS * K**2 if y == Y and x in (X - 1, X) else 0
                check(g == Body(x, y, G, F - cost), f"R2 grain {i} {label}")
        if not light:
            b = base.em
            check(a == b and canonical(a) == canonical(b) and a.state_root() == b.state_root(), f"R3 EM {label}")
            check((st.plus, st.minus) == (base.plus, base.minus), f"R3 walks {label}")
            check(st.mechanical()[1:] == (base.accounts.support_x, base.accounts.support_y), f"R3 recoil {label}")
        if t >= 2:
            older, old = old, predict(older, old, t - 2, s, light)
        check(a.bz == old, f"B recurrence {label}")
    return fields


def fronts(heavy: list[EMState], light: list[EMState], s: int) -> None:
    e_diff = [t for t, (a, b) in enumerate(zip(heavy, light, strict=True)) if (a.ex, a.ey) != (b.ex, b.ey)]
    b_diff = [t for t, (a, b) in enumerate(zip(heavy, light, strict=True)) if a.bz != b.bz]
    check(e_diff[:1] == [5] and b_diff[:1] == [6], f"R4 onset s={s}")
    for name, fields, count in (("heavy", heavy, 5), ("light", light, 1)):
        first = [[0] * L for _ in range(L)]
        for x in (X - 1, X):
            first[Y][x], first[Y - 1][x] = -s * (K // 4), s * (K // 4)
        check(fields[5].bz == first, f"R4 launch s={s}")
        north = []
        x = X + 1
        for d in range(11):
            t, y, z = 6 + d, Y + d, Y - 1 - d
            value = -s * (d + count) * (K // 4 ** (d + 2))
            check(all(a.bz[y][x] == a.bz[z][x] == 0 for a in fields[:t]), f"R4 early d={d}")
            a = fields[t]
            check((a.bz[y][x], a.bz[z][x]) == (value, -value), f"R4 pair {name} s={s} d={d}")
            flux = -MASS * a.bz[y][x] * (fields[t - 1].ex[y + 1][x] + a.ex[y + 1][x])
            check(flux == MASS * value**2 > 0, f"R4 flux {name} s={s} d={d}")
            north.append(a.bz[y][x])
        print(f"R4 {name} s={s:+d} x=17 north first t=6..16 {north}")


def limited(states: list[RecoilBlock]) -> None:
    a, b = states
    old = reference(0, True)[1]
    em = b.em
    check(b.totals() == b.origin == a.origin == a.totals(), "E1 totals")
    check(em == old.em and b.tag == a.tag and b.select == 0, "E1 tag and EM")
    check((b.plus, b.minus) == (old.plus, old.minus), "E1 walks")
    for plane, v in zip(em.grids(), (5, 0, 0, 1, 1, 2 * MASS, MASS // 2), strict=True):
        check(plane == [[v] * 4 for _ in range(3)], f"E1 plane {v}")
    for i, g in enumerate(b.grains):
        check(g == Body(i % 4, i // 4, G, F + 9 * MASS * D - 64, 8, 0, 8, 0), "E1 grain")
    check(b.mechanical()[1:] == (old.accounts.support_x, old.accounts.support_y) == (96, 0), "E1 impulse")
    print("E1 12 local kicks of (8,0) | Ex=5 | total (96,0)")


def main() -> None:
    check(hashlib.sha256(PLAN.read_bytes()).hexdigest() == DIGEST, "registration digest")
    check((G, D, MASS, A, F) == (2**64, 2**34, 2**32, 2**92, 2**128), "scales")
    check((L, X, Y, TAU, K, HEAVY, LIGHT) == (33, 16, 16, 3, 16777216, 2**30, 2**26), "parameters")
    check(CASES == ((HEAVY, 1), (HEAVY, -1), (HEAVY, 0), (LIGHT, 1), (LIGHT, -1)), "case order")
    print(f"YA-1 registration SHA-256 {DIGEST}")
    refs = {s: reference(s) for s in (1, -1, 0)}
    heavy: dict[int, list[EMState]] = {}
    digest = hashlib.sha256()
    count = 0
    for mass, s in (*CASES, (256, 0)):
        plasma = mass == 256
        states = path(mass, s, plasma)
        check(len(states) == (2 if plasma else 17), "coverage")
        for st, other in zip(states, path(mass, s, plasma), strict=True):
            root = st.state_root()
            check(st == other and len(root) == 32 and root == other.state_root(), f"replay {count}")
            digest.update(root)
            count += 1
        if plasma:
            limited(states)
            continue
        fields = vacuum(states, refs[s], mass, s)
        if mass == HEAVY:
            heavy[s] = fields
        else:
            fronts(heavy[s], fields, s)
    check(count == 87 and len(heavy) == 3, "snapshot count")
    print("R1 H,P exact | R2 kick (67108864,0) | R3 51/51 EM byte matches | R4 first changes E=5 B=6")
    print(f"SHA-256 of {count} roots {digest.hexdigest()}")
    print("PASS YA-1 | 6 histories | 81 transitions | 87 snapshots | exact replay")


if __name__ == "__main__":
    main()
