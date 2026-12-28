"""Reconstruct every XB-9 account from scalar sends on the 16-square torus."""

import pytest

np = pytest.importorskip("numpy")

from test_walk_radiate9 import expand, polynomial
from test_walk_radiate9_oracle import SITES, ZERO, boundary, charge, combine, count, phase, scatter

from simtheory import radiate_ledger as R


def _walker(p, links):
    # Evaluate the current U on the current spinor, even after a link switch.
    # The scalar scatter computes 2U. Thus v = 2D <psi,U psi>.
    out, _ = scatter(p, links)
    v = combine(*[(1, polynomial(u, out[h], conj=True)) for h, u in p.items() if any(u)])
    bar = (v[0], *(-a for a in v[:0:-1]))
    # z^4 = i, so i(v - bar) and v + bar give 4D K and 4D Re.
    k = phase(combine((1, v), (-1, bar)), 4)
    return k[:4], combine((1, v), (1, bar))[:4]


def _field(e, b):
    # Multiply full polynomials modulo z^8 + 1, including the staggered term.
    terms = [(2, polynomial(expand(v), expand(v))) for v in e.values()]
    for site, face in b.items():
        curl = combine(*[(sign, e[h]) for sign, h in boundary(*site)])
        other = combine((4, face), (-1, curl))
        terms.append((2, polynomial(expand(face), expand(other))))
    return combine(*terms)[:4]


def _density(p):
    return {(y, x): combine(*[(1, charge(p[i, y, x])) for i in range(4)]) for y, x in SITES}


@pytest.mark.parametrize("steps", [32, 4], ids=["seam", "adjacent"])
def test_against_scalar_oracle(steps):
    launch = np.zeros((4, 16, 16, 8), dtype=object)
    launch[:, 15, 15, 0] = (-5, 5, 5, 5)
    launch[2, 15, 1, 4] = 2
    launch[0, 0, 14, 0] = -1
    if steps == 4:
        # The seam case has one checkerboard parity, making <psi,U psi> zero.
        # Add an adjacent port in this supplementary case to test both parts.
        launch[2, 15, 0, 0] = launch[2, 15, 0, 4] = 1
    norm = sum(v * v for v in launch.flat)
    p = {(i, y, x): phase(tuple(launch[i, y, x]), -(x - 8) * (y - 8)) for i in range(4) for y, x in SITES}
    bias = {(i, y, x): (8 - y if i == 0 else 0) % 16 for i in (0, 1) for y, x in SITES}
    links = bias
    e = a = j = dict.fromkeys(bias, ZERO)
    b = dict.fromkeys(SITES, ZERO)
    rho0 = _density(p)
    k0, re0 = _walker(p, bias)
    if steps == 4:
        assert any(k0) and any(re0)
    k, support = k0, ZERO
    chain = R.Chain.start(R.State.start(16, 16, 1, True, launch))
    switched = False
    for t in range(steps + 1):
        d = norm * 4**t
        old_e = e
        if t:
            a = {h: combine((4, a[h]), (-1, e[h])) for h in bias}
            links = {h: (bias[h] + count(a[h], d)) % 16 for h in bias}
            switched |= links != bias
            p, j = scatter(p, links)
            new_e = {h: combine((4, e[h]), (-1, j[h])) for h in bias}
            for site in SITES:
                rim = boundary(*site)
                b[site] = combine((4, b[site]), *((-sign, e[h]) for sign, h in rim))
                for sign, h in rim:
                    new_e[h] = combine((1, new_e[h]), (sign, b[site]))
            e = new_e
            chain.advance()
        s = chain.world.slice
        assert (s.t, s.d) == (t, d)
        assert all(s.links[h] == v for h, v in links.items())
        beta = {site: combine((-(4**t), v)) for site, v in rho0.items()}
        arrays = {"psi": p, "rho": _density(p), "beta": beta, "e": e, "b": b, "a": a, "j": j}
        for name, expected in arrays.items():
            actual = getattr(s, name)
            for idx, value in expected.items():
                assert tuple(actual[idx]) == value, (t, name, idx)
        old_k = k
        k, re = _walker(p, links)
        field = _field(e, b)
        total = combine((norm * 16**t, k0))
        if t:
            # Use the change of instantaneous K rather than a switched-edge sum.
            terms = []
            for h, current in j.items():
                pair = combine((4, old_e[h]), (1, e[h]))
                terms.append((2, polynomial(expand(current), expand(pair))))
            work = combine(*terms)[:4]
            support = combine((16, support), (1, work), (-d, k), (4 * d, old_k))
        assert combine((1, support), (d, k), (1, field)) == total
        assert tuple(s.k) == k and tuple(s.re) == re
        assert tuple(s.field) == field and tuple(s.total) == total
        assert tuple(s.support) == support
    assert switched
