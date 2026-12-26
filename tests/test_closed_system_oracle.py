"""XA. Dense edge-incidence oracle. No production step, grant, coin, curl, audit or codec."""

import hashlib
import random
from dataclasses import dataclass, replace
from fractions import Fraction

import pytest

from simtheory.contracts.closed_system import ClosedBlock
from simtheory.contracts.lattice_em import EMState
from simtheory.contracts.quantum_walk_gauge import Layer, Links

M = 1 << 32
Z = tuple[int, int]


class Graph:
    """For site i, edges 2i and 2i+1 point east and north."""

    def __init__(self, w, h):
        self.w, self.h = w, h
        self.sites = [(x, y) for y in range(h) for x in range(w)]
        self.head = [j for x, y in self.sites for j in (y * w + (x + 1) % w, ((y + 1) % h) * w + x)]
        self.faces = []
        self.hops = [[(-1, -1, 0)] * 4 for _ in self.sites]
        for i in range(w * h):
            r, u = self.head[2 * i : 2 * i + 2]
            self.faces.append(((2 * i, 1), (2 * r + 1, 1), (2 * u, -1), (2 * i + 1, -1)))
        for e, j in enumerate(self.head):
            i, a = divmod(e, 2)
            self.hops[i][a] = (e, j, 1)
            self.hops[j][a + 2] = (e, i, -1)

    def rows(self, seq):
        return tuple(tuple(seq[i : i + self.w]) for i in range(0, len(seq), self.w))


@dataclass
class Flat:
    e: list[int]
    b: list[int]
    ions: list[int]
    stock: list[int]
    p: list[int]
    a: list[int]
    waves: list[list[list[Z]]]
    units: int
    mixes: tuple[int, int] = (0, 0)
    work: tuple[int, int, int] = (0, 0, 0)
    t: int = 0

    def planes(self):
        return self.e[::2], self.e[1::2], self.b, self.ions, self.stock, self.p[::2], self.p[1::2]


def _weight(z):
    return z[0] ** 2 + z[1] ** 2


