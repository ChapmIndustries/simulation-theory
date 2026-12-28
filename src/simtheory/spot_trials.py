"""Registered challenge schedule, fixed pre-commit faults and exact count intervals."""

from __future__ import annotations

import hmac
from dataclasses import dataclass
from fractions import Fraction
from math import comb

from .contracts.lattice_em import EMState
from .em_spot import SIDES, sample_limit
from .ledger import u64


@dataclass(frozen=True)
class Session:
    side: int
    blocks: int
    k: int | None  # None selects the fork experiment, never live mode
    repeat_key: bytes | None = None

    def __post_init__(self) -> None:
        if type(self.side) is not int or self.side not in SIDES:
            raise ValueError("unsupported side")
        if type(self.blocks) is not int or not 1 <= self.blocks <= (500 if self.k is None else 32):
            raise ValueError("bad block count")
        if self.k is not None and (type(self.k) is not int or not 1 <= self.k <= sample_limit(self.side)):
            raise ValueError("bad sample size")
        if self.repeat_key is not None and (
            self.k is not None or type(self.repeat_key) is not bytes or len(self.repeat_key) != 32
        ):
            raise ValueError("repeat key only for trial reproduction")

    def rows(self) -> tuple[tuple[int, int], ...]:
        """The last proposal alone advances. The schedule is local to each end."""
        if self.k is not None:
            return ((0, self.k),)
        return tuple((m, k) for m in (1, self.side**2 // 16) for k in (1, 8, 16)) + ((0, 16),)


def trial_nonce(key: bytes, serial: int) -> bytes:
    return hmac.digest(key, b"JC01-trial" + u64(serial), "sha256")


def corrupt(clean: EMState, row: int, m: int) -> tuple[EMState, set[int]]:
    """Change exactly m Bz owners in a private fork, before the challenge."""
    n = clean.width * clean.height
    if not 1 <= m <= n or clean.tick < 1:
        raise ValueError("bad corruption count or height")
    start = 37 * (clean.tick - 1) + 97 * row
    errors = {(start + i) % n for i in range(m)}
    fork = clean.copy()
    for i in errors:
        fork.bz[i // clean.width][i % clean.width] ^= 1
    return fork, errors


def probability(n: int, m: int, k: int) -> Fraction:
    if not 0 <= m <= n or not 1 <= k <= n:
        raise ValueError("bad population")
    return 1 - Fraction(comb(n - m, k), comb(n, k))


def band(count: int, p: Fraction) -> tuple[int, int]:
    """Smallest integer CDF crossings at 1/200 and 199/200 without rounding."""
    if not 0 <= p <= 1 or count < 1:
        raise ValueError("bad binomial parameters")
    if p == 1:
        return count, count
    a, b = p.numerator, p.denominator - p.numerator
    total = p.denominator**count
    weight = b**count
    cdf = 0
    lower = None
    for d in range(count + 1):
        cdf += weight
        if lower is None and 200 * cdf >= total:
            lower = d
        if lower is not None and 200 * cdf >= 199 * total:
            return lower, d
        weight = (weight * (count - d) * a) // ((d + 1) * b)
    raise AssertionError("incomplete binomial distribution")
