#!/usr/bin/env python3
"""Mutation matrix for checkpoint validation (forced_ledger.validate_checkpoint, SPEC_CORE_LEDGER section 11).

The verify command replays from genesis and never starts from a checkpoint, so the file of tampered chains says
nothing about these checks. This script removes one check at a time from a copy of forced_ledger.py (loaded as a
module from a temporary directory) and offers each broken copy a set of forged checkpoints. The unbroken function
must accept the honest checkpoint and refuse every forgery; a fault is caught when its broken copy accepts a
forgery. Faults first written by Grok (review of pull request 64); the harness is rewritten here so that the
unbroken function is checked too. Exit status 1 on a survivor that is not listed with its reason.

    PYTHONPATH=src python experiments/checkpoint_mutation_matrix.py
"""

from __future__ import annotations

import importlib.util
import sys
import tempfile
from dataclasses import replace
from pathlib import Path
from types import ModuleType

import simtheory.forced_ledger as real
import simtheory.ledger as L
from simtheory.contracts import lattice_gas as lg

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "src" / "simtheory" / "forced_ledger.py"
SEED = bytes.fromhex("00" * 31 + "2a")
W, HGT, A, D, K, THR = 10, 8, 1, 4, 0, 1288490189
WALLS = frozenset((q, r) for q in range(W) for r in (0, HGT - 1))
_HIST = ("if cur.ruleset != RULESET_FHP1_FORCED_V1 or (cur.force_dir, cur.force_threshold) != "
         "(g.force_dir, g.force_threshold):")

# (id, the check that is removed, exact old text occurring once, new text)
MUTANTS = [
    ("CP1", "the history ends at the trusted parent hash",
     "if type(trusted_parent_hash) is not bytes or parent.hash() != trusted_parent_hash:",
     "if type(trusted_parent_hash) is not bytes:"),
    ("CP2", "every header of the history is ruleset 3", _HIST,
     "if (cur.force_dir, cur.force_threshold) != (g.force_dir, g.force_threshold):"),
    ("CP3", "every header keeps the genesis force direction", _HIST,
     "if cur.ruleset != RULESET_FHP1_FORCED_V1 or cur.force_threshold != g.force_threshold:"),
    ("CP4", "every header keeps the genesis force threshold", _HIST,
     "if cur.ruleset != RULESET_FHP1_FORCED_V1 or cur.force_dir != g.force_dir:"),
    ("CP5", "the offered state has the parent's state root",
     "if L.state_root(parent_world) != parent.state_root:", "if False:"),
    ("CP6", "the offered state has the parent's mass",
     "if (m, (p1, p2)) != (parent.mass, parent.momentum):", "if (p1, p2) != parent.momentum:"),
    ("CP7", "the offered state has the parent's momentum",
     "if (m, (p1, p2)) != (parent.mass, parent.momentum):", "if m != parent.mass:"),
    ("CP8", "the header history is hash-linked with consecutive heights",
     "if cur.parent_hash != prev.hash() or cur.height != prev.height + 1:", "if False:"),
    ("CP9", "the first header commits the seed and parameters",
     "if g.parent_hash != genesis_params_hash(seed, width, height, a, d, g.force_dir, g.force_threshold, obstacles):",
     "if False:"),
]

# Faults no forged checkpoint can expose, with the reason.
KNOWN_SURVIVORS = {
    "CP6": "redundant by construction: the state root commits every cell, so a state with the parent's root has the "
           "parent's totals unless the parent header itself is inconsistent, and such a header is refused by the "
           "transition check that follows (it recomputes the cumulative books from the parent).",
    "CP7": "as CP6, for momentum.",
}


def load(old: str, new: str, tmp: Path, name: str) -> ModuleType:
    text = SRC.read_text()
    assert text.count(old) == 1, f"site not unique or missing: {old[:60]!r}"
    path = tmp / f"{name}.py"
    path.write_text(text.replace(old, new))
    spec = importlib.util.spec_from_file_location(name, path)
    assert spec and spec.loader
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


def rechain(blocks: list) -> list:
    out = list(blocks)
    for n in range(1, len(out)):
        out[n] = replace(out[n], parent_hash=out[n - 1].hash())
    return out


