"""UA-1. From the repository root run PYTHONPATH=src python experiments/coupled_block_run.py."""

from __future__ import annotations

import hashlib
from dataclasses import replace
from pathlib import Path

from simtheory.contracts.coupled_block import CoupledBlock
from simtheory.contracts.lattice_em import MASS, RULESET_PLASMA, EMState, total_shadow_energy
from simtheory.contracts.quantum_walk import ZERO, GInt
from simtheory.contracts.quantum_walk_gauge import Coin, GaugeWalk, Grid, Layer, Links, Site

REGISTRATION = Path(__file__).resolve().parents[1] / "runs/2026-12-25_coupled_block_REGISTRATION.md"
DIGEST = "f8e2afda3d4c36a36aa92e0a53542ce36c4719a2ddade75ad0a3c9736fe419c9"
# Supplemental codec fixture, constructed independently from the analytical states.
ROOTS_SHA256 = "997ca0fefe250bbf39b8a2e9f44ad818130e4ac1bf3c3cc43a82b471816841c8"
INPUTS: dict[str, Coin] = {
    "X": ((1, 0), ZERO, ZERO, ZERO),
    "Y": ((1, 0), (0, -1), ZERO, ZERO),
    "K": ((1, 1), (0, -1), ZERO, ZERO),
}
TURN = Layer(routes={(1, 0): (1, 0, 2, 3), (0, 1): (1, 0, 2, 3)})
SCHEDULE = (Layer(True), TURN, Layer(True), Layer())
TEMPORAL = ((0, 3, 2, 1),) * 4  # -x mod 4
EAST, NORTH = (2, 1), (1, 2)
# Independent hand targets for even rows, in raw EM units.
FIELDS = ((8, 2, 0), (-4, -2, -8), (-8, 0, -4), (4, 4, 4), (8, 2, 0))
CROSSINGS = (0, 128, 64, 64, 0)
Trace = tuple[CoupledBlock, ...]


class Mismatch(ValueError):
    """A deterministic failure, including under python -O."""


def require(ok: bool, why: str) -> None:
    if not ok:
        raise Mismatch(why)


def targets() -> dict[tuple[str, int], tuple[int, int, int]]:
    data = REGISTRATION.read_bytes()
    require(hashlib.sha256(data).hexdigest() == DIGEST, "registration digest")
    table = {}
    for line in data.decode("utf-8").splitlines():
        parts = [s.strip() for s in line.strip("|").split("|")]
        if len(parts) == 5 and parts[0] in ("X", "Y", "K"):
            q, east, north, den = map(int, parts[1:])
            table[parts[0], q] = east, north, den
    return table


