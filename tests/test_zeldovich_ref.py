"""Law 15 arithmetic and replay controls for the corrected reference."""

from decimal import localcontext
from fractions import Fraction
from itertools import product
from pathlib import Path

import pytest

from experiments import zeldovich_differential as audit
from impl import zeldovich_ref as ref
from impl.zeldovich_ref import Q
from simtheory.contracts.reactive_md import nitrogen as prod

Z = (0, 0, 0)


def test_nearest_signed_ties() -> None:
    for i, m in product(range(-17, 18), range(1, 10)):
        assert ref.nearest(i, m) == round(Fraction(i, m))


def test_private_decimal_and_kind() -> None:
    assert ref.kind(2, 0) == ref.kind(0, 2) == 3
    assert ref.kind(1, 1) == 2
    ref.knots.cache_clear()
    with localcontext() as ctx:
        ctx.prec = 5
        for k in range(6):
            assert ref.knots(k) == prod.table(k)
            assert ref.knots(k)[-1] == (0, 0, 0, 0)


@pytest.mark.parametrize("k", range(6))
def test_isolated_pair(k: int) -> None:
    i, j = ref._PAIRS[k]
    r = ref.nearest(11 * Q, 10)
    y = ref.radial(k, r)
    v, q = ref.evaluate(7 * Q, (i, j), (Z, (r, 0, 0)))
    assert v == (y.rep - y.att) << 19
    jx = ref.nearest(200 * (y.dr - y.da), 4096)
    assert q == ((jx, 0, 0), (-jx, 0, 0))
    assert ref.evaluate(7 * Q, (j, i), (Z, (r, 0, 0))) == (v, q)
    assert ref.evaluate(7 * Q, (i, j), (Z, (2 * Q, 0, 0))) == (0, (Z, Z))
    assert ref.evaluate(7 * Q, (i, j), (Z, Z))[1] == (Z, Z)


def test_wrap_ties_energy_and_undo() -> None:
    for a, m in enumerate(ref.MASS):
        p = (64 * m, 192 * m, -320 * m)
        f = ref.Frame(14 * Q, (a,), (Z,), (p,))
        assert f.step().x == ((0, 2, 14 * Q - 2),)
        assert f.step().undo() == f
        assert f.cross() == Fraction(sum(v * v for v in p), m << 69)
    with pytest.raises(ValueError):
        f.undo()