def _tick(g, s, layers, temporal, *, inspect_ties=False):
    b = [value - sum(sign * s.e[e] for e, sign in face) // 4 for value, face in zip(s.b, g.faces)]
    electric = s.e.copy()
    for value, face in zip(b, g.faces):
        for e, sign in face:
            electric[e] += sign * value

    # Allocate directed requests by priority, with independent old-stock budgets.
    n = [min(s.ions[e // 2], s.ions[j]) for e, j in enumerate(g.head)]
    p = [a - b0 if count else 0 for a, b0, count in zip(s.p, s.e, n)]
    requests = [round(Fraction(v * count, M)) for v, count in zip(p, n)]
    stock, flux = s.stock.copy(), [0] * len(p)
    for i, hops in enumerate(g.hops):
        remaining = s.stock[i]
        for e, j, sign in hops:
            grant = min(remaining, max(0, sign * requests[e]))
            remaining -= grant
            stock[i] -= grant
            stock[j] += grant
            flux[e] += sign * grant
            electric[e] += sign * grant
    if inspect_ties:
        # Site zero can spend only two tokens, one east and the last north.
        # The next two east links round +1/2 to zero and -3/2 to -2.
        assert requests[:5:2] == [1, 0, -2] and requests[1] == 4
        assert flux[:5:2] == [1, 0, -2] and flux[1] == 1

    # T(source) cancels the link gradient there. Apply only T(destination) and the bare oriented hop.
    base = [v - f // 4 for v, f in zip(s.a, s.e)]
    links = [(base[e] + temporal[j] - temporal[e // 2]) % 4 for e, j in enumerate(g.head)]
    mixes = s.mixes[0] + layers[0].mix, s.mixes[1] + layers[1].mix
    currents = [[0] * len(p) for _ in range(2)]
    waves = [[[(0, 0)] * 4 for _ in g.sites] for _ in range(2)]
    for k, q in enumerate((1, -1)):
        layer = layers[k]
        for i, coin in enumerate(s.waves[k]):
            sent = coin
            if layer.mix:
                sent = []
                for (x, y), (u, v) in (coin[:2], coin[2:]):
                    sent.extend([(x + u, y + v), (x - u, y - v)])
            for d, channel in enumerate(layer.routes.get(g.sites[i], range(4))):
                e, j, sign = g.hops[i][d]
                x, y = sent[channel]
                for _ in range(q * (sign * base[e] + temporal[j]) % 4):
                    x, y = -y, x
                waves[k][j][d] = (x, y)
                amount = sign * q * (s.units >> mixes[k]) * _weight(sent[channel])
                currents[k][e] += amount
                electric[e] -= amount

    mid = [x + y for x, y in zip(s.e, electric)]
    wp, wm, residual = s.work
    wp += M * sum(a * j for a, j in zip(mid, currents[0]))
    wm += M * sum(a * j for a, j in zip(mid, currents[1]))
    residual += sum(a * (c * v - M * f) for a, c, v, f in zip(mid, n, p, flux))
    return replace(
        s, e=electric, b=b, p=p, stock=stock, a=links, waves=waves, t=s.t + 1, mixes=mixes, work=(wp, wm, residual)
    )


def _raw(g, s):
    # Use the next virtual magnetic slice multiplied by four, including on a terminal state.
    u = M * sum(x * x for x in s.e)
    momentum = [0, 0]
    for b, face in zip(s.b, g.faces):
        u += M * b * (4 * b - sum(sign * s.e[e] for e, sign in face))
        for e, _ in face:
            momentum[1 - e % 2] += (4 if e % 2 else -4) * b * s.e[e]
    for e, j in enumerate(g.head):
        np = min(s.ions[e // 2], s.ions[j]) * s.p[e]
        u += np * (s.p[e] - s.e[e])
        momentum[e % 2] += 2 * np
    for wave, m in zip(s.waves, s.mixes):
        for c in wave:
            for d, z in enumerate(c):
                momentum[d % 2] += (2 if d < 2 else -2) * (s.units >> m) * _weight(z)
    return u, *momentum


def _root(g, s, n0, ledger):
    def digest(data, person):
        return hashlib.blake2b(data, digest_size=32, person=person).digest()

    def word(x):
        return x.to_bytes(8, "little", signed=x < 0)

    raw = b"".join(word(x) for x in (0x454D0002, g.w, g.h, s.t))
    raw += b"".join(word(v) for plane in s.planes() for v in plane)
    data = b""
    for q, m, wave in zip((1, -1), s.mixes, s.waves):
        body = digest(raw, b"st-em-root") + b"".join(word(x) for x in (q, s.t, m, n0))
        for i, c in enumerate(wave):
            body += bytes(s.a[2 * i : 2 * i + 2]) + b"".join(word(v) for z in c for v in z)
        data += digest(body, b"st-coupled-v01")
    data += word(s.units)
    for v in ledger:
        mag = abs(v).to_bytes((abs(v).bit_length() + 7) // 8, "little")
        data += bytes([int(v < 0)]) + word(len(mag)) + mag
    return digest(data, b"st-coupled-v03")


def _check(g, s, block, origin, n0):
    em = block.em
    assert (em.width, em.height, em.tick, em.ruleset, block.units) == (g.w, g.h, s.t, 0x454D0002, s.units)
    for plane, grid in zip(s.planes(), (em.ex, em.ey, em.bz, em.pos, em.neg, em.px, em.py), strict=True):
        assert plane == [v for row in grid for v in row]
    for q, m, channels, w in zip((1, -1), s.mixes, s.waves, (block.plus, block.minus), strict=True):
        assert (w.charge, w.mixes, w.t, w.n0) == (q, m, s.t, n0)
        assert (w.links.ax, w.links.ay) == (g.rows(s.a[::2]), g.rows(s.a[1::2]))
        assert w.cells == {site: tuple(c) for site, c in zip(g.sites, channels) if any(map(_weight, c))}
    u, px, py = _raw(g, s)
    assert u + sum(s.work) == origin[0]
    # Recover recoil from the two predicted snapshots, independently of any force formula.
    entries = *s.work, origin[1] - px, origin[2] - py
    a = block.accounts
    assert entries == (a.w_plus, a.w_minus, a.plasma, a.support_x, a.support_y)
    assert block.totals() == block.origin == origin
    assert block.state_root() == _root(g, s, n0, entries + origin)


def _trial(index, plasma, steps):
    rng = random.Random(0x58410000 + index)

    def route():
        a, b, c, d = rng.sample(range(4), 4)
        return a, b, c, d

    g = Graph(4 + index % 3, 4 + (index + 1) % 3)
    sites, edges = range(len(g.sites)), range(len(g.head))
    scale = 4**steps
    e = [0 for _ in edges]
    for face in g.faces:
        strength = scale * rng.randint(-5, 5)
        for edge, sign in face:
            e[edge] += sign * strength
    if plasma:
        # An insulator, a seam dipole and a donor with competing requests.
        a = [rng.randrange(4) for _ in edges]
        ions = [rng.choice((M, M // 7, M // 2)) for _ in sites]
        ions[:4] = [2, M // 2, M // 2, M // 2]
        ions[g.w + 1] = 0
        stock = ions.copy()
        e[-2] += 4
        stock[-1] -= 4
        stock[-g.w] += 4
        p = [rng.randint(-15, 15) if ions[i // 2] and ions[j] else 0 for i, j in enumerate(g.head)]
        p[0], p[1], p[2], p[4] = e[0] + M // 2, e[1] + 2 * M, e[2] + 1, e[4] - 3
    else:
        # Flat connection with windings. The scale leaves at least two bits per remaining tick.
        chi = [rng.randrange(4) for _ in sites]
        a = [(chi[j] - chi[i // 2] + 1 + i % 2) % 4 for i, j in enumerate(g.head)]
        ions, stock, p = [0] * len(sites), [0] * len(sites), [0] * len(edges)
    b = [sum(sign * a[i] for i, sign in face) % 4 + scale * rng.randint(-3, 3) for face in g.faces]
    plus = [[(d, rng.randint(-3, 3)) for d in range(1, 5)] for _ in sites]
    minus = [rng.sample(c, 4) for c in plus]
    s = Flat(e, b, ions, stock, p, a, [plus, minus], scale * rng.randint(1, 11))
    n0 = sum(_weight(z) for c in plus for z in c)
    origin = _raw(g, s)
    em = EMState.vacuum(g.w, g.h, 0x454D0002)
    for dst, src in zip(em.grids(), s.planes(), strict=True):
        dst[:] = [list(row) for row in g.rows(src)]
    cells = [{site: (c[0], c[1], c[2], c[3]) for site, c in zip(g.sites, wave)} for wave in s.waves]
    block = ClosedBlock.start(em, cells[0], cells[1], units=s.units, links=Links(g.rows(a[::2]), g.rows(a[1::2])))
    _check(g, s, block, origin, n0)
    for t in range(steps):
        layers = [Layer(bool((t + index) & bit), {site: route() for site in g.sites}) for bit in (1, 2)]
        temporal = [rng.randrange(4) for _ in sites]
        s = _tick(g, s, layers, temporal, inspect_ties=plasma)
        block = block.step(layers[0], layers[1], g.rows(temporal))
        _check(g, s, block, origin, n0)


@pytest.mark.parametrize("index", range(16))
def test_random_plasma_and_codec(index):
    _trial(index, plasma=True, steps=1)


def test_two_mobile_charges_across_eight_blocks():
    _trial(16, plasma=False, steps=8)


def test_all_registered_snapshots():
    """Construct each history from the written prescription, without the experiment's builders."""
    transcript = hashlib.sha256()
    for sign in (1, -1, 0, None):
        limited = sign is None
        g = Graph(4, 3) if limited else Graph(33, 33)
        size = len(g.sites)
        field = ([4, 0] if limited else [0, 0]) * size
        kicks = ([2 * M + 4, M // 2] if limited else [0, 0]) * size
        count = [int(limited)] * size
        site = (0, 0) if limited else (13, 16)
        wave = [[(0, 0)] * 4 for _ in g.sites]
        wave[g.sites.index(site)][0] = (1, 0)
        s = Flat(field, [0] * size, count, count.copy(), kicks, [0] * (2 * size), [wave, wave], 4 if limited else 4**12)
        origin = _raw(g, s)
        em = EMState.vacuum(g.w, g.h, 0x454D0002)
        for dst, src in zip(em.grids(), s.planes(), strict=True):
            dst[:] = [list(row) for row in g.rows(src)]
        packet = {site: ((1, 0), (0, 0), (0, 0), (0, 0))}
        block = ClosedBlock.start(em, packet, packet, units=s.units)
        layers = [Layer(routes={(16, 16): (2, 1, 0, 3)}) if q == sign else Layer() for q in (1, -1)]
        for t in range(2 if limited else 17):
            if t:
                s = _tick(g, s, layers, [0] * size)
                block = block.step(layers[0], layers[1])
            _check(g, s, block, origin, 1)
            transcript.update(block.state_root())
    assert transcript.hexdigest() == "de523fcaaceb6670ce60d2c75b9c56d877d004780252c55926cce23c331af110"
