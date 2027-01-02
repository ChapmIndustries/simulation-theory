"""Replay RM-48 from the repository root with PYTHONPATH=src:. python tests/rm48_replay.py MODE."""

from __future__ import annotations

import argparse
import csv
import math
from fractions import Fraction
from hashlib import sha256
from pathlib import Path
from types import ModuleType

import rm47_replay as replay
from experiments import rm44 as ma, rm46_methane_path as me
from simtheory.contracts import reactive_bend as b, reactive_subcycle as sub
from simtheory.contracts.reactive_md import abstraction, bond_order, carbon, co_entry, hoco_path, mixed, valence

RUNS = Path(__file__).resolve().parents[1] / "runs"
PREFIX = "2027-01-02_rm48"
MODEL = "6b103bd99debd8d5f871f31686fa5f590e4fa0b9925f75f73659c8724fd9e61b"
REG = "3d147c6f67fb4a08b89a211702e2362ac5262bd999d2981b773311c8c94f07ef"
Q, U = b.Q, b.U
KCAL = Fraction("96.48533212331") / Fraction("4.184")
CM = Fraction("0.0001239841984332")


def xyz(*points: tuple[float, float]) -> sub.Vecs:
    return tuple((ma.BOX // 2 + round(x * Q), ma.BOX // 2 + round(y * Q), ma.BOX // 2) for x, y in points)


def trans(rounded: bool = False) -> sub.Vecs:
    r, s, h, c, d = (p / 10**8 for p in hoco_path.PATH_PARAMS[:5])
    if rounded:
        r, s, h, c, d = 1.18, 1.34, 0.96, math.cos(math.radians(127)), -math.cos(math.radians(108))
    return xyz((0, 0), (r * c, r * math.sqrt(1 - c * c)), (s, 0), (s + h * d, -h * math.sqrt(1 - d * d)))


def search(model: ModuleType, kinds: str) -> ma.Search:
    return ma.Search(tuple(map("HONC".index, kinds)), model.evaluate)


def relax(model: ModuleType, kinds: str, x: sub.Vecs) -> tuple[sub.Vecs, b.Evaluation, Fraction]:
    solver = search(model, kinds)
    y, ev, n, stop = solver.descend(x)
    grad = solver.residual(y)
    print(kinds, stop, n, f"residual={float(grad):.7f} eV/A", ev.bonds, "Q59", ev.potential, "Q32", y)
    return y, ev, grad


def inherited(kinds: str, x: sub.Vecs) -> int:
    sp = tuple(map("HONC".index, kinds))
    graph = mixed.neighbours(ma.BOX, x)
    owners = set(range(len(sp)))
    return hoco_path._path_evaluate(sp, graph, owners).potential - carbon._evaluate(sp, graph, owners).potential


def signed(x: sub.Vecs, i: int) -> int:
    a, p, z = x[0], x[2], x[i]
    return (p[0] - a[0]) * (z[1] - a[1]) - (p[1] - a[1]) * (z[0] - a[0])


def hoco(model: ModuleType, co: int) -> bool:
    oh = relax(model, "OH", xyz((0, 0), (0.96966, 0)))[1].potential
    co2 = relax(model, "COO", xyz((0, 0), (-1.16, 0), (1.16, 0)))[1].potential
    opt = search(model, "COOH")
    passed = False
    for rounded in (False, True):
        start = trans(rounded)
        at = opt.at(start)
        peak = max(math.sqrt(b.dot(p, p)) for p in at.kick) / ma.FORCE
        largest = max(abs(v) for p in at.kick for v in p) / ma.FORCE
        graph = mixed.neighbours(ma.BOX, start)
        diff = bond_order.pairs(opt.sp, graph).potential - valence.pairs(opt.sp, graph, set(range(4))).potential
        print(
            "Li rounded" if rounded else "PATH",
            f"V28pair-V27pair={diff / U:.7f} inherited={inherited('COOH', start) / U:.7f} eV",
            f"max_norm={peak:.7f} max_component={largest:.7f} eV/A",
        )
        print("full minus BO pairs", (at.potential - bond_order.pairs(opt.sp, graph).potential) / U, "eV")
        end, ev, grad = relax(model, "COOH", start)
        depth = Fraction(co + oh - ev.potential, U) * KCAL
        print(
            f"law {model.LAW} trans depth CO+OH {float(depth):.7f} H+CO2 {float(Fraction(co2 - ev.potential, U) * KCAL):.7f} kcal/mol",
            f"inherited={inherited('COOH', end) / U:.7f} eV",
        )
        if not rounded:
            passed = (
                abs(depth - Fraction("29.59")) <= 5
                and grad <= Fraction(1, 500)
                and signed(end, 1) * signed(end, 3) < 0
                and ev.bonds == ((0, 1), (0, 2), (2, 3))
            )
    acid = trans(True) + xyz((-0.55, -0.953))
    final = relax(model, "COOHH", acid)[0]
    for point in (acid, final):
        solver = search(model, "COOHH")
        graph = mixed.neighbours(ma.BOX, point)
        ref = abstraction.evaluate(solver.sp, graph, seed=7)
        ev = solver.at(point)
        print(f"full minus BO pairs {(ev.potential - bond_order.pairs(solver.sp, graph).potential) / U:.7f} eV")
        if model is co_entry:
            residual = ev.potential - ref.potential + inherited("COOHH", point)
            print("HCOOH residual versus law 29 minus chain+motif (Q59)", residual)
            if point is acid:
                passed = passed and residual == 0 and (0, 4) in ev.bonds
        print(f"HCOOH law {model.LAW} unscreened chain+motif {inherited('COOHH', point) / U:.7f} eV")
    return passed


def scan(model: ModuleType, atom: str, co: int, rigid: bool) -> bool:
    solver = search(model, atom + "CO")

    def points(r: int, s: int) -> sub.Vecs:
        a = ma.BOX // 2
        return ((a - r, a, a), (a, a, a), (a + s, a, a))

    rows: list[tuple[int, int, int]] = []
    for m in range(3000, 999, -5):
        r = me.tick(m)

        def en(s: int, r: int = r) -> int:
            return solver.at(points(r, s)).potential - co

        s = b.nearest(1128323 * Q, 10**6) if rigid else me.minimum(en, Q, 3 * Q // 2)
        rows.append((en(s), r, s))
    if not rigid:
        print("40 mA subgrid", max(x[0] for x in rows[::8] if x[1] >= me.tick(1500)) / U)
        if model is co_entry:
            save("scan_" + atom, "XC_Q32 CO_Q32 relative_Q59".split(), [[str(r), str(t), str(v)] for v, r, t in rows])
    bottom = min(row for row in rows if row[1] <= 3 * Q // 2)
    peak = max(rows[: rows.index(bottom) + 1])
    barrier = Fraction(max(0, peak[0]), U)
    print(
        f"law {model.LAW} {atom}+CO {'rigid' if rigid else 'adiabatic'} barrier {float(barrier):.7f} eV",
        f"at {peak[1] / Q:.6f},{peak[2] / Q:.6f} inner E {bottom[0] / U:.7f} eV at {bottom[1] / Q:.6f},{bottom[2] / Q:.6f}",
        flush=True,
    )
    if atom != "H" or rigid:
        return barrier <= Fraction(1, 5)
    _, ev, grad = relax(model, "HCO", points(*bottom[1:]))
    depth = Fraction(co - ev.potential, U)
    print(f"HCO depth {float(depth):.7f} eV")
    return (
        abs(barrier - 1138 * CM) <= Fraction(1, 5)
        and abs(depth - 6737 * CM) <= Fraction(1, 5)
        and ev.bonds == ((0, 1), (1, 2))
        and grad <= Fraction(1, 500)
    )


def probes(model: ModuleType) -> bool:
    print("law", model.LAW)
    co = relax(model, "CO", xyz((0, 0), (1.128323, 0)))[1].potential
    ok = hoco(model, co)
    if model is not valence:
        for atom in "CNH":
            scan(model, atom, co, True)
            ok = scan(model, atom, co, False) and ok
    return ok


def save(tag: str, header: list[str], rows: list[list[str]]) -> None:
    path = RUNS / f"{PREFIX}_{tag}.tsv"
    data = "".join("\t".join(row) + "\n" for row in [header, *rows]).encode()
    path.write_bytes(data)
    print(path.name, len(rows), sha256(data).hexdigest())


def panel() -> bool:
    errors: list[Fraction] = []
    rows: list[list[str]] = []
    for name, m in {**ma.PANEL, **ma.CONTROLS}.items():
        ends = ma.solve(m, co_entry.evaluate)
        win = ma.winner(ends)
        rows.extend(ma.row(31, name, m, e, e is win) for e in ends)
        ref = m.energies()[1]
        if win:
            error = 100 * (win.binding - ref) / ref
            print(
                name, sum(e.status == "retained" for e in ends), win.tag, ma.fmt(win.binding), ma.fmt(error), flush=True
            )
            if name in ma.PANEL:
                errors.append(error)
        else:
            print(name, "no retained start")
    save("panel", ma.HEADER, rows)
    if not errors:
        return False
    mean, worst, ok = ma.score(errors, len(ma.PANEL))
    print(len(errors), "of", len(ma.PANEL), "MAPE", ma.fmt(mean), "worst", ma.fmt(worst))
    return ok and mean < 10 and worst < 25


def methane() -> bool:
    with (RUNS / "2027-01-01_rm47_barriers.tsv").open(encoding="utf-8") as f:
        old = {r["X"]: r for r in csv.DictReader(f, delimiter="\t") if r["law"] == "29"}
    rows: list[list[str]] = []
    errors: dict[str, Fraction] = {}
    passed = True
    for model in (abstraction, co_entry):
        with replay.surface(model):
            for ch in me.CHANNELS:
                out = me.run(ch, me.read_rates()[ch.name])
                fields = out.summary.split("\t")
                digest = sha256(("\n".join(out.path) + "\n").encode()).hexdigest()
                name = ch.name
                peak = fields[13]
                err = abs(Fraction(peak) - Fraction(str(ch.reference)))
                if model is abstraction:
                    errors[name] = err
                    if digest != old[name]["trace_sha256"] or peak != old[name]["peak"]:
                        raise ArithmeticError("control mismatch")
                passed = passed and err <= errors[name]
                data = [
                    str(model.LAW),
                    name,
                    fields[1],
                    fields[2],
                    peak,
                    str(ch.reference),
                    ma.fmt(err),
                    str(int(err <= errors[name])),
                    str(int(digest == old[name]["trace_sha256"])),
                    digest,
                ]
                print(*data, flush=True)
                rows.append(data)
    save("methane", "law X n peak_i peak_kcal_mol ref abs_error no_worse matches_trace29 trace_sha256".split(), rows)
    return passed


def extension() -> bool:
    start = trans()
    opt = search(co_entry, "COOH")
    initial = opt.at(start).potential
    fragments = (
        search(co_entry, "CO").at(xyz((0, 0), (1.128323, 0))).potential
        + search(co_entry, "OH").at(xyz((0, 0), (0.96966, 0))).potential
    )

    def shifted(m: int, side: int) -> sub.Vecs:
        points = list(start)
        if side:
            points[3] = sub.vector(
                *(a + b.nearest((a - z) * m * 100000, 96068227) for a, z in zip(start[3], start[2], strict=True))
            )
        else:
            for j in (2, 3):
                points[j] = (start[j][0] + me.tick(m), start[j][1], start[j][2])
        return tuple(points)

    passed = True
    for m in (280, 340, 450, 600):
        y, ev, residual = relax(co_entry, "COOH", shifted(m, 0))
        depth = Fraction(fragments - ev.potential, U) * KCAL
        tree = ev.bonds == ((0, 1), (0, 2), (2, 3)) and signed(y, 1) * signed(y, 3) < 0
        separate = ev.bonds == ((0, 1), (2, 3))
        ok = residual <= Fraction(1, 500) and (
            (tree and abs(depth - Fraction("29.59")) <= 5) or (separate and depth <= 5)
        )
        passed = passed and ok
        print("offset", m, "s", math.dist(y[0], y[2]) / Q, "depth kcal/mol", float(depth), "pass", ok)
    for side, name in enumerate(("CO", "OH")):
        curve = [opt.at(shifted(m, side)).potential - initial for m in range(0, 901, 5)]
        dips = [
            (i * 5, e / U) for i, e in enumerate(curve) if 0 < i < len(curve) - 1 and curve[i - 1] > e < curve[i + 1]
        ]
        print(name, "minimum eV", min(curve) / U, "dips (offset milliangstrom, eV)", dips)
        passed = passed and min(curve) * 100 >= -U
    hco = search(co_entry, "HCO")
    zero = search(co_entry, "CO").at(xyz((0, 0), (1.128323, 0))).potential
    for angle in (180, 150, 135, 120, 110, 100, 95, 90):
        theta = math.radians(angle)
        x = xyz((1.0875 * math.cos(theta), 1.0875 * math.sin(theta)), (0, 0), (1.20325, 0))
        print("fixed HCO angle", angle, "E eV", (hco.at(x).potential - zero) / U)
    return passed


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mode", choices=("baseline", "static", "methane", "panel", "extension"))
    options = parser.parse_args()
    if sha256((RUNS / f"{PREFIX}_REGISTRATION.md").read_bytes().replace(b"\r\n", b"\n")).hexdigest() != REG:
        raise ValueError("registration")
    print("registration", REG, flush=True)
    ext = "4f87421dd7d2e88f2c8b3a697473f1519213bd85d8a7c5553c33dce1fef83d7b"
    if sha256((RUNS / f"{PREFIX}_extension_REGISTRATION.md").read_bytes().replace(b"\r\n", b"\n")).hexdigest() != ext:
        raise ValueError("extension registration")
    print("extension registration", ext, flush=True)
    replay.check()
    if options.mode == "baseline":
        probes(valence)
        probes(bond_order)
        return
    if sha256(Path(co_entry.__file__).read_bytes().replace(b"\r\n", b"\n")).hexdigest() != MODEL:
        raise ValueError("candidate")
    print("candidate", MODEL, flush=True)
    passed = {"static": lambda: probes(co_entry), "methane": methane, "panel": panel, "extension": extension}[
        options.mode
    ]()
    print(options.mode, "PASS" if passed else "FAIL")
    if not passed:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
