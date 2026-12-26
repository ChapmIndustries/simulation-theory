"""Generate ZE-1 from the two scalar Python contracts, or verify the committed bytes with --check."""

import argparse
import hashlib
import json
import sys
from collections.abc import Iterable
from dataclasses import astuple, dataclass
from itertools import chain
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT / "src"))
from simtheory.contracts.closed_system import ClosedBlock
from simtheory.contracts.lattice_em import MASS, RULESET_PLASMA, EMState
from simtheory.contracts.quantum_walk import ZERO, norm2
from simtheory.contracts.quantum_walk_gauge import EMPTY, GaugeWalk, Layer, Site
from simtheory.contracts.recoiling_walker import D, G, RecoilBlock

PLAN = ROOT / "runs/2026-12-26_explorer_lesson10_REGISTRATION.md"
DIGEST = "d3901a43729ccb13c2bcead7a5a5fbc78e912c04c70929a72d0f71c3b0ed68bc"
OUT = HERE / "recoil_lab.json"
PLANES = ("ex", "ey", "bz", "pos", "neg", "px", "py")
Block = RecoilBlock | ClosedBlock
Triple = tuple[int, int, int]


@dataclass(frozen=True)
class Case:
    width: int = 9
    height: int = 5
    source: Site = (2, 2)
    site: Site = (4, 2)
    units: int = 64
    steps: int = 6
    density: int = 0
    frozen: bool = False
    select: int = 1
    directions: tuple[int, int] = (0, 0)


CASES = {
    "free": Case(),
    "frozen": Case(frozen=True),
    "plasma": Case(density=1),
    "frozenPlasma": Case(density=1, frozen=True),
    "worked": Case(7, 7, (3, 3), (3, 3), 16, 3),
    "west": Case(7, 5, (0, 2), (0, 2), 16, 3, select=-1, directions=(2, 2)),
    "dense": Case(5, 5, (0, 0), (0, 0), 16, 3, density=MASS, directions=(1, 3)),
}


def history(c: Case) -> list[Block]:
    em = EMState.vacuum(c.width, c.height, RULESET_PLASMA)
    if c.density:
        for y in range(c.height):
            em.pos[y] = [c.density] * c.width
            em.neg[y] = [c.density] * c.width
            em.ey[y] = [4] * c.width
    plus, minus = ({c.source: tuple((1, 0) if d == i else ZERO for d in range(4))} for i in c.directions)
    s: Block
    if c.frozen:
        s = ClosedBlock.start(em, plus, minus, units=c.units)
    else:
        s = RecoilBlock.start(
            em,
            plus,
            minus,
            units=c.units,
            site=c.site,
            mass=4 * c.units,
            select=c.select,
            tag_fuel=16 * c.units * G,
            grain_fuel=1 << 100,
        )
    turn = Layer(routes={c.site: (2, 1, 0, 3)})
    path = [s]
    for _ in range(c.steps):
        s = s.step(turn, Layer()) if isinstance(s, ClosedBlock) else s.step()
        path.append(s)
    return path


def accounts(s: Block) -> list[Triple]:
    """Absolute energy in 8G units and doubled momenta, before subtracting each energy baseline."""
    em = s.em
    field = fx = fy = plasma = cx = cy = wx = wy = 0
    for y in range(em.height):
        for x in range(em.width):
            ex, ey, b = em.ex[y][x], em.ey[y][x], em.bz[y][x]
            nx, ny = em.link_densities(x, y)
            px, py = em.px[y][x], em.py[y][x]
            field += MASS * (ex**2 + ey**2 + 4 * b**2 - b * em.curl_e(x, y))
            fx += 4 * b * (ey + em.ey[y][(x + 1) % em.width])
            fy -= 4 * b * (ex + em.ex[(y + 1) % em.height][x])
            plasma += nx * px * (px - ex) + ny * py * (py - ey)
            cx += 2 * nx * px
            cy += 2 * ny * py
    for walk in (s.plus, s.minus):
        for coin in walk.cells.values():
            east, north, west, south = map(norm2, coin)
            wx += 2 * s.units * (east - west)
            wy += 2 * s.units * (north - south)
    if isinstance(s, RecoilBlock):
        body = s.mechanical()
        work = 0
    else:
        a = s.accounts
        body = (0, a.support_x, a.support_y)
        work = a.w_plus + a.w_minus
        plasma += a.plasma
    return [(D * field, fx, fy), (D * work, wx, wy), body, (D * plasma, cx, cy)]


def sparse(values: Iterable[int]) -> str:
    return " ".join(f"{i}:{v}" for i, v in enumerate(values) if v)


def decimals(values: Iterable[int]) -> list[str]:
    return [str(v) for v in values]


def walk_data(w: GaugeWalk, units: int) -> dict:
    if w.mixes or w.weight() != w.n0:
        raise ValueError(f"mix or norm error at tick {w.t}")
    cells = (
        v
        for y in range(w.links.height)
        for x in range(w.links.width)
        for pair in w.cells.get((x, y), EMPTY)
        for v in pair
    )
    return {
        "q": str(w.charge),
        "n0": str(w.n0),
        "mixes": str(w.mixes),
        "scale": str(w.charge * units),
        "weight": str(w.weight()),
        "cells": sparse(cells),
    }


