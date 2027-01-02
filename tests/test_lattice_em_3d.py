"""Scalar fixtures for both periodic EM3D laws."""

import hashlib
import random
import struct
from dataclasses import replace
from fractions import Fraction

import pytest

from simtheory.contracts.lattice_em import EMState
from simtheory.contracts.lattice_em_3d import LAWS_3D, RULESET_EDGE_CURL_3D, RULESET_LATTICE_EM_3D, EMState3D

LO, HI = -(1 << 63), (1 << 63) - 1


def test_ruleset_2_lift_bitwise() -> None:
    """Compare actual signed words of every plane, including the three zero components."""
    rng = random.Random(0x454D0008)
    comparisons = 0
    for case in range(256):
        w, h, d = rng.randrange(3, 8), rng.randrange(3, 7), (1, 3)[case % 2]
        plane = EMState.vacuum(w, h)
        plane.tick = rng.randrange(1000)
        box = EMState3D.vacuum(w, h, d)
        box.tick = plane.tick
        lift = (box.ex, box.ey, box.bz, box.pos, box.neg)
        for i, (a, b) in enumerate(zip(plane.grids(), lift, strict=True)):
            for row in a:
                row[:] = [rng.randint(-32, 32) if i < 3 else rng.randrange(4) for _ in row]
            b[:] = [[row[:] for row in a] for _ in range(d)]
        pack = struct.Struct(f"<{w * h}q").pack
        for _ in range(5):
            plane, box = plane.step(), box.step()
            assert box.tick == plane.tick
            for grid, volume in zip(plane.grids(), (box.ex, box.ey, box.bz, box.pos, box.neg), strict=True):
                expected = pack(*(v for row in grid for v in row))
                for layer in volume:
                    assert pack(*(v for row in layer for v in row)) == expected
            for volume in (box.ez, box.bx, box.by):
                for layer in volume:
                    assert pack(*(v for row in layer for v in row)) == bytes(w * h * 8)
            comparisons += d
    assert comparisons == 2560
    print(f"ruleset 2 lift: 256 starts (128 each at nz=1,3) x 5 steps, {comparisons} plane checks passed")


def test_codec() -> None:
    state = EMState3D.vacuum(4, 3, 2)
    assert state.ruleset == RULESET_LATTICE_EM_3D == 0x454D0008
    state.tick = 17
    words = [LO, *range(-95, 95), HI]
    data = struct.pack("<5Q192q", 0x454D0008, 4, 3, 2, 17, *words)
    it = iter(words)
    for cube in (state.ex, state.ey, state.ez, state.bx, state.by, state.bz, state.pos, state.neg):
        for plane in cube:
            for row in plane:
                row[:] = [next(it) for _ in range(4)]
    expected = hashlib.blake2b(data, person=b"st-em3d-root", digest_size=32).digest()
    assert expected.hex() == "5d4afa86c31eadeae60a79061528377fb793333f2a8c64dc843517bee572069e"
    assert state.state_root() == expected
    assert state.energy2() == sum(x * x for x in words[:72]) + 4 * sum(x * x for x in words[72:144])
    copied = state.copy()
    copied.ez[0][0][0] += 1
    assert copied.state_root() != expected == state.state_root()


@pytest.mark.parametrize("i", range(3))
def test_cyclic_impulse(i: int) -> None:
    """Complete one-step stencil of one electric edge, including wrapped neighbours."""
    a = EMState3D.vacuum(3, 4, 5)
    (a.ex, a.ey, a.ez)[i][0][0][0] = 8
    b = EMState3D.vacuum(3, 4, 5)
    b.tick = 1
    e, mag = (b.ex, b.ey, b.ez), (b.bx, b.by, b.bz)
    j, k = (i + 1) % 3, (i + 2) % 3
    curl = a.curl_e(0, 0, 0)
    assert (curl[i], curl[j], curl[k]) == (0, -8, 8)
    for axis, normal, sign in ((j, k, -1), (k, j, 1)):
        mag[normal][0][0][0] = sign * 2
        x, y, z = (-int(n == axis) for n in range(3))
        mag[normal][z][y][x] = -sign * 2
        e[i][z][y][x] = e[i][-z][-y][-x] = 2
        for shift in (0, 1):
            u, v, w = (shift * int(n == i) for n in range(3))
            e[axis][w][v][u] = 2 - 4 * shift
            e[axis][w + z][v + y][u + x] = 4 * shift - 2
    assert a.step() == b
    assert a.energy2() == 64


