"""Caching and prediction against Proof of Simulation: workers that answer without computing.

An outside review (ChatGPT, review of PRs 39 and 40) asked for the economics of caches and of
probabilistic predictors. ``pos_adaptive`` bounded what a guessed *cell* can save (at most the
cell's own update), holding the verification and the commitment fixed. A cached *region* is a
different object: a worker that replays a whole stored tree saves the verification of its inputs
and the commitment hashes as well, and reads nothing. This module holds

* ``CachingWorker``: the honest cache. It verifies its inputs as usual (one batch proof), then
  reuses a stored output tree when the verified inputs are the same as on an earlier job and no
  tie bit matters (so the output does not depend on the tick). Same root as the reference worker
  by construction; on a hit it pays for the verification only.
* ``Replayer``: the cheat. It commits a stored tree without reading or verifying anything. In a
  region that rarely changes (vacuum with a rare particle) it is usually right.
* ``active_cells`` and ``ActiveTick``: an audit that looks where the matter is. A cell whose own
  parent value and six source values are all zero is zero at the next tick whatever the tie bits
  are; every other cell is *active*. ``ActiveTick`` spends ``k`` spot audits uniformly, as
  before, and ``k_active`` more on active cells only. The active set is a function of the
  accepted parent layer, so every auditor derives the same one.
* exact closed forms: the catch probability of each audit, the smallest bond that deters a
  predictor that is wrong on a fraction of its jobs, and the largest rate of wrong finalised
  regions a profit-seeking predictor can cause.

Costs are counted operations at the prices of ``pos_econ.work_cost``. Looking a verified input
set up in a cache and comparing it are not priced, and neither is reading an opening; the
experiment says how the conclusions move when a served halo has a fee.
"""

from __future__ import annotations

from fractions import Fraction

from simtheory import ledger as L
from simtheory import pos as P
from simtheory import pos_adaptive as A
from simtheory import pos_net as N
from simtheory.contracts import lattice_gas as lg

Cell = P.Cell


def sparse_world(seed: bytes, width: int, height: int, particles: int) -> L.World:
    """A vacuum box holding ``particles`` single particles at distinct cells, each moving in one
    of the six directions; cells and directions come from a hash of ``seed``."""
    if not 0 <= particles <= width * height:
        raise ValueError("more particles than cells")
    world = L.World(width, height, bytearray(width * height))
    j = placed = 0
    while placed < particles:
        h = L.H(b"x-sparse-world", seed + L.u64(j))
        j += 1
        i = int.from_bytes(h[:8], "little") % (width * height)
        if world.cells[i]:
            continue
        world.cells[i] = 1 << (h[8] % 6)
        placed += 1
    return world


def active_cells(par: dict[Cell, int], keys: list[Cell], width: int, height: int) -> list[int]:
    """Positions in ``keys`` of the cells that can be non-zero at the next tick: the cell itself
    or one of its six sources is non-zero in the parent values ``par``."""
    out = []
    for i, c in enumerate(keys):
        if par[c] or any(par[((c[0] - dq) % width, (c[1] - dr) % height)]
                         for dq, dr in lg.OFFSETS):
            out.append(i)
    return out


# -- the honest cache ---------------------------------------------------------------------------------

class CachingWorker(A.EfficientWorker):
    """Batched, lazy-tie honest worker with a result cache keyed by its *verified* inputs.

    ``cache`` is shared between the worker's jobs. An entry is stored, and used, only when no
    cell of the halo has a collision that depends on its tie bit, because then the region's
    output is a function of the parent values alone. ``hit`` tells whether the last job was
    answered from the cache."""

    name = "caching"

    def __init__(self, wid: str, cache: dict | None = None):
        super().__init__(wid, batch=True, lazy_ties=True, verify=True)
        self.cache: dict = {} if cache is None else cache
        self.hit = False

    def compute(self, job, store, known=None, known_root=None):
        cost = P.Cost()
        self.hit = False
        need = N.halo(job.cells, job.width, job.height)
        try:
            par = self.fetch(store, job, need, cost)
        except N.HaloError as e:
            return N.Commitment(job.region, self.wid, None, e.cell, cost)
        tick_free = not any(A.tie_matters(v) for v in par.values())
        key = (job.width, job.height, tuple(job.cells), tuple(par[c] for c in need))
        if tick_free and key in self.cache:
            self.tree, self.hit = self.cache[key], True
            return N.Commitment(job.region, self.wid, self.tree.root, None, cost)
        vals = self.corrupt(job, A.lazy_values(par, job, cost))
        self.tree = P.Tree(vals)
        cost.hashes += 2 * len(vals)
        if tick_free:
            self.cache[key] = self.tree
        return N.Commitment(job.region, self.wid, self.tree.root, None, cost)


# -- the cheat ----------------------------------------------------------------------------------------

