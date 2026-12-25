"""Exact, cell-by-cell checks against the scalar LatticeEM rules."""

from __future__ import annotations

import random

import pytest

from simtheory.contracts import lattice_em as em
from simtheory.em_cone import Checkpoint, EMCone, Stats

RULES = (em.RULESET_LATTICE_EM_V0, em.RULESET_PLASMA)
Cell = tuple[int, int]


def _owner(s: em.EMState, c: Cell) -> tuple[int, ...]:
    x, y = c
    return tuple(g[y][x] for g in s.grids())


def _random_state(w: int, h: int, ruleset: int, seed: int) -> em.EMState:
    rng = random.Random(seed)
    s = em.EMState.vacuum(w, h, ruleset)
    s.tick = 37
    for y in range(h):
        for x in range(w):
            for g in (s.ex, s.ey, s.bz):
                g[y][x] = rng.randint(-19, 19)
            s.neg[y][x] = rng.randrange(9)
            s.pos[y][x] = rng.randrange(9)
            if ruleset == em.RULESET_PLASMA:
                s.pos[y][x] = rng.choice((0, 1, em.MASS // 3, em.MASS // 2, em.MASS))
    if ruleset == em.RULESET_PLASMA:
        s.pos[0][:3] = [0, em.MASS, em.MASS // 2]  # closed face and a conducting face
        for y in range(h):
            for x in range(w):
                nx, ny = s.link_densities(x, y)
                s.px[y][x] = rng.randint(-24, 24) if nx else 0
                s.py[y][x] = rng.randint(-24, 24) if ny else 0
        s.px[0][1] = 3
    return s


@pytest.mark.parametrize("ruleset", RULES)
@pytest.mark.parametrize(("w", "h"), [(3, 3), (3, 11), (17, 5), (16, 16), (31, 23)])
@pytest.mark.parametrize("seed", range(20261225, 20261229))
def test_registered_differential(w: int, h: int, ruleset: int, seed: int) -> None:
    s = _random_state(w, h, ruleset, seed)
    original = s.copy()
    cone = EMCone(s)
    box = s.copy()
    region = [(0, 0), (-1, 0), (0, -1), (w, h), (w // 2, h // 2)]
    keys = {(x % w, y % h) for x, y in region}
    for delay in range(7):
        if delay:
            box = box.step()
        assert box.token_totals() == original.token_totals()
        assert box.gauss_residuals() == original.gauss_residuals()
        got = cone.render(iter(region), s.tick + delay)
        assert got == {c: _owner(box, c) for c in keys}
        assert all(type(v) is int for owner in got.values() for v in owner)
    entire = [(x, y) for y in range(h) for x in range(w)]
    assert cone.render(entire, box.tick) == {c: _owner(box, c) for c in entire}
    assert s == original


@pytest.mark.parametrize("ruleset", RULES)
def test_radius_one_fails_even_with_diagonals(ruleset: int) -> None:
    a = em.EMState.vacuum(7, 5, ruleset)
    if ruleset == em.RULESET_LATTICE_EM_V0:
        q = (2, 0)
        for row in a.ex:
            row[:] = [-2] + [2] * 6
        a.pos[0][1] = 1
        b = a.copy()
        b.ex[0][0] = -3  # breaks the +x/-x tie one site west of q
    else:
        q = (0, 0)
        for row in a.pos + a.neg:
            row[:] = [2] * 7
        a.px[0][:2] = [-em.MASS, em.MASS]
        b = a.copy()
        b.pos[0][2] = b.neg[0][2] = 1  # +x now leaves one electron for -x

    # Deliberately insufficient renderer. Read b only inside the raw 3x3,
    # complete its exterior with a, then use the exact full update.
    truncated = a.copy()
    for dx in (-1, 0, 1):
        for dy in (-1, 0, 1):
            x, y = (q[0] + dx) % a.width, (q[1] + dy) % a.height
            for g, f in zip(truncated.grids(), b.grids(), strict=True):
                g[y][x] = f[y][x]
    assert truncated == a and a != b
    first, second = _owner(a.step(), q), _owner(b.step(), q)
    if ruleset == em.RULESET_LATTICE_EM_V0:
        assert (first[3], second[3]) == (1, 0)
    else:
        assert (first[4], first[0]) == (2, 0)
        assert (second[4], second[0]) == (3, -1)
    assert _owner(truncated.step(), q) != second
    assert EMCone(a).render([q], 1) == {q: first}
    assert EMCone(b).render([q], 1) == {q: second}


@pytest.mark.parametrize("ruleset", RULES)
def test_wide_intermediate_with_representable_result(ruleset: int) -> None:
    s = em.EMState.vacuum(8, 5, ruleset)
    if ruleset == em.RULESET_LATTICE_EM_V0:
        v = 1 << 62
        for row in s.ey:
            row[:] = [v, -v] * 4  # positive curl reaches 2**63
    else:
        s.pos[0][0] = s.pos[0][7] = em.MASS
        s.neg[0][7] = 5
        s.px[0][7] = 1 << 40  # N*p = 2**72, grant only five across seam
    q = [(0, 0), (7, 0)]
    box = s.step()
    assert EMCone(s).render(q, 1) == {c: _owner(box, c) for c in q}


@pytest.mark.parametrize("ruleset", RULES)
def test_exact_footprint_and_overlap(ruleset: int) -> None:
    w, h = 23, 13
    s = _random_state(w, h, ruleset, 20261225)
    box = s.step().step().step()
    reads: set[Cell] = set()
    allowed: set[Cell] = set()

    def read(x: int, y: int) -> tuple[int, ...]:
        assert (x, y) in allowed and (x, y) not in reads
        reads.add((x, y))
        return _owner(s, (x, y))

    cone = EMCone(Checkpoint(w, h, s.tick, ruleset, read))
    seen: list[set[Cell]] = [set() for _ in range(4)]
    for q in ({(0, 0)}, {(1, 0), (12, 7)}, {(0, 0), (1, 0)}):
        def distance(x: int, y: int, region: set[Cell] = q) -> int:
            return min(min(abs(x - a), w - abs(x - a)) + min(abs(y - b), h - abs(y - b))
                       for a, b in region)

        want = [{(x, y) for x in range(w) for y in range(h) if distance(x, y) <= r}
                for r in (6, 4, 2, 0)]
        assert cone.cone(q, box.tick) == want
        assert reads == seen[0]  # geometry alone never reads a value
        allowed.update(want[0])
        assert cone.render(q, box.tick) == {c: _owner(box, c) for c in q}
        assert reads == allowed
        sizes = tuple(len(layer - cached) for layer, cached in zip(want, seen, strict=True))
        assert cone.stats.layer_sizes == sizes
        assert cone.stats.cells_computed == sum(sizes[1:])
        assert cone.stats.checkpoint_cells == sizes[0]
        for cached, layer in zip(seen, want, strict=True):
            cached.update(layer)
    assert cone.stats == Stats(layer_sizes=(0, 0, 0, 0))
    cone.clear()
    reads.clear()
    assert cone.render([(0, 0)], s.tick) == {(0, 0): _owner(s, (0, 0))}
    assert reads == {(0, 0)}


@pytest.mark.parametrize("ruleset", RULES)
def test_no_box_allocation_or_remote_read(ruleset: int) -> None:
    w, h = 10**9 + 7, 10**9 + 9
    vacuum = (0,) * (7 if ruleset == em.RULESET_PLASMA else 5)
    reads: set[Cell] = set()

    def read(x: int, y: int) -> tuple[int, ...]:
        assert 0 <= x < w and 0 <= y < h
        assert min(x, w - x) + min(y, h - y) <= 8 and (x, y) not in reads
        reads.add((x, y))
        return vacuum

    cone = EMCone(Checkpoint(w, h, 0, ruleset, read))
    assert cone.render([], 4) == {} and not reads
    assert cone.render([(0, 0), (-w, h)], 4) == {(0, 0): vacuum}
    assert len(reads) == 145
    assert cone.stats == Stats(145, 140, 204, 184, (145, 85, 41, 13, 1))


def test_wrap_and_full_box_saturation() -> None:
    s = em.EMState.vacuum(16, 16)
    cone = EMCone(s)
    cone.render([(0, 0)], 9)
    assert cone.stats.layer_sizes == (256, 256, 251, 231, 195, 143, 85, 41, 13, 1)
    assert cone.stats.cells_computed == 960 + 256
    cone.clear()
    cone.render(((x, y) for x in range(16) for y in range(16)), 4)
    assert cone.stats == Stats(256, 1024, 1024, 1024, (256,) * 5)


@pytest.mark.parametrize("ruleset", RULES)
def test_checked_local_domain(ruleset: int) -> None:
    s = em.EMState.vacuum(7, 5, ruleset)
    s.tick = 4
    q = [(0, 0)]
    cone = EMCone(s)
    for tick in (3, True, 1 << 64):
        with pytest.raises(ValueError):
            cone.render(q, tick)
    with pytest.raises(TypeError):
        cone.render([(True, 0)], 4)
    bad = s.copy()
    bad.neg[0][0] = -1
    with pytest.raises(ValueError):
        EMCone(bad).render(q, 4)
    bad.neg[0][0] = True
    with pytest.raises(TypeError):
        EMCone(bad).render(q, 4)
    if ruleset == em.RULESET_PLASMA:
        bad = s.copy()
        bad.pos[0][0] = bad.px[0][0] = 1  # vacuum at the other endpoint
        with pytest.raises(ValueError, match="inactive"):
            EMCone(bad).render(q, 5)

    high = s.copy()
    for row in high.ex:
        row[:] = [(1 << 63) - 1] * high.width
    high.bz[0][0] = 1
    with pytest.raises(OverflowError):
        high.step()
    cone = EMCone(high)
    with pytest.raises(OverflowError):
        cone.render(q, 5)
    assert cone.stats == Stats()
