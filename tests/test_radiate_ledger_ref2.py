"""Contract examples and independent controls for the second implementation."""
from dataclasses import replace
from math import isqrt

import pytest

from impl import radiate_ledger_ref2 as r


def launch(values, q=16, gauge=0, feedback=1):
    pairs = [(0, 0)]*(4*q*q)
    for (port, x, y), pair in values.items():
        pairs[port*q*q+y*q+x] = pair
    return r.token(r.Box(q, q, gauge, feedback), pairs)


def seam(gauge=0, feedback=1):
    return launch({(p, 15, 0): (u, 0) for p, u in enumerate((-1, 1, 1, 1))},
                  gauge=gauge, feedback=feedback)


def test_xb9_worked_seam():
    state = r.prepare(seam())
    first = r.step(state)
    second = r.step(first)
    assert (state.d, first.d, second.d) == (4, 16, 64)
    assert first.psi[0][2] == (4,)+(0,)*7
    assert first.rho[0] == (64, 0, 0, 0)
    assert first.beta[15] == first.e[15][0] == (-64, 0, 0, 0)
    assert first.field == (8192, 0, 0, 0)
    assert first.support == (-8192, 0, 0, 0)
    assert not any(map(any, first.b))
    assert second.b[15] == second.a[15][0] == (64, 0, 0, 0)
    assert second.b[255] == (-64, 0, 0, 0)
    assert second.links[15][0] == 1
    assert r.step(r.step(r.prepare(seam(feedback=0)))).links[15][0] == 0
    assert second.total == r.times(256, state.total)
    assert second.total == r.plus(r.plus(second.field, r.times(second.d, second.k)),
                                  second.support)


@pytest.mark.parametrize("q", [16, 32])
@pytest.mark.parametrize("pair,k,re", [((0, 1), 2, 0), ((1, 0), 0, 2)])
def test_overlap_sign_and_scale(q, pair, k, re):
    s = r.prepare(launch({(1, 0, 0): (1, 0), (2, 1, 0): pair}, q))
    assert s.k == (k,) + (0,)*(q//4-1)
    assert s.re == (re,) + (0,)*(q//4-1)


def test_rounding():
    assert [r.rounded((v, 0, 0, 0), 2) for v in (-5, -3, -1, 1, 3, 5)] == [
        -2, -2, 0, 0, 2, 2]
    # The selected cosine is sqrt(2). Straddle 1/2 at high precision.
    scale = 1 << 190
    floor = isqrt(2*scale*scale)
    for h in (4, 8):
        for offset in (0, 1):
            v = [1-floor-offset]+[0]*(h-1)
            v[h//2] = scale
            assert r.rounded(tuple(v), 2) == 1-offset
            assert r.rounded(r.times(-1, v), 2) == offset-1


def test_codec():
    raw = seam()
    assert r.token(*r.decode(raw)) == raw
    assert r.z(0) == bytes(5)
    assert r.z(-256) == bytes.fromhex("01020000000001")
    for bad in (raw[:-1], raw+b"x", raw[:12]+b"\2"+raw[13:],
                raw[:14]+b"\1"+raw[15:], raw[:14]+b"\2"+raw[15:],
                raw[:14]+bytes.fromhex("000100000000")+raw[19:],
                raw[:14]+bytes.fromhex("0001100000")+raw[19:],
                raw[:14]+bytes(10240), bytes(r.LIMIT+1)):
        with pytest.raises(r.Invalid):
            r.decode(bad)
    assert r.decode(launch({(0, 0, 0): (1 << 32767, 0)}))[1][0][0] == 1 << 32767
    with pytest.raises(r.Invalid):
        launch({(0, 0, 0): (1 << 32768, 0)})


def test_shapes_and_odd_tree():
    for q in (16, 32):
        for n in range(8, 25):
            if (q, n) != (16, 16):
                with pytest.raises(r.Invalid):
                    r.Box(q, n, 0, 1)
    a, b, c = (bytes([i])*32 for i in range(3))
    left = r.digest(b"st-rad-node", a+b)
    assert r.tree([a, b, c]) == r.digest(b"st-rad-node", left+c)


def test_gauge_and_locality():
    a, b = (r.prepare(seam(g)) for g in (0, 1))
    for _ in range(4):
        a, b = r.step(a), r.step(b)
        for key in ("rho", "beta", "e", "a", "b", "j", "k", "re", "field", "support", "total"):
            assert getattr(a, key) == getattr(b, key)
        for i, (left, right) in enumerate(zip(a.psi, b.psi)):
            x, y = i % 16 - 8, i//16 - 8
            assert tuple(r.phase(p, -x*y) for p in left) == right
    # Swap a remote launch sign without altering the global divisor.
    result = []
    for sign in (-1, 1):
        s = r.prepare(launch({(0, 1, 1): (5, 2), (3, 8, 9): (sign, 0)}))
        result.append(tuple(r.records(r.step(s)))[1+17])
    assert result[0] == result[1]


def test_detached_replay():
    data = seam()
    tip = r.Chain.start(data, r.root(r.prepare(data)))
    for _ in range(2):
        child, header = r.produce(tip.state, r.block_hash(tip.history[-1]))
        claim = r.snapshot(child)
        rejected = replace(tip.state, support=(1, 0, 0, 0))
        with pytest.raises(r.Invalid):
            tip.accept(header, claim, rejected)
        with pytest.raises(r.Invalid):
            tip.accept(header, claim[:-1])
        happy = tip.accept(header, claim)
        assert happy.state == child and happy.history[:-1] == tip.history
        assert len(header) == 148
        tip = happy


def test_population_reproducibility():
    pytest.importorskip("numpy")
    from experiments import radiate_ledger_cleanroom2 as d

    d.verify_pins()
    cases = list(d.population())
    assert len(cases) == 203
    assert sum(case[5]+1 for case in cases) == 4299
    assert [(c[1], c[2], c[3], c[4]) for c in cases[:3]] == [
        (16, 96, 0, 1), (32, 96, 0, 1), (16, 16, 1, 1)]
    counts = {}
    unique = set()
    for i, (_, q, n, gauge, on, steps, pairs) in enumerate(cases[3:]):
        assert q == n == 16 and steps == 8+i % 25
        assert sum(any(p) for p in pairs) == (1, 2, 7, 31, 128, 256, 512, 1024)[(i//4) % 8]
        counts[gauge, on] = 1+counts.get((gauge, on), 0)
        unique.add(r.token(r.Box(q, n, gauge, on), pairs))
    assert len(unique) == 200 and sorted(counts.values()) == [50]*4


def test_paired_seam_controls():
    pytest.importorskip("numpy")
    from experiments import radiate_ledger_cleanroom2 as d

    d.verify_pins()
    case = list(d.population())[2]
    decisions = d.attacks(case, verbose=False)
    assert set(decisions) == {"trust", "trailing", "parent_hash", "height", "ruleset",
                              "mass", "producer", "state_root", "claim"}
    assert set(decisions.values()) == {(True, True)}
