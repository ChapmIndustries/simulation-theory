"""CE-1. --predict needs only the launch weights, never a transition or a BC result."""

import hashlib
from dataclasses import replace
from fractions import Fraction
from functools import cache
from math import prod
from pathlib import Path

from experiments import walk_plasma4 as xb

RUNS = Path(__file__).resolve().parents[1] / "runs"
PLAN = RUNS / "2026-12-26_sign_symmetry_REGISTRATION.md"
TABLE = RUNS / "2026-12-26_sign_symmetry_predictions.tsv"
PIN = "cee23fbe13b46de90721ce1f0447cce712c406c29b7d395adc9581993a94fcf8"
ROOTS = "94d0eb348bddcc305d2491ecdb70dc2fc081f2f7c57fad15ccb8c1be3e076506"
D = prod(9**j + 1 for j in range(6, 18))
N = Fraction(9, 64)


def gaussian(x, y):
    (a, b), (c, d) = x, y
    return a * c - b * d, a * d + b * c


def star(z):
    return z[0], -z[1]


def link(pulse, hop):
    # Round one rational, then extract centered residues. No production phase helpers.
    k = round(Fraction(-3**17 * 355 * hop * pulse, 1808 << 44))
    z = 1, 0
    for j in range(17, 5, -1):
        r = 3**j
        digit = (0, 1, -1)[k % 3]
        k = (k - digit) // 3
        z = gaussian(z, (r * r + 1 - 2 * digit**2, 2 * r * digit))
    assert k == 0 and z[0] ** 2 + z[1] ** 2 == D**2
    return z


@cache
def prediction(m):
    """Numerators of the velocity sums on every x edge over 4 D^4."""
    w = xb.pattern(m)
    a, b = ([link(x, lobe) for x in w] for lobe in (1, 2))

    def even(r):
        z = gaussian(b[r - 1], b[r])
        left = gaussian(a[r - 2], star(a[r]))
        right = gaussian(star(a[r - 1]), a[(r + 1) % 32])
        return gaussian(z, left)[0] - gaussian(z, right)[0]

    values = [even(r) for r in range(32)]
    assert values[0] == 0
    return tuple(-v - values[(r + 1) % 32] for r, v in enumerate(values))


def predictions():
    assert hashlib.sha256(PLAN.read_bytes()).hexdigest() == PIN
    xb.freeze()
    lines = ["m\tmode\tdelta_u_x0_at_3\tdelta_E_x0_at_3"]
    for m, mode in xb.JOBS:
        du = Fraction(prediction(m)[0], 4 * D**4) if mode != 2 else Fraction(0)
        de = -N * du if mode == 0 else Fraction(0)
        lines.append(f"{m}\t{xb.MODES[mode]}\t{du}\t{de}")
    return "\n".join(lines) + "\n"


if __name__ == "__main__":
    import sys

    if sys.argv[1:] != ["--predict"]:
        raise SystemExit("use --predict or run pytest")
    print(predictions(), end="")


def test_frozen_values_and_bc_printing():
    from decimal import Decimal, localcontext

    body = TABLE.read_bytes()
    assert hashlib.sha256(body).hexdigest() == "bad7b249205978e86856f396e300b7d7004f072392685864e628bc4b6375e50e"
    assert predictions().encode() == body
    note = (RUNS / "2026-12-26_spectral_xb34.md").read_text(encoding="utf8")
    with localcontext() as ctx:
        ctx.prec = 50
        for m in (1, 2, 3):
            du = Fraction(prediction(m)[0], 4 * D**4)
            assert du > 0
            j, v = (Decimal(x.numerator) / x.denominator for x in (N * du, du))
            assert f"| {m} | {j:.9e} | {v:.9e} |" in note.splitlines()


def pair(z, parity):
    """Reflection in raw units. The i^r / i^(-r) factor is (-1)^r."""
    def times_i(x):
        return -parity * x[1], parity * x[0]

    def minus_i(x):
        return parity * x[1], -parity * x[0]

    e, n, w, s = z
    return times_i(n), minus_i(e), times_i(s), minus_i(w)


def check_mirror(p, q, shift=None):
    assert p.t == q.t and p.B == q.B and p.L == q.L
    assert not any(p.b) and not any(q.b)
    for r in range(32):
        assert q.rho[r] == p.rho[-r]
        assert q.psi[r].psi == pair(p.psi[-r].psi, (-1) ** r)
        if shift is not None:
            k = (shift + r) % 32
            assert q.psi[r] == p.psi[k] and q.rho[r] == p.rho[k]
    for plus, minus in ((p.e, q.e), (p.v, q.v), (p.j, q.j)):
        for r, (x, y) in enumerate(minus):
            assert x == -plus[-1 - r][0] and y == -plus[1 - r][1]
            assert y == -minus[r - 1][0]
            if shift is not None:
                assert minus[r] == plus[(shift + r) % 32]


def check_edge_sums(p, q, m, mode):
    t = p.t
    weights = p.cfg.pulse
    for plus, minus in ((p.e, q.e), (p.v, q.v), (p.j, q.j)):
        for axis in (0, 1):
            assert sum(weights[r][axis] * (plus[r][axis] + minus[r][axis]) for r in range(32)) == 0
    for r in range(32):
        for axis in (0, 1):
            dj = p.j[r][axis] + q.j[r][axis]
            de = p.e[r][axis] + q.e[r][axis]
            if t <= 2 or m == 0 or mode == 2:
                assert dj == de == 0
            if mode == 1:
                assert de == 0
            if t == 3:
                value = (1 - 2 * axis) * prediction(m)[r - axis] if mode != 2 else 0
                assert dj * 64 * 4 * D**4 == 9 * p.B * value
                assert de == (-dj if mode == 0 else 0)
            if t >= 3 and m and mode != 2:
                # Additional regression from BC's recorded counts, beyond the prediction.
                assert dj != 0 and (mode == 1 or de != 0)


def test_asymmetric_input_requires_reflecting_the_preparation():
    # Not a cosine or a half-period translate. Reversing the sign alone
    # cannot give the reflected partner even at genesis.
    w = tuple((r + 1) ** 3 << 14 for r in range(32))
    launch = xb.launch(0, 0).cfg

    def start(a):
        return replace(launch, pulse=tuple((x, -a[r - 1]) for r, x in enumerate(a))).start()

    p, q = start(w), start(tuple(-x for x in reversed(w)))
    assert q.e[0][0] != -p.e[0][0]
    for t in range(9):
        if t:
            p, q = p.step(), q.step()
        check_mirror(p, q)


def test_full_replay():
    assert hashlib.sha256(PLAN.read_bytes()).hexdigest() == PIN
    xb.freeze()
    stream = hashlib.sha256()
    for m, mode in xb.JOBS:
        p = xb.launch(m, mode)
        q = replace(p.cfg, pulse=tuple((-x, -y) for x, y in p.cfg.pulse)).start()
        for t in range(137):
            if t:
                p, q = p.step(), q.step()
            assert p.t == t
            stream.update(p.state_root())
            check_mirror(p, q, (None, 16, 8, 16)[m])
            check_edge_sums(p, q, m, mode)
    assert stream.hexdigest() == ROOTS
