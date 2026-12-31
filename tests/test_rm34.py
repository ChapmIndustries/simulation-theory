"""RM-34 sampling, conditional rates, saved decisions and accelerator parity."""

from __future__ import annotations

import csv
import hashlib
import math
from dataclasses import replace
from fractions import Fraction
from pathlib import Path
from random import Random
from typing import Any

import pytest

from experiments import zeldovich as z
from simtheory import qct, zeldovich_core as core
from simtheory.contracts import reactive_bend as b
from simtheory.contracts.reactive_md import zeldovich_surfaces as law

NATIVE = pytest.mark.skipif(not Path(z.__file__).with_name("_air.so").exists(), reason="build experiments/_air.so")


def test_seed_windows_and_conditioning() -> None:
    z.surface_pins()
    assert tuple(z.SURFACE_N.items()) == ((6, 240000), (7, 36000), (-6, 12000), (-7, 180000))
    for j, c in enumerate(z.SURFACE_N):
        seen: set[int] = set()
        for i in range(32):
            seed = 340202612310000000 + j * 1000000 + i
            assert z.surface_seed(c, i) == seed
            frame, *data = z.surface_launch(c, i)
            original, *sample = qct.sample_air(abs(c), z.SADDLE_TP[c], seed, reverse=c < 0)
            assert data == sample and frame.temperature == 0
            assert original.x == frame.x and original.p == frame.p and original.energy() == frame.energy()
            assert frame.momentum() == b.ZERO
            a0 = (256 * seed) % 2**64
            assert a0 <= frame.nonce < a0 + 256
            assert all(law.draw(frame.species, 0, v) in (0, 6) for v in range(a0, frame.nonce))
            seen.add(frame.sheet)
        assert seen == ({3} if abs(c) == 6 else {2, 4})
        for i in range(16):
            assert z.surface_seed(c, i, True) == 340202612310500000 + j * 1000000 + i
            f = z.surface_launch(c, i, True)[0]
            cycle = (3, 0) if abs(c) == 6 else (2, 4, 6 if c > 0 else 0)
            assert f.temperature == 2500 and f.sheet == cycle[i % len(cycle)]
            assert z._reflect(z._reflect(f)) == f
    for c, i, mirror in ((5, 0, False), (7, -1, False), (6, 240000, False), (-7, 16, True)):
        with pytest.raises(ValueError):
            z.surface_seed(c, i, mirror)


def test_inclusion_and_outcome_checks() -> None:
    for c, low, high in ((6, 3.24, 5.0), (-7, 1.37, 3.60)):
        for radius, energy, m in ((3, low - 0.01, 32), (1.8, low, 1), (1, high, 1), (1.81, high, 8), (0, high+0.01, 8)):
            for i in range(16):
                s = z.surface_seed(c, i)
                coin = hashlib.blake2b(s.to_bytes(8, "little"), digest_size=8, person=b"st-rm34-sample").digest()[0]
                assert z.inclusion(c, i, radius, energy) == (m, coin % m == 0)
    assert z.inclusion(7, 0, 3, 0) == z.inclusion(-6, 0, 3, 0) == (1, True)
    row = dict(zip(z.SURFACE_FIELDS, map(str, z.surface_one((6, 0))), strict=True))
    assert row["fate"] == "5"
    z.validate_surface(row, 6, 0)
    for key, value in (("sheet", "0"), ("nonce", "0"), ("m", "1"), ("fate", "0"), ("dE", "1")):
        with pytest.raises(ValueError):
            z.validate_surface({**row, key: value}, 6, 0)


def test_inverse_probability_keeps_skips_in_denominator() -> None:
    rows = [dict(gap="0", E="0", K="0", fate="5", m="32", sheet="2") for _ in range(60)]
    rows[0].update(fate="1", m="8")
    rows[1].update(fate="1", sheet="4", m="1")
    rows[2].update(fate="4", sheet="4", m="8")
    rows[3].update(fate="2", sheet="4", m="8")
    # Synthetic signed channel to exercise all fates and an unequal hit pair.
    d = z.rate_details(-7, 2500, rows, law22=True)
    speed = math.sqrt(8 * qct.KB * 2500 / (math.pi * qct.AMU * qct.air_mu(7, reverse=True)))
    k = math.pi * 9e-9 * speed * float(6 / z.electronic_denominator(7, 2500)) * (9000 / 2500)**3.5
    assert math.isclose(d.total.k, k * 9 / 60)
    assert math.isclose(d.total.k_all_timeouts, k * 17 / 60)
    assert math.isclose(d.total.ess, 81/65) and math.isclose(d.total.share, 8/9)
    assert math.isclose(d.components[2], k * 8 / 60) and math.isclose(d.components[4], k / 60)
    assert math.isclose(d.deleted[0], k / 58) and math.isclose(d.deleted[1], k * 8 / 58)
    assert math.isclose(d.deleted[2], k * 9 / 58)
    assert z.raw_gates([1/3, 1, 3], -5000, -4000) == (True,) * 4
    assert not z.raw_gates([1.0] * 3, -5000.01, -4000)[-1]
    assert not z.raw_gates([1.0] * 3, None, -4000)[-1]


