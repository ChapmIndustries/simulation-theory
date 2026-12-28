"""Tests for the independent reference, its adapter and the probe domains."""
from dataclasses import fields, replace
from hashlib import sha256

import numpy as np
import pytest

from experiments import walker_magnetized_plasma_cleanroom as mb
from impl import walker_magnetized_plasma_ref as ref


def start(job):
    return ref.Slice.prepare(job.box, job.launch())


def probe(name):
    return next(j for j in mb.probes() if j.key == name)


def test_manifest():
    jobs = list(mb.schedule())
    assert len(jobs) == len(mb.TARGET) == 10
    assert {j.key for j in jobs} == set(mb.TARGET)
    assert sum(j.steps for j in jobs) == 2592
    assert len(list(mb.probes())) == 20
    for job in jobs:
        a = job.launch()
        assert a.shape == ((1, 1120, 4, 2) if job.box.axial else (128, 128, 4, 2))
        occupied = (a != 0).any(axis=(2, 3))
        assert int(occupied.sum()) == (1 if job.key == "P" else
                                       23 if job.box.axial else 25)


@pytest.mark.parametrize("name", ["row-north", "row-single"])
def test_example(name):
    s = start(probe(name))
    assert s.d == s.D == 64
    one = s.step()
    assert one.d == 256 and one.D == 4352
    assert 4*one.j[0, 8, 1, 0] == one.d
    assert 4*one.e[0, 8, 1, 0] == -one.D
    assert list(one.accounts()["field"]) == [8*one.D**2, 0, 0, 0]
    assert list(one.support) == [-8*one.D**2, 0, 0, 0]
    two = one.step()
    assert 16*two.b[0, 8, 0] == -two.D
    assert 16*two.b[0, 7, 0] == two.D
    x, y = two.p[0, 8, :, 0]
    if name == "row-single":
        assert x == 0 and 4*y == two.D and not two.c.any()
    else:
        assert 17*x == -two.D and 17*y == 4*two.D
        assert list(68*two.c[0, 8:10, 0]) == [-two.D, two.D]
        assert x*x + (y-two.D//4)*y == 0


def test_quantizer():
    assert [ref.nearest([k, 0, 0, 0], 2) for k in (-5, -3, -1, 1, 3, 5)] == [
        -2, -2, 0, 0, 2, 2]
    a, b = 1, 0
    for _ in range(40):
        a, b = 3*a-4*b, 3*b-2*a
    # (3 - 2 sqrt(2))^40 is positive, below 2^-100.
    assert ref.nearest([1+2*a, 0, 2*b, 0], 2) == 1
    assert ref.nearest([1-2*a, 0, -2*b, 0], 2) == 0
    assert ref.nearest([0, 1, 0, -1], 1) == 1


def test_real_ring():
    r = np.eye(4, dtype=object)
    table = {(1, 1): [2, 0, 1, 0], (1, 2): [0, 1, 0, 1],
             (1, 3): [0, 0, 1, 0], (2, 2): [2, 0, 0, 0],
             (2, 3): [0, 1, 0, -1], (3, 3): [2, 0, -1, 0]}
    for (i, j), value in table.items():
        assert list(ref.dot(r[i], r[j])) == list(ref.dot(r[j], r[i])) == value
    z = np.array([[1, 0, 0, 1, 1, 0, 0, 0]], dtype=object)
    assert list(ref.weights(z)[0]) == [3, 1, 0, 1]
    for i in range(16):
        u = ref.twist(z, np.array([i]))
        assert np.array_equal(ref.twist(u, np.array([-i])), z)
        assert np.array_equal(ref.weights(u), ref.weights(z))


def test_signed_price_and_switch():
    s = start(replace(probe("row-north"), x=1, ports=(1, 0, 0, 0),
                      imaginary=(0, 1, 0, 0)))
    assert list(s.k) == [0, 16, 0, 16]
    s = start(probe("diag-north"))
    changes = 0
    for _ in range(6):
        nxt = s.step()
        changes += np.count_nonzero(s.links != nxt.links)
        twice, _ = ref.hop(nxt.psi, nxt.links, None)
        assert np.array_equal(ref.price(nxt.psi, twice), nxt.k)
        s = nxt
    assert changes > 0


@pytest.mark.parametrize("guide", [4, 8])
def test_signed_rotation(guide):
    # The grid accepts only nonnegative guides. Conjugate the positive
    # public kick by F=diag(1,-1), since F R F = -R.
    with pytest.raises(ValueError):
        mb.api.Grid(16, 4, -guide, 0, 3)
    job = probe("row-north")
    job = replace(job, box=replace(job.box, m=guide))
    neg = replace(job.box, m=-guide)
    g, s = mb.oracle(job)
    s = mb.api.step(g, s)
    active, _ = neg.geometry()
    pos = mb.api.kick(g, s).transpose(1, 2, 0, 3)
    neg_input = start(replace(job, box=neg)).step()
    out = ref.kick(neg, active, neg_input.p, neg_input.e)
    assert out[0, 8, 0, 0] == -pos[0, 8, 0, 0] > 0
    assert out[0, 8, 1, 0] == pos[0, 8, 1, 0] > 0
    for _ in range(4):
        p = s.p.transpose(1, 2, 0, 3)
        e = s.e.transpose(1, 2, 0, 3)
        reflect = np.array([[1], [-1]], dtype=object)
        q = ref.kick(neg, active, p*reflect, e*reflect)
        assert np.array_equal(mb.first(q*reflect), mb.api.kick(g, s))
        s = mb.api.step(g, s)


@pytest.mark.parametrize("args", [(8, 4, 4, 0, 3), (16, 0, 4, 0, 3),
                                  (16, 4, 4, 7, 2), (16, 4, 4, 0, -1)])
def test_oracle_boundaries(args):
    with pytest.raises(ValueError):
        mb.api.Grid(*args)


def test_zero_and_nonintegral_launch():
    job = probe("row-empty")
    a = job.launch()
    with pytest.raises(ValueError):
        ref.Slice.prepare(job.box, 0*a)
    a[0, 8, 0, 0] = 1.25
    with pytest.raises(TypeError):
        ref.Slice.prepare(job.box, a)


def test_material_and_guards():
    r = start(probe("row-north"))
    assert list(r.active[0, 10]) == [False, True]
    d = start(probe("diag-north"))
    assert list(d.active[8, 10]) == [False, False]
    for name in ("row-empty", "diag-empty"):
        assert not start(probe(name)).active.any()
    assert start(probe("diag-seam")).active.all()
    for i, when in enumerate([0, 0, 1, 1, 0, 0]):
        job = probe(f"edge{i}")
        s = start(job)
        guard = mb.geometry(job.box)[1]
        assert mb.touched(s, guard) == (when == 0)
        assert mb.touched(s.step(), guard)
    z = start(replace(probe("diag-north"), x=3, y=3))
    assert mb.touched(z, mb.geometry(z.box)[1])  # signed layer only


def test_locality_on_prepared_states():
    job = probe("diag-north")
    a, b = job.launch(), job.launch()
    a[8, 11, 1, 0] = b[8, 11, 3, 0] = 2
    x, y = [ref.Slice.prepare(job.box, launch) for launch in (a, b)]
    for _tick in (1, 2):
        x, y = x.step(), y.step()
        for name in ("psi", "rho", "beta", "j", "e", "p", "a", "c", "b", "links"):
            assert np.array_equal(getattr(x, name)[8, 8], getattr(y, name)[8, 8])
        assert not np.array_equal(x.psi, y.psi)


def test_energy_audit_detects_one_coefficient():
    r = start(probe("row-complex")).step()
    bad = r.support.copy()
    bad[3] += 1
    with pytest.raises(ArithmeticError, match="energy"):
        replace(r, support=bad).audit()


@pytest.mark.parametrize("field", [f.name for f in fields(mb.api.State)])
def test_comparison_and_digest_report_mutation(field):
    job = probe("diag-complex")
    g, s = mb.oracle(job)
    r, s = start(job).step(), mb.api.step(g, s)
    v = getattr(s, field)
    if isinstance(v, np.ndarray):
        v = v.copy()
        v.flat[-1] += 1
    else:
        v += 1
    bad = replace(s, **{field: v})
    tally = mb.Tally()
    mb.compare_slice(tally, r, g, bad, mb.geometry(job.box)[0])
    assert tally.diffs > 0
    assert f"state.{field}" in tally.first_diff
    assert mb.terminal(vars(bad).values()) != mb.terminal(mb.record(r).values())


@pytest.mark.parametrize("idx", range(5))
def test_account_mutation(monkeypatch, idx):
    job = probe("row-north")
    r, (g, s) = start(job), mb.oracle(job)
    values = [a.copy() for a in mb.api.balances(g, s)]
    values[idx][2] += 1
    monkeypatch.setattr(mb.api, "balances", lambda g, s: values)
    tally = mb.Tally()
    mb.compare_slice(tally, r, g, s, mb.geometry(job.box)[0])
    assert tally.diffs >= 2 and "energy." in tally.first_diff


def test_wire_bytes():
    known = bytes.fromhex("010000 0100ff 01007f 02008000 020080ff")
    assert mb.terminal([0, -1, 127, 128, -128]) == sha256(known).hexdigest()


def test_end_to_end():
    for name in ("edge0", "diag-complex", "row-cold"):
        job = probe(name)
        ok, msg, tally = mb.replay(job)
        assert ok, msg
        assert tally.energy == 28*(job.steps+1)
        assert tally.diffs == 0


@pytest.mark.parametrize("guide", [4, 8])
def test_negative_axial_trajectory_under_reflection(guide):
    """Extra sign check. At fixed phases, conjugate and swap N/S."""
    job = probe("row-complex")
    positive = replace(job, box=replace(job.box, m=guide))
    negative = replace(positive, box=replace(positive.box, m=-guide))
    r = start(negative)
    perm = (0, 3, 2, 1)
    g, s = mb.oracle(replace(
        positive, ports=tuple(job.ports[i] for i in perm),
        imaginary=tuple(-job.imaginary[i] for i in perm)))
    seen = False
    for tick in range(7):
        if tick:
            s = mb.api.step(g, s)
            r = r.step()
        assert np.array_equal(s.links, g.bias)
        assert np.array_equal(r.links, r.bias)
        assert (s.t, s.d, s.den) == (r.tick, r.d, r.D)
        spinor = s.psi[list(perm)].copy()
        spinor[..., 1:] = -spinor[..., 1:][..., ::-1]
        assert np.array_equal(spinor, mb.first(r.psi))
        for name in ("rho", "beta", "support"):
            assert np.array_equal(getattr(s, name), getattr(r, name))
        assert np.array_equal(s.charge, r.c)
        assert np.array_equal(s.k, -r.k)
        assert np.array_equal(s.total, -r.initial)
        assert np.array_equal(s.b, -r.b)
        for name in ("e", "a", "j", "p"):
            v = getattr(s, name).copy()
            v[1] = -v[1]
            assert np.array_equal(v, mb.first(getattr(r, name)))
        accounts = r.accounts()
        for name, v in zip(("walk", "support", "field", "square", "stagger"),
                           mb.api.balances(g, s), strict=True):
            assert np.array_equal(-v if name == "walk" else v, accounts[name])
        seen |= bool(r.p.any())
    assert seen


def test_comparator_exact_types():
    tally = mb.Tally()
    with pytest.raises(TypeError):
        tally.compare(0, "state", "k", np.array([1], object), np.array([1.0], object))
    tally.compare(0, "state", "d", 2**63 - 1, 2**63)
    assert tally.diffs == 1
    with pytest.raises(ValueError):
        mb.geometry(ref.Box(16, True, 7, 2, 4, 4))
