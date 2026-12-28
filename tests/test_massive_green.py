"""Supplementary independent path-count check of the pivot, not a gate.

Use the infinite-plane impulse responses of XB-12. Reconstruct the centre
from its double-angle rotation, without a spinor or Yee arrays. No value
from this calculation feeds the rule or the forecast.
"""

import hashlib
import math
from functools import cache

import pytest
from test_reaction_green import drive_kernel


@cache
def matrices(count):
    rows = []
    for t, row in enumerate(drive_kernel(count)):
        x, y = (v*4**t for v in row)
        assert x.denominator == y.denominator == 1
        rows.append((int(x), int(y)))
    return rows


def replay(n, count=240):
    kernel = matrices(count)
    # (X,Y)/D is (1-4p_x,1-4p_y). Store signed work over 2D².
    X, Y, D, k = 4, 0, 4, 32
    ex = ey = 0
    history = []
    for t in range(1, count+1):
        a = 256*n
        b = (128*k+D**2//2)//D**2
        assert 0 < b <= 256
        m = a*a+b*b
        u, v = a*a-b*b, 2*a*b
        nx, ny = u*X-v*Y, v*X+u*Y
        jx, jy = m*X-nx, m*Y-ny
        X, Y, D = 4*nx, 4*ny, 4*m*D
        assert X*X+Y*Y == D*D
        history.append((jx, jy, m))
        # Product of subsequent m's represents D_now / (4^lag D_then).
        # Fold lags from oldest to newest to share these multiplications.
        fx = fy = 0
        for lag, (dx, dy, scale) in zip(range(t-1, -1, -1), history, strict=True):
            r, s = kernel[lag]
            fx = scale*fx + r*dx + s*dy
            fy = scale*fy + r*dy + s*dx
        work = (4*m*ex + fx)*jx + (4*m*ey + fy)*jy
        k = 16*m*m*k + work
        ex, ey = fx, fy
        yield t, b, k, 2*D*D, work, jx, jy, m, X, Y, D


def terminal(records):
    """Exact exterior energies via terminal interior, no flux integration.

    P_l(A)/4^l is the impulse response for B to curl J. With A grid
    adjacency, Q_l=4 Q_(l-1)+P_l integrates that B to reconstruct E.
    Accumulate the coefficients for both inputs first. Evaluate powers
    of A on the origin by counting the walks in the rotated coordinates.
    """
    from fractions import Fraction
    from test_reaction_green import paths

    t, _, k, den, *_, X, Y, D = records[-1]
    assert den == 2*D**2
    polynomials = [[0]*t for _ in range(4)]
    prev, p, q = [0]*t, [1]+[0]*(t-1), [0]*t
    factor = 1
    for lag, row in enumerate(reversed(records)):
        jx, jy, m = row[5:8]
        assert row[-1]*4**lag*factor == D
        if lag:
            q = [4*a+b for a, b in zip(q, p, strict=True)]
            for poly, j, f in zip(polynomials, (jx, jy, jx, jy), (p, p, q, q), strict=True):
                w = j*factor
                for r in range(lag):
                    poly[r] += w*f[r]
            prev, p = p, [4*p[r] + (p[r-1] if r else 0) - 16*prev[r] for r in range(t)]
        factor *= m

    @cache
    def evaluate(x, y):
        counts = [paths(r, x, y) for r in range(t)]
        return tuple(sum(v*w for v, w in zip(f, counts, strict=True)) for f in polynomials)

    def at(x, y):
        return evaluate(*sorted((abs(x), abs(y))))

    @cache
    def potential(x, y, offset=2):
        z = at(x, y)
        return (z[offset]-at(x, y+1)[offset] +
                at(x+1, y)[offset+1]-z[offset+1])

    @cache
    def electric(x, y):
        a = potential(x, y)
        jx, jy = ((D-X)//4, -Y//4) if (x, y) == (0, 0) else (0, 0)
        return a-potential(x, y-1)-jx, potential(x-1, y)-a-jy

    def exterior(r):
        inside = 0
        for y in range(-r, r):
            for x in range(-r, r):
                b = potential(x, y, 0)
                bottom, left = electric(x, y)
                right, top = electric(x+1, y)[1], electric(x, y+1)[0]
                inside += (bottom**2+left**2+right**2+top**2 +
                           8*b*b-2*b*(bottom+right-top-left))
        return Fraction(den-k, den) - Fraction(inside, 4*D*D)

    return tuple(exterior(r) for r in (8, 16))


def summary(n):
    records = list(replay(n))
    turns = [2*math.atan2(h, 256*n) for _, h, *_ in records]
    payments = [-w/den for _, _, _, den, w, *_ in records]

    def mean(series):
        m = len(series)
        # Equivalent cos expansion of normalized sin^4 weights.
        def weight(j):
            a = math.tau*(j+.5)/m
            return (3-4*math.cos(a)+math.cos(2*a))/(3*m)
        return math.fsum(x*weight(i) for i, x in enumerate(series))

    a, b = mean(turns[:160]), mean(turns[80:])
    table = {t: f"{k/d:.12f}" for t, _, k, d, *_ in records if t % 40 == 0 or t <= 3}
    # Descriptive split on the plane, outside the registered decisions.
    # Project only a copy of the reconstructed displacement, never the law.
    longitudinal = [0.]
    for *_, X, Y, D in records:
        x, y = (D-X)/(4*D), -Y/(4*D)
        longitudinal.append((x*x+y*y)/4+(.5-1/math.pi)*x*y)
    increments = [v-u for u, v in zip(longitudinal[:-1], longitudinal[1:], strict=True)]
    transverse = [p-l for p, l in zip(payments, increments, strict=True)]
    digest = hashlib.sha256("".join(f"{h}\n" for _,h,*_ in records).encode()).hexdigest()
    return dict(n=n, K=table, loss=mean(payments)/65536, early=a, late=b, drift=b-a,
                credits=sum(x < 0 for x in payments), bins_sha256=digest,
                H_L=longitudinal[-1], H_T=math.fsum(transverse), weighted_T=mean(transverse)/65536,
                outside=[float(x) for x in terminal(records)])


@pytest.mark.parametrize("n", [11, 14])
def test_every_fraction_on_prefix(n):
    from simtheory.contracts.massive_walker import start, step

    state = start(n)
    from fractions import Fraction

    small = list(replay(n, 22))
    for t, _h, k, den, w, *_, x, y, d in small:
        state = step(state)
        assert state.t == t and k*4*state.D**2 == state.k*den
        assert w*4*state.D**2 == state.work*den
        assert x*state.D == (state.D-4*state.psi[1]**2)*d
        assert y*state.D == (state.D-8*state.psi[3]**2)*d
    assert terminal(small) == tuple(Fraction(v, 4*state.D**2) for v in state.outside)


if __name__ == "__main__":
    for guide in (11, 14):
        print(summary(guide))
