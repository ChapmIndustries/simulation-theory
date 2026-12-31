"""Compare the two AC terms on all fine phases of recorded production paths.

The force difference cancels the common TRANSFER model exactly. The support
certificate uses only integer arithmetic, with extra slack for every probe.
"""

import argparse
import csv
import json
import multiprocessing as mp
from hashlib import sha256
from importlib import import_module
from itertools import permutations
from pathlib import Path
from typing import Any

import numpy as np

from simtheory import ac_paths as rec
from simtheory import rm15_core as rm
from impl import ho2oh_ref, spin_ref
from simtheory.contracts import reactive_bend as b
from simtheory.contracts import reactive_md as md
from simtheory.contracts.reactive_md import ho2oh, spin

Vecs = tuple[b.Vector, ...]
Pair = tuple[int, Vecs]
G = 1 << 16
FIELDS = (
    "law index label contact ticks outcome explicit zero_proof active energy kick "
    "diff_frames start_sha256 trace_sha256 end_sha256 reference_sha256 production_sha256"
).split()


def vecs(a: np.ndarray) -> Vecs:
    return tuple((x, y, z) for x, y, z in a.tolist())


def dot(u: np.ndarray, v: np.ndarray) -> np.ndarray:
    return (u * v).sum(axis=1)


def possible(x: np.ndarray, law: int, label: int, contact: int) -> np.ndarray:
    # All coordinates are certified inside the central half of the box.
    # Downshift displacement to Q16. The norm error is < sqrt(3) Q16
    # ticks plus one Q32 probe. Use three ticks on both sides.
    n = len(x)
    cache: dict[tuple[int, int], np.ndarray] = {}

    def band(i: int, j: int, lo: int, hi: int) -> np.ndarray:
        key = (min(i, j), max(i, j))
        if key not in cache:
            u = (x[:, key[0]] - x[:, key[1]]) >> 16
            cache[key] = dot(u, u)
        s = cache[key]
        return (s >= max(0, lo * G // 100 - 3) ** 2) & (s <= ((hi * G + 99) // 100 + 3) ** 2)

    if law == 14:
        h = int(label == 1)
        result = band(2, 3, 0, 200) & (band(h, 2, 0, 168) | band(h, 3, 0, 168))
        if h:
            result &= band(0, 1, 0, 140)
        result[:contact] = False
        return result

    mask = np.zeros(n, dtype=bool)
    for t in (1, 2):
        for d, a, o in permutations((0, 3, 4)):
            keep = band(t, d, 65, 165) & band(t, a, 75, 245) & band(d, o, 96, 185) & band(a, 3 - t, 60, 145)
            idx = np.flatnonzero(keep)
            if not len(idx):
                continue
            # Fresh Q10 differences on four short arms. At r >= 0.60
            # each normalized direction can change by < 0.006, including
            # the probe. Cosine slack >= 0.019 covers both and Q59 rounding.
            u, v, p, s = ((x[idx, j] - x[idx, i]) >> 22 for i, j in ((t, d), (t, a), (d, o), (a, 3 - t)))
            uv = dot(u, v)
            ok = (uv < 0) & (10000 * uv**2 >= 43**2 * dot(u, u) * dot(v, v))
            for first, second in ((u, p), (v, s)):
                z = dot(first, second)
                ok &= 10000 * z**2 <= np.where(z < 0, 32**2, 82**2) * dot(first, first) * dot(second, second)
            mask[idx[ok]] = True
    return mask


def first_contact(x: np.ndarray, cut: int) -> int:
    # Conservative Q16 filter, exact Q32 predicate in arbitrary precision.
    first = len(x)
    for i in range(cut):
        for j in range(cut, x.shape[1]):
            d = x[:first, i] - x[:first, j]
            u = d >> 16
            for tick in np.flatnonzero(dot(u, u) <= (2 * G + 3) ** 2):
                if sum(k * k for k in d[tick].tolist()) <= (2 * b.Q) ** 2:
                    first = int(tick)
                    break
    return first if first < len(x) else -1


def audit(st: b.State, trace: np.ndarray, frames: list[list[Any]]) -> tuple[np.ndarray, np.ndarray, int]:
    """Audit every momentum update and every coordinate separately."""
    stop = frames[-1][0]
    x = np.empty((stop + 1, len(st.x), 3), dtype=np.int64)
    p = np.empty_like(x)
    x[:-1], p[:-1], kicks = trace[:, 0], trace[:, 1], trace[:, 2]
    x[-1], p[-1] = frames[-1][-2:]
    if not np.array_equal(x[0], st.x) or not np.array_equal(p[0], st.p):
        raise ArithmeticError("start")
    if x.min() <= st.box // 4 or x.max() >= 3 * st.box // 4 or st.box != 4096 * b.Q:
        raise ArithmeticError("central half")
    for a in (p, kicks):
        if a.min() < -(1 << 56) or a.max() > (1 << 56):
            raise ArithmeticError("int64 safety bound")
    if np.any(kicks.sum(axis=1)) or np.any(p[1:] - p[:-1] != 2 * kicks):
        raise ArithmeticError("momentum")
    den = np.array([128 * b.MASS[e] for e in st.species], dtype=np.int64)[:, None]
    q, r = np.divmod(p[1:], den)
    q += (2 * r > den) | ((2 * r == den) & ((q & 1) == 1))
    if np.any(x[1:] - x[:-1] != q):
        raise ArithmeticError("drift")
    contact = first_contact(x, 2 if len(st.x) == 5 else 1)
    for row in frames:
        if row[2] != contact or not np.array_equal(x[row[0]], row[-2]) or not np.array_equal(p[row[0]], row[-1]):
            raise ArithmeticError("observer")
    if contact < 0:
        raise ArithmeticError("noncontact selection")
    return x, p, contact


def residual(st: b.State, law: int, label: int) -> Pair:
    # Use the actual production tuple evaluator and spin energy. Difference
    # the latter on each edge in the production graph, including the halo.
    j = [[0, 0, 0] for _ in st.x]
    if law == 12:
        e = ho2oh._extra(st.species, ho2oh.graph(st), j, False)
    elif label:
        graph = b.neighbours(st.box, st.x)
        e = spin._patch(graph, label)
        for edge, d in graph.items():
            a, c = edge
            for axis in range(3):
                graph[edge] = spin._change(d, axis, -1)
                left = spin._patch(graph, label)
                graph[edge] = spin._change(d, axis, 1)
                delta = left - spin._patch(graph, label)
                j[a][axis] += delta
                j[c][axis] -= delta
            graph[edge] = d
    else:
        e = 0
    return e, tuple((u, v, w) for u, v, w in j)


def replay(job: tuple[Path, int, int]) -> list[Any]:
    out, law, index = job
    path = out / f"{law}-{index}"
    info = json.loads(path.with_suffix(".json").read_text())
    st, code = rec.start(law, index, spin_ref.draw)
    frames = info["frames"]
    stop = frames[-1][0]
    data = path.with_suffix(".bin").read_bytes()
    if (info["law"], info["index"], info["spin"], info["trace"], info["digest"]) != (
        law,
        index,
        code,
        sha256(data).hexdigest(),
        rm.initial_state(st)[0],
    ):
        raise ArithmeticError("identity")
    trace = np.frombuffer(data, dtype=np.int64).reshape(stop, 3, len(st.x), 3)
    x, p, contact = audit(st, trace, frames)
    todo = possible(x, law, code, contact)
    controls = {0, contact - 1, contact, stop, *(r[0] for r in frames)}
    cand = np.flatnonzero(todo)
    if len(cand):
        controls.update((int(cand[0]), int(cand[-1])))
    controls.discard(-1)
    todo[list(controls)] = True
    native = import_module("experiments._qct")
    failures = active = ne = nk = 0
    lhs, rhs = sha256(), sha256()
    for k in np.flatnonzero(todo).tolist():
        f = b.State(st.box, st.species, vecs(x[k]), vecs(p[k]), k)
        tag = code if k >= contact else 0
        if law == 12:
            expected = ho2oh_ref.correction(f.x, f.species, f.box)
        else:
            expected = spin_ref.correction(f.x, f.box, tag)
        actual = residual(f, law, tag)
        energy, kicks = expected
        changed = any(any(v) for v in kicks)
        active += changed or energy != 0
        ne += energy != 0
        nk += changed
        errors: list[tuple[Any, ...]] = []
        if expected != actual:
            errors.append(("residual", expected, actual))
        for h, pair in ((lhs, expected), (rhs, actual)):
            h.update((str((k, tag, pair)) + "\n").encode("ascii"))
        base_j = native.run(9, 4 if law == 12 else 3, f.x, f.p, -1, rm.WAIT, rm.LIMIT, rm.tables())
        total = b.plus(base_j, kicks)
        if k < stop and total != vecs(trace[k, 2]):
            errors.append(("native", total, vecs(trace[k, 2])))
        if k in controls:
            base = md.TRANSFER.forces(f)
            full = ho2oh.forces(f) if law == 12 else spin.forces(f, tag)
            if (base.potential + energy, b.plus(base.kick, kicks)) != (full.potential, full.kick) or full.kick != total:
                errors.append(("public", base, expected, full, total))
            if law == 14 and (
                spin_ref.contact(f.x, f.box) != spin.touching(f)
                or (k in (contact - 1, contact) and spin.touching(f) != (k == contact))
            ):
                errors.append(("contact", k, contact))
        if errors:
            failures += 1
            print("DIFF", law, index, k, errors, flush=True)
    end = b.State(st.box, st.species, vecs(x[-1]), vecs(p[-1]), stop)
    count = int(todo.sum())
    return [
        law,
        index,
        code,
        contact,
        stop,
        frames[-1][1],
        count,
        len(x) - count,
        active,
        ne,
        nk,
        failures,
        info["digest"],
        info["trace"],
        rm.initial_state(end)[0],
        lhs.hexdigest(),
        rhs.hexdigest(),
    ]


def run_jobs(out: Path, tasks: list[tuple[int, int]], workers: int) -> list[list[Any]]:
    rows: list[list[Any]] = []
    with mp.Pool(workers) as pool:
        for row in pool.imap_unordered(replay, [(out, law, i) for law, i in tasks]):
            rows.append(row)
            print(*row[:12], flush=True)
    return rows


def report(out: Path, table: Path, rows: list[list[Any]]) -> None:
    tasks = json.loads((out / "selected.json").read_text())
    if len(tasks) != 96 or len(set(map(tuple, tasks))) != 96 or sorted(tasks) != sorted(r[:2] for r in rows):
        raise ValueError("need 96 distinct trajectories from the manifest")
    if sorted(i for law, i in tasks if law == 12) != sorted(rec.selected20()):
        raise ValueError("RM-20 selection")
    for label in (1, 3):
        contacts = sorted(
            int(p.stem.split("-")[1]) for p in out.glob("14-*.json") if json.loads(p.read_text())["spin"] == label
        )
        if sorted(r[1] for r in rows if r[2] == label) != contacts[:16]:
            raise ValueError("RM-21 contact selection")
    with table.open("w") as f:
        writer = csv.writer(f, delimiter="\t", lineterminator="\n")
        writer.writerow(FIELDS)
        writer.writerows(sorted(rows))
    for label, expected in ((0, 64), (1, 16), (3, 16)):
        group = [r for r in rows if r[2] == label]
        if len(group) != expected:
            raise ValueError("wrong sample")
        print(
            "label",
            label,
            "n",
            len(group),
            {FIELDS[k]: sum(r[k] for r in group) for k in (4, 6, 7, 8, 9, 10, 11)},
            "paths_with_effect",
            sum(r[8] > 0 for r in group),
        )
    print("table sha256", sha256(table.read_bytes()).hexdigest())
    raise SystemExit(int(any(r[11] or r[-1] != r[-2] for r in rows)))


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("out", type=Path)
    ap.add_argument("table", type=Path)
    ap.add_argument("--workers", type=int, default=6)
    args = ap.parse_args()
    tasks = json.loads((args.out / "selected.json").read_text())
    report(args.out, args.table, run_jobs(args.out, tasks, args.workers))


if __name__ == "__main__":
    main()