@pytest.mark.parametrize(
    ("n", "rounded"), [(2, 0), (6, 2), (-2, 0), (-6, -2), (3, 1), (-7, -2), (2**55 + 3, 2**53 + 1)]
)
def test_half_even(n: int, rounded: int) -> None:
    a = EMState3D.vacuum(3, 3, 3)
    a.ez[0][1][0] = n
    assert a.step().bx[0][0][0] == -rounded


def test_magnetic_divergence_counterexample() -> None:
    """Rounding individual faces can break the magnetic divergence identity."""
    a = EMState3D.vacuum(3, 3, 3)
    a.ex[0][0][0], a.ey[0][0][0] = 2, -2
    assert a.curl_e(0, 0, 0) == (-2, -2, 4)
    b = a.step()
    assert b.bz[0][0][0] == -1
    assert sum(abs(v) for grid in (b.bx, b.by, b.bz) for plane in grid for row in plane for v in row) == 1
    div_b = b.bx[0][0][1] - b.bx[0][0][0] + b.by[0][1][0] - b.by[0][0][0] + b.bz[1][0][0] - b.bz[0][0][0]
    assert div_b == 1
    assert b.gauss_residuals() == a.gauss_residuals()


@pytest.mark.parametrize("sign", [1, -1])
@pytest.mark.parametrize("first", range(7))
def test_drift_tie_and_threshold(first: int, sign: int) -> None:
    a = EMState3D.vacuum(3, 3, 3)
    (a.pos if sign == 1 else a.neg)[0][0][0] = 2
    dirs = [(1, 0, 0), (0, 1, 0), (-1, 0, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1)]
    for d, (x, y, z) in enumerate(dirs):
        edge = a.ex if x else a.ey if y else a.ez
        edge[min(z, 0)][min(y, 0)][min(x, 0)] = (x + y + z) * sign * (2 if d >= first else 1)
    b = a.step()
    tokens = b.pos if sign == 1 else b.neg
    assert tokens[0][0][0] == (1 if first < 6 else 2)
    if first < 6:
        x, y, z = dirs[first]
        assert tokens[z][y][x] == 1
    assert b.gauss_residuals() == a.gauss_residuals()


def test_opposite_crossings_and_no_intermediate_overflow() -> None:
    a = EMState3D.vacuum(3, 3, 3)
    for layer in a.ez:
        layer[0][0] = 2
    a.pos[0][0][0], a.pos[1][0][0], a.neg[1][0][0] = 1, HI, 1
    b = a.step()
    assert [p[0][0] for p in b.pos] == [0, HI, 1]
    assert [p[0][0] for p in b.neg] == [1, 0, 0]
    assert [p[0][0] for p in b.ez] == [0, 1, 2]
    assert b.token_totals() == (HI + 1, 1)


def test_self_loop_has_current_without_net_transfer() -> None:
    a = EMState3D.vacuum(3, 3, 1)
    a.ez[0][0][0], a.pos[0][0][0], a.neg[0][0][0] = 2, 1, 1
    b = a.step()
    assert (b.pos, b.neg) == (a.pos, a.neg)
    assert b.ez[0][0][0] == 0
    assert b.gauss_residuals() == a.gauss_residuals()


@pytest.mark.parametrize(("bound", "unit", "donor"), [(HI, 1, 0), (LO, -1, 1)])
def test_wide_ampere_with_cancelling_current(bound: int, unit: int, donor: int) -> None:
    a = EMState3D.vacuum(3, 3, 3)
    for layer in a.ez:
        for row in layer:
            row[:] = [bound] * 3
    a.by[0][0][0] = unit
    a.pos[donor][0][0] = 1
    b = a.step()
    assert b.ez[0][0][0] == bound
    assert b.pos[1 - donor][0][0] == 1
    assert b.gauss_residuals() == a.gauss_residuals()


