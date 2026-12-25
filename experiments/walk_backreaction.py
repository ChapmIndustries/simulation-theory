"""WA-1. Run PYTHONPATH=src python experiments/walk_backreaction.py from the root."""

from __future__ import annotations

import hashlib
from dataclasses import dataclass
from pathlib import Path

from simtheory.contracts.backreaction import BackreactingBlock, shadow
from simtheory.contracts.coupled_block import CoupledBlock
from simtheory.contracts.lattice_em import MASS, RULESET_PLASMA, EMState
from simtheory.contracts.quantum_walk import ZERO
from simtheory.contracts.quantum_walk_gauge import Coin, Grid, Layer, Site

REGISTRATION = Path(__file__).resolve().parents[1] / "runs/2026-12-25_walk_backreaction_REGISTRATION.md"
DIGEST = "1c29edbe6b4f3bab5376d28d41c71df98df625e36fbaee0270c542f01838802f"
REVERSE = Layer(routes={(x, y): (2, 3, 0, 1) for y in range(5) for x in range(5)})
STRIPS = (Layer(), REVERSE, Layer(True), Layer())
PACKET = (Layer(),) * 6


class Mismatch(ValueError):
    """Fail closed under python -O too."""


def require(ok: bool, what: str) -> None:
    if not ok:
        raise Mismatch(what)


@dataclass(frozen=True)
class Case:
    size: int
    density: int
    q: int
    k: int

    @property
    def layers(self) -> tuple[Layer, ...]:
        return STRIPS if self.size == 5 else PACKET

    def chi(self, t: int) -> Grid:
        return tuple(
            tuple((x * y + (t + 1) * x + t * t * y + 1) % 4 for x in range(self.size)) for y in range(self.size)
        )

    def temporal(self, t: int) -> Grid:
        a, b = self.chi(t), self.chi(t + 1)
        return tuple(tuple((b[y][x] - a[y][x]) % 4 for x in range(self.size)) for y in range(self.size))

    def inject(self, gauged: bool) -> CoupledBlock:
        n = self.size
        em = EMState.vacuum(n, n, RULESET_PLASMA)
        em.pos = [[self.density] * n for _ in range(n)]
        em.neg = [[self.density] * n for _ in range(n)]
        cells: dict[Site, Coin] = {(4, 6): ((1, 0), ZERO, ZERO, ZERO)}
        if n == 5:
            cells = {
                (x, y): (ZERO, ZERO, (2 if x == 0 else 0, 0), (1 if y == 0 else 0, 0))
                for y in range(n)
                for x in range(n)
                if not x or not y
            }
        state = CoupledBlock.start(em, cells, self.q)
        return CoupledBlock(em, state.walk.gauge(self.chi(0))) if gauged else state

    def trace(self, gauged: bool) -> list[BackreactingBlock]:
        initial = self.inject(gauged)
        w = initial.walk
        result = [BackreactingBlock.start(initial.em, w.cells, self.q, units=self.k, links=w.links)]
        for t, layer in enumerate(self.layers):
            result.append(result[-1].step(layer, self.temporal(t) if gauged else None))
        return result


def strips(c: Case, s: BackreactingBlock, t: int, label: str) -> None:
    em, w, k = s.em, s.walk, c.k
    sign = c.q if k else 0
    if t <= 3:
        require(not any(map(any, em.bz)), f"B {label}")
        if not c.density:
            require(shadow(em) == (0, 5440, 0, 3488)[t] * MASS * bool(k), f"strip work {label}")
        for y in range(5):
            for x in range(5):
                rx, ry = 4 * k * (x == 4), k * (y == 4)
                p = -int(bool(c.density) and t == 2)
                require((em.px[y][x], em.py[y][x]) == (p * rx, p * ry), f"kick {label} {(x, y)}")
                if t <= 2:
                    a = p if t == 2 else t
                    require((em.ex[y][x], em.ey[y][x]) == (a * rx, a * ry), f"seam {label} {(x, y)}")
    if t == 2:
        require(w.cells.get((0, 0)) == ((2, 0), (-1 if k else 1, 0), ZERO, ZERO), f"return {label}")
    if t == 3:
        ports = w.site_weight((1, 0)), w.site_weight((0, 1))
        require(ports == ((1, 9) if k else (9, 1)), f"detectors {label} {ports}")
        fields = em.ex[0][0], em.ey[0][0], em.ex[1][0], em.ey[0][1]
        require(fields == tuple(sign * v for v in (-4, -36, -16, -4)), f"four links {label} {fields}")
    if t == 4:
        require(em.bz[0][0] == -11 * sign, f"origin B {label} {em.bz[0][0]}")


def packet(c: Case, s: BackreactingBlock, t: int, label: str) -> None:
    em, w = s.em, s.walk
    require(set(w.cells) == {(4 + t, 6)} and w.site_weight((4 + t, 6)) == 1, f"packet {label}")
    require(shadow(em) == t * MASS * c.k**2, f"packet work {label}")
    if t:
        value = c.k // 4 ** (t - 1)
        y = 6 + t - 1
        require((em.ex[y][4], em.ex[y + 1][4]) == (-value, 0), f"electric front {label}")
        if t >= 2:
            require((em.bz[y - 1][4], em.bz[y][4]) == (value, 0), f"magnetic front {label}")


