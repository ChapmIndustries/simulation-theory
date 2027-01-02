"""Cross-check RM-41, RM-44 and RM-46 on the RM-47 law pair.

Run with PYTHONPATH=src:. python tests/rm47_replay.py --help.
Only parity and production require the optional mixed kernel. Each adapter
is scoped to one single-threaded worker, with no changes to frozen runners.
"""

from __future__ import annotations

import argparse
import math
from collections import Counter
from collections.abc import Iterator
from concurrent.futures import ProcessPoolExecutor
from contextlib import contextmanager
from fractions import Fraction
from hashlib import sha256
from pathlib import Path
from types import ModuleType
from unittest.mock import patch

from experiments import rm41_methane as lb, rm44 as ma, rm46_methane_path as me
from simtheory.contracts import reactive_bend as b, reactive_subcycle as sub
from simtheory.contracts.reactive_md import abstraction as ab, bond_order as bo, carbon, mixed, valence

PREFIX = "2027-01-01_rm47"
RUNS = Path(__file__).resolve().parents[1] / "runs"
REG = "e10e32208f3b86ac5cbe04c5f1692821a67a53d3f30defe70f5c0092dcd0c756"
MODEL = "513ed39a59d775b7268caf701fb980c03be7f67d0f9637aef607f577a289ca84"
MODELS = {28: bo, 29: ab}
Q, U, F = b.Q, b.U, carbon.F
Key = tuple[int, int, int, int]


def check() -> None:
    lb.check()
    ma.verify()
    me.check()
    for path, digest in ((RUNS / f"{PREFIX}_REGISTRATION.md", REG), (Path(ab.__file__), MODEL)):
        if sha256(path.read_bytes().replace(b"\r\n", b"\n")).hexdigest() != digest:
            raise ValueError(f"pin mismatch {path}")


def save(dest: Path, label: str, header: str, rows: list[str]) -> None:
    dest.mkdir(exist_ok=True, parents=True)
    path = dest / f"{PREFIX}_{label}.tsv"
    path.write_bytes(("\n".join([header, *rows]) + "\n").encode())
    print(path.name, len(rows), sha256(path.read_bytes()).hexdigest(), flush=True)


def panel(dest: Path) -> None:
    errors: list[Fraction] = []
    table: list[str] = []
    for name, m in {**ma.PANEL, **ma.CONTROLS}.items():
        ends = ma.solve(m, ab.evaluate)
        win = ma.winner(ends)
        table.extend("\t".join(ma.row(29, name, m, e, e is win)) for e in ends)
        print(name, sum(e.status == "retained" for e in ends), ma.fmt(win.binding) if win else "-")
        if win and name in ma.PANEL:
            ref = m.energies()[1]
            errors.append(100 * (win.binding - ref) / ref)
    mean, worst, passed = ma.score(errors, len(ma.PANEL))
    print(len(errors), ma.fmt(mean), ma.fmt(worst), lb.result(passed))
    save(dest, "panel", "\t".join(ma.HEADER), table)


def launch(law: int, j: int, l: int, i: int) -> tuple[mixed.Frame, float, float, float]:
    f, impact, inc, speed = original_launch(j, l, i)
    child = MODELS[law].Frame(f.box, f.species, f.x, f.p, seed=f.seed, temperature=f.temperature)
    if child.forces() != f.forces():
        raise ArithmeticError("isolated reactant mismatch")
    return child, impact, inc, speed


original_launch = lb.launch


