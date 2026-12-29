"""PA. Overflow, hostile context, atomicity, and the registered literal-width comparison."""

from __future__ import annotations

import math
import runpy
from decimal import ROUND_DOWN, ROUND_HALF_EVEN, Decimal, Inexact, localcontext
from fractions import Fraction
from hashlib import sha256
from importlib.util import module_from_spec, spec_from_file_location
from pathlib import Path
from types import SimpleNamespace

import numpy as np
import pytest

from simtheory.contracts import reactive_md as rm

G, Q, U, MAX = 1 << 62, 1 << 24, 1 << 20, (1 << 64)-1
WIDTHS = (
    "1.945044565699802395710257106106355133714",
    "2.295880844459319842215033256532971025106",
    "2.654344097940933611293905187126781041203",
)
DIGESTS = (
    "8364f35edeee8fbd865163df008c04febeeb249caaa7ef0f5d2d513026ca3360",
    "328fe2586d0b8ee3ead7b72543e83b4927976c4746143c95a431968ff950496f",
    "d68604ace5867f017d62c1ace1648932aa219ff16b5c279b18f22f46b60fa469",
)
OB = Path(__file__).with_name("test_reactive_md_cleanroom.py")


def make(x=(0,), p=None, *, box=8*U, tick=0):
    if p is None:
        p = (0,) * len(x)
    return rm.ChemState(box, np.zeros(len(x), dtype=np.int8),
                        np.array([[v, 0, 0] for v in x], dtype=object).reshape(-1, 3),
                        np.array([[v, 0, 0] for v in p], dtype=object).reshape(-1, 3), tick)


def rejected(s, call, error=OverflowError):
    before = (s.tick, s.box, s.ruleset, s.species, s.X, s.P)
    arrays = tuple(a.copy() for a in before[3:])
    with pytest.raises(error):
        call()
    assert before[:3] == (s.tick, s.box, s.ruleset)
    for a, b, saved in zip(before[3:], (s.species, s.X, s.P), arrays, strict=True):
        assert a is b and np.array_equal(a, saved)


@pytest.mark.parametrize("precision,rounding", [(9, ROUND_DOWN), (40, ROUND_HALF_EVEN)])
def test_private_context_from_import_through_bonds(precision, rounding):
    with localcontext() as ctx:
        ctx.prec, ctx.rounding = precision, rounding
        if precision == 9:
            ctx.Emax, ctx.Emin = 4, -4
            ctx.traps[Inexact] = True
        ctx.clear_flags()
        before = repr(ctx), ctx.flags.copy(), ctx.traps.copy()
        # A fresh module avoids a warm table cache masking the original import bug.
        m = SimpleNamespace(**runpy.run_path(rm.__file__))
        assert m.MASS_INT == (1032, 16383)
        assert m.PAIRS[1].mu == rm.PAIRS[1].mu
        assert tuple(p.a for p in m.PAIRS) == tuple(map(Decimal, WIDTHS))
        assert m.SIGMA_CUT == (3030384, 3397386, 4194304)
        assert m.SIGMA_ON == (1268776, 1772093, 2684354)
        for kind, digest in enumerate(DIGESTS):
            columns = m.pair_tables(kind)
            rows = np.column_stack([columns[key] for key in ("VR", "VA", "dVR", "dVA", "W", "dW")])
            assert sha256(rows.astype("<i8").tobytes()).hexdigest() == digest
            if kind == 1:
                assert columns["dVR"][0] == -96529703750
                columns["dVR"][0] = 0
                assert m.pair_tables(1)["dVR"][0] == -96529703750
        s = m.ChemState(8*U, np.array([1, 0]), np.array([[0, 0, 0], [U, 0, 0]]),
                        np.zeros((2, 3), dtype=np.int64))
        assert m.census(s) == {"OH": 1}
        assert (repr(ctx), ctx.flags.copy(), ctx.traps.copy()) == before


