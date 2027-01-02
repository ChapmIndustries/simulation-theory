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
from simtheory.contracts.lattice_em import EMState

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


def repair_em(history: list[EMState], bad_tick_index: int, corrected: EMState,
              trusted: L.Block) -> tuple[list[EMState], RollbackReport]:
    """Repair cached states after one known error using a trusted replacement.

    The prefix is trusted and each stored descendant must have been computed
    honestly from the bad state. Independent later errors outside the cone
    can survive. Discard stale headers and verify any rebuilt chain by replay.
    Work counts output cells, excluding full snapshot copies and audits.
    """
    from simtheory import em_ledger as EL
    from simtheory import em_pos as EP

    if type(bad_tick_index) is not int or not 0 <= bad_tick_index < len(history):
        raise ValueError("invalid bad tick index")
    if type(corrected) is not EMState:
        raise L.InvalidBlock("repair_em requires a 2D EM checkpoint")
    EL.validate_checkpoint(corrected, trusted)
    w, h = corrected.width, corrected.height
    old = history[bad_tick_index]
    EL.validated_root(old)
    if (old.ruleset, old.width, old.height, old.tick) != (corrected.ruleset, w, h, corrected.tick):
        raise L.InvalidBlock("incompatible EM correction")
    out = history[:bad_tick_index] + [corrected.copy()]
    pairs = list(zip(corrected.grids(), old.grids(), strict=True))
    changed = {(x, y) for y in range(h) for x in range(w) if any(a[y][x] != b[y][x] for a, b in pairs)}
    rep = RollbackReport(changed_per_tick=[len(changed)])
    for stored in history[bad_tick_index + 1:]:
        parent = out[-1]
        EL.validated_root(stored)
        if (stored.ruleset, stored.width, stored.height, stored.tick) != (parent.ruleset, w, h, parent.tick + 1):
            raise L.InvalidBlock("nonconsecutive EM history")
        nxt = stored.copy()
        grids = nxt.grids()
        candidates = {((x + dx) % w, (y + dy) % h) for x, y in changed for dx, dy in EP.DIAMOND}
        changed = set()
        for x, y in candidates:
            values = EP.recompute_cell(parent, (x, y))
            for grid, value in zip(grids, values, strict=True):
                if grid[y][x] != value:
                    grid[y][x] = value
                    changed.add((x, y))
        EL.audit_transition(parent, nxt)
        out.append(nxt)
        rep.cells_recomputed += len(candidates)
        rep.changed_per_tick.append(len(changed))
        rep.box_replay_cells += w * h
    return out, rep
