"""Four-site targets from CONTRACT_Schwinger_v0.2, sections 2-4 and 7.

Run directly with Python. Line 1 is compact sorted JSON with reduced n/d
strings. Line 2 hashes line 1 alone (ASCII, no newline) with BLAKE2b-256.
Amplitudes are pairs of Fractions, indexed by the integer outcome.
"""

import json
from fractions import Fraction
from hashlib import blake2b

SITES = 4
TRIPLE = (40, 9, 41)
HOP, MASS, FIELD = 2, 1, 2
TICKS = (2, 3, 4, 5, 6, 7)
FIELD_TICKS = (3, 4, 5, 6, 7)
OUTCOMES = range(1 << SITES)
VACUUM = sum(1 << n for n in range(0, SITES, 2))
ONE = (Fraction(1), Fraction(0))


def observables(x):
    """Return total charge, P and E. Bit zero is the rightmost bit."""
    charge = particles = energy = 0
    for n in range(SITES):
        z = 1 - 2 * ((x >> n) & 1)
        sign = (-1) ** n
        particles += (1 + sign * z) // 2
        charge += (z + sign) // 2
        if n < SITES - 1:
            energy += charge**2
    return charge, particles, energy


def multiply(a, b):
    x, y = a
    u, v = b
    return x * u - y * v, x * v + y * u


def phase(k):
    """exp(-i k alpha) for a nonnegative integer k."""
    if k < 0:
        raise ValueError("negative multiple")
    a, b, d = TRIPLE
    unit = (Fraction(a, d), Fraction(-b, d))
    value = ONE
    for _ in range(k):
        value = multiply(value, unit)
    return value


def basis(x):
    return tuple(ONE if j == x else (Fraction(0), Fraction(0)) for j in OUTCOMES)


def hop(psi, n):
    """On unequal bits, take c times this amplitude minus i*s times its partner."""
    c, minus_s = phase(HOP)
    out = list(psi)
    for x, (re, im) in enumerate(psi):
        if ((x >> n) & 3) in (1, 2):
            u, v = psi[x ^ (3 << n)]
            out[x] = (c * re - minus_s * v, c * im + minus_s * u)
    return tuple(out)


def diagonal(psi, field):
    out = []
    for x, amplitude in enumerate(psi):
        _, p, e = observables(x)
        out.append(multiply(amplitude, phase(MASS * p + field * e)))
    return tuple(out)


def step(psi, field, *, drop=False):
    for n in (0, 2, 1):
        psi = hop(psi, n)
    return psi if drop else diagonal(psi, field)


def state(tick, field=FIELD, *, drop_last=True):
    if tick < 0:
        raise ValueError("negative tick")
    psi = basis(VACUUM)
    for t in range(1, tick + 1):
        psi = step(psi, field, drop=drop_last and t == tick)
    return psi


def probabilities(psi):
    return tuple(re * re + im * im for re, im in psi)


def density(probs):
    total = sum(p * observables(x)[1] for x, p in enumerate(probs))
    return Fraction(total, SITES)


def ratio(q):
    return f"{q.numerator}/{q.denominator}"


def targets(tick):
    row = {}
    for name, key, field in (
        ("model", "density", FIELD),
        ("field_free", "field_free_density", 0),
    ):
        probs = probabilities(state(tick, field))
        row[name] = {format(x, "04b"): ratio(p) for x, p in enumerate(probs)}
        row[key] = ratio(density(probs))
    return row


def canonical():
    data = {
        "parameters": {
            "sites": SITES,
            "triple": TRIPLE,
            "hop": HOP,
            "mass": MASS,
            "field": FIELD,
            "ticks": TICKS,
            "field_ticks": FIELD_TICKS,
        },
        "targets": {str(t): targets(t) for t in TICKS},
    }
    return json.dumps(data, sort_keys=True, separators=(",", ":")).encode("ascii")


if __name__ == "__main__":
    payload = canonical()
    print(payload.decode("ascii"))
    print("BLAKE2b-256", blake2b(payload, digest_size=32).hexdigest())
