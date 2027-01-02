"""The optional six-field vacuum accelerator must reproduce scalar integer updates."""

import random
from fractions import Fraction

import pytest

from simtheory.contracts.lattice_em_3d import LAWS_3D, RULESET_EDGE_CURL_3D, EMState3D, step_vacuum_arrays

np = pytest.importorskip("numpy")


@pytest.mark.parametrize("law", LAWS_3D)
def test_vacuum_differential(law: int) -> None:
    rng = random.Random(4908)
    checked = 0
    for d in (1, 2, 5):
        for scale in (9, 2**43, 2**59):
            state = EMState3D.vacuum(7, 4, d, law)
            for g in state.grids()[:6]:
                for p in g:
                    for row in p:
                        row[:] = [rng.randint(-scale, scale) for _ in row]
            fields = tuple(np.array(g, dtype=np.int64) for g in state.grids()[:6])
            for _ in range(16):
                new = step_vacuum_arrays(fields, law)
                for a, g in zip(fields, state.grids()[:6], strict=True):
                    assert a.tolist() == g
                state = state.step()
                for a, g in zip(new, state.grids()[:6], strict=True):
                    assert a.dtype == np.int64 and a.tolist() == g
                fields = new
                checked += 1
    print(f"vacuum differential {law:#x}: {checked} complete six-field transitions")


@pytest.mark.parametrize("law", LAWS_3D)
def test_array_checks_and_extremes(law: int) -> None:
    f = tuple(np.zeros((2, 4, 3), dtype=np.int64) for _ in range(6))
    for bad in (f[:5], (*f[:5], f[0].astype(float)), (*f[:5], f[0][0])):
        with pytest.raises(TypeError):
            step_vacuum_arrays(bad)
    with pytest.raises(ValueError):
        step_vacuum_arrays((*f[:5], f[0][:1]))
    with pytest.raises(ValueError):
        step_vacuum_arrays(tuple(g[:, :2, :] for g in f))
    f[2].fill(-(1 << 63))
    f[3].fill((1 << 63) - 1)
    with pytest.raises(ValueError):
        step_vacuum_arrays(f, 2)
    assert all(np.array_equal(a, b) for a, b in zip(f, step_vacuum_arrays(f, law), strict=True))
    f[4][0, 0, 0] = -1
    saved = tuple(g.copy() for g in f)
    with pytest.raises(OverflowError):
        step_vacuum_arrays(f, law)
    assert all(np.array_equal(a, b) for a, b in zip(f, saved, strict=True))


def test_registered_magnetic_diagnostics() -> None:
    from experiments import rm49

    rm49.check_pin(True)
    s = EMState3D.vacuum(5, 3, 2, RULESET_EDGE_CURL_3D)
    s.ex[0][0][0], s.ey[0][0][0], s.ez[1][2][3] = 2, -2, -6
    g = s.step()
    old = tuple(np.array(c, dtype=np.int64) for c in s.grids()[:6])
    new = step_vacuum_arrays(old, s.ruleset)
    inexact = defect = different = 0
    for x, y, z in s._sites():
        for i, curl in enumerate(s.curl_e(x, y, z)):
            b = g.grids()[3 + i][z][y][x]
            inexact += int(curl % 4 != 0)
            defect += int(curl + 4 * b != 0)
            different += int(b != -round(Fraction(curl, 4)))
    assert min(inexact, defect, different) > 0
    assert rm49.face_counts(old, new) == (inexact, defect, different)
    # Isolate B from the deliberately non-solenoidal electric input.
    f = tuple(np.zeros_like(a) for a in new[:3]) + new[3:]
    rm49.check_divergence(f, True)
    f[5][0, 1, 2] += 1
    with pytest.raises(ArithmeticError, match="magnetic"):
        rm49.check_divergence(f, True)
    f[5][0, 1, 2] = 1 << 60
    with pytest.raises(OverflowError):
        rm49.check_divergence(f, True)


def test_lower_guard_negative_curl_wrap() -> None:
    # No large positive word. The two terms add to -2**63 - 8 before
    # division. Wrapping there gives the wrong sign even though all final
    # words fit, so checking only for a final OverflowError is insufficient.
    s = EMState3D.vacuum(3, 3, 2)
    s.ex[0][0][0] = s.ey[0][0][1] = -(1 << 62) - 4
    fields = tuple(np.array(g, dtype=np.int64) for g in s.grids()[:6])
    expected = s.step()
    assert expected.bz[0][0][0] == (1 << 61) + 2
    actual = step_vacuum_arrays(fields, s.ruleset)
    assert actual[5][0, 0, 0] == (1 << 61) + 2
    for a, g in zip(actual, expected.grids()[:6], strict=True):
        assert a.dtype == np.int64 and a.tolist() == g


@pytest.mark.parametrize("law", LAWS_3D)
def test_lower_guard_rejects_true_underflow(law: int) -> None:
    # E is curl-free. The -1 backward difference of By takes Ez below
    # INT64_MIN, with no positive input to activate the upper guard.
    s = EMState3D.vacuum(3, 3, 2, law)
    for plane in s.ez:
        for row in plane:
            row[:] = [-(1 << 63)] * s.width
    s.by[0][0][0] = -1
    fields = tuple(np.array(g, dtype=np.int64) for g in s.grids()[:6])
    with pytest.raises(OverflowError):
        s.step()
    with pytest.raises(OverflowError):
        step_vacuum_arrays(fields, law)


@pytest.mark.parametrize("law", LAWS_3D)
def test_single_negative_face_overflows_backward_difference(law: int) -> None:
    # With E=0, By is unchanged and Ez at x=1 receives 0 - INT64_MIN.
    # Every other input word is zero. An int64 subtraction would wrap.
    s = EMState3D.vacuum(3, 3, 2, law)
    s.by[1][1][0] = -(1 << 63)
    fields = tuple(np.array(g, dtype=np.int64) for g in s.grids()[:6])
    with pytest.raises(OverflowError):
        s.step()
    with pytest.raises(OverflowError):
        step_vacuum_arrays(fields, law)
    assert all(a.tolist() == g for a, g in zip(fields, s.grids()[:6], strict=True))
    # One unit inside the endpoint must produce an exact, representable value.
    fields[4][1, 1, 0] += 1
    assert step_vacuum_arrays(fields, law)[2][1, 1, 1] == (1 << 63) - 1
