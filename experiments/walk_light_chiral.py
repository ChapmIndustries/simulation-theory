"""DB. Compare two analytic predictions to independent integer plane-wave histories."""

from __future__ import annotations

import os
import sys
from concurrent.futures import ProcessPoolExecutor
from dataclasses import dataclass
from hashlib import sha256
from itertools import combinations, product
from math import asin, cos, hypot, isfinite, pi, sin
from pathlib import Path

import numpy as np

from simtheory.contracts.rational_phase_walk import FULL, PHASE_OFF, encode
from simtheory.contracts.walk_waves import require

REG = Path(__file__).resolve().parents[1] / "runs/2026-12-26_walk_light_chiral_REGISTRATION.md"
DIGEST = "e7cdac7e7f7cfe4b76dede41e256a216a7a3acd308bb57ed0945e0c760205373"
BINS = ((8, 0), (8, 3), (4, 2), (5, 3), (4, 3), (4, 4))
ROWS = tuple((s, a, b) for s in (1, 2) for a, b in BINS)
G = 355 / 904
T = 64


def freeze(path: Path = REG) -> dict:
    data = path.read_bytes()
    require(sha256(data).hexdigest() == DIGEST, "DB registration mismatch")
    poles = {}
    for line in data.decode().splitlines():
        if line.startswith(("| 1 |", "| 2 |")):
            s, a, b, wp, wm, _ = line.strip("|").split("|")
            poles[int(s), int(a), int(b)] = float(wp), float(wm)
    require(tuple(poles) == ROWS, "registered rows")
    return poles


@dataclass(frozen=True)
class Case:
    s: int
    a: int
    b: int
    mode: int = FULL

    @property
    def k(self) -> tuple[float, float]:
        return pi * self.a / 16, pi * self.b / 16

    @property
    def row(self) -> tuple[int, int, int]:
        return self.s, max(abs(self.a), abs(self.b)), min(abs(self.a), abs(self.b))

    @property
    def n(self) -> float:
        return self.s**2 / 64


def orbit(s: int, a: int, b: int, mode: int) -> tuple[Case, ...]:
    return tuple(
        dict.fromkeys(Case(s, i * x, j * y, mode) for x, y in ((a, b), (b, a)) for i, j in product((1, -1), repeat=2))
    )


CASES = tuple(c for row in ROWS for mode in (FULL, PHASE_OFF) for c in orbit(*row, mode))


def polar(c: Case) -> np.ndarray:
    """Two orthogonal directions at link tails. Equal length, T first."""
    x, y = np.exp(1j * np.array(c.k))
    return np.array([[1 - 1 / y, 1 / x - 1], [x - 1, y - 1]])


def tangent(c: Case) -> np.ndarray:
    """Rows of the tail-coordinate map on (E,theta,H,a+,b+,a-,b-)."""
    h = np.exp(1j * np.array(c.k))[:, None]
    basis = np.eye(13, dtype=complex)
    e, theta, mag = basis[:2], basis[2:4], basis[4]
    ap, bp, am, bm = basis[5:].reshape(4, 2, 13)
    mean = np.full((2, 2), 0.5)
    diff = np.eye(2) - mean
    pp, qp = mean @ ap - diff @ bp, diff @ ap + mean @ bp
    pm, qm = mean @ am - diff @ bm, diff @ am + mean @ bm
    kick = theta - (G if c.mode == FULL else 0) * e
    d = polar(c)[0]
    new_h = mag - (d.conj() @ e) / 4
    current = (c.n / 2) * (pp - h * pm)
    new_e = e + d[:, None] * new_h - current
    return np.vstack((new_e, kick, new_h, pp / h, (qp + kick) / h, h * pm, h * qm - kick))


def secular(c: Case, w: float) -> tuple[float, float]:
    """Deflated quintic F and distance from a bare-walk denominator zero."""
    x, y = c.k
    a, C = (x + y) / 2, cos((x - y) / 2)
    u, U = cos(w), cos(a)
    r = G * c.n if c.mode == FULL else 0.0
    xp, xm = cos(w + a), cos(w - a)

    def q(z):
        return 4 * z**2 - 4 * C * z + 2 * C**2 - 2

    qp, qm = q(xp), q(xm)
    cross = (3 + C**2 - 4 * C * xp) * qm + (3 + C**2 - 4 * C * xm) * qp
    value = (2 * u - 1 - C * U) * qp * qm - r * cross / 4 - r**2 * (1 + u) * (1 - C**2) / 2
    return value, min(abs(qp), abs(qm))


