"""Precompute the Explorer 16 molecule movies with the ReactiveMD contracts.

Demonstration, not a registered test. Each movie starts from separate atoms
and steps them with an existing integer contract:

* water   ReactiveMD v0.2 (contracts/reactive_bend.py), H and O with the
          H-O-H angle term, so water can form and is bent.
* air, co2, mix
          CARBON law 18 (contracts/reactive_md/carbon.py), local H/O/N/C
          bonds with the O-C-O bend.

Each movie is a chain of blocks on a 3D ledger. The box is a 6 x 6 x 6
grid of cell accounts (six stacked layers of 6 x 6 cells); an account's
tokens are the atoms inside it. One block holds a fixed number of contract
steps and the heat entries between them, and commits:

* the exact cell-account root (every atom's integer position and momentum),
* the view root over the same accounts with 16-bit positions, which the
  browser rebuilds from the frame it is showing,
* the contract's bond list for that frame,
* the exact energy at the end of the block and the heat booked in it.

The energy audit requires |E_end + heat - E_start| <= 1/10 eV per block.
Heat entries come from a harness outside the contract that removes heat,
as a flame loses heat to its surroundings: every eight femtoseconds it
rescales all momenta toward a target temperature in integers, keeps the
total momentum exactly, and books the exact energy change. Everything
between two entries is plain contract arithmetic, so the chain replays bit
for bit from the seed.

    python tests/fixtures/generate_molecules_lab.py            # about 45 min on 4 cores
    python tests/fixtures/generate_molecules_lab.py --check    # replays the first blocks
"""

from __future__ import annotations

import argparse
import base64
import hashlib
import json
import math
import random
import sys
from collections import Counter
from fractions import Fraction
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
    ruleset = c.RULESET
    dt = qct.DT
    every = 800                       # ticks per heat entry, about 7.95 fs
    den = c.DEN                       # energy unit: 1/DEN eV, exact

    def momentum(self, e: int, v: float) -> int:
        return round(v * self.dt * Q * 128 * c.MASS[e])

    def kinetic(self, e: int, p: tuple[int, int, int]) -> float:
        return rb.dot(p, p) / (2**69 * c.MASS[e])

    def step(self, sp, x, p, box):
        ev = air._local(sp, x, box, c._evaluate)
        p = rb.plus(p, sub.scale(ev.kick, 2))
        return ev, sub.wrap(x, air._drift(p, sp, c.MASS), box, 1), p

    def energy(self, box, sp, x, p) -> int:
        value = c.Frame(box, sp, x, p).energy() * self.den
        if value.denominator != 1:
            raise ArithmeticError("energy unit")
        return value.numerator


class V02:
    """ReactiveMD v0.2, tick md.DT_FS (about 0.0795 fs). H and O only."""

    name = "ReactiveMD v0.2 (H/O bonds with the H-O-H angle)"
    source = "src/simtheory/contracts/reactive_bend.py"
    ruleset = rb.RULESET
    dt = md.DT_FS
    every = 100                       # ticks per heat entry, about 7.95 fs
    den = rb.U * 4 * math.lcm(*rb.MASS)

    def momentum(self, e: int, v: float) -> int:
        return round(v * self.dt * Q * rb.MASS[e])

    def kinetic(self, e: int, p: tuple[int, int, int]) -> float:
        return rb.dot(p, p) / (4 * rb.MASS[e] * rb.U)

    def step(self, sp, x, p, box):
        ev = rb.local_evaluation(box, sp, x)
        p = rb.plus(p, ev.kick)
        return ev, rb.move(x, p, sp, box, 1), p

    def energy(self, box, sp, x, p) -> int:
        st = rb.State(box, sp, x, p)
        value = st.energy(st.forces()) * self.den
        if value.denominator != 1:
            raise ArithmeticError("energy unit")
        return value.numerator


LAWS = {"v02": V02(), "l18": Law18()}

