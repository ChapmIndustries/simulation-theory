"""RM-11 shared registration checks and the H2 consumption tracker.

Moved verbatim from experiments/reactive_md_rm11.py so later experiments (RM-16) do not import an
experiment script (AGENTS.md shared-helper rule)."""

from __future__ import annotations

from collections import Counter
from hashlib import sha256
from pathlib import Path

from simtheory import ignited as ref
from simtheory.contracts import reactive_bend as b
from simtheory.ignited import Row, check

REG = "669ed1c5046abda84efe6eb18914ff7df4830b106d721f875e98d68c5cea022a"
PLAN = Path("runs/2026-12-29_reactive_md_rm11_REGISTRATION.md")
SEED = 291231
RM13 = "d62c144335736bdecf7c37121ed327c371b7271ad48bb695e56f41b0c1f27455"
RM13_PLAN = Path("runs/2026-12-29_rm13_REGISTRATION.md")


def check_plan() -> None:
    ref.check_plan()
    check(sha256(PLAN.read_bytes()).hexdigest() == REG, "RM-11 registration")


class PairTracker:
    """Require two successive resolved O contacts after seeing strict H2."""

    def __init__(self) -> None:
        self.seen: set[b.Edge] = set()
        self.pending: set[b.Edge] = set()
        self.consumed: dict[b.Edge, int] = {}
        self.entry: set[b.Edge] = set()
        self.strict: set[b.Edge] = set()

    def observe(self, k: int, species: tuple[int, ...], bonds: tuple[b.Edge, ...]) -> None:
        degree = Counter(i for edge in bonds for i in edge)
        self.strict = {
            (i, j) for i, j in bonds
            if species[i] == species[j] == b.H and degree[i] == degree[j] == 1
        }
        if k == 0:
            self.entry = self.strict.copy()
        self.seen |= self.strict
        to_o = {i if species[i] == b.H else j for i, j in bonds if species[i] != species[j]}
        current = {e for e in self.seen.difference(bonds) if e[0] in to_o or e[1] in to_o}
        for e in self.pending & current:
            self.consumed.setdefault(e, k)
        self.pending = current

    def report(self) -> Row:
        return dict(
            exposed=len(self.seen), consumed=len(self.consumed), entry=len(self.entry),
            consumed_at=[[i, j, self.consumed[i, j]] for i, j in sorted(self.consumed)],
            entry_consumed=sorted(self.entry.intersection(self.consumed)),
            strict_again_at_end=sorted(self.strict.intersection(self.consumed)),
        )
