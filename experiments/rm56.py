"""RM-56 static oracle. Exact periodic Poisson solve, never used by the live law."""

from __future__ import annotations

import argparse
import csv
import hashlib
import math
from fractions import Fraction as F
from functools import cache
from itertools import combinations_with_replacement, product
from pathlib import Path

from simtheory.contracts import chemistry_em as ce
from simtheory.contracts import chemistry_em_3d as law
from simtheory.contracts import reactive_bend as md

REG = "ef4b8ccecf8e7acf7296b4adb8331baec13b65f8111f0b1ba43b3f06b40ab1b5"
PLAN = Path(__file__).resolve().parents[1] / "runs/2027-01-02_rm56_REGISTRATION.md"
A, D, R, C = ce.A, ce.D, ce.R, ce.IMPULSE
N = 16
OFFSETS = (0, 1, D // 8, D // 4, D // 2, 3 * D // 4, 7 * D // 8, D - 1)
Vec = tuple[int, int, int]


def shift(p: Vec, i: int, step: int, n: int) -> Vec:
    x, y, z = p
    return (x + step * (i == 0)) % n, (y + step * (i == 1)) % n, (z + step * (i == 2)) % n


def solve(rows: list[list[int]]) -> list[F]:
    """Fraction-free elimination of a pinned Laplacian, symmetrizable positive definite."""
    m = len(rows)
    prev = 1
    for j, pivot in enumerate(rows):
        for row in rows[j + 1 :]:
            for col in range(j + 1, m + 1):
                value, residue = divmod(pivot[j] * row[col] - row[j] * pivot[col], prev)
                if residue:
                    raise ArithmeticError("nonintegral Bareiss update")
                row[col] = value
            row[j] = 0
        prev = pivot[j]
    x = [F()] * m
    for j in reversed(range(m)):
        x[j] = (F(rows[j][-1]) - sum(rows[j][k] * x[k] for k in range(j + 1, m))) / rows[j][j]
    return x


@cache
def green(n: int) -> tuple[dict[Vec, int], int]:
    """Return G times a common denominator, with G(0)=0. Check all n^3 equations."""

    def orbit(p: Vec) -> Vec:
        a, b, c = sorted(min(t, n - t) for t in p)
        return a, b, c

    keys = list(combinations_with_replacement(range(n // 2 + 1), 3))[1:]
    index = {p: j for j, p in enumerate(keys)}
    rows: list[list[int]] = []
    for p in keys:
        row = [0] * len(keys) + [-1]
        row[index[p]] = 6
        for i, d in product(range(3), (-1, 1)):
            q = orbit(shift(p, i, d, n))
            if q != md.ZERO:
                row[index[q]] -= 1
        rows.append(row)
    x = solve(rows)
    den = math.lcm(*(v.denominator for v in x))
    nums = {p: int(v * den) for p, v in zip(keys, x, strict=True)}
    nums[md.ZERO] = 0
    g = {p: nums[orbit(p)] for p in product(range(n), range(n), range(n))}
    for p, v in g.items():
        lap = 6 * v - sum(g[shift(p, i, d, n)] for i, d in product(range(3), (-1, 1)))
        if lap != den * (n**3 * int(p == md.ZERO) - 1):
            raise ArithmeticError(f"Poisson residual at {p}")
    return g, den * n**3


def field(frame: md.State, labels: ce.Labels) -> tuple[law.Sampler, int]:
    """Convolve the token deposit with G and take forward link differences."""
    n = frame.box // A
    g, den = green(n)
    sources = [(x, y, z, q * w) for p, q in zip(frame.x, labels, strict=True) for (x, y, z), w in law.cloud(p, n) if w]

    @cache
    def phi(p: Vec) -> int:
        x, y, z = p
        return sum(w * g[(x - a) % n, (y - b) % n, (z - c) % n] for a, b, c, w in sources)

    def sample(i: int, x: int, y: int, z: int) -> int:
        p = (x, y, z)
        return phi(p) - phi(shift(p, i, 1, n))

    return sample, den


def single(offset: Vec, sign: int) -> tuple[Vec, Vec]:
    x, y, z = ((N - 1) * A + 256 * v for v in offset)
    p = (x, y, z)
    f = md.State(N * A, (0,), (p,), (md.ZERO,))
    sample, den = field(f, (sign,))
    return law.cic_sum(p, N, sample), law.gather_cic(f, (sign,), sample, denominator=den)[0]


def reference(delta: Vec) -> tuple[F, ...]:
    """Point-source centered Green derivative, interpolated without using law.cloud."""
    g, den = green(N)
    axes: list[tuple[ce.Pair, ce.Pair]] = []
    for x in delta:
        i, u = divmod(x, D)
        axes.append(((i, D - u), (i + 1, u)))
    out = [0, 0, 0]
    for (x, a), (y, b), (z, c) in product(*axes):
        p = x, y, z
        for i in range(3):
            out[i] += a * b * c * (g[shift(p, i, -1, N)] - g[shift(p, i, 1, N)])
    return tuple(F(v, 2 * den * D**3) for v in out)


def pair(delta: Vec, start: Vec = md.ZERO) -> tuple[md.State, law.Sampler, int]:
    a, b, c = (256 * v for v in start)
    p = a, b, c
    a, b, c = (256 * (x + v) for x, v in zip(start, delta, strict=True))
    q = a, b, c
    f = md.State(N * A, (0, 0), (p, q), (md.ZERO, md.ZERO))
    sample, den = field(f, (1, -1))
    return f, sample, den


def squared_error(pos: Vec, ref: tuple[F, ...]) -> F:
    delta = [F(v, C) - r for v, r in zip(pos, ref, strict=True)]
    return sum((v * v for v in delta), F()) / sum((r * r for r in ref), F())


def panel(dest: Path) -> bool:
    ok = True
    worst = 0.0
    minimum = math.inf
    with dest.open("w", newline="") as fp:
        out = csv.writer(fp, delimiter="\t", lineterminator="\n")
        out.writerow(
            "grid ray d axial_subdivisions length_cells plus_P minus_P ref_over_C relative_error attractive ok".split()
        )
        for grid, axes, d in product(("stride", "radius"), (1, 2, 3), range(1, 7)):
            k = 1 if grid == "stride" else axes
            i = math.isqrt((d * D) ** 2 // k)
            u = i + int(4 * (d * D) ** 2 > k * (2 * i + 1) ** 2)
            delta = (u, u if axes >= 2 else 0, u if axes == 3 else 0)
            f, sample, den = pair(delta)
            pos, neg = law.gather_cic(f, (1, -1), sample, denominator=den)
            ref = reference(delta)
            err2 = squared_error(pos, ref)
            attractive = md.dot(pos, delta) > 0 > md.dot(neg, delta)
            passed = (
                attractive
                and pos == tuple(-v for v in neg)
                and ((d < 2 and axes * u**2 < 4 * D**2) or err2 <= F(9, 400))
            )
            ok &= passed
            worst = max(worst, math.sqrt(err2))
            minimum = min(minimum, md.dot(pos, delta) / (C * math.sqrt(md.dot(delta, delta))))
            out.writerow(
                (
                    grid,
                    "xyz"[:axes],
                    d,
                    u,
                    math.sqrt(axes) * u / D,
                    pos,
                    neg,
                    ",".join(map(str, ref)),
                    math.sqrt(err2),
                    attractive,
                    passed,
                )
            )
    print("36 rows, min projection/C", minimum, "max relative error", worst, "pass", ok)
    print("static TSV sha256", hashlib.sha256(dest.read_bytes()).hexdigest())
    return ok


def phase() -> None:
    """Use the legacy formula with a common rational field scale, then round."""
    low, minimum, bad, count = 1.0, 1.0, 0, 0
    example = None
    for x, y, z in product(range(16), (0, 4, 8, 12), (0, 4, 8, 12)):
        start = x * D // 16, y * D // 16, z * D // 16
        f, sample, den = pair((5 * D // 4, 0, 0), start)
        pos, neg = law.gather_cic(f, (1, -1), sample, denominator=den)
        old: list[int] = []
        for p, sign in zip(f.x, (1, -1), strict=True):
            v = sum(
                a * b * sample(0, p[0] // A, j, k)
                for (j, a), (k, b) in product(ce._weights(p[1], N), ce._weights(p[2], N))
            )
            old.append(md.nearest(sign * C * v, R * D**2 * den))
        relative = (old[0] - old[1]) / (2 * C)
        if relative < low:
            low, example = relative, ((x, y, z), old, (pos, neg))
        minimum = min(minimum, min(pos[0], -neg[0]) / C)
        bad += int(relative < 0)
        count += 1
    print(
        "1.25-cell legacy relative repulsions",
        bad,
        "/",
        count,
        "min inward/C",
        low,
        "example (sixteenths, old x, CIC)",
        example,
        "min CIC inward/C",
        minimum,
    )


def translated() -> None:
    """Exploratory phase dependence against the *point* force, outside the registered gate."""
    for axes, d in product((1, 2, 3), range(1, 7)):
        u = d * D
        delta = (u, u if axes > 1 else 0, u if axes > 2 else 0)
        ref = reference(delta)
        errors: list[F] = []
        attractive = 0
        phases = (0, D // 4, D // 2, 3 * D // 4)
        for start in product(phases, phases, phases):
            f, sample, den = pair(delta, start)
            pos, neg = law.gather_cic(f, (1, -1), sample, denominator=den)
            attractive += int(md.dot(pos, delta) > 0 > md.dot(neg, delta))
            errors.append(squared_error(pos, ref))
        print(
            "exploratory",
            "xyz"[:axes],
            d,
            "attractive",
            attractive,
            "point error >15%",
            sum(q > F(9, 400) for q in errors),
            "/64 max",
            math.sqrt(max(errors)),
        )


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, default=Path("rm56_static.tsv"))
    args = parser.parse_args()
    if hashlib.sha256(PLAN.read_bytes()).hexdigest() != REG:
        raise ValueError("registration")
    print("registration", REG, flush=True)
    print("Poisson sites", len(green(N)[0]), "denominator", green(N)[1])
    failures = sum(
        single(p, sign) != (md.ZERO, md.ZERO) for p in product(OFFSETS, OFFSETS, OFFSETS) for sign in (-1, 1)
    )
    print("self failures", failures, "/", 2 * len(OFFSETS) ** 3)
    ok = panel(args.out)
    phase()
    translated()
    print("RM-56 static", "PASS" if not failures and ok else "FAIL")


if __name__ == "__main__":
    main()
