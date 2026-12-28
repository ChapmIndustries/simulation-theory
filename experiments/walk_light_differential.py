"""CB exact replay. Run from the repository root with PYTHONPATH=src."""

from __future__ import annotations

import os
import re
import sys
from concurrent.futures import ProcessPoolExecutor
from dataclasses import dataclass, field
from fractions import Fraction
from functools import lru_cache
from hashlib import sha256
from math import comb
from pathlib import Path

BASE = Path(__file__).resolve().parents[1]
REG = "runs/2026-12-26_walk_light_cleanroom_REGISTRATION.md"
REGISTERED = "b37f6d7c49248f78c5ba3866dbd44108376e3b433c2949ce46ce44135bdee2e2"
ADDENDUM = "runs/2026-12-27_cb_pin_addendum.md"
ADDENDUM_SHA = "9e1e3899525e9cd3676782f5cf9be9f43cb47a8e446f16229dca47336a36dd0f"
RUNNER = "experiments/walk_light5.py"
HELPER = "src/simtheory/walk_light_xb5.py"
PIN = re.compile(r"^    ([0-9a-f]{64})  (\S+)$", re.M)
TARGET = "2ab98e4442bc542e0d2cf2a918cf630da8bca0d2786e5d40e3dc4c85b9ddac55"
SEED = 0xCB260000
WAVES: tuple[tuple[int, int, int], ...] = tuple((s, w, m) for s in (2, 3) for w, m in ((24, 1), (16, 1), (24, 2)))
DRIVES = tuple((s, up) for s in (2, 3) for up in (False, True))


def check_inputs(root, pins):
    for digest, name in pins:
        if sha256((root / name).read_bytes()).hexdigest() != digest:
            raise ValueError("pin mismatch " + name)


def verify_files(root=BASE):
    """Check live sources, then return the original CB manifest for the transcript."""
    data = (root / REG).read_bytes()
    if sha256(data).hexdigest() != REGISTERED:
        raise ValueError("CB registration mismatch")
    pins = PIN.findall(data.decode())
    if len(pins) != 7 or pins[-1][1] != RUNNER:
        raise ValueError("missing pins")
    check_inputs(root, pins[:-1])
    # Only the final declaration is superseded. Both files are mandatory.
    amendment = (root / ADDENDUM).read_bytes()
    if sha256(amendment).hexdigest() != ADDENDUM_SHA:
        raise ValueError("CB addendum mismatch")
    replacements = PIN.findall(amendment.decode())
    if [path for _, path in replacements] != [RUNNER, HELPER]:
        raise ValueError("invalid XB-5 pins")
    check_inputs(root, replacements)
    return [(REGISTERED, REG), *pins]


if __name__ == "__main__":
    verify_files()
    sys.path.insert(0, str(BASE))

from impl import walk_light_ref as ref  # noqa: E402
from simtheory import walk_light_xb5 as xb  # noqa: E402
from simtheory.contracts import rational_phase_walk, walk_light, walk_waves  # noqa: E402


def verify():
    pins = verify_files()
    modules = (ref, walk_light, walk_waves, rational_phase_walk, xb)
    paths = [path for _, path in pins[3:-1]] + [HELPER]
    for module, path in zip(modules, paths, strict=True):
        if not module.__file__ or Path(module.__file__).resolve() != (BASE / path).resolve():
            raise ValueError("wrong module " + path)
    xb.freeze()
    if (xb.STANDING, xb.DRIVEN, xb.MODES) != (WAVES, DRIVES, (0, 1, 2)):
        raise ValueError("XB-5 schedule")
    return pins


# Construct integer preparations independently of XB-5's fixed-point series.
@lru_cache(maxsize=1)
def pi_interval():
    def atan(d):
        total = sum(Fraction((-1) ** k, (2 * k + 1) * d ** (2 * k + 1)) for k in range(40))
        return total, total + Fraction(1, 81 * d**81)

    a, b = atan(5)
    c, d = atan(239)
    return 16 * a - 4 * d, 16 * b - 4 * c


SCALE = 1 << 128


@lru_cache(maxsize=256)
def cosine(turns):
    """Bound cos(turns*pi) by center/SCALE +/- radius/SCALE."""
    angle = abs((turns + 1) % 2 - 1)
    lo, hi = pi_interval()
    x = Fraction(int(angle * lo * SCALE), SCALE)
    term = total = Fraction(1)
    for k in range(1, 25):
        term *= -x * x / (2 * k * (2 * k - 1))
        total += term
    # Taylor through order 49. |cos'|<=1 also bounds the angle error.
    err = abs(term) * x * x / (49 * 50) + (angle * hi - x)
    return round(total * SCALE), int(err * SCALE) + 2


