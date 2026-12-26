"""VB-1 differential checks against the full scalar coupled contract."""

from __future__ import annotations

import random
from dataclasses import replace

import pytest

from simtheory.contracts.coupled_block import CoupledBlock
from simtheory.contracts.lattice_em import MASS, RULESET_PLASMA, EMState
from simtheory.contracts.quantum_walk import ZERO, GInt
from simtheory.contracts.quantum_walk_gauge import EMPTY, Coin, Grid, Layer, Links, Route, Site
from simtheory.coupled_cone import Checkpoint, CoupledCone, Owner, Stats, Step
from simtheory.em_cone import Checkpoint as EMCheckpoint


def _check_projection(
    start: CoupledBlock, steps: list[tuple[Layer, Grid | None]], box: CoupledBlock, region: list[Site],
) -> dict[Site, Owner]:
    em, walk = box.em, box.walk
    keys = {(x % em.width, y % em.height) for x, y in region}
    want = {(x, y): Owner(tuple(g[y][x] for g in em.grids()), walk.links.ax[y][x],
                          walk.links.ay[y][x], walk.cells.get((x, y), EMPTY)) for x, y in keys}
    got = CoupledCone(start, steps).render(iter(region), em.tick)
    assert got == want
    for v in got.values():
        assert all(type(n) is int for n in (*v.em, v.ax, v.ay, *[n for z in v.coin for n in z]))
    return got


