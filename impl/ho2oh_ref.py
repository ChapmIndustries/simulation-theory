"""Independent five-site term from PROPOSAL_HO2OH_SADDLE, RM-20 amendment.

Inputs are Q32 wrapped positions, H=0 and O=1. Output is the additive
Q59 energy and raw signed edge impulses, before the common TRANSFER term
and any time-step scaling. No production imports or molecule labels.
"""

from collections.abc import Iterator
from itertools import permutations
from math import isqrt

Q = 1 << 32
S = 1 << 96
U = 1 << 59
Vec = tuple[int, int, int]
Points = tuple[Vec, ...]
Arm = tuple[int, int, Vec]
BANDS = ((65, 85, 132, 165), (75, 100, 201, 245), (96, 115, 152, 185), (60, 80, 110, 145))
BASIS = ((-83034, 276966, -146478677160299907), (-13000, 247000, 92401049373543087))


def nearest(a: int, b: int) -> int:
    q, r = divmod(a, b)
    return q + int(2 * r > b or (2 * r == b and q % 2 == 1))


def mul(a: int, b: int) -> int:
    return nearest(a * b, U)


def switch(r: int, low: int, high: int) -> int:
    """ReactiveMD v0.2 taper, descending. r is Q96."""
    if 100 * r <= low * S:
        return S
    if 100 * r >= high * S:
        return 0
    t = (100 * r - low * S) // (high - low)
    return S - (t**3 * (10 * S**2 - 15 * t * S + 6 * t**2) >> 384)


def arm(v: Vec, role: int) -> Arm:
    x, y, z = v
    r = isqrt((x * x + y * y + z * z) << 128)
    a, b, c, d = BANDS[role]
    window = (S - switch(r, a, b)) * switch(r, c, d) // S
    radius = nearest(r, S // U)
    scale = max(radius, U // 4)
    return radius, nearest(window, S // U), (nearest(x << 86, scale), nearest(y << 86, scale), nearest(z << 86, scale))


def bump(delta: int, hundredths: int) -> int:
    width = nearest(hundredths * U, 100)
    if abs(delta) >= width:
        return 0
    z = nearest(delta * U, width)
    f = U - mul(z, z)
    return mul(mul(f, f), f)


def dot(a: Vec, b: Vec) -> int:
    return nearest(a[0] * b[0] + a[1] * b[1] + a[2] * b[2], U)


ANGLE = nearest(-250380004 * U, 10**9)


def energy(arms: list[Arm], well_only: bool) -> int:
    weight = U
    for _, w, _ in arms:
        weight = mul(weight, w)
        if not weight:
            return 0
    (x, _, u), (y, _, v), (_, _, p), (_, _, s) = arms
    for error in (dot(u, v) + U, -dot(u, p) - ANGLE, -dot(v, s) - ANGLE):
        weight = mul(weight, bump(error, 55))
        if not weight:
            return 0
    value = 0
    for q0, r0, amp in BASIS[:1] if well_only else BASIS:
        bq = bump(x - y - nearest(q0 * U, 100000), 68)
        br = bump(x + y - nearest(r0 * U, 100000), 60)
        value += amp * mul(weight, mul(bq, br))
    return nearest(value, U)


def image(dest: Vec, src: Vec, width: int) -> Vec:
    h = width // 2
    return ((dest[0] - src[0] + h) % width - h, (dest[1] - src[1] + h) % width - h, (dest[2] - src[2] + h) % width - h)


def assignments(positions: Points, species: tuple[int, ...], width: int) -> Iterator[tuple[tuple[int, int], ...]]:
    """Read only the transfer H cell and its 26 neighbours."""
    n = width // (4 * Q)
    cells: dict[Vec, list[int]] = {}
    for i, (x, y, z) in enumerate(positions):
        cells.setdefault((x * n // width, y * n // width, z * n // width), []).append(i)
    for (a, b, c), ids in cells.items():
        for ht in ids:
            if species[ht] != 0:
                continue
            near: list[list[int]] = [[], []]
            for i in (a - 1, a, a + 1):
                for j in (b - 1, b, b + 1):
                    for k in (c - 1, c, c + 1):
                        for site in cells.get((i % n, j % n, k % n), []):
                            if site != ht:
                                near[species[site]].append(site)
            for hs in near[0]:
                for od, oa, ob in permutations(near[1], 3):
                    yield (ht, od), (ht, oa), (od, ob), (oa, hs)


def correction(
    positions: Points, species: tuple[int, ...], width: int, *, well_only: bool = False
) -> tuple[int, Points]:
    if width < 12 * Q or width % 2 or len(positions) != len(species) or any(t not in (0, 1) for t in species):
        raise ValueError("expected an even box at least 12 angstroms wide and one H/O type per atom")
    kicks = [[0, 0, 0] for _ in positions]
    total = 0
    for edges in assignments(positions, species, width):
        vectors: list[Vec] = []
        for m, (i, j) in enumerate(edges):
            d = image(positions[j], positions[i], width)
            squared = (d[0] ** 2 + d[1] ** 2 + d[2] ** 2) * 10000
            low, _, _, high = BANDS[m]
            if squared < (low * Q - 100) ** 2 or squared > (high * Q + 100) ** 2:
                break
            vectors.append(d)
        if len(vectors) < 4:
            continue
        arms = [arm(v, m) for m, v in enumerate(vectors)]
        total += energy(arms, well_only)
        for m, (i, j) in enumerate(edges):
            original = arms[m]
            dlist = list(vectors[m])
            for axis in range(3):
                dlist[axis] -= 1
                arms[m] = arm((dlist[0], dlist[1], dlist[2]), m)
                left = energy(arms, well_only)
                dlist[axis] += 2
                arms[m] = arm((dlist[0], dlist[1], dlist[2]), m)
                delta = left - energy(arms, well_only)
                dlist[axis] -= 1
                kicks[j][axis] += delta
                kicks[i][axis] -= delta
            arms[m] = original
    return total, tuple((x, y, z) for x, y, z in kicks)