def certified(scale, *terms):
    center = radius = 0
    for coeff, angle in terms:
        mid, err = cosine(angle)
        center += coeff * mid
        radius += abs(coeff) * err
    low, high = (round(Fraction(scale * z, SCALE)) for z in (center - radius, center + radius))
    if low != high:
        raise ArithmeticError("unresolved pulse or drive rounding")
    return low


def transverse(values):
    return tuple((a, -a) for a in values)


def sheet(t, upper):
    def kernel(r):
        return comb(8, (r + 4) % 24)

    alpha = Fraction(t, 9 if upper else 40)
    beta = Fraction(1, 2) - alpha
    if upper:
        return transverse(certified(1 << 24, (kernel(r - 4), alpha), (-kernel(r), beta)) for r in range(24))
    return transverse(certified(1 << 24, (kernel(r), beta)) for r in range(24))


def lift(row, w):
    return tuple(row[(x + y) % w] for y in range(w) for x in range(w))


class Generator:
    def __init__(self, seed):
        self.state = seed

    def draw(self, size):
        mask = (1 << 64) - 1
        self.state = (self.state + 0x9E3779B97F4A7C15) & mask
        z = self.state
        z = ((z ^ (z >> 30)) * 0xBF58476D1CE4E5B9) & mask
        z = ((z ^ (z >> 27)) * 0x94D049BB133111EB) & mask
        return (z ^ (z >> 31)) % size

    def signed(self, radius):
        return self.draw(2 * radius + 1) - radius

    def pick(self, values):
        return values[self.draw(len(values))]


def frames(F):
    pool: list[ref.Pair] = []
    for x, y, d in ((1, 0, 1), (3, 4, 5), (5, 12, 13)):
        if F % d == 0:
            a, b = x * F // d, y * F // d
            pool.extend(((a, b), (-b, a), (-a, -b), (b, -a)))
    return pool


@dataclass(frozen=True)
class Case:
    key: str
    cfg: ref.Setup
    stripe: int
    sources: tuple
    m: int = 0
    upper: bool | None = None


