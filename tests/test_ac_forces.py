"""AC random differential. From the repository root run
PYTHONPATH=src:. python tests/test_ac_forces.py
for the entire registered sample. Pytest takes the same streams' short prefixes.
"""

import json
from collections import Counter
from hashlib import sha256
from random import Random

from impl import ho2oh_ref, spin_ref
from simtheory.contracts import reactive_bend as b
from simtheory.contracts import reactive_md as md
from simtheory.contracts.reactive_bend import H, O, Q, Vector
from simtheory.contracts.reactive_md import spin

Points = tuple[Vector, ...]
SEEDS = {12: 2026123020, 14: 2026123021}


def _saddle(g: Random, group: int) -> list[tuple[int, Vector]]:
    """Milliangstrom ranges. Jitter both directions and stretch all four arms."""
    r = g.randint
    if group == 7:
        return [(e, (r(-2400, 2400), r(-2400, 2400), r(-2400, 2400))) for e in (H, H, O, O, O)]
    x = r(800, 1150) if group < 3 else r(980, 1420)
    y = r(1450, 2040) if group < 3 else r(925, 1600)
    if group == 6:
        y += 3000  # separate the acceptor pair
    dy, dz = r(-380, 380), r(-320, 320)
    sites = [
        (H, (0, 0, 0)),
        (O, (-x, 0, 0)),
        (O, (y, dy, dz)),
        (O, (-x - r(-110, 680), r(980, 1640), r(-430, 430))),
        (H, (y + r(-150, 520), dy - r(700, 1190), dz + r(-390, 390))),
    ]
    if group == 2:  # a second possible distal oxygen
        sites.append((O, (-x - r(90, 500), -r(1000, 1530), r(-310, 310))))
    g.shuffle(sites)
    return sites


def _spin(g: Random, group: int) -> list[tuple[int, Vector]]:
    r = g.randint
    if group == 7:
        return [(e, (r(-1600, 1600), r(-1600, 1600), r(-1600, 1600))) for e in (H, H, O, O)]
    span, height = r(600, 1440), r(740, 1640)
    ox = r(-460, 460) + (span if group % 2 else 0)
    oo = r(1160, 2010)
    if group == 6:
        oo += 1200  # OO switch off
    oxygen = [
        (O, (ox, height, r(-300, 300))),
        (O, (ox + (oo if group % 2 == 0 else -oo), height + r(-350, 350), r(-300, 300))),
    ]
    g.shuffle(oxygen)
    return [(H, (0, 0, 0)), (H, (span, r(-230, 230), r(-180, 180))), *oxygen]


