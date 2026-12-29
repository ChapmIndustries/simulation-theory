"""Independent site, cut, Hodge, history and isolated mutation checks for XB-16."""

from dataclasses import replace
from fractions import Fraction as F
from pathlib import Path
from types import ModuleType

import numpy as np
import pytest

from simtheory import momentum_ledger as ml
from simtheory.contracts import free_recoil as law


def _div(e: np.ndarray) -> np.ndarray:
    x, y = e
    return x - np.roll(x, 1, axis=1) + y - np.roll(y, 1, axis=0)


def _curl(e: np.ndarray) -> np.ndarray:
    x, y = e
    return np.roll(y, -1, axis=1) - y - np.roll(x, -1, axis=0) + x


def periodic() -> tuple[ml.Frame, ml.Frame]:
    """Full torus with a seam current, unequal denominators and >64-bit entries."""
    n = 7
    u = np.array([[(x + 5*y)**3 - 7*x*y + 2 for x in range(n)] for y in range(n)], dtype=object)
    e = np.stack((u, 31 - 3*u.T)) * (2**80 + 1)
    b = u - u.T
    j = np.stack((u**2, u.T + 13*u))
    m = 12
    before = ml.Frame(3, 5, law.ZERO, law.ZERO, e, b, np.zeros_like(j))
    b1 = m*b - (m//4)*_curl(e)
    e1 = m*e + np.stack((b1 - np.roll(b1, 1, axis=0), np.roll(b1, 1, axis=1) - b1)) - j
    after = ml.Frame(4, 60, law.ZERO, law.ZERO, e1, b1, j)
    assert np.array_equal(_div(e1), m*_div(e) - _div(j))
    return before, after


def check_torus(module: ModuleType) -> None:
    old, new = periodic()
    for i in (0, 1):
        row = module.channel(old, new, i)
        assert not row.field_defect().any()
        assert not row.routing_defect().any()
        diff = row.gathered - row.electric - row.magnetic
        assert diff.any() and diff.sum() == 0
        assert (row.now - row.prior).sum() == -row.gathered.sum()
        assert row.normal[:, 0].any() and row.shear[-1].any() and row.pressure[0].any()
        # Recompute the site/link gather one anchor at a time, including the seams.
        for y, x in np.ndindex(old.b.shape):
            ox, oy = x - (1-i), y - i
            rho = old.e[0, y, x] - old.e[0, y, x-1] + old.e[1, y, x] - old.e[1, y-1, x]
            electric = 144*rho*(old.e[i, y, x] + old.e[i, oy, ox])
            magnetic = (-4 if i else 4)*new.j[1-i, y, x]*(new.b[y, x] + new.b[oy, ox])
            assert row.gathered[y, x] == electric + magnetic


def test_periodic_pointwise() -> None:
    check_torus(ml)


def test_one_hop_stencil() -> None:
    old, new = periodic()
    # No input outside the Moore neighbourhood can change this entry.
    for i in (0, 1):
        before = ml.channel(old, new, i)
        for frame, field in ((old, "e"), (old, "b"), (new, "e"), (new, "b"), (new, "j")):
            a = getattr(frame, field).copy()
            a[..., 1:6, 1:6] += 17
            altered = replace(frame, **{field: a})
            after = ml.channel(altered if frame is old else old, altered if frame is new else new, i)
            for name in ("prior", "now", "electric", "magnetic", "normal", "shear", "pressure",
                         "gathered", "transfer"):
                assert getattr(after, name)[0, 0] == getattr(before, name)[0, 0]
            assert after.field_defect()[0, 0] == after.routing_defect()[0, 0] == 0


def check_cuts(module: ModuleType, q: int = 4) -> None:
    s = law.start(q, "pulse")
    previous = module.crop(s, 11)
    totals = dict.fromkeys((4, 6, 8, 10), law.ZERO)
    for t in range(1, 17):
        s = law.step(s)
        current = module.crop(s, 11)
        c = len(s.b) // 2
        for d in module.observe(previous, current, tuple(totals)):
            r = d.radius
            assert d.kick_error == d.field_error == d.remainder == d.routing == law.ZERO
            a, b = slice(c-r, c+r), slice(c-r+1, c+r+1)
            px = (2*s.b[a, a]*(s.e[1, a, a] + s.e[1, a, b])).sum()
            py = (-2*s.b[a, a]*(s.e[0, a, a] + s.e[0, b, a])).sum()
            assert d.inside == (F(px, s.F**2), F(py, s.F**2))
            totals[r] = ml.add(totals[r], d.flux)
            assert totals[r] == ml.add(s.P, d.inside)
            if t == 2:
                assert d.inside == (F(660, 3631696), F(1331, 3631696))
                assert d.electric_force != law.ZERO and d.magnetic_force != law.ZERO
            if t > 3:
                assert d.kick == d.source == law.ZERO
        if t == 2:
            assert module.pivot_gradient(current) == (F(539, 7263392), F(-5929, 7263392))
        if t >= 3:
            assert s.P == (F(11, 16*122**2), F(-11, 16*122**2))
            assert module.pivot_gradient(current) == law.ZERO
        previous = current
    assert all(v != law.ZERO for v in totals.values())


@pytest.mark.parametrize("q", [4, 8])
def test_pulse_and_growing_halo(q: int) -> None:
    check_cuts(ml, q)


@pytest.mark.parametrize("q", [4, 8])
def test_hodge_diagonal(q: int) -> None:
    """Fold the pulse, then eliminate gradients by four local polynomial factors."""
    s = law.step(law.start(q, "pulse"))
    for t in (2, 3):
        s = law.step(s)
        mesh = np.stack((s.e[0], s.e[1], s.b))
        torus = np.zeros((3, 4, 4), dtype=object)
        for y, x in np.ndindex(s.b.shape):
            torus[:, y % 4, x % 4] += mesh[:, y, x]
        e, b = torus[:2], torus[2]
        transverse = e.copy()
        scale = 1
        for lam in (2, 4, 6, 8):
            d = _div(transverse)
            grad = np.stack((np.roll(d, -1, axis=1) - d, np.roll(d, -1, axis=0) - d))
            transverse = lam*transverse + grad
            scale *= lam
        assert not _div(transverse).any()
        longitudinal = scale*e - transverse
        assert not _curl(longitudinal).any()
        u, v = longitudinal
        diag = 2*(b*(v + np.roll(v, -1, axis=1) - u - np.roll(u, -1, axis=0))).sum()
        if t == 2:
            assert F(diag, scale*s.F**2) == F(1991, 3631696)
        else:
            assert not u.any() and not v.any()


def test_live_deposit_and_independent_defects() -> None:
    s = law.start(8)
    for _ in range(12):
        s = law.step(s)
    a, b = ml.crop(s, 11), ml.crop(law.step(s), 11)
    assert any(x or y for _, x, y in s.j)
    for i in (0, 1):
        row = ml.channel(a, b, i)
        assert not row.field_defect()[1:-1, 1:-1].any()
        assert not row.routing_defect()[1:-1, 1:-1].any()
    baseline, = ml.observe(a, b, (4,))
    faulty, = ml.observe(a, replace(b, P=(b.P[0]+1, b.P[1])), (4,))
    assert faulty.kick_error == faulty.remainder == (F(1), F(0))
    assert faulty.field_error == law.ZERO and faulty.flux == baseline.flux
    j = b.j.copy()
    j[1, 11, 11] += b.F
    faulty, = ml.observe(a, replace(b, j=j), (4,))
    assert faulty.remainder == law.ZERO
    assert faulty.field_error != law.ZERO and ml.add(faulty.field_error, faulty.kick_error) == law.ZERO
    e = b.e.copy()
    e[1, 11, 11] += b.F
    faulty, = ml.observe(a, replace(b, e=e), (4,))
    assert faulty.remainder != law.ZERO and faulty.kick_error == law.ZERO


def test_guards_and_types() -> None:
    a = ml.crop(law.start(4), 11)
    b = ml.crop(law.step(law.start(4)), 11)
    for bad in ((), (3,), (11,), (0,), (-4,)):
        with pytest.raises(ValueError):
            ml.observe(a, b, bad)
    with pytest.raises(ValueError):
        ml.observe(b, a, (4,))
    with pytest.raises(ValueError):
        ml.observe(a, replace(b, F=b.F+1), (4,))
    with pytest.raises(TypeError):
        replace(a, e=a.e.astype(float))
    with pytest.raises(TypeError):
        replace(a, b=a.b.astype(np.int64))
    with pytest.raises(ValueError):
        replace(b, P=(0.0, 0.0))  # type: ignore[arg-type]
    with pytest.raises(ValueError):
        ml.crop(law.start(4), 13)


@pytest.mark.parametrize("q", [4, 8])
def test_wrapped_pulse(q: int) -> None:
    """Inject the same three strokes, then let the wave cross periodic seams."""
    s = law.start(q, "pulse")
    prev = ml.crop(s, 2)
    seen = False
    for t in range(1, 17):
        s = law.step(s)
        j = ml.crop(s, 2).j
        m = s.F // prev.F
        b = m*prev.b - (m//4)*_curl(prev.e)
        e = m*prev.e + np.stack((b - np.roll(b, 1, 0), np.roll(b, 1, 1) - b)) - j
        if t >= 3:
            assert not _div(e).any()
        cur = ml.Frame(t, s.F, s.P, s.field_p, e, b, j)
        for i in (0, 1):
            row = ml.channel(prev, cur, i)
            assert not row.field_defect().any() and not row.routing_defect().any()
            assert F(row.gathered.sum(), 2*s.F**2) == s.P[i] - prev.P[i]
            assert F(row.now.sum(), 2*s.F**2) == -s.P[i]
            if t > 3 and row.pressure.take(-1, axis=1-i).any():
                seen = True
        prev = cur
    assert seen


def front_prediction(third: law.State, r: int) -> law.Vec:
    """Post-registration explanation. Only J1,J2 and two edge slices of curl J3."""
    x, y, a, b = F(1, 244), F(-11, 244), F(181, 14884), F(-649, 14884)
    c = len(third.b) // 2
    j = np.zeros_like(third.e)
    for (k, dx, dy), amount in third.j.items():
        j[k, c+dy, c+dx] = amount
    h = _curl(j)

    def edge(i: int, u: F, v: F, du: F, dv: F) -> F:
        # Exchange axes for the y calculation, which reverses curl.
        z = h if i == 0 else -h.T
        value = 4*(v*du + u*dv - 2*u*du) - (8+6*r)*u*(u-v)
        extra = v*z[c, c-2] - (u-v)*z[c, c+1] + u*z[c-1, c+1]
        return (value/8 + 2*extra/third.F) / (16**r)

    return edge(0, x, y, a, b), edge(1, y, x, b, a)


@pytest.mark.parametrize("mode", ["live", "pulse", "frozen"])
@pytest.mark.parametrize("q", [4, 8])
def test_front_after_analysis(mode: str, q: int) -> None:
    radii = (4, 6, 8, 10)
    s = law.start(q, mode)
    for _ in range(3):
        s = law.step(s)
    third = s
    assert all(max(abs(x), abs(y)) <= 1 for _, x, y in third.j)
    for t in range(4, 13):
        prev, s = s, law.step(s)
        # The fourth stroke must not reach the same inner face as the third.
        assert all(-1 <= min(x, y) and max(x, y) <= (1 if t == 4 else 2) for _, x, y in s.j)
        for d in ml.observe(ml.crop(prev, 11), ml.crop(s, 11), radii):
            if t < d.radius + 2:
                assert d.flux == law.ZERO
            if t == d.radius + 2:
                assert d.flux == front_prediction(third, d.radius) != law.ZERO


# Each mutant is compiled in its own module, from the original source each time.
# Only a failed numerical assertion counts. Import, syntax and runtime errors fail the test.
MUTANTS = {
    "density-factor": ("(4 - 8*i) * b * (y +", "(2 - 4*i) * b * (y +"),
    "density-anchor": ("y + forward(y, i))\n\n\n@dataclass", "y + back(y, i))\n\n\n@dataclass"),
    "old-b-scale": ("density(e, old.b * scale, i)", "density(e, old.b, i)"),
    "new-e-time": ("density(new.e, b, i)", "density(e, b, i)"),
    "normal-x": ("x * forward(x, i) -", "x * x -"),
    "normal-y": ("- forward(y*y, i)", "- y*y"),
    "shear": ("shear = forward(x, j)", "shear = x"),
    "pressure-sign": ("pressure = -4", "pressure = 4"),
    "pressure-time": ("pressure = -4 * b * forward(b, i)", "pressure = -4 * b * forward(old.b * scale, i)"),
    "charge-time": ("rho = charge(e)", "rho = charge(new.e)"),
    "charge-shift": ("rho + forward(rho, i)", "rho + back(rho, i)"),
    "current-axis": ("new.b, new.j[j]", "new.b, new.j[i]"),
    "current-shift": ("current + forward(current, i)", "current + back(current, i)"),
    "route-sign": ("+ self.transfer - back(self.transfer", "- self.transfer + back(self.transfer"),
    "gather-face": ("current * (b + back(b, i))", "current * (b + forward(b, i))"),
    "cut-low": ("m[span, c-r-1]", "m[span, c-r]"),
    "cut-high": ("m[span, c+r-1]", "m[span, c+r]"),
    "cut-shear": ("_surface(a.shear, c, r, 1-a.i)", "_surface(a.shear, c, r, a.i)"),
    "cut-magnetic": ("_surface(a.pressure, c, r, a.i)", "0"),
    "inside-span": ("span = slice(c-r, c+r)\n    return int(a", "span = slice(c-r, c+r-1)\n    return int(a"),
    "kick-order": ("sub(new.P, old.P)", "sub(old.P, new.P)"),
    "pivot-sign": ("ne + nw - se - sw", "se + sw - ne - nw"),
}


@pytest.mark.parametrize("name", MUTANTS)
def test_mutation(name: str) -> None:
    assert ml.__file__ is not None
    src = Path(ml.__file__).read_text(encoding="utf-8")
    before, after = MUTANTS[name]
    assert src.count(before) == 1, name
    mod = ModuleType("simtheory._xb16_" + name)
    mod.__package__ = "simtheory"
    exec(compile(src.replace(before, after), name, "exec"), mod.__dict__)
    with pytest.raises(AssertionError):
        check_torus(mod)
        check_cuts(mod)
