"""Electronic weighting, product vibration and entrance-channel regression tests."""

from __future__ import annotations

import inspect
import math
from dataclasses import replace
from decimal import localcontext
from fractions import Fraction
from pathlib import Path
from typing import Any

import pytest

from experiments import zeldovich as z
from simtheory import qct
from simtheory.contracts import reactive_bend as b
from simtheory.contracts import reactive_md as md
from simtheory.contracts.reactive_md import nitrogen as n


def test_registration_and_rates(tmp_path: Path) -> None:
    z.check_pin()
    z.require(Path(f"{z.BA}_REGISTRATION.md"), z.BA_PIN)
    p = tmp_path / "wrong"
    p.write_bytes(b"")
    with pytest.raises(ValueError):
        z.require(p, z.BA_PIN)
    for c in (6, 7):
        for t in z.TEMPS:
            expected = 3e-10 * math.exp(-38400 / t) if c == 6 else 9.7e-15 * t**1.01 * math.exp(-3120 / t)
            assert z.reference(c, t) == expected


def _oxygen(fn: Any) -> None:
    for t in z.TEMPS:
        exact = 5 + 3 * math.exp(-227.8 / t) + math.exp(-326.6 / t)
        with localcontext() as ctx:
            ctx.prec = 4
            q = fn(t)
        assert type(q) is Fraction
        assert abs(float(q) - exact) <= 5.1e-13
        assert (q * 10**12).denominator == 1


def _sheets(fn: Any) -> None:
    for t in z.TEMPS:
        assert type(fn(6, t)) is Fraction
        assert fn(6, t) * z.oxygen(t) == 3
        assert fn(6, t, True) * z.oxygen(t) == 6
        assert fn(7, t) == Fraction(1, 6)
        assert fn(7, t, True) == Fraction(1, 2)


def _gate(fn: Any) -> None:
    assert fn(1 / 3, 3) == fn(3, 1 / 3) == "PASS"
    for x in (math.nextafter(1 / 3, 0), math.nextafter(3, 4), math.nan):
        assert fn(x, 1) == fn(1, x) == "FAIL"


def molecule(a: int, d: int, radius: int, along: int, side: int, boost: int) -> n.Frame:
    """Choose physical momenta first, then stagger for the ledger."""
    m, k = n.MASS[a], n.MASS[d]
    f = n.Frame(70 * b.Q, (a, d), (b.ZERO, (radius, 0, 0)), (b.ZERO, b.ZERO))
    p = ((along + m * boost, side, 0), (-along + k * boost, -side, 0))
    return n.Frame(f.box, f.species, f.x, b.plus(p, f.forces().kick, -1))


def _vibration(fn: Any) -> None:
    # A nonzero bond force makes the half-step correction observable.
    for a, d, r, de, freq in ((2, 1, 1.20, "6.624661", 1904.204), (2, 2, 1.10, "9.90518", 2358.57)):
        radius = round(r * b.Q)
        x = molecule(a, d, radius, 0, 0, 0)
        potential = (
            x.energy()
            + sum(
                Fraction(b.dot(v, v), 1024 * b.U * n.MASS[el]) for v, el in zip(x.forces().kick, x.species, strict=True)
            )
            + Fraction(de)
        )
        for along in (0, 2**41):
            total = potential + sum(Fraction(along**2, 1024 * b.U * n.MASS[el]) for el in (a, d))
            for side, boost in ((0, 0), (2**42, 1 << 28)):
                e, low = fn(molecule(a, d, radius, along, side, boost), 1)
                assert type(e) is Fraction and e == total
                assert low == (float(total) < freq * 1.239841984332e-4 / 2)


def test_isolated_threshold_and_rotation(monkeypatch: pytest.MonkeyPatch) -> None:
    f = molecule(1, 2, round(1.15077 * n.Q), 0, 2**42, 1 << 29)
    e, low = z.vibration(f, 1)
    assert low and abs(float(e)) < 1e-7
    monkeypatch.setitem(z.ZPE, 4, e)
    assert not z.vibration(f, 1)[1]
    for i in (0, True, -1, 2):
        with pytest.raises(ValueError):
            z.vibration(f, i)
    with pytest.raises(ValueError):
        z.vibration(n.Frame(f.box, (*f.species, 1), (*f.x, (n.Q, n.Q, 0)), (*f.p, b.ZERO)), 1)
    with pytest.raises(ValueError):
        z.vibration(molecule(1, 1, n.Q, 0, 0, 0), 1)


