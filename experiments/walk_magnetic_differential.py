"""XB-7 local-rule differential. Run from the repo with PYTHONPATH=src.

Each step compares complete raw integer tensors and their exact squared
divisors. Genesis, transport, cross-gauge checks and mutant kills are
reported separately. No spectra, packet fitting or trajectory tolerances.
"""

from dataclasses import dataclass
from functools import lru_cache
from hashlib import sha256
from pathlib import Path
import sys
from types import ModuleType

import numpy as np

from simtheory.contracts import walk_magnetic as prod

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))
from impl import walk_magnetic_ref as ref  # noqa: E402

FREEZE = "1ab20243ef77b7517b9af6efa148f0f597791da9fc7328becd45a3c051f10519"
PLANS = {
    "2026-12-26_walk_landau7_REGISTRATION.md":
        "609a54a2465e6607343dbcf87af7226ff3b78534193a595eb4f6f4631a13594b",
    "2026-12-26_walk_landau7_coefficients_REGISTRATION.md":
        "10d9d0fad72de72bd87114cf1058d09bc480599058a64e1ffe726829e4da76e5",
}
SIZES = (4, 8, 16, 32)
RULES = (("H", 0x52500004), ("G", 0x52500005))


def digest(path):
    return sha256(Path(path).read_bytes()).hexdigest()


def verify_inputs():
    if digest(ref.__file__) != FREEZE:
        raise RuntimeError("reference differs from the pre-comparison freeze")
    for name, expected in PLANS.items():
        if digest(ROOT / "runs" / name) != expected:
            raise RuntimeError("registration changed: " + name)
    if (ref.H, ref.G) != (prod.H, prod.G) or (ref.H, ref.G) != tuple(r for _, r in RULES):
        raise RuntimeError("rule identifiers differ")


@dataclass(frozen=True)
class Case:
    name: str
    p: int
    ticks: int
    launch: dict


