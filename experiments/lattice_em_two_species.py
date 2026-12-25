"""WB measurements. Run PYTHONPATH=src python experiments/lattice_em_two_species.py."""

from __future__ import annotations

import hashlib
import math
from dataclasses import dataclass
from pathlib import Path

from simtheory.contracts import lattice_em_two_species as wb
from simtheory.contracts.lattice_em import MASS, RULESET_PLASMA, EMState

PLAN = Path(__file__).resolve().parents[1] / "runs/2026-12-25_two_species_REGISTRATION.md"
PLAN_SHA256 = "db27e3e80229b78e8c5a1307042aec1121c412af1597bce07b5f677de9ee1ec5"
# (mass ratio or fixed sentinel, wavenumber index, pressure coefficient)
SERIES = {
    "C0": (0, 2, 0),
    "C16": (16, 2, 0),
    "C64": (64, 2, 0),
    "A1": (16, 1, 1),
    "A2": (16, 2, 1),
    "A3": (16, 3, 1),
    "A4": (16, 4, 1),
}
STEPS = {**dict.fromkeys(SERIES, 1024), "Z": 64, "D": 24, "L": 1}
N = MASS // 8
State = wb.TwoSpeciesState


def require(ok: bool, message: str) -> None:
    if not ok:
        raise RuntimeError(message)


def check_registration() -> str:
    digest = hashlib.sha256(PLAN.read_bytes()).hexdigest()
    require(digest == PLAN_SHA256, f"registration hash mismatch: {digest}")
    return digest


def frequency(s: float) -> float:
    require(0 < s < 4, f"out-of-band s={s}")
    return 2 * math.asin(math.sqrt(s) / 2)


@dataclass(frozen=True)
class Fit:
    matrix: tuple[tuple[float, ...], ...]
    roots: tuple[float, ...]
    residual: float
    conditioning: float


def fit(samples: list[tuple[int, ...]]) -> Fit:
    """Free scalar or 2D regression. Use integers through the residual sum of squares."""
    require(len(samples) >= 3, "too few samples")
    size = len(samples[0])
    require(size in (1, 2) and all(len(x) == size for x in samples), "invalid sample shape")
    require(all(type(z) is int for x in samples for z in x), "noninteger projection")
    rows = range(size)
    x = samples[1:-1]
    y = [tuple(2 * b[j] - a[j] - c[j] for j in rows) for a, b, c in zip(samples[:-2], x, samples[2:], strict=True)]
    gram = [[sum(v[i] * v[j] for v in x) for j in rows] for i in rows]
    cross = [[sum(w[i] * v[j] for v, w in zip(x, y, strict=True)) for j in rows] for i in rows]
    roots: tuple[float, ...]
    if size == 1:
        det = gram[0][0]
        require(det > 0, "singular scalar fit")
        conditioning = 1.0
        num = cross
        roots = (num[0][0] / det,)
    else:
        (a, b), (_, c) = gram
        det = a * c - b * b
        require(det > 0, "singular Gram matrix")
        require(10000 * det > a * c, "ill-conditioned Gram matrix")
        conditioning = det / (a * c)
        # Bfit = cross @ adj(Gram) / det. Test the discriminant before division.
        num = [[c * p - b * q, a * q - b * p] for p, q in cross]
        (aa, ab), (ba, bb) = num
        tr = aa + bb
        product = aa * bb - ab * ba
        disc = tr * tr - 4 * product
        require(disc > 0 and tr > 0 and product > 0, "expected distinct real positive roots")
        high = (tr / det + math.sqrt(disc / det**2)) / 2
        roots = (product / det**2 / high, high)
        require(roots[0] < high, "unresolved root pair")
    require(all(0 < s < 4 for s in roots), f"out-of-band roots {roots}")
    matrix = tuple(tuple(z / det for z in row) for row in num)
    norm = sum(z * z for w in y for z in w)
    require(norm > 0, "zero response")
    error = sum(
        (det * w[i] - sum(num[i][j] * v[j] for j in rows)) ** 2 for v, w in zip(x, y, strict=True) for i in rows
    )
    residual = math.sqrt(error / (det**2 * norm))
    require(math.isfinite(residual) and all(math.isfinite(z) for row in matrix for z in row), "nonfinite fit")
    return Fit(matrix, roots, residual, conditioning)


