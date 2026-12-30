"""RM-16. Conditional inward 1500 K draws, audited isolated four-atom branches.

Run with INPUT.tsv OUTPUT.tsv START STOP, using [START,STOP) in [0,64].
All positions x and synchronized momenta u are native integers ordered H,H,O,H.
Reported distances, energies and cosines are off-ledger displays only.
"""

from __future__ import annotations

import argparse
import csv
from collections.abc import Iterator
from dataclasses import dataclass, replace
from hashlib import sha256
from math import sqrt
from pathlib import Path
from random import Random

from simtheory import ignited
from simtheory.bond_events import Graph, edges_text
from simtheory.contracts import reactive_bend as b
from simtheory.contracts import reactive_subcycle as sub
from simtheory.contracts.reactive_md import ATCT, TRANSFER, blocks
from simtheory.ignited import check

REG = "485906e21a1c0f0fb224b06e4d83ae044535374986bd1c64ac7fad6c91be9d75"
PLAN = Path("runs/2026-12-29_rm16_REGISTRATION.md")
BOX = 24 * b.Q
SP = (b.H, b.H, b.O, b.H)
MH, MO = b.MASS
A, B = 2 * MH, MH + MO
AB = A * B
INITIAL: Graph = ((0, 1), (2, 3))
PRODUCTS = (((0, 2), (2, 3)), ((1, 2), (2, 3)))
HORIZONS = (512, 2048, 8192)
Output = dict[str, str | int | float]