def _frame(g: Random, law: int, index: int) -> b.State:
    sites = (_saddle if law == 12 else _spin)(g, index % 8)
    width = g.choice((12 * Q, 17 * Q + 46, 32 * Q, 4096 * Q))
    order = g.sample(range(3), 3)
    signs = [g.choice((-1, 1)) for _ in order]
    origin = [g.randrange(width if (index // 8) % 2 else Q // 8) for _ in order]

    def rotate(v: Vector) -> Vector:
        # Perturb on the original integer lattice, including sub-milliangstrom bits.
        a, c, d = (
            (origin[k] + signs[k] * (v[axis] * Q // 1000 + g.randrange(Q // 1000))) % width
            for k, axis in enumerate(order)
        )
        return a, c, d

    return b.State(width, tuple(e for e, _ in sites), tuple(rotate(v) for _, v in sites), (b.ZERO,) * len(sites))


def _line(fields: object) -> bytes:
    return (json.dumps(fields, separators=(",", ":")) + "\n").encode("ascii")


def compare(law: int, count: int) -> int:
    """Keep every differing record, even when an earlier field disagrees."""
    g = Random(SEEDS[law])
    inputs, reference, production = sha256(), sha256(), sha256()
    stats: Counter[str] = Counter()

    def check(index: int, key: str, want: object, got: object) -> None:
        left, right = _line((index, key, want)), _line((index, key, got))
        reference.update(left)
        production.update(right)
        if left != right:
            stats["differences"] += 1
            print("DIFF", law, index, key, "reference", want, "production", got)

    for i in range(count):
        frame = _frame(g, law, i)
        x, sp, box = frame.x, frame.species, frame.box
        stats["seams"] += any(max(a) - min(a) > box // 2 for a in zip(*x, strict=True))
        stats["extra_oxygen"] += len(sp) == 6
        stats["controls"] += i % 8 == 6
        seed, counter = (g.getrandbits(128), g.getrandbits(64)) if law == 14 else (0, 0)
        inputs.update(_line((i, box, sp, x, seed, counter)))
        if law == 14:
            touch = spin_ref.contact(x, box)
            label = spin_ref.draw(seed, counter)
            stats["contact"] += touch
            stats["draw1"] += label == 1
            check(i, "touch", touch, spin.touching(frame))
            check(i, "draw", label, md.SPIN_WEIGHTED.draw(seed, counter))
        base = md.TRANSFER.forces(frame)
        for tag in (1, 3) if law == 14 else (0,):
            if law == 12:
                energy, kicks = ho2oh_ref.correction(x, sp, box)
                result = md.HO2OH_SADDLE.forces(frame)
                scalar = md.HO2OH_SADDLE.potential(sp, md.HO2OH_SADDLE.graph(frame))
                key = "saddle"
            else:
                energy, kicks = spin_ref.correction(x, box, tag)
                result = md.SPIN_WEIGHTED.forces(frame, tag)
                scalar = md.SPIN_WEIGHTED.potential(sp, b.neighbours(box, x), tag)
                key = f"spin{tag}"
            active = any(any(v) for v in kicks)
            stats[key + "_energy"] += energy != 0
            stats[key + "_kick"] += active
            stats[key + "_active"] += active or energy != 0
            stats[key + "_evaluations"] += 1
            check(i, key + "/energy", base.potential + energy, result.potential)
            check(i, key + "/scalar", base.potential + energy, scalar)
            check(i, key + "/kick", b.plus(base.kick, kicks), result.kick)
            check(i, key + "/balance", b.ZERO, tuple(sum(axis) for axis in zip(*result.kick, strict=True)))
            if i % 8 == 6:
                check(i, key + "/outside", False, active or energy != 0)
    print(f"law={law} seed={SEEDS[law]} frames={count} differences={stats['differences']}", dict(stats))
    print("input sha256", inputs.hexdigest())
    print("reference sha256", reference.hexdigest())
    print("production sha256", production.hexdigest())
    if count >= 16:
        assert stats["seams"] and stats["controls"]
        for key in ("spin1", "spin3") if law == 14 else ("saddle",):
            assert stats[key + "_kick"] and stats[key + "_energy"]
    return stats["differences"]


def test_spin_boundary() -> None:
    box = 24 * Q
    for offset in (-1, 0, 1):
        for j in (1, 2, 3):
            x = [(0, 0, 0), (6 * Q, 0, 0), (7 * Q, 0, 0), (8 * Q, 0, 0)]
            x[j] = (box - (2 * Q + offset), 0, 0)
            frame = b.State(box, (H, H, O, O), tuple(x), (b.ZERO,) * 4)
            assert spin_ref.contact(frame.x, box) == spin.touching(frame) == (offset <= 0)
    for seed in (0, 2**128 - 1):
        for counter in (0, 2**64 - 1):
            assert spin_ref.draw(seed, counter) == md.SPIN_WEIGHTED.draw(seed, counter)


def test_saddle_seam() -> None:
    # Move the acceptor across the old graph limit, then the new outer cutoff.
    box = 12 * Q
    for y in (2 * Q, 245 * Q // 100):
        for offset in (-1, 0, 1, 2):
            a = y + offset
            x = ((0, 0, 0), (box - Q, 0, 0), (a, 0, 0), (box - 5 * Q // 4, 5 * Q // 4, 0), (a + Q // 4, box - Q, 0))
            sp = (H, O, O, O, H)
            frame = b.State(box, sp, x, (b.ZERO,) * 5)
            base = md.TRANSFER.forces(frame)
            energy, kicks = ho2oh_ref.correction(x, sp, box)
            actual = md.HO2OH_SADDLE.forces(frame)
            assert (energy != 0) == (y == 2 * Q)
            assert (actual.potential, actual.kick) == (base.potential + energy, b.plus(base.kick, kicks))


def test_random_prefix() -> None:
    assert sum(compare(law, 16) for law in SEEDS) == 0


if __name__ == "__main__":
    failures = sum(compare(law, 2048) for law in SEEDS)
    test_spin_boundary()
    test_saddle_seam()
    print("Additional seam, halo, contact and unsigned-endpoint checks passed")
    raise SystemExit(int(failures != 0))