def test_surface_dispatch(monkeypatch: pytest.MonkeyPatch) -> None:
    calls: list[tuple[int, int]] = []

    class Function:
        def __call__(self, c: int, *args: Any) -> int:
            calls.append((c, args[-1]))
            return 0

    class Stub:
        integrate_surface = Function()

    monkeypatch.setattr(core.ct, "CDLL", lambda _: Stub())
    core._library.cache_clear()
    try:
        for c in z.SURFACE_N:
            for i in range(3):
                f = z.surface_launch(c, i, True)[0]
                if f.sheet in (0, 6):
                    with pytest.raises(ValueError):
                        core.native(abs(c), f, reverse=c < 0)
                else:
                    assert core.native(abs(c), f, reverse=c < 0)[1] == f
                    assert calls[-1] == (c, law.height(f.sheet))
        assert z.surface_one((7, 0))[7] == 0
    finally:
        core._library.cache_clear()


def test_mirror_and_table_pins() -> None:
    def rows(table: str) -> list[dict[str, str]]:
        with Path(f"{z.RM34}_{table}.tsv").open() as stream:
            return list(csv.DictReader(stream, delimiter="\t"))

    mirror = rows("mirror")
    assert [(int(r["case"]), int(r["index"])) for r in mirror] == [(c, i) for c in z.SURFACE_N for i in range(16)]
    for r in mirror:
        f = z.surface_launch(int(r["case"]), int(r["index"]), True)[0]
        state = law.ZELDOVICH_SURFACES.genesis(f, Fraction(1, 100))
        assert (f.sheet, f.nonce) == (int(r["sheet"]), int(r["nonce"]))
        assert r["status"] == "PASS" and int(r["boundaries"]) == 513
        assert r["start_root"] == state.root() == r["return_root"]
        assert float(r["max_abs_dE_eV"]) <= 0.01
    rates = {(int(r["case"]), int(r["T"])): r for r in rows("rates")}
    assert set(rates) == {(c, t) for c in z.SURFACE_N for t in (z.TEMPS if c > 0 else z.RM30_T)}
    samples = rows("sampling")
    for r in rows("fates"):
        n = z.SURFACE_N[int(r["case"])]
        assert n == int(r["n"]) == sum(int(r[k]) for k in "escaped hit unresolved guard identity skipped".split())
        bucket = [s for s in samples if s["case"] == r["case"]]
        assert sum(int(s["candidates"]) for s in bucket) == n
        assert sum(int(s["integrated"]) for s in bucket) == n - int(r["skipped"])
        assert sum(int(s["hits"]) for s in bucket) == int(r["hit"])
    sheets = rows("sheets")
    for (c, t), r in rates.items():
        k = float(r["k"])
        assert 0 < float(r["ess"]) <= int(r["hits"])
        parts = [s for s in sheets if int(s["case"]) == c and int(s["T"]) == t]
        assert math.isclose(sum(float(s["contribution"]) for s in parts), k)
        if c > 0:
            assert math.isclose(k / z.reference(c, t), float(r["ratio"]), rel_tol=1e-12)
            assert z.forward_test(float(r["ratio"])) == r["verdict"]
    for r in rows("slopes"):
        c = int(r["case"])
        slope = float(r["slope_K"])
        ref = float(r["reference_K"])
        # float sum() differs in the last ulp before Python 3.12 (compensated sum)
        assert math.isclose(z.signed_slope([float(rates[c, t]["k"]) for t in z.TEMPS]), slope, rel_tol=1e-12)
        assert math.isclose(z.signed_slope([z.reference(c, t) for t in z.TEMPS]), ref, rel_tol=1e-12)
        assert (abs(slope/ref-1) <= 0.25) == (r["verdict"] == "PASS")
    for r in rows("balance"):
        c, t = int(r["case"]), int(r["T"])
        eq = z.equilibrium(c, t)
        assert r["kf"] == rates[c, t]["k"] and r["kr"] == rates[-c, t]["k"]
        assert float(r["Kmodel"]) == eq.Kmodel
        check = z.compare_rates(float(r["kf"]), float(r["se_f"]), float(r["kr"]), float(r["se_r"]), eq)
        assert all(str(v) == r[k] for k, v in check._asdict().items())


@NATIVE
def test_native_arms() -> None:
    g = Random(34034)
    mid = qct.BOX // 2
    for c in (7, -7):
        for i in (0, 1):
            launch = z.surface_launch(c, i, True)[0]
            for j in range(80):
                r = (3*b.Q//2, 7*b.Q//4, 2*b.Q, g.randrange(b.Q, 2*b.Q))[j % 4]
                s = g.randrange(b.Q, 2*b.Q+1)
                left, right = (mid, mid, mid), (mid+s, mid, mid)
                n = (mid+g.randrange(-b.Q, b.Q), mid+r, mid+j)
                frame = replace(launch, x=(n, left, right) if c > 0 else (left, right, n))
                assert z.native(7, frame, -1, reverse=c < 0)[1].p == frame.forces().kick


@NATIVE
@pytest.mark.parametrize("c,i", [(6, 0), (7, 0), (7, 1), (-6, 0), (-7, 0), (-7, 1)])
def test_native_return(c: int, i: int) -> None:
    start = z.surface_launch(c, i, True)[0]
    end = z.native(abs(c), start, 4096, reverse=c < 0)[1]
    f = start
    for _ in range(4096):
        f = f.step()
    assert f == end and f.root() == end.root()
    back = z.native(abs(c), f.flip(), 4096, reverse=c < 0)[1]
    assert type(back) is law.Frame
    assert replace(back.flip(), tick=0) == start
