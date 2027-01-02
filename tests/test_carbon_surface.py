"""Rigid-mode removal for a nearly linear four-atom geometry."""

import pytest


def test_nearly_linear_hoco_loses_axial_rotation() -> None:
    np = pytest.importorskip("numpy")
    pytest.importorskip("scipy")
    from experiments import carbon_surface as surface

    # A line has only two rigid rotations. Moving H just off the line
    # resolves the third, with mass-weighted singular value about 3.7e-7.
    # Count the vibrations and check the basis, independent of mode signs.
    for dy, count in ((0.0, 7), (4e-7, 6)):
        xyz = np.array([0., 0., 0., -1.11, 0., 0., 1.63, 0., 0., 2.57, dy, 0.])
        freq, basis = surface._modes(xyz, surface.c.Frame, 1e-4)
        assert freq.shape == (count,) and basis.shape == (count, 12)
        assert np.isfinite(freq).all()
        np.testing.assert_allclose(basis @ basis.T, np.eye(count), atol=1e-12)
