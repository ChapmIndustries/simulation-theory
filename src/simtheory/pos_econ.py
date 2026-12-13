"""Bond-and-slash accounting for Proof of Simulation, driven by the real audit protocol.

``pos_net`` says who is caught. This module says what being caught costs, in integer *work
credits* (test tokens inside the simulator; not a currency, nothing here touches a real chain):

* **Books.** Every credit is in a balance, a bond or the burn account. The identity
  ``balances + bonds + burned == minted`` holds after every operation and is checked by
  ``Books.check``; nothing is ever rounded.
* **Bond.** A worker must hold a bond of ``Params.bond`` before it is given a region or a
  duplicate job. A finalised region pays ``reward``; a caught worker gets no reward and loses
  its whole bond: ``bounty_ppm`` of it goes to whoever supplied the evidence (the duplicate, or
  the auditors for a spot audit) and the rest is burned.
* **Duplicates are paid, and audited.** A duplicate whose check counted earns ``dup_reward``.
  With ``audit_duplicates`` it must open the challenged leaves against its own root; a duplicate
  that only repeated the primary's public root is slashed and a replacement is used.
* **Canaries (forced errors).** Skipping the verification of parent openings saves most of a
  stateless worker's cost and leaves no trace in its output. So the planter, at a rate
  ``canary_ppm`` fixed by a secret it committed to in advance, serves one worker one wrong
  parent value. An honest worker reports the cell and earns ``canary_reward``; a worker that
  commits a root anyway has proved it did not verify, and is slashed. ``canary_cell`` derives
  the plan from the secret, and ``canary_commitment`` is what the planter publishes beforehand,
  so that after the reveal anyone can tell a planted fault from a real store fault.

Work is an outside expense (electricity), so it is tracked beside the books, not in them:
``work_cost`` prices a ``pos.Cost`` at one credit per hash, tie hash and cell update.
A worker's profit is the change of its balance plus bond, minus its expense.

Closed forms compared with the simulator by ``experiments/pos_econ.py``:

* cheating that saves g and is caught with probability p pays less than honesty exactly when
  ``g < p (reward + bond)`` (``advantage``), so the smallest deterring bond is
  ``g / p - reward`` (``min_bond``);
* a canary rate f deters skipped verification when ``bond > g / f - reward - (canary_reward - x)``,
  x being the honest worker's wasted work on a canary;
* an attacker who does not care about profit pays on average ``p (reward + bond) / (1 - p)`` per
  wrong region that becomes final (``corruption_cost``).
"""

from __future__ import annotations

from dataclasses import dataclass, field
from fractions import Fraction

from simtheory import ledger as L
from simtheory import pos as P
from simtheory import pos_net as N
from simtheory import rollback as RB

Cell = P.Cell
PPM = 1_000_000
AUDITORS = "auditors"     # the validators who recompute spot audits; receive spot bounties
BURNED = "burned"
REPAIRERS = "repairers"   # whoever redoes spoiled work; paid from the slashed bond first


class BooksError(Exception):
    pass


@dataclass(frozen=True)
class Params:
    reward: int               # credits minted for a finalised region
    dup_reward: int           # credits minted for a duplicate check that counted
    bond: int                 # credits a worker must have at stake
    bounty_ppm: int = 500_000  # share of a slashed bond paid to the evidence supplier
    canary_reward: int = 0    # credits minted for reporting a planted bad opening
    canary_ppm: int = 0       # chance per (tick, region) that a canary is planted
    redo_charge: int = 0      # taken from a caught primary's bond to pay for redoing its region
    miss_charge: int | None = None  # what a missed commitment costs; None: the whole bond

    def __post_init__(self) -> None:
        if min(self.reward, self.dup_reward, self.bond, self.canary_reward, self.redo_charge,
               self.miss_charge or 0) < 0:
            raise BooksError("amounts must be non-negative")
        if not (0 <= self.bounty_ppm <= PPM and 0 <= self.canary_ppm <= PPM):
            raise BooksError("ppm values must be in 0..1,000,000")


