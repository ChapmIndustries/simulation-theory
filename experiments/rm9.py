"""Paired RM-9. Run from the root with PYTHONPATH=src:. and the built extension."""
from __future__ import annotations

import json
import sys
from collections import deque
from concurrent.futures import ProcessPoolExecutor
from fractions import Fraction
from hashlib import sha256
from pathlib import Path
from time import process_time
from typing import Any

try:  # native kernel, built per run note; absent in CI, where only the import is checked
    import simtheory._rm9 as _rm9
except ImportError:  # pragma: no cover
    _rm9 = None
from simtheory import water_census as wc
from simtheory.bath_forecast import RM9 as forecast
from simtheory.contracts import heat_bath as h
from simtheory.contracts import reactive_bend as b
from simtheory.reactive_fast import forces
from simtheory.rm9_score import END, GROUP, WINDOW, score

LAW = h.RM9.law
BLOCK = h.RM9.block
PLAN_SHA = h.RM9.plan_sha
FORECAST_SHA = "9434690e4edb2641c3618ee57e334c8188d5bc9a9bd097cfc4a54626ad5538e2"
TABLE = tuple(b.table(i) for i in range(3))
PREFIX = {
    0: "ad688f9bd5cc48d33325cb6ae5c1e070d2937e868e2e636cb56d706e30b3382b",
    4096: "9c2bc3db75bc6c07cc6e7723a81df10989ab74fb34f808c22eefd7e6f0eefbe2",
    57344: "3da5d9a06317b6c4d8ef979bde35247619d447f43c90c3e00aa88e39f40a71a9",
}
LEDGER7 = "bc6355c23aa298424f1cc2d18f55c0aea93671efae7d3a70839fdb192ee11ec2"
Record = dict[str, Any]
Rows = tuple[b.Vector, ...]


def require(ok: bool, reason: str) -> None:
    if not ok:
        raise ArithmeticError(reason)


def checks() -> bool:
    h.RM9.seal()
    payload = forecast.dest.read_bytes()
    require(sha256(payload).hexdigest() == FORECAST_SHA, "forecast seal")
    return forecast.validate(json.loads(payload))


def temperature(v: int, n: int = 1) -> Fraction:
    return Fraction(v * h.KB_DEN, 6 * h.DEN * 384 * h.KB_NUM * n)


def frame(s: b.State, f: b.Evaluation) -> Record:
    return dict(t=s.tick, x=[[b.nearest(u * 1000, b.Q) % 24000 for u in row] for row in s.x],
                bonds=f.bonds, root=s.root().hex())


def plus(v: b.Vector, w: b.Vector) -> b.Vector:
    return v[0] + w[0], v[1] + w[1], v[2] + w[2]


def force(sp: tuple[int, ...], x: Rows, fast: int = 1) -> b.Evaluation:
    return b.Evaluation(*_rm9.run(TABLE, sp, x, fast))


def audit(old: int, before: int, after: int, metric: tuple[int, ...]) -> tuple[int, int]:
    work, displacement, norm, raw, post, heat, _ = metric
    change = 4 * h.BASE * (before - after) - work
    potential = 4 * h.BASE * after
    residual = 4 * (after - before) + displacement
    require(old - potential - raw == change and raw - post == heat, "work or collision posting")
    require(2 * abs(change) <= h.BASE * (2 * abs(residual) + norm), "step bound")
    return change, potential + post


def encode(doc: Record) -> bytes:
    return (json.dumps(doc, separators=(",", ":"), allow_nan=False) + "\n").encode("ascii")


def checkpoint(directory: Path, side: str, t: int) -> Path:
    return directory / f"{side}-{t:06d}.json"


def ledger(row: Record) -> h.Ledger:
    gas = b.State(24*b.Q, tuple(row["species"]), tuple(map(tuple, row["x"])),
                  tuple(map(tuple, row["p"])), row["tick"])
    return h.Ledger(gas, LAW, row["heat"], row["defect"], tuple(row["recoil"]), row["hits"])


