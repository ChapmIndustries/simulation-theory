"""Post-run oracle for the two registered dipoles, independent of grid code.

Compute central Yee response with exact lattice path counts. Compare to
the printed mechanical records, not to any new acceptance threshold.
This does not check detector fields. Nothing here defines a ledger law.
"""

from fractions import Fraction as F
from math import atan2, comb

import pytest


def paths(k, x, y):
    """Independent ±1 walks in x+y and x−y."""
    a, b = k+x+y, k+x-y
    if a % 2 or b % 2 or min(a, b) < 0 or max(a, b) > 2*k:
        return 0
    return comb(k, a//2)*comb(k, b//2)


def drive_kernel(ticks):
    """R_l=(diagonal, off-diagonal) for E at the tail, lag l.

    The new electric field is -J for an impulse. Subsequent magnetic
    responses are h_l*C J. With A the adjacency, h_l=P_l(A)/4^l
    and P_{l+1}=(4+A)P_l−16P_{l-1}. Apply C* and accumulate.
    The response is image-free at this tail for the requested lags.
    """
    counts = [[paths(i, x, y) for i in range(ticks)] for x, y in ((0, 0), (1, 0), (1, 1))]
    prev, p = [0]*ticks, [1]+[0]*(ticks-1)
    diag, cross = F(-1), F(0)
    yield diag, cross
    for lag in range(1, ticks):
        a, b, c = [sum(p[k]*v[k] for k in range(lag)) for v in counts]
        diag += F(2*(a-b), 4**lag)
        cross += F(2*b-c-a, 4**lag)
        yield diag, cross
        prev, p = p, [4*p[k]+(p[k-1] if k else 0)-16*prev[k] for k in range(ticks)]


def history(bias, ticks=128):
    kernels = list(drive_kernel(ticks))
    memory = [(a+c, b+d) for (a, b), (c, d) in zip(kernels, kernels[1:])]
    currents = []
    x, y = F(1), F(0)
    for _ in range(ticks):
        # Past impulses alone give E_old+E'_free. Include today's
        # impulse in the diagonal of the velocity solve.
        a, b = 256*x, 256*y
        for (jx, jy), (diag, cross) in zip(reversed(currents), memory):
            a += diag*jx + cross*jy
            b += diag*jy + cross*jx
        level = 256*(1-x*x-y*y) // 1
        c = bias * F(512+level, 256)
        norm = 257**2+c**2
        jx, jy = (257*a-c*b)/norm, (257*b+c*a)/norm
        currents.append((jx, jy))
        xx, yy = 2*jx-x, 2*jy-y
        k = 32*(xx*xx+yy*yy)
        turn = atan2(float(x*yy-y*xx), float(x*xx+y*yy))
        yield k, turn
        x, y = xx, yy


def test_first_four_point_responses():
    assert list(drive_kernel(4)) == [
        (-1, 0), (F(-1, 2), F(-1, 4)), (F(-1, 8), F(-3, 8)), (F(-1, 4), F(-7, 32))
    ]


@pytest.mark.parametrize("bias,energy,early,late", [
    (15, [31.5105528089, 18.4776733432, 19.1243388451, 21.4120980729, 13.278724537],
     0.287147056863, 0.314634231986),
    (20, [31.5156173779, 26.9213482386, 22.5986536283, 18.1457196864, 12.7359784636],
     0.356708608216, 0.402621269554),
])
def test_full_window_mechanics(bias, energy, early, late):
    k, step = zip(*history(bias))
    assert [float(f"{float(k[i]):.12g}") for i in (0, 31, 63, 95, 127)] == energy
    assert float(f"{sum(step[:32])/32:.12g}") == early
    assert float(f"{sum(step[-32:])/32:.12g}") == late
