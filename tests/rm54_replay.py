"""Replay registered RM-54. From the root use PYTHONPATH=src:. python tests/rm54_replay.py --help."""

from __future__ import annotations

import argparse
import csv
import math
from fractions import Fraction as Fr
from hashlib import sha256
from pathlib import Path
from types import ModuleType
from unittest.mock import patch

import numpy as np
from scipy import optimize

from experiments import rm44 as ma, rm51 as pc
from simtheory.contracts import reactive_bend as b
from simtheory.contracts.reactive_md import co_entry
from simtheory.contracts.reactive_subcycle import Vecs

PREFIX = "2027-01-02_rm54"
REG = "4b92be6f9d2ccb754a7145509ee39ea38613f37daad5432eedf65c71ca1af421"
MODEL = "c201cd9f5f54a7f502c1ef26be24c84fdf42b73b9ffa6187fea53222f122c303"
U = b.U
X, Y, Z = np.eye(3)
TREE = ((0, 1), (0, 2), (2, 3))
COST = {"H": Fr("412.198"), "CHHH": Fr("394.972")}
CH3 = ((0, 1), (0, 2), (0, 3))
Array = np.ndarray


def unit(v: Array) -> Array:
    return v / np.linalg.norm(v)


def start(cis: bool) -> Array:
    a = math.radians(130 if cis else 127)
    c = math.radians(72)
    r = 1.33 if cis else 1.34
    h = 0.97 if cis else 0.96
    return np.array(
        [
            0 * X,
            1.18 * (math.cos(a) * X + math.sin(a) * Y),
            r * X,
            r * X + h * (math.cos(c) * X + (1 if cis else -1) * math.sin(c) * Y),
        ]
    )


def axis(x: Array) -> Array:
    return -unit(unit(x[1] - x[0]) + unit(x[2] - x[0]))


def constrained(s: pc.System, x: Array, fixed: tuple[int, int]) -> tuple[Array, float]:
    free = [i for i in range(len(x)) if i not in fixed]

    def fill(y: Array) -> Array:
        z = x.copy()
        z[free] = y.reshape(-1, 3)
        return z

    def fg(y: Array) -> tuple[float, Array]:
        e, g = s.fg(fill(y))
        return e, g.reshape(-1, 3)[free].ravel()

    opt = optimize.minimize(
        fg,
        x[free].ravel(),
        method="L-BFGS-B",
        jac=True,
        options={"maxiter": 800, "ftol": 1e-15, "gtol": 1e-7, "maxls": 40},
    )
    y = pc.real(pc.lattice(fill(opt.x)))
    t = y[free].ravel()
    h = 2.0**-14

    def energy(v: Array) -> int:
        return s.at(pc.lattice(fill(v))).potential

    residual = max(abs(energy(t + d) - energy(t - d)) for d in h * np.eye(t.size)) / (2 * h * U)
    return y, residual


