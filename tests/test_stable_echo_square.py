"""TX P2. Check the square solver's relative gate after its correction pass."""

import numpy as np
import pytest

from simtheory import stable_echo as se


@pytest.mark.parametrize("scale", [0.25, 2.0])
@pytest.mark.parametrize("defect, accepted", [(1e-10, True), (1.01e-10, False), (1e-9, False)])
def test_square_relative_ceiling(scale, defect, accepted):
    # The fit uses I, but the independently checked stencil adds two links.
    # Starting from s*e0, one correction leaves x = s*(e0-e1), so the
    # residual is s*defect*e2. Changing s must not move the relative gate.
    stencil = (np.array([0, 1, defect]), np.ones(3), np.zeros(3))
    stats = se.Stats()
    args = (np.eye(3), [scale, 0, 0], stats, "square", stencil)
    if accepted:
        se.solve(*args)
        assert stats.rows["square"][2:] == (defect, scale * defect)
    else:
        with pytest.raises(ArithmeticError, match="square relative residual"):
            se.solve(*args)
        assert not stats.rows