@pytest.mark.parametrize("overflow", ["tick", "arrival", "faraday", "ampere"])
@pytest.mark.parametrize("law", LAWS_3D)
def test_atomic_rejection(overflow: str, law: int) -> None:
    a = EMState3D.vacuum(3, 3, 3, law)
    if overflow == "tick":
        a.tick = HI
    elif overflow == "arrival":
        a.ez[0][0][0], a.pos[0][0][0], a.pos[1][0][0] = 2, 1, HI
    elif overflow == "faraday":
        a.ez[0][0][0] = 4
        for layer in a.bx:
            for row in layer:
                row[:] = [HI] * 3
    else:
        a.by[0][0][0] = 1
        for layer in a.ez:
            for row in layer:
                row[:] = [HI] * 3
    root = a.state_root()
    with pytest.raises(OverflowError):
        a.step()
    assert a.state_root() == root


@pytest.mark.parametrize("zero_residual", [False, True])
def test_3d_gauss_and_populations(zero_residual: bool) -> None:
    rng = random.Random(49)
    a = EMState3D.vacuum(5, 6, 4)
    for grid in a.grids()[:6]:
        for plane in grid:
            for row in plane:
                row[:] = [rng.randint(-1234, 1234) for _ in row]
    for z in range(4):
        for y in range(6):
            for x in range(5):
                div = (
                    a.ex[z][y][x]
                    - a.ex[z][y][x - 1]
                    + a.ey[z][y][x]
                    - a.ey[z][y - 1][x]
                    + a.ez[z][y][x]
                    - a.ez[z - 1][y][x]
                )
                assert div == a.divergence(x, y, z)
                q = div if zero_residual else rng.randint(-4, 4)
                a.pos[z][y][x], a.neg[z][y][x] = 2 + max(0, q), 2 + max(0, -q)
    g, totals = a.gauss_residuals(), a.token_totals()
    assert all(v == 0 for plane in g for row in plane for v in row) is zero_residual
    for _ in range(24):
        a = a.step()
        assert a.gauss_residuals() == g
        assert a.token_totals() == totals


def test_invalid_layout_and_word_domain() -> None:
    for shape in ((2, 3, 3), (3, 2, 3), (3, 3, 0), (3, 3, True)):
        with pytest.raises(ValueError):
            EMState3D.vacuum(*shape)
    a = EMState3D.vacuum(3, 3, 3)
    for bad in (
        replace(a, tick=-1),
        replace(a, tick=HI + 1),
        replace(a, ruleset=2),
        replace(a, depth=True),
        replace(a, ex=[]),
        replace(a, by=[[], [], []]),
    ):
        with pytest.raises(ValueError):
            bad.state_root()
    for value, exc in ((True, TypeError), (LO - 1, OverflowError), (HI + 1, OverflowError), (-1, ValueError)):
        a.neg[2][2][2] = value
        with pytest.raises(exc):
            a.step()
    a.neg[2][2][2] = 0
    a.ez[2][1].pop()
    with pytest.raises(ValueError):
        a.validate()


def test_only_plain_state_and_storage() -> None:
    class Row(list[int]):
        pass

    a = EMState3D.vacuum(3, 3, 3)
    a.bx[1][1] = Row([0, 0, 0])
    with pytest.raises(ValueError):
        a.validate()
    a.bx[1][1] = [0, 0, 0]
    vars(a)["unexpected"] = True
    with pytest.raises(ValueError):
        a.validate()


def test_uniform_z_swap() -> None:
    a = EMState3D.vacuum(3, 3, 3)
    for plane in a.ez:
        for row in plane:
            row[:] = [2] * 3
    a.pos[0][0][0] = a.neg[1][0][0] = 1
    b = a.step()
    assert b.pos[1][0][0] == b.neg[0][0][0] == 1
    assert b.ez[0][0][0] == 0
    assert b.token_totals() == (1, 1)


@pytest.mark.parametrize("law", LAWS_3D)
def test_shadow_work_and_rounding_identity(law: int) -> None:
    """Use actual link grants for work, including both directions and signs."""
    rng = random.Random(49)
    a = EMState3D.vacuum(5, 4, 3, law)
    for i, g in enumerate(a.grids()):
        for plane in g:
            for row in plane:
                row[:] = [rng.randint(-50, 50) if i < 6 else rng.randrange(4) for _ in row]
    old_shadow = old_work = 0
    for step in range(10):
        b = a.step()
        shadow = rounding = 0
        for z in range(3):
            for y in range(4):
                for x in range(5):
                    for i, c in enumerate(a.curl_e(x, y, z)):
                        e, f = a.grids()[i][z][y][x], b.grids()[i][z][y][x]
                        m, n = a.grids()[3+i][z][y][x], b.grids()[3+i][z][y][x]
                        shadow += e * f + 4 * n * n
                        rounding += (m + n) * (c + 4 * (n - m))
        work = end_work = 0
        for x, y, z, d, sign in a.moves():
            axis, shift = ((0, 1), (1, 1), (0, -1), (1, -1), (2, 1), (2, -1))[d]
            coords = [x, y, z]
            coords[axis] += min(shift, 0)
            i, j, k = coords
            work += sign * shift * a.grids()[axis][k][j][i]
            end_work += sign * shift * b.grids()[axis][k][j][i]
        if step:
            assert shadow - old_shadow == rounding - work - old_work
        a, old_shadow, old_work = b, shadow, end_work


