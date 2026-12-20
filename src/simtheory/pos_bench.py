"""Shared bench for the Proof of Simulation experiments: one 32 x 32 world, its parameters and statistics helpers.

Not protocol code: the protocol is in simtheory.pos, pos_net, pos_econ and the modules built on them. This is the
experimental world those experiments share (box, tiles, bond and rewards, a Bench that plays one strategy for many
ticks, Wilson intervals). It was first written in experiments/pos_econ.py and imported from there by six other
scripts; it moved here unchanged in the 2026-12-20 cleanup, so every registered number is the same.
"""

from __future__ import annotations

import math

from simtheory import ledger as L
from simtheory import pos as P
from simtheory import pos_econ as E
from simtheory import pos_net as N

SEED = bytes(range(32))
W = H = 32
TILE = 16
K = 16
D_PPM = 250_000
REWARD = 6000
DUP_REWARD = 6000
CANARY_REWARD = 5000
BOND = 20_000
SECRET = b"pos-econ-2026-12-12"
FUNDS = 10 ** 12


def mean_ci(xs: list[int]) -> tuple[float, float, float]:
    n = len(xs)
    m = sum(xs) / n
    var = sum((x - m) ** 2 for x in xs) / (n - 1) if n > 1 else 0.0
    half = 1.96 * math.sqrt(var / n)
    return m, m - half, m + half


def wilson(x: int, n: int) -> tuple[float, float]:
    z = 1.96
    p = x / n
    den = 1 + z * z / n
    mid = (p + z * z / (2 * n)) / den
    half = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / den
    return mid - half, mid + half


class Bench:
    def __init__(self) -> None:
        chain = L.Chain.start(SEED, W, H, 1, 4)
        chain.advance()
        self.parent, self.ph, self.tick = chain.world, chain.blocks[-1].hash(), chain.blocks[-1].height
        self.honest_next = L.step(self.parent, SEED, self.tick)[1]
        self.store = N.Store(self.parent)
        self.cells = P.regions(W, H, TILE)[0]
        self.n = len(self.cells)
        self.truth = {c: self.honest_next.get(*c) for c in self.cells}
        self.halo = N.halo(self.cells, W, H)
        self.trials = 0
        self.imbalances = 0

    def new_tick(self) -> N.Tick:
        return N.Tick(self.ph, self.store.root, W, H, self.store, SEED, self.tick, TILE,
                      beacon_round=10, commit_deadline=9, open_deadline=12, k=K, d_ppm=D_PPM)

    def bad(self, w: N.Worker) -> int:
        assert w.tree is not None
        return sum(w.tree.values[i] != self.truth[c] for i, c in enumerate(w.tree.keys))

    def run(self, label: str, trials: int, params: E.Params, make, make_dups=None,
            audit_duplicates: bool = True, canary: bool = False) -> dict:
        """One strategy for ``trials`` ticks. Returns per-trial profits and counts."""
        books = E.Books()
        prof, dprof = [], []
        caught = final_wrong = dup_jobs = reported = planted = 0
        bad = 0
        for i in range(trials):
            w = make()
            dups = make_dups(w) if make_dups else []
            for x in [w, *dups]:
                if x.wid not in books.balance:
                    books.mint(x.wid, FUNDS)
                books.post_bond(x.wid, params.bond)
            before = books.worth(w.wid)
            dbefore = books.worth(dups[0].wid) if dups else 0
            can = (E.canary_cell(SECRET, self.tick, i, 0, self.halo, params.canary_ppm)
                   if canary else None)
            beacon = L.H(b"econ-beacon", label.encode() + L.u64(i))
            s = E.play_tick(books, params, self.new_tick(), {0: w}, beacon, {0: dups} if dups else None,
                            canaries={0: can} if can else None,
                            audit_duplicates=audit_duplicates)[0]
            try:
                books.check()
            except E.BooksError:
                self.imbalances += 1
            self.trials += 1
            prof.append(books.worth(w.wid) - before)
            if dups:
                dprof.append(books.worth(dups[0].wid) - dbefore)
            planted += can is not None
            reported += s.canary_reported
            caught += s.reason in ("caught", "skipped-verification")
            if w.tree is not None:
                bad = self.bad(w)
                final_wrong += bool(bad and s.paid and not s.slashed)
            if s.verdict is not None:
                dup_jobs += s.verdict.duplicated
        return {"label": label, "trials": trials, "profit": prof, "dup_profit": dprof,
                "caught": caught, "final_wrong": final_wrong, "dup_jobs": dup_jobs,
                "planted": planted, "reported": reported, "bad": bad}


def row_pass(pred: float, lo: float, hi: float, sign: int = 0) -> bool:
    ok = lo <= pred <= hi
    if sign > 0:
        ok = ok and lo > 0
    if sign < 0:
        ok = ok and hi < 0
    return ok
