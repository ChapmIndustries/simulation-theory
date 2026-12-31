"""Observer and analysis invariants. Only the last test uses the native driver."""

from bisect import bisect_right
from fractions import Fraction
from pathlib import Path

import pytest

from experiments import rm29 as rm
from simtheory import qct
from simtheory.contracts import reactive_bend as b

REGISTRATION = Path("runs/2026-12-31_rm29_REGISTRATION.md")


def test_fixed_sample_and_supplement(tmp_path: Path) -> None:
    jobs = rm.plan(REGISTRATION)
    primary = [int(r["index"]) for r in jobs if int(r["index"]) % 3 == 0]
    assert sorted(primary) == list(range(0, 3300, 3))
    assert sorted(int(r["index"]) for r in jobs if int(r["index"]) % 3) == [220, 2486, 2683]
    bad = tmp_path / "reg"
    bad.write_bytes(REGISTRATION.read_bytes() + b" ")
    with pytest.raises(ValueError, match="registration"):
        rm.plan(bad)
    raw = tmp_path / "raw"
    rm.write_tsv(raw, rm.FIELDS + rm.EXTRA, [])
    with pytest.raises(ValueError, match="missing"):
        rm.checked(REGISTRATION, raw)


def test_exact_bands_and_bins() -> None:
    assert [rm.band(n, 1000) for n in (1939, 1940, 7780, 7781)] == ["low", "inside", "inside", "high"]
    assert rm.band(1940, 1000, 1944, 7776) == "low"
    assert rm.band(4, 0) == "undefined"
    assert rm.odds(0, 2)[:2] == (0, 0)
    assert bisect_right(rm.EDGES, -Fraction(1, 10**25)) == 0
    for index, edge in enumerate(rm.EDGES, 1):
        assert bisect_right(rm.EDGES, edge) == index
    assert bisect_right(rm.EDGES, Fraction(5)) == len(rm.BINS) - 1


def test_partners_and_invalid_exits() -> None:
    assert rm.fragments(4, 4 + 256) == (("OH", (0, 2)), ("OH", (1, 3)))
    assert rm.fragments(4, 8 + 128) == (("OH", (0, 3)), ("OH", (1, 2)))
    assert rm.fragments(5, 8194) == (("H2", (0, 1)), ("O2", (2, 3)))
    assert rm.fragments(6, 4 + 128 + 2) == (("H2O", (0, 1, 2)),)
    for kind in (0, 1, 2):
        assert not rm.fragments(kind, 8328)
    for kind, links in ((3, 0), (4, 4 + 128), (5, 8192), (6, 4 + 256)):
        with pytest.raises(ValueError):
            rm.fragments(kind, links)


def test_internal_energy_uses_centered_motion_and_removes_boost() -> None:
    # H-O along x. A transverse relative velocity must count as rotation.
    st = b.State(28*b.Q, (b.H, b.O), (b.ZERO, (b.Q, 0, 0)), (b.ZERO,)*2)
    ma, mb = b.MASS
    rel = ((0, b.Q, 0), (0, -b.Q, 0))
    shifted = tuple((m*17, p[1] - m*13, 7*m) for p, m in zip(rel, b.MASS, strict=True))
    rest = rm.internal(st, st.p, "OH", (0, 1))
    assert rest == Fraction(rm.md.TRANSFER.forces(st).potential, b.U) + Fraction(4411, 1000)
    expected = rest + Fraction(b.Q**2 * (ma + mb), ma*mb*1024*b.U)
    assert rm.internal(st, rel, "OH", (0, 1)) == expected
    assert rm.internal(st, shifted, "OH", (0, 1)) == expected


def test_clock_boundaries() -> None:
    for limit in rm.LIMITS:
        stop = 17 + limit + rm.WAIT
        rm.check_clock(stop, 4, 17, limit, limit)
        rm.check_clock(17 + limit, 0, 17, -1, limit)
        with pytest.raises(ValueError):
            rm.check_clock(stop + 1, 4, 17, limit + 1, limit)
        with pytest.raises(ValueError):
            rm.check_clock(17 + limit - 1, 0, 17, -1, limit)
        with pytest.raises(ValueError):
            rm.check_clock(301751 + limit, 0, 301751, -1, limit)


def test_rm29_native_pair_and_legacy_clock() -> None:
    native = pytest.importorskip("experiments._qct")
    seed = 2120261233000000
    st = qct.sample(14, 3, 1500, seed, 4.5)[0]
    draw = rm.md.SPIN_WEIGHTED.draw(seed)
    for law in (14, 17):
        common = (law, 3, st.x, st.p, -3, rm.WAIT)
        _, old = native.run(*common, 30175, rm.tables(), 201168, draw)
        early, late = native.run(*common, 201168, rm.tables(), 2011687, draw)
        assert early == old == late
        with pytest.raises(ValueError):
            native.run(*common, 201168, rm.tables(), 2011688, draw)
    with pytest.raises(ValueError):
        native.run(9, 3, st.x, st.p, -3, rm.WAIT, 201168, rm.tables(), 2011687, 0)
