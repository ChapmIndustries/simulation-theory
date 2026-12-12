"""Exact integer Hadamard walk: worked examples, exact unitarity, exact reversal, known asymptotics."""

import math

import pytest
from fractions import Fraction as F

from simtheory.contracts import quantum_walk as Q


def test_worked_example_three_ticks():
    # Hand-computed in CONTRACT_QuantumWalk_v0.1 section 4.
    assert Q.run(1).distribution() == {-1: F(1, 2), 1: F(1, 2)}
    assert Q.run(2).distribution() == {-2: F(1, 4), 0: F(1, 2), 2: F(1, 4)}
    assert Q.run(3).distribution() == {-3: F(1, 8), -1: F(5, 8), 1: F(1, 8), 3: F(1, 8)}


def test_unitarity_is_an_exact_integer_identity():
    w = Q.Walk.start((1, 0), (0, 1))
    for t in range(1, 120):
        w = w.step()
        assert w.weight() == 2 ** t * w.n0
        assert sum(w.distribution().values()) == 1


def test_exact_reversal_to_initial_state():
    start = Q.Walk.start((3, -1), (2, 5))
    w = start
    for _ in range(60):
        w = w.step()
    for _ in range(60):
        w = w.unstep()
    assert w.cells == start.cells and w.t == 0


def test_symmetric_start_has_zero_mean_and_ballistic_spread():
    t = 400
    w = Q.run(t, (1, 0), (0, 1))
    mean, var = w.moments()
    assert mean == 0
    # Known result (Konno 2002; Ambainis et al. 2001): var / t^2 -> 1 - 1/sqrt2 = 0.2929.
    assert abs(float(var) / t**2 - (1 - 1 / math.sqrt(2))) < 0.005
    assert var > 50 * Q.classical_variance(t)  # quantum spreading beats diffusion by far


def test_coin_L_start_drifts_one_way():
    mean, _ = Q.run(100).moments()
    assert mean < 0
    mean_r, _ = Q.run(100, (0, 0), (1, 0)).moments()
    assert mean_r == -mean


def test_locality_light_cone():
    # Amplitude never travels more than one cell per tick, and parity of x matches parity of t.
    w = Q.run(37)
    assert all(abs(x) <= 37 and (x - 37) % 2 == 0 for x in w.cells)


def test_guards():
    with pytest.raises(ValueError):
        Q.Walk.start((0, 0), (0, 0))
    with pytest.raises(ValueError):
        Q.Walk.start().unstep()


def test_symmetric_start_matches_classical_until_t3_then_differs():
    exact = {3: {-3: F(1, 8), -1: F(3, 8), 1: F(3, 8), 3: F(1, 8)},
             4: {-4: F(1, 16), -2: F(6, 16), 0: F(2, 16), 2: F(6, 16), 4: F(1, 16)}}
    for t, d in exact.items():
        assert Q.run(t, (1, 0), (0, 1)).distribution() == d
