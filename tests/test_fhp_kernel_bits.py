"""The bit-packed physics kernel (experiments/c/fhp_kernel_bits.c).

Not a ledger implementation. These tests pin what the long equilibrium runs rely on:
  1. bit for bit the same states as simtheory.fast.step when both get the same tie bits;
  2. stress records equal to a NumPy evaluation at every tick, and the in-kernel correlation sums equal to the
     sums computed from those records, exactly (integers);
  3. exact conservation of particles, momentum and the three staggered momenta;
  4. the optimised build (ST_FHP_NATIVE) gives the same bytes as the plain build;
  5. the same short-lag stress correlation as fhp_kernel.c, whose tie bits come from a different generator.
Skipped only if no C compiler is installed (CI has one).
"""

import os
import shutil
import subprocess
import sys
from pathlib import Path

import numpy as np
import pytest

from simtheory import fast

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "experiments"))
import fhp_green_kubo as gk  # noqa: E402
from simtheory import fhp_tail_box as tb

pytestmark = pytest.mark.skipif(shutil.which("cc") is None and shutil.which("gcc") is None, reason="no C compiler")


def random_cells(rng, h, w, density):
    cells = np.zeros((h, w), dtype=np.uint8)
    for i in range(6):
        cells |= (rng.random((h, w)) < density).astype(np.uint8) << i
    return cells


@pytest.mark.parametrize("w,h,density", [(64, 3, 0.5), (128, 7, 0.3), (192, 16, 0.25), (64, 64, 0.5),
                                         (256, 5, 0.25), (64, 4, 0.0), (64, 4, 1.0)])
def test_states_match_numpy_engine_bit_for_bit(w, h, density):
    rng = np.random.default_rng(w * 100 + h)
    cells = random_cells(rng, h, w, density)
    key = 0xDEADBEEFCAFEF00D
    ref = cells.copy()
    for t in range(60):
        ref, _ = fast.step(ref, tb.word_bits(key, t, w, h))
    assert np.array_equal(tb.evolve(cells, key, 60), ref)
    assert np.array_equal(tb.evolve(cells, key, 0), cells)


def test_tie_bits_are_used_and_differ_between_cells_of_a_word():
    cells = np.full((8, 128), 0b001001, dtype=np.uint8)
    a, b = tb.evolve(cells, 1, 1), tb.evolve(cells, 2, 1)
    assert not np.array_equal(a, b)
    bits = tb.word_bits(1, 0, 128, 8)
    assert 0.35 < bits.mean() < 0.65 and len({bytes(row) for row in bits}) == 8
    assert gk.totals(a) == gk.totals(cells)


def test_stress_and_correlation_sums_are_exact():
    rng = np.random.default_rng(5)
    w, h, ticks, maxlag = 128, 6, 300, 40
    cells = random_cells(rng, h, w, 0.3)
    s = tb.stress_series(cells, 77, ticks)
    assert s.shape == (ticks + 1, 2)
    state = cells.copy()
    for t in range(ticks + 1):
        n = [int(((state >> i) & 1).sum()) for i in range(6)]
        assert s[t, 0] == n[1] + n[4] - n[2] - n[5]
        assert s[t, 1] == 2 * (n[0] + n[3]) - n[1] - n[2] - n[4] - n[5]
        last = n
        if t < ticks:
            state, _ = fast.step(state, tb.word_bits(77, t, w, h))
    sums, totals, counts = tb.acf_sums(cells, 77, ticks, maxlag)
    for lag in range(maxlag + 1):
        assert sums[0, lag] == int((s[:ticks + 1 - lag, 0] * s[lag:, 0]).sum())
        assert sums[1, lag] == int((s[:ticks + 1 - lag, 1] * s[lag:, 1]).sum())
    assert totals.tolist() == s.sum(axis=0).tolist()
    assert counts.tolist() == last
    c = tb.kernels_from_sums(sums, ticks, w * h)
    assert np.allclose(c, gk.kernels_from_series(s, w * h, maxlag), rtol=1e-9, atol=1e-12)


def test_conservation_including_staggered_momenta():
    cells = random_cells(np.random.default_rng(9), 64, 64, 0.25)
    before = gk.totals(cells), gk.staggered_momenta(cells, 0)
    for ticks in (1, 2, 501):
        after = tb.evolve(cells, 11, ticks)
        assert (gk.totals(after), gk.staggered_momenta(after, ticks)) == before


