"""Local EM3D replay against the box, and its geometric and arithmetic boundaries."""

from __future__ import annotations

import random
from dataclasses import replace
from itertools import product

import pytest

from simtheory.contracts.lattice_em_3d import LAWS_3D, RULESET_LATTICE_EM_3D, EMState3D
from simtheory.em_cone import Cell3D, Checkpoint3D, EMCone3D, Stats, Values


def _owner(s: EMState3D, c: Cell3D) -> Values:
    x, y, z = c
    return tuple(g[z][y][x] for g in s.grids())


@pytest.mark.parametrize(("w", "h", "d"), [(3, 5, 1), (5, 3, 2), (4, 6, 3), (11, 7, 9)])
@pytest.mark.parametrize("seed", [4901, 4902, 4903])
@pytest.mark.parametrize("law", LAWS_3D)
def test_against_box(w: int, h: int, d: int, seed: int, law: int) -> None:
    """Check non-square cross sections, aliases, ties, both signs and all components."""
    rng = random.Random(seed)
    s = EMState3D.vacuum(w, h, d, law)
    s.tick = 23
    cells = list(product(range(w), range(h), range(d)))
    for x, y, z in cells:
        for i, g in enumerate(s.grids()):
            g[z][y][x] = rng.randrange(-10, 11) if i < 6 else rng.randrange(4)
    box = s.copy()
    cone = EMCone3D(s)
    region = [(0, 0, 0), (w, h, d), (-1, -1, -1), (2, 1, -d), (0, 0, 1)]
    keys = {(x % w, y % h, z % d) for x, y, z in region}
    for delay in range(5):
        if delay:
            box = box.step()
        assert cone.render(iter(region), box.tick) == {c: _owner(box, c) for c in keys}
    assert cone.render(cells, box.tick) == {c: _owner(box, c) for c in cells}
    assert cone.render(keys, s.tick) == {c: _owner(s, c) for c in keys}


def test_radius_two_is_necessary_along_z() -> None:
    a = EMState3D.vacuum(5, 5, 7)
    a.pos[1][0][0] = 1
    a.ez[1][0][0] = 2
    a.ez[0][0][0] = -2
    b = a.copy()
    b.ez[0][0][0] = -3  # -z now beats +z at the donor one cell behind q
    q = (0, 0, 2)
    for x, y, z in product((-1, 0, 1), repeat=3):
        c = (x, y, z + 2)
        assert _owner(a, c) == _owner(b, c)  # even the 26-neighbour box agrees
    for s, arrival in ((a, 1), (b, 0)):
        got = EMCone3D(s).render([q], 1)[q]
        assert got == _owner(s.step(), q)
        assert got[6] == arrival


@pytest.mark.parametrize("law", LAWS_3D)
def test_lazy_footprint_cache_and_overlap(law: int) -> None:
    """A virtual torus too large to allocate. Refuse any read outside the cold footprint."""
    w, h, d = 10**9 + 7, 10**9 + 9, 10**9 + 11
    allowed: set[Cell3D] = set()
    reads: set[Cell3D] = set()
    vacuum = (0,) * 8

    def read(x: int, y: int, z: int) -> Values:
        c = (x, y, z)
        assert c in allowed and c not in reads
        reads.add(c)
        return vacuum

    cone = EMCone3D(Checkpoint3D(w, h, d, 7, law, read))
    assert cone.render([], 10) == {} and not reads
    seen: list[set[Cell3D]] = [set() for _ in range(4)]
    for region in ({(0, 0, 0)}, {(1, 0, 0), (0, 0, 2)}, {(0, 0, 0), (1, 0, 0)}):
        want = [
            {((x + i) % w, (y + j) % h, (z + k) % d)
             for x, y, z in region
             for i, j, k in product(range(-r, r + 1), repeat=3)
             if abs(i) + abs(j) + abs(k) <= r}
            for r in (6, 4, 2, 0)
        ]
        assert cone.cone(region, 10) == want
        assert reads == allowed  # geometry is independent of the fields
        allowed.update(want[0])
        assert cone.render(region, 10) == dict.fromkeys(region, vacuum)
        assert reads == allowed
        sizes = tuple(len(l - old) for l, old in zip(want, seen, strict=True))
        assert cone.stats.layer_sizes == sizes
        assert cone.stats.checkpoint_cells == sizes[0]
        assert cone.stats.cells_computed == sum(sizes[1:])
        for old, new in zip(seen, want, strict=True):
            old.update(new)
    assert cone.stats == Stats(layer_sizes=(0, 0, 0, 0))
    cone.clear()
    reads.clear()
    assert cone.render([(w, -h, d)], 8) == {(0, 0, 0): vacuum}
    assert cone.stats == Stats(25, 1, 7, 4, (25, 1))