# key: law, (H, O, N, C), box in Å, start K, hold fraction, end K, heat entries per block, seed
SCENARIOS = {
    "water": ("v02", (20, 10, 0, 0), 9.5, 2000, 0.3, 600, 4, 1),
    "air": ("l18", (0, 12, 12, 0), 10.5, 3000, 0.5, 700, 3, 1),
    "co2": ("l18", (0, 16, 0, 5), 10.5, 3000, 0.5, 700, 3, 1),
    "mix": ("l18", (10, 10, 4, 4), 11.5, 3000, 0.5, 700, 3, 1),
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


# ---------------------------------------------------------------- 3D ledger
# The box is a G x G x G grid of cell accounts: G layers of G x G cells,
# address (z * G + y) * G + x. An atom belongs to the cell of its 16-bit
# box coordinate q = x * 65536 // box, cell = q * G >> 16, so the browser
# assigns cells exactly as Python does. Person strings are at most 16 bytes.
G = 6
BAND = Fraction(1, 10)               # eV allowed between audited energy and heat books per block


def _h(person: str, data: bytes) -> bytes:
    return hashlib.blake2b(data, digest_size=32, person=person.encode()).digest()


def _u32(v: int) -> bytes:
    return v.to_bytes(4, "little")


def _u64(v: int) -> bytes:
    return v.to_bytes(8, "little")


def _i64(v: int) -> bytes:
    return v.to_bytes(8, "little", signed=True)


def _i256(v: int) -> bytes:
    return v.to_bytes(32, "little", signed=True)


def quantize(x, box: int) -> list[list[int]]:
    return [[v * 65536 // box for v in row] for row in x]


def merkle(leaves: list[bytes]) -> bytes:
    level = leaves
    while len(level) > 1:
        nxt = [_h("st-chem-node", level[k] + level[k + 1]) for k in range(0, len(level) - 1, 2)]
        if len(level) % 2:
            nxt.append(level[-1])
        level = nxt
    return _h("st-chem-root", _u32(G) + level[0])


def cell_root(sp, q, rows=None) -> bytes:
    """Root over all G^3 accounts. rows=None: the view leaves the browser rebuilds
    (index, element, 16-bit position). rows=(x, p): exact leaves (full position and momentum)."""
    cells: list[list[int]] = [[] for _ in range(G**3)]
    for i, (a, b, z) in enumerate(q):
        cells[((z * G >> 16) * G + (b * G >> 16)) * G + (a * G >> 16)].append(i)
    leaves = []
    for addr, members in enumerate(cells):
        z, rest = divmod(addr, G * G)
        y, xx = divmod(rest, G)
        body = _u32(xx) + _u32(y) + _u32(z)
        for i in members:
            body += _u32(i) + bytes([sp[i]])
            if rows is None:
                body += b"".join(v.to_bytes(2, "little") for v in q[i])
            else:
                body += b"".join(_i64(v) for v in rows[0][i]) + b"".join(_i64(v) for v in rows[1][i])
        leaves.append(_h("st-chem-view" if rows is None else "st-chem-cell", body))
    return merkle(leaves)


def bonds_digest(bonds: list[int]) -> bytes:
    return _h("st-chem-bonds", bytes(bonds))


def block_hash(parent: bytes, height: int, ticks: int, entries: int, exact: bytes, view: bytes,
               bonds: bytes, energy: int, heat: int) -> bytes:
    return _h("st-chem-block", parent + _u32(height) + _u32(ticks) + _u32(entries) + exact + view + bonds
              + _i256(energy) + _i256(heat))


def genesis_hash(law, box: int, sp, seed: int, exact: bytes, view: bytes, bonds: bytes, energy: int, mom) -> bytes:
    return _h("st-chem-genesis", _u32(law.ruleset) + _u64(box) + _u32(len(sp)) + bytes(sp) + _u64(seed) + _u32(G)
              + exact + view + bonds + _i256(energy) + _i256(law.den) + _u64(BAND.numerator) + _u64(BAND.denominator)
              + b"".join(_i64(v) for v in mom))


def run(key: str, frames: int = FRAMES) -> dict:
    """One block per frame: per_block heat periods of contract steps, each followed by a heat entry."""
    law_key, counts, box_a, t0, hold, t1, per_block, seed = SCENARIOS[key]
    law = LAWS[law_key]
    box, sp, x, p = genesis(law, counts, box_a, t0, seed)
    every = law.every
    per = every * per_block            # contract steps per block
    ticks = per * FRAMES
    tau = 200 / law.dt                 # relaxation time, 200 fs
    hold_t = round(hold * ticks)
    dof = 1.5 * (len(sp) - 1)
    mom0 = tuple(sum(r[k] for r in p) for k in range(3))
    band = BAND * law.den
    pos: list[int] = []
    bonds_out: list[list[int]] = []
    temps: list[int] = []
    removed_out: list[float] = []
    hashes: list[bytes] = []
    exact_roots: list[bytes] = []
    energies: list[str] = []
    heats: list[str] = []
    worst = Fraction(0)
    removed = 0
    e_prev = law.energy(box, sp, x, p)
    e0 = e_prev
    parent = b""
    heat = 0
    for k in range(per * frames + 1):
        ev, x2, p2 = law.step(sp, x, p, box)
        if k % per == 0:
            q = quantize(x, box)
            pos.extend(v for row in q for v in row)
            flat = [v for e in ev.bonds for v in e]
            bonds_out.append(flat)
            temps.append(round(sum(law.kinetic(e, r) for e, r in zip(sp, p)) / dof / KB))
            removed_out.append(round(float(Fraction(removed, law.den)), 3))
            exact = cell_root(sp, q, (x, p))
            view, bd = cell_root(sp, q), bonds_digest(flat)
            energy = law.energy(box, sp, x, p)
            if k == 0:
                parent = genesis_hash(law, box, sp, seed, exact, view, bd, energy, mom0)
                genesis_h, genesis_exact = parent, exact
            else:
                drift = energy + heat - e_prev
                worst = max(worst, abs(Fraction(drift, law.den)))
                if abs(drift) > band:
                    raise ArithmeticError(f"{key}: energy audit failed in block {k // per}")
                parent = block_hash(parent, k // per, per, per_block, exact, view, bd, energy, heat)
                hashes.append(parent)
                exact_roots.append(exact)
                energies.append(format(energy, "x"))
                heats.append(format(heat, "x"))
            e_prev, heat = energy, 0
        if k == per * frames:
            break
        x, p = x2, p2
        if tuple(sum(r[i] for r in p) for i in range(3)) != mom0:
            raise ArithmeticError("momentum")
        if (k + 1) % every == 0:
            target = t0 if k < hold_t else t0 + (t1 - t0) * min(1.0, (k - hold_t) / (ticks - hold_t))
            ke = sum(law.kinetic(e, r) for e, r in zip(sp, p))
            lam = math.sqrt(max(0.0, 1 + every / tau * (target / (ke / dof / KB) - 1)))
            num = round(lam * (1 << 20))
            scaled = [[(v * num + (1 << 19)) >> 20 for v in r] for r in p]
            for i in range(3):
                scaled[0][i] += mom0[i] - sum(r[i] for r in scaled)
            before = law.energy(box, sp, x, p)
            p = tuple(tuple(r) for r in scaled)
            booked = before - law.energy(box, sp, x, p)   # exact heat entry, positions unchanged
            heat += booked
            removed += booked
    title, atoms = TITLES[key]
    return {
        "key": key, "title": title, "atoms": atoms, "law": law.name, "source": law.source,
        "ruleset": law.ruleset, "species": "".join(SYMBOLS[e] for e in sp), "box": box_a, "boxInt": str(box),
        "seed": seed, "grid": G, "den": format(law.den, "x"), "band": [BAND.numerator, BAND.denominator],
        "startK": t0, "endK": t1, "holdPs": round(hold * ticks * law.dt / 1000, 3), "ps": round(ticks * law.dt / 1000, 4),
        "tickFs": law.dt, "ticksPerFrame": per, "heatEntriesPerBlock": per_block, "frames": frames + 1,
        "positions": base64.b64encode(b"".join(v.to_bytes(2, "little") for v in pos)).decode(),
        "bondCounts": [len(f) // 2 for f in bonds_out],
        "bonds": base64.b64encode(bytes(v for f in bonds_out for v in f)).decode(),
        "temperature": temps, "removedEv": removed_out,
        "genesis": {"hash": genesis_h.hex(), "cellRoot": genesis_exact.hex(), "energy": format(e0, "x"), "momentum": [str(v) for v in mom0]},
        "blockHashes": base64.b64encode(b"".join(hashes)).decode(),
        "cellRoots": base64.b64encode(b"".join(exact_roots)).decode(),
        "energy": energies, "heat": heats, "worstDriftEv": round(float(worst), 6),
        "momentumExact": True, "tip": hashes[-1].hex() if hashes else genesis_h.hex(),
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
            n_hash = 32 * CHECK_FRAMES
            for field in ("blockHashes", "cellRoots"):
                if base64.b64decode(saved[key][field])[:n_hash] != base64.b64decode(fresh[field]):
                    raise SystemExit(f"{key}: {field} differ")
            if saved[key]["genesis"] != fresh["genesis"] or saved[key]["energy"][:CHECK_FRAMES] != fresh["energy"]:
                raise SystemExit(f"{key}: genesis or energy books differ")
            print(key, "first", CHECK_FRAMES, "blocks match (frames, cell roots, energy and heat books)")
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
        print(m["key"], m["finalCensus"], "worst drift", m["worstDriftEv"], "eV, tip", m["tip"])


if __name__ == "__main__":
    main()
