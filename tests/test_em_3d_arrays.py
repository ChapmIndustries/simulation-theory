"""The optional six-field vacuum accelerator must reproduce scalar integer updates."""

import random

import pytest

from simtheory.contracts.lattice_em_3d import EMState3D, step_vacuum_arrays

np = pytest.importorskip("numpy")


def test_vacuum_differential() -> None:
    rng = random.Random(4908)
    checked = 0
    for d in (1, 2, 5):
        for scale in (9, 2**43, 2**59):
            state = EMState3D.vacuum(7, 4, d)
            for g in state.grids()[:6]:
                for p in g:
                    for row in p:
                        row[:] = [rng.randint(-scale, scale) for _ in row]
            fields = tuple(np.array(g, dtype=np.int64) for g in state.grids()[:6])
            for _ in range(16):
                new = step_vacuum_arrays(fields)
                for a, g in zip(fields, state.grids()[:6], strict=True):
                    assert a.tolist() == g
                state = state.step()
                for a, g in zip(new, state.grids()[:6], strict=True):
                    assert a.dtype == np.int64 and a.tolist() == g
                fields = new
                checked += 1
    print(f"vacuum differential: {checked} complete six-field transitions")


def test_array_checks_and_extremes() -> None:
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
    assert all(np.array_equal(a, b) for a, b in zip(f, step_vacuum_arrays(f), strict=True))
    f[4][0, 0, 0] = -1
    saved = tuple(g.copy() for g in f)
    with pytest.raises(OverflowError):
        step_vacuum_arrays(f)
    assert all(np.array_equal(a, b) for a, b in zip(f, saved, strict=True))