class Replayer(N.Worker):
    """Commits ``guess`` (a tree over the job's cells) without reading anything. Cost: zero."""

    name = "replayer"

    def __init__(self, wid: str, guess: P.Tree):
        super().__init__(wid)
        self.guess = guess

    def compute(self, job, store, known=None, known_root=None):
        if self.guess.keys != sorted(job.cells, key=lambda c: (c[1], c[0])):
            raise ValueError("the stored tree is for another region")
        self.tree = self.guess
        return N.Commitment(job.region, self.wid, self.guess.root, None, P.Cost())


def vacuum_tree(cells: list[Cell]) -> P.Tree:
    return P.Tree(dict.fromkeys(cells, 0))


# -- an audit that looks where the matter is ----------------------------------------------------------

class ActiveTick(N.Tick):
    """``N.Tick`` whose spot audit opens ``k`` uniform cells plus up to ``k_active`` active ones.

    The auditor reads the region's halo with one batch proof against the accepted parent root
    (counted in ``audit_cost``) to derive the active set. If the store cannot serve that read,
    only the uniform cells are opened and the region's verdict carries ``store_fault``: it is
    not finalised (a caught worker is still caught). A store must not be able to switch the
    active audits off by failing the read."""

    def __init__(self, *args, k_active: int, **kwargs):
        super().__init__(*args, **kwargs)
        if k_active < 0:
            raise N.ProtocolError("k_active must be non-negative")
        self.k_active = k_active
        self.active_faults: dict[int, Cell] = {}

    def pick(self, region: int, n: int, cost: P.Cost) -> list[int]:
        idx = super().pick(region, n, cost)
        if not self.k_active:
            return idx
        assert self.challenge is not None
        job = self.job(region)
        keys = sorted(job.cells, key=lambda c: (c[1], c[0]))
        try:
            par = A.EfficientWorker("auditor").fetch(
                self.store, job, N.halo(job.cells, self.width, self.height), cost)
        except N.HaloError as e:
            self.active_faults[region] = e.cell
            return idx
        act = active_cells(par, keys, self.width, self.height)
        seen = set(idx)
        ch2 = L.H(b"x-active-pick", self.challenge)
        for j in P.pick_cells(ch2, region, len(act), self.k_active, cost):
            if act[j] not in seen:
                seen.add(act[j])
                idx.append(act[j])
        return idx

    def audit(self, now, duplicates=None, refusals=None, audit_duplicates=False):
        out = super().audit(now, duplicates, refusals, audit_duplicates)
        for v in out:
            if v.region in self.active_faults and v.store_fault is None:
                v.store_fault = self.active_faults[v.region]
        return out


# -- closed forms (exact) -----------------------------------------------------------------------------

def p_spot(n: int, bad: int, k: int) -> Fraction:
    """Chance that k distinct cells drawn from n include at least one of ``bad``."""
    if bad <= 0 or n <= 0:
        return Fraction(0)
    k = min(k, n)
    if k > n - bad:
        return Fraction(1)
    miss = Fraction(1)
    for j in range(k):
        miss *= Fraction(n - bad - j, n - j)
    return 1 - miss


def p_catch(n: int, bad: int, k: int, d: Fraction, active: int = 0, bad_active: int = 0,
            k_active: int = 0) -> Fraction:
    """Catch chance of a region with ``bad`` wrong cells of n: k uniform spot audits, k_active
    more among ``active`` cells of which ``bad_active`` are wrong, and an honest duplicate with
    probability d. The three draws are independent."""
    if bad <= 0:
        return Fraction(0)
    miss = (1 - p_spot(n, bad, k)) * (1 - p_spot(active, bad_active, k_active)) * (1 - d)
    return 1 - miss


def deterring_bond(gain: Fraction | int, loss_rate: Fraction, reward: int) -> Fraction:
    """Smallest bond at which a predictor stops paying. ``gain``: work it saves per job;
    ``loss_rate``: the fraction of its jobs that are wrong *and* caught (e times p). It gains
    ``gain`` on every job and loses reward + bond on that fraction, so B* = gain / (e p) - reward.
    The rarer its errors, the larger the bond: there is no bond that deters every predictor."""
    if loss_rate <= 0:
        raise ValueError("a predictor that is never caught cannot be deterred by a bond")
    return Fraction(gain) / loss_rate - reward


def rational_harm(gain: Fraction | int, p: Fraction, reward: int, bond: int) -> Fraction:
    """Upper bound on the rate of wrong finalised regions a profit-seeking predictor causes.

    A predictor wrong on a fraction e of its jobs, each caught with probability p, profits only
    if e < gain / (p (reward + bond)); its wrong regions become final at rate e (1 - p). So the
    rate is below gain (1 - p) / (p (reward + bond)): zero when every error is caught, whatever
    the bond."""
    if p <= 0:
        raise ValueError("p must be positive")
    return min(Fraction(1), Fraction(gain) * (1 - p) / (p * (reward + bond)))