def block(directory: Path, side: str, start: int, masks: list[tuple[int, ...]]) -> Record:
    cpu = process_time()
    h.RM9.seal()
    require(len(masks) == BLOCK and start % BLOCK == 0 and 0 <= start < END, "block domain")
    if not start:
        s = h.RM9.initial(side)
        f = forces(s.gas)
        base = h.energy(s.gas, f)
        c, waters, _ = wc.census(s.gas.species, f.bonds)
        expected = (0, 0, 128, 64, 0, 0, 0, 0, 0, 0) if side == "R" else (0, 0, 0, 0, 0, 128, 0, 0, 0, 0)
        require(c == expected and h.momentum(s) == b.ZERO and f == force(s.gas.species, s.gas.x), "opening")
        require(s.gas.energy(f) * h.DEN == base, "opening energy")
        if side == "R":
            require(s.gas.root().hex() == PREFIX[0], "ignition")
        kin = sum(h.FACTOR[e]*sum((2*u+v)**2 for u, v in zip(p, j, strict=True))
                  for e, p, j in zip(s.gas.species, s.gas.p, f.kick, strict=True))
        focus = list(min(waters)) if waters else []
        first = 0 if waters else -1
        detail = [frame(s.gas, f)] if waters else []
        r: Record = dict(side=side, tick=0, initial=base, final=base, species=s.gas.species, x=s.gas.x, p=s.gas.p,
                         counts=c, heat=0, defect=0, hits=0, recoil=b.ZERO, momentum=b.ZERO, gas_root=s.gas.root().hex(),
                         ledger_root=s.root().hex(), overview=frame(s.gas, f), first=first, focus=focus,
                         kinetic=kin, peak_defect=0, peak_jump=0, path=0, peak=c[5], peak_at=0, major=0,
                         min_hold=129, max_hold=-1, cpu=0, plan=PLAN_SHA)
        checkpoint(directory, side, 0).write_bytes(encode(r))
    else:
        r = json.loads(checkpoint(directory, side, start).read_bytes())
        s = ledger(r)
        require(s.gas.tick == start and r["side"] == side and r["plan"] == PLAN_SHA and
                s.root().hex() == r["ledger_root"], "checkpoint")
        f = force(s.gas.species, s.gas.x)
        c, waters, _ = wc.census(s.gas.species, f.bonds)
        first, focus = r["first"], r["focus"]
        detail = []
    sp, x, p = s.gas.species, s.gas.x, s.gas.p
    base, value = r["initial"], r["final"]
    require(value == h.energy(s.gas, f) and value+s.heat+s.defect == base and h.momentum(s) == b.ZERO, "restart")
    heat, defect, hits, recoil = s.heat, s.defect, s.hits, s.recoil
    peak_d, peak_j, path = r["peak_defect"], r["peak_jump"], r["path"]
    peak, peak_at, major = r["peak"], r["peak_at"], r["major"]
    lo, hi = r["min_hold"], r["max_hold"]
    ring: deque[tuple[int, Rows, Rows, b.Evaluation]] = deque(maxlen=129)
    # This history's first R event is pinned by RM-7 inside the first block.
    if first < 0:
        ring.append((start, x, p, f))
    sums = [0] * 12
    for t, ids in enumerate(masks, start + 1):
        if t == start + BLOCK:
            previous = h.Ledger(b.State(24*b.Q, sp, x, p, t-1), LAW, heat, defect, recoil, hits)
        x, p, g, metric, delta, momentum = _rm9.run(TABLE, sp, x, 1, p, f.kick, t-1, ids, h.RM9.draw)
        update, value = audit(value, f.potential, g[0], metric)
        heat += metric[5]
        defect += update
        recoil = plus(recoil, delta)
        hits += len(ids)
        require(value+heat+defect == base and plus(momentum, recoil) == b.ZERO, "joint identity")
        peak_d, peak_j = max(peak_d, abs(defect)), max(peak_j, abs(update))
        path += abs(update)
        if g[2] != f.bonds:
            c, waters, _ = wc.census(sp, g[2])
        f = b.Evaluation(*g)
        require(wc.balanced(c, 256, 128), "element census")
        if first < 0:
            ring.append((t, x, p, f))
            if waters:
                first, focus = t, list(min(waters))
                detail = [frame(b.State(24*b.Q, sp, u, v, j), e) for j, u, v, e in ring if (t-j) % 16 == 0]
                ring.clear()
        elif t <= first+128 and (t-first) % 16 == 0:
            detail.append(frame(b.State(24*b.Q, sp, x, p, t), f))
        if c[5] > peak:
            peak, peak_at = c[5], t
        if t > LAW.delay + LAW.ramp:
            lo, hi = min(lo, c[5]), max(hi, c[5])
        major += int(c[5] >= 65)
        for i, u in enumerate(c):
            sums[i] += u
        sums[10] += metric[6]
        sums[11] += int(c[5] >= 65)
    gas = b.State(24*b.Q, sp, x, p, t)
    s = h.Ledger(gas, LAW, heat, defect, recoil, hits)
    h.verify(previous, s)
    require(f == forces(gas) and gas.energy(f)*h.DEN == value and gas.momentum() == momentum, "boundary")
    root = gas.root().hex()
    if side == "R" and t in PREFIX:
        require(root == PREFIX[t] and (t != 57344 or s.root().hex() == LEDGER7), "RM-7 prefix")
    if detail:
        require(start == 0 and len(detail) == (17 if side == "R" else 9), "detail")
        (directory / f"{side}-detail.json").write_bytes(encode(dict(frames=detail)))
    r.update(tick=t, final=value, x=x, p=p, heat=heat, defect=defect, hits=hits, recoil=recoil,
             momentum=momentum, counts=c, gas_root=root, ledger_root=s.root().hex(), overview=frame(gas, f),
             first=first, focus=focus, peak_defect=peak_d, peak_jump=peak_j, path=path, peak=peak,
             peak_at=peak_at, major=major, min_hold=lo, max_hold=hi, sums=sums, kinetic=metric[6],
             cpu=r["cpu"]+process_time()-cpu)
    file = checkpoint(directory, side, t)
    tmp = file.with_suffix(".tmp")
    tmp.write_bytes(encode(r))
    tmp.replace(file)
    return {k: r[k] for k in ("side", "tick", "counts", "hits", "cpu", "defect", "kinetic", "ledger_root")}

