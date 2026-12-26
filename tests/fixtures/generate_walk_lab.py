"""Build walk_lab.json from the scalar Python contracts. Use --check for read-only CI."""

import argparse
import hashlib
import json
import sys
from collections.abc import Iterable
from itertools import chain
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT / "src"))
from simtheory.contracts.backreaction import BackreactingBlock
from simtheory.contracts.closed_system import ClosedBlock
from simtheory.contracts.lattice_em import MASS, RULESET_PLASMA, EMState
from simtheory.contracts.quantum_walk import ZERO
from simtheory.contracts.quantum_walk_gauge import EMPTY, GaugeWalk, Layer, Links

PLAN = ROOT / "runs/2026-12-26_explorer_lesson9_REGISTRATION.md"
DIGEST = "d5be06ed45fb1265c6481e75b73a42e1abf27fe8584bb019fe9e4acf4cdf71dd"
OUT = HERE / "walk_lab.json"
PLANES = ("ex", "ey", "bz", "pos", "neg", "px", "py")


def sparse(values: Iterable[int]) -> str:
    """Only nonzero entries. Index and value are decimal, including beyond 2^53."""
    return " ".join(f"{i}:{v}" for i, v in enumerate(values) if v)


def walk_data(w: GaugeWalk, units: int) -> dict:
    scale, remainder = divmod(units, 1 << w.mixes)
    if remainder or w.weight() != w.denominator:
        raise ValueError(f"bad charge scale or norm at tick {w.t}")
    # x fastest, then y. Within each site, real and imaginary parts of E, N, W, S.
    cells = (
        v
        for y in range(w.links.height)
        for x in range(w.links.width)
        for pair in w.cells.get((x, y), EMPTY)
        for v in pair
    )
    return {
        "q": str(w.charge), "n0": str(w.n0), "mixes": str(w.mixes),
        "scale": str(scale), "weight": str(w.weight()), "cells": sparse(cells),
    }


def frame(s: BackreactingBlock | ClosedBlock) -> dict:
    em = s.em
    if any(map(any, s.gauss_residuals())):
        raise ValueError(f"joint Gauss mismatch at tick {em.tick}")
    if isinstance(s, ClosedBlock):
        if s.totals() != s.origin:
            raise ValueError(f"account mismatch at tick {em.tick}")
        links = s.plus.links
        walks = [walk_data(w, w.charge * s.units) for w in (s.plus, s.minus)]
        background = ""
    else:
        links = s.walk.links
        walks = [walk_data(s.walk, s.units)]
        background = sparse(chain.from_iterable(s.background))
    return {
        "tick": str(em.tick), "root": em.state_root().hex(), "units": str(s.units),
        **{key: sparse(chain.from_iterable(getattr(em, key))) for key in PLANES},
        "ax": sparse(chain.from_iterable(links.ax)), "ay": sparse(chain.from_iterable(links.ay)),
        "background": background, "walks": walks,
    }


def strips(units: int, density: int) -> list[dict]:
    em = EMState.vacuum(5, 5, RULESET_PLASMA)
    em.pos = [[density] * 5 for _ in range(5)]
    em.neg = [[density] * 5 for _ in range(5)]
    sites = [(x, y) for y in range(5) for x in range(5)]
    cells = {(x, y): (ZERO, ZERO, (2 if x == 0 else 0, 0), (1 if y == 0 else 0, 0)) for x, y in sites}
    s = BackreactingBlock.start(em, cells, charge=1, units=units)
    reverse = Layer(routes={p: (2, 3, 0, 1) for p in sites})
    frames = [frame(s)]
    for layer in (Layer(), reverse, Layer(mix=True), Layer()):
        s = s.step(layer)
        frames.append(frame(s))
    return frames


def packets(sign: int) -> list[dict]:
    em = EMState.vacuum(33, 33, RULESET_PLASMA)
    cells = {(13, 16): ((1, 0), ZERO, ZERO, ZERO)}
    s = ClosedBlock.start(em, cells, cells, units=4**12)
    turn = Layer(routes={(16, 16): (2, 1, 0, 3)})
    plus, minus = turn if sign == 1 else Layer(), turn if sign == -1 else Layer()
    frames = [frame(s)]
    for _ in range(16):
        s = s.step(plus, minus)
        frames.append(frame(s))
    return frames


def wide() -> list[dict]:
    em = EMState.vacuum(3, 4, RULESET_PLASMA)
    links = Links(((1,) * 3,) * 4, ((3,) * 3,) * 4)
    cells = {(0, 0): (ZERO, ZERO, ((1 << 27) + 1, 0), (0, 1))}
    s = BackreactingBlock.start(em, cells, charge=1, units=4, links=links)
    return [frame(s), frame(s.step(Layer()))]


def build() -> bytes:
    if hashlib.sha256(PLAN.read_bytes()).hexdigest() != DIGEST:
        raise ValueError("YE-1 registration digest mismatch")
    cases = {
        "one": strips(0, 0), "two": strips(8, 0),
        "onePlasma": strips(0, MASS), "twoPlasma": strips(8, MASS),
        "minus": packets(-1), "plus": packets(1), "straight": packets(0), "wide": wide(),
    }
    # One frame per line, with LF on every platform.
    rows = []
    for name, frames in cases.items():
        body = ",\n".join(json.dumps(f, separators=(",", ":")) for f in frames)
        rows.append(f'"{name}":[\n{body}\n]')
    return ("{\n" + ",\n".join(rows) + "\n}\n").encode("ascii")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="fail on missing or stale data without writing")
    args = parser.parse_args()
    data = build()
    if args.check:
        if not OUT.is_file() or OUT.read_bytes() != data:
            sys.exit(f"Missing or stale {OUT.name}. Review Python changes and rerun {Path(__file__).name}.")
    else:
        OUT.write_bytes(data)
    print(f"{OUT.name}  {len(data)} bytes  SHA-256 {hashlib.sha256(data).hexdigest()}")