@dataclass
class Books:
    """Integer credit accounts. ``minted == sum(balance) + sum(bond) + burned`` always."""
    balance: dict[str, int] = field(default_factory=dict)
    bond: dict[str, int] = field(default_factory=dict)
    burned: int = 0
    minted: int = 0
    expense: dict[str, int] = field(default_factory=dict)   # outside the books: work done

    def mint(self, who: str, amount: int) -> None:
        if amount < 0:
            raise BooksError("cannot mint a negative amount")
        self.balance[who] = self.balance.get(who, 0) + amount
        self.minted += amount

    def post_bond(self, who: str, target: int) -> None:
        """Move credits from balance to bond until the bond equals ``target``."""
        need = target - self.bond.get(who, 0)
        if need <= 0:
            return
        if self.balance.get(who, 0) < need:
            raise BooksError(f"{who} cannot fund its bond")
        self.balance[who] -= need
        self.bond[who] = target

    def slash(self, who: str, to: str, bounty_ppm: int, repair: int = 0) -> tuple[int, int, int]:
        """Take the whole bond. First up to ``repair`` credits go to the repairers (the work of
        redoing what the cheat spoiled); of what is left, floor(rest * ppm / 1e6) goes to ``to``
        and the remainder is burned. Returns (repair paid, bounty, burned)."""
        if repair < 0:
            raise BooksError("repair charge must be non-negative")
        b = self.bond.get(who, 0)
        paid = min(b, repair)
        bounty = (b - paid) * bounty_ppm // PPM
        self.bond[who] = 0
        self.balance[REPAIRERS] = self.balance.get(REPAIRERS, 0) + paid
        self.balance[to] = self.balance.get(to, 0) + bounty
        self.burned += b - paid - bounty
        return paid, bounty, b - paid - bounty

    def charge(self, who: str, amount: int, to: str) -> int:
        """Move up to ``amount`` credits from the bond of ``who`` to the balance of ``to`` and
        leave the rest of the bond in place. Returns what was moved."""
        if amount < 0:
            raise BooksError("charge must be non-negative")
        x = min(self.bond.get(who, 0), amount)
        self.bond[who] = self.bond.get(who, 0) - x
        self.balance[to] = self.balance.get(to, 0) + x
        return x

    def spend(self, who: str, cost: P.Cost) -> int:
        c = work_cost(cost)
        self.expense[who] = self.expense.get(who, 0) + c
        return c

    def worth(self, who: str) -> int:
        """Balance plus bond minus work expense (what profit is measured on)."""
        return self.balance.get(who, 0) + self.bond.get(who, 0) - self.expense.get(who, 0)

    def check(self) -> None:
        if min([0, *self.balance.values(), *self.bond.values(), self.burned]) < 0:
            raise BooksError("negative account")
        if sum(self.balance.values()) + sum(self.bond.values()) + self.burned != self.minted:
            raise BooksError("credits are not conserved")


def work_cost(cost: P.Cost) -> int:
    return cost.hashes + cost.tie_hashes + cost.cell_updates


# -- who checks whom: stake-weighted, so extra identities buy nothing ---------------------------------

def assign_duplicates(challenge: bytes, region: int, pool: list[str], books: Books,
                      params: Params, primary: str) -> list[str]:
    """Order in which bonded identities are asked to duplicate ``region`` (first = assigned,
    the rest = replacements), drawn from the post-commit challenge.

    Only identities holding the full bond are eligible, each with the same chance. Since every
    identity must lock one bond, an attacker's chance of being drawn equals its share of the
    bonded capital, however it splits that capital into names (``cartel_share``). That is the
    Sybil statement of this model: identities are not free, they cost one bond each, so the
    cartel fraction h in ``1 - (1 - P_spot)(1 - d (1 - h))`` is a share of stake. It does not
    hold for selection by a free reputation score; see the run note."""
    ok = sorted(w for w in set(pool) if w != primary and books.bond.get(w, 0) >= params.bond)
    for j in range(len(ok) - 1):
        u = int.from_bytes(L.H(b"x-dup-assign", challenge + L.u32(region) + L.u32(j))[:8], "little")
        k = j + u % (len(ok) - j)
        ok[j], ok[k] = ok[k], ok[j]
    return ok


def cartel_share(books: Books, params: Params, cartel: set[str], pool: list[str]) -> Fraction:
    """h: the cartel's fraction of the eligible (fully bonded) identities in ``pool``."""
    ok = [w for w in set(pool) if books.bond.get(w, 0) >= params.bond]
    if not ok:
        raise BooksError("no bonded identity in the pool")
    return Fraction(sum(w in cartel for w in ok), len(ok))


# -- canaries --------------------------------------------------------------------------------------

def canary_commitment(secret: bytes) -> bytes:
    """Published by the planter before the ticks the secret covers."""
    return L.H(b"x-canary-commit", secret)


def canary_cell(secret: bytes, tick: int, trial: int, region: int, halo_cells: list[Cell],
                canary_ppm: int) -> Cell | None:
    """The parent cell to falsify for this job, or None. Unpredictable without the secret."""
    h = L.H(b"x-canary", secret + L.u64(tick) + L.u64(trial) + L.u32(region))
    if int.from_bytes(h[:8], "little") % PPM >= canary_ppm:
        return None
    return halo_cells[int.from_bytes(h[8:16], "little") % len(halo_cells)]


