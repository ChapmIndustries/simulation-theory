"""Supplementary exact check of the live source, independent of the mesh.

This is an observer, outside the registration. The drive kernel and terminal
path counts are the existing independent XB-13 checks for an infinite plane.
"""
from fractions import Fraction

import pytest
from test_massive_green import matrices, terminal


def records(Q, count):
    # Encode the density direction directly at scale d. Accumulate the
    # positive signed debit numerator (loss) at scale 2d². No spinor.
    x, y, d = 4, 0, 4
    ex = ey = loss = 0
    impulses = []
    kernel = matrices(count)
    for t in range(1, count+1):
        # Halves round up even when written as a deficit.
        index = 256 - (128*loss + Q**2*d*d//2 - 1)//(Q**2*d*d)
        a = 256*11
        m, c, s = a*a+index**2, a*a-index**2, 2*a*index
        u, v = c*x-s*y, s*x+c*y
        jx, jy = m*x-u, m*y-v
        x, y, d = 4*u, 4*v, 4*m*d
        assert x*x+y*y == d*d
        impulses.append((jx, jy, m))
        fx = fy = 0
        for (ix, iy, scale), (diag, cross) in zip(impulses, reversed(kernel[:t]), strict=True):
            fx = scale*fx + ix*diag+iy*cross
            fy = scale*fy + iy*diag+ix*cross
        work = (4*m*ex+fx)*jx + (4*m*ey+fy)*jy
        loss = 16*m*m*loss-work
        ex, ey = fx, fy
        den = 2*d*d
        # terminal() reads den-k as the field cost, not the actual fuel.
        yield t, index, den-loss, den, work, jx, jy, m, x, y, d


@pytest.mark.parametrize("Q", [4, 8])
def test_exact_launch_prefix(Q):
    from simtheory.contracts.near_far import coin, start, step

    state = start(f"live{Q}")
    for t, index, rem, den, w, _, _, _, x, y, d in records(Q, 12):
        assert index == coin(state)
        state = step(state)
        assert state.t == t
        assert (den-rem)*4*state.D**2 == den*state.field
        assert w*4*state.D**2 == den*state.work
        assert x*state.D == d*(state.D-4*state.psi[1]**2)
        assert y*state.D == d*(state.D-8*state.psi[3]**2)


def summary(Q):
    rows = list(records(Q, 216))
    loss = [Fraction(den-rem, den) for _, _, rem, den, *_ in rows]
    bins = [h for _, h, *_ in rows]
    print("Q", Q, "min bin", min(bins), "first change",
          next((t for t, h in enumerate(bins, 1) if h != 256), None),
          "bin threshold", Q**2/512, "max loss", float(max(loss)), "at", loss.index(max(loss))+1,
          "terminal loss", float(loss[-1]), "cold R8 R16", *map(float, terminal(rows)), flush=True)


if __name__ == "__main__":
    for charge_denominator in (4, 8):
        summary(charge_denominator)