def pole(c: Case, m: np.ndarray, initial: np.ndarray) -> float:
    """Use spectral projections, never a measured line or a nearest-target search."""
    if c.mode == PHASE_OFF:
        x, y = c.k
        return 2 * asin(hypot(sin(x / 2), sin(y / 2)) / 2)
    z, right = np.linalg.eig(m)
    roots, left = np.linalg.eig(m.T)
    options = []
    for i, v in enumerate(z):
        w = float(np.angle(v))
        if not (0.02 <= w <= 1.2 and abs(abs(v) - 1) <= 1e-8):
            continue
        # Non-simple dark eigenvalues are not candidates for an isolated pole.
        if np.count_nonzero(abs(z - v) < 1e-8) != 1:
            continue
        l = left[:, np.argmin(abs(roots - v))]
        r = right[:, i]
        weight = np.vdot(initial, r) * (l @ initial) / ((l @ r) * np.vdot(initial, initial))
        options.append((float(abs(weight)), -w))
    require(bool(options), "no bright pole")
    w = -max(options)[1]
    f, margin = secular(c, w)
    require(abs(f) <= 1e-10 and margin > 1e-6, "quintic or singular denominator")
    return w


@dataclass(frozen=True)
class Line:
    w: float
    radius: float
    amplitude: float
    residual: float

    def sound(self) -> bool:
        return (
            all(map(isfinite, (self.w, self.radius, self.amplitude, self.residual)))
            and abs(self.radius - 1) <= 0.01
            and self.amplitude >= 0.1
            and self.residual <= 0.02
        )


def fit(samples: np.ndarray, cutoff: float = 0.0001) -> Line:
    """Blind matrix pencil on a single, real, untapered record."""
    y = np.asarray(samples, dtype=float)
    require(y.shape == (65,) and np.isfinite(y).all() and np.any(y), "bad series")
    windows = np.lib.stride_tricks.sliding_window_view(y, 33)
    u, s, vt = np.linalg.svd(windows[:-1], full_matrices=False)
    rank = int(np.sum(s > cutoff * s[0]))
    pencil = ((u[:, :rank].T @ windows[1:]) @ vt[:rank].T) / s[:rank]
    z = np.linalg.eigvals(pencil).astype(complex)
    design = z[None, :] ** np.arange(65)[:, None]
    coeff = np.linalg.lstsq(design, y, rcond=None)[0]
    residual = float(np.linalg.norm(y - design @ coeff) / np.linalg.norm(y))
    lines = [
        Line(float(np.angle(v)), float(abs(v)), float(abs(a)), residual)
        for v, a in zip(z, coeff, strict=True)
        if 0.02 <= np.angle(v) <= 1.2
    ]
    require(bool(lines), "no positive line")
    return min(lines, key=lambda line: (-line.amplitude, line.w))


@dataclass(frozen=True)
class Signal:
    line: Line
    leak: float
    legacy: float


def readout(c: Case, electric: np.ndarray) -> Signal:
    transverse, longitudinal = polar(c).conj() @ electric.T
    require(abs(transverse[0]) > 0, "dark launch")
    y = (transverse / transverse[0]).real
    leak = float(np.linalg.norm(longitudinal) / np.linalg.norm(transverse))
    legacy = fit(y, 0.001).w if c.row == (2, 4, 2) and c.mode == FULL else 0.0
    return Signal(fit(y), leak, legacy)


@dataclass(frozen=True)
class Prediction:
    w: float
    ref: Signal


def predict(c: Case, centers: dict) -> Prediction:
    m = tangent(c)
    state = np.r_[polar(c)[0], np.zeros(11)]
    w = pole(c, m, state)
    if c.mode == FULL:
        require(abs(w - centers[c.row][int(c.a * c.b < 0)]) <= 1e-8, f"wrong pole {c}")
    fields = []
    for _ in range(T + 1):
        fields.append(state[:2])
        state = m @ state
    return Prediction(w, readout(c, np.array(fields)))


def predictions() -> dict[Case, Prediction]:
    centers = freeze()
    table = {c: predict(c, centers) for c in CASES}
    print("DB registration_sha256=" + DIGEST)
    print("s a b vacuum pole+ pole- split linear+ linear- split_L LT+ LT-")
    for s, a, b in ROWS:
        p, m = table[Case(s, a, b)], table[Case(s, a, -b)]
        v = table[Case(s, a, b, PHASE_OFF)].w
        x, y = p.ref.line.w, m.ref.line.w
        print(
            f"{s} {a} {b} {v:.9f} {p.w:.9f} {m.w:.9f} {m.w - p.w:+.9f} "
            f"{x:.9f} {y:.9f} {y - x:+.9f} {p.ref.leak:.6f} {m.ref.leak:.6f}"
        )
    print("predictions=160", flush=True)
    return table


@dataclass(frozen=True)
class Record:
    case: Case
    actual: Signal
    ticks: int
    digest: bytes


def measure(c: Case) -> Record:
    from simtheory.walk_light_cyclic import start

    w = start(c.a, c.b, c.s, c.mode)
    phases = np.exp((-2j * pi / w.size) * np.arange(w.size)) / w.size
    fields = []
    current = magnetic = False
    digest = sha256()
    for t in range(T + 1):
        if t:
            w = w.step()
        require(w.t == t, "skipped tick")
        magnetic |= any(w.b)
        current |= any(x or y for x, y in w.j)
        # Divide Python integers first. Neither cast the huge numerator to
        # float nor feed any readout back to the recurrence.
        fields.append(phases @ np.array([(x / w.B, y / w.B) for x, y in w.e]))
        for x, y in w.e:
            digest.update(encode(x))
            digest.update(encode(y))
    require(magnetic and current == (c.mode == FULL), "inactive field or bad control")
    return Record(c, readout(c, np.array(fields)), w.t, digest.digest())