def gates_for_block(t: int) -> tuple[list[tuple[int, ...]], float]:
    cpu = process_time()
    data = [h.RM9.mask(i) for i in range(t, t+BLOCK)]
    return data, process_time()-cpu


def run(directory: Path) -> None:
    q = checks()
    directory.mkdir(exist_ok=False)
    print("plan", PLAN_SHA, "forecast", FORECAST_SHA, "Q", q, flush=True)
    print("tick gate_CPU R_CPU P_CPU hits [per side: counts, instantaneous K, D(eV), ledger root]", flush=True)
    gate_cpu = 0.0
    with ProcessPoolExecutor(max_workers=3) as pool:
        pending = pool.submit(gates_for_block, 0)
        for start in range(0, END, BLOCK):
            masks, cost = pending.result()
            gate_cpu += cost
            jobs = [pool.submit(block, directory, s, start, masks) for s in "RP"]
            t = start + BLOCK
            if t < END:
                pending = pool.submit(gates_for_block, t)
            r, p = (job.result() for job in jobs)
            require(r["tick"] == p["tick"] == t and r["hits"] == p["hits"], "unmatched")
            print(t, round(gate_cpu, 3), round(r["cpu"], 3), round(p["cpu"], 3), r["hits"],
                  *[(a["counts"], round(float(temperature(a["kinetic"])), 3), round(a["defect"]/h.DEN, 9),
                     a["ledger_root"]) for a in (r, p)], flush=True)
            (directory/"paired").write_text(f"{t} {gate_cpu}\n")
            if gate_cpu + r["cpu"] + p["cpu"] >= 9400 or max(r["cpu"], p["cpu"]) >= 5100:
                print("resource boundary", t)
                break


def totals(rows: list[list[int]]) -> list[int]:
    return [sum(x) for x in zip(*rows, strict=True)]


