"""Sealed RM-12 paired anneals and instrumented historical RM-9 replay."""
from __future__ import annotations

import json
import resource
import sys
from contextlib import ExitStack
from dataclasses import replace
from hashlib import blake2b, sha256
from itertools import chain
from pathlib import Path
from struct import Struct, pack
from time import process_time
from typing import Any

try:  # native kernel, built per run note; absent in CI, where only the import is checked
    import simtheory._rm9 as native
except ImportError:  # pragma: no cover
    native = None
from simtheory.rm9_kernel import TABLE, audit, encode, force, plus, require, temperature
from simtheory import water_census as wc
from simtheory.contracts import heat_bath as h
from simtheory.contracts import reactive_bend as b
from simtheory.reactive_fast import forces

PLAN = Path("runs/2026-12-29_rm12_REGISTRATION.md")
SEAL = "0177e1bac4661c1e9434757e490bb5e0e620c510eec5a00d6044e9b182da382e"
KEYS = (291207, 291208, 291209)
LADDER = (3000, 2500, 2000, 1500)
B = h.RM9.block
SPAN = 8 * B
END = B + 4 * SPAN
HOLD = 7 * B
FRAME = Struct("<1152q")
Row = dict[str, Any]


def law_at(key: int, t: int) -> h.ScheduledLaw:
    if key not in KEYS or not 0 <= t < END:
        raise ValueError("outside ladder")
    target = LADDER[max(0, t - B) // SPAN]
    return h.ScheduledLaw(seed=key, hot=target, cold=target, ramp=1)


def selected(key: int, t: int) -> tuple[int, ...]:
    if t < B:
        return ()
    prefix = pack("<QQ", key, t)
    return tuple(i for i, suffix in enumerate(h._RM9_IDS)
                 if blake2b(prefix + suffix, person=b"RA02-hit", digest_size=8).digest()[0] == 0)


def history(side: str) -> Row:
    data = Path("runs/2026-12-29_rm9_receipts.json").read_bytes()
    require(sha256(data).hexdigest() == "0a4fa5bc5b60e15b5c886f977e3117fa193b5ce8e1a8526686669cb264114138", "receipts")
    return json.loads(data)[side]


def simulate(root: Path, side: str, key: int | None) -> None:
    if key is not None:
        resource.setrlimit(resource.RLIMIT_CPU, (1750, 1750))
    require(sha256(PLAN.read_bytes()).hexdigest() == SEAL, "RM-12 seal")
    expected = history(side)
    replay = key is None
    end = expected["tick"] if replay else END
    seed = h.RM9.law.seed if key is None else key
    folder = root / f"{'old' if replay else seed}-{side}"
    folder.mkdir(parents=True, exist_ok=False)
    s = h.RM9.initial(side)
    if key is not None:
        s = replace(s, law=law_at(key, 0))
    sp, x, p = s.gas.species, s.gas.x, s.gas.p
    f = force(sp, x)
    value = base = h.energy(s.gas, f)
    c = wc.census(sp, f.bonds)[0]
    require(f == forces(s.gas) and s.gas.energy(f) * h.DEN == value and h.momentum(s) == b.ZERO, "initial")
    require(s.gas.root().hex() == expected["checkpoints"][0]["gas_root"], "opening root")
    heat = defect = peak = hits = 0
    recoil = b.ZERO
    print(folder.name, SEAL, "opening", base, s.gas.root().hex(), s.root().hex(), flush=True)
    with ExitStack() as stack:
        out = stack.enter_context((folder / "blocks").open("xb"))
        events = stack.enter_context((folder / "graphs").open("xb"))
        pos = stack.enter_context((folder / "hold.xyz64").open("xb")) if replay and side == "R" else None
        events.write(encode(dict(t=0, made=f.bonds, lost=[])))
        for start in range(0, end, B):
            law = h.RM9.law if key is None else law_at(key, start)
            incoming = s.root().hex()
            s = replace(s, law=law)
            entry = s.root().hex()
            require(law.period == 256 and law.delay == B, "gate assumptions")

            def draw(tick: int, i: int, el: int, j: b.Vector, schedule: h.ScheduledLaw = law) -> b.Vector:
                v = h._draw(schedule, tick, i, el, j)
                if v is None:
                    raise ArithmeticError("spurious hit")
                return v

            sums = [0] * 12
            previous = s
            for t in range(start, start+B):
                if t == start + B - 1:
                    previous = h.Ledger(b.State(24*b.Q, sp, x, p, t), law, heat, defect, recoil, hits)
                ids = selected(seed, t)
                x, p, g, metric, delta, momentum = native.run(TABLE, sp, x, 1, p, f.kick, t, ids, draw)
                update, value = audit(value, f.potential, g[0], metric)
                heat += metric[5]
                defect += update
                peak = max(peak, abs(defect))
                recoil = plus(recoil, delta)
                hits += len(ids)
                require(value + heat + defect == base and plus(momentum, recoil) == b.ZERO, "joint")
                if g[2] != f.bonds:
                    old, new = set(f.bonds), set(g[2])
                    events.write(encode(dict(t=t+1, made=sorted(new-old), lost=sorted(old-new))))
                    c = wc.census(sp, g[2])[0]
                f = b.Evaluation(*g)
                require(wc.balanced(c, 256, 128), "elements")
                if pos is not None and t+1 >= HOLD:
                    pos.write(FRAME.pack(*chain.from_iterable(x)))
                for i, u in enumerate(c):
                    sums[i] += u
                sums[10] += metric[6]
                sums[11] += int(c[5] >= 65)
            gas = b.State(24*b.Q, sp, x, p, start+B)
            s = h.Ledger(gas, law, heat, defect, recoil, hits)
            h.verify(previous, s)
            require(f == forces(gas) and gas.energy(f)*h.DEN == value and gas.momentum() == momentum, "reference")
            row = dict(tick=gas.tick, target=law.target(start), incoming=incoming, entry=entry,
                       gas_root=gas.root().hex(), ledger_root=s.root().hex(), final=value, initial=base,
                       heat=heat, defect=defect, peak=peak, recoil=recoil, hits=hits, counts=c, sums=sums,
                       kinetic=metric[6], momentum=momentum, plan=SEAL, side=side, seed=seed)
            if replay or start == 0:
                ref = expected["checkpoints"][gas.tick // B]
                require(row["gas_root"] == ref["gas_root"], "ignition/replay")
                if replay:
                    require(all(json.loads(encode(row))[k] == v for k, v in ref.items()), "reference block")
            events.flush()
            if pos is not None:
                pos.flush()
            out.write(encode(row))
            out.flush()
            if start == 0 or gas.tick == end or (gas.tick-B) % SPAN == 0:
                print(gas.tick, c, float(temperature(sums[10], B)), hits, round(process_time(), 3), flush=True)
    print("finished", s.root().hex(), peak, flush=True)


if __name__ == "__main__":
    if native is None:
        sys.exit("build src/simtheory/_rm9.cpp first (see runs/2026-12-29_rm12.md)")
    directory, arm, label = sys.argv[1:]
    simulate(Path(directory), arm, None if label == "old" else int(label))