def parity() -> None:
    from simtheory import mixed_native as mb

    for law in MODELS:
        for j, c in enumerate(me.CHANNELS):
            f, _, _, speed = launch(law, j, 1, 95047)
            later = f
            stop = round(3.5 / (speed * lb.qct.DT))
            while later.tick < stop:
                later = mb.advance(later, min(lb.STEP, stop - later.tick))[0]
            for start in (f, later):
                end, ev, raw, _ = mb.advance(start, 64)
                py = start
                for k in range(65):
                    if k:
                        py = py.step()
                    if int.from_bytes(raw[k * 32 : k * 32 + 16], "little", signed=True) != py.energy() * carbon.DEN:
                        raise ArithmeticError("trajectory energy")
                if py != end or ev != py.forces():
                    raise ArithmeticError("trajectory endpoint")
            # Exercise shared contacts and the single-CO branch, including
            # its taper, even on channels where very few trajectories react.
            for r, s in ((1060, 1594), (1079, 1315), (1069, 1530), (1621, 1422), (1230, 1120)):
                for angle in (0, 73, 104):
                    pos = me.points(c, me.Image(me.tick(r), me.tick(s), me.tick(1063)), angle, me.tick(1467))
                    trial = MODELS[law].Frame(f.box, f.species, pos, (b.ZERO,) * len(pos))
                    mb.advance(trial, 0)
            print(law, c.name, "parity", stop, end.root(), flush=True)


