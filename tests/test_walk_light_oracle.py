"""Unscaled rational scatter, independent of the production gather and field stencils."""

from fractions import Fraction as Q
from random import Random

import pytest

from simtheory.contracts.walk_light import FEEDBACK_OFF, FULL, PHASE_OFF, Light, Mesh, Setup


def product(z, w):
    a, b = z
    x, y = w
    return a * x - b * y, a * y + b * x


def rotation(theta):
    # Fraction.__round__ supplies ties to even. No common denominator or ternary helper.
    a = round(theta * 3**17 / 2)
    z = (Q(1), Q(0))
    for j in range(17, 5, -1):
        digit = (0, 1, -1)[a % 3]
        a = (a - digit) // 3
        u = Q(digit, 3**j)
        z = product(z, ((1 - u * u) / (1 + u * u), 2 * u / (1 + u * u)))
    assert a == 0
    return z


@pytest.mark.parametrize("mode", [FULL, FEEDBACK_OFF, PHASE_OFF])
def test_driven_scatter(mode):
    rng = Random(52500003)
    w, h, p, s = 8, 4, 20, 2
    cells, links = range(w * h), range(2 * w * h)
    frames = tuple(rng.choice(((5, 0), (3, 4), (-4, 3), (0, -5))) for _ in cells)
    pulse = tuple((rng.randint(-63, 63), rng.randint(-63, 63)) for _ in cells)
    actual = Light.start(Setup(Mesh(w, h), p, s, mode, frames, 5, pulse))

    # Enumerate oriented boundaries. Scatter circulating currents onto shared edges.
    hops, loops = [], []
    units = ((Q(1), Q(0)), (Q(0), Q(1)), (Q(-1), Q(0)), (Q(0), Q(-1)))
    spin = []
    for i in cells:
        y, x = divmod(i, w)
        r, u = y * w + (x + 1) % w, ((y + 1) % h) * w + x
        l, d = y * w + (x - 1) % w, ((y - 1) % h) * w + x
        hops.append(((r, 2 * i, 1), (u, 2 * i + 1, 1), (l, 2 * l, -1), (d, 2 * d + 1, -1)))
        loops.append(((2 * i, 1), (2 * r + 1, 1), (2 * u, -1), (2 * i + 1, -1)))
        spin.append([units[(x - y - k) % 4] for k in (0, 1, 0, 1)])

    def scatter(values):
        edges = [0] * len(links)
        for i in cells:
            for a, sign in loops[i]:
                edges[a] += sign * values[i]
        return edges

    def faraday():
        return [b[i] - sum(sign * e[a] for a, sign in loops[i]) / 4 for i in cells]

    def energy():
        ahead = faraday()
        return sum(x * x for x in e) + 4 * sum(b[i] * ahead[i] for i in cells)

    e = [Q(x, 1 << p) for pair in pulse for x in pair]
    theta = [Q(0)] * len(links)
    b = [Q(0)] * len(cells)
    initial = energy()
    work = external = Q(0)
    for t in range(1, 4):
        drive = scatter([rng.randint(-8, 8) for _ in cells])
        source = [Q(x, 1 << p) for x in drive]
        if mode != PHASE_OFF:
            theta = [theta[a] - Q(355, 904) * e[a] for a in links]
        out = [[(Q(0), Q(0)) for _ in range(4)] for _ in cells]
        current = [Q(0)] * len(links)
        unit = Q(s * s, 256 << t)
        for i in cells:
            for k, (target, a, sign) in enumerate(hops[i]):
                z, v = spin[i][k & 2], spin[i][(k & 2) + 1]
                mix = tuple(z[j] + (-1) ** k * v[j] for j in (0, 1))
                current[a] += sign * unit * sum(x * x for x in mix)
                out[target][k] = product(mix, rotation(sign * theta[a]))
        spin = out
        b = faraday()
        induced = scatter(b)
        active = current if mode != FEEDBACK_OFF else [Q(0)] * len(links)
        after = [e[a] + induced[a] - active[a] - source[a] for a in links]
        work += sum((after[a] + e[a]) * active[a] for a in links)
        external += sum((after[a] + e[a]) * source[a] for a in links)
        e = after
        assert energy() + work + external == initial

        actual = actual.step(tuple((drive[2 * i], drive[2 * i + 1]) for i in cells))
        assert actual.t == t
        assert actual.work == work * actual.B**2
        assert actual.external == external * actual.B**2
        for a in links:
            i, axis = divmod(a, 2)
            assert actual.e[i][axis] == e[a] * actual.B
            assert actual.v[i][axis] == theta[a] * 904 * actual.B
            assert actual.j[i][axis] == current[a] * actual.B
        for i in cells:
            assert actual.b[i] == b[i] * actual.B
            assert actual.rho[i] == unit * actual.B * sum(x * x for z in spin[i] for x in z)
            for k, z in enumerate(spin[i]):
                # The reference evolves in the identity frame, with sqrt(2^t) implicit.
                expected = tuple(x * actual.L / 5 for x in product(z, frames[i]))
                assert actual.psi[i].psi[k] == expected
