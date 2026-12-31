"""Precompute the Explorer 16 molecule movies with the ReactiveMD contracts.

Demonstration, not a registered test. Each movie starts from separate atoms
and steps them with an existing integer contract:

* water   ReactiveMD v0.2 (contracts/reactive_bend.py), H and O with the
          H-O-H angle term, so water can form and is bent.
* air, co2, mix
          CARBON law 18 (contracts/reactive_md/carbon.py), local H/O/N/C
          bonds with the O-C-O bend.

Between contract steps a harness outside the contract removes heat, as a
flame loses heat to its surroundings. Every eight femtoseconds it rescales
all momenta toward a target temperature in integers, keeps the total
momentum exactly, and books the kinetic energy it removed. Everything
between two rescales is plain contract arithmetic, so the run replays bit
for bit from the seed.

    python tests/fixtures/generate_molecules_lab.py            # about 15 min on 4 cores
    python tests/fixtures/generate_molecules_lab.py --check    # replays the first frames
"""

from __future__ import annotations

import argparse
import base64
import json
import math
import random
import sys
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path[:0] = [str(ROOT / "src")]

from simtheory import qct  # noqa: E402
from simtheory.contracts import reactive_bend as rb  # noqa: E402
from simtheory.contracts import reactive_md as md  # noqa: E402
from simtheory.contracts import reactive_subcycle as sub  # noqa: E402
from simtheory.contracts.reactive_md import carbon as c  # noqa: E402
from simtheory.contracts.reactive_md import nitrogen as air  # noqa: E402

OUT = HERE / "molecules_lab.json"
Q = rb.Q
KB = 8.617333262145e-5           # eV/K
AMU = 103.642691                 # eV per amu Å²/fs²
AMU_OF = (1.00794, 15.9994, 14.0067, 12.0)
SYMBOLS = "HONC"
FRAMES = 480
CHECK_FRAMES = 6


class Law18:
    """CARBON law 18, fine tick qct.DT (about 0.0099 fs)."""

    name = "CARBON law 18 (H/O/N/C bonds, O-C-O bend)"
    source = "src/simtheory/contracts/reactive_md/carbon.py"
    dt = qct.DT

    def momentum(self, e: int, v: float) -> int:
        return round(v * self.dt * Q * 128 * c.MASS[e])

    def kinetic(self, e: int, p: tuple[int, int, int]) -> float:
        return rb.dot(p, p) / (2**69 * c.MASS[e])

    def step(self, sp, x, p, box):
        ev = air._local(sp, x, box, c._evaluate)
        p = rb.plus(p, sub.scale(ev.kick, 2))
        return ev, sub.wrap(x, air._drift(p, sp, c.MASS), box, 1), p

    def check(self, box, sp, x, p, tick):
        return c.Frame(box, sp, x, p, tick).root()


class V02:
    """ReactiveMD v0.2, tick md.DT_FS (about 0.0795 fs). H and O only."""

    name = "ReactiveMD v0.2 (H/O bonds with the H-O-H angle)"
    source = "src/simtheory/contracts/reactive_bend.py"
    dt = md.DT_FS

    def momentum(self, e: int, v: float) -> int:
        return round(v * self.dt * Q * rb.MASS[e])

    def kinetic(self, e: int, p: tuple[int, int, int]) -> float:
        return rb.dot(p, p) / (4 * rb.MASS[e] * rb.U)

    def step(self, sp, x, p, box):
        ev = rb.local_evaluation(box, sp, x)
        p = rb.plus(p, ev.kick)
        return ev, rb.move(x, p, sp, box, 1), p

    def check(self, box, sp, x, p, tick):
        return rb.State(box, sp, x, p, tick).root().hex()


LAWS = {"v02": V02(), "l18": Law18()}

# key: law, (H, O, N, C), box in Å, start K, hold fraction, end K, picoseconds, seed
SCENARIOS = {
    "water": ("v02", (20, 10, 0, 0), 9.5, 2000, 0.3, 600, 16.0, 1),
    "air": ("l18", (0, 12, 12, 0), 10.5, 3000, 0.5, 700, 12.0, 1),
    "co2": ("l18", (0, 16, 0, 5), 10.5, 3000, 0.5, 700, 12.0, 1),
    "mix": ("l18", (10, 10, 4, 4), 11.5, 3000, 0.5, 700, 12.0, 1),
}
TITLES = {
    "water": ("Water", "20 hydrogen and 10 oxygen atoms"),
    "air": ("Air", "12 nitrogen and 12 oxygen atoms"),
    "co2": ("Carbon dioxide", "5 carbon and 16 oxygen atoms"),
    "mix": ("All four", "10 H, 10 O, 4 N and 4 C atoms"),
}


def formula(symbols: list[str]) -> str:
    n = Counter(symbols)
    order = "CNHO" if "C" in n else "NHO" if "N" in n else "HO"
    order += "".join(s for s in "CNHO" if s not in order)
    return "".join(s + (str(n[s]) if n[s] > 1 else "") for s in order if n[s])


def census(sp: tuple[int, ...], bonds) -> dict[str, int]:
    parent = list(range(len(sp)))

    def find(i: int) -> int:
        while parent[i] != i:
            parent[i] = parent[parent[i]]
            i = parent[i]
        return i

    for i, j in bonds:
        parent[find(i)] = find(j)
    groups: dict[int, list[str]] = {}
    for i, e in enumerate(sp):
        groups.setdefault(find(i), []).append(SYMBOLS[e])
    return dict(Counter(formula(g) for g in groups.values()))


