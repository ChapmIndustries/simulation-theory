"""Compare production with the frozen, contract-only v0.1 implementation."""

import hashlib
import random
from dataclasses import replace
from pathlib import Path

import pytest

from impl import lattice_em_3d_ref as ref
from simtheory import em_ledger as el
from simtheory import ledger
from simtheory.contracts.lattice_em_3d import EMState3D

LO, HI = -(1 << 63), (1 << 63) - 1
PIN = "c2105a38c7bb8eee02e860d6ed35783d1dceffd1b578178ddcfb9adf2120313e"


def oracle(s: EMState3D) -> ref.Box:
    # Independent snapshots and explicit mapping, even if production grids() changes.
    grids = tuple([[row[:] for row in plane] for plane in g]
                  for g in (s.ex, s.ey, s.ez, s.bx, s.by, s.bz, s.pos, s.neg))
    return ref.Box(s.width, s.height, s.depth, s.tick, grids, s.ruleset)


def compare(s: EMState3D, label: int) -> bytes:
    frozen = oracle(s)
    original = frozen.encode()
    assert frozen.root() == s.state_root(), label
    want = ref.advance(frozen)
    got = s.step()
    assert got.tick == want.tick and got.ruleset == want.ruleset, label
    assert oracle(got) == want, label
    root = want.root()
    assert got.state_root() == root, label
    assert frozen.encode() == oracle(s).encode() == original, label
    return root


def test_registered_differential() -> None:
    assert hashlib.sha256(Path(ref.__file__).read_bytes()).hexdigest() == PIN
    trace = hashlib.sha256()
    # Each depth sees both charged and vacuum, both odd and even cross sections.
    for i in range(2048):
        seed = 490000 + i
        rng = random.Random(seed)
        d = (1, 2, 3, 5)[(i // 2) % 4]
        w, h = ((3, 5), (4, 3), (5, 5), (5, 4))[(i // 8) % 4]
        s = EMState3D.vacuum(w, h, d)
        s.tick = rng.randrange(1 << 62)
        bound = (2, 7, 31, 1 << 57)[(i // 32) % 4]
        for n, grid in enumerate(s.grids()):
            for plane in grid:
                for row in plane:
                    if n < 6:
                        row[:] = [rng.randint(-bound, bound) for _ in row]
                    elif i % 2:
                        row[:] = [rng.randrange(4) for _ in row]
        if i % 2:
            s.pos[0][0][0] = s.neg[-1][-1][-1] = 1
        trace.update(compare(s, seed))
    print("v0.1 blocks=2048 charged=1024 vacuum=1024 successor_roots_sha256=" + trace.hexdigest())


@pytest.mark.parametrize("bound,sgn", [(LO, -1), (HI, 1)])
@pytest.mark.parametrize("case", ["B", "E", "stock", "tick"])
def test_overflow(case: str, bound: int, sgn: int) -> None:
    s = EMState3D.vacuum(3, 5, 2)
    if case == "B":
        s.bx[0][0][0], s.ez[0][0][0] = bound, 4 * sgn
    elif case == "E":
        for plane in s.ez:
            for row in plane:
                row[:] = [bound] * 3
        s.by[0][0][0] = sgn
    elif case == "stock":
        stock = s.pos if sgn > 0 else s.neg
        stock[0][0][0], stock[1][0][0], s.ez[0][0][0] = 1, HI, sgn * 2
    else:
        s.tick = HI
        s.ex[0][0][0] = sgn
    a = oracle(s)
    before = a.root()
    assert s.state_root() == before
    with pytest.raises(ValueError):
        ref.advance(a)
    with pytest.raises(OverflowError):
        s.step()
    assert a.root() == s.state_root() == before
    parent = replace(el.genesis(replace(s, tick=0)), height=s.tick, state_root=before)
    chain = el.Chain(s, [parent])
    with pytest.raises(ledger.InvalidBlock, match="transition"):
        chain.advance()
    assert chain.blocks == [parent] and chain.world.state_root() == before


def test_wide_and_aliases() -> None:
    for bound, sign, donor in ((HI, 1, 0), (LO, -1, 1)):
        s = EMState3D.vacuum(3, 5, 3)
        s.ez = [[[bound] * 3] * 5] * 3
        s.by[0][0][0], s.pos[donor][0][0] = sign, 1
        compare(s, bound)
    s = EMState3D.vacuum(3, 5, 3)
    for layer in s.ez:
        layer[0][0] = 2
    s.pos[0][0][0], s.pos[1][0][0], s.neg[1][0][0] = 1, HI, 1
    compare(s, HI + 1)


def test_oracle_examples_and_validation() -> None:
    s = EMState3D.vacuum(4, 3, 2)
    s.tick = 17
    values = iter([LO, *range(-95, 95), HI])
    for grid in s.grids():
        for plane in grid:
            for row in plane:
                row[:] = [next(values) for _ in row]
    a = oracle(s)
    assert a.root().hex() == "5d4afa86c31eadeae60a79061528377fb793333f2a8c64dc843517bee572069e"
    assert len(a.encode()) == 1576
    for bad in (replace(a, width=True), replace(a, ruleset=a.ruleset+1), replace(a, depth=1),
                replace(a, height=6), replace(a, width=5), replace(a, grids=a.grids[:-1])):
        with pytest.raises(ValueError):
            bad.root()
    for number, value in ((0, LO - 1), (1, HI + 1), (2, False), (6, -1)):
        b = oracle(s)
        b.grids[number][0][0][0] = value
        with pytest.raises(ValueError):
            b.root()
    s = EMState3D.vacuum(3, 4, 5)
    s.ex[0][0][0] = 8
    compare(s, 8)
    assert tuple(g[0][0][0] for g in ref.advance(oracle(s)).grids[:6]) == (0, 2, 2, 0, 2, -2)
    s = EMState3D.vacuum(3, 3, 1)
    s.ez[0][0][0], s.pos[0][0][0], s.neg[0][0][0] = 2, 1, 1
    compare(s, 2)