def test_three_edge_reach_periodicity_and_order() -> None:
    sp = (2, 1, 2, 2, 0)
    results: list[tuple[int, ref.Vectors]] = []
    for box in (14 * Q, 70 * Q, 4096 * Q):
        for off in (0, box // 2, Q):
            x = tuple(((ref.nearest(v * Q, 100) + off) % box, off, off) for v in (-123, 0, 119, 283, 388))
            frame = ref.Frame(box, sp, x, (Z,) * 5)
            assert frame.step().undo() == frame
            v, j = ref.evaluate(box, sp, x)
            results.append((v, j))
            assert all(sum(d) == 0 for d in zip(*j, strict=True))
            assert ref.evaluate(box, sp[::-1], x[::-1]) == (v, j[::-1])
            assert ref.evaluate(box, sp, x[:4] + ((x[4][0] + Q // 16, off, off),))[1][0] == j[0]
            changed = (*x[:3], ((x[3][0] + Q // 16) % box, off, off), x[4])
            assert ref.evaluate(box, sp, changed)[1][0] != j[0]
    assert len(set(results)) == 1


def line(sp: ref.Species, coords: tuple[int, ...]) -> tuple[int, int]:
    box = 16 * Q
    x = tuple((v % box, 0, 0) for v in coords)
    v, j = ref.evaluate(box, sp, x)
    assert (v, j) == audit.production(audit.Geometry("witness", box, sp, x))
    return v, j[0][0]


def test_rounding_witnesses() -> None:
    assert line((2, 2, 2), (0, 1073746417, 8804687550)) == (433483782804102184960, -1225148961844)
    assert line((2, 2, 2, 1), (0, 1073741854, 8804682987, 14817637201)) == (
        430628773833110716416,
        -1225156356207,
    )


def test_zero_share_witness() -> None:
    points = (0, 1073741841, 8804682974)
    energy = 433486585953415331840
    assert line((2, 2, 2, 0), (*points, -2 * Q - 1)) == (energy, -1225156381237)
    assert line((2, 2, 2, 0), (*points, -2 * Q - 2)) == (energy, -1225156381238)


def test_rounded_radial_slope() -> None:
    assert line((2, 2, 2), (0, 4724469422, 9878430177))[1] == -2831386824


def test_double_after_rounding_response() -> None:
    assert line((2, 2, 2, 1), (0, 4724464114, 9878424869, 15891379083))[1] == -2414385877


def test_inclusive_halo_uses_squared_distance() -> None:
    box = 16 * Q
    sp = (2, 2, 2, 0)
    points = (0, 4724464503, 9878425258)
    energy, kick = line(sp, (*points, -2 * Q - 1))
    assert kick == -2831426207
    # Both displacements leave the candidate graph. Only the axial one
    # changes isqrt. The transverse one adds just 1 to squared distance.
    x = box - 2 * Q - 1
    for last in ((x - 1, 0, 0), (x, 1, 0)):
        g = audit.Geometry("outside", box, sp, (*tuple((v, 0, 0) for v in points), last))
        v, j = ref.evaluate(box, sp, g.x)
        assert (v, j) == audit.production(g)
        assert (v, j[0][0], j[-1]) == (energy, -2831426208, Z)


def test_case6_exchange_one_tick() -> None:
    """Case 6, index 100. Common last state before the two rounding choices separate."""
    f = ref.Frame(
        4096 * Q,
        (1, 2, 2),
        (
            (8788837881467, 8796207366752, 8795439029795),
            (8791368438603, 8792259308135, 8797085147814),
            (8794406184715, 8800539132496, 8795600255173),
        ),
        (
            (-481985918871, 718941642802, -1062905858040),
            (-2089053235806, -2719902352533, 1833886771007),
            (2571039154677, 2000960709731, -770980912967),
        ),
        3542,
    )
    live = prod.Frame(f.box, f.s, f.x, f.p, f.tick)
    v, j = ref.evaluate(f.box, f.s, f.x)
    assert live.forces().potential == v == -3786783203138732032
    assert j == live.forces().kick and j[0][0] == 62830954
    assert f.cross() == live.energy()
    step, expected = f.step(), live.step()
    assert step.tick == 3543
    assert (step.tick, step.x, step.p) == (expected.tick, expected.x, expected.p)
    assert step.undo() == f and expected.undo() == live


def test_corrected_replay_inputs(monkeypatch: pytest.MonkeyPatch) -> None:
    audit.verify_inputs()
    for path in audit.PINS:
        with monkeypatch.context() as m:
            m.setitem(audit.PINS, path, "0" * 64)
            with pytest.raises(ValueError, match="wrong input"):
                audit.verify_inputs()
    assert Path(ref.__file__).resolve() == Path("impl/zeldovich_ref.py").resolve()
    assert audit.geometries("fixtures", audit.fixed_cases(), 173, audit.FIXED_INPUTS)


def test_geometry_gate_detects_disagreement(monkeypatch: pytest.MonkeyPatch) -> None:
    # Matching input hashes cannot excuse a common count with different forces.
    production = audit.production

    def changed(g: audit.Geometry) -> tuple[int, ref.Vectors]:
        v, j = production(g)
        return v, j[::-1]

    monkeypatch.setattr(audit, "production", changed)
    assert not audit.geometries("fixtures", audit.fixed_cases(), 173, audit.FIXED_INPUTS)