class Probe:
    def __init__(self, dest: Path, law: int):
        self.dest = dest
        self.law = law
        self.rows: list[pc.Row] = []

    def record(
        self,
        s: pc.System,
        x: Array,
        label: str,
        mode: str,
        r: int = 0,
        zero: int = 0,
        residual: float | None = None,
        target: pc.Graph = (),
    ) -> pc.Row:
        q = pc.lattice(x)
        ev = s.at(q)
        links = set(ev.bonds)
        if r:
            # A confirmed product must have a broken parent link and new chemistry.
            # A competing link alone never erases an encounter.
            transfer = (2, 3) not in links and (3, 4) in links and (0, 1) in links and (0, 2) in links and len(x) == 5
            addition = len(x) == 6 and (4, 5) not in links and bool(links & {(0, 4), (0, 5)}) and set(TREE) <= links
            status = "transfer" if transfer else "addition" if addition else "encounter"
        else:
            status = "retained" if ev.bonds == target and residual is not None and residual <= 0.002 else "rejected"
            if label == "trans" and np.dot(np.cross(x[2] - x[0], x[1] - x[0]), np.cross(x[2] - x[0], x[3] - x[0])) >= 0:
                status = "rejected"
        row = dict(
            law=self.law,
            name=s.name,
            label=label,
            mode=mode,
            start_mA=r,
            status=status,
            U=ev.potential,
            zero_U=zero,
            delta_eV=(ev.potential - zero) / U,
            residual="" if residual is None else residual,
            links=str(ev.bonds),
            Q32=pc.wire(q),
        )
        self.rows.append(row)
        return row

    def relax(self, name: str, label: str, target: pc.Graph, guesses: list[Array]) -> tuple[Array, int]:
        s = pc.System(name)
        candidates: list[tuple[Array, int]] = []
        for i, x in enumerate(guesses):
            y = s.relax(x)
            row = self.record(s, y, label, f"start{i}", residual=s.residual(y), target=target)
            if row["status"] == "retained":
                candidates.append((y, row["U"]))
        print(label, len(candidates), "/", len(guesses), "retained", flush=True)
        if not candidates:
            self.save()
            raise ValueError("FAIL missing stationary " + label)
        return min(candidates, key=lambda p: p[1])

    def save(self) -> None:
        with (self.dest / f"{PREFIX}_law{self.law}.tsv").open("w", newline="") as f:
            w = csv.DictWriter(f, list(self.rows[0]), delimiter="\t", lineterminator="\n")
            w.writeheader()
            w.writerows(self.rows)

    def acid(self, species: str, trans: int) -> bool:
        angles = [math.pi / 2 + i * 2 * math.pi / 3 for i in range(3)]
        methyl = species == "CHHH"
        frag = 0
        if methyl:
            guesses = [np.vstack((0 * X, 1.09 * pc.arms(cos, angles))) for cos in (0.0, 1 / 3)]
            _, frag = self.relax("CHHH", "methyl", CH3, guesses)
        acid: list[Array] = []
        for cis in (False, True):
            x = start(cis)
            a = axis(x)
            p = (1.51 if methyl else 1.1) * a
            y = np.vstack((x, p))
            if methyl:
                axes = np.array([a, np.cross(Z, a), Z])
                y = np.vstack((y, p + 1.09 * pc.arms(1 / 3, angles) @ axes))
            for dz in (0.0, 0.04, -0.04):
                g = y.copy()
                g[3] += dz * Z
                acid.append(g)
        links = tuple(sorted((*TREE, (0, 4), *((4, j) for j in range(5, 4 + len(species))))))
        _, energy = self.relax("COOH" + species, species + "-COOH", links, acid)
        bde = Fr(trans + frag - energy, U)
        ref = COST[species] / Fr("96.48533212331")
        error = bde / ref - 1
        ok = abs(error) <= Fr(1, 10)
        print(species, "BDE", float(bde), "ref", float(ref), "error %", float(100 * error), ok, flush=True)
        return ok

    def cut(self, x: Array, trans: int, h2: bool) -> bool:
        r0, r1, centre, name = (1100, 2100, 0, "HH") if h2 else (800, 1700, 3, "H")
        a = axis(x) if h2 else unit(x[3] - x[2])
        zero = trans
        length = 0.0
        if h2:
            f, e = self.relax("HH", "H2", ((0, 1),), [np.array([0 * X, 0.74144 * X])])
            length = float(np.linalg.norm(f[1] - f[0]))
            zero += e
        s = pc.System("COOH" + name)
        begin = len(self.rows)
        deepest: tuple[int, int, Array] | None = None
        for r in [*range(r0, r1 + 1, 25), 3000]:
            g = np.vstack((x, [x[centre] + (r / 1000 + i * length) * a for i in range(len(name))]))
            self.record(s, g, name, "rigid", r, zero)
            y, res = constrained(s, g, (centre, 4))
            row = self.record(s, y, name, "fixed", r, zero, res)
            if row["status"] == "encounter" and (deepest is None or row["U"] < deepest[0]):
                deepest = row["U"], r, y
            z = s.relax(g)
            self.record(s, z, name, "free", r, zero, s.residual(z))
        if deepest is not None:
            z = s.relax(deepest[2])
            self.record(s, z, name, "released", deepest[1], zero, s.residual(z))
        self.save()
        seen = False
        ok = True
        for mode in ("rigid", "fixed", "free", "released"):
            rows = [t for t in self.rows[begin:] if t["mode"] == mode]
            keep = [t for t in rows if t["status"] == "encounter"]
            conv = [t for t in keep if mode != "rigid" and t["residual"] <= 0.002]
            seen |= bool(conv)
            if keep:
                zrow = min(keep, key=lambda t: t["U"])
                if mode != "rigid":
                    ok &= (zrow["U"] - zero) * 10 >= -U
                print(
                    name,
                    mode,
                    "encounters",
                    len(keep),
                    "/",
                    len(rows),
                    "stationary",
                    len(conv),
                    "min",
                    zrow["delta_eV"],
                    zrow["start_mA"],
                    zrow["residual"],
                    flush=True,
                )
            else:
                print(name, mode, "no encounters", len(rows), flush=True)
        return seen and ok

    def run(self) -> bool:
        x, trans = self.relax("COOH", "trans", TREE, [start(False)])
        acids = [self.acid(s, trans) for s in COST]
        self.save()
        cuts = [self.cut(x, trans, flag) for flag in (True, False)]
        print("A", cuts, "B", acids, flush=True)
        return all(acids + cuts)