def sample() -> tuple[list[dict[str, str]], dict[int, bool], dict[int, Fraction]]:
    # Every group contains two correlated successes and one timeout.
    rows = [
        {"gap": str((1 + i // 30) / 10), "K": "0.05", "E": str(i / 100), "fate": "1" if i < 60 else "2"}
        for i in range(90)
    ]
    flags = {i: i < 30 for i in range(60)}
    return rows, flags, {i: Fraction(1 if i < 30 else 3, 6) for i in flags}


def _estimator(fn: Any) -> None:
    rows, flags, coeff = sample()
    result, ratio = fn("probe", 7, 2000, rows, flags, coeff)
    assert result[3:7] == (90, 60, 30, 0.5)
    d = (1 / 2000 - 1 / 2500) / qct.KB
    h = [math.exp(-d * (1 + i // 30) / 10) for i in range(90)]
    y = [h[i] * 1.25**3.5 * math.exp(-d * (i / 100 + 0.05)) * (1 / 6 if i < 30 else 0.5) for i in range(60)]
    flux = 9e-9 * math.pi * math.sqrt(16000 * qct.KB / (math.pi * qct.AMU * qct.air_mu(7)))
    k = flux * sum(y) / sum(h)
    leave = [
        flux * sum(x for i, x in enumerate(y) if i % 30 != j) / sum(x for i, x in enumerate(h) if i % 30 != j)
        for j in range(30)
    ]
    se = math.sqrt(29 * sum((v - sum(leave) / 30) ** 2 for v in leave) / 30)
    assert math.isclose(result[7], sum(y[:30]) / sum(y), rel_tol=1e-12)
    assert math.isclose(result[8], k, rel_tol=1e-12)
    assert math.isclose(result[9], se, rel_tol=1e-10)
    assert math.isclose(ratio, k / z.reference(7, 2000), rel_tol=1e-12)
    assert math.isclose(result[12], sum(y) ** 2 / sum(x**2 for x in y), rel_tol=1e-12)


def test_missing_and_zero() -> None:
    rows, flags, weights = sample()
    with pytest.raises(ValueError):
        z.estimate("probe", 7, 2500, rows, {}, weights)
    with pytest.raises(ValueError):
        z.estimate("probe", 7, 2500, rows, flags, {**weights, 0: Fraction(-1)})
    none, ratio = z.estimate("probe", 7, 2500, rows, flags, dict.fromkeys(flags, Fraction(0)))
    assert none[4:10] == (0, 0, "NA", "NA", 0.0, 0.0)
    assert ratio == 0


@pytest.mark.skipif(not Path(z.__file__).with_name("_air.so").exists(), reason="requires native triad build")
def test_replayed_hits() -> None:
    for key in ((6, 100), (7, 0)):
        r = dict(zip(z.RAW, map(str, z.one(key)), strict=True))
        val = z.endpoint(r)
        assert val[:2] == key and len(val[3]) == 64
        assert val[5] == int(val[4] < 0.118045603296647)
        with pytest.raises(ValueError, match="replay"):
            z.endpoint({**r, "dE": "0"})


def prepared(p: int, tangent: int = 0, sp: tuple[int, ...] = n.NOO) -> n.Frame:
    # A bond centered on the periodic seam. The incident atom is three A away.
    q = b.Q
    x = ((67 * q, 0, 0), (0, q // 2, 0), (0, 70 * q - q // 2, 0))
    incoming = (p, tangent, 0)
    moving = ((-p // 2, -tangent // 2, 0), (-p // 2, -tangent // 2, 0))
    f = n.Frame(70 * q, sp, x, (incoming, *moving))
    return replace(f, p=b.plus(f.p, f.forces().kick, -1))


def _line(fn: Any) -> None:
    for p, y in ((2**41, 0), (2**40, 2**41)):
        f = prepared(p, y)
        e, impact = fn(f)
        k = sum(
            Fraction(b.dot(v, v), 1024 * b.U * n.MASS[a])
            for v, a in zip(b.plus(f.p, f.forces().kick), f.species, strict=True)
        )
        assert type(e) is Fraction and type(impact) is Fraction
        assert e == k and impact == Fraction(9 * y * y, p * p + y * y)


def _barrier(fn: Any) -> None:
    for saddle in (n.DOUBLE, n.QUARTET):
        r, v = saddle
        assert fn(v, Fraction(0), saddle)
        assert not fn(v - Fraction(1, 10**16), Fraction(0), saddle)
        assert fn(2 * v, r / 2, saddle)
        assert not fn(2 * v, r / 2 + Fraction(1, 10**12), saddle)
        assert not fn(v * 99, r, saddle)


def _sheets_at_entry(fn: Any) -> None:
    assert fn((2, 4), "entry") == Fraction(1, 2)
    assert fn((2,), "entry") == fn((2, 4), "doublet") == Fraction(1, 6)
    assert fn((4,), "entry") == fn((2, 4), "quartet") == Fraction(1, 3)
    assert fn((), "entry") == fn((2,), "quartet") == fn((4,), "doublet") == 0


def test_saddles_and_classification() -> None:
    z.require(Path(f"{z.BAB}_REGISTRATION.md"), z.BAB_PIN)
    for (r, v), x, y, angle, kcal in ((n.DOUBLE, 3.46, 2.33, 112.1, 8.07), (n.QUARTET, 3.26, 2.39, 108, 15.01)):
        calc = (x * x + y * y / 4 - x * y * math.cos(math.radians(angle))) * 0.529177210903**2
        assert abs(float(r) - calc) < 5e-10
        assert math.isclose(float(v), kcal * 4184 / 96485.33212331002, rel_tol=1e-14)
    for i in range(100):
        f, impact, e, _, _ = z.launch(7, i)
        assert n.channels(f) == tuple(
            s
            for s, radius, height in ((2, 2.1405116639, 0.34994832123), (4, 2.0124950941, 0.65089520467))
            if e * (1 - (impact / radius) ** 2) >= height
        )
    assert n.channels(prepared(2**40, sp=n.ONN)) == (3,)
    assert n.channels(prepared(2**44, 2**45)) == ()
    assert n.channels(prepared(2**43)) == (2, 4)


def test_entry_state_and_replay() -> None:
    law = md.ZELDOVICH_ENTRY
    assert (law.ID, law.RULESET, law.DOMAIN) == (16, 0x434D000F, b"st-chem-v15")
    # Real starts, one for each distinct mask. Check the identical dynamical operator.
    found: dict[tuple[int, ...], n.Frame] = {}
    for i in range(2000):
        f = z.launch(7, i)[0]
        found.setdefault(law.channels(f), f)
        if len(found) == 3:
            break
    assert set(found) == {(), (2,), (2, 4)}
    for mask, frame in found.items():
        for sheet in (2, 4):
            state = law.genesis(frame, Fraction(1, 100), sheet)
            assert state.boundary.frame == frame and state.admitted == (sheet in mask)
            with pytest.raises(ValueError):
                replace(state, admitted=not state.admitted)
            assert state.root() != state.boundary.root()
            if not state.admitted:
                with pytest.raises(ValueError, match="closed"):
                    law.audit_block(state)
                continue
            receipt = law.audit_block(state)
            assert len(receipt.inner.energies) == 9
            assert receipt.inner == n.ZELDOVICH.audit_block(state.boundary)
            assert receipt.state.height == 1
            assert receipt.root() != receipt.inner.root()
            assert law.verify(state, receipt) == law.apply_block(state)
            assert law.undo(receipt) == state
            assert law.undo(law.audit_block(receipt.state)) == receipt.state
            for wrong in (
                replace(receipt, sheet=6 - sheet),
                replace(receipt, parent="0" * 64),
                replace(receipt, inner=replace(receipt.inner, energies=(0,) * 9)),
            ):
                with pytest.raises(ValueError):
                    law.verify(state, wrong)
                with pytest.raises(ValueError):
                    law.undo(wrong)
    both = found[2, 4]
    a, d = (law.genesis(both, Fraction(1, 100), j) for j in (2, 4))
    assert a.root() != d.root()
    assert law.audit_block(a).root() != law.audit_block(d).root()
    with pytest.raises(ValueError):
        law.verify(d, law.audit_block(a))
    with pytest.raises(ValueError):
        law.audit_block(law.genesis(both, 0, 2))
    for s in (3, True, 6):
        with pytest.raises(ValueError):
            law.genesis(both, 0, s)


def test_reject_bad_preparations() -> None:
    f = prepared(2**42)
    for bad in (
        prepared(-(2**42)),
        prepared(0),
        replace(f, tick=8),
        replace(f, p=(b.ZERO, *f.p[1:])),
        replace(f, species=(0, 1, 1)),
        replace(f, x=((50 * n.Q, 0, 0), *f.x[1:])),
        replace(f, x=(f.x[0], f.x[1], f.x[1])),
    ):
        with pytest.raises(ValueError):
            n.channels(bad)


MUTANTS = [
    ("impact_com", n._entrance, "4 * Q * Q * psq", "Q * Q * psq", _line),
    ("target_mass", n._entrance, "psq * (m + 2 * n)", "psq * (m + n)", _line),
    ("orbital_energy", n._opens, "radius_sq - impact_sq", "radius_sq + impact_sq", _barrier),
    ("closed_equality", n._opens, " >= ", " > ", _barrier),
    ("sheet_union", z.branch, "sum(sheets)", "sum(sheets[:1])", _sheets_at_entry),
    ("quartet_weight", z.branch, "in sheets), 3", "in sheets), 6", _sheets_at_entry),
    ("oxygen_level", z.oxygen, "227.8", "277.8", _oxygen),
    ("oxygen_multiplicity", z.oxygen, "5 + 3", "5 + 2", _oxygen),
    ("oxygen_precision", z.oxygen, "1e-12", "1e-7", _oxygen),
    ("second_triplet", z.factor, "6 if both else 3", "3 if both else 3", _sheets),
    ("doublet", z.factor, "else 2, 12", "else 4, 12", _sheets),
    ("sextet", z.factor, "6 if both else 2", "12 if both else 2", _sheets),
    ("gate_lower", z.verdict, "1 / 3 <= a", "1 / 3 < a", _gate),
    ("gate_upper", z.verdict, "d <= 3", "d < 3", _gate),
    ("gate_either", z.verdict, " and ", " or ", _gate),
    ("stagger", z.vibration, "b.plus(f.p, f.forces().kick)", "f.p", _vibration),
    ("mass_swap", z.vibration, "n * b.dot(p[0]", "m * b.dot(p[0]", _vibration),
    ("projection", z.vibration, "proj**2", "2 * proj**2", _vibration),
    ("well_zero", z.vibration, "rep - att", "rep + att", _vibration),
    ("threshold", z.vibration, "energy < ZPE[kind]", "energy > ZPE[kind]", _vibration),
    ("hit_factor", z.estimate, "Fraction(h * g) * w", "Fraction(h * g) * bool(w)", _estimator),
    ("thermal_mass", z.estimate, "mass.append(h)", "mass.append(h * g)", _estimator),
    ("delete_group", z.estimate, "success[j::30]", "success[j::31]", _estimator),
    ("leak_count", z.estimate, "leaked += term", "leaked += w", _estimator),
    ("ess_square", z.estimate, "v * v for v", "v for v", _estimator),
]


@pytest.mark.parametrize("name,fn,old,new,oracle", MUTANTS, ids=[r[0] for r in MUTANTS])
def test_behavior(name: str, fn: Any, old: str, new: str, oracle: Any) -> None:
    """Baseline must pass. A compile error or unrelated exception cannot kill a mutant."""
    oracle(fn)
    source = inspect.getsource(fn)
    assert source.count(old) == 1, name
    namespace = vars(inspect.getmodule(fn)).copy()
    exec(compile(source.replace(old, new), f"<{name}>", "exec"), namespace)
    with pytest.raises(AssertionError):
        oracle(namespace[fn.__name__])