def seeded(i):
    rng = Generator(SEED + i)
    stripe = i % 2
    w = rng.pick((4, 8, 12))
    h = w if stripe else rng.pick((4, 8))
    p = rng.pick((20, 24, 32, 44, 64))
    F = rng.pick((1, 5, 13, 65, 65535))
    n = w if stripe else w * h
    radius = 1 << (p - 16)
    pulse = tuple((rng.signed(radius), rng.signed(radius)) for _ in range(n))
    pool = frames(F)
    frame = tuple(rng.pick(pool) for _ in range(n))
    if stripe:
        pulse, frame = lift(pulse, w), lift(frame, w)
    cfg = ref.Setup(w, h, p, 1 + i // 3 % 3, i % 3, F, pulse, frame)
    sources = []
    for _ in range(6):
        u, v, *z = (rng.signed(radius // 2) for _ in range(n + 2))
        source = []
        for k in range(n):
            left = (k - 1) % w if stripe else k // w * w + (k - 1) % w
            down = (k - 1) % w if stripe else (k - w) % n
            source.append((u + z[k] - z[down], v + z[left] - z[k]))
        if not any(x or y for x, y in source):
            raise ValueError("empty random drive")
        sources.append(tuple(source))
    return Case(f"seed={SEED + i:#x}", cfg, stripe, tuple(sources))


def standing(s, w, m, mode):
    line = transverse(certified(1 << 32, (1, Fraction(2 * m * r, w))) for r in range(w))
    cfg = ref.Setup(w, w, 44, s, mode, 1, lift(line, w), ((1, 0),) * (w * w))
    return Case(f"s={s},W={w},m={m},mode={mode}", cfg, 1, (None,) * 80, m)


def driven(s, upper):
    cfg = ref.Setup(24, 24, 44, s, 0, 1, ((0, 0),) * 576, ((1, 0),) * 576)
    src = tuple(sheet(t, upper) for t in range(1, 129))
    return Case(f"s={s},upper={int(upper)}", cfg, 1, src, upper=upper)


class Difference(Exception):
    """The message names the field and its first unequal component."""


def describe(x):
    if type(x) is int and x.bit_length() > 128:
        return f"bits={x.bit_length()},sha256={sha256(ref.encode(x)).hexdigest()}"
    if type(x) is tuple:
        return f"tuple[{len(x)}]"
    if type(x) is bytes:
        return x.hex()
    return repr(x)


def same(name, a, b):
    if type(a) is type(b):
        if type(a) is tuple:
            if len(a) == len(b):
                for i, (x, y) in enumerate(zip(a, b, strict=True)):
                    same(f"{name}[{i}]", x, y)
                return
        elif a == b:
            return
    raise Difference(f"{name} expected={describe(a)} actual={describe(b)}")


def to_production(c):
    return walk_light.Setup(walk_light.Mesh(c.W, c.H), c.p, c.s, c.mode, c.frame, c.F, c.pulse, c.q)


def guarded(side, fn, *args):
    try:
        return fn(*args)
    except Exception as exc:
        raise Difference(f"{side} {type(exc).__name__}: {exc}") from exc


def start_pair(case):
    c = case.cfg
    a = guarded("reference.start", ref.Light.start, c, case.stripe)
    if case.m or case.upper is not None:
        b = guarded("production.launch", xb.launch, c.s, c.W, case.m, c.mode)
    else:
        cfg = guarded("production.setup", to_production, c)
        b = guarded("production.start", walk_light.Light.start, cfg, case.stripe)
    same("full.frame", c.frame, b.cfg.frames)
    same("full.pulse", c.pulse, b.cfg.pulse)
    same("q", c.q, b.cfg.q)
    return a, b


def advance(case, t, a, b):
    src = case.sources[t - 1]
    other = src
    if case.upper is not None:
        other = guarded("production.sheets", xb.sheets, t, case.upper)
        same("source", src, other)
    return guarded("reference.step", a.step, src), guarded("production.step", b.step, other)


def compare(a, b, t):
    g, c = a.grid, b.cfg
    for key, x, y in (
        ("rule", ref.RULE, walk_light.RULE),
        ("W", g.W, c.mesh.w),
        ("H", g.H, c.mesh.h),
        ("stripe", g.stripe, b.stripe),
        ("p", g.p, c.p),
        ("s", g.s, c.s),
        ("mode", g.mode, c.mode),
        ("F", g.F, c.F),
        ("reference.t", t, a.t),
        ("production.t", t, b.t),
        ("L", a.L, b.L),
        ("work", a.work, b.work),
        ("external", a.external, b.external),
        ("copies", g.copies, b.copies),
        ("neighbors", g.nbr, b.mesh.near),
        ("frame", g.frame, c.frames[: len(g.nbr)]),
        ("pulse", g.pulse, c.pulse[: len(g.nbr)]),
        ("e", a.e, b.e),
        ("v", a.v, b.v),
        ("psi", a.psi, tuple(o.psi for o in b.psi)),
        ("b", a.b, b.b),
        ("B", a.B, b.B),
        ("rho", a.rho, b.rho),
        ("j", a.j, b.j),
        ("energy", a.energy, b.energy),
    ):
        same(key, x, y)
    left = guarded("reference.root", a.root)
    right = guarded("production.root", b.state_root)
    same("root", left, right)
    same("root length", 32, len(left))
    return left, right


@dataclass
class Row:
    key: str
    sites: int
    steps: int
    left: list[bytes] = field(default_factory=list)
    right: list[bytes] = field(default_factory=list)
    active: bool = False
    magnetic: bool = False
    error: str = ""


def check_transverse(a):
    for name in ("e", "v", "j"):
        for i, (x, y) in enumerate(getattr(a, name)):
            same(f"{name}[{i}].transverse", -x, y)
    same("uniform rho", ((a.B >> 6) * a.grid.s**2,) * len(a.e), a.rho)


def replay(cases):
    """Keep a standing triplet together for direct field comparisons."""
    rows = [Row(c.key, c.cfg.W if c.stripe else c.cfg.W * c.cfg.H, len(c.sources)) for c in cases]
    states: dict[int, tuple[ref.Light, walk_light.Light]] = {}
    distinct = False
    for t in range(rows[0].steps + 1):
        for i, (case, row) in enumerate(zip(cases, rows, strict=True)):
            if row.error:
                continue
            try:
                a, b = start_pair(case) if not t else advance(case, t, *states[i])
                states[i] = a, b
                left, right = compare(a, b, t)
                if case.m or case.upper is not None:
                    check_transverse(a)
                row.left.append(left)
                row.right.append(right)
                row.active |= any(x or y for x, y in a.j)
                row.magnetic |= any(a.b)
                if case.m and case.cfg.mode == ref.PHASE_OFF and row.active:
                    raise Difference("phase-off current")
            except Exception as exc:
                row.error = f"{row.key} tick={t} {type(exc).__name__} {exc}"
        if len(rows) == 3 and not any(r.error for r in rows):
            full, off, plain = (states[i][0] for i in range(3))
            try:
                same("controls.e", off.e, plain.e)
                same("controls.b", off.b, plain.b)
                distinct |= (full.e, full.b) != (off.e, off.b)
            except Difference as exc:
                rows[2].error = f"{rows[2].key} tick={t} {exc}"
    if len(rows) == 3:
        for mode, row in enumerate(rows):
            if not row.error and (not row.magnetic or row.active != (mode != 2)):
                row.error = f"{row.key} tick={row.steps} magnetic/current gate"
        if not distinct and not any(r.error for r in rows):
            rows[0].error = f"{rows[0].key} tick={rows[0].steps} no field difference"
    return rows


def job(index):
    if index < 6:
        s, w, m = WAVES[index]
        return replay([standing(s, w, m, mode) for mode in range(3)])
    if index < 10:
        return replay([driven(*DRIVES[index - 6])])
    return replay([seeded(index - 10)])


def nested(groups, side):
    """XB-5 uses mode fastest inside each of six standing triples."""
    outer = sha256()
    for group in groups[:10]:
        inner = sha256()
        for roots in zip(*(getattr(r, side) for r in group), strict=True):
            for root in roots:
                inner.update(root)
        outer.update(inner.digest())
    return outer.hexdigest()


def summarize(label, rows):
    steps = sum(r.steps for r in rows)
    sites = sum(r.sites * (r.steps + 1) for r in rows)
    moves = sum(r.sites * r.steps for r in rows)
    print(
        f"{label} histories={len(rows)} transitions={steps} slices={steps + len(rows)} "
        f"gauss_sites={sites} continuity_sites={moves} "
        f"channel_pairs={4 * sites} oriented_edges={2 * moves} differences=0"
    )
    for side, name in (("left", "reference"), ("right", "production")):
        stream = sha256()
        for r in rows:
            for root in getattr(r, side):
                stream.update(root)
        print(f"{label} {name}_roots_sha256={stream.hexdigest()}")


def report(groups):
    same("group sizes", (3,) * 6 + (1,) * 260, tuple(map(len, groups)))
    rows = [row for group in groups for row in group]
    same("distinct rows", 278, len({r.key for r in rows}))
    failed = False
    for r, steps in zip(rows, (80,) * 18 + (128,) * 4 + (6,) * 256, strict=True):
        if r.error:
            print("FAIL", r.error)
            failed = True
        elif (r.steps, len(r.left), len(r.right)) != (steps, steps + 1, steps + 1):
            print(f"FAIL {r.key} tick={min(len(r.left), len(r.right))} incomplete")
            failed = True
        elif r.left != r.right:
            t = next(i for i, (x, y) in enumerate(zip(r.left, r.right, strict=True)) if x != y)
            print(f"FAIL {r.key} tick={t} root stream")
            failed = True
    if failed:
        print("CB differential=FAIL")
        return 1
    print(f"first_seed={SEED:#x} last_seed={SEED + 255:#x}")
    print("seeded genesis_sha256=" + sha256(b"".join(r.left[0] for r in rows[22:])).hexdigest())
    for label, part in (("standing", rows[:18]), ("driven", rows[18:22]), ("seeded", rows[22:]), ("all", rows)):
        summarize(label, part)
    for side, name in (("left", "reference"), ("right", "production")):
        digest = nested(groups, side)
        print(f"XB-5 {name}_roots_sha256={digest}")
        same(f"XB-5 {name}", TARGET, digest)
    print("CB differential=PASS")
    return 0


def main():
    for digest, name in verify():
        print("sha256", digest, name, flush=True)
    count = min(9, os.cpu_count() or 1)
    with ProcessPoolExecutor(max_workers=count, initializer=verify) as pool:
        # Start the longer driven rows first. Collect in registered order.
        jobs = {i: pool.submit(job, i) for i in (*range(6, 10), *range(6), *range(10, 266))}
        groups = []
        errors = []
        for i in range(266):
            try:
                groups.append(jobs[i].result())
            except Exception as exc:
                if i < 6:
                    label = f"standing={WAVES[i]}"
                elif i < 10:
                    label = f"driven={DRIVES[i - 6]}"
                else:
                    label = f"seed={SEED + i - 10:#x}"
                errors.append(f"FAIL {label} preparation or worker failure {type(exc).__name__} {exc}")
    verify()
    if errors:
        for row in (r for g in groups for r in g if r.error):
            print("FAIL", row.error)
        print(*errors, "CB differential=FAIL", sep="\n")
        return 1
    return report(groups)


if __name__ == "__main__":
    raise SystemExit(main())
