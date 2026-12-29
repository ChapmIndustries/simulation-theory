"""XB-17. Third-stroke model and first-impulse scoring for signed surface inputs."""

from dataclasses import dataclass
from fractions import Fraction as F
from hashlib import sha256
from pathlib import Path

from simtheory import momentum_ledger as ml
from simtheory.contracts import free_recoil as law

PIN = "c93bdeeb92e83a1a68ffbf989441869e219cd39f719bdf4973aeae978f7037ca"
ORIGINAL = (4, 6, 8, 10)
RADII = ORIGINAL + (5, 7, 9, 11)
STOP = 13
CASES = tuple((mode, q) for mode in ("pulse", "live", "frozen", "neutral") for q in (4, 8))
J1 = F(1, 244), F(-11, 244)
J2 = F(181, 14884), F(-649, 14884)
P2 = F(-660, 3631696), F(-1331, 3631696)
ELECTRIC = F(-12, 59536), F(-132, 59536)
CIC = 2**24
Current = dict[law.Link, F]


def check_plan(path: Path) -> None:
    if sha256(path.read_bytes()).hexdigest() != PIN:
        raise ValueError("XB-17 registration mismatch")


def scale(v: law.Vec, n: int) -> law.Vec:
    return v[0] * n, v[1] * n


def pulse(r: int) -> law.Vec:
    """Scaled common-value comparator. No pulse measurements are read."""
    return F(-2233 - 549*r, 3631696), F(-16511 - 6039*r, 3631696)


@dataclass(frozen=True)
class Prediction:
    grid: law.Site
    bin3: int
    third: Current
    offset: law.Vec


def predict(mode: str, q: int) -> Prediction:
    """Pure source model from settings alone. No mesh, history or law helpers."""
    if (mode, q) not in CASES:
        raise ValueError("unregistered history")
    if mode == "neutral":
        return Prediction((0, 0), 4096, {}, law.ZERO)
    grid = (-12, -24) if q == 4 else (-3, -6)
    a, b = F(-grid[0], CIC), F(-grid[1], CIC)
    h = -1 if mode == "pulse" else 4095 if (mode, q) == ("live", 4) else 4096
    east, north = law.ZERO
    if h > 0:
        c, d = 60*45056 - 11*h, 11*45056 + 60*h
        den = 2*(c*c + d*d)
        east, north = F(d*d, den), F(-c*d, den)
    u, v = J1
    # Change the pivot links, then transport each net charge west and south.
    current: Current = {(0, 0, 0): east-u-J2[0], (1, 0, 0): north-v-J2[1]}

    def add(key: law.Link, amount: F) -> None:
        current[key] = current.get(key, F(0)) + amount

    for x, y, w in ((0, 0, -east-north), (1, 0, east), (0, 1, north)):
        add((0, x-1, y), -a*w)
        add((1, x-1, y-1), -a*b*w)
        add((1, x, y-1), -(1-a)*b*w)
    shift = 2*b*(u*(1-a)*east - v*a*north), 2*v*a*north
    return Prediction(grid, h, {k: val for k, val in current.items() if val}, shift)


def source_ok(s: law.State, p: Prediction) -> bool:
    if s.mode == "neutral":
        return not s.j and s.X == law.ZERO
    if s.t > 3:
        hi = 1 if s.t == 4 else 2
        return all(-1 <= x <= hi and -1 <= y <= hi for _, x, y in s.j)
    j = {k: F(v, s.F) for k, v in s.j.items()}
    if s.t == 3:
        return (s.h == p.bin3 and law.snapshot(s.X) == p.grid
                and s.X == (P2[0]/(16*s.Q**2), P2[1]/(16*s.Q**2)) and j == p.third)
    x, y = J1 if s.t == 1 else J2
    return (s.h == 4096 and j == {(0, 0, 0): x, (1, 0, 0): y}
            and s.P == (law.ZERO if s.t == 1 else P2))


def balanced(b: ml.Balance) -> bool:
    return b.kick_error == b.field_error == b.routing == b.remainder == law.ZERO


@dataclass(frozen=True)
class Result:
    first: int | None
    value: law.Vec
    timing: bool
    exact: bool
    split: bool
    band: bool
    common: bool

    @property
    def hit(self) -> bool:
        return self.timing and self.exact and self.split and self.band


def score(rows: list[ml.Balance], target: law.Vec | None) -> Result:
    if len(rows) != STOP or any(row.radius != rows[0].radius for row in rows):
        raise ValueError("incomplete or mixed cut")
    r = rows[0].radius
    first = next((t for t, row in enumerate(rows, 1) if row.flux != law.ZERO), None)
    if target is None:
        quiet = all(row.electric_flux == row.magnetic_flux == law.ZERO for row in rows)
        return Result(first, law.ZERO if first is None else scale(rows[first-1].flux, 16**r),
                      first is None, first is None, quiet, True, False)
    if first is None:
        return Result(None, law.ZERO, False, False, False, False, False)
    arrival = rows[first-1]
    value = scale(arrival.flux, 16**r)
    split = (scale(arrival.electric_flux, 16**r) == ELECTRIC
             and scale(arrival.magnetic_flux, 16**r) == ml.sub(target, ELECTRIC))
    return Result(first, value, first == r+2, value == target, split,
                  F(1, 10000) <= max(map(abs, value)) <= F(1, 10), value == pulse(r))