def test_far_square_culled_and_near_seam_preserved():
    s = make((1 << 32, 0), box=1 << 33)
    assert (1 << 32)**2 >> 20 == 1 << 44
    assert s.pairs()[3].size == 0
    assert not s.forces().impulse.any()
    end = rm.apply_block(s, 1, 0, 1_000_000)
    assert end.tick == 1 and not end.P.any()
    end.unstep()
    assert end.state_root() == s.state_root()
    for box in (4*U+2, 1 << 33, G-2):
        t = make((0, box-U//16), box=box)
        i, j, dx, sigma = t.pairs()
        assert (i.tolist(), j.tolist(), dx.tolist(), sigma.tolist()) == ([0], [1], [[U//16, 0, 0]], [4096])
        assert t.forces().impulse[:, 0].tolist() == [6533911, -6533911]


@pytest.mark.parametrize("bad", [-2**63, -G, G, 2**63-1])
def test_signed_input_guard_and_mutable_fields(bad):
    with pytest.raises(OverflowError):
        rm._guard(np.array([bad], dtype=np.int64))
    with pytest.raises(OverflowError):
        make(p=(bad,))
    s = make(tick=1)
    s.P[0, 0] = bad
    for call in (s.step, s.unstep, s.forces, s.state_root, lambda: rm.apply_block(s, 1, 0, 10**50)):
        rejected(s, call)


def test_validate_before_cast_and_header_domain():
    zero = np.zeros((1, 3), dtype=np.int64)
    for values in (np.array([256]), np.array([-256]), np.array([0.0]), np.array([False])):
        with pytest.raises(ValueError):
            rm.ChemState(8*U, values, zero, zero)
    huge = np.array([[MAX, 0, 0]], dtype=np.uint64)
    for x, p in ((huge, zero), (zero, huge)):
        with pytest.raises(OverflowError):
            rm.ChemState(8*U, np.array([0]), x, p)
    for v in (0.5, True):
        with pytest.raises(ValueError):
            make(p=(v,))
    for box in (4*U, 4*U+1, -2, float(8*U)):
        with pytest.raises(ValueError):
            make(box=box)
    with pytest.raises(OverflowError):
        make(box=MAX+1)
    for tick in (-1, MAX+1):
        with pytest.raises(OverflowError):
            make(tick=tick)
    with pytest.raises(ValueError):
        rm.ChemState(8*U, np.array([0]), zero, zero, ruleset=42)
    for attr in ("species", "X", "P"):
        s = make()
        setattr(s, attr, np.array([256]) if attr == "species" else huge)
        rejected(s, s.step, ValueError)
    s = make((), box=MAX-1)
    root = s.state_root()
    s.step()
    s.unstep()
    assert s.state_root() == root and rm.census(s) == {}


def test_tick_endpoints_and_block_preflight():
    s = make(p=(1600,))
    rejected(s, s.unstep)
    s.tick = MAX-1
    rejected(s, lambda: rm.apply_block(s, 2, 0, 1))
    before = s.state_root()
    s.step()
    assert s.tick == MAX
    rejected(s, s.step)
    s.unstep()
    assert s.state_root() == before


@pytest.mark.parametrize("sign", [-1, 1])
def test_last_legal_momentum_large_audit_and_inverse(sign):
    v = sign*(G-1)
    s = make((0, 3*U, 6*U), (v,)*3, box=12*U)
    assert s.total_momentum() == (3*v, 0, 0)
    end = rm.apply_block(s, 1, Fraction(3*v*v, 2064*(1 << 36)), 0)
    end.unstep()
    assert end.state_root() == s.state_root()


@pytest.mark.parametrize("sign", [-1, 1])
def test_exact_kick_limit_both_directions(sign):
    # The signed floor makes the two orientations differ by one impulse unit.
    magnitude = 6533911 if sign > 0 else 6533910
    old_x = (U + sign*(U//16), U)
    v = sign*(G-magnitude)
    s = make(old_x, (v, 0))
    assert int(s.forces().impulse[0, 0]) == sign*magnitude
    rejected(s, s.step)
    rejected(s, lambda: rm.apply_block(s, 1, 0, 10**50))
    shift = round(Fraction(-v, 1032))
    t = make(((old_x[0]+shift) % s.box, U), (-v, 0), tick=1)
    rejected(t, t.unstep)


def test_raw_drift_and_inverse_domain():
    for box in (G, G+4):
        s = make((G-1,), (1032,), box=box)
        rejected(s, s.step)
        t = make((G-1,), (-1032,), box=box, tick=1)
        rejected(t, t.unstep)
        # x=0 -> L-1 can exceed the stored guard, or its reverse raw sum can hit G.
        u = make((0,), (-1032,), box=box)
        rejected(u, u.step)
    v = make((0,), (-1032,), box=G-2)
    root = v.state_root()
    v.step()
    assert int(v.X[0, 0]) == G-3
    v.unstep()
    assert v.state_root() == root


@pytest.mark.parametrize("sign", [-1, 1])
@pytest.mark.parametrize("field,power", [("D", 40), ("B*dVA", 38)])
def test_exact_derivative_and_product_guard(monkeypatch, field, power, sign):
    # Inject the first forbidden raw value. B=Q, so the reduced dVA would look legal.
    dv, da = (sign << power, 0) if field == "D" else (0, sign << power)
    monkeypatch.setattr(rm, "_lookup", lambda kind, sigma: (0, 0, dv, da, Q, 0))
    s = make((0, U), tick=1)
    for call in (s.forces, s.step, s.unstep):
        rejected(s, call)


def test_unshifted_cross_and_ramp_guard(monkeypatch):
    # At x=Q all three bonds have nonzero h'. Inflate dW to exercise the pre-shift check.
    monkeypatch.setattr(rm, "_lookup", lambda kind, sigma: (0, 1 << 34, 0, 0, Q, 1 << 32))
    s = make((0, U//2, U), tick=1)
    rejected(s, s.step)
    rejected(s, s.unstep)
    threshold = (G+22859297)//22859298 + Q//8
    assert rm._order(threshold-1)[0] > 0
    with pytest.raises(OverflowError):
        rm._order(threshold)


def test_energy_equality_float_roundoff_and_atomic_late_rejection():
    s = make(p=(1,))
    exact = Fraction(1, 2064*(1 << 36))
    assert rm.apply_block(s, 1, 0, exact).tick == 1
    assert rm.apply_block(s, 1, exact, 0).tick == 1
    assert exact != Fraction(float(exact))
    rejected(s, lambda: rm.apply_block(s, 1, float(exact), 0), rm.EnergyBandError)
    for invalid in (math.nan, math.inf, -math.inf):
        rejected(s, lambda v=invalid: rm.apply_block(s, 1, 0, v), ValueError)
        rejected(s, lambda v=invalid: rm.apply_block(s, 1, v, 0), ValueError)
    for ticks, band in ((True, 0), (-1, 0), (1, -1)):
        rejected(s, lambda n=ticks, b=band: rm.apply_block(s, n, 0, b), ValueError)
    pair = make((0, U))
    e0 = Fraction(pair.forces().potential, Q)
    assert rm.apply_block(pair, 1, e0, 0).tick == 1
    rejected(pair, lambda: rm.apply_block(pair, 2, e0, 0), rm.EnergyBandError)
    assert rm.apply_block(pair, 0, 0, 0) is not pair


def test_pinned_differential():
    """Run the precommitted comparison using a private module and literal widths."""
    assert __debug__
    assert sha256(OB.read_bytes()).hexdigest() == "7478eb350b224e5c4c88ba4dcae360fcbbee5aa43bf82bd12da9977fcb4ff6bb"
    ob = SimpleNamespace(**runpy.run_path(str(OB)))
    path = Path(ob.R.__file__)
    assert sha256(path.read_bytes()).hexdigest() == ob.REF_SHA
    assert ob.prod is rm
    spec = spec_from_file_location("pa_literal", path)
    assert spec is not None and spec.loader is not None
    ref = module_from_spec(spec)
    spec.loader.exec_module(ref)
    ref.__dict__["SPEC"] = tuple((*row[:2], a, *row[3:]) for row, a in zip(ref.SPEC, WIDTHS, strict=True))
    assert ob.R.SPEC != ref.__dict__["SPEC"]
    assert ref.RULE == rm.RULESET_REACTIVE_MD_V01 and ref.MASS == rm.MASS_INT
    assert ref.OFF == rm.SIGMA_CUT
    assert ob.CASES == (*range(96), "water") and ob.TICKS == 128
    audit = ob.Audit()
    ob.table_audit(audit, ref)
    cells = 6 * sum(len(ref.table(k)) for k in range(3))
    print("PA pinned cells", cells, "unequal", audit.rows)
    assert cells == 62268
    failures: list[tuple[object, ...]] = []
    for case in ob.CASES:
        try:
            if case == "water":
                s = ob.demo.initial_state(1)
                f = ob.from_prod(s)
                print("PA water genesis", f.root().hex())
                assert f.root().hex() == ob.WATER_ROOT
            else:
                f = ob.seeded(case)
                s = ob.to_prod(f)
            g = ref.Frame(f.L, f.e, f.X, f.P)
            history = []
            for k in range(257):
                leg, t = ("F", k) if k <= 128 else ("R", 256-k)
                if k and leg == "F":
                    g = ref.step(g)
                    s.step()
                elif leg == "R":
                    g = ref.unstep(g)
                    s.unstep()
                views = (ob.observe(g, ref.evaluate(g)), ob.repository_view(s))
                audit.visit(case, leg, *views)
                for side, v in enumerate(views):
                    if v.f.tick != t or v.f.e != f.e or ob.momentum(v.f) != ob.momentum(f):
                        failures.append((case, leg, t, side, "invariant"))
                if leg == "F":
                    history.append(views)
                elif views != history[t]:
                    failures.append((case, leg, t, "own inverse"))
        except Exception as exc:
            failures.append((case, repr(exc)))
    audit.summary("PA pinned")
    print("PA first differences", audit.first, "case/invariant/inverse failures", failures)
    observed = {k: c["views"] for k, c in audit.counters.items() if k != "tables"}
    assert observed == {"HF": 6192, "HR": 6144, "mixF": 6192, "mixR": 6144, "waterF": 129, "waterR": 128}
    assert not failures and not audit.rows
