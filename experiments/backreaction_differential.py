"""XE-1. From repo root: PYTHONPATH=src python -m experiments.backreaction_differential"""
import argparse
import importlib.util
import random
import sys
from collections import Counter
from dataclasses import dataclass
from hashlib import sha256
from pathlib import Path
from tempfile import TemporaryDirectory

from impl import backreaction_ref as ref
from simtheory.contracts import backreaction as project
from simtheory.contracts.coupled_block import CoupledBlock
from simtheory.contracts.lattice_em import EMState
from simtheory.contracts.quantum_walk_gauge import Layer, Links

ROOT = Path(__file__).resolve().parents[1]
PINS = {
    "impl/backreaction_ref.py": "b70d16bd284e87f5024c150e0851cce53c12f2ad17fd76e435a1018310732237",
    "runs/2026-12-25_backreaction_ref_REGISTRATION.md":
        "c57bd69ec590cb414857794ce64249fab7a2dc5a5d32b9c23128ff37ed1d5490",
    "runs/2026-12-25_walk_backreaction_REGISTRATION.md":
        "1c29edbe6b4f3bab5376d28d41c71df98df625e36fbaee0270c542f01838802f",
    "src/simtheory/contracts/backreaction.py":
        "84c8773081e721490c982921ce96dcfe0f506bc0e3f3e9951a64fa0d75f9e581",
    "src/simtheory/contracts/coupled_block.py":
        "6a8d3ce061b687eed4a894bf844d4c2e783e577743414c13c8f87293b8b89f66",
    "src/simtheory/contracts/lattice_em.py":
        "84973ba0e2a19199d92a32298be51e80d733c3f477e6c70c51930be283ccb047",
    "src/simtheory/contracts/quantum_walk.py":
        "65c1ba186baf9b1c6ddcb2b21ddede859e7b410671a9f58986989fd63af52041",
    "src/simtheory/contracts/quantum_walk_gauge.py":
        "62dea25b4e927be7f5c2f70207cd1056ffb856ea38ae31b60ee9f74e279860ff",
}
M = 1 << 32
Z = (0, 0)
EMPTY = (Z,) * 4
FIELDS = ("ex", "ey", "bz", "pos", "neg", "px", "py")
BASE = 0x58450000
COUNT = 2400


class Difference(AssertionError):
    """An unequal value or unexpected physics rejection."""


def same(label, actual, expected):
    if actual == expected:
        return
    if type(actual) in (list, tuple) and type(actual) is type(expected):
        same(label + ".length", len(actual), len(expected))
        for i, (a, b) in enumerate(zip(actual, expected)):
            same(f"{label}[{i}]", a, b)
    if isinstance(actual, bytes):
        actual = actual.hex()
    if isinstance(expected, bytes):
        expected = expected.hex()
    raise Difference(f"{label} | got {actual!r} | expected {expected!r}")


def verify():
    for path, expected in PINS.items():
        same(path, sha256((ROOT / path).read_bytes()).hexdigest(), expected)
    for mod, path in ((project, "src/simtheory/contracts/backreaction.py"),
                      (ref, "impl/backreaction_ref.py")):
        same("import path", Path(mod.__file__).resolve(), ROOT / path)


def grid(w, h, value):
    return tuple(tuple(value(x, y) for x in range(w)) for y in range(h))


def gradient(a, wx=0, wy=0):
    h, w = len(a), len(a[0])
    return tuple(grid(w, h, lambda x, y, dx=dx, dy=dy: (
        a[(y+dy) % h][(x+dx) % w] - a[y][x]
        + wx*int(x+dx == w) + wy*int(y+dy == h)) % 4)
        for dx, dy in ((1, 0), (0, 1)))


