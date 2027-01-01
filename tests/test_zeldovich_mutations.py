"""Law 21 arithmetic witnesses. Run this file with PYTHONPATH=src:. to score mutations.

Each mutant is compiled in memory from the same source. The pytest suite and
the runner use the same assertions. An exception other than AssertionError
aborts the run, as does a red unmodified control. No source files are replaced.
"""

from __future__ import annotations

import sys
from collections.abc import Callable
from fractions import Fraction
from pathlib import Path
from types import ModuleType

import pytest

from simtheory.contracts.reactive_md import nitrogen, zeldovich_saddle

Q, H = 1 << 32, round(Fraction(11 << 40, 20))


def ridge(m: ModuleType) -> None:
    # At these sixteenths, all the radial powers before HEIGHT are exact.
    for n in range(23, 34):
        u = Fraction(n - 28, 4)
        a = max(Fraction(0), 1 - u**2)
        want = (round(H * a**3), round(-24 * H * u * a**2), 0)
        got = m._barrier(n * Q // 16, 3 * Q // 2)
        assert got == want, f"r={n}/16: {got} != {want}"


def taper(m: ModuleType) -> None:
    # At the crest, evaluate the complementary quintic in factored form.
    # Eighths of the taper span make all its powers exactly representable.
    for n in range(23, 34):
        t = Fraction(min(8, max(0, n - 24)), 8)
        w = (1 - t) ** 3 * (1 + 3 * t + 6 * t**2)
        dw = -60 * t**2 * (1 - t) ** 2
        want = (round(H * w), 0, round(H * dw))
        got = m._barrier(7 * Q // 4, n * Q // 16)
        assert got == want, f"s={n}/16: {got} != {want}"


def near_cutoff(m: ModuleType) -> None:
    # Folded x = 2^19, so its Q40 square rounds from 1/4 to zero.
    # M12 keeps the high-t branch but feeds it the unfolded polynomial
    # at t. That evaluates to F-2, giving H-1 after the height product.
    got = m._barrier(7 * Q // 4, 2 * Q - 1024)
    assert got == (0, 0, 0), f"tiny tail: {got}"


# N0 and N3 are at -r and +r along x from O2. O1 is at +r along y.
# The two paths share O2 and the O-O edge. All other pairs exceed 2 Å.
R = 13 * Q // 8
SP = (2, 1, 1, 2)
EDGES = {(0, 2): (-R, 0, 0), (1, 2): (0, R, 0), (2, 3): (-R, 0, 0)}
V = round(Fraction(27 * H, 64))
W = Fraction(459, 512)


def center_energy(m: ModuleType) -> None:
    for owners in ({2}, {1}, {0, 3}, set(), set(range(4))):
        old = nitrogen._evaluate(SP, EDGES, owners)
        new = m._evaluate(SP, EDGES, owners)
        want = (2 * round(V * W) << 19) if 2 in owners else 0
        got = new.potential - old.potential
        assert got == want, f"owners={owners}: energy {got} != {want}"
        assert new.bonds == old.bonds, "barrier changed bonds"


def projected_impulses(m: ModuleType) -> None:
    # Round one edge of one path at a time. Energy ownership never gates J.
    dr = round(round(Fraction(27 * H, 4)) * W)
    ds = round(Fraction(-135 * V, 64))
    dx, dy = round(Fraction(dr, 4096)), round(Fraction(ds, 4096))
    want = ((dx, 0, 0), (0, -2 * dy, 0), (0, 2 * dy, 0), (-dx, 0, 0))
    for owners in (set(), {0}, {2}, set(range(4))):
        old = nitrogen._evaluate(SP, EDGES, owners)
        new = m._evaluate(SP, EDGES, owners)
        got = tuple(tuple(a - b for a, b in zip(i, j, strict=True)) for i, j in zip(new.kick, old.kick, strict=True))
        assert got == want, f"owners={owners}: impulses {got} != {want}"


def reverse_centered(m: ModuleType) -> None:
    box = 35 * Q
    x = ((box - R, 0, 0), (0, R, 0), (0, 0, 0), (R, 0, 0))
    f = m.Frame(box, SP, x, ((17, -3, 19),) * 4, 17)
    g = f.flip()
    assert (g.x, g.tick) == (x, 17), "reversal moved position or clock"
    for p, j, q in zip(f.p, f.forces().kick, g.p, strict=True):
        assert all(a + c == -(b + c) for a, b, c in zip(p, q, j, strict=True)), "centered momenta do not reverse"


Check = Callable[[ModuleType], None]
CHECKS: tuple[Check, ...] = (ridge, taper, near_cutoff, center_energy, projected_impulses, reverse_centered)


@pytest.mark.parametrize("check", CHECKS, ids=[c.__name__ for c in CHECKS])
def test_saddle(check: Check) -> None:
    check(zeldovich_saddle)


# Move support edges inward to points with a measurable effect. Merely
# including a zero-valued endpoint can be an equivalent mutation.
MUTANTS = (
    ("3 * Q // 2 < r", "25 * Q // 16 < r"),
    ("r < 2 * Q", "r < 31 * Q // 16"),
    ("s >= 2 * Q", "s >= 31 * Q // 16"),
    ("s <= 3 * Q // 2", "s <= 25 * Q // 16"),
    ("b.nearest(11 * F, 20)", "b.nearest(11 * F, 20) + 1"),
    ("_mul(HEIGHT, _mul(a2, a))", "_mul(HEIGHT, a2)"),
    ("-24 * _mul(u, a2)", "-23 * _mul(u, a2)"),
    ("10 * F - 15 * x", "11 * F - 15 * x"),
    ("return b.nearest(x * y, F)", "return x * y // F"),
    ("arms.get(center, [])", "arms.get(center, [])[:1]"),
    ("if t <= F // 2 else tail", "if t <= F // 4 else tail"),
    ("x = min(t, F - t)", "x = t"),
    ("-60 * _mul(x2,", "-30 * _mul(x2,"),
    ("if center in owners:", "if pair[0] in owners:"),
    ("for center in pair:", "for center in pair[:1]:"),
    ("b.nearest(-slope * d,", "b.nearest(slope * d,"),
    ("kicks[j][k] -= z", "kicks[j][k] += z"),
    ("radius << 12", "radius << 13"),
    ("energy << 19", "energy << 18"),
    ("sub.scale(self.forces().kick, 2)", "sub.scale(self.forces().kick, 1)"),
)


def _exercise(source: str) -> list[str]:
    # Register the temporary module for dataclasses' annotation resolution.
    name = zeldovich_saddle.__name__ + "_probe"
    candidate = ModuleType(name)
    if name in sys.modules:
        raise RuntimeError("probe name in use")
    sys.modules[name] = candidate
    failures: list[str] = []
    try:
        exec(compile(source, name, "exec"), candidate.__dict__)
        for check in CHECKS:
            try:
                check(candidate)
            except AssertionError as exc:
                failures.append(f"test_saddle[{check.__name__}] {exc}")
    finally:
        del sys.modules[name]
    return failures


def _score() -> None:
    if not __debug__:
        raise RuntimeError("assertions must be enabled")
    source = Path(zeldovich_saddle.__file__).read_text(encoding="utf-8")
    control = _exercise(source)
    if control:
        raise AssertionError(control)
    print(f"control {len(CHECKS)}/{len(CHECKS)} passed")
    killed = 0
    for i, (old, new) in enumerate(MUTANTS, 1):
        if source.count(old) != 1 or old == new or "\n" in old + new:
            raise RuntimeError(f"M{i:02} requires one unique edit")
        line = 1 + source[: source.index(old)].count("\n")
        failures = _exercise(source.replace(old, new))
        result = "KILLED" if failures else "SURVIVED"
        killed += bool(failures)
        print(f"M{i:02} L{line} {old!r} -> {new!r} {result}")
        for reason in failures:
            print(" ", reason)
    print(f"killed {killed}/{len(MUTANTS)}")
    if killed != len(MUTANTS):
        raise SystemExit(1)


if __name__ == "__main__":
    _score()