def genesis(law, counts, box_a: float, kelvin: float, seed: int):
    g = random.Random(seed)
    sp = [e for e, k in enumerate(counts) for _ in range(k)]
    g.shuffle(sp)
    pts: list[list[float]] = []
    while len(pts) < len(sp):
        q = [g.uniform(0, box_a) for _ in range(3)]
        if all(sum(((a - b + box_a / 2) % box_a - box_a / 2) ** 2 for a, b in zip(q, r)) > 2.1**2 for r in pts):
            pts.append(q)
    box = int(box_a * Q) // 2 * 2
    x = tuple(tuple(int(v * Q) % box for v in q) for q in pts)
    p = [[law.momentum(e, g.gauss(0, math.sqrt(KB * kelvin / (AMU_OF[e] * AMU)))) for _ in range(3)] for e in sp]
    for k in range(3):
        p[0][k] -= sum(row[k] for row in p)
    return box, tuple(sp), x, tuple(tuple(row) for row in p)


def run(key: str, frames: int = FRAMES) -> dict:
    law_key, counts, box_a, t0, hold, t1, ps, seed = SCENARIOS[key]
    law = LAWS[law_key]
    box, sp, x, p = genesis(law, counts, box_a, t0, seed)
    ticks = round(ps * 1000 / law.dt)
    per = ticks // FRAMES
    ticks = per * FRAMES
    every = round(8 / law.dt)          # heat-loss harness period, 8 fs
    tau = 200 / law.dt                 # relaxation time, 200 fs
    hold_t = round(hold * ticks)
    dof = 1.5 * (len(sp) - 1)
    momentum0 = tuple(sum(r[k] for r in p) for k in range(3))
    removed = 0.0
    pos: list[int] = []
    bonds_out: list[list[int]] = []
    temps: list[int] = []
    removed_out: list[float] = []
    exact = True
    for k in range(per * frames + 1):
        ev, x2, p2 = law.step(sp, x, p, box)
        if k % per == 0:
            pos.extend(min(65535, round(v / box * 65536)) % 65536 for row in x for v in row)
            bonds_out.append([v for e in ev.bonds for v in e])
            ke = sum(law.kinetic(e, r) for e, r in zip(sp, p))
            temps.append(round(ke / dof / KB))
            removed_out.append(round(removed, 3))
        if k == per * frames:
            break
        x, p = x2, p2
        if tuple(sum(r[i] for r in p) for i in range(3)) != momentum0:
            exact = False
        if (k + 1) % every == 0:
            target = t0 if k < hold_t else t0 + (t1 - t0) * min(1.0, (k - hold_t) / (ticks - hold_t))
            ke = sum(law.kinetic(e, r) for e, r in zip(sp, p))
            lam = math.sqrt(max(0.0, 1 + every / tau * (target / (ke / dof / KB) - 1)))
            num = round(lam * (1 << 20))
            scaled = [[(v * num + (1 << 19)) >> 20 for v in r] for r in p]
            for i in range(3):
                scaled[0][i] += momentum0[i] - sum(r[i] for r in scaled)
            p = tuple(tuple(r) for r in scaled)
            removed += ke - sum(law.kinetic(e, r) for e, r in zip(sp, p))
    flat_bonds = bytes(v for f in bonds_out for v in f)
    title, atoms = TITLES[key]
    return {
        "key": key, "title": title, "atoms": atoms, "law": law.name, "source": law.source,
        "species": "".join(SYMBOLS[e] for e in sp), "box": box_a, "seed": seed,
        "startK": t0, "endK": t1, "holdPs": round(hold * ps, 3), "ps": round(ticks * law.dt / 1000, 4),
        "tickFs": law.dt, "ticksPerFrame": per, "frames": frames + 1,
        "positions": base64.b64encode(b"".join(v.to_bytes(2, "little") for v in pos)).decode(),
        "bondCounts": [len(f) // 2 for f in bonds_out],
        "bonds": base64.b64encode(flat_bonds).decode(),
        "temperature": temps, "removedEv": removed_out,
        "momentumExact": exact, "finalRoot": law.check(box, sp, x, p, per * frames),
        "finalCensus": census(sp, [tuple(bonds_out[-1][i:i + 2]) for i in range(0, len(bonds_out[-1]), 2)]),
    }


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--check", action="store_true", help="replay the first frames of every movie and compare")
    ap.add_argument("--only", choices=sorted(SCENARIOS))
    a = ap.parse_args()
    keys = [a.only] if a.only else list(SCENARIOS)
    if a.check:
        saved = {m["key"]: m for m in json.loads(OUT.read_text())["movies"]}
        for key in keys:
            fresh = run(key, CHECK_FRAMES)
            n = 6 * len(saved[key]["species"]) * (CHECK_FRAMES + 1)
            if base64.b64decode(saved[key]["positions"])[:n] != base64.b64decode(fresh["positions"]):
                raise SystemExit(f"{key}: positions differ")
            if saved[key]["temperature"][:CHECK_FRAMES + 1] != fresh["temperature"]:
                raise SystemExit(f"{key}: temperatures differ")
            print(key, "first", CHECK_FRAMES, "frames match")
        return
    with ProcessPoolExecutor(len(keys)) as pool:
        movies = list(pool.map(run, keys))
    if a.only and OUT.exists():
        old = {m["key"]: m for m in json.loads(OUT.read_text())["movies"]}
        old[a.only] = movies[0]
        movies = [old[k] for k in SCENARIOS if k in old]
    OUT.write_text(json.dumps({"generator": "tests/fixtures/generate_molecules_lab.py", "movies": movies},
                              separators=(",", ":")) + "\n")
    for m in movies:
        print(m["key"], m["finalCensus"], "momentum exact" if m["momentumExact"] else "MOMENTUM DRIFT", m["finalRoot"])


if __name__ == "__main__":
    main()