def system(model: ModuleType) -> type[pc.System]:
    """Pass the chosen law to every default call, respecting explicit comparator modules."""

    class Selected(pc.System):
        def at(self, points: Vecs, law: ModuleType = model) -> b.Evaluation:
            return super().at(points, law)

    return Selected


def panel(dest: Path, model: ModuleType) -> bool:
    errors: list[Fr] = []
    with (dest / f"{PREFIX}_panel.tsv").open("w", newline="") as f:
        w = csv.writer(f, delimiter="\t", lineterminator="\n")
        w.writerow(ma.HEADER)
        for name, mol in {**ma.PANEL, **ma.CONTROLS}.items():
            ends = ma.solve(mol, model.evaluate)
            chosen = ma.winner(ends)
            for row in ends:
                w.writerow(ma.row(model.LAW, name, mol, row, row is chosen))
            if chosen is not None:
                err = 100 * (chosen.binding / mol.energies()[1] - 1)
                if name in ma.PANEL:
                    errors.append(abs(err))
                print(name, chosen.tag, float(chosen.binding), float(err), flush=True)
            else:
                print(name, "unresolved", flush=True)
    mean = sum(errors, Fr()) / len(errors) if errors else None
    ok = len(errors) == 8 and mean is not None and mean <= 5
    print("D", len(errors), float(mean) if mean is not None else "-", float(max(errors, default=Fr())), ok)
    return ok


def publish(source: Path, target: Path) -> None:
    """Tag each unaltered RM-51 row with its model, keeping blank score fields interior."""
    with source.open("rb") as f:
        head, *data = f.readlines()
    assert all(row.endswith(b"\n") for row in (head, *data))
    target.write_bytes(head[:-1] + b"\tlaw\n" + b"".join(row[:-1] + b"\t32\n" for row in data))


