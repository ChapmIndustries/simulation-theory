"""XB-1. From the root run PYTHONPATH=src python experiments/walk_plasma.py."""

from __future__ import annotations

import hashlib
import sys
from dataclasses import dataclass
from fractions import Fraction
from pathlib import Path
from typing import NamedTuple

from simtheory.contracts.backreaction import BackreactingBlock as Block
from simtheory.contracts.lattice_em import RULESET_PLASMA, EMState
from simtheory.contracts.quantum_walk_gauge import Coin, Layer, rotate

REGISTRATION = Path(__file__).resolve().parents[1] / "runs/2026-12-25_walk_plasma_REGISTRATION.md"
DIGEST = "21ba62facb1d7fdd0a59b7899f31528ea39732589a7325d97c8e20dd6518293e"
SIDE, TICKS, K = 4, 32, 1 << 32
SITES = tuple((x, y) for y in range(SIDE) for x in range(SIDE))
MODES = ("full", "source-off", "phase-off")
SCALES = (1, 2, 3)
FIELDS = {"O": (0, 0), "D": (4, -4), "T": (0, 0), "A": (4, 0), "F": (0, 0)}
REST: Coin = ((128, 1), (1, -128), (128, 1), (1, -128))
TILT: Coin = ((128, 1), (-1, -128), (128, -1), (1, -128))
CHECK: Coin = ((129, 0), (0, -128), (128, 0), (0, -129))
MIX = Layer(mix=True)
SHORT = (Layer(), MIX, MIX)
LONG = (MIX,) * TICKS


class InvalidRun(ValueError):
    """Integrity checks must also run under python -O."""


def require(ok: bool, why: str) -> None:
    if not ok:
        raise InvalidRun(why)


def check_registration(path: Path) -> None:
    require(hashlib.sha256(path.read_bytes()).hexdigest() == DIGEST, "XB-1 registration mismatch")


@dataclass(frozen=True)
class Case:
    arm: str
    s: int
    mode: str

    @property
    def units(self) -> int:
        return 0 if self.mode == "source-off" else (4 if self.arm == "F" else K)

    @property
    def charge(self) -> int:
        return int(self.mode != "phase-off")

    @property
    def weight(self) -> int:
        return 66050 if self.arm == "F" else 65540 * self.s**2

    @property
    def density(self) -> int:
        return self.units * self.weight

    @property
    def layers(self) -> tuple[Layer, ...]:
        return SHORT if self.arm == "F" else LONG

    def inject(self) -> Block:
        em = EMState.vacuum(SIDE, SIDE, RULESET_PLASMA)
        coin = {"T": TILT, "F": CHECK}.get(self.arm, REST)
        cells = {}
        for x, y in SITES:
            em.ex[y][x], em.ey[y][x] = FIELDS[self.arm]
            a, b, c, d = (rotate((u * self.s, v * self.s), x - y) for u, v in coin)
            cells[x, y] = (a, b, c, d)
        return Block.start(em, cells, charge=self.charge, units=self.units)


CASES = tuple(Case(arm, s, mode) for arm in "ODTAF" for s in ((1,) if arm == "F" else SCALES) for mode in MODES)


class Sample(NamedTuple):
    v: Fraction
    ex: int
    ey: int


Trace = tuple[Sample, ...]
Records = dict[Case, Trace]


def norm(z: tuple[int, int]) -> int:
    return z[0] ** 2 + z[1] ** 2