def frame(s: Block, start: Block, baseline: list[Triple]) -> dict:
    em, links = s.em, s.plus.links
    totals = s.totals()
    if totals != start.origin or s.origin != start.origin or any(map(any, s.gauss_residuals())):
        raise ValueError(f"conservation or Gauss mismatch at tick {em.tick}")
    rows = [decimals((e - initial[0], x, y)) for (e, x, y), initial in zip(accounts(s), baseline, strict=True)]
    if [sum(map(int, col)) for col in zip(*rows, strict=True)] != [0, *totals[1:]]:
        raise ValueError(f"chart mismatch at tick {em.tick}")
    result = {
        "width": em.width,
        "height": em.height,
        "tick": str(em.tick),
        "units": str(s.units),
        **{key: sparse(chain.from_iterable(getattr(em, key))) for key in PLANES},
        "ax": sparse(chain.from_iterable(links.ax)),
        "ay": sparse(chain.from_iterable(links.ay)),
        "walks": [walk_data(w, s.units) for w in (s.plus, s.minus)],
        "root": em.state_root().hex(),
        "joint": s.state_root().hex(),
        "origin": decimals(s.origin),
        "totals": decimals(totals),
        "rows": rows,
    }
    if isinstance(s, RecoilBlock) and isinstance(start, RecoilBlock):
        # Omitted grain IDs denote the centered genesis bodies, never the previous frame.
        result.update(
            select=str(s.select),
            tag=decimals(s.tag.words()),
            grains={str(i): decimals(g.words()) for i, g in enumerate(s.grains) if g != start.grains[i]},
        )
    elif isinstance(s, ClosedBlock):
        result["accounts"] = decimals(astuple(s.accounts))
    else:
        raise ValueError("changed contract during replay")
    return result


def predictions(name: str, path: list[Block]) -> None:
    def check(ok: bool, label: str) -> None:
        if not ok:
            raise ValueError(f"{name} failed ZE-1: {label}")

    first, last = path[1], path[-1]
    if name == "worked":
        check(
            [(s.tag.x, s.tag.px, s.tag.fuel) for s in path[1:] if isinstance(s, RecoilBlock)]
            == [(4, 64, 192 * G), (5, 128, 0), (6, 128, 0)],
            "worked reversal",
        )
        check(last.em.bz[3][4] == -1, "magnetic probe")
        if isinstance(last, RecoilBlock):
            before = last.state_root()
            try:
                last.step()
            except ValueError as exc:
                check("divisible by four" in str(exc) and last.state_root() == before, "atomic rejection")
            else:
                raise ValueError("worked accepted an inexact fourth step")
    elif name == "west":
        second = path[2]
        check(
            isinstance(first, RecoilBlock)
            and (first.tag.px, first.tag.x, first.tag.rx) == (-64, 0, -64)
            and first.minus.site_weight((1, 2)) == first.plus.site_weight((6, 2)) == 1,
            "west tie",
        )
        check(isinstance(second, RecoilBlock) and second.tag.x == 6 and second.tag.px == -64, "west wrap")
    elif name == "dense":
        check(all(isinstance(s, RecoilBlock) and s.tag.px == s.tag.py == 0 for s in path), "no kick")
        check(accounts(first)[3][2] == -2 * 25 * 4 * MASS, "carrier kick")
        check(first.plus.cells[0, 1][1] == first.minus.cells[0, 4][3] == (0, -1), "seam phases")
    else:
        free = isinstance(first, RecoilBlock)
        check([accounts(s)[1][1] for s in path] == [256, 256, 256, 0] + [-256 if free else 0] * 3, "walker Px")
        contact, caught = path[3:5]
        if isinstance(contact, RecoilBlock) and isinstance(caught, RecoilBlock) and isinstance(last, RecoilBlock):
            check((contact.tag.x, contact.tag.rx, contact.tag.px) == (5, -256, 256), "tie")
            check((caught.tag.x, caught.tag.px, caught.tag.fuel, last.tag.x) == (6, 512, 0, 8), "catch and coast")
        if name in ("plasma", "frozenPlasma"):
            check([r[2] for r in accounts(first)] == [0, 0, 360, -360], "transverse exchange")
            check(not isinstance(first, RecoilBlock) or first.tag.py == 0, "tag isolation")
        else:
            check(contact.em.ex[2][3:5] == [64, 64] and accounts(contact)[0][0] == 2 * 64**2 * 4 * G, "field")
            check(not isinstance(contact, ClosedBlock) or contact.accounts.support_x == 256, "support")


def build() -> bytes:
    if hashlib.sha256(PLAN.read_bytes()).hexdigest() != DIGEST:
        raise ValueError("ZE-1 registration digest mismatch")
    cases = []
    count = 0
    for name, case in CASES.items():
        path = history(case)
        predictions(name, path)
        baseline = accounts(path[0])
        frames = [frame(s, path[0], baseline) for s in path]
        count += len(frames)
        body = ",\n".join(json.dumps(f, separators=(",", ":")) for f in frames)
        cases.append(f'"{name}":[\n{body}\n]')
    if (len(cases), count) != (7, 40):
        raise ValueError("incomplete ZE-1 histories")
    return ("{\n" + ",\n".join(cases) + "\n}\n").encode("ascii")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="fail on missing or stale data without writing")
    args = parser.parse_args()
    data = build()
    if args.check:
        if not OUT.is_file() or OUT.read_bytes() != data:
            sys.exit(f"Missing or stale {OUT.name}. Review Python changes before regeneration.")
    else:
        OUT.write_bytes(data)
    print(f"{OUT.name}  {len(data)} bytes  SHA-256 {hashlib.sha256(data).hexdigest()}")
