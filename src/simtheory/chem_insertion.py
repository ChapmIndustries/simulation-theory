"""RM-3 static configurational integrals. Sampling only, never a ledger move."""

from __future__ import annotations

from math import exp, isfinite, log, log1p, sqrt
from random import Random
from statistics import mean, stdev
from time import process_time
from typing import Any

from simtheory import chem_shell as sh
from simtheory.contracts import reactive_bend as b

BOXES = (30, 38, 48, 80)
REPLICAS = 12
STEPS = 160000
BURN = 32000
TAG = sh.N - 1
ALPHA = 1.5 * (sh.N - 1) - 1
Job = tuple[int, int, int]
Report = dict[str, Any]


def jobs(arm: int) -> list[Job]:
    return [(box, arm, j) for box in BOXES for j in range(REPLICAS)]


def seed(box: int, arm: int, index: int) -> int:
    return 930000 + 1000 * box + 100 * arm + index


def log_background(k: float) -> float:
    # A positive reference even for a background inaccessible without the tag.
    return ALPHA * (log(k) if k >= 40 else log(40) + k / 40 - 1)


def weight(before: float, after: float, overlap: int, factor: float) -> float:
    if after <= 0:
        return 0.0
    return 2 * exp(ALPHA * log(after) - log_background(before)) / (1 + overlap * factor)


class Box(sh.Gas):
    """A full gas or one empty slot for the test particle. Same local star cache."""

    def __init__(self, length: int, background: bool, paired: bool) -> None:
        if length not in BOXES:
            raise ValueError("unregistered box")
        super().__init__("full", paired)
        # All initial sites are inside [2,28) Å. Changing L>=30 cannot
        # create or remove a switched edge across a periodic seam.
        self.size = TAG if background else sh.N
        if background:
            self.install(TAG, {})
            self.x.pop()
        self.box = length * b.Q
        self.nc = self.box // (self.w + 1)
        self.cells.clear()
        for i, p in enumerate(self.x):
            self.cells.setdefault(self.key(p), set()).add(i)
        self.factor = self.box**3 / ((self.size - 1) * (2 * self.w + 1) ** 3)
        self.tag_factor = self.box**3 / (self.size * (2 * self.w + 1) ** 3)

    def audit(self) -> None:
        if len(self.x) != self.size or any(not 0 <= a < self.box for p in self.x for a in p):
            raise ArithmeticError("invalid sites")
        f = b.local_evaluation(self.box, (0,) * self.size, tuple(self.x))
        if self.pe != f.potential or sorted(ij for ij, e in self.edges.items() if e[1]) != list(f.bonds):
            raise ArithmeticError("cache mismatch")
        for i, p in enumerate(self.x):
            if self.query(i, p)[0] != self.adj[i]:
                raise ArithmeticError("bad star")

    def point(self, rng: Random, i: int) -> b.Vector:
        if rng.randrange(2):
            j = rng.randrange(self.size - int(i < self.size))
            centre = self.x[j + int(j >= i)]
            a, c, d = ((x + rng.randint(-self.w, self.w)) % self.box for x in centre)
            return a, c, d
        return rng.randrange(self.box), rng.randrange(self.box), rng.randrange(self.box)

    def background_move(self, rng: Random) -> bool:
        if self.size != TAG:
            raise ValueError("requires a background")
        i = rng.randrange(self.size)
        p = self.point(rng, i)
        old, m = self.query(i, self.x[i])
        new, k = self.query(i, p)
        if old != self.adj[i]:
            raise ArithmeticError("stale background")
        g = log_background(sh.ENERGY - self.pe / self.u)
        self.install(i, new)
        ratio = log_background(sh.ENERGY - self.pe / self.u) - g + log1p(self.factor * m) - log1p(self.factor * k)
        if ratio >= 0 or log(1 - rng.random()) < ratio:
            self.cells[self.key(self.x[i])].remove(i)
            self.cells.setdefault(self.key(p), set()).add(i)
            self.x[i] = p
            return True
        self.install(i, old)
        return False

    def sector(self) -> int:
        """0 exact dimer, 1 other with shell contact, 2 remaining."""
        bonds = [j for j in self.adj[TAG] if self.edges[j, TAG][1]]
        if len(bonds) == 1:
            j = bonds[0]
            if not any(k != TAG and self.edges[min(j, k), max(j, k)][1] for k in self.adj[j]):
                return 0
        return 1 if any(not row[3] for row in self.adj[TAG].values()) else 2

    def insert(self, p: b.Vector) -> tuple[int, float]:
        if self.size != TAG or self.adj[TAG]:
            raise ValueError("occupied tag slot")
        adj, m = self.query(TAG, p)
        before = self.pe
        self.install(TAG, adj)
        try:
            sector = self.sector()
            val = weight(
                (sh.ENERGY * self.u - before) / self.u, (sh.ENERGY * self.u - self.pe) / self.u, m, self.tag_factor
            )
        finally:
            self.install(TAG, {})
        if self.pe != before:
            raise ArithmeticError("tag changed background")
        return sector, val