def _alternating(w: int, h: int) -> tuple[EMState, Links]:
    em = EMState.vacuum(w, h, RULESET_PLASMA)
    for y in range(h):
        sign = (-1) ** y
        em.ex[y], em.bz[y] = [8 * sign] * w, [2 * sign] * w
        em.pos[y], em.neg[y] = [MASS] * w, [MASS] * w
    return em, Links(((1,) * w, (3,) * w) * (h // 2), ((0,) * w,) * h)


@pytest.mark.parametrize("seed", range(25001, 25009))
@pytest.mark.parametrize("q", (1, -1, 0, 2, -(1 << 63), (1 << 63) - 1))
def test_registered_random_pair(seed: int, q: int) -> None:
    rng = random.Random(seed)
    w, h = ((5, 4), (7, 6), (13, 10), (23, 14))[(seed - 25001) % 4]
    all_sites = [(x, y) for y in range(h) for x in range(w)]
    query = [(0, 0), (w, -h), (-1, 0), (0, -1), (w // 2, h // 2)]
    em, links = _alternating(w, h)
    # At full density, while stock suffices, Faraday loses at most one
    # factor of four per tick. Preserve the alternating mode's link curl.
    for g in (em.ex, em.ey, em.bz, em.px, em.py):
        for x, y in all_sites:
            g[y][x] += rng.randint(-2, 2) * 4**5

    def amplitude() -> GInt:
        return rng.randint(-2, 2), rng.randint(-2, 2)

    def route() -> Route:
        a, b, c, d = rng.sample(range(4), 4)
        return a, b, c, d

    cells: dict[Site, Coin] = {p: (amplitude(), amplitude(), amplitude(), amplitude())
                               for p in all_sites if rng.randrange(3) == 0}
    chi = [tuple(tuple(rng.randrange(4) for x in range(w)) for y in range(h)) for _ in range(6)]
    plain = CoupledBlock.start(em, cells, q, links=links)
    changed = CoupledBlock(em, plain.walk.gauge(chi[0]))
    base_steps: list[tuple[Layer, Grid | None]] = []
    gauge_steps: list[tuple[Layer, Grid | None]] = []
    histories = (([plain], base_steps), ([changed], gauge_steps))
    for t in range(6):
        if t:
            layer = Layer(t in (1, 3, 4), {p: route() for p in all_sites})
            delta = tuple(tuple((chi[t][y][x] - chi[t - 1][y][x]) % 4 for x in range(w)) for y in range(h))
            base_steps.append((layer, None))
            gauge_steps.append((layer, delta))
            for boxes, steps in histories:
                boxes.append(boxes[-1].step(*steps[-1]))
        a, b = histories[0][0][t], histories[1][0][t]
        assert b.em == a.em
        assert b.walk == a.walk.gauge(chi[t])
        for boxes, steps in histories:
            _check_projection(boxes[0], steps, boxes[t], query)
            if t >= 2:
                _check_projection(boxes[2], steps[2:], boxes[t], query)
            if t == 5:
                _check_projection(boxes[2], steps[2:], boxes[t], all_sites)


def test_ua_meeting() -> None:
    em, links = _alternating(4, 4)
    start = CoupledBlock.start(em, {(0, 0): ((1, 0), ZERO, ZERO, ZERO)}, links=links)
    split = Layer(mix=True)
    turn = Layer(routes={(1, 0): (1, 0, 2, 3), (0, 1): (1, 0, 2, 3)})
    for temporal, s in ((None, 1), (((0, 3, 2, 1),) * 4, -1)):
        box = start.step(split, temporal).step(turn, temporal)
        got = _check_projection(start, [(split, temporal), (turn, temporal)], box, [(1, 1)])
        assert got[1, 1].coin == ((s, 0), (0, -s), ZERO, ZERO)


def test_mixed_conducting_and_insulating_edges() -> None:
    em = EMState.vacuum(7, 5, RULESET_PLASMA)
    sites = [(x, y) for y in range(5) for x in range(7)]
    for x, y in sites:
        em.pos[y][x] = MASS if x < 4 else 0
        em.neg[y][x] = 3
        em.ex[y][x], em.ey[y][x] = 4 * (x + y), 4 * (x - y)
    em.bz[1][2], em.bz[2][5] = 7, -7
    coin: Coin = ((1, 1), (0, -1), (2, 1), (-1, 0))
    start = CoupledBlock.start(em, dict.fromkeys(sites, coin), -1)
    temporal = tuple(tuple((y + x * y) % 4 for x in range(7)) for y in range(5))
    layer = Layer(mix=True)
    box = start.step(layer, temporal)
    assert box.em.neg != em.neg
    _check_projection(start, [(layer, temporal)], box, sites)


@pytest.mark.parametrize("q", [0, 1, -1, 2])
def test_only_the_required_inputs_are_read(q: int) -> None:
    # Four unmixed straight rays. Every callback rejects off-footprint
    # reads and duplicates. No box-shaped object exists in this test.
    size = 32
    diamond = {(x % size, y % size) for x in range(-8, 9) for y in range(-8, 9) if abs(x) + abs(y) <= 8}
    rays = {(28, 0, 0), (0, 28, 1), (4, 0, 2), (0, 4, 3)}
    edges = {(0, 0, 0), (0, 0, 1)}
    if q:
        edges = {(x % size, 0, 0) for x in range(-4, 4)} | {(0, y % size, 1) for y in range(-4, 4)}
    phases = [{(0, 0), (1, 0), (0, 1)} for _ in range(4)]
    if q:
        phases = [{(k % size, 0) for k in range(-r, r + 1)} | {(0, k % size) for k in range(-r, r + 1)}
                  for r in (4, 3, 2, 1)]

    def field(x: int, y: int) -> tuple[int, ...]:
        diamond.remove((x, y))
        return (0,) * 7

    def link(x: int, y: int, axis: int) -> int:
        edges.remove((x, y, axis))
        return 0

    def channel(x: int, y: int, d: int) -> GInt:
        rays.remove((x, y, d))
        return 1, 0

    def temporal(t: int):
        def read(x: int, y: int) -> int:
            phases[t].remove((x, y))
            return 1
        return read

    cp = Checkpoint(EMCheckpoint(size, size, 7, RULESET_PLASMA, field), q, link, channel)
    steps: list[Step] = [(Layer(), temporal(t)) for t in range(4)]
    cone = CoupledCone(cp, steps)
    assert cone.render([], 11) == {} and cone.stats == Stats()
    assert cone.render([(0, 0), (-32, 32)], 11) == {(0, 0): Owner((0,) * 7, 0, 0, ((1, 0),) * 4)}
    assert not (diamond or edges or rays or any(phases))
    st = cone.stats
    assert st.em.layer_sizes == (145, 85, 41, 13, 1)
    assert (st.checkpoint_cells, st.em.cells_computed) == (145, 140)
    assert st.link_sizes == ((16, 16, 12, 8, 4) if q else (2,) * 5)
    assert st.channel_sizes == (4,) * 5
    assert st.link_updates == (40 if q else 8)
    assert st.channel_updates == 16
    assert st.temporal_reads == (44 if q else 12)
    assert st.checkpoint_words == 7 * 145 + (16 if q else 2) + 8


def test_reverse_seam_no_lift_or_box_copy(monkeypatch: pytest.MonkeyPatch) -> None:
    em = EMState.vacuum(5, 3, RULESET_PLASMA)
    em.ey = [[4] * 5 for _ in range(3)]
    start = CoupledBlock.start(em, {(0, 0): (ZERO, ZERO, ZERO, (1, 0))})
    expected = start.step(Layer())
    assert expected.walk.cells[0, 2][3] == (0, 1)

    def forbidden(*args: object) -> None:
        raise AssertionError("nonlocal operation")

    monkeypatch.setattr(EMState, "copy", forbidden)
    monkeypatch.setattr(EMState, "validate", forbidden)
    monkeypatch.setattr(CoupledBlock, "step", forbidden)
    monkeypatch.setattr(Links, "from_em", forbidden)
    cone = CoupledCone(start, [(Layer(), None)])
    v = cone.render([(0, -1)], 1)[0, 2]
    assert v.coin == expected.walk.cells[0, 2]
    assert v.ay == 3 and v.em == (0, 4, 0, 0, 0, 0, 0)


def test_failure_drops_partial_replay_and_bad_inputs_fail_locally() -> None:
    em, links = _alternating(4, 4)
    block = CoupledBlock.start(em, {(0, 0): ((1, 0), ZERO, ZERO, ZERO)}, links=links)
    cp = Checkpoint.from_block(block)
    steps: list[Step] = [(Layer(True), None)]
    query = [(0, 0)]
    cone = CoupledCone(cp, steps)
    assert cone.render(query, 0)[0, 0].coin == block.walk.cells[0, 0]
    for t in (-1, 2, True, 1 << 64):
        with pytest.raises(ValueError):
            cone.render(query, t)
    with pytest.raises(TypeError):
        cone.render([(True, 0)], 0)
    for bad in (replace(cp, charge=True), replace(cp, charge=1 << 63),
                replace(cp, em=replace(cp.em, ruleset=2))):
        with pytest.raises(ValueError):
            CoupledCone(bad, steps)
    for broken, error in (
        (replace(cp, read_link=lambda x, y, a: 4), ValueError),
        (replace(cp, read_channel=lambda x, y, d: (0, True)), TypeError),
        (replace(cp, read_channel=lambda x, y, d: (1 << 62, 0)), OverflowError),
        (replace(cp, em=replace(cp.em, read=lambda x, y: (1, 1, 0, 0, 0, 0, 0))), ValueError),
    ):
        with pytest.raises(error):
            CoupledCone(broken, steps).render(query, 1)

    attempts = 0

    def first_read_fails(x: int, y: int) -> int:
        nonlocal attempts
        attempts += 1
        return 5 if attempts == 1 else 0

    retry = CoupledCone(cp, [(Layer(), first_read_fails)])
    with pytest.raises(ValueError, match="Z4"):
        retry.render(query, 1)
    assert retry.stats == Stats() and retry.stats.checkpoint_words == 0
    assert retry.render(query, 1) == CoupledCone(block, [(Layer(), None)]).render(query, 1)
    assert retry.stats.checkpoint_cells == 11