def test_local_overflow_and_wide_differences() -> None:
    s = EMState3D.vacuum(3, 3, 4)
    for z, slab in enumerate(s.ex):
        for row in slab:
            row[:] = [(-1) ** z * (1 << 62)] * s.width  # one signed difference reaches +2**63
    q = (0, 0, 1)
    assert EMCone3D(s).render([q], 1)[q] == _owner(s.step(), q)

    high = EMState3D.vacuum(9, 9, 9)
    for slab in high.ez:
        for row in slab:
            row[:] = [(1 << 63) - 1] * high.width
    high.by[1][0][0] = 1
    cone = EMCone3D(high)
    far = (4, 4, 4)
    assert cone.render([far], 1)[far] == _owner(high, far)  # does not certify the block
    with pytest.raises(OverflowError):
        cone.render([q], 1)
    assert cone.stats == Stats()
    cone.render([far], 1)
    assert cone.stats.checkpoint_cells == 25  # failed replay cleared all cached layers


@pytest.mark.parametrize("law", LAWS_3D)
def test_adjacent_face_overflow_is_local(law: int) -> None:
    s = EMState3D.vacuum(5, 5, 5, law)
    s.by[0][0][-1] = (1 << 63) - 1
    s.ex[1][0][-1] = -4
    # By of the west face becomes +2**63. Ez at the target would still fit.
    with pytest.raises(OverflowError):
        EMCone3D(s).render([(0, 0, 0)], 1)


def test_local_validation() -> None:
    s = EMState3D.vacuum(5, 4, 3)
    s.tick = 4
    cp = Checkpoint3D.from_state(s)
    assert cp.ruleset == RULESET_LATTICE_EM_3D
    for bad in (replace(cp, depth=0), replace(cp, width=True), replace(cp, tick=1 << 63), replace(cp, ruleset=2)):
        with pytest.raises(ValueError):
            EMCone3D(bad)
    q = [(0, 0, 0)]
    cone = EMCone3D(cp)
    for tick in (True, 3, 1 << 63):
        with pytest.raises(ValueError):
            cone.render(q, tick)
    with pytest.raises(TypeError):
        cone.render([(0, 0, True)], 4)
    with pytest.raises(ValueError, match="layout"):
        EMCone3D(replace(cp, read=lambda x, y, z: (0,) * 7)).render(q, 4)
    s.neg[0][0][0] = True
    with pytest.raises(TypeError):
        cone.render(q, 4)
    s.neg[0][0][0] = -1
    with pytest.raises(ValueError, match="negative"):
        cone.render(q, 4)


@pytest.mark.parametrize("law", LAWS_3D)
@pytest.mark.parametrize("slot", [6, 7], ids=["pos", "neg"])
def test_independent_token_counts(law: int, slot: int) -> None:
    # Exercise both validators separately. At the checkpoint tick the cone
    # only checks the requested owner, without stepping or validating a box.
    s = EMState3D.vacuum(3, 3, 2, law)
    q = (2, 1, 1)
    s.pos[1][1][2], s.neg[1][1][2] = 7, 11
    s.validate()
    assert EMCone3D(s).render([q], 0)[q][6:] == (7, 11)
    s.grids()[slot][1][1][2] = -1
    with pytest.raises(ValueError, match="negative token count"):
        s.validate()
    with pytest.raises(ValueError, match="negative token count"):
        EMCone3D(s).render([q], 0)
