"""KE, PR 151. The strict run compares unmodified frozen outputs.

With PYTHONPATH=src:. run this file with --strict for the registered gate,
or use pytest for regression of the measured differences AND exact checks
under the proposed errata. --native adds the optional zero-tick LP64 check.
"""

from __future__ import annotations

import argparse
import hashlib
import random
from collections import Counter
from collections.abc import Iterator
from functools import cache
from itertools import combinations
from math import isqrt
from pathlib import Path
from typing import NamedTuple

from impl import valence_ref as ref
from impl.valence_ref import C, F, H, M, N, O, Q, R, Graph, Key, Result, Sites, Vec
from simtheory.contracts.reactive_md import carbon, hoco_path, mixed, valence, zeldovich_surfaces

PIN = "88954c74d938b8a1715a48ef837c11ef640b2687cbe2f398d14d462fb2ff40c9"
BOX = 20 * Q
DRAWS = 2048
# Q32 points produced by experiments/valence_benchmark.py relax(27,...)
# at 769fa89. The frozen points avoid a floating optimizer inside the test.
RELAXED: dict[str, tuple[Sites, tuple[Vec, ...]]] = {
    "CH": ((3, 0), ((42949912868, 42949672960, 42949672960), (47759796424, 42949672960, 42949672960))),
    "CH2": (
        (3, 0, 0),
        (
            (42941275909, 42934301587, 42948683665),
            (47611453321, 42949680755, 42949673463),
            (39712636541, 46301740722, 43165410117),
        ),
    ),
    "CH3": (
        (3, 0, 0, 0),
        (
            (42945004304, 42944727981, 42957718505),
            (47535469998, 42949634182, 42949699108),
            (40657647831, 46919487212, 43161919574),
            (40660569758, 38984842450, 43373599747),
        ),
    ),
    "CH4": (
        (3, 0, 0, 0, 0),
        (
            (42949672960, 42949672960, 42949672960),
            (45584998912, 45584998912, 45584998912),
            (45584998912, 40314347008, 40314347008),
            (40314347008, 45584998912, 40314347008),
            (40314347008, 40314347008, 45584998912),
        ),
    ),
    "CH5": (
        (3, 0, 0, 0, 0, 0),
        (
            (42949672960, 42949672960, 43153510327),
            (45649773545, 45649773545, 45654505612),
            (45739846298, 40159499622, 40858802554),
            (40159499622, 45739846298, 40858802554),
            (40249572375, 40249572375, 45654505612),
            (42949672960, 42949672960, 34645962902),
        ),
    ),
    "NH": ((2, 0), ((42957848677, 42949672960, 42949672960), (47408263240, 42949672960, 42949672960))),
    "NH2": (
        (2, 0, 0),
        (
            (43118529256, 43164534651, 42960482818),
            (47415957624, 42708101980, 42937519816),
            (41709918025, 47244967438, 43165764623),
        ),
    ),
    "NH3": (
        (2, 0, 0, 0),
        (
            (43237902095, 43237902095, 42661443825),
            (45406710772, 45406710772, 45647452250),
            (45406710772, 40251893670, 40492635148),
            (40251893670, 45406710772, 40492635148),
        ),
    ),
    "NH4": (
        (2, 0, 0, 0, 0),
        (
            (42949672960, 42949672960, 42949672960),
            (46500912943, 46500912943, 46500912943),
            (46500912943, 39398432977, 39398432977),
            (39398432977, 46500912943, 39398432977),
            (39398432977, 39398432977, 46500912943),
        ),
    ),
    "HCN": (
        (3, 2, 0),
        (
            (43179694104, 42949672960, 42945308774),
            (48131607069, 42949672960, 42949780429),
            (37928559773, 42949672960, 42996879340),
        ),
    ),
    "H2CO": (
        (3, 1, 0, 0),
        (
            (43233158514, 42949602881, 42948747950),
            (47980058861, 42949672985, 42949672842),
            (40314188833, 47072387105, 42949681402),
            (40314235478, 38827028850, 42993539335),
        ),
    ),
    "H2O": (
        (1, 0, 0),
        (
            (42938654972, 42938646498, 42949075617),
            (47103261649, 42936875342, 42948984487),
            (41897911912, 46965332998, 43165707147),
        ),
    ),
    "CO2": (
        (3, 1, 1),
        (
            (42949675156, 42949672960, 42963953452),
            (47931787632, 42949672960, 42942533509),
            (37967556104, 42949672960, 42985482227),
        ),
    ),
}