def audit(case: Case, t: int, state: Block, prev: Block | None) -> Sample | None:
    """Read arrivals independently of the field update, including the periodic seams."""
    em, w = state.em, state.walk
    m = sum(layer.mix for layer in case.layers[:t])
    label = f"{case} t={t}"
    require((em.tick, w.t, w.mixes, w.charge, state.units) == (t, t, m, case.charge, case.units), f"clock {label}")
    require(w.n0 == len(SITES) * case.weight and w.weight() == w.n0 << m, f"norm {label}")
    require(state.scale << m == case.units, f"charge scale {label}")
    require(not any(map(any, state.gauss_residuals())), f"Gauss {label}")
    require(not any(any(map(any, grid)) for grid in (em.bz, em.pos, em.neg, em.px, em.py)), f"vacuum {label}")
    old = prev.em if prev is not None else None
    ex, ey = em.ex[0][0], em.ey[0][0]
    weight = case.weight << m
    first = None
    for x, y in SITES:
        require(state.background[y][x] == -case.density and w.site_weight((x, y)) == weight, f"density {label}")
        require((em.ex[y][x], em.ey[y][x]) == (ex, ey), f"uniform E {label}")
        links = w.links.ax[y][x], w.links.ay[y][x]
        if old is None or prev is None:
            require(links == (0, 0) and (ex, ey) == FIELDS[case.arm], f"genesis {label}")
            continue
        a = prev.walk.links
        ox, oy = old.ex[y][x], old.ey[y][x]
        require(ox % 4 == oy % 4 == 0, f"sector {label}")
        require(links == ((a.ax[y][x] - ox // 4) % 4, (a.ay[y][x] - oy // 4) % 4), f"links {label}")
        here = w.cells[x, y]
        dx = norm(w.cells[(x + 1) % SIDE, y][0]) - norm(here[2])
        dy = norm(w.cells[x, (y + 1) % SIDE][1]) - norm(here[3])
        if first is None:
            first = dx
        require(dx == first and dy == -dx, f"oriented crossings {label}")
        require((ox - ex, oy - ey) == (state.scale * dx, state.scale * dy), f"Ampere {label}")
    return None if first is None else Sample(Fraction(first, weight), ex, ey)


def measure(case: Case) -> tuple[Trace, bytes]:
    """Lockstep replay from a second injection. No measured value controls a layer."""
    a, b = case.inject(), case.inject()
    roots = bytearray()
    samples = []
    parent = None
    for t in range(len(case.layers) + 1):
        if t:
            layer = case.layers[t - 1]
            parent, a, b = a, a.step(layer), b.step(layer)
        root = a.state_root()
        require(a == b and root == b.state_root(), f"replay {case} t={t}")
        roots.extend(root)
        sample = audit(case, t, a, parent)
        if sample is not None:
            samples.append(sample)
    require(len(samples) == len(case.layers), f"length {case}")
    return tuple(samples), bytes(roots)


def predict(case: Case) -> Trace:
    """Registered words starting at t=1. This function never steps the model."""
    word: tuple[int, ...] = (0,)
    den = 1
    if case.arm == "T":
        word, den = (-128, 0, 128, 0), 16385
    elif case.arm == "A" and case.charge:
        word, den = (0, 1, 0, 0, 0, -1, 0, 0), 2
    elif case.arm == "F":
        word, den = (257, 0, 257 if case.mode == "full" else -257), 66050
    ex, ey = FIELDS[case.arm]
    out = []
    for i in range(len(case.layers)):
        v = Fraction(word[i % len(word)], den)
        j = case.density * v
        require(j.denominator == 1, "fractional target")
        ex -= j.numerator
        ey += j.numerator
        out.append(Sample(v, ex, ey))
    return tuple(out)


def period(values: tuple[Fraction, ...] | tuple[int, ...]) -> int:
    """0 is DC and -1 is unresolved. A partial last cycle must also agree."""
    require(len(values) == TICKS, "period requires all 32 samples")
    if len(set(values)) == 1:
        return 0
    for p in range(2, 11):
        if values[:-p] == values[p:]:
            return p
    return -1


def velocities(trace: Trace) -> tuple[Fraction, ...]:
    return tuple(row.v for row in trace)


def periods(trace: Trace) -> tuple[int, int]:
    return period(velocities(trace)), period(tuple(row.ex for row in trace))


def target_periods(c: Case) -> tuple[int, int]:
    v = {"T": 4, "A": 8 * c.charge}.get(c.arm, 0)
    return v, v if c.units else 0


def plasma(records: Records, arm: str) -> tuple[bool, str]:
    """Evaluate the physical signature from observations alone."""
    require(arm in ("D", "T"), "unregistered plasma arm")
    ps = []
    distinct = []
    for s in SCALES:
        full, off, blind = (records[Case(arm, s, mode)] for mode in MODES)
        p, field = periods(full)
        ps.append(p if p > 0 and field == p else 0)
        distinct.append(velocities(full) not in (velocities(off), velocities(blind)))
    ordered = ps[0] > ps[1] > ps[2] > 0
    ratios = ordered and all(10 * abs(ps[0] - s * ps[s - 1]) <= s * ps[s - 1] for s in (2, 3))
    info = f"resolved={sum(p > 0 for p in ps)}/3 distinct={sum(distinct)}/3 ordered={int(ordered)} ratios={int(ratios)}"
    return ratios and all(distinct), info


def verdict(ok: bool) -> str:
    return "PASS" if ok else "FAIL"


def show_periods(ps: tuple[int, int]) -> str:
    return "/".join({0: "DC", -1: "?"}.get(p, str(p)) for p in ps)


def report(records: Records, root_sha: str) -> tuple[str, bool]:
    lines = [
        f"XB-1 registration_sha256={DIGEST}",
        f"integrity=PASS histories={len(records)} steps={sum(map(len, records.values()))} replay=PASS",
        f"roots_sha256={root_sha}",
        "arm s mode n predicted_P(v/Ex) observed_P(v/Ex) min_v max_v min_Ex max_Ex samples",
    ]
    matched = controls = sensitivity = True
    for c in CASES:
        trace = records[c]
        expected = predict(c)
        vs = velocities(trace)
        fields = tuple(row.ex for row in trace)
        prefix = f"{c.arm} {c.s} {c.mode} {c.density}"
        if c.arm == "F":
            obs = tuple(c.weight * v for v in vs)
            stats = "Wv=" + ",".join(map(str, obs)) + " Ex=" + ",".join(map(str, fields))
            ok = trace == expected
            sensitivity &= ok
        else:
            target, seen = target_periods(c), periods(trace)
            stats = f"{show_periods(target)} {show_periods(seen)} {min(vs)} {max(vs)} {min(fields)} {max(fields)}"
            ok = trace == expected and target == seen
        lines.append(f"{prefix} {stats} {verdict(ok)}")
        for t, (actual, wanted) in enumerate(zip(trace, expected, strict=True), 1):
            if actual != wanted:
                lines.append(f"  t={t} got={actual} predicted={wanted}")
        matched &= ok
        if c.mode != "full" or c.arm == "O":
            controls &= ok
    lines.append(
        f"controls={verdict(controls)} sensitivity={verdict(sensitivity)} exact_predictions={verdict(matched)}"
    )
    detected = False
    for arm in ("D", "T"):
        passed, reason = plasma(records, arm)
        detected |= passed
        lines.append(f"signature_{arm}={verdict(passed)} {reason}")
    signature = verdict(detected) if controls and sensitivity else "INVALID"
    lines.append(f"plasma_signature={signature} dilute_limit=INACCESSIBLE")
    return "\n".join(lines) + "\n", matched and not detected


def main() -> int:
    check_registration(REGISTRATION)
    records = {}
    roots = hashlib.sha256()
    for case in CASES:
        trace, data = measure(case)
        records[case] = trace
        roots.update(data)
    transcript, as_registered = report(records, roots.hexdigest())
    sys.stdout.buffer.write(transcript.encode("ascii"))
    return 0 if as_registered else 1


if __name__ == "__main__":
    raise SystemExit(main())
