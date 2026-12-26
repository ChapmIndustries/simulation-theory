"""ZC-1 B. Cold owner counts on the pinned YC-1 chains. Run with PYTHONPATH=src."""

from __future__ import annotations

from hashlib import sha256
from pathlib import Path
from typing import NamedTuple

from simtheory.contracts.backreaction import BackreactingBlock
from simtheory.contracts.quantum_walk_gauge import EMPTY, Site
from simtheory.coupled_cone import replay_region
from simtheory.coupled_ledger import State
from simtheory.coupled_publication import Headers, prepare

PLAN = Path(__file__).resolve().parents[1] / "runs/2026-12-26_coupled_local_replay_REGISTRATION.md"
DIGEST = "0b50ea50b83e290b5d8f49b48e6c42832a0d12ce933786b4b63b4964a4fd8ff6"
CORNERS = ((-1, -1), (0, -1), (-1, 0), (0, 0))


def require(condition: bool, reason: str) -> None:
    if not condition:
        raise RuntimeError(reason)


class Work(NamedTuple):
    owners: int
    checkpoint: int
    donors: int
    bz: int


def footprint(w: int, h: int, targets: set[Site], depth: int) -> tuple[tuple[int, ...], int, int]:
    """Independent distance enumeration, without calling the cone planner."""
    distance = {}
    for y in range(h):
        for x in range(w):
            distance[x, y] = min(
                min(abs(x - u), w - abs(x - u)) + min(abs(y - v), h - abs(y - v))
                for u, v in targets
            )
    sizes = tuple(sum(r <= 2 * j for r in distance.values()) for j in range(depth, -1, -1))
    # A donor can serve any target in its cross. A B' serves itself, east or north.
    faces = [min(r, distance[(x + 1) % w, y], distance[x, (y + 1) % h]) for (x, y), r in distance.items()]
    donors = sum(r <= 2 * j + 1 for j in range(depth) for r in distance.values())
    bz = sum(r <= 2 * j for j in range(depth) for r in faces)
    return sizes, donors, bz


def measure(states: tuple[State, ...], headers: Headers, depth: int, query: tuple[Site, ...]) -> Work:
    tip = states[-1]
    answer, stats = replay_region(
        states[-depth - 1], tip, headers[-depth - 1:], headers[-1].hash(), query, start=len(states)-1-depth,
    )
    em = tip.em
    w, h = em.width, em.height
    targets = {(x % w, y % h) for x, y in query}
    where = f"tip={headers[-1].height} depth={depth} query={query}"
    require(set(answer) == targets, "owner keys " + where)
    walks = (tip.walk,) if isinstance(tip, BackreactingBlock) else (tip.plus, tip.minus)
    links = walks[0].links
    for x, y in targets:
        expected = (
            tuple(g[y][x] for g in em.grids()),
            links.ax[y][x], links.ay[y][x],
            tuple(walk.cells.get((x, y), EMPTY) for walk in walks),
            tip.background[y][x] if isinstance(tip, BackreactingBlock) else None,
        )
        require(answer[x, y] == expected, f"wrong owner {(x, y)} " + where)
    sizes = stats.layer_sizes
    measured = sizes, stats.donor_cells, stats.bz_cells
    require(measured == footprint(w, h, targets, depth), "wrong workload " + where)
    require(sum(sizes) < w * h * (depth + 1), "no single-call saving " + where)
    if len(targets) == 1:
        saturation, start = (7, (1, 13, 41, 85, 141)) if w == 15 else (3, (1, 13, 31, 35))
        require((sizes[0] == w * h) == (depth >= saturation), "saturation " + where)
        require(sizes[::-1][:len(start)] == start[:depth + 1], "singleton sequence " + where)
    return Work(sum(sizes), sizes[0], stats.donor_cells, stats.bz_cells)


def run(name: str, height: int) -> None:
    states, headers = prepare(name)
    require(len(states) == len(headers) == height + 1, "wrong YC length " + name)
    em = states[0].em
    w, h = em.width, em.height
    require((w, h) == ((7, 5) if name == "random" else (15, 15)), "wrong YC dimensions " + name)
    n = w * h
    print(f"{name} successors={height} grid={w}x{h} binding_owners_per_call={2*n}")
    for d in range(1, min(8, height) + 1):
        separate = [measure(states, headers, d, (p,)) for p in CORNERS]
        shared = measure(states, headers, d, CORNERS)
        one = separate[0]
        four = sum(s.owners for s in separate)
        full = n * (d + 1)
        require(four == 4 * one.owners, "translation mismatch " + name)
        last_win = 4 if w == 15 else 1
        require(four < full if d <= last_win else four > full, f"crossover {name} d={d}")
        if w == 15 and d == 4:
            require((four, full) == (1124, 1125), "one-owner margin " + name)
        print(
            d, full, one.owners, shared.owners, four, one.checkpoint, shared.checkpoint,
            one.donors, one.bz, shared.donors, shared.bz,
            sum(s.donors for s in separate), sum(s.bz for s in separate),
        )
    entire = measure(states, headers, height, ((4, 6),))
    print(f"genesis {name} full={n*(height+1)} one={entire.owners} checkpoint={entire.checkpoint} "
          f"donors={entire.donors} bz={entire.bz}")


def main() -> None:
    require(sha256(PLAN.read_bytes()).hexdigest() == DIGEST, "ZC-1 registration digest")
    print("ZC-1 registration SHA-256", DIGEST)
    print("d full one shared four cp_one cp_shared donor_one B_one donor_shared B_shared donor_four B_four")
    for name, height in (("packet", 1000), ("charged", 6), ("sheet", 1000), ("random", 200)):
        run(name, height)
    print("PASS 2206 reference ticks | 30 suffix depths | 150 seam calls | 4 genesis calls")


if __name__ == "__main__":
    main()
