"""Two real tones and an offset on consecutive ticks. Offline analysis only.

The input boundary accepts exact rationals, including unreduced integer
pairs. Division here is the first binary64 operation on any field sample.
No contract imports this module. There is no frequency prior or fallback.
"""

from __future__ import annotations

from collections.abc import Iterable, Sequence
from dataclasses import dataclass
from fractions import Fraction
from math import acos, cos, fsum, hypot, isfinite, pi, sin, sqrt, tau

Sample = int | Fraction | tuple[int, int]
Vector = list[float]


@dataclass(frozen=True)
class Spectrum:
    """Frequencies in radians per tick, amplitudes and RMS in input units."""

    slow: float
    fast: float
    dc: float
    slow_amplitude: float
    fast_amplitude: float
    rms: float

    @property
    def period(self) -> float:
        return tau / self.slow


def _read(value: Sample) -> float:
    if isinstance(value, Fraction):
        n, d = value.numerator, value.denominator
    elif type(value) is int:
        n, d = value, 1
    elif isinstance(value, tuple) and len(value) == 2:
        n, d = value
    else:
        raise TypeError("expected an exact rational")
    if type(n) is not int or type(d) is not int:
        raise TypeError("plain integer pair required")
    if d <= 0:
        raise ValueError("positive denominator required")
    try:
        result = n / d  # Python handles ratios whose two operands both exceed DBL_MAX.
    except OverflowError as exc:
        raise ValueError("sample outside analysis range") from exc
    if not isfinite(result) or (n and not result):
        raise ValueError("sample outside analysis range")
    return result


def _dot(x: Vector, y: Vector) -> float:
    return fsum(a * b for a, b in zip(x, y, strict=True))


def _solve(columns: Sequence[Vector], target: Vector) -> Vector:
    """Small tall least-squares problem by reorthogonalized modified Gram-Schmidt."""
    q: list[Vector] = []
    size = len(columns)
    r = [[0.0] * size for _ in columns]
    for j, column in enumerate(columns):
        v = column.copy()
        scale = hypot(*v)
        for _ in range(2):
            for i, basis in enumerate(q):
                a = _dot(basis, v)
                r[i][j] += a
                v = [x - a * y for x, y in zip(v, basis, strict=True)]
        norm = hypot(*v)
        if not isfinite(norm) or norm <= 1e-11 * scale:
            raise ValueError("rank deficient two-tone fit")
        r[j][j] = norm
        q.append([x / norm for x in v])
    coef = [_dot(col, target) for col in q]
    for j in reversed(range(size)):
        coef[j] = (coef[j] - _dot(r[j][j + 1 :], coef[j + 1 :])) / r[j][j]
    return coef


def _prony(y: Vector) -> tuple[float, float]:
    """The symmetric shift L has eigenvalue 2 cos(w). Fit L²d = a Ld + b d."""
    d = [b - a for a, b in zip(y, y[1:])]
    ld = [a + b for a, b in zip(d, d[2:])]
    lld = [a + b for a, b in zip(ld, ld[2:])]
    a, b = _solve([ld[1:-1], d[2:-2]], lld)
    delta = a * a + 4 * b
    if not delta > 0:
        raise ValueError("unresolved Prony roots")
    high, low = (a + sqrt(delta)) / 4, (a - sqrt(delta)) / 4
    if not -1 < low < high < 1:
        raise ValueError("Prony roots outside the oscillatory band")
    return acos(high), acos(low)


@dataclass
class _Model:
    result: Spectrum
    jacobian: list[Vector]
    residual: Vector
    error: float


def _model(y: Vector, t: Vector, slow: float, fast: float, locked: bool) -> _Model:
    cc = [[cos(w * u) for u in t] for w in (slow, fast)]
    ss = [[sin(w * u) for u in t] for w in (slow, fast)]
    cols = [[1.0] * len(y), *cc]
    if not locked:
        cols.extend(ss)
    coef = _solve(cols, y)
    residual = [v - _dot(coef, list(row)) for v, row in zip(y, zip(*cols, strict=True), strict=True)]
    error = _dot(residual, residual)
    amp = []
    for i in range(2):
        a, b = coef[i + 1], 0.0 if locked else coef[i + 3]
        amp.append(hypot(a, b))
        cols.append([u * (b * c - a * s) for u, c, s in zip(t, cc[i], ss[i], strict=True)])
    rms = sqrt(error / len(y))
    if not all(map(isfinite, (coef[0], *amp, error))):
        raise ValueError("nonfinite fit")
    return _Model(Spectrum(slow, fast, coef[0], amp[0], amp[1], rms), cols, residual, error)


def estimate(samples: Iterable[Sample], *, locked: bool = False) -> Spectrum:
    """Fit offset and two tones, with both phases free unless locked to t + 1/2.

    Use locked=True only for the time-symmetric preparation in BC. The
    difference series initializes frequencies. Every original sample enters
    the objective. Re-solve the linear coefficients at each trial frequency.
    """
    y = [_read(value) for value in samples]
    if len(y) < 8:
        raise ValueError("need at least eight consecutive samples")
    t = [i + 0.5 for i in range(len(y))]
    slow, fast = _prony(y)
    current = _model(y, t, slow, fast, locked)
    for _ in range(24):
        ds, df = _solve(current.jacobian, current.residual)[-2:]
        if not (isfinite(ds) and isfinite(df)):
            raise ValueError("nonfinite step")
        if max(abs(ds), abs(df)) <= 1e-12:
            return current.result
        admissible = False
        for _ in range(17):
            s, f = slow + ds, fast + df
            if 0 < s < f < pi:
                admissible = True
                trial = _model(y, t, s, f, locked)
                if trial.error < current.error:
                    current, slow, fast = trial, s, f
                    break
            ds *= 0.5
            df *= 0.5
        else:
            if not admissible:
                raise ValueError("no admissible frequency step")
            return current.result
    raise ValueError("frequency fit did not converge")
