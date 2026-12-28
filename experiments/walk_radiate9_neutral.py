"""Retrospective XB-9 control. Locally neutral transverse currents, rule unchanged.

In gauge A let n=2q and r_x be 1 on [q/2,3q/2) modulo n and 0 elsewhere.
The launch has slots (r_x, -[x=q/2], -r_(x-1), [x=3q/2]) in E,N,W,S
order on every row. Coordinates may be raw columns since n/2=q. Each
site sum vanishes. The normalized coin negates the slots, horizontal
transport restores the horizontal slots and the vertical phase is -1
on both occupied columns. Until a switch, N and S exchange each tick.
The overlap is real, 2q/(2q+2), since only horizontal slots overlap.
K=0 while the site charges stay pinned and J_y alternates sign. The
two current columns have opposite signs and magnitude u=4/[n(2q+2)].

Why no switch? The provisional no-switch solution has only vertical
a and E, uniform in y. Write J_t=(-1)^(t-1) j for t>=1. Eliminate E
and b to get, in x mode k, with hats suppressed and a_0=a_1=0,

    a_(t+1) - 2c a_t + a_(t-1) = J_t/4,  c=cos(w)=1-sin^2(pi k/n)/2.

The mean mode vanishes. In any other mode the solution is

    j [(-1)^t - cos(t w) + cot(w/2) sin(t w)] / [8(1+c)].

The normalized Fourier coefficients of j have absolute sum <= 2u.
Since c>=1/2 and sin(w/2)>=sin(pi/n)/2>=1/n, the physical potential
is bounded by 2u(1+n)/12 < 1/2. Induction excludes a first switch.

The full two-dimensional contract runs ON. A separate one-dimensional
integer recurrence checks the field, work and charges but never drives
the simulation. This source probes field loading without separation.
It does not reproduce the orbit or measure far-field power.
"""

from fractions import Fraction

import numpy as np

from simtheory.contracts.walk_radiate import RULE, Radiator


def check(ok, name, t):
    if not ok:
        raise AssertionError(f"{name} at t={t}")


def repeated_rows(actual, row):
    return not actual[..., 1:].any() and (actual[..., 0] == row).all()


def run(q):
    n = 2 * q
    left, right = q // 2, 3 * q // 2
    psi = np.zeros((4, n, n, q // 2), dtype=object)
    psi[0, :, left:right, 0] = 1
    psi[2, :, left + 1 : right + 1, 0] = -1
    psi[1, :, left, 0] = -1
    psi[3, :, right, 0] = 1
    model = Radiator(q, n, 0, True)
    s = model.start(psi)
    norm = n * (2 * q + 2)
    u = Fraction(4, norm)
    bound = 2 * u * (1 + n) / 12
    check(bound < Fraction(1, 2), "phase bound", 0)

    rho = 4 * (psi[:, 0, :, 0] ** 2).sum(0)
    a = np.zeros(n, dtype=object)
    e = np.zeros_like(a)
    b = np.zeros_like(a)
    j = np.zeros_like(a)
    peak = Fraction(0)
    h = Fraction(0)
    for t in range(125):
        d = norm * 4**t
        if t:
            s = model.step(s)
            j[left] = 4 ** (t + 1) * (-1) ** (t - 1)
            j[right] = -j[left]
            a = 4 * a - e
            b = np.roll(a, -1) - a
            old = 4 * e
            e = old + np.roll(b, 1) - b - j
            work = Fraction(n * (j @ (old + e)), 2 * d**2)
            h -= work
            if t == 1:
                check(h == n * u**2, "initial loading", t)
            if t == 2:
                check(b.any(), "magnetic response", t)

        check(s.t == t and s.d == d, "clock", t)
        check(np.array_equal(s.links, model.bias), "link switch", t)
        check(repeated_rows(s.rho, 4**t * rho), "density", t)
        check(np.array_equal(s.beta, -s.rho), "local neutrality", t)
        check(not s.k.any() and not s.total.any(), "K and total", t)
        check(not s.re[1:].any() and s.re[0] * (q + 1) == 4 * d * q, "overlap", t)
        for name, actual, row in (("a", s.a, a), ("E", s.e, e), ("J", s.j, j)):
            check(not actual[0].any() and repeated_rows(actual[1], row), name, t)
        check(repeated_rows(s.b, b), "magnetic field", t)
        peak = max(peak, Fraction(max(abs(a)), d))
        check(peak <= bound, "unrounded potential", t)
        check(not s.field[1:].any() and s.field[0] == h * (4 * d**2), "field work", t)
        check(np.array_equal(s.support, -s.field), "support", t)

    print(
        f"q={q} n={n} gauge=A ON slices=125 neutral=PASS switches=0 K=0 "
        f"Re={Fraction(q, q + 1)} u={u} H1={n * u**2} W1={-n * u**2} "
        f"H124={float(h):.12e} S124={-float(h):.12e} "
        f"peak_abs_a={float(peak):.12e} bound={bound} strip_work=PASS"
    )


if __name__ == "__main__":
    print(f"XB-9 neutral strip retrospective rule={RULE:#x}")
    for flux in (16, 32):
        run(flux)
