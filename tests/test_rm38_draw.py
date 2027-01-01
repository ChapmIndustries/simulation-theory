"""RM-38 full RA02 contacts. Replay the batch stream without native code."""

from __future__ import annotations

import ctypes as ct
import math
from collections.abc import Iterator
from functools import cache
from pathlib import Path

import pytest

from experiments import thermal_no as r
from simtheory.contracts import heat_bath as bath
from simtheory.contracts.reactive_md import nitrogen as air

TEMPS = (2500, 3000, 3500, 4500)
N, O = 14339, 16383
WIDTH = 1 << 32
HEIGHT = 1 << 122
MASK = (1 << 64) - 1


def _mt(seed: int) -> Iterator[int]:
    """MT19937-64, including the specified single-word initialization."""
    state = [seed]
    for i in range(1, 312):
        value = state[-1] ^ (state[-1] >> 62)
        state.append((6364136223846793005 * value + i) & MASK)
    while True:
        for i in range(312):
            z = (state[i] & 0xFFFFFFFF80000000) | (state[(i + 1) % 312] & 0x7FFFFFFF)
            a = state[(i + 156) % 312] ^ (z >> 1) ^ (0xB5026F5AA96619E9 if z & 1 else 0)
            state[i] = a
            a ^= (a >> 29) & 0x5555555555555555
            a ^= (a << 17) & 0x71D67FFFEDA60000
            a ^= (a << 37) & 0xFFF7EEE000000000
            yield a ^ (a >> 43)


@cache
def _tiles(mass: int, t: int) -> tuple[tuple[int, int], ...]:
    r, den = bath._mass_parameters(mass, t)
    tiles: list[tuple[int, int]] = []
    for left in range(-r, r + 1, WIDTH):
        nearest = max(0, left, 1 - left - WIDTH)
        k = 512 * (2 * nearest) ** 2 * bath.KB_DEN // den
        tiles.extend((left, j) for j in range(64) if j * HEIGHT < bath._grid(k))
    return tuple(tiles)