def trace(coin: Coin, q: int, gauged: bool) -> Trace:
    """Generate one history from genesis without reading predictions or detector values."""
    em = EMState.vacuum(4, 4, RULESET_PLASMA)
    for y in range(4):
        s = (-1) ** y
        for x in range(4):
            em.pos[y][x] = em.neg[y][x] = MASS
            em.ex[y][x], em.bz[y][x] = 8 * s, 2 * s
    links = Links(tuple(tuple(b // 2 % 4 for b in row) for row in em.bz), ((0,) * 4,) * 4)
    history = [CoupledBlock.start(em, {(0, 0): coin}, q, links=links)]
    for layer in SCHEDULE:
        history.append(history[-1].step(layer, TEMPORAL if gauged else None))
    return tuple(history)


def audit_field(em: EMState, old: EMState | None, t: int) -> int:
    require((em.ruleset, em.width, em.height, em.tick) == (RULESET_PLASMA, 4, 4, t), f"EM header t={t}")
    require(em.token_totals() == (16 * MASS, 16 * MASS), f"tokens t={t}")
    require(em.gauss_residuals() == [[0] * 4] * 4, f"Gauss t={t}")
    e, b, p = FIELDS[t]
    crossings = 0
    for y, s in enumerate((1, -1, 1, -1)):
        for x in range(4):
            actual = tuple(g[y][x] for g in em.grids())
            expected = (s * e, 0, s * b, MASS, MASS, s * p, 0)
            require(actual == expected, f"fields at {(x, y)} t={t}: {actual} != {expected}")
            if old is not None:
                fx = em.ex[y][x] - old.ex[y][x] - em.bz[y][x] + em.bz[y - 1][x]
                fy = em.ey[y][x] - old.ey[y][x] - em.bz[y][x - 1] + em.bz[y][x]
                require((fx, fy) == (s * p, 0), f"signed grants at {(x, y)} t={t}")
                crossings += abs(fx) + abs(fy)
    require(crossings == CROSSINGS[t], f"absolute grants t={t}")
    for g in (em.px, em.py):
        require(MASS * sum(map(sum, g)) == 0, f"carrier momentum t={t}")
    if old is not None:
        require(total_shadow_energy(old, em) == 768 * MASS, f"shadow energy t={t}")
    return crossings


def turn(z: GInt, k: int) -> GInt:
    a, b = z
    return ((a, b), (-b, a), (-a, -b), (b, -a))[k % 4]


def paths(coin: Coin, q: int) -> tuple[dict[Site, Coin], ...]:
    """Closed paths from the registration, independent of the implementation of step()."""
    (a, b), (c, d), _, _ = coin
    left, right = turn((a + c, b + d), -q), (a - c, b - d)
    plus = turn((right[0] + left[0], right[1] + left[1]), 2 * q)
    minus = right[0] - left[0], right[1] - left[1]

    def ports(e: Site, n: Site, u: GInt, v: GInt) -> dict[Site, Coin]:
        result: dict[Site, Coin] = {}
        if u != ZERO:
            result[e] = (u, ZERO, ZERO, ZERO)
        if v != ZERO:
            result[n] = (ZERO, v, ZERO, ZERO)
        return result

    return (
        {(0, 0): coin},
        ports((1, 0), (0, 1), left, right),
        {(1, 1): (right, left, ZERO, ZERO)},
        ports(EAST, NORTH, plus, minus),
        ports((3, 1), (1, 3), turn(plus, -q), minus),
    )


def audit_walk(w: GaugeWalk, expected: dict[Site, Coin], q: int, n0: int, t: int, gauged: bool) -> None:
    slope = -t if gauged else 0
    mixes = (0, 1, 1, 2, 2)[t]
    require((w.t, w.charge, w.n0, w.mixes) == (t, q, n0, mixes), f"walk header t={t}")
    require(w.weight() == w.denominator == n0 << mixes, f"norm t={t}")
    require(set(w.cells) == set(expected), f"support t={t}")
    for (x, y), channels in expected.items():
        want = tuple(turn(z, q * x * slope) for z in channels)
        got = w.cells[x, y]
        require(got == want, f"channels at {(x, y)} t={t}: {got} != {want}")
    for y in range(4):
        bz = FIELDS[t][1] * (-1) ** y
        for x in range(4):
            require(w.links.ax[y][x] == (bz // 2 + slope) % 4 and w.links.ay[y][x] == 0,
                    f"link at {(x, y)} t={t}")
            require(w.links.curl(x, y) == bz % 4, f"curl at {(x, y)} t={t}")


def readout(w: GaugeWalk) -> tuple[int, int, int]:
    return w.site_weight(EAST), w.site_weight(NORTH), w.denominator


def controls(plain: Trace, changed: Trace) -> None:
    """Deliberately break the transport law. Retain the same coin, charge and schedule."""
    frozen = late = mutant = plain[0].walk
    for t, layer in enumerate(SCHEDULE[:3], 1):
        frozen = frozen.step(layer)
        late = replace(late, links=plain[t - 1].walk.links).step(layer)
        mutant = replace(mutant, links=changed[t].walk.links).step(layer)
        require(mutant.weight() == changed[t].walk.denominator, f"mutant norm t={t}")
        if t == 1:
            require(mutant == changed[t].walk, "premature scalar discrepancy")
        if t == 2:
            bad = mutant.cells[1, 1][:2]
            good = changed[t].walk.cells[1, 1][:2]
            require((bad, good) == (((-1, 0), (-1, 0)), ((-1, 0), (0, 1))), "scalar witness")
            print(f"omit T at source | first covariance failure t=2 | got {bad} expected {good}")
    results = readout(frozen), readout(late), readout(mutant)
    require(results == ((0, 4, 4), (4, 0, 4), (4, 0, 4)), f"controls {results}")
    print(f"X +1 controls (east,north,D) | frozen {results[0]} | late {results[1]} | omit T {results[2]}")


def main() -> int:
    table = targets()
    require(tuple(table) == tuple((n, q) for n in "XYK" for q in (1, -1, 0, 2)), "case set")
    require(MASS == 2**32 and set(INPUTS) == set("XYK"), "plasma mass or sources")
    require(SCHEDULE == (Layer(True), Layer(routes={(1, 0): (1, 0, 2, 3), (0, 1): (1, 0, 2, 3)}),
                         Layer(True), Layer()), "registered layers")
    print(f"UA-1 registration SHA-256 {DIGEST}")
    print("t=3 (east,north,D) | expected | temporal gauge | chi=-tx")
    roots = hashlib.sha256()
    em_reference: list[EMState] = []
    rows = checks = blocks = 0
    first_crossings: list[int] = []
    for (name, q), detectors in table.items():
        coin = INPUTS[name]
        case = f"{name} {q:+d}"
        plain, changed = (trace(coin, q, g) for g in (False, True))
        if not em_reference:
            em_reference = [b.em for b in plain]
        expected = paths(coin, q)
        outputs = []
        for g, history in enumerate((plain, changed)):
            replay = trace(coin, q, bool(g))
            require(len(history) == len(replay) == 5, f"incomplete history {case}")
            old = None
            crossings = []
            for t, block in enumerate(history):
                em, w = block.em, block.walk
                crossings.append(audit_field(em, old, t))
                require(em == em_reference[t], f"EM depends on probe {case} t={t}")
                audit_walk(w, expected[t], q, detectors[2] // 4, t, bool(g))
                if g:
                    chi: Grid = (tuple((-t * x) % 4 for x in range(4)),) * 4
                    require(w == plain[t].walk.gauge(chi), f"covariance {case} t={t}")
                root = block.state_root()
                require(root == replay[t].state_root() and block == replay[t], f"replay {case} t={t}")
                roots.update(root)
                checks += 1
                blocks += int(t > 0)
                old = em
            outputs.append(readout(history[3].walk))
            if rows == 0 and not g:
                first_crossings = crossings[1:]
        print(f"{case} | {detectors} | {outputs[0]} | {outputs[1]}")
        require(outputs[0] == outputs[1] == detectors, f"detectors {case}")
        if (name, q) == ("X", 1):
            controls(plain, changed)
        rows += 1
    require((rows, checks, blocks) == (12, 120, 96), "incomplete experiment")
    require(roots.hexdigest() == ROOTS_SHA256, "analytical state-root fixture")
    print(f"per history | absolute crossings {first_crossings} | H={768 * MASS} | tokens={em_reference[0].token_totals()}")
    print(f"SHA-256 of {checks} joint roots in traversal order {roots.hexdigest()}")
    print(f"PASS {rows}/12 in both gauges | {blocks} blocks | Gauss, tokens, norm, fields, channels, covariance, replay")
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except (ValueError, OverflowError, OSError) as error:
        raise SystemExit(f"UA-1 FAIL: {error}") from error
