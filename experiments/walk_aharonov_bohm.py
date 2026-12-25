"""TC-AB-1. Run from the root with PYTHONPATH=src python experiments/walk_aharonov_bohm.py."""

from __future__ import annotations

import hashlib
from pathlib import Path

from simtheory.contracts.lattice_em import EMState
from simtheory.contracts.quantum_walk import ZERO, norm2
from simtheory.contracts.quantum_walk_gauge import EMPTY, Coin, GaugeWalk, Layer, Links, Site

REGISTRATION = Path(__file__).resolve().parents[1] / "runs/2026-12-25_walk_aharonov_bohm_REGISTRATION.md"
DIGEST = "c62e0539fb24e6a6914356eda1c543a3b5f23e4b535f1da38a4b906baad2d841"
W, H = 12, 10
START, MEET = (2, 2), (6, 6)
PLUS, MINUS = (7, 6), (6, 7)
CHI = tuple(tuple((x * y + 2 * x + y + 1) % 4 for x in range(W)) for y in range(H))
INPUTS: dict[str, Coin] = {
    "K": ((1, 1), (0, -1), ZERO, ZERO),
    "X": ((1, 0), ZERO, ZERO, ZERO),
    "Y": ((1, 0), (0, -1), ZERO, ZERO),
}
# Tick numbers start at 1. There is no field-dependent coin or routing choice.
MIX = Layer(mix=True)
FLY = Layer()
TURN = Layer(routes={(6, 2): (1, 0, 2, 3), (2, 6): (1, 0, 2, 3)})
SCHEDULE = (MIX, FLY, FLY, FLY, TURN, FLY, FLY, FLY, MIX)


class Mismatch(ValueError):
    """A failed deterministic comparison, including under python -O."""


def require(ok: bool, why: str) -> None:
    if not ok:
        raise Mismatch(why)


def predictions() -> dict[tuple[str, int], tuple[int, int, int]]:
    """Read the literal pre-run table, independently of the dynamics. Canonical LF."""
    text = REGISTRATION.read_text(encoding="utf-8")
    require(hashlib.sha256(text.encode()).hexdigest() == DIGEST, "registration digest")
    targets: dict[tuple[str, int], tuple[int, int, int]] = {}
    for line in text.splitlines():
        if line.startswith("| "):
            name, _, _, den, *pairs = (x.strip() for x in line.strip("|").split("|"))
            if name in INPUTS:
                for f, pair in enumerate(pairs):
                    plus, minus = map(int, pair.split(","))
                    targets[name, f] = plus, minus, int(den)
    require(set(targets) == {(name, f) for name in ("K", "X", "Y") for f in range(4)}, "case set")
    return targets


def snapshot(f: int) -> EMState:
    em = EMState.vacuum(W, H)
    em.bz[4][4], em.bz[4][8] = f, -f
    return em


def arms(t: int) -> set[Site]:
    """Expected occupied vertices through tick 8, independent of the walk implementation."""
    a, b = 2 + min(t, 4), 2 + max(t - 4, 0)
    return {(a, b), (b, a)}


def audit_path(em: EMState) -> None:
    """Check the raw one-edge and one-face neighbourhood of both entire arms and both outputs."""
    path = {PLUS, MINUS}.union(*(arms(t) for t in range(9)))
    for x, y in sorted(path):
        require(em.outward(x, y) == (0, 0, 0, 0), f"electric field at {(x, y)}")
        for i in (x - 1, x):
            for j in (y - 1, y):
                require(em.bz[j][i] == 0, f"magnetic field at face {(i, j)} touching {(x, y)}")


def audit_links(em: EMState, links: Links) -> int:
    for y in range(H):
        for x in range(W):
            require(links.curl(x, y) == em.bz[y][x] % 4, f"curl at {(x, y)}")
    p, total = START, 0
    for d in (0, 1, 2, 3):
        for _ in range(4):
            p, k = links.hop(p, d)
            total += k
    require(p == START, "open loop")
    enclosed = sum(em.bz[y][x] for y in range(2, 6) for x in range(2, 6))
    require((total - enclosed) % 4 == 0, "loop versus enclosed field")
    return total % 4


def audit_tick(w: GaugeWalk, g: GaugeWalk, t: int, n0: int) -> None:
    mixes = int(t >= 1) + int(t >= 9)
    for state in (w, g):
        require((state.t, state.mixes, state.n0) == (t, mixes, n0), f"clock/norm at {t}")
        require(state.weight() == state.denominator == n0 << mixes, f"weight at {t}")
        sites = set(state.cells)
        if t < 9:
            require(sites == arms(t), f"path at {t}: {sites}")
        else:
            require(sites <= {PLUS, MINUS}, f"leakage at {t}: {sites}")
    require(g == w.gauge(CHI), f"amplitude covariance at {t}")
    for p in set(w.cells) | set(g.cells):
        a, b = w.cells.get(p, EMPTY), g.cells.get(p, EMPTY)
        require(tuple(map(norm2, a)) == tuple(map(norm2, b)), f"channel weights at {p}, tick {t}")
        require(w.site_weight(p) == g.site_weight(p), f"site weights at {p}, tick {t}")


def observe(em: EMState, initial: Coin) -> tuple[int, int, int]:
    """No targets or flux label enter this calculation."""
    before = em.state_root()
    audit_path(em)
    w = GaugeWalk.start(Links.from_em(em), {START: initial})
    g = w.gauge(CHI)
    require(audit_links(em, w.links) == audit_links(em, g.links), "gauge changed loop")
    n0 = sum(map(norm2, initial))
    audit_tick(w, g, 0, n0)
    for t, layer in enumerate(SCHEDULE, 1):
        w, g = w.step(layer), g.step(layer)
        audit_tick(w, g, t, n0)
    require(w.t == 9, "wrong detection tick")
    require(em.state_root() == before, "changed EM snapshot")
    return w.site_weight(PLUS), w.site_weight(MINUS), w.denominator


def main() -> int:
    targets = predictions()
    print(f"TC-AB-1  t=9  registration SHA-256 {DIGEST}")
    print("f input   predicted (+,-)/D   observed (+,-)/D   result")
    count = 0
    for f in range(4):
        em = snapshot(f)
        require(audit_links(em, Links.from_em(em)) == f, f"loop for flux {f}")
        for name, initial in INPUTS.items():
            target = targets[name, f]
            result = observe(em, initial)
            a, b, den = target
            c, d, got = result
            status = "PASS" if result == target else "FAIL"
            print(f"{f}   {name}        ({a:2},{b:2})/{den:2}          ({c:2},{d:2})/{got:2}       {status}")
            require(result == target, f"detectors for {name}, flux {f}")
            count += 1
    require(count == len(targets) == 12, "incomplete")
    print("PASS 12/12 | curl, loop, raw path fields, EM root, support, norm and gauge checks passed")
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except (ValueError, OSError) as error:
        raise SystemExit(f"TC-AB-1 FAIL: {error}") from error
