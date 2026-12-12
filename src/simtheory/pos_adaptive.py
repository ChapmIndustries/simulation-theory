"""Adaptive strategies against Proof of Simulation, and cheaper honest work.

``pos_econ`` tested fixed strategies (skip m cells, trust the store). An outside review
(ChatGPT, combined review of PRs 33 to 38, P1-33-01 and P2-33-04) asked for strategies that
adapt. This module holds them, as real ``pos_net`` workers that run through the real protocol:

* ``Dodger``: skips the Merkle verification of its inputs like ``pos_net.TrustingWorker``, but
  reads every opening from a second source as well and verifies only where the two disagree.
  A canary served to it alone is a disagreement, so it reports the canary and is paid for it.
* ``Eclipsed``: a wrapper that makes a worker read from sources an attacker controls, whatever
  store the protocol hands it.
* ``Learner``: an epsilon-greedy bandit over how many cells to skip; it knows no formula, only
  its own profit history.

and two changes that make honest work cheaper without changing any output:

* ``multiproof`` / ``verify_multiproof``: one Merkle proof for a set of leaves. Shared inner
  nodes are hashed once, so verifying a region's halo costs far fewer hashes than one proof per
  cell. ``EfficientWorker(batch=True)`` uses it and falls back to single openings only to name
  the bad cell when the batch fails.
* lazy tie bits: a tie hash is needed only for a source cell whose collision outcome depends on
  it (``tie_matters``). ``EfficientWorker(lazy_ties=True)`` skips the others; its output is
  identical by construction and is tested equal to the honest root.

Costs are counted operations at the prices of ``pos_econ.work_cost``. Reading an opening is
free in that model; the experiment reports how the conclusions move if a read is priced.
"""

from __future__ import annotations

from fractions import Fraction

from simtheory import ledger as L
from simtheory import pos as P
from simtheory import pos_net as N
from simtheory.contracts import lattice_gas as lg

Cell = P.Cell


# -- one proof for many leaves ------------------------------------------------------------------------

