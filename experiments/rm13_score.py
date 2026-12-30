"""Score the RM-13 local outputs. A fresh replay authenticates the postings.

Usage: PYTHONPATH=src:. python3 experiments/rm13_score.py DIRECTORY
DIRECTORY contains isolated.json, paths.json, molecules.json, barriers.json,
arm{8,9}.jsonl and history{8,9}.json. No observations are trusted by the law.
"""

from __future__ import annotations

import json
import sys
from hashlib import sha256
from pathlib import Path
from typing import Any

from simtheory import water_census as wc
from simtheory.contracts import reactive_bend as b
from simtheory.contracts.reactive_md import SYNCHRONIZED as law
from simtheory.ignited import LENGTH, STRIDE, Row, check, emit, source, temp

REG = "d62c144335736bdecf7c37121ed327c371b7271ad48bb695e56f41b0c1f27455"
REG11 = "669ed1c5046abda84efe6eb18914ff7df4830b106d721f875e98d68c5cea022a"
CENTER = "99156c432a7e5cc63a2cfe2ef7432490eeb4ab74748f82f4cc33f421f8568196"
CHECKPOINT = "43b87b3d5f19e7a257b282bace6cef1dd48180486a0b3ea84761911519e80765"
TA = (
    "4ce709e401f12ad2a95279c85ac2e2436f7899a8a8f9dea9413edeed550f1cec",
    "578e0f004171122d1812702afc53ff64bfcfe7b8adc871377324b798223084a6",
    "92861dd422a1672a8913a4e131cc17bd2d2eaeca83b18323fedc4dbea5dddcdb",
    "de1521d269c5e5d9dc1c7c3414999d6789bbda2328b46efc7d0471b71e54693e",
)
TARGETS = dict(water=244, dissociation=714, oxygen=590, branch=0, abstraction=157, transfer=0, capture=0)


def _graph(rows: list[list[int]], sp: tuple[int, ...]) -> list[set[int]]:
    g: list[set[int]] = [set() for _ in sp]
    for i, j in rows:
        check(type(i) is int and type(j) is int and 0 <= i < j < len(sp) and j not in g[i], "edge")
        g[i].add(j)
        g[j].add(i)
    return g


def _events(graphs: list[list[set[int]]], sp: tuple[int, ...]) -> Row:
    """Independent retrospective check. Scan forward separately for each observed pair."""
    birth: dict[b.Edge, int] = {}
    for t, g in enumerate(graphs):
        for i, adj in enumerate(g):
            if sp[i] == b.H and len(adj) == 1:
                j = next(iter(adj))
                if i < j and sp[j] == b.H and g[j] == {i}:
                    birth.setdefault((i, j), t)
    hits: list[list[int]] = []
    sensitivity: dict[int, int] = {1: 0, 2: 0, 4: 0}
    entry: list[list[int]] = []
    for (i, j), t in sorted(birth.items()):
        run = longest = 0
        for u in range(t + 1, len(graphs)):
            g = graphs[u]
            ok = i not in g[j] and any(sp[o] == b.O for o in g[i] | g[j])
            run = run + 1 if ok else 0
            if run == 2 and longest < 2:
                hits.append([i, j, STRIDE * u])
                if not t:
                    entry.append([i, j])
            longest = max(longest, run)
        for width in sensitivity:
            sensitivity[width] += int(longest >= width)
    return dict(exposed=len(birth), entry=list(birth.values()).count(0), consumed=len(hits),
                consumed_at=hits, entry_consumed=entry, sensitivity=sensitivity)