def frequency_ok(p: Prediction, a: Signal) -> bool:
    return (
        p.ref.line.sound()
        and a.line.sound()
        and abs(a.line.w - p.ref.line.w) <= 1e-4
        and abs(a.line.w - p.w) <= 0.005 * p.w
    )


def split_ok(measured: float, expected: float) -> bool:
    return abs(measured - expected) <= max(1e-4, 0.02 * abs(expected))


def degenerate(x: Case, y: Case) -> bool:
    if x.row != y.row or x.mode != y.mode:
        return False
    return x.mode == PHASE_OFF or x.a * x.b == y.a * y.b


def mirror(x: Case, y: Case) -> bool:
    if x.s != y.s or x.mode != y.mode:
        return False
    return (x.a, x.b) in ((-y.a, y.b), (y.a, -y.b))


def pair_check(x: Case, y: Case, delta: tuple[float, float, float]) -> bool:
    pole_diff, linear_diff, measured = delta
    if degenerate(x, y) and not all(abs(v) <= 1e-9 for v in delta):
        return False
    if mirror(x, y):
        if x.mode == FULL and x.a * x.b and pole_diff * measured <= 0:
            return False
        return split_ok(measured, pole_diff) and split_ok(measured, linear_diff)
    return True


def score(pred: dict[Case, Prediction], records: list[Record]) -> bool:
    require(
        tuple(r.case for r in records) == CASES and tuple(pred) == CASES and len(set(CASES)) == 160, "incomplete design"
    )
    require(all(r.ticks == 64 and len(r.digest) == 32 for r in records), "incomplete record")
    obs = {r.case: r.actual for r in records}
    triples = {c: (pred[c].w, pred[c].ref.line.w, obs[c].line.w) for c in CASES}
    eq: list[float] = []
    splits: list[tuple[float, float]] = []
    bad: list[str] = []
    print("s a b actual+ actual- split err_pole err_linear LT+ LT- vacuum gate")
    for s, a, b in ROWS:
        before = len(bad)
        for mode in (FULL, PHASE_OFF):
            group = orbit(s, a, b, mode)
            for c in group:
                if not frequency_ok(pred[c], obs[c]):
                    bad.append(f"line {c}")
            for x, y in combinations(group, 2):
                dx, dy = triples[x], triples[y]
                d = (dy[0] - dx[0], dy[1] - dx[1], dy[2] - dx[2])
                if degenerate(x, y):
                    eq.append(max(map(abs, d)))
                if mirror(x, y):
                    splits.append((abs(d[2] - d[0]), abs(d[2] - d[1])))
                if not pair_check(x, y, d):
                    bad.append(f"pair {x} {y} {d}")
        p, m = Case(s, a, b), Case(s, a, -b)
        dp, dl, da = (v - u for u, v in zip(triples[p], triples[m], strict=True))
        plus, minus, off = obs[p], obs[m], obs[Case(s, a, b, PHASE_OFF)]
        print(
            f"{s} {a} {b} {plus.line.w:.9f} {minus.line.w:.9f} {da:+.9f} "
            f"{abs(da - dp):.2e} {abs(da - dl):.2e} {plus.leak:.6f} {minus.leak:.6f} "
            f"{off.line.w:.9f}",
            "PASS" if before == len(bad) else "FAIL",
        )
    ne, se = Case(2, 4, 2), Case(2, 4, -2)
    print(
        f"XB6_cutoff linear={pred[se].ref.legacy - pred[ne].ref.legacy:.9f} "
        f"measured={obs[se].legacy - obs[ne].legacy:.9f}"
    )
    print(
        f"reflections={len(splits)} max_abs_pole={max(v[0] for v in splits):.2e} "
        f"max_abs_linear={max(v[1] for v in splits):.2e}"
    )
    print(f"degeneracies={len(eq)} all_within_1e-9={int(max(eq) <= 1e-9)}")
    print(
        f"histories={len(records)} ticks={sum(r.ticks for r in records)} "
        f"electric_sha256={sha256(b''.join(r.digest for r in records)).hexdigest()}"
    )
    for failure in bad:
        print("FAIL", failure)
    print("DB_sweep=" + ("FAIL" if bad else "PASS"))
    return not bad


def main() -> int:
    require(sys.argv[1:] in ([], ["--predict"]), "usage: walk_light_chiral.py [--predict]")
    table = predictions()
    if sys.argv[1:]:
        return 0
    with ProcessPoolExecutor(max_workers=min(8, os.cpu_count() or 1)) as pool:
        return 0 if score(table, list(pool.map(measure, CASES))) else 1


if __name__ == "__main__":
    sys.exit(main())