def _walk(n: int, known: dict[int, bytes], supply, cost: P.Cost | None) -> bytes | None:
    """Fold ``known`` (leaf index -> hash) up to the top node. ``supply(level, index)`` returns
    the hash of a node that is not derivable from the known leaves, or None if unavailable."""
    width, level = n, 0
    while width > 1:
        nxt: dict[int, bytes] = {}
        for i in sorted(known):
            if i // 2 in nxt:
                continue
            sib = i ^ 1
            if sib >= width:                  # promoted odd node
                nxt[i // 2] = known[i]
                continue
            other = known.get(sib)
            if other is None:
                other = supply(level, sib)
                if other is None:
                    return None
            left, right = (known[i], other) if i % 2 == 0 else (other, known[i])
            nxt[i // 2] = L.H(b"st-node", left + right)
            if cost:
                cost.hashes += 1
        known, width, level = nxt, (width + 1) // 2, level + 1
    return known.get(0)


def multiproof(tree: P.Tree, indices: list[int]) -> list[bytes]:
    """The inner hashes a verifier needs, besides the leaves at ``indices``, to rebuild the top
    node, in the order ``verify_multiproof`` consumes them."""
    out: list[bytes] = []

    def supply(level: int, i: int) -> bytes:
        out.append(tree.levels[level][i])
        return tree.levels[level][i]

    _walk(len(tree.keys), {i: tree.levels[0][i] for i in set(indices)}, supply, None)
    return out


def verify_multiproof(root: bytes, n: int, leaves: dict[int, bytes], proof: list[bytes],
                      cost: P.Cost | None = None) -> bool:
    """True iff ``leaves`` (index -> leaf hash) with ``proof`` rebuild ``root`` of an n-leaf tree.
    Every proof element must be used, so a proof cannot be padded."""
    if not leaves or any(not 0 <= i < n for i in leaves):
        return False
    it = iter(proof)
    top = _walk(n, dict(leaves), lambda _level, _i: next(it, None), cost)
    if top is None or next(it, None) is not None:
        return False
    if cost:
        cost.hashes += 1  # the root wrapper
    return L.H(b"st-cone-layer", L.u64(n) + top) == root


def tie_matters(state: int) -> bool:
    """Does the collision outcome of a cell in ``state`` depend on its tie bit?"""
    if state & lg.OBSTACLE:
        return False
    a, b = lg.COLLISION_TABLE[state & lg.CHANNEL_MASK]
    return a != b


# -- cheaper honest work ------------------------------------------------------------------------------

class EfficientWorker(N.Worker):
    """Honest worker with batched verification and/or lazy tie bits. Same output as ``Worker``.
    ``verify=False`` is its lazy twin, used to price skipped verification against it."""

    name = "efficient"

    def __init__(self, wid: str, batch: bool = True, lazy_ties: bool = True, verify: bool = True):
        super().__init__(wid)
        self.batch, self.lazy_ties, self.verify = batch, lazy_ties, verify

    def fetch(self, store, job, need, cost):
        if not need:          # an authenticated cache covered the whole halo (Codex, PR #39)
            return {}
        if not self.verify:   # the trusting variant: same work, inputs taken on faith
            out = {}
            for c in need:
                op = store.open(c)
                if op is None:
                    raise N.HaloError(c)
                out[c] = op[0]
            return out
        if not self.batch:
            return super().fetch(store, job, need, cost)
        index_of = N.row_major_index(job.width)
        got = {}
        for c in need:
            op = store.open(c)
            if op is None:
                raise N.HaloError(c)
            got[c] = op
        leaves = {index_of(c): P.leaf_hash(c[0], c[1], v) for c, (v, _) in got.items()}
        cost.hashes += len(leaves)
        # The batch proof is the store's to serve; it is built here from the same tree the
        # store's single proofs come from, so a store that lies about a value fails the batch.
        proof = multiproof(store.tree, list(leaves))
        if verify_multiproof(job.parent_root, job.n_parent, leaves, proof, cost):
            return {c: v for c, (v, _) in got.items()}
        # Name the bad cell: single openings, in order, until one fails.
        for c, (v, single) in got.items():
            cost.hashes += 1
            if not P.verify_proof(job.parent_root, job.n_parent, index_of(c),
                                  P.leaf_hash(c[0], c[1], v), single, cost):
                raise N.HaloError(c)
        raise N.HaloError(need[0])  # batch proof itself was bad; blame the store's first cell

    def compute(self, job, store, known=None, known_root=None):
        if not self.lazy_ties:
            return super().compute(job, store, known, known_root)
        cost = P.Cost()
        if known and known_root != job.parent_root:   # same cache rule as ``Worker.compute``
            known = None
        known = known or {}
        need = [c for c in N.halo(job.cells, job.width, job.height) if c not in known]
        try:
            par = dict(known)
            par.update(self.fetch(store, job, need, cost))
        except N.HaloError as e:
            return N.Commitment(job.region, self.wid, None, e.cell, cost)
        vals = lazy_values(par, job, cost)
        vals = self.corrupt(job, vals)
        self.tree = P.Tree(vals)
        cost.hashes += 2 * len(vals)
        return N.Commitment(job.region, self.wid, self.tree.root, None, cost)


def lazy_values(par: dict[Cell, int], job: N.Job, cost: P.Cost) -> dict[Cell, int]:
    """The region's next values; a tie hash is computed only where ``tie_matters``."""
    post: dict[Cell, int] = {}
    out = {}
    for c in job.cells:
        nbs = []
        for i in range(6):
            dq, dr = lg.OFFSETS[i]
            s = ((c[0] - dq) % job.width, (c[1] - dr) % job.height)
            if s not in post:
                bit = 0
                if tie_matters(par[s]):
                    bit = lg.tie_bit(job.seed, job.tick, *s)
                    cost.tie_hashes += 1
                post[s] = lg.collide(par[s], bit)
            nbs.append(post[s])
        cost.cell_updates += 1
        out[c] = lg.stream_into(nbs, par[c])
    return out


# -- adaptive cheats ----------------------------------------------------------------------------------

class Dodger(N.Worker):
    """Reads each opening from the protocol's store and from ``replica``; verifies an opening
    only when the two disagree (value or proof). ``replica=None``: it has no second source of its
    own, so the second read goes to the same store (then it behaves like a trusting worker)."""

    name = "dodger"

    def __init__(self, wid: str, replica: N.Store | None = None):
        super().__init__(wid)
        self.replica = replica
        self.reads = 0

    def fetch(self, store, job, need, cost):
        index_of = N.row_major_index(job.width)
        out = {}
        for c in need:
            a = store.open(c)
            b = (self.replica or store).open(c)
            self.reads += 2
            if a is None:
                raise N.HaloError(c)
            if b is None or a != b:
                cost.hashes += 1
                if not P.verify_proof(job.parent_root, job.n_parent, index_of(c),
                                      P.leaf_hash(c[0], c[1], a[0]), a[1], cost):
                    raise N.HaloError(c)
            out[c] = a[0]
        return out


class Eclipsed(N.Worker):
    """``inner`` computes, but every read goes to ``source`` (and, for a ``Dodger``, to its own
    replica): the worker's view of the parent layer is whatever the attacker serves."""

    name = "eclipsed"

    def __init__(self, inner: N.Worker, source: N.Store):
        super().__init__(inner.wid)
        self.inner, self.source = inner, source

    def compute(self, job, store, known=None, known_root=None):
        c = self.inner.compute(job, self.source, known, known_root)
        self.tree = self.inner.tree
        return c


class Learner:
    """Epsilon-greedy choice among ``arms`` from observed profit only. Deterministic: its
    randomness is a hash of ``salt`` and the step number."""

    def __init__(self, arms: list[int], warmup: int, eps_ppm: int, salt: bytes = b"learner"):
        self.arms, self.warmup, self.eps_ppm, self.salt = arms, warmup, eps_ppm, salt
        self.total = {a: 0 for a in arms}
        self.pulls = {a: 0 for a in arms}
        self.t = 0

    def best(self) -> int:
        # Exact comparison of means: total_a / pulls_a > total_b / pulls_b without division.
        b = self.arms[0]
        for a in self.arms[1:]:
            if self.total[a] * max(1, self.pulls[b]) > self.total[b] * max(1, self.pulls[a]):
                b = a
        return b

    def choose(self) -> int:
        t = self.t
        if t < self.warmup * len(self.arms):
            return self.arms[t % len(self.arms)]
        u = int.from_bytes(L.H(b"x-learner", self.salt + L.u64(t))[:16], "little")
        if u % 1_000_000 < self.eps_ppm:
            return self.arms[(u >> 64) % len(self.arms)]
        return self.best()

    def observe(self, arm: int, profit: int) -> None:
        self.total[arm] += profit
        self.pulls[arm] += 1
        self.t += 1


# -- when can a guessed cell pay? ---------------------------------------------------------------------

def guess_break_even(cell_cost: int, n: int, k: int, reward: int, bond: int) -> Fraction:
    """Largest error rate at which guessing one cell instead of computing it still pays.

    Computing the cell costs at most ``cell_cost``; a wrong cell is caught by the spot audit
    alone with probability at least k/n and then costs reward + bond. A guess that is wrong with
    probability e saves at most ``cell_cost`` and loses at least e (k/n) (reward + bond), so it
    pays only if e < cell_cost n / (k (reward + bond))."""
    return Fraction(cell_cost * n, k * (reward + bond))
