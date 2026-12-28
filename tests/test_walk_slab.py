"""XB-10. A scalar rational replay, controls and executable single faults."""
from __future__ import annotations

import cmath
import inspect
import math
from dataclasses import replace
from fractions import Fraction as Q

import pytest

from experiments import walk_slab as run
from simtheory.contracts import walk_slab as law


def test_pin(tmp_path, monkeypatch):
    assert run.freeze() == run.PIN
    copy = tmp_path / "untrusted"
    copy.write_bytes(run.PLAN.read_bytes() + b" ")
    monkeypatch.setattr(run, "PLAN", copy)
    with pytest.raises(law.Violation, match="registration"):
        run.freeze()


def test_cold_release_and_energy():
    g = law.Setup(8, 3, width=11, origin=3, start=6)
    s = law.initial(g)
    t = law.step(g, s)
    u = law.step(g, t)
    assert (t.x, t.y, t.k, t.ey[3]) == (3, 1, 4 * 4095, -4)
    assert (u.b[2], u.b[3], u.ey[2:5]) == (4, -4, (-4, -24, -4))
    assert u.k == 16 * 4095 - 40
    assert law.step(g, s) == t
    assert all(v == 0 for v in s.ey)


def test_same_cell_kick_and_field_control():
    # One active y link at the left track column. The horizontal link
    # still has a vacuum end, so its plasma density vanishes.
    g = law.Setup(8, 1, fuel=0, width=9, origin=3, start=3)
    s = law.initial(g)
    cold = law.step(g, s)
    assert cold.phase == cold.k == 0
    # Isolate the step map from the cold-genesis validator. Y=1 everywhere
    # gives H=9, so use a setup whose trusted total is 9 to audit the step.
    g = replace(g, fuel=9)
    s = replace(s, ey=(1,) * 9)
    t = law.step(g, s)
    assert (t.phase, t.k, t.ey[3], t.p[3]) == (1, 3, -1, -4)
    assert law.accounts(t)[2:] == (16, -4)