def test_edge_counterexample_and_ties() -> None:
    s = EMState3D.vacuum(3, 3, 3, RULESET_EDGE_CURL_3D)
    assert s.ruleset == 0x454D0009
    with pytest.raises(ValueError):
        EMState3D.vacuum(3, 3, 3, 2)
    s.ex[0][0][0], s.ey[0][0][0] = 2, -2
    s.pos[0][0][0] = s.neg[0][0][0] = 1
    b = s.step()
    assert (b.bx, b.by, b.bz) == (s.bx, s.by, s.bz)
    assert (b.ex[0][0][0], b.ey[0][0][0]) == (1, -1)
    assert b.pos[0][0][1] == b.neg[0][1][0] == 1
    assert b.gauss_residuals() == s.gauss_residuals()
    for n in (-10, -6, -3, -2, 2, 3, 6, 10, 2**55 + 3):
        s = EMState3D.vacuum(3, 3, 3, RULESET_EDGE_CURL_3D)
        s.ez[0][1][0] = n
        b = s.step()
        assert b.bx[0][0][0] == -round(Fraction(n, 4))
        assert b.magnetic_divergence() == s.magnetic_divergence()
    # All four edge errors add with the same orientation. Face defect reaches 8.
    s = EMState3D.vacuum(3, 3, 1, RULESET_EDGE_CURL_3D)
    s.ex[0][0][0] = s.ey[0][0][1] = 2
    s.ex[0][1][0] = s.ey[0][0][0] = -2
    assert s.curl_e(0, 0, 0)[2] == 8 and s.step().bz[0][0][0] == 0


@pytest.mark.parametrize("depth", [1, 2, 5])
@pytest.mark.parametrize("clean", [False, True])
def test_edge_invariants(depth: int, clean: bool) -> None:
    rng = random.Random(4909 + depth)
    w, h = 5, 4
    a = EMState3D.vacuum(w, h, depth, RULESET_EDGE_CURL_3D)
    for i, grid in enumerate(a.grids()):
        for plane in grid:
            for row in plane:
                if clean and 3 <= i < 6:
                    continue
                row[:] = [rng.randint(-17, 17) if i < 6 else rng.randrange(5) for _ in row]
    mag, gauss, totals = a.magnetic_divergence(), a.gauss_residuals(), a.token_totals()
    assert any(v for plane in mag for row in plane for v in row) is not clean
    for _ in range(16):
        b = a.step()
        assert b.magnetic_divergence() == mag
        assert b.gauss_residuals() == gauss and b.token_totals() == totals
        assert b.ruleset == RULESET_EDGE_CURL_3D and b.tick == a.tick + 1
        for z in range(depth):
            for y in range(h):
                for x in range(w):
                    # Independent forward samples and exact rational rounding.
                    owners = (((x+1) % w, y, z), (x, (y+1) % h, z), (x, y, (z+1) % depth))
                    div = 0
                    for i, (u, v, t) in enumerate(owners):
                        face = b.grids()[3+i]
                        div += face[t][v][u] - face[z][y][x]
                        j, k = (i+1) % 3, (i+2) % 3
                        ej, ek = a.grids()[j], a.grids()[k]
                        xj, yj, zj = owners[j]
                        xk, yk, zk = owners[k]
                        loop = (ej[z][y][x], ek[zj][yj][xj], -ej[zk][yk][xk], -ek[z][y][x])
                        flux = sum(round(Fraction(e, 4)) for e in loop)
                        assert face[z][y][x] == a.grids()[3+i][z][y][x] - flux
                        assert abs(sum(loop) - 4 * flux) <= 8
                    assert div == mag[z][y][x]
        a = b