def summarize(directory: Path, side: str, end: int) -> Record:
    digest = sha256()
    overview: list[Record] = []
    blocks: list[list[int]] = []
    receipts: list[Record] = []
    old = -1
    opening = h.RM9.initial(side)
    original = h.joint(opening)
    for t in range(0, end+1, BLOCK):
        r: Record = json.loads(checkpoint(directory, side, t).read_bytes())
        s = ledger(r)
        f = forces(s.gas)
        require(r["tick"] == t and r["side"] == side and r["plan"] == PLAN_SHA and
                s.root().hex() == r["ledger_root"] and s.gas.root().hex() == r["gas_root"], "checkpoint ID")
        require(t != 0 or s == opening, "fixture")
        require(s.gas.species == opening.gas.species and r["hits"] >= old and r["initial"] == original, "tokens")
        old = r["hits"]
        require(h.energy(s.gas, f) == r["final"] == r["initial"] - s.heat - s.defect and
                h.momentum(s) == b.ZERO and s.gas.energy(f)*h.DEN == r["final"], "accounts")
        require(frame(s.gas, f) == {**r["overview"], "bonds": tuple(map(tuple, r["overview"]["bonds"]))}
                and wc.census(s.gas.species, f.bonds)[0] == tuple(r["counts"]), "frame")
        receipts.append({k: r[k] for k in ("tick", "gas_root", "ledger_root", "final", "heat", "defect",
                                           "momentum", "recoil", "kinetic", "hits", "counts")})
        if t:
            receipts[-1]["sums"] = r["sums"]
        digest.update(s.root())
        overview.append(r["overview"])
        if t:
            require(wc.balanced(tuple(r["sums"][:10]), 256*BLOCK, 128*BLOCK), "block totals")
            blocks.append(r["sums"])
    detail = json.loads((directory / f"{side}-detail.json").read_bytes())["frames"]
    movie = dict(schema="rm-h2o/1", box=24000, unitsPerAngstrom=1000, species=r["species"],
                 overview=overview, focus=r["focus"], detail=detail)
    payload = encode(movie)
    wc.validate_movie(json.loads(payload))
    path = Path(f"runs/2026-12-29_rm9_{side}.json")
    path.write_bytes(payload)
    print("Explorer", path, "bytes", len(payload), "frames", len(overview), len(detail), sha256(payload).hexdigest())
    summary = {key: value for key, value in r.items() if key not in ("x", "p", "overview", "species", "sums")}
    summary.update(checkpoint_trace=digest.hexdigest(), movie_sha256=sha256(payload).hexdigest())
    if end >= LAW.delay + LAW.ramp + WINDOW:
        late = blocks[-WINDOW//BLOCK:]
        stride = GROUP//BLOCK
        summary["quarters"] = [totals(late[i:i+stride]) for i in range(0, len(late), stride)]
        window = totals(late)
        print(side, "window", end-WINDOW+1, end, window, "means", [u/WINDOW for u in window[:10]],
              "K", float(temperature(window[10], WINDOW)), "majority fraction", window[11]/WINDOW)
    print(side, "summary", json.dumps(summary, sort_keys=True))
    summary["checkpoints"] = receipts
    del summary["cpu"]
    return summary


def finish(directory: Path) -> None:
    q = checks()
    stamp, gate_cost = (directory/"paired").read_text().split()
    t = int(stamp)
    sides = [json.loads(checkpoint(directory, s, t).read_bytes())["cpu"] for s in "RP"]
    if t < END:
        require(sum(sides)+float(gate_cost) >= 9400 or max(sides) >= 5100, "incomplete computation")
    r, p = (summarize(directory, side, t) for side in "RP")
    if "quarters" not in r:
        print("INCOMPLETE, no full hold window")
        return
    decision = score(r, p, q)
    print("gap endpoint", abs(r["counts"][5]-p["counts"][5]),
          "late", abs(totals(r["quarters"])[5]-totals(p["quarters"])[5])/WINDOW)
    print("gates", decision)
    print("trajectory CPU s", float(gate_cost)+sum(sides))
    body = encode(dict(plan_sha256=PLAN_SHA, forecast_sha256=FORECAST_SHA, denominator=h.DEN,
                       block=BLOCK, labels=wc.LABELS, R=r, P=p, gates=decision))
    output = Path("runs/2026-12-29_rm9_receipts.json")
    output.write_bytes(body)
    print(output, len(body), sha256(body).hexdigest())


if __name__ == "__main__":
    if _rm9 is None:
        sys.exit("build src/simtheory/_rm9.cpp first (see runs/2026-12-29_rm9.md)")
    if len(sys.argv) == 3 and sys.argv[1] == "finish":
        finish(Path(sys.argv[2]))
    elif len(sys.argv) == 2:
        run(Path(sys.argv[1]))
    else:
        raise SystemExit("usage: python experiments/rm9.py [finish] <scratch directory>")