def test_start_state_has_zero_momentum_and_zero_staggered_momenta():
    for seed in (1, 2, 3):
        cells = tb.equilibrium_zero(seed.to_bytes(32, "little"), 64)
        assert gk.totals(cells) == (round(6 * 0.25 * 64 * 64), 0, 0)
        assert gk.staggered_momenta(cells, 0) == (0, 0, 0)
        assert abs(float(np.mean([((cells >> i) & 1).mean() for i in range(6)])) - 0.25) < 1e-12
    with pytest.raises(ValueError):
        tb.equilibrium_zero(bytes(32), 63)


@pytest.mark.parametrize("args,stdin", [
    (["64", "4", "1", "5", "acf"], bytes(256)),            # MAXLAG missing
    (["64", "4", "1", "5", "state", "3"], bytes(256)),     # MAXLAG not allowed
    (["64", "4", "1", "2", "acf", "3"], bytes(256)),       # T < MAXLAG
    (["63", "4", "1", "5", "state"], bytes(252)),          # W not a multiple of 64
    (["64", "4", "1", "5", "state"], bytes(255)),          # short input
    (["64", "4", "1", "5", "state"], bytes(257)),          # trailing input
    (["64", "4", "1", "5", "state"], bytes([64]) * 256),   # obstacle byte
    (["64", "4", "-1", "5", "state"], bytes(256)),
    (["64", "4", "1", "5", "nonsense"], bytes(256)),
    (["65536", "65536", "1", "4000000000", "acf", "8"], b""),   # sums could overflow
])
def test_bad_input_is_rejected(args, stdin):
    res = subprocess.run([str(tb.kernel()), *args], input=stdin, capture_output=True)
    assert res.returncode == 2 and res.stdout == b""


@pytest.mark.skipif(bool(os.environ.get("ST_SANITIZE")), reason="compares optimised builds")
def test_native_build_gives_the_same_bytes(tmp_path):
    cc = shutil.which(os.environ.get("CC", "cc")) or shutil.which("gcc")
    out = tmp_path / "native"
    res = subprocess.run([cc, "-std=c99", "-O3", "-march=native", "-mprefer-vector-width=512", "-o", str(out),
                          str(tb.KERNEL_SRC)], capture_output=True)
    if res.returncode != 0:
        pytest.skip("compiler does not accept the native flags")
    cells = random_cells(np.random.default_rng(3), 64, 128, 0.25)
    args = ["128", "64", "99", "2000", "acf", "64"]
    a = subprocess.run([str(out), *args], input=cells.tobytes(), capture_output=True, check=True).stdout
    b = subprocess.run([str(tb.kernel()), *args], input=cells.tobytes(), capture_output=True, check=True).stdout
    assert a == b and len(a) == 8 * (2 * 65 + 8)


@pytest.mark.skipif(bool(os.environ.get("ST_SANITIZE")), reason="statistics run; too slow under sanitizers")
def test_short_lag_kernel_agrees_with_the_byte_kernel():
    """Different tie-bit generators, same physics: c(0) = 1/4 exactly in expectation, and the first lags agree.
    Fixed seeds, so this is deterministic; the tolerances are about five standard errors."""
    L, ticks, seeds = 64, 60_000, range(6)
    new, old = [], []
    for s in seeds:
        seed = (700 + s).to_bytes(32, "little")
        cells = gk.equilibrium(seed, L)
        sums, _, _ = tb.acf_sums(cells, gk.key_for(seed, "run"), ticks, 8)
        new.append(tb.kernels_from_sums(sums, ticks, L * L).mean(axis=0))
        old.append(gk.kernels_from_series(gk.stress_series(cells, gk.key_for(seed, "run"), ticks), L * L, 8).mean(axis=0))
    new, old = np.mean(new, axis=0), np.mean(old, axis=0)
    assert abs(new[0] - 0.25) < 0.004 and abs(old[0] - 0.25) < 0.004
    assert np.all(np.abs(new[:9] - old[:9]) < 0.006)
    assert np.all(np.abs(new[1:5] / (0.25 * (1 - 3 * 0.25 * 0.75 ** 3) ** np.arange(1, 5)) - 1) < 0.12)
