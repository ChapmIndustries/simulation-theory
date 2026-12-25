"""WA. Source-side flux vs. the field difference, plus an independent byte codec."""

import hashlib
import random

import pytest

from simtheory.contracts.backreaction import BackreactingBlock
from simtheory.contracts.coupled_block import CoupledBlock
from simtheory.contracts.lattice_em import MASS, RULESET_PLASMA, EMState
from simtheory.contracts.quantum_walk_gauge import EMPTY, Layer, Links


def _root(em, walk, units, background):
    """Assemble all three byte streams without production encoders or struct."""

    def signed(values):
        return b"".join(n.to_bytes(8, "little", signed=True) for n in values)

    def unsigned(values):
        return b"".join(n.to_bytes(8, "little") for n in values)

    def digest(data, domain):
        return hashlib.blake2b(data, digest_size=32, person=domain).digest()

    raw = unsigned((0x454D0002, em.width, em.height, em.tick))
    for grid in (em.ex, em.ey, em.bz, em.pos, em.neg, em.px, em.py):
        raw += signed(n for row in grid for n in row)
    joint = digest(raw, b"st-em-root") + signed((walk.charge,)) + unsigned((walk.t, walk.mixes, walk.n0))
    for y in range(em.height):
        for x in range(em.width):
            joint += bytes((walk.links.ax[y][x], walk.links.ay[y][x]))
            joint += signed(n for z in walk.cells.get((x, y), EMPTY) for n in z)
    data = digest(joint, b"st-coupled-v01") + signed((units,)) + signed(n for row in background for n in row)
    return digest(data, b"st-coupled-v02")


def _scatter(expected, cells, layer, scale):
    # Scatter each outgoing weight, without using any arrival data or the walk's
    # hop routine. Spatial and temporal phases cannot change a squared modulus.
    for (x, y), coin in cells.items():
        east, north, west, south = (scale * (a * a + b * b) for a, b in layer.coin((x, y), coin))
        expected.ex[y][x] -= east
        expected.ey[y][x] -= north
        expected.ex[y][x - 1] += west
        expected.ey[y - 1][x] += south