@cache
def tables() -> ref.Tables:
    # Missing Morse DATA only. Recompile all knots independently.
    return ref.Tables(
        {
            (H, C): ref.Morse("3.643156400", "1.1199", "2858.5", 140, 190),
            (O, C): ref.Morse("11.245021420", "1.128323", "2169.81358", 150, 200),
            (N, C): ref.Morse("7.851834", "1.17182", "2068.59", 150, 200),
            (C, C): ref.Morse("6.359316", "1.24253", "1854.71", 160, 200),
        },
        "12",
    )


class Case(NamedTuple):
    label: str
    sp: Sites
    xyz: tuple[Vec, ...]
    seed: int = 7
    temp: int = 2000


def draws() -> Iterator[Case]:
    rng = random.Random(0x4B45_001A)
    for seq in range(DRAWS):
        s = [C if seq % 2 == 0 else N, H, N if seq % 2 == 0 else C, O]
        s.extend(rng.randrange(4) for _ in range(rng.randrange(6)))
        radius = (120, 165, 235, 430)[(seq // 2) % 4] * Q // 100
        # Give both index orientations, varied distance and periodic images.
        points: list[Vec] = [
            (0, 0, 0),
            (rng.randint(4 * Q // 5, 5 * Q // 3), rng.randint(-Q // 5, Q // 5), rng.randint(-Q // 5, Q // 5)),
        ]
        while len(points) < len(s):
            v = (rng.randint(-radius, radius), rng.randint(-radius, radius), rng.randint(-radius, radius))
            if all(sum((x - y) ** 2 for x, y in zip(v, p)) >= (7 * Q // 10) ** 2 for p in points):
                points.append(v)
        origin = (Q // 8 if seq % 3 == 0 else 10 * Q, rng.randrange(BOX), rng.randrange(BOX))
        order = list(range(len(s)))
        rng.shuffle(order)
        xyz: list[Vec] = []
        for i in order:
            a, b, c = ((x + y) % BOX for x, y in zip(origin, points[i]))
            xyz.append((a, b, c))
        yield Case(
            f"r{seq:04}", tuple(s[i] for i in order), tuple(xyz), rng.getrandbits(60), (2000, 2500, 3000)[seq % 3]
        )


def directed() -> Iterator[Case]:
    for t, cut in ((C, 190), (N, 185)):
        for shift in (-10000, -1, 0, 1):
            r = R(cut * Q, 100) + shift
            yield Case(f"tail{t}.{shift}", (t, H), ((0, 0, 0), (r, 0, 0)))
    yield Case("overlap", (C, H, H), ((0, 0, 0), (0, 0, 0), (Q, 0, 0)))
    yield Case("zero", (C, H), ((0, 0, 0), (0, 0, 0)))
    yield Case("noXH", (C, O, N, O), ((0, 0, 0), (Q, Q // 7, 0), (2 * Q, 0, Q // 9), (0, Q, Q // 5)))
    yield Case("onlyHO", (O, H, O, H), ((0, 0, 0), (Q, 0, 0), (0, 3 * Q // 2, 0), (0, 3 * Q // 2, Q)))
    yield Case("empty", (), ())


def difference(a: Result, b: Result) -> Result:
    out = ref.Sum(len(a.kick))
    out.add(a)
    out.add(b, -1)
    return out.result()


# The production function called "pairs" includes an O-C-O angular term.
# This adapter contributes that inherited term to both comparisons. It
# contains no law 27 order or hydride-dependent input.
def bend(sp: Sites, edges: Graph) -> Result:
    out = ref.Sum(len(sp))
    a0, scale = R(44192422881 * F, 10**9), R(12928893272 * F, 10**9)
    for k, atom in enumerate(sp):
        if atom != C:
            continue
        arms: list[tuple[int, Vec, int, int, int]] = []
        for e, delta in edges.items():
            if k not in e or ref.kind(sp, e) != (O, C):
                continue
            r = isqrt(ref.dot(delta, delta))
            row = tables().row((O, C), r)
            if r and row.a:
                d = delta if k == e[0] else ref.rev(delta)
                t = min(F, R(row.a * F, a0))
                arms.append((sum(e) - k, d, r, M(t, 2 * F - t), M(2 * (F - t), R(row.da * F, a0))))
        for left, right in combinations(arms, 2):
            cosine = max(-F, min(F, R(ref.dot(left[1], right[1]) * F, left[2] * right[2])))
            weight = M(scale, M(left[3], right[3]))
            out.v += M(weight, cosine) << 19
            for (o, u, r, _, dw), (_, v, s, w, _) in ((left, right), (right, left)):
                slope = M(cosine, M(scale, M(dw, w)))
                for axis in range(3):
                    unit = R(u[axis] * F, r)
                    tang = R(v[axis] * F, s) - M(cosine, unit)
                    force = M(slope, unit) + R(Q * M(weight, tang), r)
                    out.push((k, o), axis, R(-force, 4096))
    return out.result()


def inherited(sp: Sites, edges: Graph) -> Result:
    """Law 20 increment only, from the pinned pre-valence path."""
    out = ref.Sum(len(sp))
    if sp.count(O) >= 2 and C in sp:
        owners = set(range(len(sp)))
        out.add(bend(sp, edges))
        if H in sp:
            path = hoco_path._path_evaluate(sp, edges, owners)
            old = carbon._evaluate(sp, edges, owners)
            out.add(Result(path.potential, path.kick))
            out.add(Result(old.potential, old.kick), -1)
    return out.result()


def rounded(star: ref.Star, *, round_hydrides: bool = True) -> Result:
    """POST-FREEZE diagnostic. Gather each derivative at its argument.
    Unlike the registered evaluator, round intermediates per proposed errata.
    No call to production valence, carbon or mixed.
    """
    norm: dict[Key, int] = {}
    share: dict[Key, int] = {}
    base: dict[Key, int] = {}
    state: dict[Key, tuple[int, int, int]] = {}
    for e, row in star.row.items():
        sq = star.square[e]
        gain = F
        if e in star.hydride:
            k, h = star.hydride[e]
            t = star.sites[k]
            psi, dp = ref.penalty(star.p[k] - ref.VAL[t] * F)
            gain, dg = ref.gain(t, star.p[k] - star.w[e])
            sq = star.sumsq(star.arms[h]) + row.a * M(row.a, psi)
            state[e] = psi, dp, dg
        norm[e] = isqrt(sq)
        base[e] = R(F * row.a, norm[e]) if norm[e] else 0
        share[e] = M(gain, base[e])
    factor: dict[Key, int] = {}
    for j, arg in star.row.items():
        f = 2 * share[j]
        for e in star.both[j]:
            if not norm[e]:
                continue
            z = base[e]
            ratio = R(F * arg.a, norm[e])
            if e not in state:
                f -= M(ratio, M(z, z))
                continue
            k, h = star.hydride[e]
            psi, dp, dg = state[e]
            if not round_hydrides:
                # Intermediate comparison. Change only the inherited
                # ordinary-bond arithmetic, holding hydrides frozen.
                a = star.row[e].a
                g = ref.gain(star.sites[k], star.p[k] - star.w[e])[0]
                den = norm[e] * (star.sumsq(star.arms[h]) + a * M(a, psi))
                if j == e:
                    f -= R(g * a**3 * psi, F * den)
                if h in j:
                    f -= R(g * a * a * arg.a, den)
                if k in j:
                    sq = star.sumsq(star.arms[h]) + a * M(a, psi)
                    gain_term = 0 if j == e else 2 * sq * F * dg
                    f += R(
                        a * a * (gain_term - g * a * a * dp) * star.nu[j] * star.dw[j], 2 * den * F**2 * star.alpha[j]
                    )
                continue
            sb = M(share[e], z)
            cube = M(sb, z)
            if h in j:
                f -= M(cube, F + psi) if j == e else M(ratio, sb)
            if k in j:
                rho = M(R(star.row[e].a * F, star.alpha[j]), star.dw[j])
                gain = 0 if e == j else M(dg, M(rho, z))
                f += star.nu[j] * (gain - R(M(cube, M(dp, rho)), 2))
        factor[j] = f
    return ref.project(star, {e: M(row.a, share[e]) for e, row in star.row.items()}, factor, norm)


def sparse(delta: Result) -> str:
    return ",".join(f"{i}{'xyz'[k]}={d}" for i, row in enumerate(delta.kick) for k, d in enumerate(row) if d) or "."


def stats(count: Counter[str], prefix: str, diff: Result) -> None:
    vals = [abs(v) for row in diff.kick for v in row]
    v = abs(diff.potential)
    j = max(vals, default=0)
    count[prefix + "V"] += int(bool(v))
    count[prefix + "J"] += int(bool(j))
    count[prefix + "any"] += int(bool(j or v))
    count[prefix + "components"] += sum(bool(t) for t in vals)
    count[prefix + "maxV"] = max(count[prefix + "maxV"], v)
    count[prefix + "maxJ"] = max(count[prefix + "maxJ"], j)


def compare(case: Case, count: Counter[str], native: bool) -> str:
    name, sp, xyz, seed, temp = case
    data = tables()
    edges = ref.graph(sp, xyz, BOX)
    assert edges == mixed.neighbours(BOX, xyz), name
    active, closed, marks = ref.split(sp, edges, seed, temp)
    assert tuple(marks.get(i, -1) for i in range(len(sp))) == mixed.marks(sp, seed, temp), name
    count["frames"] += 1
    count["axes"] += 3 * len(sp)
    count["closedNO"] += len(closed)
    count["seams"] += int(any(any(abs(x - y) > BOX // 2 for x, y in zip(xyz[i], xyz[j])) for i, j in edges))
    star = ref.Star(sp, active, data)
    count["excess"] += int(any(star.p[k] > ref.VAL[t] * F for k, t in enumerate(sp) if t in ref.VAL))
    count["CH"] += sum(sp[k] == C and star.row[e].a > 0 for e, (k, _) in star.hydride.items())
    count["NH"] += sum(sp[k] == N and star.row[e].a > 0 for e, (k, _) in star.hydride.items())

    # The registered pair and frame comparisons. Include identical O-C-O
    # bending in the pair boundary because valence.pairs returns it too.
    raw = ref.pairs(sp, active, data)
    pair = ref.Sum(len(sp))
    pair.add(raw)
    pair.add(bend(sp, active))
    a = valence.pairs(sp, active, set(range(len(sp))))
    got = Result(a.potential, a.kick, a.bonds)
    original = ref.evaluate(sp, edges, data, inherited, seed=seed, temp=temp)
    native_frame = valence.Frame(BOX, sp, xyz, ((0, 0, 0),) * len(sp), seed=seed, temperature=temp)
    b = native_frame.forces()
    full = Result(b.potential, b.kick, b.bonds)
    assert raw.bonds == got.bonds == original.bonds == full.bonds, name
    for value in (raw, got, original, full):
        assert type(value.potential) is int and all(type(x) is int for row in value.kick for x in row)
        assert len(value.kick) == len(sp)
        assert all(sum(axis) == 0 for axis in zip(*value.kick)), name
    dp = difference(got, pair.result())
    df = difference(full, original)
    stats(count, "pair", dp)
    stats(count, "full", df)
    count["different"] += int(any((dp.potential, df.potential, sparse(dp) != ".", sparse(df) != ".")))

    # Secondary hypotheses, kept separate from the original differences.
    ho = {e: d for e, d in active.items() if ref.kind(sp, e)[1] <= O}
    final = rounded(star)
    corr = difference(final, raw)
    interim = rounded(star, round_hydrides=False)
    hydride = difference(final, interim)
    assert hydride.potential == 0, name
    stats(count, "hydride", hydride)
    stats(count, "ordinary", difference(interim, raw))
    sub = difference(rounded(ref.Star(sp, ho, data)), ref.pairs(sp, ho, data))
    stats(count, "sub", sub)
    assert dp == corr, (name, dp, corr)
    assert df == difference(corr, sub), (name, df, difference(corr, sub))
    if not any(star.row[e].a for e in star.hydride):
        assert b == mixed.evaluate(sp, edges, seed=seed, temperature=temp), name
    if native:
        from simtheory import mixed_native

        # Zero momentum makes the driver's checked wire energy proportional to V.
        _, ev, _, _ = mixed_native.advance(native_frame, 0)
        assert (ev.potential, ev.kick) == (full.potential, full.kick), name
        count["native"] += 1
    return f"{name}\t{dp.potential}\t{sparse(dp)}\t{df.potential}\t{sparse(df)}\t{sparse(hydride)}"


def run(native: bool = False) -> tuple[str, int]:
    assert hashlib.sha256(Path(ref.__file__).read_bytes()).hexdigest() == PIN
    for kind, knots in tables().rows.items():
        t = carbon.KINDS[kind[0]][kind[1]]
        assert knots == carbon.table(t), kind
        assert tables().alpha[kind] == valence.alpha(t), kind
    for sheet in (2, 4):
        assert ref.height(sheet, tables()) == zeldovich_surfaces.height(sheet)
    rows = ["case\tpair_dV\tpair_dJ\tfull_dV\tfull_dJ\thydride_dJ"]
    failures = 0
    for group, cases in (
        ("relaxed", [Case(n, *p) for n, p in RELAXED.items()]),
        ("random", list(draws())),
        ("directed", list(directed())),
    ):
        count: Counter[str] = Counter()
        for case in cases:
            rows.append(compare(case, count, native and group != "directed"))
        print(group, dict(sorted(count.items())))
        failures += count["different"]
    assert len(RELAXED) == 13 and len(rows) == 1 + 13 + DRAWS + len(list(directed()))
    return "\n".join(rows) + "\n", failures


def test_valence_differential() -> None:
    # Verify every post-errata prediction and pin all signed discrepancies.
    report, failures = run()
    assert failures == EXPECTED_COUNT
    primary = "".join(row.rsplit("\t", 1)[0] + "\n" for row in report.splitlines())
    assert hashlib.sha256(primary.encode()).hexdigest() == EXPECTED_SHA


EXPECTED_COUNT = 1358
EXPECTED_SHA = "4a6ae0dfa92e571ea05cf5f33af5d9fa902293ad5c5b2753c844b59d43100686"


def test_extra_hydrogen_cut() -> None:
    """Post hoc witnesses: a missing census edge does not imply zero energy."""
    for name, direction, radius, delta in (
        ("CH4", (-1, -1, -1), 1830, -11637126325600256),
        ("NH3", (-1, -1, 1), 1762, -16228808743976960),
    ):
        sp, x = RELAXED[name]
        samples: dict[int, Result] = {}
        for r in (1150, radius, 3000):
            offset = isqrt((r * Q) ** 2 // 3000000)
            a, b, c = (u + s * offset for u, s in zip(x[0], direction))
            edges = ref.graph((*sp, H), (*x, (a, b, c)), BOX)
            prod = valence.evaluate((*sp, H), edges, seed=7)
            samples[r] = ref.evaluate((*sp, H), edges, tables(), inherited, seed=7)
            # Test both the low point of the cut and the separated limit.
            if r != 1150:
                assert prod.potential == samples[r].potential
                assert prod.kick == samples[r].kick
                assert prod.bonds == samples[r].bonds
        assert samples[1150].potential > samples[3000].potential
        assert samples[radius].bonds == samples[3000].bonds
        assert samples[radius].potential - samples[3000].potential == delta < 0


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--native", action="store_true")
    parser.add_argument("--strict", action="store_true")
    parser.add_argument("--tsv", type=Path)
    args = parser.parse_args()
    report, n = run(args.native)
    if args.tsv:
        args.tsv.write_bytes(report.encode())
    print(f"strict gate {'FAIL' if n else 'PASS'}: {n} differing cases")
    print("delta SHA-256", hashlib.sha256(report.encode()).hexdigest())
    if args.strict and n:
        raise SystemExit(1)