def cases(q):
    """Common gauge-A input data only. Each side prepares B independently."""
    h = q // 2

    def ports(*reals):
        return tuple((a,) + (0,) * (h - 1) for a in reals)

    yield Case("E", 1, 2*q, {(0, 0): ports(1, 0, 0, 0)})
    yield Case("N-wrap", 1, q+2, {(h-1, h-1): ports(0, 1, 0, 0)})
    yield Case("W-wrap", 1, q+2, {(-h, 1): ports(0, 0, 1, 0)})
    yield Case("S-wrap", 1, q+2, {(1, -h): ports(0, 0, 0, 1)})
    yield Case("equal", 1, 2*q, {(0, 0): ports(1, 1, 1, 1)})
    i = tuple(int(k == q//4) for k in range(h))
    e, _, w, s = ports(1, 0, 0, 0)
    yield Case("EN-i", 1, q+2, {(0, 0): (e, i, w, s)})
    line = {(x, (-x+h) % q-h): ports(0, 0, 1, 1) for x in range(-h, h)}
    yield Case("WS-line", 1, 2*q, line)

    # Signed, non-palindromic coefficients, including terms above int64.
    def rich(n):
        return tuple(tuple((-1)**(k+d+n) * ((1 << (70+d)) + 37*n + 11*d + k*k)
                           for k in range(h)) for d in range(4))

    edges = {(h-1, h-1): rich(1), (-h, -h): rich(2),
             (-h, h-1): rich(3), (1, -1): rich(4), (-1, 1): rich(5)}
    yield Case("edges", 1, q+2, edges)
    dense = {(x, y): ports(x + 3*y, 2*x - y + 1, 5 - x*y, x*x + y - 2)
             for x in range(-h, h) for y in range(-h, h)}
    yield Case("dense", 1, q+2, dense)
    # Whole-turn control, non-coprime flux and other registered numerators.
    for p in (0, q, 2, 3, 5, 7):
        if p <= q:
            yield Case("edges", p, h+1, edges)


@lru_cache(maxsize=2)
def operators(q, p, rule):
    em = prod.snapshot(p, q)
    if any(v != p for row in em.bz for v in row):
        raise ValueError("snapshot flux")
    return (prod.Walk(em, 0, rule), prod.Walk(em, 1, rule)), prod.frame(p, q)


def encode_launch(q, launch):
    a = prod.empty(q)
    for (x, y), row in launch.items():
        for d, vector in enumerate(row):
            a[d, y+q//2, x+q//2, :] = vector
    return a


def discrepancy(state, psi, walk, q, p, rule, gauge, tick):
    """None on equality. Even an error in a previously empty slot counts."""
    actual = (state.q, state.p, state.rule, state.gauge, state.tick, state.den2)
    expected = (walk.q, p, walk.rule, gauge, tick, walk.factor ** tick)
    if actual != expected or (walk.q, walk.rule) != (q, rule):
        return f"metadata ref={actual} prod={expected}"
    prod.validate(psi, q)
    # Build the reference image afresh in site-major order, padding all zeros.
    im = np.zeros((q, q, 4, q//2), dtype=object)
    h = q // 2
    for (x, y), row in state.sites.items():
        if not (-h <= x < h and -h <= y < h):
            raise ValueError("reference coordinate escaped the tile")
        im[y+h, x+h] = row
    a = im.transpose(2, 0, 1, 3)
    prod.validate(a, q)
    if np.array_equal(a, psi):
        return None
    d, j, i, k = map(int, np.argwhere(a != psi)[0])
    return (f"X={i-h} Y={j-h} slot={'ENWS'[d]} k={k} "
            f"ref={a[d,j,i,k]} prod={psi[d,j,i,k]}")


@dataclass
class Counts:
    starts: int = 0
    initial_errors: int = 0
    transitions: int = 0
    differences: int = 0
    frames: int = 0
    frame_errors: int = 0
    first: str = ""

    def include(self, other):
        for name in ("starts", "initial_errors", "transitions", "differences",
                     "frames", "frame_errors"):
            setattr(self, name, getattr(self, name) + getattr(other, name))
        self.first = self.first or other.first

    def ok(self):
        return self.initial_errors == self.differences == self.frame_errors == 0


def run_case(q, rule, case, advance=ref.step, stop_at_first=False):
    """A and B have independent histories. Never reseed from either peer."""
    p = case.p
    walks, frame = operators(q, p, rule)
    a = encode_launch(q, case.launch)
    live = (a, frame(a))
    # Always use the frozen initializer, even when testing a faulty step.
    states = tuple(ref.start(q, p, rule, g, case.launch) for g in "AB")
    counts = Counts()
    for t in range(case.ticks + 1):
        if t:
            states = tuple(advance(s) for s in states)
            live = tuple(walk.step(v) for walk, v in zip(walks, live))
        for g, s, v, walk in zip("AB", states, live, walks):
            error = discrepancy(s, v, walk, q, p, rule, g, t)
            if t:
                counts.transitions += 1
                counts.differences += int(error is not None)
            else:
                counts.starts += 1
                counts.initial_errors += int(error is not None)
            if error and not counts.first:
                counts.first = f"{case.name} p={p} gauge={g} tick={t} {error}"
        counts.frames += 1
        if not np.array_equal(live[1], frame(live[0])):
            counts.frame_errors += 1
            counts.first = counts.first or f"{case.name} p={p} frame tick={t}"
        if stop_at_first and not counts.ok():
            break
    return counts


# Each substitution changes exactly one site in an in-memory copy of the
# frozen reference. No exception, gate on a digest, or failed start is a kill.
MUTANTS = (
    ("H-EN-add", "H", "a + b for a, b in zip(e, n)", "a - b for a, b in zip(e, n)"),
    ("H-EN-sub", "H", "a - b for a, b in zip(e, n)", "b - a for a, b in zip(e, n)"),
    ("H-WS-add", "H", "a + b for a, b in zip(w, s)", "a + b for a, b in zip(e, s)"),
    ("H-WS-sub", "H", "a - b for a, b in zip(w, s)", "a + b for a, b in zip(w, s)"),
    ("G-reflect", "G", "t - 2 * a", "t - a"),
    ("G-omit-S", "G", "zip(*row)", "zip(*row[:3])"),
    ("G-no-flip", "G", "(d + 2) % 4", "d"),
    ("H-flip", "H", "slot = d if", "slot = (d + 2) % 4 if"),
    ("x-invert", "G", "wrap(x + dx, q)", "wrap(x - dx, q)"),
    ("y-invert", "H", "wrap(y + dy, q)", "wrap(y - dy, q)"),
    ("A-south", "H", "p * x * dy", "p * x * abs(dy)"),
    ("B-west", "G", "-p * y * dx", "-p * y * abs(dx)"),
    ("A-wrong-axis", "G", "p * x * dy", "p * y * dy"),
    ("B-conjugate", "H", "-p * y * dx", "p * y * dx"),
    ("unsigned-wrap", "H", "tuple(-x for x in tail) + head", "tail + head"),
    ("drop-half-turn", "G", "if turns % 2 else a", "if False else a"),
    ("narrow-64", "G", "times_z(a, link(", "times_z(tuple(n % (1<<64) for n in a), link("),
    ("late-link-loss", "H", "link(p, gauge, x, y, d)", "link(p if tick < 4 else 0, gauge, x, y, d)"),
    ("H-scale", "H", "scale = 2 if", "scale = 4 if"),
    ("G-scale", "G", "rule == H else 4", "rule == H else 2"),
)


def mutation_trials():
    source = Path(ref.__file__).read_bytes()
    if sha256(source).hexdigest() != FREEZE:
        raise RuntimeError("mutant parent changed")
    original = source.decode("utf-8")
    q = 8
    case = next(c for c in cases(q) if c.name == "edges" and c.p == 1)
    for name, label, before, after in MUTANTS:
        if original.count(before) != 1 or before == after:
            raise RuntimeError(f"invalid mutation site: {name}")
        variant = ModuleType("df_variant")
        code = compile(original.replace(before, after), f"<{name}>", "exec")
        exec(code, vars(variant))
        result = run_case(q, dict(RULES)[label], case, variant.step, stop_at_first=True)
        killed = bool(result.differences and not result.initial_errors and not result.frame_errors)
        yield name, label, killed, result.first


def main():
    verify_inputs()
    print("DF exact XB-7 differential")
    for name, value in PLANS.items():
        print(name, value)
    print("frozen reference SHA-256", FREEZE)
    print("production SHA-256", digest(prod.__file__))
    total = Counts()
    for q in SIZES:
        suite = list(cases(q))
        for label, rule in RULES:
            row = Counts()
            for case in suite:
                row.include(run_case(q, rule, case))
            if row.starts != 2*len(suite) or row.transitions != 2*sum(c.ticks for c in suite):
                raise RuntimeError("incomplete coverage")
            print(f"q={q:2} rule={label} gauges=AB cases/gauge={len(suite)} "
                  f"starts={row.starts} initial_errors={row.initial_errors} "
                  f"transitions={row.transitions} differences={row.differences} "
                  f"frames={row.frames} frame_errors={row.frame_errors}", flush=True)
            if row.first:
                print("first discrepancy", row.first)
            total.include(row)
    print(f"total starts={total.starts} initial_errors={total.initial_errors} "
          f"transitions={total.transitions} differences={total.differences} "
          f"frames={total.frames} frame_errors={total.frame_errors}")
    print("mutants: q=8 edges p=1, first differing state per mutant")
    kills = 0
    for name, label, killed, witness in mutation_trials():
        print("KILL" if killed else "SURVIVE", name, label, witness)
        kills += int(killed)
    good = total.ok() and kills == len(MUTANTS) and kills >= 12
    print(f"mutants={len(MUTANTS)} killed={kills} survives={len(MUTANTS)-kills}")
    print("PASS" if good else "FAIL")
    return 0 if good else 1


if __name__ == "__main__":
    raise SystemExit(main())