def _arm(folder: Path, v: int) -> Row:
    rows = [json.loads(line) for line in (folder / f"arm{v}.jsonl").read_text().splitlines()]
    a, z = rows[0], rows[-1]
    for rec in (a, z):
        check((rec["case"], rec["version"], rec["checkpoint"], rec["seed"]) ==
              ("ignited", v, CHECKPOINT, 291231), "arm identity")
        check(rec["rm13"] == REG and rec["reg"] == (REG11 if v == 8 else REG), "registration")
    check(a["centered"] == CENTER and z["complete"] is True, "incomplete or different preparation")
    check([r["block"] for r in rows[1:-1]] == list(range(256, LENGTH + 1, 256)), "progress")
    check(all(z[k] == rows[-2][k] for k in ("root", "trace", "samples", "peak_num")), "terminal")
    raw = (folder / f"history{v}.json").read_bytes()
    check(sha256(raw).hexdigest() == z["history_sha256"], "history hash")
    history = json.loads(raw)
    check([r[0] for r in history] == list(range(0, LENGTH + 1, STRIDE)), "history stride")
    sp = source().species
    graphs: list[list[set[int]]] = []
    counts: list[wc.Counts] = []
    kinetic = 0
    h = sha256()
    for tick, bonds, kin in history:
        graphs.append(_graph(bonds, sp))
        c, _ = wc._paths(sp, tuple((i, j) for i, j in bonds))
        check(wc.balanced(c, 256, 128) and type(kin) is int, "bad sample")
        if not tick:
            check(list(c) == a["counts"] and kin == 0, "entry")
            continue
        counts.append(c)
        kinetic += kin
        h.update(bytes(c))
        h.update(law._integer(kin))
        if tick % 256 == 0:
            r = rows[tick // 256]
            check(h.hexdigest() == r["samples"] and list(c) == r["counts"], "prefix samples")
    q = [list(map(sum, zip(*counts[i:i+32], strict=True))) for i in range(0, 128, 32)]
    check(z["quarter_sums"] == q and z["kin_sum"] == kinetic and z["endpoint"] == list(counts[-1]), "summary")
    events = _events(graphs, sp)
    check(all(events[k] == z["pairs"][k] for k in events if k != "sensitivity"), "ID audit")
    late = [sum(column) for column in zip(*counts[-64:], strict=True)]
    expected = (432, 1008, 1) if v == 8 else (512, 960, 2)
    err = [(late[5] - expected[0])/64, (late[6] - expected[1])/64, events["consumed"] - expected[2]]
    peak = z["peak_num"]
    residual = z["last_num"] + z["heat_num"] - a["a0"]
    check(all(type(x) is int for x in (peak, residual, a["a0"], z["last_num"], z["heat_num"])), "accounts")
    ok = abs(residual) <= peak and 10 * peak <= law.DEN and 1350 <= temp(kinetic, 128) <= 1650
    hashes = rows[1]["trace"], z["root"], z["trace"], z["samples"]
    return dict(late=late, water=late[5]/64, hoo=late[6]/64, events=events, point_errors=err,
                mean_K=float(temp(kinetic, 128)), peak_eV=peak/law.DEN, residual_eV=residual/law.DEN,
                heat_eV=z["heat_num"]/law.DEN, B=ok, hashes=hashes, recoil=z["recoil"])


def score(folder: Path) -> dict[str, Any]:
    check(sha256(Path("runs/2026-12-29_rm13_REGISTRATION.md").read_bytes()).hexdigest() == REG, "plan")
    a, b9 = _arm(folder, 8), _arm(folder, 9)
    replay = a["hashes"] == TA and a["late"][5:7] == [432, 1008]
    for file, digest in (
        ("isolated", "fa24d13ae0dd840d7f763bbc055b8a12c84f623e1cf76401e1aa0b9151456f3f"),
        ("paths", "8e5c59ff2cdef447cbaf43dcaf4b8fafb60fb94b32bfc1094201c5e9b89775dc"),
    ):
        replay &= sha256((folder / f"{file}.json").read_bytes()).hexdigest() == digest
    mol = json.loads((folder / "molecules.json").read_bytes())
    old = json.loads((folder / "isolated.json").read_bytes())
    paths = json.loads((folder / "barriers.json").read_bytes())["9"]["fine"]
    check(mol["atoms"].keys() == old["atoms"].keys() and mol["cuts"].keys() == old["cuts"]["8"].keys(), "keys")
    check(paths.keys() == TARGETS.keys(), "channels")
    path_gate = all(type(paths[key]["barrier_u"]) is int and
                    0 <= paths[key]["barrier_u"] and abs(1000*paths[key]["barrier_u"] - meV*b.U) <= 50*b.U
                    for key, meV in TARGETS.items())
    changes = dict(water=b9["late"][5] > a["late"][5], hoo=b9["late"][6] < a["late"][6],
                   pairs=b9["events"]["consumed"] > a["events"]["consumed"])
    gates = dict(R=replay, M=all(x["pass"] is True for x in mol["atoms"].values()),
                 C=all(x["converged"] is True and 0 <= x["drawdown_u"]*10**8 <= b.U for x in mol["cuts"].values()),
                 P=path_gate, B=a["B"] and b9["B"], D=all(changes.values()))
    return dict(control=a, candidate=b9, changes=changes, gates=gates, overall=all(gates.values()))


if __name__ == "__main__":
    emit(**score(Path(sys.argv[1])))