def barriers(dest: Path) -> bool:
    # RM-51 uses its prefix to find frozen registrations. Write in a private
    # working directory and rename outputs only after its own scoring.
    from tempfile import TemporaryDirectory

    with TemporaryDirectory(dir=dest) as work:
        tmp = Path(work)
        pc.paths(tmp)
        pc.wells(tmp)
        pc.saddles(tmp, pc.read(tmp, "paths"))
        pc.additional(tmp)
        pc.recovery(tmp)
        pc.scores(tmp)
        paths = {r["key"]: r for r in pc.read(tmp, "paths")}
        primary = pc.read(tmp, "roots")
        errors: dict[str, Fr] = {}
        for key, ref in pc.REF.items():
            vals = [
                int(r["U"])
                for r in primary
                if r["key"] == ("WO" if key == "WH" else key) and r["status"] == "connected"
            ]
            if vals:
                errors[key] = abs(Fr(min(vals) - int(paths[key]["zero_U"]), U) * pc.K - ref)
        ok = True
        for name in ("requested", "out_of_fit"):
            keys = pc.SETS[name]
            known = [errors[k] for k in keys if k in errors]
            lower = sum(known, Fr()) / len(keys)
            passed = len(known) == len(keys) and lower <= 3
            print("C", name, len(known), "lower bound", float(lower), "complete and MAE <=3", passed)
            ok &= passed
        for path in sorted(tmp.glob(f"{pc.PREFIX}_*.tsv")):
            publish(path, dest / path.name.replace(pc.PREFIX, PREFIX))
    return ok


def check_inputs() -> None:
    assert sha256((pc.RUNS / f"{PREFIX}_REGISTRATION.md").read_bytes()).hexdigest() == REG
    assert (
        sha256(Path(pc.__file__).read_bytes()).hexdigest()
        == "5b9fd5917c020c958b66491ee4c8dd094bac125b3122afd1b7e66a5060721964"
    )
    assert (
        sha256(Path(ma.__file__).read_bytes()).hexdigest()
        == "c00de43c2ad8a62ca4686013e588668c65910cee9b9827eac9595ea02f276816"
    )
    ma.verify()
    pc.verify()


def fit() -> None:
    """Rebuild the two tangent planes from PC anchors. No law-32 evaluations."""
    import json

    from simtheory.contracts.reactive_md import abstraction

    for row in pc.read(pc.RUNS, "wells")[::3]:
        x = pc.real(json.loads(row["Q32"]))
        ev = pc.System("COOH").at(pc.lattice(x), abstraction)
        radii: list[float] = []
        columns: list[Array] = []
        for i, j in ((0, 1), (0, 2), (2, 3), (0, 3)):
            d = x[i] - x[j]
            radii.append(float(np.linalg.norm(d)))
            col = np.zeros_like(x)
            col[i], col[j] = unit(d), -unit(d)
            columns.append(col.ravel())
        grad = np.linalg.lstsq(np.array(columns).T, np.array(ev.kick).ravel() / 2**28, rcond=None)[0]
        offset = (int(row["fragments_U"]) - ev.potential) / U - float(row["reference"]) / float(pc.K)
        print(
            row["isomer"],
            round(offset * 1e6),
            tuple(round(r * 1e6) for r in radii),
            tuple(round(g * 1e6) for g in grad),
        )