def keys(w: int) -> list[Key]:
    return [
        (law, j, l, 50000 + w * (lb.SIZE[j][l] // 4) + k)
        for k in range(192)
        for j in range(3)
        for l in range(3)
        if k < lb.SIZE[j][l] // 4
        for law in MODELS
    ]


def trial(key: Key) -> str:
    law, j, l, i = key
    with patch.object(lb, "launch", lambda *args: launch(law, *args)):
        row = lb.trajectory(j, l, i)
    return f"{law}\t" + row.line()


def production(raw: Path, workers: int, count: int) -> None:
    if not 1 <= count <= 20:
        raise ValueError("quarter waves")
    raw.mkdir()
    start = lb.cpu()
    from simtheory import mixed_native as mb

    for t in lb.TEMPS:
        lb.envelope(t)
    mb.library()
    worst = 0.0
    for w in range(count):
        if lb.cpu() - start + 1.3 * worst > 11200:
            break
        before = lb.cpu()
        # Closing the pool exposes all child CPU to getrusage.
        with ProcessPoolExecutor(workers) as pool:
            rows: list[str] = []
            for row in pool.map(trial, keys(w), chunksize=2):
                rows.append(row)
                if len(rows) % 304 == 0:
                    print("subwave", w, "rows", len(rows), flush=True)
            data = "".join(rows).encode()
        (raw / f"q{w:02}.tsv").write_bytes(data)
        cost = lb.cpu() - before
        worst = max(worst, cost)
        print(w, sha256(data).hexdigest(), f"{cost:.3f}", f"{lb.cpu() - start:.3f}", flush=True)


ETH = (carbon.C, b.H, b.H, b.H, carbon.C, b.H, b.H, b.H)
ETH_BONDS = {(0, 1), (0, 2), (0, 3), (0, 4), (4, 5), (4, 6), (4, 7)}


def ethane(c: me.Channel, r: int, s: int, w: int, cc: int) -> sub.Vecs:
    """Replace the +y tetrahedral spectator by a staggered methyl group."""
    methane = me.points(c, me.Image(r, s, w))
    origin, h, _, u, v = methane[:5]
    other = me.points(c, me.Image(r, s, cc))[2]
    mirrored = tuple(
        sub.vector(*(a + z - d for a, z, d in zip(origin, other, p, strict=True)))
        for p in ((origin[0] + w, origin[1], origin[2]), u, v)
    )
    return (origin, h, u, v, other, *mirrored, *methane[5:])


def eth_eval(sp: tuple[int, ...], xyz: sub.Vecs) -> b.Evaluation:
    return ab.evaluate(sp, mixed.neighbours(me.BOX, xyz))


def geometry() -> tuple[int, int]:
    def e(w: int, cc: int) -> int:
        return eth_eval(ETH, ethane(me.CHANNELS[1], w, 3 * Q, w, cc)[:8]).potential

    w, cc = me.tick(1063), me.tick(1520)
    for _ in range(6):
        old = w, cc

        def along_ch(t: int, fixed: int = cc) -> int:
            return e(t, fixed)

        w = me.minimum(along_ch, me.tick(980), me.tick(1200))

        def along_cc(t: int, fixed: int = w) -> int:
            return e(fixed, t)

        cc = me.minimum(along_cc, me.tick(1200), me.tick(1650))
        if old == (w, cc):
            break
    return w, cc


def eth_endpoint(c: me.Channel, xyz: sub.Vecs, product: bool) -> int:
    sp = ETH + c.reagent
    graph = mixed.neighbours(me.BOX, xyz)
    left = set(range(8)) - ({1} if product else set())
    want = ETH_BONDS | ({(8, 9)} if c.name == "OH" else set())
    if product:
        want = (want - {(0, 1)}) | {(1, 8)}
    full = ab.evaluate(sp, graph)
    split = 0
    for group in (sorted(left), sorted(set(range(len(sp))) - left)):
        split += eth_eval(tuple(sp[i] for i in group), tuple(xyz[i] for i in group)).potential
    if set(full.bonds) != want or split != full.potential or any((i in left) != (j in left) for i, j in graph):
        raise ArithmeticError("ethyl fragment check")
    return full.potential


def holdout(c: me.Channel) -> str:
    ref = {"OH": 3.69, "H": 11.83}[c.name]
    w, cc = geometry()

    def energy(p: me.Image) -> int:
        return eth_eval(ETH + c.reagent, ethane(c, p.r, p.s, w, cc)).potential

    start, end = me.Image(w, 3 * Q, w), me.Image(3 * Q, c.product_s, w)
    zero = eth_endpoint(c, ethane(c, start.r, start.s, w, cc), False)
    prod = eth_endpoint(c, ethane(c, end.r, end.s, w, cc), True)
    bottom = 70 if c.name == "H" else 90

    def point(i: int, j: int) -> me.Image:
        return me.Image(me.tick(10 * i), me.tick(10 * j), w)

    grid = {(i, j): energy(point(i, j)) for i in range(104, 201) for j in range(bottom, 191)}
    rough, _ = me.solve(grid, (106, 190), (200, 74 if bottom == 70 else 98), 2)
    fine, nodes = me.solve(grid, (106, 190), (200, 74 if bottom == 70 else 97))
    path = [start]
    for anchor in [*(point(*node) for node in nodes), end]:
        path.extend(me.join(path[-1], anchor, Q // 1000))
    energies = [energy(pt) for pt in path]
    i = max(range(len(path)), key=energies.__getitem__)
    peak = path[i]
    if energies[0] != zero or energies[-1] != prod:
        raise ArithmeticError("endpoints")
    digest = sha256("".join(f"{pt.r}\t{pt.s}\t{e}\n" for pt, e in zip(path, energies, strict=True)).encode())
    scores = [(v - zero) / U * me.KCAL for v in (rough, fine, max(energies), min(energies), prod)]
    error = scores[2] - ref
    return "\t".join(
        map(
            str,
            (
                c.name,
                w,
                cc,
                zero,
                len(path),
                i,
                peak.r,
                peak.s,
                *scores,
                ref,
                error,
                lb.result(abs(error) <= 3),
                digest.hexdigest(),
            ),
        )
    )


def ethyl(dest: Path) -> None:
    with ProcessPoolExecutor(2) as pool:
        rows = list(pool.map(holdout, me.CHANNELS[:2]))
    print(*rows, sep="\n")
    save(
        dest,
        "holdouts",
        "X w_Q CC_Q zero_U n peak_i CH_Q HX_Q coarse fine peak min product ref error result path_sha256".replace(
            " ", "\t"
        ),
        rows,
    )


@contextmanager
def surface(model: ModuleType) -> Iterator[None]:
    """Run the unchanged path search with its local evaluator rebound."""

    def reset() -> None:
        me.methane.cache_clear()
        me.relax.cache_clear()
        me.entry.cache_clear()

    reset()
    try:
        with patch.object(me, "valence", model):
            yield
    finally:
        reset()


def diagnose(c: me.Channel, pt: me.Image, zero: int) -> list[float]:
    """Partition the nonadditive energy at a law-28 entrance configuration.

    Cross-fragment contact is only via H*. The H/O substitution adds
    exactly the same amount to the isolated H*X and the whole graph.
    Check the resulting two-star explanation in integer units.
    """
    xyz = me.points(c, pt)
    sp = me.CH4 + c.reagent
    graph = mixed.neighbours(me.BOX, xyz)
    rows = {e: carbon.radial(carbon.KINDS[sp[e[0]]][sp[e[1]]], math.isqrt(b.dot(d, d)))[1] for e, d in graph.items()}
    a = rows[0, 1]
    x = rows[1, 5]
    full = [valence.fullness(b.nearest(rows[0, k] * F, valence.alpha(carbon.CH)))[0] for k in range(1, 5)]
    used = sum(full)
    psi = valence.ramp(used - 4 * F)[0]
    gain = valence.bonus(carbon.C, used - full[0])[0]
    n = math.isqrt(a * a + x * x)
    mul = carbon._mul
    loss_ch = mul(a, gain) - mul(a, mul(gain, b.nearest(a * F, n)))
    spectator = rows.get((5, 6), 0)
    n1 = math.isqrt(x * x + spectator * spectator)
    n2 = math.isqrt(x * x + spectator * spectator + a * a)
    loss_hx = mul(x, b.nearest(x * F, n1)) - mul(x, b.nearest(x * F, n2))
    stretch, assoc, rest = me.components(c, pt, zero)
    if rest != (loss_ch + loss_hx) << 19 or used != 4 * F or psi or gain != F + valence.BETA[carbon.C]:
        raise ArithmeticError("incomplete star explanation")
    return [
        used / F,
        psi / F,
        gain / F,
        stretch / U * me.KCAL,
        assoc / U * me.KCAL,
        loss_ch / F * me.KCAL,
        loss_hx / F * me.KCAL,
        rest / U * me.KCAL,
    ]


def calibrate(c: me.Channel, trace: list[str]) -> int:
    """Nearest meV by peak error on frozen law-28 entry, then rescan."""
    data: list[tuple[float, float]] = []
    for line in trace:
        fields = line.split("\t")
        if fields[2] != "entry":
            continue
        y = bo._contact((1, 5), int(c.name != "H"), int(fields[4])).x / F
        shape = y if c.name == "OH" else 256 / 27 * y**3 * (1 - y)
        data.append((float(fields[-1]), me.KCAL * shape / 1000))

    def diff(m: int) -> float:
        return max(v + m * w for v, w in data) - c.reference

    lo, hi = -5000, 5000
    while lo + 1 < hi:
        mid = (lo + hi) // 2
        if diff(mid) < 0:
            lo = mid
        else:
            hi = mid
    return min((lo, hi), key=lambda m: abs(diff(m)))


def methane_path(key: tuple[int, me.Channel]) -> tuple[str, str]:
    law, c = key
    with surface(MODELS[law]):
        # Only path data are used. RM-46's old rate prediction is discarded.
        result = me.run(c, me.read_rates()[c.name])
        fields = result.summary.split("\t")
        trace = result.path
        digest = sha256(("\n".join(trace) + "\n").encode()).hexdigest()
        top = me.Image(*map(int, trace[int(fields[2])].split("\t")[3:6]))
        coords = [str(v) for v in top]
        diag = ""
        if law == 28:
            values = diagnose(c, top, int(fields[3]))
            fitted = calibrate(c, trace)
            if fitted != ab.MEV[{"H": 0, "O": 1, "OH": 2}[c.name]]:
                raise ArithmeticError("fit")
            diag = "\t".join([c.name, *map(str, values), str(fitted)])
        delta = ab._shared(me.CH4 + c.reagent, mixed.neighbours(me.BOX, me.points(c, top))).x
        extra = delta / F * me.KCAL if law == 29 else 0.0
        return "\t".join(
            [
                str(law),
                *fields[:4],
                *coords,
                *fields[4:7],
                *fields[11:17],
                str(c.reference),
                f"{float(fields[13]) - c.reference:.9f}",
                str(extra),
                digest,
            ]
        ), diag


def paths(dest: Path, workers: int) -> None:
    records: list[str] = []
    split: list[str] = []
    with ProcessPoolExecutor(workers) as pool:
        for law in MODELS:
            for row, diag in pool.map(methane_path, [(law, c) for c in me.CHANNELS]):
                records.append(row)
                if diag:
                    split.append(diag)
                print(row, flush=True)
    save(
        dest,
        "barriers",
        (
            "law X n peak_i zero_U r_Q s_Q w_Q CH_A HX_A spectator_A coarse fine peak exit_max "
            "min product ref error added_at_peak trace_sha256"
        ).replace(" ", "\t"),
        records,
    )
    save(
        dest,
        "terms",
        ("X used psi gain distortion association CH_loss HX_loss nonadditive fitted_meV").replace(" ", "\t"),
        split,
    )


def probes(dest: Path) -> None:
    """Evaluate RM-46 diagnostics from saved integer peak coordinates."""
    data = (dest / f"{PREFIX}_barriers.tsv").read_text().splitlines()[1:]
    lines: list[str] = []
    for line in data:
        tag, name, _, _, zero, r, s, w, *_ = line.split("\t")
        c = next(m for m in me.CHANNELS if m.name == name)
        with surface(MODELS[int(tag)]):
            pt = me.Image(int(r), int(s), int(w))
            lines.extend(tag + "\t" + row for row in me.probe(c, pt, int(zero)))
    save(dest, "probes", "law X probe CH_A HX_A w_A angle_deg arm_A height change".replace(" ", "\t"), lines)


def read_wave(path: Path, wave: int) -> dict[Key, lb.Row]:
    rows: dict[Key, lb.Row] = {}
    for line, key in zip(path.read_text().splitlines(), keys(wave), strict=True):
        tag, jj, ll, ii, seed, impact, inc, fate, ticks, peak, root = line.split("\t")
        law, j, l, i = key
        if (int(tag), int(jj), int(ll), int(ii)) != key or lb.address(j, l, i) != int(seed):
            raise ValueError("trajectory identity")
        if fate not in {"span", "timeout", "back", "hit"} or not 0 <= float(impact) <= lb.DISK[j]:
            raise ValueError("trajectory outcome")
        if int(ticks) <= 0 or int(ticks) % lb.STEP or len(bytes.fromhex(root)) != 32 or int(peak) < 0:
            raise ValueError("invalid wire summary")
        row = lb.Row(j, l, i, float(impact), float(inc), fate, int(ticks), int(peak), root)
        if f"{law}\t" + row.line().rstrip("\n") != line:
            raise ValueError("noncanonical record")
        if law == 29:
            control = rows[28, j, l, i]
            if (impact, inc) != tuple(f"{v:.12g}" for v in (control.impact, control.inc)):
                raise ValueError("different draws")
        rows[key] = row
    return rows


def gate(rate_ratio: float, ea: float | None, ref: float) -> tuple[bool, bool]:
    return 1 / 3 <= rate_ratio <= 3, ea is not None and abs(ea - ref) <= 0.30 * ref


def analyze(raw: Path, dest: Path) -> None:
    paths = sorted(raw.glob("q*.tsv"))
    if not 1 <= len(paths) <= 20:
        raise ValueError("quarter waves")
    digest = sha256()
    waves: list[str] = []
    rates: list[str] = []
    scores: list[str] = []
    all_rows: dict[Key, lb.Row] = {}
    for w, path in enumerate(paths):
        if path.name != f"q{w:02}.tsv":
            raise ValueError("subwave order")
        data = path.read_bytes()
        digest.update(data)
        rows = read_wave(path, w)
        all_rows.update(rows)
        waves.append(f"{w}\t{len(rows)}\t{sum(x.ticks for x in rows.values())}\t{sha256(data).hexdigest()}")
    print("raw", len(all_rows), "ticks", sum(x.ticks for x in all_rows.values()), digest.hexdigest())
    for law in MODELS:
        for j, name in enumerate(lb.NAMES):
            ks: list[float] = []
            refs = [lb.reference(j, t) for t in lb.TEMPS]
            for l, t in enumerate(lb.TEMPS):
                cell = [r for (a, d, e, _), r in all_rows.items() if (a, d, e) == (law, j, l)]
                n = len(cell)
                hits = sum(r.fate == "hit" for r in cell)
                span = sum(r.fate == "span" for r in cell)
                timeout = sum(r.fate == "timeout" for r in cell)
                both = sum(r.fate == "hit" and all_rows[57 - law, j, l, r.i].fate == "hit" for r in cell)
                tail = [r for r in cell if r.impact >= lb.DISK[j] - 0.5]
                lo, hi, upper = lb.interval(n, hits)
                factor = lb.scale(j, t)
                k = factor * hits / n
                ks.append(k)
                expect = refs[l] / factor
                peak = max(r.peak for r in cell)
                stats = (
                    law,
                    name,
                    t,
                    n,
                    hits,
                    n - hits - span - timeout,
                    span,
                    timeout,
                    both,
                    len(tail),
                    sum(r.fate == "hit" for r in tail),
                    sum(r.ticks for r in cell),
                    sum(100 * r.peak > carbon.DEN for r in cell),
                )
                vals = (
                    peak / carbon.DEN,
                    factor,
                    refs[l],
                    k,
                    k / refs[l],
                    factor * lo,
                    factor * hi,
                    None if upper is None else factor * upper,
                    factor * (hits + span + timeout) / n,
                    n * expect,
                    math.exp(n * math.log1p(-expect)),
                )
                rates.append("\t".join([*map(str, stats), *map(lb.fmt, vals)]))
            ea, ref = lb.activation(ks), lb.activation(refs)
            if ref is None:
                raise ArithmeticError("Baulch")
            ratio = ks[1] / refs[1]
            g, h = gate(ratio, ea, ref)
            scores.append(
                "\t".join(
                    [
                        str(law),
                        name,
                        lb.fmt(ratio),
                        lb.result(g),
                        lb.fmt(ea),
                        lb.fmt(ref),
                        lb.fmt(None if ea is None else ea / ref - 1),
                        lb.result(h),
                        lb.result(g and h),
                    ]
                )
            )
    print(*scores, sep="\n")
    # Descriptive paired outcomes, outside the preregistered decisions.
    cells = Counter(
        (lb.NAMES[j], lb.TEMPS[l], r.fate, all_rows[29, j, l, i].fate)
        for (a, j, l, i), r in all_rows.items()
        if a == 28
    )
    pairs = ["\t".join(map(str, (*key, n))) for key, n in sorted(cells.items())]
    save(dest, "pairs", "X\tK\tfate28\tfate29\tn", pairs)
    save(dest, "waves", "subwave rows ticks raw_sha256".replace(" ", "\t"), waves)
    save(
        dest,
        "rates",
        (
            "law X K n hits back span timeout paired_hits tail_n tail_hits ticks drift_gt_0.01 "
            "peak_eV scale k_ref k ratio wilson_lo wilson_hi zero_upper95 all_unresolved_k expected_hits_ref "
            "prob_zero_ref"
        ).replace(" ", "\t"),
        rates,
    )
    save(
        dest,
        "scores",
        ("law X ratio1500 rate Ea_kJmol ref_kJmol signed_relative_error slope joint").replace(" ", "\t"),
        scores,
    )


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mode", choices=("panel", "paths", "holdouts", "parity", "run", "analyze"))
    parser.add_argument("--out", type=Path, default=RUNS)
    parser.add_argument("--raw", type=Path, default=Path("../raw"))
    parser.add_argument("--workers", type=int, default=9)
    parser.add_argument("--subwaves", type=int, default=20)
    args = parser.parse_args()
    check()
    print("registration", REG, "candidate", MODEL, flush=True)
    if args.mode == "panel":
        panel(args.out)
    elif args.mode == "paths":
        paths(args.out, min(args.workers, 3))
        probes(args.out)
    elif args.mode == "holdouts":
        ethyl(args.out)
    elif args.mode == "parity":
        parity()
    elif args.mode == "run":
        production(args.raw, args.workers, args.subwaves)
    else:
        analyze(args.raw, args.out)


if __name__ == "__main__":
    main()