def chain(job: Job) -> Report:
    tic = process_time()
    box, arm, j = job
    ident = seed(*job)
    gas = Box(box, arm == 0, bool(j % 2))
    gas.audit()
    rng = Random(ident)
    accepted = 0
    sectors = [[0.0] * 3 for _ in range(2)]
    totals = [0.0] * len(sh.METRICS)
    stride = 64 if arm else 2
    move = gas.attempt if arm else gas.background_move
    for t in range(1, STEPS + 1):
        accepted += move(rng)
        if t <= BURN or t % stride:
            continue
        half = int(t > (STEPS + BURN) // 2)
        if arm:
            sample = gas.sample()
            for k, val in enumerate(sample):
                totals[k] += val
            sectors[half][0] += sample[0]
            sectors[half][1] += 1
        else:
            slot, w = gas.insert(gas.point(rng, TAG))
            sectors[half][slot] += w
    gas.audit()
    retained = (STEPS - BURN) // stride
    result = dict(
        box=box,
        arm=arm,
        j=j,
        seed=ident,
        retained=retained,
        acceptance=accepted / STEPS,
        halves=sectors,
        cache=True,
        cpu_s=process_time() - tic,
    )
    if arm:
        result["mean"] = dict(zip(sh.METRICS, [x / retained for x in totals], strict=True))
    return result


def estimate(rows: list[Report], arm: int, half: int | None = None) -> float:
    values = [v for row in rows for i, v in enumerate(row["halves"]) if half is None or i == half]
    d, s, r = map(sum, zip(*values, strict=True))
    return float(d / s if arm else (sh.N / 2) * d / (d + s + r))


def stats(rows: list[Report], arm: int) -> Report:
    x = estimate(rows, arm)
    if arm:
        se = stdev(estimate([row], arm) for row in rows) / sqrt(len(rows))
    else:
        loo = [estimate(rows[:i] + rows[i + 1 :], arm) for i in range(len(rows))]
        se = stdev(loo) * (len(rows) - 1) / sqrt(len(rows))
    starts = [estimate(rows[i::2], arm) for i in (0, 1)]
    halves = [estimate(rows, arm, i) for i in (0, 1)]
    if not all(isfinite(y) for y in (x, se, *starts, *halves)) or not 0 < x < sh.N / 2:
        raise ArithmeticError("invalid statistic")
    result: Report = dict(n=x, se=se, starts=starts, halves=halves, acceptance=mean(r["acceptance"] for r in rows))
    if arm:
        result["mean"] = {k: mean(r["mean"][k] for r in rows) for k in sh.METRICS}
    else:
        sums = [sum(col) for col in zip(*(v for r in rows for v in r["halves"]), strict=True)]
        result["sector_share"] = [v / sum(sums) for v in sums]
    return result


def summarize(rows: list[Report], arm: int) -> dict[str, Report]:
    grid = sorted((r["box"], r["arm"], r["j"]) for r in rows)
    if grid != jobs(arm) or any(
        r["seed"] != seed(r["box"], arm, r["j"])
        or not r["cache"]
        or r["retained"] != (STEPS - BURN) // (64 if arm else 2)
        for r in rows
    ):
        raise ValueError("invalid chain grid")
    return {str(l): stats(sorted([r for r in rows if r["box"] == l], key=lambda r: r["j"]), arm) for l in BOXES}


def correction(box: int, n: float, integral: float) -> float:
    return (n / (sh.N / 2 - n)) / (TAG * integral / box**3)


def quality(row: Report, prediction: float) -> bool:
    return 0 <= row["se"] <= 0.01 * prediction and all(
        abs(row[key][0] - row[key][1]) <= 0.04 * prediction for key in ("starts", "halves")
    )


def compare(prior: dict[str, Report], observed: dict[str, Report], controls: dict[str, Report]) -> Report:
    table: dict[str, Report] = {}
    for l in map(str, BOXES):
        p, o, c = prior[l], observed[l], controls[l]
        n = p["n"]
        dev = o["n"] / n - 1
        bound = 3.5 * sqrt(p["se"] ** 2 + o["se"] ** 2) / n
        table[l] = dict(
            dev=dev,
            bound=bound,
            B1=abs(dev) <= bound,
            B2=quality(p, n) and quality(o, n),
            ideal_dev=o["n"] / c["ideal_n"] - 1,
            mayer_dev=o["n"] / c["mayer_n"] - 1,
        )
    return dict(boxes=table, B1=all(r["B1"] for r in table.values()), B2=all(r["B2"] for r in table.values()))