def cases(mod: ModuleType = real) -> dict[str, tuple]:
    """name -> (parent state, header history, next block, trusted hash). "honest" must pass, the rest must not.
    Built with the classes of `mod`, because a block of one module copy never equals a block of another."""
    chain = mod.ForcedChain.start(SEED, W, HGT, A, D, K, THR, WALLS)
    for _ in range(6):
        chain.advance()
    world = L.genesis_world(SEED, W, HGT, A, D, WALLS)
    for parent, blk in zip(chain.blocks[:5], chain.blocks[1:6]):
        world = mod.validate(world, parent, blk, SEED)
    hist, blk = chain.blocks[:6], chain.blocks[6]

    def with_history(h: list) -> tuple:
        # the forger also controls what the victim trusts: the anchor is the forged history's own tip
        h = rechain(h)
        return world, h, replace(blk, parent_hash=h[-1].hash()), h[-1].hash()

    def with_parent(parent_change, w: L.World = world) -> tuple:
        h = list(hist)
        h[-1] = parent_change(h[-1])
        _, nxt, di, fired = mod.step(w, SEED, hist[-1].height, K, THR)
        return w, h, mod.block_for(nxt, h[-1], di, fired, K, THR), h[-1].hash()

    def edit(i: int, **kw) -> list:
        h = list(hist)
        h[i] = replace(h[i], **kw)
        return h

    swapped = world.copy()
    c = swapped.cells
    i = next(i for i in range(len(c) - 1) if c[i] != c[i + 1] and not (c[i] | c[i + 1]) & lg.OBSTACLE
             and L.totals(_swap(world, i)) == L.totals(world))
    swapped = _swap(world, i)
    unlinked = list(hist)
    unlinked[2] = replace(unlinked[2], mass=unlinked[2].mass + 1)  # not rechained: header 3 no longer points at it
    other_seed = list(hist)
    other_seed[0] = replace(other_seed[0], parent_hash=bytes(32))
    return {
        "honest": (world, hist, blk, hist[-1].hash()),
        "wrong-anchor": (world, hist, blk, bytes(32)),
        "history-ruleset": with_history(edit(2, ruleset=1)),
        "history-direction": with_history(edit(2, force_dir=1)),
        "history-threshold": with_history(edit(2, force_threshold=THR + 1)),
        "swapped-state": with_parent(lambda b: b, swapped),
        "parent-mass": with_parent(lambda b: replace(b, mass=b.mass + 1)),
        "parent-momentum": with_parent(lambda b: replace(b, momentum=(b.momentum[0] + 1, b.momentum[1]))),
        "history-unlinked": (world, unlinked, blk, hist[-1].hash()),
        "genesis-commitment": with_history(other_seed),
    }


def _swap(world: L.World, i: int) -> L.World:
    w = world.copy()
    w.cells[i], w.cells[i + 1] = w.cells[i + 1], w.cells[i]
    return w


def accepts(mod: ModuleType, case: tuple) -> bool:
    world, hist, blk, anchor = case
    try:
        mod.validate_checkpoint(world, hist, blk, SEED, W, HGT, A, D, WALLS, trusted_parent_hash=anchor)
        return True
    except L.InvalidBlock:
        return False


def run() -> dict:
    cs = cases()
    forged = [n for n in cs if n != "honest"]
    assert accepts(real, cs["honest"]), "the unbroken function refuses the honest checkpoint"
    wrongly = [n for n in forged if accepts(real, cs[n])]
    assert not wrongly, f"the unbroken function accepts forgeries {wrongly}"
    rows = []
    with tempfile.TemporaryDirectory() as tmp:
        for mid, rule, old, new in MUTANTS:
            mod = load(old, new, Path(tmp), f"forced_ledger_{mid}")
            mc = cases(mod)
            assert accepts(mod, mc["honest"]), f"{mid} refuses the honest checkpoint"
            rows.append({"id": mid, "rule": rule, "accepts": [n for n in forged if accepts(mod, mc[n])]})
    return {"forgeries": forged, "rows": rows}


def table(result: dict) -> str:
    out = ["| Fault | Check removed | Forged checkpoints the broken copy accepts |", "|---|---|---|"]
    for r in result["rows"]:
        out.append(f"| {r['id']} | {r['rule']} | {', '.join(r['accepts']) or 'none (survives)'} |")
    return "\n".join(out)


def main() -> int:
    result = run()
    print(table(result))
    survivors = [r["id"] for r in result["rows"] if not r["accepts"]]
    print(f"\n{len(result['forgeries'])} forged checkpoints, all refused by the unbroken function; "
          f"{len(result['rows'])} faults, {len(result['rows']) - len(survivors)} caught, survive: {survivors}")
    return 1 if set(survivors) != set(KNOWN_SURVIVORS) else 0


if __name__ == "__main__":
    sys.exit(main())