def pattern(m: int) -> tuple[list[int], list[int]]:
    a, b = 4000000, 6928203
    table = (2 * a, b, a, 0, -a, -b, -2 * a, -b, -a, 0, a, b)
    f = [table[(m * x) % 12] for x in range(12)]
    return f, [z - f[x - 1] for x, z in enumerate(f)]


def launch(name: str) -> State:
    if name == "D":
        s = State.vacuum(5, 4, ion_mass=16 * MASS, pressure=1)
        for r in range(20):
            y, x = divmod(r, 5)
            s.equilibrium[y][x] = s.pos[y][x] = (2 + r % 3) * 2**26
            s.ex[y][x], s.ey[y][x] = (r % 5 - 2) * 100003, (r % 7 - 3) * 131071
            s.bz[y][x] = (r % 9 - 4) * 17011
            s.px[y][x], s.py[y][x] = (r % 4 - 2) * 700001, (r % 6 - 3) * 900001
            s.ix[y][x], s.iy[y][x] = (r % 8 - 4) * 1300003, (r % 5 - 2) * 1100009
        for y in range(4):
            for x in range(5):
                div = s.ex[y][x] - s.ex[y][x - 1] + s.ey[y][x] - s.ey[y - 1][x]
                s.neg[y][x] = s.pos[y][x] - div
        return s
    if name == "L":
        s = State.vacuum(3, 3, ion_mass=16 * MASS, pressure=0)
        s.equilibrium = [[MASS] * 3 for _ in range(3)]
        s.pos[1][1], s.neg[1][1] = 5, 3
        for gx, gy, p in ((s.px, s.py, 2), (s.ix, s.iy, 32)):
            gx[1][1], gy[1][1], gx[1][0], gy[0][1] = p, p, -p, -p
        return s
    ratio, m, k = SERIES["A2" if name == "Z" else name]
    s = State.vacuum(12, 3, ion_mass=ratio * MASS, pressure=0 if name == "Z" else k)
    f, d = pattern(m)
    for y in range(3):
        s.equilibrium[y] = [N] * 12
        s.neg[y] = [N + z for z in d]
        s.pos[y] = s.neg[y][:] if k else [N] * 12
        s.ex[y] = [0] * 12 if k else [-z for z in f]
    return s


def project(s: State, d: list[int]) -> tuple[int, ...]:
    e, i = (sum(z * (g[0][x] - N) for x, z in enumerate(d)) for g in (s.neg, s.pos))
    return (e, i) if s.pressure else (e - i,)