@pytest.mark.parametrize("p,length", [(8, 0), (10, 3), (16, 5), (20, 7)])
def test_fraction_replay(p, length):
    # Explicit orbit and unscaled rationals. Wrap is intentional on this
    # tiny torus, including the returning pulse and all local work.
    w, origin, face = 19, 2, 6
    g = law.Setup(p, length, width=w, origin=origin, start=face)
    s = law.initial(g)
    a = [Q(0)] * w
    b, v, x = a.copy(), a.copy(), a.copy()
    k = Q(g.fuel)
    pos = origin
    turns = "N" * (p // 2 - 1) + "E" + "S" * (p // 2 - 1) + "W"
    for turn in turns * 3:
        old = s
        s = law.step(g, old)
        for j in range(w):
            b[j] += (a[j] - a[(j + 1) % w]) / 4
            if face <= j < face + length:
                v[j] -= a[j]
        new = [a[j] + b[j - 1] - b[j] + v[j] / 4 for j in range(w)]
        if turn in "NS":
            sign = 1 if turn == "N" else -1
            new[pos] -= sign
            k += sign * (a[pos] + new[pos])
        else:
            sign = 1 if turn == "E" else -1
            k += sign * (2 * x[origin] - sign)
            x[origin] -= sign
            pos += sign
        a = new
        assert (s.x, Q(s.k, s.d)) == (pos, k)
        for values, nums in zip((a, b, v, x), (s.ey, s.b, s.p, s.ex), strict=True):
            assert values == [Q(n, s.d) for n in nums]
        # A second energy expression pairs symmetrically centred magnetic
        # and kinetic momenta with the squared-gradient correction.
        total = k
        for j, e in enumerate(a):
            grad = a[(j + 1) % w] - e
            total += e**2 + x[j]**2 + 4 * (b[j] - grad / 8)**2 - grad**2 / 16
            if face <= j < face + length:
                total += ((v[j] - e / 2)**2 - e**2 / 4) / 4
        assert total == g.fuel


def test_nearest_column_and_periodic_seam():
    g = law.Setup(8, 0, width=15, origin=0, start=8)
    s = law.initial(g)
    for i in range(1, 4):
        s = law.step(g, s)
        assert s.ey[1 - i] == -4
        assert not any(s.ey[i:g.width - i + 1])
    for _ in range(5):
        s = law.step(g, s)
    assert s.phase == s.x == s.y == 0


def test_off_domain():
    for kw in ({"period": True}, {"period": 9}, {"length": -1},
               {"origin": 670}, {"fuel": 1.0}, {"width": 12}):
        with pytest.raises(law.Violation):
            replace(law.Setup(8, 3), **kw)
    g = law.Setup(8, 0, width=9, origin=2, start=6)
    s = law.initial(g)
    with pytest.raises(law.Violation, match="integer plane"):
        law.audit(g, s, replace(law.propose(g, s), p=(0.0,) * 9))


def test_slab_formula_against_two_sided_matching():
    # Complex recurrence, no formula for t. Propagate a unit transmitted
    # wave backwards, then extract the incoming amplitude in vacuum.
    for p in run.PERIODS:
        d = 2 - 2 * math.cos(math.tau / p)
        for length in run.LENGTHS:
            k0, _, power, angle, _ = run.forecast(p, length)
            z = cmath.exp(1j * k0)
            r, v = 1, 1 / z
            for _ in range(length):
                r, v = v, (3 - 4 * d) * v - r
            incoming = (z * r - v) / (z - 1 / z)
            assert abs(1 / incoming - math.sqrt(power) * cmath.exp(1j * angle) * z**length) < 2e-13


def test_lock_and_signed_poynting():
    p = 16
    w = math.tau / p
    k = run.forecast(p, 0)[0]
    j = run.LEFT
    for direction in (-1, 1):
        z = cmath.exp(1j * direction * k)
        b = (z - 1) / (4 * (cmath.exp(1j * w) - 1))
        a = z * (1 + cmath.exp(-1j * w))
        tones = [cmath.exp(-1j * w * n) for n in range(run.FIRST, run.END)]
        y = [17 + (a * q).real for q in tones]
        mag = [8 + (b * q).real for q in tones]
        assert abs(run.lock(y, p) - a) < 1e-12
        t = run.Trace("", "", (), 0, [], {}, {j: mag}, {j: y})
        assert run.flux(t, p, j) == pytest.approx(direction * math.sin(k) / (8 * math.tan(w / 2)))
        assert run.flux(t, p, j, t) == 0


# Each substitution executes a single changed arithmetic expression in
# a private namespace. It must produce a checked violation on the same
# fixture where the full clean trace succeeds. Exceptions from the
# mutation harness or an unchanged surviving expression cannot pass.
FAULTS = [
    ("curl_sign", "propose", "4 * v + y[i] - y[(i + 1) % g.width]", "4 * v - y[i] + y[(i + 1) % g.width]", "Faraday"),
    ("reversed_kick", "propose", "v - y[i]", "v + y[i]", "kick"),
    ("drop_grant", "propose", "p[i] // 4", "0", "Ampere y"),
    ("wrong_density", "propose", "p[i] // 4", "p[i] // 2", "Ampere y"),
    ("reverse_dual", "propose", "b[i - 1] - b[i]", "b[i] - b[i - 1]", "Ampere y"),
    ("reverse_charge", "propose", "free[edge] - sign * d", "free[edge] + sign * d", "walker work|Ampere y"),
    ("omit_old_E", "propose", "4 * old[edge] + candidate", "candidate", "walker work"),
    ("skip_port", "propose", "s.phase + 1", "s.phase + 2", "orbit|funding"),
    ("unfunded", "propose", "if k < 0", "if False", "clock or credit"),
    ("wrong_step", "propose", "s.x + dx", "s.x - dx", "orbit"),
    ("bare_K", "_site_energy", "p * (p - y)", "p * p", "local field"),
    ("no_B_stagger", "_site_energy", "4 * b + y - right", "4 * b", "local field"),
]


@pytest.mark.parametrize("fault,fn,old,new,reason", FAULTS, ids=[row[0] for row in FAULTS])
def test_mutation(fault, fn, old, new, reason, monkeypatch):
    g = law.Setup(8, 3, fuel=0 if fault == "unfunded" else 128, width=19, origin=3, start=7)

    def replay():
        state = law.initial(g)
        for _ in range(16):
            state = law.step(g, state)
        return state

    replay()
    source = inspect.getsource(getattr(law, fn))
    assert source.count(old) == 1
    scope = vars(law).copy()
    exec(compile(source.replace(old, new), f"<XB10-{fault}>", "exec"), scope)
    monkeypatch.setattr(law, fn, scope[fn])
    with pytest.raises(law.Violation, match=reason):
        replay()
