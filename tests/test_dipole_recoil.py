"""Independent scalar rational oracle and live transition faults for XB-12."""

from fractions import Fraction as F
from inspect import getsource

import pytest

from simtheory.contracts import dipole_recoil as model


def _read(s):
    """Physical values only. A different common denominator is immaterial."""
    n, d = s.n, s.d
    fields = {(x, y): (F(s.e[0, y, x], d), F(s.e[1, y, x], d), F(s.b[y, x], d))
              for x in range(n) for y in range(n)}
    velocity = tuple(F(a, d) for a in s.v)
    displacement = tuple(F(a, d) for a in s.z)
    energy = tuple(F(a, 2 * d**2) for a in (s.kinetic, s.field, s.work))
    momenta = tuple(F(a, d**2) for a in (*s.pfield, *s.support))
    return s.t, fields, velocity, displacement, energy, momenta


def _oracle(bias, charge, n, ticks):
    """Use fractions, (x,y) dictionaries and a direct solve for v', not u."""
    sites = [(x, y) for x in range(n) for y in range(n)]
    center = (n // 2, n // 2)
    east = {s: ((s[0] + 1) % n, s[1]) for s in sites}
    north = {s: (s[0], (s[1] + 1) % n) for s in sites}
    west = {v: k for k, v in east.items()}
    south = {v: k for k, v in north.items()}
    e = dict.fromkeys(sites, (F(0), F(0)))
    b = dict.fromkeys(sites, F(0))
    v, z = (F(1), F(0)), (F(0), F(0))

    def circulation(edges, s):
        return edges[s][0] + edges[east[s]][1] - edges[north[s]][0] - edges[s][1]

    for t in range(1, ticks + 1):
        level = (256 * (1 - v[0]**2 - v[1]**2)) // 1
        magnetic = bias * (1 + F(level, 512))
        b = {s: b[s] - circulation(e, s) / 4 for s in sites}
        free = {s: (e[s][0] + b[s] - b[south[s]], e[s][1] + b[west[s]] - b[s]) for s in sites}
        # m(v'-v) = B R(v+v')/2 + q(E+Efree)/2 - q^2(v+v')/4.
        a, r = 64 + F(charge**2, 4), magnetic / 2
        rhs = [(64 - F(charge**2, 4)) * v[k] + charge * (e[center][k] + free[center][k]) / 2
               for k in range(2)]
        rhs[0] -= r * v[1]
        rhs[1] += r * v[0]
        det = a**2 + r**2
        nxt = ((a * rhs[0] - r * rhs[1]) / det, (r * rhs[0] + a * rhs[1]) / det)
        motion = tuple((v[k] + nxt[k]) / 2 for k in range(2))
        z = tuple(z[k] + motion[k] for k in range(2))
        previous = e[center]
        e = free
        e[center] = tuple(e[center][k] - charge * motion[k] for k in range(2))
        work = sum(charge * motion[k] * (previous[k] + e[center][k]) / 2 for k in range(2))
        v = nxt
        kinetic = 32 * (v[0]**2 + v[1]**2)
        shadow = sum((e[s][0]**2 + e[s][1]**2 - b[s] * circulation(e, s)) / 2 + 2 * b[s]**2
                     for s in sites)
        # Shift the summation onto the links and recover the pivot impulse
        # from total momentum, independently of the local Lorentz receipts.
        px = 4 * sum(e[s][1] * (b[s] + b[west[s]]) for s in sites)
        py = -4 * sum(e[s][0] * (b[s] + b[south[s]]) for s in sites)
        momentum = (px, py, 128 * (1 - v[0]) - px, -128 * v[1] - py)
        yield t, {s: (*e[s], b[s]) for s in sites}, v, z, (kinetic, shadow, work), momentum


@pytest.mark.parametrize("bias", [15, 20])
@pytest.mark.parametrize("charge", [0, 1])
def test_exact_first_tick(bias, charge):
    s = model.Dipole(bias, charge, n=5)
    assert (s.t, s.d, s.v, s.z, s.level) == (0, 1, (1, 0), (0, 0), 0)
    assert s.field == s.work == 0 and s.kinetic == 64
    s.step()
    a, c = 256 + charge**2, 2 * bias
    g = a**2 + c**2
    u = F(256 * a, g), F(256 * c, g)
    _, fields, v, z, energy, momenta = _read(s)
    assert z == u and v == (2 * u[0] - 1, 2 * u[1])
    expected = charge**2 * (u[0]**2 + u[1]**2) / 2
    assert energy == (32 - expected, expected, -expected)
    assert momenta == (0, 0, 128 * (1 - v[0]), -128 * v[1])
    assert fields.pop((2, 2)) == (-charge * u[0], -charge * u[1], 0)
    assert set(fields.values()) == {(0, 0, 0)}
    assert s.level == (3 if charge else 0)


@pytest.mark.parametrize("bias", [15, 20])
@pytest.mark.parametrize("charge", [0, 1])
def test_rational_trajectory_including_wrap(bias, charge):
    s = model.Dipole(bias, charge, n=5)
    for expected in _oracle(bias, charge, 5, 7):
        s.step()
        assert _read(s) == expected
        assert not s.e.flags.writeable and not s.b.flags.writeable
        assert all(type(x) is int for a in (s.e, s.b) for x in a.flat)
        if not charge:
            assert s.field == s.work == s.level == 0
            assert s.kinetic == 64 * s.d**2


# Each replacement changes the running transition. Most are stopped by a
# specific invariant. The fixed-bias variant is itself conservative, so it
# must be distinguished by an independent trajectory, not a guard failure.
FAULTS = [
    ("transpose-current", "(q * u[0], q * u[1])", "(q * u[1], q * u[0])", 1, "force"),
    ("wrong-handedness", "c * x + a * y", "-c * x + a * y", 1, "force"),
    ("omit-self-loading", "(4 * MASS + q * q)", "(4 * MASS + 0 * q)", 1, "force"),
    ("double-displacement", "scale * self.z[k] + u[k]", "scale * self.z[k] + 2 * u[k]", 1, "Gauss"),
    ("freeze-bias", "256 * r // (d * d)", "0 * r // (d * d)", 2, None),
    ("ignore-electric", "8 * e[k] + db[k]", "0 * e[k] + db[k]", 2, "force"),
    ("ignore-return-curl", "8 * e[k] + db[k]", "8 * e[k] + 0 * db[k]", 2, "force"),
    ("flip-faraday", "4 * self.b - _curl(self.e)", "4 * self.b + _curl(self.e)", 2, "field work"),
    ("flip-shadow", "4 * b - _curl(e)", "4 * b + _curl(e)", 2, "field work"),
    ("work-at-end", "j[k, i, i] * esum[k]", "j[k, i, i] * 2 * e[k, i, i]", 1, "field work"),
    ("midpoint-kinetic", "kinetic = MASS * _norm(v)", "kinetic = MASS * _norm(u)", 1, "kinetic work"),
    ("reverse-field-px", "px = 4 * (b *", "px = -4 * (b *", 2, "field impulse"),
    ("lose-electric-push", "lx = scale**2 *", "lx = 0 * scale**2 *", 2, "field impulse"),
    ("lose-magnetic-push", "ly -= 4 * (b1 *", "ly -= 0 * (b1 *", 2, "field impulse"),
    ("pivot-kick-sign", "impulse[k] - 2 * MASS", "impulse[k] + 2 * MASS", 1, "joint momentum"),
]


@pytest.mark.parametrize("old,new,tick,gate", [f[1:] for f in FAULTS], ids=[f[0] for f in FAULTS])
def test_transition_mutant(old, new, tick, gate):
    source = getsource(model)
    assert source.count(old) == 1
    scope = {"__name__": "dipole_mutant", "__package__": model.__package__}
    exec(compile(source.replace(old, new), "<dipole fault>", "exec"), scope)
    s = scope["Dipole"](20, 1, n=5)
    reference = iter(_oracle(20, 1, 5, tick))
    for _ in range(tick - 1):
        s.step()
        assert _read(s) == next(reference)
    if gate is None:
        s.step()
        assert _read(s)[2] != next(reference)[2]
    else:
        before = _read(s)
        with pytest.raises(ValueError, match=f"^{gate}$"):
            s.step()
        assert _read(s) == before