def run(name: str, transcript: bytearray) -> list[tuple[int, ...]]:
    start = launch(name)
    s, replay = start.copy(), start.copy()
    legacy = None
    if name == "C0":
        legacy = EMState.vacuum(12, 3, ruleset=RULESET_PLASMA)
        for dst, src in zip(legacy.grids(), start.grids()[:7], strict=True):
            dst[:] = [row[:] for row in src]
    samples = []
    d = pattern(SERIES[name][1])[1] if name in SERIES else []
    gauss = start.gauss_residuals()
    require(any(any(row) for row in gauss) == (name == "L"), name + " initial Gauss")
    h0 = previous = wb.shadow_energy(start)
    drift = ecaps = icaps = bsteps = esteps = isteps = 0
    steps = STEPS[name]
    for t in range(steps + 1):
        tag = f"{name} t={t} "
        root = s.state_root()
        require(s.tick == t and s == replay and root == replay.state_root(), tag + "replay")
        transcript.extend(root)
        require(s.gauss_residuals() == gauss, tag + "Gauss")
        if legacy is not None:
            require(s.tick == legacy.tick and s.grids()[:7] == legacy.grids(), tag + "v0.2 reduction")
        if name in SERIES:
            require(all(row == g[0] for g in s.grids() for row in g), tag + "row symmetry")
            require(not any(any(row) for g in (s.bz, s.ey, s.py, s.iy) for row in g), tag + "transverse mode")
            samples.append(project(s, d))
        elif name == "Z":
            require(s.grids() == start.grids(), tag + "cold compression moved")
        if t == steps:
            break
        nxt, replay = s.step(), replay.step()
        audit = wb.audit_block(s, nxt)
        require(audit.before == previous, tag + "discontinuous energy")
        previous = audit.after
        drift = max(drift, abs(previous - h0))
        ecaps += audit.electron_caps
        icaps += audit.ion_caps
        bsteps += int(nxt.bz != s.bz)
        esteps += int(nxt.neg != s.neg)
        isteps += int(nxt.pos != s.pos)
        if legacy is not None:
            legacy = legacy.step()
        s = nxt
    rel = f"{drift / h0:.6e}" if h0 else "undefined"
    print(
        f"{name} blocks={steps} changed(B,e,i)={bsteps},{esteps},{isteps} caps(e,i)={ecaps},{icaps} "
        f"max_abs_dH={drift} max_rel_dH={rel}"
    )
    if name == "L":
        for g, want in ((s.neg, (2, 1, 0, 0)), (s.pos, (2, 2, 1, 0))):
            grants = g[1][2], g[2][1], g[1][0], g[0][1]
            require(grants == want and g[1][1] == 0, f"L grants {grants} expected {want}")
        require((ecaps, icaps) == (3, 2), "L cap counts")
    else:
        require(ecaps == icaps == 0, name + " unexpected cap")
    if name == "D":
        require(min(bsteps, esteps, isteps) > 0, "D lacks 2D dynamics")
    if name in SERIES:
        require(len(samples) == 1025, name + " missing samples")
        require(h0 > 0 and 5000 * drift <= h0, name + " shadow drift")
        require(isteps > 0 or name == "C0", name + " immobile ions")
    return samples


def assess(name: str, result: Fit, baseline: float | None) -> None:
    ratio, m, k = SERIES[name]
    u = N / MASS
    v = u / ratio if ratio else 0.0
    length = 4 * math.sin(math.pi * m / 12) ** 2
    a = u * (1 + k * length)
    trace, product = a + v, u * v * k * length
    high = (trace + math.sqrt(trace**2 - 4 * product)) / 2
    targets = (product / high, high) if k else (high,)
    print(f"  Bfit={result.matrix} Gram_ratio={result.conditioning:.8g} residual={result.residual:.6e}")
    for expected, actual in zip(targets, result.roots, strict=True):
        pred, obs = frequency(expected), frequency(actual)
        print(f"  w_pred={pred:.15f} w_fit={obs:.15f} abs_error={abs(obs - pred):.6e}")
        require(abs(obs - pred) <= 2e-6, name + " frequency error")
    require(result.residual <= 2e-4, name + " fit residual")
    if k:
        target = ((a, -u), (-v, v))
        error = max(abs(result.matrix[i][j] - target[i][j]) for i in range(2) for j in range(2))
        print(f"  max_matrix_error={error:.6e}")
        require(error <= 2e-6, name + " matrix error")
    elif ratio:
        if baseline is None:
            raise RuntimeError("missing fixed-ion baseline")
        delta = result.roots[0] - baseline
        print(f"  delta_s={delta:.15f} target={v:.15f} abs_error={abs(delta - v):.6e}")
        require(abs(delta - v) <= 2e-6, name + " ion increment")


def main() -> None:
    print(f"registration SHA-256 {check_registration()}")
    transcript = bytearray()
    baseline = None
    failures = []
    for name in STEPS:
        try:
            samples = run(name, transcript)
            if name in SERIES:
                result = fit(samples)
                assess(name, result, baseline)
                if name == "C0":
                    baseline = result.roots[0]
        except Exception as exc:
            failures.append(name)
            print(f"FAIL {name}: {type(exc).__name__}: {exc}")
    require(not failures, f"failed cases {failures}")
    require(len(STEPS) == 10 and len(transcript) == 32 * (7257 + 10), "incomplete root transcript")
    print(f"root transcript SHA-256 {hashlib.sha256(transcript).hexdigest()}")
    print("PASS 10 numerical cases, 7257 blocks. Test and mutation gates are separate.")


if __name__ == "__main__":
    main()
