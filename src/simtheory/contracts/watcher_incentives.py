"""Exact NC single-admission payoffs and deterministic stake transfers.

The coordinator supplies authenticated events. No network, randomness,
floating point, fees in real assets or changes to the physical ledger.
"""

from __future__ import annotations

from dataclasses import dataclass, replace
from fractions import Fraction
from math import comb

BOND, REWARD, DEPOSIT, COST = 512, 384, 9, 2
K, PREP, WINDOW = 16, 1, 6
ATTEMPTS = WINDOW - PREP


def miss(n: int, m: int) -> Fraction:
    if type(n) is not int or type(m) is not int or not 0 <= m <= n or n < K:
        raise ValueError("bad population")
    return Fraction(comb(n-m, K), comb(n, K))


def delivery(h: int) -> Fraction:
    if type(h) is not int or not 0 <= h <= 2:
        raise ValueError("bad seat count")
    return 1 - Fraction(1, 2**(ATTEMPTS*h))


def _prob(x: Fraction) -> None:
    if type(x) is not Fraction or not 0 <= x <= 1:
        raise ValueError("expected an exact probability")


def posterior(prior: Fraction, u: Fraction) -> Fraction:
    _prob(prior)
    _prob(u)
    admitted = 1 - prior + prior*u
    if not admitted:
        raise ValueError("no admissions")
    return prior*u / admitted


def gross(others: int) -> Fraction:
    if type(others) is not int or others not in (0, 1):
        raise ValueError("bad rival count")
    return REWARD * delivery(others+1) / (others+1)


def value(prior: Fraction, u: Fraction, others: int) -> Fraction:
    return posterior(prior, u) * gross(others) - COST


def threshold(u: Fraction, others: int) -> Fraction:
    """Strict entry needs a prior above this boundary."""
    _prob(u)
    return COST / (COST + u*(gross(others)-COST))


def entry(prior: Fraction, u: Fraction) -> tuple[int, int]:
    """One pure best-response profile with seat 0 priority if asymmetric."""
    if value(prior, u, 0) <= 0:
        return (0, 0)
    if value(prior, u, 1) <= 0:
        return (1, 0)
    return (1, 1)


def first(mask0: int, mask1: int, order: int) -> int | None:
    """Slot one is preparation. Low bit first in the five delivery slots."""
    if (any(type(m) is not int or not 0 <= m < 1 << ATTEMPTS for m in (mask0, mask1))
            or type(order) is not int or order not in (0, 1)):
        raise ValueError("bad delivery trace")
    masks = (mask0, mask1)
    for bit in range(ATTEMPTS):
        for seat in (order, 1-order):
            if masks[seat] & (1 << bit):
                return seat
    return None


def seat_id(i: int) -> None:
    if type(i) is not int or i not in (0, 1):
        raise ValueError("invalid seat")


@dataclass(frozen=True)
class Funds:
    """At admission B is locked and each seat has D reserved for one call.

    Work cost is utility only. The reserve receives every unawarded unit.
    """

    locked: int = BOND
    producer: int = 0
    seats: tuple[int, int] = (DEPOSIT, DEPOSIT)
    reserve: int = 0

    def __post_init__(self):
        amounts = (self.locked, self.producer, *self.seats, self.reserve)
        if (any(type(x) is not int or x < 0 for x in amounts)
                or sum(amounts) != BOND + 2*DEPOSIT):
            raise ValueError("invalid settlement")

    def _eligible(self, i: int) -> None:
        seat_id(i)
        if self.locked != BOND or self.seats[i] != DEPOSIT:
            raise ValueError("closed or spent")

    def _pay(self, i: int, amount: int) -> tuple[int, int]:
        a, b = self.seats
        return (a+amount, b) if i == 0 else (a, b+amount)

    def false(self, i: int) -> Funds:
        self._eligible(i)
        return replace(self, seats=self._pay(i, -DEPOSIT), reserve=self.reserve+DEPOSIT)

    def proved(self, i: int) -> Funds:
        self._eligible(i)
        return replace(self, locked=0, seats=self._pay(i, REWARD), reserve=self.reserve+BOND-REWARD)

    def mature(self, result: str) -> Funds:
        if self.locked != BOND or result not in ("finalized", "rejected"):
            raise ValueError("no maturity decision")
        if result == "finalized":
            return replace(self, locked=0, producer=BOND)
        return replace(self, locked=0, reserve=self.reserve+BOND)
