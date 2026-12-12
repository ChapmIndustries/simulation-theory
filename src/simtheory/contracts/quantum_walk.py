"""Exact integer Hadamard quantum walk on a line (draft CONTRACT_QuantumWalk_v0.1, docs/contracts/).

Why this exists: the quantum track needs an exact classical reference that hardware runs can be
compared with, and the ledger needs integer state. The Hadamard coin is (1/sqrt2)[[1, 1], [1, -1]],
so after t steps every amplitude is (Gaussian integer) / sqrt2^t. Store the Gaussian integers and
the step count; nothing is ever rounded. Unitarity becomes an exact integer identity:

    sum over x and coin of |a|^2 == 2^t * (initial norm)

Cell x holds two complex amplitudes (L, R) as integer pairs (re, im). One tick is coin then shift
and reads only the two neighbours, so the rule is local and cone mode applies unchanged:

    L'(x) = L(x+1) + R(x+1)        (moves left)
    R'(x) = L(x-1) - R(x-1)        (moves right)

The physical amplitude is the stored integer divided by sqrt(2^t * n0), n0 the initial integer norm.
"""

from __future__ import annotations

from dataclasses import dataclass
from fractions import Fraction

GInt = tuple[int, int]  # Gaussian integer re + i*im


def _add(a: GInt, b: GInt) -> GInt:
    return (a[0] + b[0], a[1] + b[1])


def _sub(a: GInt, b: GInt) -> GInt:
    return (a[0] - b[0], a[1] - b[1])


def norm2(a: GInt) -> int:
    return a[0] * a[0] + a[1] * a[1]


ZERO: GInt = (0, 0)


@dataclass(frozen=True)
class Walk:
    """State after `t` ticks: {x: (L, R)}; physical amplitude = stored / sqrt(2^t * n0); initial norm `n0`."""

    t: int
    cells: dict[int, tuple[GInt, GInt]]
    n0: int

    @classmethod
    def start(cls, left: GInt = (1, 0), right: GInt = (0, 0)) -> Walk:
        """Walker at x = 0 with coin amplitudes (left, right), unnormalised Gaussian integers.

        (1, 0), (0, 0) is coin |L>; (1, 0), (0, 1) is the symmetric start (|L> + i|R>), norm 2.
        """
        n0 = norm2(left) + norm2(right)
        if n0 == 0:
            raise ValueError("initial state has zero norm")
        return cls(0, {0: (left, right)}, n0)

    def get(self, x: int) -> tuple[GInt, GInt]:
        return self.cells.get(x, (ZERO, ZERO))

    def step(self) -> Walk:
        out: dict[int, tuple[GInt, GInt]] = {}
        xs: set[int] = set()
        for x in self.cells:
            xs.update((x - 1, x + 1))
        for x in xs:
            l1, r1 = self.get(x + 1)
            l0, r0 = self.get(x - 1)
            new_l = _add(l1, r1)
            new_r = _sub(l0, r0)
            if new_l != ZERO or new_r != ZERO:
                out[x] = (new_l, new_r)
        return Walk(self.t + 1, out, self.n0)

    def unstep(self) -> Walk:
        """Exact inverse tick (A = [[1, 1], [1, -1]] satisfies A^2 = 2I; the factor 2 divides exactly)."""
        if self.t == 0:
            raise ValueError("cannot reverse past the initial tick")
        out: dict[int, tuple[GInt, GInt]] = {}
        xs: set[int] = set()
        for x in self.cells:
            xs.update((x - 1, x + 1))
        for x in xs:
            a = self.get(x - 1)[0]   # L'(x-1) = L(x) + R(x)
            b = self.get(x + 1)[1]   # R'(x+1) = L(x) - R(x)
            s, d = _add(a, b), _sub(a, b)
            if any(v % 2 for v in s + d):
                raise ValueError("state is not the image of an integer walk state")
            new = ((s[0] // 2, s[1] // 2), (d[0] // 2, d[1] // 2))
            if new != (ZERO, ZERO):
                out[x] = new
        return Walk(self.t - 1, out, self.n0)

    # -- observables, all exact ----------------------------------------------------------
    def weight(self) -> int:
        """sum |stored|^2; equals 2^t * n0 exactly (unitarity)."""
        return sum(norm2(l) + norm2(r) for l, r in self.cells.values())

    def probability(self, x: int) -> Fraction:
        l, r = self.get(x)
        return Fraction(norm2(l) + norm2(r), (2 ** self.t) * self.n0)

    def distribution(self) -> dict[int, Fraction]:
        return {x: self.probability(x) for x in sorted(self.cells)}

    def moments(self) -> tuple[Fraction, Fraction]:
        """Exact mean and variance of position."""
        d = self.distribution()
        mean = sum((x * p for x, p in d.items()), Fraction(0))
        var = sum((x * x * p for x, p in d.items()), Fraction(0)) - mean * mean
        return mean, var


def run(ticks: int, left: GInt = (1, 0), right: GInt = (0, 0)) -> Walk:
    w = Walk.start(left, right)
    for _ in range(ticks):
        w = w.step()
    return w


def classical_variance(ticks: int) -> int:
    """A classical unbiased random walk has variance t (diffusive); the quantum walk's grows as t^2."""
    return ticks
