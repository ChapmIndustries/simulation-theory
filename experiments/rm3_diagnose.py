"""Off-ledger one-interval diagnostic for the known RM-2 event."""

from __future__ import annotations

import json
from dataclasses import replace
from decimal import ROUND_HALF_EVEN, Context, Decimal, localcontext
from fractions import Fraction
from functools import cache
from hashlib import sha256
from math import sqrt
from pathlib import Path
from time import process_time
from unittest.mock import patch

from simtheory.chem_resolution import genesis
from simtheory.contracts import reactive_bend as b
from simtheory.contracts.reactive_subcycle import Subcycle

PLAN = "5b2b3bc426965c5ee2ab8f0df4d5e29b003c027c544ecd207eb185801e2daebd"
PAIR = (6, 13)


@cache
def direct(kind: int, square: int) -> tuple[int, int, int, int]:
    """HH only. Replace knot values/interpolation, keep v0.2 taper and arithmetic."""
    if kind != 0:
        raise ValueError("HH only")
    with localcontext(Context(prec=70, rounding=ROUND_HALF_EVEN)):
        d = Decimal
        de, re, nu = map(d, b.PARAM[0][:3])
        mu = d("1.00794") / 2
        pi = d("3.14159265358979323846264338327950288")
        a = (
            2
            * pi
            * d("2.99792458e10")
            * nu
            * d("1e-10")
            * (mu * d("1.66053906660e-27") / (2 * de * d("1.602176634e-19"))).sqrt()
        )
        r = b.isqrt(square << 128)
        g = (-a * (d(r) / b.S - re)).exp()
        w = b.taper(100 * r, 110, 170)
        return (
            round(de * g * g * b.S) * w >> 96,
            round(2 * de * g * b.S) * w >> 96,
            w,
            b.S - b.taper(100 * r, 100, 135),
        )


def event(s: b.State) -> dict[str, object]:
    f = s.forces()
    nxt = s._advance(f)
    g = nxt.forces()
    delta = nxt.energy(g) - s.energy(f)
    closest = []
    piece = []
    for state, force in ((s, f), (nxt, g)):
        edges = b.neighbours(state.box, state.x)
        distances = {ij: b.dot(d, d) for ij, d in edges.items()}
        incident = [ij for ij, u in distances.items() if set(ij).intersection(PAIR) and 100 * u <= (17 * b.Q + 10) ** 2]
        if incident != [PAIR] or min(distances, key=distances.__getitem__) != PAIR:
            raise ArithmeticError("isolation failed")
        closest.append(sqrt(distances[PAIR]) / b.Q)
        pe = b.potential(state.species, {PAIR: edges[PAIR]})
        p = b.plus(state.p, force.kick)
        kin = Fraction(sum(b.dot(state.p[i], p[i]) for i in PAIR), 4 * b.MASS[0])
        piece.append((pe + kin) / b.U)
    rounding = sum(abs(x) for j in b.plus(f.kick, g.kick) for x in j) / (8 * b.U)
    return dict(
        jump=float(delta),
        isolated=float(piece[1] - piece[0]),
        rest=float(delta - piece[1] + piece[0]),
        radius=closest,
        pair=PAIR,
        drift_term=rounding,
        total_bound=float(b.error_bound(s.species, nxt.p, f, g)),
    )


def mesh() -> tuple[float, int]:
    def potential_at(x: int) -> int:
        v, a, _, _ = b.radial(0, x * x)
        return int(b.pair_energy(v, a, b.S))

    def sample(x: int) -> tuple[int, int]:
        return potential_at(x), potential_at(x - 1) - potential_at(x + 1)

    points = [b.nearest(i * b.Q, 1000) for i in range(1100, 1701)]
    table = [sample(x) for x in points]
    with patch.object(b, "radial", direct):
        diffs = [(abs(u - v), abs(j - k)) for x, (u, j) in zip(points, table) for v, k in (sample(x),)]
    return max(i for i, _ in diffs) / b.U, max(j for _, j in diffs)


def replay(s: b.State, n: int) -> float:
    """Reset the clock only, reproduce the RM-2 synchronized observable."""
    a = Subcycle.start(replace(s, tick=0), n)
    initial = a.energy(True)
    for _ in range(n):
        a = a.step()
    return float(a.energy(True) - initial)


def main() -> None:
    start = process_time()
    path = Path(__file__).resolve().parents[1] / "runs/2026-12-28_rm3_diagnostic_plan.md"
    if sha256(path.read_bytes()).hexdigest() != PLAN:
        raise ValueError("plan mismatch")
    s = genesis("H0", 1).original()
    for _ in range(18530):
        s = s.step()
    normal = event(s)
    with patch.object(b, "radial", direct):
        control = event(s)
    result = dict(
        plan=PLAN,
        tick=s.tick,
        root=s.root().hex(),
        original=normal,
        direct=control,
        max_shell_eV_and_impulse=mesh(),
        sync_defect={n: replay(s, n) for n in (1, 3, 6, 12)},
        cpu_s=process_time() - start,
    )
    print(json.dumps(result, sort_keys=True, allow_nan=False))


if __name__ == "__main__":
    main()