def _threshold(x: int, den: int) -> int:
    return bath._probability(((2 * x) ** 2 * bath.KB_DEN << 144) // den)


def _axis(words: Iterator[int], mass: int, t: int) -> int:
    radius, den = bath._mass_parameters(mass, t)
    tiles = _tiles(mass, t)
    for _ in range(4096):
        index, offset = divmod(next(words), WIDTH)
        if index >= WIDTH // len(tiles) * len(tiles):
            continue
        left, row = tiles[index % len(tiles)]
        x = left + offset
        if x > radius:
            continue
        ordinate = row * HEIGHT + (next(words) % (1 << 58) << 64) + next(words)
        if ordinate < _threshold(x, den):
            return 16 * x
    raise ArithmeticError("tile sampler exhausted")


@pytest.mark.parametrize("mass", [N, O])
@pytest.mark.parametrize("t", TEMPS)
def test_rectangle_cover_and_exact_edges(mass: int, t: int) -> None:
    """Check each column's maximum, both edges and the 128-bit endpoints."""
    radius, den = bath._mass_parameters(mass, t)
    assert (2 * radius) ** 2 * bath.KB_DEN <= 50 * den < bath.WORD
    columns: dict[int, set[int]] = {}
    for left, row in _tiles(mass, t):
        columns.setdefault(left, set()).add(row)
    assert list(columns) == list(range(-radius, radius + 1, WIDTH))
    assert _threshold(0, den) == bath.WORD
    for left, rows in columns.items():
        right = min(radius, left + WIDTH - 1)
        near = min(right, max(left, 0))
        assert rows == set(range(len(rows)))
        assert 0 < _threshold(near, den) <= HEIGHT * len(rows) <= bath.WORD
        for x in (left, near, right):
            u = _threshold(x, den)
            exponent = ((2 * x) ** 2 * bath.KB_DEN << 144) // den
            assert bath._accepted(exponent, u - 1)
            assert not bath._accepted(exponent, u)


def test_replay_prefix_and_bad_words() -> None:
    words = _mt(5489)
    assert next(words) == 14514284786278117030
    for t in TEMPS:
        for mass in (N, O):
            r, _ = bath._mass_parameters(mass, t)
            for _ in range(100):
                p = _axis(words, mass, t)
                assert p % 16 == 0 and abs(p) <= 16 * r
    with pytest.raises(ArithmeticError, match="exhausted"):
        _axis(iter([MASK] * (3 * 4096)), N, 3000)


def test_optional_batch_against_full_threshold() -> None:
    lib = Path("experiments/_air_draw.so")
    if not lib.exists():
        pytest.skip("optional air_draw accelerator absent")
    fn = ct.CDLL(str(lib.resolve())).air_ia_batch
    fn.argtypes = [ct.c_uint64, ct.c_uint64, ct.c_uint, ct.c_uint64, ct.POINTER(ct.c_int64)]
    fn.restype = ct.c_int
    n = 96
    out = (ct.c_int64 * (9 * n))()
    for t in TEMPS:
        for mask in (1, 3, 4, 6):
            seed = t * 1000 + mask
            assert fn(t, seed, mask, n, out) == 0
            stream = _mt(seed)
            for j, actual in enumerate(out):
                mass = N if mask & (1 << (j // 3 % 3)) else O
                assert actual == _axis(stream, mass, t)
    for t, mask, size in ((2000, 0, 1), (4500, 8, 1), (3000, 1, 0), (3500, 7, 65537)):
        assert fn(t, 1, mask, size, out) == -1
    assert fn(3000, 1, 0, 1, None) == -1


def _below(words: Iterator[int], bound: int, limbs: int) -> int:
    while True:
        value = sum(next(words) << (64 * i) for i in reversed(range(limbs)))
        if value >= (1 << (64 * limbs)) % bound:
            return value % bound


def _compare_prefix(cell: r._HACell, seed: int, n: int, batch: r._IABatch) -> None:
    """Follow individual proposals, without reading native metadata or counters."""
    words = _mt(seed)
    stats = dict.fromkeys(r.HA_SUMS, 0)
    u = cell.u.copy()
    heat, recoil = cell.heat, cell.recoil.copy()
    atom = cell.atom
    tags: list[list[int]] = [[], []]
    flux: list[list[int]] = [[], []]
    for tick in range(n):
        slot = _below(words, 20, 1)
        i, j = cell.slots[slot]
        if cell.sp[i] != cell.sp[j] and cell.sp[i] != cell.sp[atom]:
            i, j = j, i
        ids = atom, i, j
        sp = tuple(cell.sp[k] for k in ids)
        if sp[0] == sp[1] == sp[2]:
            stats["inert"] += 1
            continue
        c = (6 if sp[0] != air.N else 7) if sp[1] == sp[2] else (-6 if sp[0] == air.N else -7)
        stats[f"try{c}"] += 1
        active = r.ha_active(cell.t)[c]
        if _below(words, active.denominator, 2) >= active.numerator:
            continue
        stats[f"active{c}"] += 1
        stats["connected"] += 1
        masses = tuple(air.MASS[e] for e in sp)
        for _ in range(8 if sp[0] == air.N else 1):
            stats["contacts"] += 1
            for k, mass in zip(ids, masses, strict=True):
                v = (_axis(words, mass, cell.t), _axis(words, mass, cell.t), _axis(words, mass, cell.t))
                for axis, (old, new) in enumerate(zip(u[k], v, strict=True)):
                    heat += r.h.FACTOR[cell.sp[k]] * (old**2 - new**2)
                    recoil[axis] += old - new
                u[k] = v
            projectile = "N" if sp[0] == air.N else "O"
            target = "NO" if c < 0 else "N2" if c == 6 else "O2"
            for name, group in ((projectile, (atom,)), (target, (i, j))):
                stats["samples_" + name] += 1
                stats["p2_" + name] += sum(sum(u[k][a] for k in group)**2 for a in range(3))
        a, d = masses[0], sum(masses[1:])
        sq = sum((d*u[atom][k] - a*(u[i][k] + u[j][k]))**2 for k in range(3))
        if next(words) >> 34 < math.isqrt(sq) // (a*d):
            stats["admitted"] += 1
            stats[f"flux{c}"] += 1
            tags[int(c < 0)].append(20*tick + slot)
            flux[int(c < 0)].extend(q for k in ids for q in u[k])

    assert tags[0] and bool(tags[1]) == bool(cell.x)
    assert sorted(t for side in tags for t in side)[-1] // 20 == n - 1
    assert list(batch.u) == [q for row in u for q in row]
    for side in (0, 1):
        assert batch.index[side][:len(tags[side])] == tags[side]
        assert batch.flux[side][:len(flux[side])] == flux[side]
    native = dict.fromkeys(r.HA_SUMS, 0)
    batch.commit(cell, n, native)
    assert native == stats
    assert (cell.u, cell.heat, cell.recoil) == (u, heat, recoil)
    cell.check()


@pytest.mark.parametrize(("t", "x"), [(2500, 0), (2500, 8), (2500, 3), (3000, 0), (3500, 8), (4500, 3)])
def test_optional_speculative_prefix(t: int, x: int) -> None:
    if r.ia_kernel() is None:
        pytest.skip("optional air_ia_prepare accelerator absent")
    cell = r._HACell(8 if x == 8 else 0, t)
    if x == 3:
        for slot, pair in ((0, 2), (16, 1), (1, 1)):
            case, ids = r.ha_order(cell.sp, cell.atom, cell.slots[slot])
            cell.exchange(case, slot, ids, pair)
    assert cell.x == x
    # Include prior momentum. In the zero-NO cell this O2 is inert.
    cell.u[38] = (16, -32, 48)
    cell.heat = -r.h.FACTOR[cell.sp[38]] * sum(q*q for q in cell.u[38])
    cell.recoil = [-q for q in cell.u[38]]
    cell.check()
    seed = 20261231 + t
    batch = r._IABatch()
    batch.prepare(cell, seed, 1536)
    full = [batch.index[s][:sum(batch.sums[8+2*s:10+2*s])] for s in (0, 1)]
    n = sorted(full[0] + full[1])[-2] // 20 + 1
    assert 0 < n < 1536
    batch.prepare(cell, seed, n)
    for side in (0, 1):
        kept = [tag for tag in full[side] if tag < 20*n]
        assert batch.index[side][:sum(batch.sums[8+2*side:10+2*side])] == kept
    _compare_prefix(cell, seed, n, batch)