@dataclass
class Trial:
    name: str
    em: ref.EM
    cells: dict
    q: int
    k: int
    links: tuple | None
    schedule: tuple  # (mix, routes, temporal) per step

    def reference(self):
        return ref.BackreactingBlock.start(self.em, dict(self.cells), self.q,
                                           units=self.k, links=self.links)

    def production(self, law=project, legacy=False):
        a = self.em
        em = EMState.vacuum(a.w, a.h, a.ruleset)
        em.tick = a.tick
        for name in FIELDS:
            setattr(em, name, [row[:] for row in getattr(a, name)])
        links = None if self.links is None else Links(*self.links)
        if legacy:
            return CoupledBlock.start(em, dict(self.cells), self.q, links=links)
        return law.BackreactingBlock.start(em, dict(self.cells), self.q, units=self.k, links=links)


def random_trial(i):
    rng = random.Random(BASE+i)
    w, h = rng.randint(3, 7), rng.randint(3, 7)
    mode = i % 6
    em = ref.EM.blank(w, h)
    xy = [(x, y) for y in range(h) for x in range(w)]

    def noise(limit):
        return grid(w, h, lambda x, y: rng.randint(-limit, limit))

    def z4():
        return grid(w, h, lambda x, y: rng.randrange(4))

    a, b = z4(), z4()
    if mode >= 4:
        a, b = gradient(z4(), rng.randrange(4), rng.randrange(4))
    u = noise(16)
    scale = 256 if mode >= 4 else 4
    for x, y in xy:
        if mode in (1, 3, 4):
            ex, ey = u[y][x] - u[y-1][x], u[y][x-1] - u[y][x]
        else:
            ex, ey = rng.randint(-16, 16), rng.randint(-16, 16)
        em.ex[y][x], em.ey[y][x] = scale*ex, scale*ey
        curl = a[y][x] + b[y][(x+1) % w] - a[(y+1) % h][x] - b[y][x]
        em.bz[y][x] = scale*rng.randint(-9, 9) + (curl if mode < 4 else 0)
        if mode == 0:
            ions = rng.randint(512, M)
        elif mode == 1:
            ions = rng.choice((0, 1, 3, 5, 11, M//2))
        else:
            ions = (M//2, 0, 0, M)[mode-2]
        em.pos[y][x] = ions
    if mode == 1:
        em.pos[0][:3] = [3, 3, 0]
    for x, y in xy:
        div = em.ex[y][x] - em.ex[y][x-1] + em.ey[y][x] - em.ey[y-1][x]
        em.neg[y][x] = em.pos[y][x] - div
        for p, e, dx, dy in ((em.px, em.ex, 1, 0), (em.py, em.ey, 0, 1)):
            if not min(em.pos[y][x], em.pos[(y+dy) % h][(x+dx) % w]):
                continue
            if mode == 1:
                p[y][x] = e[y][x] + rng.randint(-4*M, 4*M)
            elif mode == 2:
                p[y][x] = e[y][x] + 2*rng.randrange(-16, 16) + 1
            else:
                p[y][x] = scale*rng.randint(-25, 25)
    if mode == 1:
        em.px[0][0] = em.ex[0][0] + 3*M  # request 9, old donor stock 3
    cells = {}
    for site in xy:
        if rng.randrange(4) == 0:
            continue
        cells[site] = tuple((rng.randint(-3, 3), rng.randint(-3, 3))
                            if rng.randrange(3) else Z for _ in range(4))
    if not any(c != EMPTY for c in cells.values()):
        cells[0, 0] = ((1, 0), Z, Z, Z)
    steps = 4 if mode >= 4 else 1
    schedule = []
    for _ in range(steps):
        mix = bool(rng.randrange(2))
        routes = {p: tuple(rng.sample(range(4), 4)) for p in xy if rng.randrange(2)}
        schedule.append((mix, routes, z4() if rng.randrange(4) else None))
    q = rng.choice((-2**63, -5, -2, -1, 0, 1, 3, 2**63-1))
    k = rng.choice((-9, -4, -1, 0, 1, 2, 7))
    k *= 4096 if mode >= 4 else 1 << int(schedule[0][0])
    links = (a, b) if rng.randrange(2) else None
    return Trial(f"random i={i} seed={BASE+i} mode={mode}", em, cells, q, k, links, tuple(schedule))


def chi(n, t):
    return grid(n, n, lambda x, y: (x*y + (t+1)*x + t*t*y + 1) % 4)


def rotate(z, k):
    r, s = z
    for _ in range(k % 4):
        r, s = -s, r
    return r, s


def registered():
    cases = [(5, d, q, k) for d in (0, M) for q in (1, -1) for k in (8*q, 0)]
    cases.extend((15, 0, 1, k) for k in (1024, 0))
    for n, d, q, k in cases:
        for gauged in (False, True):
            em = ref.EM.blank(n, n)
            for a in (em.pos, em.neg):
                for row in a:
                    row[:] = [d]*n
            layers = [(False, {})]*6
            cells = {(4, 6): ((1, 0), Z, Z, Z)}
            if n == 5:
                xy = [(x, y) for y in range(n) for x in range(n)]
                cells = {(x, y): (Z, Z, (2*int(x == 0), 0), (int(y == 0), 0))
                         for x, y in xy if x*y == 0}
                layers = [(False, {}), (False, dict.fromkeys(xy, (2, 3, 0, 1))),
                          (True, {}), (False, {})]
            links = None
            if gauged:
                g = chi(n, 0)
                cells = {(x, y): tuple(rotate(z, q*g[y][x]) for z in c)
                         for (x, y), c in cells.items()}
                links = gradient(g)
            schedule = []
            for t, (mix, routes) in enumerate(layers):
                before, after = chi(n, t), chi(n, t+1)
                tau = grid(n, n, lambda x, y, a=after, b=before: (a[y][x]-b[y][x]) % 4)
                schedule.append((mix, routes, tau if gauged else None))
            name = f"WA n={n} density={d} q={q} K={k} gauge={int(gauged)}"
            yield gauged, Trial(name, em, cells, q, k, links, tuple(schedule))


def compare(r, p, label):
    """Compare decoded data too, even if the commitment overlooks a field."""
    a, b = r.em, p.em
    u, v = r.walk, p.walk
    same(label+" EM header", (b.width, b.height, b.ruleset, b.tick),
         (a.w, a.h, a.ruleset, a.tick))
    for field in FIELDS:
        same(label+" "+field, getattr(b, field), getattr(a, field))
    same(label+" walk header", (v.charge, v.t, v.mixes, v.n0), (u.q, u.tick, u.m, u.n0))
    same(label+" K", p.units, r.units)
    same(label+" beta", p.background, r.background)
    same(label+" links", (v.links.ax, v.links.ay), u.links)
    actual = grid(a.w, a.h, lambda x, y: v.cells.get((x, y), EMPTY))
    same(label+" channels", actual, u.cells)
    same(label+" energy", project.shadow(b), r.energy())
    roots = b.state_root(), CoupledBlock(b, v).state_root(), p.state_root()
    same(label+" roots (EM, inner, joint)", roots, (r.em_root(), r.v01_root(), r.state_root()))
    return roots


def edges(old, new, receipt, label, counts):
    a, b = old.em, new.em
    j = project._current(new.walk, new.scale)
    same(label+" J", tuple(tuple(map(tuple, plane)) for plane in j), receipt.current)
    work = 0
    for y in range(a.height):
        for x in range(a.width):
            ct = b.bz[y][x] - b.bz[y-1][x], b.bz[y][x-1] - b.bz[y][x]
            for axis, n in enumerate(a.link_densities(x, y)):
                field0, field1, momentum = ((a.ex, b.ex, b.px), (a.ey, b.ey, b.py))[axis]
                e0, e1 = field0[y][x], field1[y][x]
                transported = j[axis][y][x]
                f = e1 - e0 - ct[axis] + transported
                same(f"{label} F[{axis}][{y}][{x}]", f, receipt.flux[axis][y][x])
                product = n*momentum[y][x]
                work += (e0+e1)*(M*(f-transported) - product)
                if counts is not None:
                    counts["clips"] += int(2*abs(M*f-product) > M)
                    counts["ties"] += int(product % M == M//2)
    same(label+" work", work, receipt.walk_work + receipt.plasma_work)
    same(label+" energy change", project.shadow(b)-project.shadow(a), work)


def trace(case, law=project, counts=None, legacy=False):
    r, p = case.reference(), case.production(law)
    baseline = case.production(legacy=True) if legacy else None
    history = []
    for t in range(len(case.schedule)+1):
        label = f"{case.name} t={t}"
        if t:
            mix, routes, tau = case.schedule[t-1]
            layer = Layer(mix, dict(routes))
            r, receipt = r.transition(ref.Layer(mix, dict(routes)), tau)
            previous = p
            try:
                p = previous.step(layer, tau)
            except (ValueError, OverflowError) as exc:
                raise Difference(f"{label} unexpected project rejection: {exc}") from exc
            edges(previous, p, receipt, label, counts)
            if baseline is not None:
                baseline = baseline.step(layer, tau)
        roots = compare(r, p, label)
        if baseline is not None:
            same(label+" v0.1", (p.em, p.walk), (baseline.em, baseline.walk))
            same(label+" v0.1 root", roots[1], baseline.state_root())
            same(label+" distinct domains", roots[1] != roots[2], True)
        history.append((r, p, roots))
    return history


def exercise(case, counts, digest, registered_case=False):
    legacy = registered_case and case.k == 0
    try:
        hist = trace(case, counts=counts, legacy=legacy)
        replay = trace(case, legacy=legacy)
        same(case.name+" replay", replay, hist)
    except Exception as exc:
        raise Difference(f"{case.name} | {exc}") from exc
    counts["histories"] += 1
    counts["snapshots"] += len(hist)
    counts["steps"] += len(hist)-1
    counts["sites"] += (len(hist)-1)*case.em.w*case.em.h
    counts["controls"] += len(hist) if legacy else 0
    counts["positive" if case.k > 0 else "negative" if case.k < 0 else "zero"] += 1
    counts["lifted" if case.links is None else "supplied"] += 1
    counts["mixes"] += sum(int(mix) for mix, _, _ in case.schedule)
    counts["routed"] += sum(int(bool(routes)) for _, routes, _ in case.schedule)
    for _, _, roots in hist:
        digest.update(roots[2])
    return [r for r, _, _ in hist]


def check_gauge(plain, changed, name):
    same(name+" length", len(changed), len(plain))
    for t, (r, s) in enumerate(zip(plain, changed)):
        g = chi(r.w, t)
        grad = gradient(g)
        label = f"{name} t={t}"
        same(label+" gauge EM", s.em, r.em)
        same(label+" gauge beta", s.background, r.background)
        for y, row in enumerate(r.walk.cells):
            for x, site in enumerate(row):
                want = tuple(rotate(z, r.walk.q*g[y][x]) for z in site)
                same(f"{label} gauge coin ({x},{y})", s.walk.cells[y][x], want)
                for d in (0, 1):
                    expected = (r.walk.links[d][y][x] + grad[d][y][x]) % 4
                    same(f"{label} gauge link ({x},{y},{d})", s.walk.links[d][y][x], expected)


def report(name, c, digest):
    print(f"{name} {dict(sorted(c.items()))}")
    print(f"{name} SHA-256 of joint roots {digest.hexdigest()}", flush=True)


def wa_run():
    c, digest = Counter(), sha256()
    plain = None
    for gauged, case in registered():
        hist = exercise(case, c, digest, registered_case=True)
        if gauged:
            check_gauge(plain, hist, case.name)
        else:
            plain = hist
    same("WA coverage", (c["histories"], c["steps"], c["snapshots"], c["sites"], c["controls"]),
         (20, 88, 108, 7000, 54))
    report("WA-1", c, digest)
    return digest.hexdigest()


def random_run():
    c, digest = Counter(), sha256()
    for i in range(COUNT):
        exercise(random_trial(i), c, digest)
        c[f"mode{i % 6}"] += 1
    same("random coverage", (c["histories"], c["steps"], c["snapshots"]), (2400, 4800, 7200))
    same("strata", [c[f"mode{i}"] for i in range(6)], [400]*6)
    for key in ("clips", "ties", "positive", "negative", "zero", "mixes", "routed", "supplied", "lifted"):
        same(key+" exercised", c[key] > 0, True)
    report("random", c, digest)


def match_wa(digest):
    """Bind the independently built schedules to the unmodified WA-1 oracle."""
    from contextlib import redirect_stdout
    from io import StringIO

    from experiments import walk_backreaction as wa

    output = StringIO()
    with redirect_stdout(output):
        same("WA runner exit", wa.main(), 0)
    same("WA runner stream", f"SHA-256 of 108 joint roots {digest}" in output.getvalue().splitlines(), True)


EDITS = (
    ("electric sign", "k - e // DEN", "k + e // DEN"),
    ("no temporal rotation", "ready.gauge(temporal)", "replace(ready, links=links.gauge(temporal))"),
    ("old mix scale", "return units >> mixes", "return units"),
    ("wrong reverse channel", "norm2(here[3])", "norm2(here[2])"),
    ("omit electron flux", "-cx[y][x] - jx[y][x]", "-jx[y][x]"),
    ("wrong Ampere curl", "b - new.bz[y - 1][x]", "b + new.bz[y - 1][x]"),
    ("omit units in root", 'pack("<q", self.units)', 'pack("<q", 0)'),
    ("omit beta in root", 'pack("<q", value)', 'pack("<q", 0)'),
)


def mutant_run():
    trials = [random_trial(i) for i in range(6)] + [case for _, case in registered()]
    for case in trials:
        trace(case)
    print(f"PASS {len(trials)} clean XE witnesses")
    source = Path(project.__file__).read_text(encoding="utf-8")
    for number, (name, old, new) in enumerate(EDITS):
        same(name+" unique edit", source.count(old), 1)
        edited = source.replace(old, new).encode()
        with TemporaryDirectory() as tmp:
            path = Path(tmp) / "backreaction.py"
            path.write_bytes(edited)
            key = f"simtheory.contracts._xe{number}"
            spec = importlib.util.spec_from_file_location(key, path)
            law = importlib.util.module_from_spec(spec)
            sys.modules[key] = law
            try:
                spec.loader.exec_module(law)
                for case in trials:
                    try:
                        trace(case, law)
                    except Difference as exc:
                        print(f"KILL {name} {sha256(edited).hexdigest()} | {exc}")
                        break
                else:
                    raise Difference(f"survived: {name}")
            finally:
                del sys.modules[key]
    print(f"PASS {len(EDITS)} edited project copies detected by XE")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    group = parser.add_mutually_exclusive_group()
    group.add_argument("--index", type=int, help="show and replay one random input")
    group.add_argument("--mutants", action="store_true", help="test temporary source edits")
    args = parser.parse_args()
    verify()
    if args.mutants:
        mutant_run()
    elif args.index is not None:
        if not 0 <= args.index < COUNT:
            parser.error("index outside 0..2399")
        case = random_trial(args.index)
        print(case)
        exercise(case, Counter(), sha256())
        print("PASS single case")
    else:
        match_wa(wa_run())
        random_run()
        print("PASS XE differential: zero decoded, edge, work, root or replay differences")
    verify()


if __name__ == "__main__":
    main()