class CanaryStore(N.Store):
    """The honest store with one planted wrong value (honest proof kept, as in LyingStore)."""

    def __init__(self, base: N.Store, bad: Cell):
        self.width, self.height = base.width, base.height
        self.tree, self.root, self.n = base.tree, base.root, base.n
        self.bad = bad

    def open(self, c: Cell):
        v, proof = super().open(c)
        return (v ^ 1, proof) if c == self.bad else (v, proof)


# -- one tick with settlement ----------------------------------------------------------------------

@dataclass
class Settlement:
    region: int
    worker: str
    verdict: N.RegionVerdict | None   # None: no commitment reached the audit (canary outcome)
    paid: int = 0
    slashed: int = 0
    reason: str = ""                  # "", "caught", "skipped-verification", "unresolved", ...
    canary: Cell | None = None
    canary_reported: bool = False
    final_wrong: bool = False         # set by the caller, which knows the truth
    dup_canary_faults: list[str] = field(default_factory=list)  # duplicates that missed a canary


def play_tick(books: Books, params: Params, tick: N.Tick, workers: dict[int, N.Worker],
              beacon: bytes, duplicates: dict[int, list[N.Worker]] | None = None,
              canaries: dict[int, Cell] | None = None, audit_duplicates: bool = True,
              commit_time: int | None = None,
              dup_canaries: dict[str, Cell] | None = None) -> dict[int, Settlement]:
    """Run one tick of ``pos_net`` for the given regions and settle it in ``books``.

    Regions without a worker are simply not part of this tick's settlement. Each worker and each
    duplicate must already hold the bond. Returns the settlement per region.

    Canary sequence for a primary (this is the model behind the closed form with A - x): the
    planter first serves the job with one bad opening. A worker that reports that cell is paid
    ``canary_reward``, is then served the honest openings and does the job as usual, so on a
    canary tick an honest worker earns reward + canary_reward and pays for the wasted partial
    attempt x on top of its normal work. A worker that commits a root on the bad opening is
    slashed and its region is left for reassignment.

    ``dup_canaries`` (worker id -> parent cell) does the same for duplicates: a selected
    duplicate with a planned canary is screened before the audit; one that does not report it
    is slashed and dropped, so the next duplicate in the list takes over.

    ``params.miss_charge``: if set, a primary that commits nothing by the deadline (and whose
    store was not at fault) pays that many credits from its bond to the repairers, reason
    "missed", instead of losing the bond.

    Bounties: a slashed primary's bounty goes to the duplicate only when the duplicate's
    evidence was needed, i.e. the spot audit and the openings had not already caught the
    primary. Otherwise it goes to the auditors. (A duplicate computes after the challenge is
    public; if it were paid regardless, a duplicate in the cheater's cartel could stay silent
    when the spot audit misses and "report" only when the cheater is caught anyway, handing
    part of the bond back to the cartel. Grok review of PR #33.)"""
    duplicates = duplicates or {}
    canaries = canaries or {}
    for w in [*workers.values(), *(d for ds in duplicates.values() for d in ds)]:
        if books.bond.get(w.wid, 0) < params.bond:
            raise BooksError(f"{w.wid} has not posted the bond")
    now = tick.commit_deadline if commit_time is None else commit_time
    out: dict[int, Settlement] = {}
    refusals: dict[int, Cell] = {}
    for ri, w in workers.items():
        s = out[ri] = Settlement(ri, w.wid, None, canary=canaries.get(ri))
        job = tick.job(ri)
        if s.canary is not None:
            c = w.compute(job, CanaryStore(tick.store, s.canary))
            books.spend(w.wid, c.cost)
            if c.root is None and c.evidence == s.canary:
                s.canary_reported = True
                books.mint(w.wid, params.canary_reward)
                s.paid += params.canary_reward
            else:
                # It committed on a parent value whose opening does not verify (or blamed a cell
                # that was fine): proof that it did not verify. Its region is reassigned.
                s.slashed = sum(books.slash(w.wid, AUDITORS, params.bounty_ppm))
                s.reason = "skipped-verification"
                continue
        c = w.compute(job, tick.store)
        books.spend(w.wid, c.cost)
        if c.root is None and c.evidence is not None:
            # The store, not the worker, is at fault: pass the evidence on so the region is
            # held unresolved instead of being treated as a missed commitment (Codex, PR #33).
            refusals[ri] = c.evidence
        tick.commit(now, w, c)
    tick.reveal_beacon(tick.beacon_round, tick.beacon_round, beacon)
    # Screen selected duplicates that have a planned canary (they compute only after the beacon).
    assert tick.challenge is not None
    for ri in list(duplicates):
        if ri not in workers or not (dup_canaries and P.is_duplicated(tick.challenge, ri, tick.d_ppm)):
            continue
        kept = []
        for dw in duplicates[ri]:
            cell = dup_canaries.get(dw.wid)
            if cell is None:
                kept.append(dw)
                continue
            dc = dw.compute(tick.job(ri), CanaryStore(tick.store, cell))
            books.spend(dw.wid, dc.cost)
            if dc.root is None and dc.evidence == cell:
                books.mint(dw.wid, params.canary_reward)
                kept.append(dw)
            else:
                books.slash(dw.wid, AUDITORS, params.bounty_ppm)
                out[ri].dup_canary_faults.append(dw.wid)
        duplicates = {**duplicates, ri: kept}
    verdicts = tick.audit(tick.beacon_round, duplicates=dict(duplicates), refusals=refusals,
                          audit_duplicates=audit_duplicates)
    for v in verdicts:
        s2 = out.get(v.region)
        if s2 is None or s2.reason:
            continue
        s2.verdict = v
        w = workers[v.region]
        by_id = {d.wid: d for d in duplicates.get(v.region, [])}
        for wid, cost in v.duplicate_costs.items():
            books.spend(wid, cost)
        for wid in v.duplicate_faults:
            books.slash(wid, AUDITORS, params.bounty_ppm)
        if v.duplicate_worker is not None and v.duplicate_worker in by_id:
            books.mint(v.duplicate_worker, params.dup_reward)
        if (params.miss_charge is not None and v.missed_commit
                and not (v.caught_by_spot or v.caught_by_duplicate or v.withheld or v.bad_opening
                         or v.failed_dispute)):
            # Nothing was committed, so nothing wrong can become final and the worker could not
            # know the challenge when it stayed silent: it pays for the region to be redone and
            # keeps the rest of its bond. Everything a worker can do after the beacon (withhold
            # openings, lose a dispute) still costs the whole bond.
            s2.slashed = books.charge(w.wid, params.miss_charge, REPAIRERS)
            s2.reason = "missed"
        elif v.caught:
            needed = not (v.caught_by_spot or v.bad_opening or v.withheld or v.missed_commit)
            to = v.duplicate_worker if needed else None
            s2.slashed = sum(books.slash(w.wid, to or AUDITORS, params.bounty_ppm,
                                         params.redo_charge))
            s2.reason = "caught"
        elif v.finalizable:
            books.mint(w.wid, params.reward)
            s2.paid += params.reward
        else:
            s2.reason = "store-fault" if (v.refused or v.store_fault) else "unresolved"
    books.check()
    return out