@pytest.mark.parametrize("index", range(64))
def test_random_flux_and_root(index):
    rng = random.Random(0x57410000 + index)
    w, h = ((5, 3), (3, 4), (6, 7), (4, 5))[index // 4 % 4]
    sites = [(x, y) for y in range(h) for x in range(w)]
    units = (-1 if index & 2 else 1) * 2 * rng.randint(1, 31)
    q = (1, -1, 2, -3)[index // 16]

    def z4():
        return tuple(tuple(rng.randrange(4) for _ in range(w)) for _ in range(h))

    links, temporal = Links(z4(), z4()), z4()
    em = EMState.vacuum(w, h, RULESET_PLASMA)
    # Start with a divergence-free E, then introduce a real charge pair on a seam.
    psi = z4()
    for x, y in sites:
        em.pos[y][x] = rng.choice((MASS, MASS // 2, MASS // 7))
        em.ex[y][x] = 4 * (psi[y][x] - psi[y - 1][x])
        em.ey[y][x] = 4 * (psi[y][x - 1] - psi[y][x])
        em.bz[y][x] = links.curl(x, y) + 4 * rng.randint(-7, 7)
    em.pos[0][0:3] = [0, 2, MASS]
    em.ex[-1][-1] += 4
    for x, y in sites:
        em.neg[y][x] = em.pos[y][x] - em.divergence(x, y)
        nx, ny = em.link_densities(x, y)
        em.px[y][x] = rng.randint(-27, 27) if nx else 0
        em.py[y][x] = rng.randint(-27, 27) if ny else 0
    # The donor has two electrons and requests ten east. Its west link is insulating.
    em.px[0][1] = 5 * MASS + em.ex[0][1]
    expected = em.step()
    assert expected.ex[0][1] - em.ex[0][1] - expected.bz[0][1] + expected.bz[-1][1] == 2

    # Distinct absolute real parts keep every sent channel nonzero, also after a mix.
    # Thus both ends contribute to every edge, including both periodic seams.
    cells = {p: tuple((r * rng.choice((-1, 1)), rng.randint(-4, 4)) for r in range(1, 5)) for p in sites}
    layer = Layer(bool(index & 1), {p: tuple(rng.sample(range(4), 4)) for p in sites})
    probe = CoupledBlock.start(em, cells, q, links=links).step(layer, temporal)
    assert probe.em == expected
    pin = tuple(tuple(-units * sum(a * a + b * b for a, b in cells[x, y]) for x in range(w)) for y in range(h))
    before = BackreactingBlock.start(em, cells, q, units=units, links=links)
    assert before.background == pin
    assert before.state_root() == _root(em, before.walk, units, pin)

    _scatter(expected, cells, layer, units // (2 if layer.mix else 1))
    after = before.step(layer, temporal)
    assert after.em == expected
    assert after.walk == probe.walk
    assert after.units == units and after.background == pin
    assert after.gauss_residuals() == [[0] * w for _ in range(h)]
    assert after.state_root() == _root(expected, probe.walk, units, pin)


def test_charge_scale_follows_three_mixes_and_a_routing_gap():
    em = EMState.vacuum(4, 3, RULESET_PLASMA)
    em.pos = [[MASS] * 4 for _ in range(3)]
    em.neg = [[MASS] * 4 for _ in range(3)]
    cells = {(0, 0): ((1, 2), (1, -1), (0, 2), (-1, 0)), (3, 2): ((0, 0), (2, 0), (0, 0), (0, 3))}
    wave = CoupledBlock.start(em, cells, -1).walk
    state = BackreactingBlock.start(em, cells, -1, units=-128)
    pin = state.background
    for mix, scale in ((True, -64), (True, -32), (False, -32), (True, -16)):
        layer = Layer(mix, {(0, 0): (2, 0, 3, 1), (3, 2): (1, 3, 0, 2)})
        probe = CoupledBlock(em, wave).step(layer)
        em = probe.em
        _scatter(em, wave.cells, layer, scale)
        wave = probe.walk
        state = state.step(layer)
        assert state.em == em and state.walk == wave
        assert state.state_root() == _root(em, wave, -128, pin)


def _reference_history(n, density, q, k, gauged):
    """Extend the separate flat v0.1 implementation on WA-1's bounded trajectories."""
    from dataclasses import replace

    from impl import coupled_block_ref as ref

    zeros = (0,) * (n * n)
    counts = (density,) * (n * n)
    em = ref.Plasma(n, n, zeros, zeros, zeros, counts, counts, zeros, zeros)
    sites = [(i % n, i // n) for i in range(n * n)]
    if n == 5:
        cells = [((0, 0), (0, 0), (2 * int(x == 0), 0), (int(y == 0), 0)) for x, y in sites]
    else:
        cells = {(4, 6): ((1, 0), (0, 0), (0, 0), (0, 0))}
    s = ref.Joint.start(em, cells, q)
    if gauged:
        s = s.gauge(tuple((x * y + x + 1) % 4 for x, y in sites))
    yield s
    for t in range(4 if n == 5 else 6):
        # Use the analytic difference of chi, independently of the runner's two slices.
        temporal = tuple((x + (2 * t + 1) * y) % 4 for x, y in sites) if gauged else zeros
        reverse = n == 5 and t == 1
        mix = n == 5 and t == 2
        routes = dict.fromkeys(range(n * n), (2, 3, 0, 1)) if reverse else {}
        predictor = s.step(mix, routes, temporal)
        ex, ey = list(predictor.em.ex), list(predictor.em.ey)
        scale = k // (2 if n == 5 and t >= 2 else 1)
        for i, channels in enumerate(s.cells):
            intensities = [a * a + b * b for a, b in channels]
            if mix:
                (a, b), (c, d), west, south = channels
                assert west == south == (0, 0)
                cross = 2 * (a * c + b * d)
                pair = intensities[0] + intensities[1]
                intensities[:2] = pair + cross, pair - cross
            east, north, west, south = intensities[2:] + intensities[:2] if reverse else intensities
            _, _, left, down = em.neighbours[i]
            ex[i] -= scale * east
            ey[i] -= scale * north
            ex[left] += scale * west
            ey[down] += scale * south
        s = replace(predictor, em=replace(predictor.em, ex=ex, ey=ey))
        yield s


def test_registered_histories_against_flat_reference():
    from experiments.walk_backreaction import Case

    def flatten(g):
        return tuple(x for row in g for x in row)

    rows = [(5, d, q, k) for d in (0, 2**32) for q in (1, -1) for k in (8 * q, 0)]
    rows += [(15, 0, 1, k) for k in (1024, 0)]
    count = 0
    for args in rows:
        for gauged in (False, True):
            observed = Case(*args).trace(gauged)
            for s, a in zip(_reference_history(*args, gauged), observed, strict=True):
                em, w = a.em, a.walk
                assert s.em.state_root() == em.state_root()
                assert s.state_root() == CoupledBlock(em, w).state_root()
                assert s.em.tick == w.t and s.mixes == w.mixes and s.charge == w.charge and s.n0 == w.n0
                for name in ("ex", "ey", "bz", "pos", "neg", "px", "py"):
                    assert getattr(s.em, name) == flatten(getattr(em, name))
                assert (s.ax, s.ay) == (flatten(w.links.ax), flatten(w.links.ay))
                assert s.cells == tuple(w.cells.get((i % em.width, i // em.width), EMPTY) for i in range(len(s.ax)))
                count += 1
    assert count == 108