def stress(dest: Path, model: ModuleType) -> None:
    """Restart in the old wells, then check stability in 3D. No primary vote."""
    import json

    from simtheory.contracts.reactive_md import abstraction, bond_order

    for label, pin in (
        ("restart", "cd017a5ca03fc4ea987fc5d7ee518cb24b5e43073ed966846595340900e43003"),
        ("curvature", "5390d544d623140beceba656199fec892abf36f977da7ede1006e7397d316056"),
    ):
        assert sha256((pc.RUNS / f"{PREFIX}_{label}_REGISTRATION.md").read_bytes()).hexdigest() == pin
        print(label, pin, flush=True)

    def load(tag: str) -> list[dict[str, str]]:
        with (dest / f"{PREFIX}_{tag}.tsv").open() as f:
            return list(csv.DictReader(f, delimiter="\t"))

    records: list[pc.Row] = []
    for visitor in ("HH", "H"):
        old = min(
            (v for v in load("law31") if v["mode"] == "free" and v["status"] == "encounter" and v["label"] == visitor),
            key=lambda v: int(v["U"]),
        )
        trans = int(load("law32")[0]["U"])
        h2 = pc.System("HH")
        hh = h2.at(pc.lattice(h2.relax(np.array([0 * X, 0.74144 * X])))).potential
        zero = trans + (hh if visitor == "HH" else 0)
        sys = pc.System(old["name"])
        reference = pc.real(json.loads(old["Q32"]))
        before = sys.at(pc.lattice(reference))
        x = sys.relax(reference)
        print(visitor, "old label", old["start_mA"], "same geometry", (before.potential - zero) / U, flush=True)
        trials = [("restart", x)]
        if visitor == "HH":
            a, d = pc.modes(sys, x, 0.0002)
            c, _ = pc.modes(sys, x, 0.0004)
            e = sys.at(pc.lattice(x)).potential
            diff = sum(sys.at(pc.lattice(x.ravel() + dx * d)).potential - e for dx in (-0.001, 0.001))
            print("initial spectra", pc.fmt(a), pc.fmt(c), "direct curvature", diff / (1.0e-6 * U))
            for law in (bond_order, abstraction, model):
                q = pc.lattice(x)
                core = pc.System("COOH").at(q[:4], law).potential
                pair = h2.at(q[4:], law).potential
                interaction = sys.at(q, law).potential - core - pair
                print("law", law.LAW, "frozen interaction", interaction / U, "distorted fragments", core, pair)
                if law is model:
                    print("strain", (core - trans) / U, (pair - hh) / U, flush=True)
            normal = np.zeros_like(x)
            normal[4, 2] = 1
            for label, delta in (("mode", 0.03 * d.reshape(x.shape)), ("z", 0.05 * normal)):
                for sign in (-1, 1):
                    trials.append((label + str(sign), sys.relax(x + sign * delta)))
            best = min(trials[1:], key=lambda z: sys.at(pc.lattice(z[1])).potential)
            for step in (0.0002, 0.0004):
                print("lowest release", best[0], step, pc.fmt(pc.modes(sys, best[1], step)[0]), flush=True)
        for name, y in trials:
            ev = sys.at(pc.lattice(y))
            r = sys.residual(y)
            records.append(
                dict(
                    visitor=visitor,
                    mode=name,
                    old_mA=old["start_mA"],
                    zero_U=zero,
                    original_U=before.potential,
                    U=ev.potential,
                    delta_eV=(ev.potential - zero) / U,
                    residual=r,
                    links=str(ev.bonds),
                    Q32=pc.wire(pc.lattice(y)),
                )
            )
            print(visitor, name, (ev.potential - zero) / U, r, ev.bonds, flush=True)
    with (dest / f"{PREFIX}_restart.tsv").open("w", newline="") as f:
        writer = csv.DictWriter(f, list(records[0]), delimiter="\t", lineterminator="\n")
        writer.writeheader()
        writer.writerows(records)


def main() -> None:
    from simtheory.contracts.reactive_md import valence_screen as vs

    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("stage", choices=["baseline", "fit", "cuts", "panel", "barriers", "stress", "all"])
    p.add_argument("--dest", type=Path, required=True)
    args = p.parse_args()
    check_inputs()
    print("registration", REG, flush=True)
    args.dest.mkdir(parents=True, exist_ok=True)
    if args.stage == "fit":
        fit()
        return
    if args.stage == "baseline":
        with patch.object(pc, "System", system(co_entry)):
            Probe(args.dest, 31).run()
        return
    assert sha256(Path(vs.__file__).read_bytes()).hexdigest() == MODEL
    print("candidate", MODEL, flush=True)
    with patch.object(pc, "System", system(vs)):
        if args.stage == "stress":
            stress(args.dest, vs)
            return
        decisions: list[bool] = []
        if args.stage in ("cuts", "all"):
            decisions.append(Probe(args.dest, 32).run())
        if args.stage in ("panel", "all"):
            decisions.append(panel(args.dest, vs))
        if args.stage in ("barriers", "all"):
            decisions.append(barriers(args.dest))
        print(args.stage, "PASS" if all(decisions) else "FAIL")


if __name__ == "__main__":
    main()