# -- late detection: the bond pays for the repair ----------------------------------------------------

def repair_charge(report: RB.RollbackReport) -> int:
    """Credits of work in a dependency-graph repair (``rollback.repair``), at the same prices
    as ``work_cost``: one per recomputed cell and per tie hash."""
    return report.cells_recomputed + report.tie_hashes


def settle_late_cheat(books: Books, params: Params, who: str, report: RB.RollbackReport,
                      reporter: str = AUDITORS) -> int:
    """A cheat found after its block was accepted: slash ``who``, pay the repair from the bond
    first. Returns the shortfall: repair work the bond did not cover (0 if it was enough).
    A non-zero shortfall means honest parties paid for the cheat, so the bond must be at least
    the repair charge of the longest delay the challenge window allows."""
    charge = repair_charge(report)
    paid, _, _ = books.slash(who, reporter, params.bounty_ppm, charge)
    books.check()
    return charge - paid


# -- closed forms ----------------------------------------------------------------------------------

def advantage(gain: Fraction | int, p: Fraction, reward: int, bond: int) -> Fraction:
    """Expected profit of a cheat over honest work, per region: g - p (reward + bond)."""
    return Fraction(gain) - p * (reward + bond)


def min_bond(gain: Fraction | int, p: Fraction, reward: int) -> Fraction:
    """Smallest bond at which the cheat stops paying (may be negative: no bond needed)."""
    if p <= 0:
        raise ValueError("a cheat that is never caught cannot be deterred by a bond")
    return Fraction(gain) / p - reward


def corruption_cost(p: Fraction, reward: int, bond: int) -> Fraction:
    """Expected credits an attacker gives up per wrong region that becomes final."""
    if p >= 1:
        raise ValueError("the cheat is always caught")
    return p * (reward + bond) / (1 - p)