def transition(a: BackreactingBlock, b: BackreactingBlock, layer: Layer, label: str) -> None:
    """Independent scatter of departing intensities. All registered grants satisfy M F = N p'."""
    old, new = a.em, b.em
    n = old.width
    jx = [[0] * n for _ in range(n)]
    jy = [[0] * n for _ in range(n)]
    for (x, y), coin in a.walk.cells.items():
        east, north, west, south = (b.scale * (r * r + i * i) for r, i in layer.coin((x, y), coin))
        jx[y][x] += east
        jy[y][x] += north
        jx[y][x - 1] -= west
        jy[y - 1][x] -= south
    work = 0
    for y in range(n):
        for x in range(n):
            site = x, y
            change = b.scale * b.walk.site_weight(site) - a.scale * a.walk.site_weight(site)
            require(change + jx[y][x] - jx[y][x - 1] + jy[y][x] - jy[y - 1][x] == 0, f"continuity {label} {site}")
            fx = new.ex[y][x] - old.ex[y][x] - new.bz[y][x] + new.bz[y - 1][x] + jx[y][x]
            fy = new.ey[y][x] - old.ey[y][x] - new.bz[y][x - 1] + new.bz[y][x] + jy[y][x]
            require((fx, fy) == (new.px[y][x], new.py[y][x]), f"grants {label} {site}")
            work -= MASS * ((old.ex[y][x] + new.ex[y][x]) * jx[y][x] + (old.ey[y][x] + new.ey[y][x]) * jy[y][x])
    require(shadow(new) - shadow(old) == work, f"work {label}")


def audit_snapshot(c: Case, s: BackreactingBlock, background: Grid, t: int, label: str) -> None:
    n = c.size
    em, w = s.em, s.walk
    em.validate()
    require((em.tick, w.t, w.charge, s.units) == (t, t, c.q, c.k), f"clocks/charges {label}")
    require(em.token_totals() == (n * n * c.density,) * 2 and em.pos == [[c.density] * n] * n, f"A1 {label}")
    m, n0 = int(n == 5 and t >= 3), 25 if n == 5 else 1
    require((w.n0, w.mixes, w.weight()) == (n0, m, n0 << m), f"norm {label}")
    require(s.scale * w.weight() == c.k * n0 and s.background == background, f"charge {label}")
    require(s.gauss_residuals() == [[0] * n] * n, f"A2 {label}")
    for y in range(n):
        for x in range(n):
            rho = em.pos[y][x] - em.neg[y][x] + s.background[y][x] + s.scale * w.site_weight((x, y))
            require(em.divergence(x, y) == rho, f"Gauss {label} {(x, y)}")
            require(w.links.curl(x, y) == em.bz[y][x] % 4, f"curl {label} {(x, y)}")


def main() -> int:
    require(hashlib.sha256(REGISTRATION.read_bytes()).hexdigest() == DIGEST, "registration digest")
    require(
        MASS == 2**32
        and STRIPS
        == (Layer(), Layer(routes={(x, y): (2, 3, 0, 1) for y in range(5) for x in range(5)}), Layer(True), Layer())
        and PACKET == (Layer(),) * 6,
        "schedule",
    )
    cases = [Case(5, d, q, k) for d in (0, MASS) for q in (1, -1) for k in (8 * q, 0)]
    cases += [Case(15, 0, 1, k) for k in (1024, 0)]
    require(len(cases) == len(set(cases)) == 10, "case set")
    roots = hashlib.sha256()
    histories = blocks = checks = controls = sites = 0
    print(f"WA-1 registration SHA-256 {DIGEST}")
    for c in cases:
        n = c.size
        plain = c.trace(False)
        for gauged in (False, True):
            hist = c.trace(True) if gauged else plain
            replay = c.trace(gauged)
            legacy = None if c.k else c.inject(gauged)
            require(len(hist) == len(replay) == (5 if n == 5 else 7), f"length {c}")
            seen = set()
            for t, s in enumerate(hist):
                label = f"{c} gauged={gauged} t={t}"
                em, w = s.em, s.walk
                audit_snapshot(c, s, hist[0].background, t, label)
                if t:
                    transition(hist[t - 1], s, c.layers[t - 1], label)
                    sites += n * n
                    blocks += 1
                if gauged:
                    require(em == plain[t].em and w == plain[t].walk.gauge(c.chi(t)), f"covariance {label}")
                else:
                    (strips if n == 5 else packet)(c, s, t, label)
                if legacy is not None:
                    if t:
                        legacy = legacy.step(c.layers[t - 1], c.temporal(t - 1) if gauged else None)
                    require((em, w) == (legacy.em, legacy.walk) and em.energy2() == 0, f"v0.1 {label}")
                    require(legacy.state_root() != s.state_root(), f"domain {label}")
                    controls += 1
                root = s.state_root()
                require(len(root) == 32 and root not in seen, f"joint root {label}")
                require(
                    s == replay[t] and root == replay[t].state_root() and em.state_root() == replay[t].em.state_root(),
                    f"A3 {label}",
                )
                roots.update(root)
                seen.add(root)
                checks += 1
            histories += 1
        if n == 5:
            w = plain[3].walk
            print(
                f"{c} east,north / {w.denominator} = {w.site_weight((1, 0))},{w.site_weight((0, 1))}"
                f" B4={plain[4].em.bz[0][0]}"
            )
        else:
            print(
                f"{c} B front={[plain[t].em.bz[6 + t - 2][4] for t in range(2, 7)]} U6/M={shadow(plain[6].em) // MASS}"
            )
    require((histories, blocks, checks, controls, sites) == (20, 88, 108, 54, 7000), "incomplete experiment")
    print(f"SHA-256 of {checks} joint roots {roots.hexdigest()}")
    print(f"PASS {histories} histories | {blocks} blocks | {sites} site transitions | {controls} v0.1 snapshots")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
