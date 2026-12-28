"""XB-12. Mechanical audit and work admission for prepared XB-9 walks.

All coefficients are integers. M and site sums use 4D, field and site
reserve changes 4D². P_walk uses D, P_field and constraints D².
The XB-9 support is retained only in the comparison transcript.
"""

from dataclasses import dataclass

import numpy as np

from .walk_magnetic import G, mix
from .walk_radiate import Radiator, Slice, dot, hop, rot, shifts, weights
from .walk_waves import require


class Unfunded(ValueError):
    """A zero-work support cannot admit this proposal."""


def chi(p, links, forward=None):
    """(T - T†)p, using S†=S on opposite slots and T=2SG."""
    phases = shifts(links)
    if forward is None:
        forward = hop(p, phases)
    e, n, w, s = p
    flip = np.stack((np.roll(w, -1, 1), np.roll(s, -1, 0), np.roll(e, 1, 1), np.roll(n, 1, 0)))
    return forward - mix(rot(flip, phases), G)


def mechanical(p, links, forward=None):
    """Site M in units 1/(4D). All four slots enter quadratically."""
    return 64 * weights(chi(p, links, forward)).sum(0)


def multiply(x, y):
    """Pointwise multiplication in the real subring, keeping sites distinct."""
    h = x.shape[-1]
    z = np.zeros_like(x)
    for i in range(h):
        for j in range(h):
            v = x[..., i] * y[..., j]
            if not i or not j:
                z[..., i+j] += v
            else:
                z[..., abs(i-j)] += 2*v if i == j else v
                if i+j < h:
                    z[..., i+j] += v
                elif i+j > h:
                    z[..., 2*h-i-j] -= v
    return z


def sum_grid(a):
    return a.sum((0, 1))


def port_p(w):
    """Doubled momentum in outgoing order. Reverse sign for arrival."""
    return 2 * np.stack([sum_grid(w[i] - w[i+2]) for i in range(2)])


def plus(a, axis):
    return a + np.roll(a, -1, 1-axis)


def field_p(e, b):
    return 4 * np.stack((dot(b, plus(e[1], 0)), -dot(b, plus(e[0], 1))))


def impulse(old, new):
    """YA field-to-matter transfers in units 1/D_new², summed after local products."""
    rho = old.rho + old.beta
    return np.stack([16 * dot(old.e[i], plus(rho, i)) +
                     (4 - 8*i) * dot(new.b, plus(new.j[1-i], i)) for i in range(2)])


def same(a, b, reason):
    require(np.array_equal(a, b), reason)


@dataclass(frozen=True)
class Accounts:
    s: Slice
    m: np.ndarray
    bank: np.ndarray
    pw: np.ndarray
    pf: np.ndarray
    mount: np.ndarray
    total: np.ndarray
    momentum: np.ndarray

    def __post_init__(self):
        for a in vars(self).values():
            if isinstance(a, np.ndarray):
                a.flags.writeable = False


def begin(law, psi):
    s = law.start(psi)
    m = mechanical(s.psi, s.links)
    pw = -port_p(weights(s.psi))
    z = np.zeros_like(pw)
    return Accounts(s, m, np.zeros_like(m), pw, z, z, s.d * sum_grid(m), s.d * pw)


def advance(law, parent, *, funded):
    """Propose, audit, then admit. Never alter the input on rejection."""
    require(type(funded) is bool and law.on, "support/feedback setting")
    old = parent.s
    s = law.step(old)
    d = s.d
    require(d == 4*old.d and s.t == old.t + 1 and s.t <= 124, "scale or budget horizon")
    # Applying T at fixed new links transports chi by T itself.
    switched = parent.m if np.array_equal(s.links, old.links) else mechanical(old.psi, s.links, s.psi)
    m = mechanical(s.psi, s.links)
    same(sum_grid(m), 4*sum_grid(switched), "mechanical transport")
    cost = 4*d*(switched - parent.m)
    work = 2 * multiply(s.j, s.e + 4*old.e).sum(0)
    same(sum_grid(work), 16*old.field - s.field, "deposited work")
    bank = 16*parent.bank + work - cost
    total = 16*parent.total
    same(d*sum_grid(m) + s.field + sum_grid(bank), total, "mechanical ledger")

    # The old arrival momentum is -2 sum_i d_i w_i. Pay exactly
    # the local change from these arrivals to the pre-stream coin.
    outgoing = port_p(weights(mix(old.psi, G)))
    pw = s.j.sum((1, 2)) // 2
    same(pw, outgoing, "stream momentum")
    recoil = outgoing - 4*parent.pw
    pf, kick = field_p(s.e, s.b), impulse(old, s)
    same(pf + kick, 16*parent.pf, "field momentum")
    mount = 16*parent.mount + kick - d*recoil
    momentum = 16*parent.momentum
    same(d*pw + pf + mount, momentum, "joint momentum")
    if not funded and (work - cost).any():
        raise Unfunded("local mechanical switch and Yee work disagree")
    return Accounts(s, m, bank, pw, pf, mount, total, momentum)


def neutral(law, psi, steps):
    """g=0: no mobile or countercharge. Zero grids stay zero by induction.

    Only guide links remain. Store the exact zero-field sector implicitly.
    There is no electric work, field impulse or magnetic guide work.
    """
    s = law.start(psi)
    p, d, phases = s.psi, s.d, shifts(law.bias)
    m = sum_grid(mechanical(p, law.bias))
    pw = -port_p(weights(p))
    start = pw
    mount = np.zeros_like(pw)
    for t in range(1, steps+1):
        # Streaming carries the post-coin momentum without change. The
        # fixed constraints take the opposite coin kick, with zero work.
        outgoing = port_p(weights(mix(p, G)))
        mount = 4*mount - (outgoing - 4*pw)
        p, d = hop(p, phases), 4*d
        w = weights(p)
        pw = -port_p(w)
        same(pw, outgoing, "neutral streaming")
        same(pw + mount, start * 4**t, "neutral momentum")
        norm = w.sum((0, 1, 2))
        require(norm[0] == d and not norm[1:].any(), "neutral norm")
        same(sum_grid(mechanical(p, law.bias)), m * 4**t, "neutral energy")
    return m


def rectangle(q):
    """Closed two-tick witness. Rectangle corners use array coordinates."""
    require(q in (16, 32), "flux")
    path = ([(x, 0) for x in range(q+1)] + [(q, 1)] +
            [(x, 2) for x in range(q, -1, -1)] + [(0, 1)])
    n = 2*q
    p = np.zeros((4, n, n, q//2), dtype=object)
    dirs = ((1, 0), (0, 1), (-1, 0), (0, -1))
    for i in range(0, len(path), 2):
        x, y = path[i]
        for sign in (-1, 1):
            a, b = path[(i+sign) % len(path)]
            p[dirs.index((a-x, b-y)), y, x, 0] = sign
    law = Radiator(q, n, 0, True)
    a = begin(law, p)
    b = advance(law, a, funded=True)
    c = advance(law, b, funded=True)
    return a.s, b.s, c.s
