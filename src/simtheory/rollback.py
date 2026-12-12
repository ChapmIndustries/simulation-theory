"""Rollback over the dependency graph: repair a history after a late-detected cheat.

When Proof of Simulation catches a bad region k ticks after it was accepted (the challenge window),
every later state that depended on it may be wrong. Re-running the whole box from the bad tick
is always correct but wasteful. Because physics is local, the cells that can differ form the
forward light cone of the bad cells, and in practice only the cells whose value actually changed
need to propagate: a cell is re-evaluated at tick t+1 only if one of its six sources or itself
changed at tick t. This module does exactly that and counts the work.

Correctness claim (tested): the repaired history equals a full honest replay, bit for bit.
"""

from __future__ import annotations

from dataclasses import dataclass, field

from simtheory import ledger as L
from simtheory.contracts import lattice_gas as lg

Cell = tuple[int, int]


@dataclass
class RollbackReport:
    cells_recomputed: int = 0      # cell updates done by the repair
    tie_hashes: int = 0            # tie-bit hashes done by the repair
    changed_per_tick: list[int] = field(default_factory=list)  # cells whose value changed, per tick
    box_replay_cells: int = 0      # what a whole-box replay would have cost (cell updates)


def _dependents(c: Cell, w: int, h: int) -> list[Cell]:
    """Cells whose next value reads c: c itself and the six cells c streams into."""
    q, r = c
    return [c] + [((q + dq) % w, (r + dr) % h) for dq, dr in lg.OFFSETS]


def repair(history: list[L.World], first_tick: int, seed: bytes, bad_tick_index: int,
           corrected: L.World) -> tuple[list[L.World], RollbackReport]:
    """Repair ``history`` after state ``history[bad_tick_index]`` is replaced by ``corrected``.

    ``history[i]`` is the accepted state at tick ``first_tick + i`` (``history[i + 1]`` was computed
    from ``history[i]`` with tie bits of tick ``first_tick + i``). Returns the repaired history (new
    World objects from ``bad_tick_index`` on) and the work done.
    """
    w, h = corrected.width, corrected.height
    out = list(history[:bad_tick_index]) + [corrected.copy()]
    rep = RollbackReport()
    changed = {(q, r) for r in range(h) for q in range(w)
               if corrected.get(q, r) != history[bad_tick_index].get(q, r)}
    rep.changed_per_tick.append(len(changed))
    for i in range(bad_tick_index, len(history) - 1):
        tick = first_tick + i
        parent = out[i]
        nxt = history[i + 1].copy()
        candidates: set[Cell] = set()
        for c in changed:
            candidates.update(_dependents(c, w, h))
        tie: dict[Cell, int] = {}
        new_changed = set()
        for q, r in candidates:
            nbs = []
            for dq, dr in lg.OFFSETS:
                s = ((q - dq) % w, (r - dr) % h)
                b = tie.get(s)
                if b is None:
                    b = tie[s] = lg.tie_bit(seed, tick, *s)
                nbs.append(lg.collide(parent.get(*s), b))
            v = lg.stream_into(nbs, parent.get(q, r))
            rep.cells_recomputed += 1
            if v != nxt.get(q, r):
                nxt.cells[nxt.idx(q, r)] = v
                new_changed.add((q, r))
        rep.tie_hashes += len(tie)
        # cells outside the candidate set keep their stored value: none of their inputs changed
        out.append(nxt)
        changed = new_changed
        rep.changed_per_tick.append(len(changed))
        rep.box_replay_cells += w * h
    return out, rep