def _delta(x: int, y: int, box: int = BOX) -> int:
    return (x - y + box // 2) % box - box // 2


def incidence(x: sub.Vecs, u: sub.Vecs) -> tuple[int, int, int]:
    """r²,v²,r·v. Both r=COM_A−COM_B and v=U_A/A−U_B/B are scaled by AB."""
    r2 = v2 = rv = 0
    for k in range(3):
        dr = AB * (x[0][k] - x[2][k])
        dr += B * MH * _delta(x[1][k], x[0][k]) - A * MH * _delta(x[3][k], x[2][k])
        r = _delta(dr, 0, AB * BOX)
        v = B * (u[0][k] + u[1][k]) - A * (u[2][k] + u[3][k])
        r2 += r * r
        v2 += v * v
        rv += r * v
    return r2, v2, rv


def incident_bin(r2: int, v2: int, rv: int) -> int:
    """Exact quartile of (b/r)². Reject outgoing, tangent and degenerate cases."""
    if rv >= 0 or not r2 or not v2:
        return -1
    return min(3, 4 * (r2 * v2 - rv * rv) // (r2 * v2))


def geometry(x: sub.Vecs, u: sub.Vecs) -> Output:
    r2, v2, rv = incidence(x, u)
    den = AB * (A + B) * 1024 * b.U
    return dict(
        r_A=sqrt(r2) / (AB * b.Q),
        b_A=sqrt((r2 * v2 - rv * rv) / v2) / (AB * b.Q),
        Kparallel_eV=rv * rv / (den * r2),
        Krel_eV=v2 / den,
    )


def draw(x: sub.Vecs, seed: int, stratum: int) -> tuple[b.State, int]:
    check(0 <= stratum <= 3, "incidence bin")
    gas = b.State(BOX, SP, x, (b.ZERO,) * 4)
    for elapsed in range(10000):
        centered = ignited.redraw(gas, gas.p, seed, elapsed)
        if incident_bin(*incidence(x, centered.p)) == stratum:
            return centered, elapsed
    raise ValueError("inward redraws exhausted")


@dataclass
class Outcome:
    """Keep the terminal same-product run separate from any earlier spell."""

    first_cross: int | None = None
    restore: int | None = None
    first_product: int | None = None
    longest: int = 0
    terminal: int = 0
    ended_product: bool = False
    final: Graph = INITIAL
    min2: int = BOX**2
    closest: int = -1
    closest_h: int = -1
    closest_x: sub.Vecs = ()
    support: int | None = None
    crest: int | None = None

    def update(self, tick: int, bonds: Graph, x: sub.Vecs) -> None:
        if self.first_cross is None and ((0, 2) in bonds or (1, 2) in bonds):
            self.first_cross = tick
        if self.first_cross is not None and self.restore is None and bonds == INITIAL:
            self.restore = tick
        if self.terminal and bonds != self.final:
            self.ended_product = True
        if bonds in PRODUCTS:
            if self.first_product is None:
                self.first_product = tick
            self.terminal = self.terminal + 1 if self.final == bonds else 1
            self.longest = max(self.longest, self.terminal)
        else:
            self.terminal = 0
        self.final = bonds
        for h in (0, 1):
            a, c, d = x[h]
            i, j, k = x[2]
            sq = _delta(a, i) ** 2 + _delta(c, j) ** 2 + _delta(d, k) ** 2
            if sq < self.min2:
                self.min2, self.closest, self.closest_h, self.closest_x = sq, tick, h, x
                if self.support is None and 10000 * sq <= (168 * b.Q) ** 2:
                    self.support = tick
                if self.crest is None and 10**10 * sq <= (142061 * b.Q) ** 2:
                    self.crest = tick

    def label(self) -> str:
        if self.terminal >= 128:
            return "reactive"
        return "recrossing" if self.restore is not None else "non-reactive"

    def report(self) -> Output:
        x, h = self.closest_x, self.closest_h
        oh = tuple(_delta(x[2][k], x[h][k]) for k in range(3))
        hh = tuple(_delta(x[1 - h][k], x[h][k]) for k in range(3))
        norm = sqrt(self.min2 * b.dot(hh, hh))

        def time(t: int | None) -> int | str:
            return "." if t is None else t

        return dict(
            minOH_A=sqrt(self.min2) / b.Q, t_minOH=self.closest, incoming=self.closest_h,
            hhAtMin_A=sqrt(b.dot(hh, hh)) / b.Q, cosOHH=b.dot(oh, hh) / norm if norm else ".",
            first168=time(self.support), first142061=time(self.crest), firstCross=time(self.first_cross),
            firstRestore=time(self.restore), firstProduct=time(self.first_product),
            longestProduct=self.longest, terminalProduct=self.terminal, finalEdges=edges_text(self.final),
            endedProduct=int(self.ended_product), unresolved=int(self.final != INITIAL and self.terminal < 128),
        )


def lift(
    frame: b.State, counts: blocks.Ints, views: list[tuple[b.State, Graph]],
) -> Iterator[tuple[sub.Vecs, Graph]]:
    """Restore positions and permanent local IDs for any coasting spectators."""
    active = tuple(i for i, n in enumerate(counts) if n == 8)
    free = {i: blocks._free(frame.p[i], SP[i]) for i, n in enumerate(counts) if n == 1}
    check(len(views) == 9, "missing observation")
    for k, (part, graph) in enumerate(views):
        check(part.tick == frame.tick + k, "observer clock")
        if not free:
            yield part.x, graph
        else:
            x = blocks._positions(frame, active, part.x, free, k)
            yield x, tuple((active[i], active[j]) for i, j in graph)


def branch(centered: b.State, version: int, horizon: int = HORIZONS[-1]) -> Output:
    """One audited law. Only consume sampled graphs after each admitted block."""
    check(version in (8, 9) and horizon > 0 and horizon % 8 == 0, "law or clock")
    model = ATCT if version == 8 else TRANSFER
    views: list[tuple[b.State, Graph]] = []

    class Observer(blocks._CoordinatedLaw[blocks.ScheduledReceipt]):
        Receipt = model.Receipt

        @staticmethod
        def forces(frame: b.State) -> b.Evaluation:
            value = model.forces(frame)
            views.append((frame, value.bonds))
            return value

    observer = Observer()
    f = model.forces(centered)
    check(f.bonds == INITIAL and centered.species == SP and centered.box == BOX, "isolated template")
    begin = replace(centered, p=b.plus(centered.p, f.kick, -1))
    check(b.plus(begin.p, f.kick) == centered.p, "stagger")
    state = model.genesis(sub.Subcycle(8, begin), ignited.BAND)
    start = state.root()
    first = last = state.reference
    p0 = centered.momentum()
    prev = (begin.x, f.bonds)
    score = Outcome()
    score.update(0, f.bonds, begin.x)
    trace, peak = sha256(), 0
    out: Output = dict(law=version, startRoot=start)
    for end in range(8, horizon + 1, 8):
        views.clear()
        receipt = observer.audit_block(state)
        if end == 8:
            check(receipt == model.audit_block(state), "uninstrumented replay")
        check(receipt.parent == state.root() and receipt.energies[0] == last, "block discontinuity")
        trace.update(bytes.fromhex(receipt.root()))
        peak = max(peak, max(abs(v - first) for v in receipt.energies))
        last = receipt.energies[-1]
        phases = lift(state.cycle.frame, receipt.counts, views)
        check(next(phases) == prev, "phase discontinuity")
        for tick, prev in enumerate(phases, end - 7):
            score.update(tick, prev[1], prev[0])
        state = receipt.state
        now = state.cycle.frame
        check(now.x == prev[0] and now.tick == end and now.species == SP and now.box == BOX, "endpoint")
        check(now.momentum() == p0 and state.reference == first and 10 * peak <= blocks.DEN, "ledger")
        if end in HORIZONS or end == horizon:
            out[f"outcome{end}"] = score.label()
            out[f"minOH{end}_A"] = sqrt(score.min2) / b.Q
    out.update(score.report())
    out.update(peak_eV=peak / blocks.DEN, finalRoot=state.root(), trace=trace.hexdigest())
    return out


def trial(rows: list[dict[str, str]], i: int) -> Iterator[Output]:
    seed = 291601 + i
    template = Random(seed).randrange(len(rows))
    src = rows[template]
    check(int(src["template"]) == template, "template index")
    raw = list(map(int, src["x"].split(",")))
    check(len(raw) == 12, "template shape")
    x = tuple((raw[j], raw[j + 1], raw[j + 2]) for j in range(0, 12, 3))
    stratum = int(src["bin"])
    centered, elapsed = draw(x, seed, stratum)
    common: Output = dict(
        trial=i, seed=seed, template=template, sourceLaw=src["law"], sourceT=src["t"], ids=src["ids"],
        bin=stratum, draw=elapsed, centeredRoot=centered.root().hex(),
    )
    common.update(geometry(x, centered.p))
    for version in (8, 9):
        yield common | branch(centered, version)


def main() -> None:
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("templates", type=Path)
    p.add_argument("output", type=Path)
    p.add_argument("start", type=int)
    p.add_argument("stop", type=int)
    args = p.parse_args()
    check(sha256(PLAN.read_bytes()).hexdigest() == REG, "RM-16 registration")
    check(0 <= args.start < args.stop <= 64, "trial range")
    with args.templates.open(newline="") as source:
        rows = list(csv.DictReader(source, delimiter="\t"))
    check(bool(rows), "empty template distribution")
    with args.output.open("x", newline="") as target:
        writer = None
        for i in range(args.start, args.stop):
            for row in trial(rows, i):
                if writer is None:
                    writer = csv.DictWriter(target, fieldnames=list(row), delimiter="\t", lineterminator="\n")
                    writer.writeheader()
                writer.writerow(row)
                target.flush()
    print(f"RM-16 [{args.start},{args.stop}) SHA-256 {sha256(args.output.read_bytes()).hexdigest()}")


if __name__ == "__main__":
    main()
