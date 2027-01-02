"""Natural-abundance chamber. Demonstration, not a registered test.

Fills the RM-36 chamber (18 Å periodic box, exact 2000 K heat bath, law 23
MIXED_CHEMISTRY with every H/O/N/C law active, native kernel) with separate
atoms in the proportions found in nature, then counts which molecules form.

Chambers
  cosmic  256 atoms at the real cosmic (solar) ratio of the elements the
          laws know. At that ratio 256 atoms are all hydrogen: oxygen, the
          third most common element, is 1 atom in about 2,000.
  heavy   The same real ratio among the heavy atoms (O : C : N = 28 : 16 : 4,
          solar 4.90 : 2.69 : 0.68, so carbon stays below oxygen as in nature)
          but about 275 times more heavy atoms per hydrogen, so a 256-atom
          chamber holds enough of them for chemistry to show.

Helium (8% of atoms in nature) and neon are inert and not in the laws; iron,
silicon, magnesium and sulfur (together under 0.02% of atoms) have no laws.
Both are listed in the note, not simulated.

    python experiments/nature_chamber.py cosmic OUT_DIR [TICKS] [LAW] [REPLICA]
    python experiments/nature_chamber.py heavy OUT_DIR [TICKS] [LAW] [REPLICA]

LAW is 23 (MIXED_CHEMISTRY, default) or 27 (VALENCE_CHEMISTRY: carbon
valence 4, nitrogen valence 3). REPLICA (default 0) shifts the seed, so
several 256-atom chambers run in parallel act as one larger chamber.

Needs experiments/_rm36.so (build line in runs/2026-12-31_rm36.md).
"""

from __future__ import annotations

import json
import random
import sys
import time
from collections import Counter
from itertools import product
from pathlib import Path

from simtheory import mixed_native as mb
from simtheory.contracts import reactive_bend as b
from simtheory.contracts import reactive_subcycle as sub
from simtheory.contracts.reactive_md import DT_FS, mixed, valence

H, O, N, C = 0, 1, 2, 3
CHAMBERS = {"cosmic": {H: 256}, "heavy": {H: 208, O: 28, C: 16, N: 4}}
SEED = {"cosmic": 20270101, "heavy": 20270102}


def genesis(key: str, law: int = 23, replica: int = 0) -> mixed.Frame:
    seed = SEED[key] + 1000 * replica
    rng = random.Random(seed)
    box = mb.SIDE * b.Q
    grid = 7
    sites = list(product(range(grid), repeat=3))
    rng.shuffle(sites)
    sp = [e for e, n in CHAMBERS[key].items() for _ in range(n)]
    rng.shuffle(sp)
    jitter = b.Q // 5
    x = []
    for (i, j, k), _ in zip(sites, sp, strict=False):
        x.append(sub.vector(*(((2 * a + 1) * box // (2 * grid) + rng.randint(-jitter, jitter)) % box for a in (i, j, k))))
    frame = valence.Frame if law == 27 else mixed.Frame
    return frame(box, tuple(sp), tuple(x), (b.ZERO,) * len(sp), seed=seed, temperature=mb.TEMP)


def formula(atoms: list[int]) -> str:
    n = Counter("HONC"[a] for a in atoms)
    order = "CNHO" if "C" in n else "NHO"
    return "".join(s + (str(n[s]) if n[s] > 1 else "") for s in order if n[s])


def census(f: mixed.Frame, ev: b.Evaluation) -> dict[str, int]:
    parent = list(range(len(f.species)))

    def find(i: int) -> int:
        while parent[i] != i:
            parent[i] = parent[parent[i]]
            i = parent[i]
        return i

    for i, j in ev.bonds:
        parent[find(i)] = find(j)
    groups: dict[int, list[int]] = {}
    for i, s in enumerate(f.species):
        groups.setdefault(find(i), []).append(s)
    return dict(Counter(formula(g) for g in groups.values()))


def main() -> None:
    key, out = sys.argv[1], Path(sys.argv[2])
    target = int(sys.argv[3]) if len(sys.argv) > 3 else 3 * 1048576
    law = int(sys.argv[4]) if len(sys.argv) > 4 else 23
    replica = int(sys.argv[5]) if len(sys.argv) > 5 else 0
    if law not in (23, 27) or replica < 0:
        raise SystemExit("LAW is 23 or 27; REPLICA >= 0")
    out.mkdir(parents=True, exist_ok=True)
    start = time.process_time()
    f = genesis(key, law, replica)
    ev = f.forces()
    series = [{"tick": 0, "ps": 0.0, "counts": census(f, ev)}]
    f, q0, r0, _ = mb.contact(f, ev)
    origin, momentum = mb.energy(f, ev), f.momentum()
    heat = defect = peak = 0
    recoil = b.ZERO
    while f.tick < target:
        if f.tick:
            f, q, r, _ = mb.contact(f, ev)
            heat += q
            recoil = mb.add(recoil, r)
        old = mb.energy(f, ev)
        f, ev, raw, _ = mb.advance(f, mb.PERIOD)
        _, defect, part = mb.audit(raw, old, heat, defect, origin)
        mb.check(mb.add(f.momentum(), recoil) == momentum, "momentum ledger")
        peak = max(peak, part)
        if f.tick % 16384 == 0:
            ps = f.tick * DT_FS / 8 / 1000
            series.append({"tick": f.tick, "ps": round(ps, 4), "counts": census(f, ev)})
            (out / "series.json").write_text(json.dumps(series, separators=(",", ":")) + "\n")
        if f.tick % 131072 == 0:
            print(key, f"{f.tick * DT_FS / 8000:.2f} ps", round(time.process_time() - start), "cpu s",
                  sorted(series[-1]["counts"].items(), key=lambda kv: -kv[1])[:10], flush=True)
    if series[-1]["tick"] != f.tick:
        series.append({"tick": f.tick, "ps": round(f.tick * DT_FS / 8 / 1000, 4), "counts": census(f, ev)})
    bonds = [list(e) for e in ev.bonds]
    meta = {
        "chamber": key, "atoms": {"HONC"[e]: n for e, n in CHAMBERS[key].items()}, "seed": f.seed,
        "replica": replica, "side_angstrom": mb.SIDE, "bath_K": mb.TEMP,
        "law": "VALENCE_CHEMISTRY law 27 (0x434D001A)" if law == 27 else "MIXED_CHEMISTRY law 23 (0x434D0016)",
        "ticks": f.tick, "ps": f.tick * DT_FS / 8 / 1000, "frame_root": f.root(),
        "peak_energy_defect_eV": peak / mb.DEN, "heat_removed_eV": heat / mb.DEN,
        "cpu_s": round(time.process_time() - start, 1), "final": series[-1]["counts"],
        "final_species": "".join("HONC"[s] for s in f.species),
        "final_positions_angstrom": [[v / b.Q for v in row] for row in f.x], "final_bonds": bonds,
    }
    (out / "series.json").write_text(json.dumps(series, separators=(",", ":")) + "\n")
    (out / "metadata.json").write_text(json.dumps(meta, separators=(",", ":")) + "\n")
    print("DONE", json.dumps({k: meta[k] for k in ("chamber", "ps", "cpu_s", "final", "peak_energy_defect_eV")}))


if __name__ == "__main__":
    main()
