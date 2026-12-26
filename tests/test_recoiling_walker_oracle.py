"""YA. Predict from face incidences and outgoing channels, with no production kernels."""

import hashlib
from fractions import Fraction

from simtheory.contracts.lattice_em import EMState
from simtheory.contracts.recoiling_walker import RecoilBlock

M, G, SCALE = 1 << 32, 1 << 64, 1 << 34
Z = (0, 0)


def _w(z):
    return z[0] ** 2 + z[1] ** 2


def _check(old, new, phase):
    a, b = old.em, new.em
    w, h, k = a.width, a.height, old.units
    sites = [(x, y) for y in range(h) for x in range(w)]
    edges = [(i, d) for i in sites for d in (0, 1)]
    neighbour = {
        ((x, y), d): ((x + u) % w, (y + v) % h)
        for x, y in sites
        for d, (u, v) in enumerate(((1, 0), (0, 1), (-1, 0), (0, -1)))
    }
    faces = {i: ((i, 0), (neighbour[i, 0], 1), (neighbour[i, 1], 0), (i, 1)) for i in sites}

    def edge_data(gx, gy):
        return {(i, d): (gx, gy)[d][i[1]][i[0]] for i, d in edges}

    def div(data, i):
        return sum(data[i, d] - data[neighbour[i, d + 2], d] for d in (0, 1))

    def curl(data, i):
        bottom, right, top, left = faces[i]
        return data[bottom] + data[right] - data[top] - data[left]

    ions = {(x, y): a.pos[y][x] for x, y in sites}
    stock = {(x, y): a.neg[y][x] for x, y in sites}
    e, p = edge_data(a.ex, a.ey), edge_data(a.px, a.py)
    n = {l: min(ions[l[0]], ions[neighbour[l]]) for l in edges}
    kick = {l: p[l] - e[l] if n[l] else 0 for l in edges}
    request = {l: round(Fraction(n[l] * kick[l], M)) for l in edges}
    j = dict.fromkeys(edges, 0)
    change = dict.fromkeys(sites, 0)
    for i in sites:
        for d in range(4):
            dst = neighbour[i, d]
            l, sign = ((i, d), 1) if d < 2 else ((dst, d - 2), -1)
            grant = min(stock[i], max(0, sign * request[l]))
            stock[i] -= grant
            change[dst] += grant
            j[l] -= sign * grant
    assert b.pos == a.pos and edge_data(b.px, b.py) == kick
    assert all(b.neg[y][x] == stock[x, y] + change[x, y] for x, y in sites)

    t = {(x, y): phase[y][x] for x, y in sites}
    bare = edge_data(old.plus.links.ax, old.plus.links.ay)
    bare = {l: bare[l] - e[l] // 4 for l in edges}
    point = old.tag.x, old.tag.y
    impulse = 0
    for q, start, end in ((1, old.plus, new.plus), (-1, old.minus, new.minus)):
        assert (end.charge, end.n0, end.t, end.mixes) == (q, start.n0, a.tick + 1, 0)
        assert edge_data(end.links.ax, end.links.ay) == {l: (bare[l] + t[neighbour[l]] - t[l[0]]) % 4 for l in edges}
        arrivals: dict[tuple[int, int], list[tuple[int, int]]] = {}
        for i, channels in start.cells.items():
            for src, z in enumerate(channels):
                if z == Z:
                    continue
                d = (src ^ 2) if i == point and src % 2 == 0 and q == old.select else src
                impulse += 2 * k * (d - src) * _w(z)
                dst = neighbour[i, d]
                l, sign = ((i, d), 1) if d < 2 else ((dst, d - 2), -1)
                j[l] += sign * q * k * _w(z)
                u, v = z
                for _ in range(q * (t[dst] + sign * bare[l]) % 4):
                    u, v = -v, u
                arrivals.setdefault(dst, [Z] * 4)[d] = (u, v)
        assert {i: tuple(c) for i, c in arrivals.items()} == end.cells
    assert new.select == (-old.select if impulse else old.select)

    mag = {(x, y): a.bz[y][x] for x, y in sites}
    fresh = {i: mag[i] - curl(e, i) // 4 for i in sites}
    after = {l: e[l] - j[l] for l in edges}
    for i, face in faces.items():
        for l, sign in zip(face, (1, 1, -1, -1)):
            after[l] += sign * fresh[i]
    assert edge_data(b.ex, b.ey) == after
    assert all(b.bz[y][x] == fresh[x, y] for x, y in sites)
    assert b.tick == a.tick + 1 and new.units == k

    def body(before, actual, mass, dx, dy, work):
        vx, vy = before.px + dx, before.py + dy
        rx, ry = (before.rx + vx + mass) % (2 * mass) - mass, (before.ry + vy + mass) % (2 * mass) - mass
        x = (before.x + (before.rx + vx - rx) // (2 * mass)) % w
        y = (before.y + (before.ry + vy - ry) // (2 * mass)) % h
        cost = (G // mass) * (vx**2 + vy**2 - before.px**2 - before.py**2)
        assert (actual.x, actual.y, actual.rx, actual.ry, actual.mass) == (x, y, rx, ry, mass)
        assert (actual.px, actual.py, actual.fuel) == (vx, vy, before.fuel + SCALE * work - cost)

    def local(i, field, magnetic, momentum):
        val = M * magnetic[i] * (4 * magnetic[i] - curl(field, i))
        for l in ((i, 0), (i, 1)):
            val += M * field[l] ** 2 + n[l] * momentum[l] * (momentum[l] - field[l])
        return val

    # Infer mechanical work by the independent local shadow-energy loss minus net export.
    flux = {}
    for i, (_, east, north, _) in faces.items():
        flux[i, 0] = M * fresh[i] * (e[east] + after[east])
        flux[i, 1] = -M * fresh[i] * (e[north] + after[north])
    body(old.tag, new.tag, old.tag.mass, impulse, 0, 0)
    for i, grain, result in zip(sites, old.grains, new.grains, strict=True):
        assert (grain.x, grain.y) == i
        work = local(i, e, mag, p) - local(i, after, fresh, kick) - div(flux, i)
        forces = []
        for d in (0, 1):
            side = (i, d)
            crossed = sum(j[l] for l in faces[i] if l[1] != d)
            electric = e[side] * (div(e, i) + div(e, neighbour[side]))
            fluid = 2 * n[side] * (kick[side] - p[side])
            forces.append(electric + (4 if d == 0 else -4) * fresh[i] * crossed - fluid)
        body(grain, result, G, forces[0], forces[1], work)

    def totals(state, field, magnetic, momentum):
        hardware = (state.tag, *state.grains)
        energy = SCALE * sum(local(i, field, magnetic, momentum) for i in sites)
        energy += sum(c.fuel + (G // c.mass) * (c.px**2 + c.py**2) for c in hardware)
        mom = [sum(c.px for c in hardware), sum(c.py for c in hardware)]
        for l in edges:
            mom[l[1]] += 2 * n[l] * momentum[l]
        for i, face in faces.items():
            for l in face:
                mom[1 - l[1]] += (4 if l[1] else -4) * field[l] * magnetic[i]
        for wave in (state.plus, state.minus):
            for coin in wave.cells.values():
                for d, z in enumerate(coin):
                    mom[d % 2] += (2 if d < 2 else -2) * k * _w(z)
        return energy, *mom

    assert totals(old, e, mag, p) == totals(new, after, fresh, kick) == old.origin == new.origin == new.totals()


def test_plasma_oracle():
    a = EMState.vacuum(5, 4, 0x454D0002)
    for y in range(4):
        for x in range(5):
            a.pos[y][x] = 256 + 17 * (x % 2) + 27 * (y % 2)
            a.ex[y][x], a.ey[y][x] = 4 * (x - 2 * y), 4 * (x * y - 3)
            a.bz[y][x] = 4 * (x - y)
            a.px[y][x] = a.ex[y][x] + (2 * M if x % 2 == 0 else -M // 2)
            a.py[y][x] = a.ey[y][x] + (4 * M if y % 2 == 0 else -M // 8)
    for y in range(4):
        for x in range(5):
            a.neg[y][x] = a.pos[y][x] - a.ex[y][x] + a.ex[y][x - 1] - a.ey[y][x] + a.ey[y - 1][x]
    plus = {(0, 3): ((1, -2), Z, Z, (1, 0)), (1, 0): (Z, (1, 0), Z, Z)}
    minus = {(0, 3): (Z, (2, 0), (1, 1), Z), (1, 0): (Z, Z, Z, (0, 1))}
    s = RecoilBlock.start(a, plus, minus, units=64, site=(0, 3), mass=256, select=-1)
    phase = tuple(tuple((x * y + 2 * x - y) % 4 for x in range(5)) for y in range(4))
    b = s.step(phase)
    _check(s, b, phase)
    assert (b.tag.x, b.tag.px) == (4, -512)


def test_vacuum_oracle():
    a = EMState.vacuum(9, 7, 0x454D0002)
    packets = {(8, 2): ((0, 1), Z, Z, Z)}
    s = RecoilBlock.start(a, packets, packets, units=4096, site=(8, 2), mass=16384)
    for tick in range(6):
        phase = tuple(tuple((tick + x * y) % 4 for x in range(9)) for y in range(7))
        b = s.step(phase)
        _check(s, b, phase)
        s = b
    assert (s.tag.x, s.tag.px) == (5, 32768)


def test_all_registered_transitions():
    # Prepare from the registration independently. Check the observed roots against the first run.
    count = 0
    digest = hashlib.sha256()
    for mass, signs in ((2**30, (1, -1, 0)), (2**26, (1, -1)), (256, (0,))):
        for sign in signs:
            plasma = mass == 256
            if plasma:
                a = EMState.vacuum(4, 3, 0x454D0002)
                for plane, value in ((a.pos, 1), (a.neg, 1), (a.ex, 4), (a.px, 2 * M + 4), (a.py, M // 2)):
                    for row in plane:
                        row[:] = [value] * 4
            else:
                a = EMState.vacuum(33, 33, 0x454D0002)
            packets = {((0, 0) if plasma else (13, 16)): ((1, 0), Z, Z, Z)}
            before = RecoilBlock.start(
                a,
                packets,
                packets,
                units=4 if plasma else 4**12,
                site=(0, 0) if plasma else (16, 16),
                mass=mass,
                select=sign,
                tag_fuel=2**92,
                grain_fuel=2**128,
            )
            zero = ((0,) * a.width,) * a.height
            digest.update(before.state_root())
            for _ in range(1 if plasma else 16):
                after = before.step()
                _check(before, after, zero)
                digest.update(after.state_root())
                count += 1
                before = after
    assert count == 81
    assert digest.hexdigest() == "0bd09035eb1a99672ac1a512b1f1ca3baadfbae3a7e6eacb48425aac4c72e4c1"


def test_varied_rectangles():
    # Supplemental implementation stress, separate from the six registered histories.
    from random import Random

    rng = Random(260126)
    for trial in range(32):
        w, h = rng.randrange(3, 9), rng.randrange(3, 8)
        a = EMState.vacuum(w, h, 0x454D0002)
        sites = [(x, y) for y in range(h) for x in range(w)]

        def small():
            return 4 * rng.randint(-5, 5)

        for x, y in sites:
            a.ex[y][x], a.ey[y][x], a.bz[y][x] = small(), small(), small()
            a.pos[y][x] = rng.randrange(100, 600)
            a.px[y][x], a.py[y][x] = rng.randrange(-3 * M, 3 * M), rng.randrange(-3 * M, 3 * M)
        for x, y in sites:
            a.neg[y][x] = a.pos[y][x] + a.ex[y][x - 1] - a.ex[y][x] + a.ey[y - 1][x] - a.ey[y][x]
        plus, minus = {}, {}
        for site in rng.sample(sites, 5):
            channels = [(rng.randint(-2, 2), rng.randint(-2, 2)) for _ in range(4)]
            plus[site] = channels[0], channels[1], channels[2], channels[3]
            rng.shuffle(channels)
            minus[site] = channels[0], channels[1], channels[2], channels[3]
        start = RecoilBlock.start(a, plus, minus, units=32, site=site, mass=1024, select=trial % 3 - 1)
        phase = tuple(tuple(rng.randrange(4) for _ in range(w)) for _ in range(h))
        _check(start, start.step(phase), phase)
