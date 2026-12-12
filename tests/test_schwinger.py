"""Exact rational Schwinger automaton: worked examples, exact invariants, reversibility, golden values."""

from fractions import Fraction

import pytest

from simtheory.contracts import schwinger as sw
from simtheory.quantum import record as R


def test_worked_examples_from_the_contract():
    assert sw.vacuum(4) == 0b0101                      # bit 1 on sites 0 and 2
    assert sw.particles(0b0101, 4) == 0 and sw.links(0b0101, 4) == [0, 0, 0]
    pair = 0b0110                                      # a pair created on bond (0, 1)
    assert sw.particles(pair, 4) == 2 and sw.links(pair, 4) == [1, 0, 0]
    assert sw.field_energy(pair, 4) == 1 and sw.charge(pair, 4) == 0
    far = 0b1100                                       # +1 at site 0, -1 at site 3: the field spans the chain
    assert sw.particles(far, 4) == 2 and sw.links(far, 4) == [1, 1, 1] and sw.field_energy(far, 4) == 3
    full = 0b1010
    assert sw.particles(full, 4) == 4 and sw.links(full, 4) == [1, 0, 1]
    assert sw.charge(0b0000, 4) == 2 and sw.charge(0b1111, 4) == -2


def test_two_sites_one_tick_is_the_textbook_two_level_rotation():
    s = sw.run(1, sw.Params(2))
    assert s.density() == Fraction(720, 1681) ** 2     # sin^2(2 alpha), sin(2 alpha) = 2 * 40 * 9 / 41^2


@pytest.mark.parametrize("params", [sw.Params(4), sw.Params(6), sw.Params(4).free(),
                                    sw.Params(4, (4, 3, 5), 1, 2, 1), sw.Params(2, (12, 5, 13), 3, 0, 1)])
def test_unitarity_and_charge_are_exact_at_every_tick(params):
    s = sw.State.start(params)
    for _ in range(10):
        s = s.step()
        assert s.weight() == s.den ** 2
        assert sum(s.distribution().values()) == 1
        assert s.charges() == {0}


def test_charge_sector_is_kept_from_any_start():
    s = sw.State.start(sw.Params(4), 0b0001)           # charge +1
    for _ in range(4):
        s = s.step()
    assert s.charges() == {1} and s.weight() == s.den ** 2


def test_unstep_is_the_exact_inverse():
    s = sw.State.start(sw.Params(4))
    trail = [s]
    for _ in range(6):
        s = s.step()
        trail.append(s)
    for want in reversed(trail[:-1]):
        s = s.unstep()
        assert (s.t, s.amps, s.den) == (want.t, want.amps, want.den)
    with pytest.raises(ValueError):
        s.unstep()


def test_golden_values():
    one, two = sw.run(1), sw.run(2)
    assert one.density() == Fraction(1928573193600, 7984925229121) and one.den == 37929227194915558802161
    assert two.density() == Fraction(719738017571325419721714146639963298214924800,
                                     1438626275603521989270100382252682485138269921)
    s = sw.run(5)
    blob = R.canonical([s.den, sorted((z, list(a)) for z, a in s.amps.items())])
    assert R.blake(blob) == "3a55861adfb4943b05f0c2b297edbc3ec04445e0e07329feee9204fe8b8106a8"


def test_final_diagonal_changes_no_probability_and_first_tick_cannot_see_the_field():
    p = sw.Params(4)
    for t in (1, 3, 6):
        assert sw.run(t, p).distribution() == sw.run(t, p, final_diagonal=False).distribution()
    assert sw.run(1, p).distribution() == sw.run(1, p.free()).distribution()
    assert sw.run(3, p).density() != sw.run(3, p.free()).density()
    assert sw.run(3, p.free()).mean_field_energy() > 0   # the observable still exists with the coupling off


@pytest.mark.parametrize("params", [sw.Params(4), sw.Params(6), sw.Params(4, (4, 3, 5), 1, 3, 5)])
def test_diagonal_coefficients_reproduce_the_phase_polynomial(params):
    one, two = sw.diagonal_coefficients(params)
    n = params.sites
    offsets = set()
    for z in range(1 << n):
        spin = [1 - 2 * ((z >> k) & 1) for k in range(n)]
        poly = sum(c * spin[k] for k, c in one.items()) + sum(c * spin[k] * spin[l] for (k, l), c in two.items())
        offsets.add(params.mass * sw.particles(z, n) + params.field * sw.field_energy(z, n) - poly)
    assert len(offsets) == 1                           # equal up to one constant (a global phase)


def test_density_of_counts():
    assert sw.density_of_counts({0b0101: 3, 0b0110: 1}, 4) == Fraction(2, 16)


def test_bad_parameters_are_refused():
    for bad in (dict(sites=3), dict(sites=0), dict(triple=(3, 4, 6)), dict(triple=(0, 5, 5)), dict(hop=-1)):
        with pytest.raises(ValueError):
            sw.Params(**bad)
    with pytest.raises(ValueError):
        sw.State.start(sw.Params(4), 16)


def test_matches_an_independent_dense_matrix_product():
    np = pytest.importorskip("numpy")
    p = sw.Params(4)
    al = np.arctan2(9, 40)
    dim = 16
    psi = np.zeros(dim, complex)
    psi[sw.vacuum(4)] = 1
    x = np.array([[0, 1], [1, 0]], complex)
    y = np.array([[0, -1j], [1j, 0]])
    eye = np.eye(2)

    def on(op_a, op_b, n):                              # op_a on site n, op_b on site n + 1; site 0 = lowest bit
        mats = [eye] * 4
        mats[n], mats[n + 1] = op_a, op_b
        out = np.array([[1.0 + 0j]])
        for m in reversed(mats):
            out = np.kron(out, m)
        return out

    def expm_h(h, theta):                               # exp(-i theta h) for Hermitian h
        ev, vec = np.linalg.eigh(h)
        return (vec * np.exp(-1j * theta * ev)) @ vec.conj().T

    diag = np.array([np.exp(-1j * al * (sw.particles(z, 4) + 2 * sw.field_energy(z, 4))) for z in range(dim)])
    for _ in range(5):
        for b in (0, 2, 1):
            psi = expm_h((on(x, x, b) + on(y, y, b)) / 2, 2 * al) @ psi
        psi = diag * psi
    s = sw.run(5, p)
    ref = np.zeros(dim, complex)
    for z, (re, im) in s.amps.items():
        ref[z] = complex(re / s.den, im / s.den)
    assert np.allclose(psi, ref, atol=1e-12, rtol=0)
