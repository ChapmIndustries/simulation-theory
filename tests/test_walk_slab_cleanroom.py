"""KD worked examples, local identities, registration and sensitivity."""
from dataclasses import replace
from hashlib import sha256

import pytest

from experiments import walk_slab_cleanroom as kd
from impl import walk_slab_ref as ref
from simtheory.contracts import walk_slab as law


def test_input_pins_and_population(tmp_path):
    kd.freeze()
    bad = tmp_path / "bad.md"
    bad.write_bytes(kd.PLAN.read_bytes()+b" ")
    with pytest.raises(ValueError, match="plan changed"):
        kd.freeze(bad)
    jobs = list(kd.population())
    assert len({job.args for job in jobs}) == len(jobs) == 391
    assert sha256(b"".join(job.record() for job in jobs)).hexdigest() == (
        "411cec3c90d09a286dcfa2574022e3b7b1c62b3793934407deabe8471cfa1e1f")
    assert sum(job.ticks for job in jobs[:19]) == 11520
    assert sum(job.ticks for job in jobs[19:]) == 35283
    for block in range(12):
        start = 19+31*block
        assert sorted(job.args[0] for job in jobs[start:start+31]) == list(range(4, 65, 2))
    for i, job in enumerate(jobs[19:]):
        g = law.Setup(*job.args)
        assert ref.Settings(*job.args).record() == job.args
        assert (g.length == 0, g.active(g.origin), g.active(g.origin+1)) == (
            i % 4 == 0, i % 4 == 1, i % 4 == 2)


def test_two_north_and_encoder():
    c = ref.Settings(8, 0, 4096, 5, 0, 3)
    a = ref.genesis(c)
    b = ref.step(c, a)
    assert b.records(c) == (
        b"8 0 4096 5 0 3\n1 1 0 1 16380\n0 0 0 0 0\n-4 0 0 0 0\n0 0 0 0 0\n0 0 0 0 0\n")
    z = ref.step(c, b)
    assert z.D == 16 and z.k == 65480 and z.m == 2
    assert z.B == (-4, 0, 0, 0, 4)
    assert z.Y == (-24, -4, 0, 0, -4)
    assert ref.energy(c, z).total == 4 * z.D**2 * 4096
    assert a == ref.genesis(c)


def test_cold_and_warm():
    c = ref.Settings(8, 1, 0, 9, 3, 3)
    cold = ref.genesis(c)
    assert ref.step(c, cold) == replace(cold, n=1)
    # The non-genesis fixture's conserved total is nine units of field energy.
    a = replace(cold, Y=(1,)*9)
    b = ref.step(c, a)
    assert (b.m, b.k, b.p[3], b.Y[3]) == (1, 3, -4, -1)
    assert ref.local_h(c, b, 3) == 16
    e = ref.energy(c, b)
    assert (e.onboard, e.field, e.kinetic, e.stagger) == (48, 516, 16, -4)
    assert e.total == 16*ref.energy(c, a).total


def test_zero_price_boundary_then_refusal_does_not_freeze_the_slab():
    c = ref.Settings(8, 1, 1, 9, 3, 3)
    b = ref.step(c, ref.genesis(c))
    assert (b.k, b.m) == (0, 1)
    z = ref.step(c, b)
    assert (z.D, z.k, z.m, z.p[3], z.Y[3], z.B[2], z.B[3]) == (16, 0, 1, 16, -4, 4, -4)
    assert ref.energy(c, z).total == 4*z.D**2


@pytest.mark.parametrize("period", [4, 64])
def test_orbit_and_old_westward_transport(period):
    c = ref.Settings(period, 1, 4096, 9, 7, 8)
    a = ref.genesis(c)
    for tick in range(1, period+1):
        b = ref.step(c, a)
        assert b.m == tick % period
        if tick in (period//2, period):
            east = tick == period//2
            assert c.xy(b.m) == ((8, period//2-1) if east else (7, 0))
            assert b.k-4*a.k == (-b.D if east else b.D)
            # Left cell residual before adding K transport.
            def flux(i, before=a, after=b):
                j = (i+1) % c.width
                return 4*after.B[i]*(4*before.Y[j] + after.Y[j])

            h = ref.local_h(c, b, 7) - 16*ref.local_h(c, a, 7)
            carried = 4*b.D*(b.k if east else -4*a.k)
            resident_change = 4*b.D*(-4*a.k if east else b.k)
            assert h + resident_change + flux(7) - flux(6) == -carried
        a = b


def test_one_neighbour_light_cone():
    c = ref.Settings(12, 0, 4096, 13, 0, 7)
    a = ref.genesis(c)
    # Change only a distant prepared Y. No site outside its closed
    # one-neighbour interval, including the payment decision, may respond.
    other = replace(a, Y=a.Y[:6]+(3,)+a.Y[7:])
    b = ref.step(c, a)
    z = ref.step(c, other)
    assert b.header(c) == z.header(c)
    changed = {i for i in range(c.width) if (b.X[i], b.Y[i], b.B[i], b.p[i]) !=
               (z.X[i], z.Y[i], z.B[i], z.p[i])}
    assert changed == {5, 6, 7}


@pytest.mark.parametrize("key", ["n", "m", "k", "X", "Y", "B", "p"])
def test_one_component_corruption(key):
    c = ref.Settings(8, 1, 17, 7, 1, 2)
    a = ref.genesis(c)
    b = ref.step(c, a)
    value = getattr(b, key)
    bad = value+1 if isinstance(value, int) else value[:-1]+(value[-1]+1,)
    with pytest.raises(ref.Violation):
        ref.audit(c, a, replace(b, **{key: bad}))


def test_conserved_total_cannot_hide_a_swapped_location():
    c = ref.Settings(8, 0, 8, 5, 0, 3)
    g = law.Setup(*c.record())
    a = ref.step(c, ref.genesis(c))
    s = law.step(g, law.initial(g))
    bad = replace(s, ey=s.ey[1:]+s.ey[:1])
    assert law.accounts(s) == law.accounts(bad)
    result = kd.Result("fault")
    kd.compare_state(result, 1, c, a, bad)
    assert [d.split()[2] for d in result.diffs] == ["Y[0]", "Y[4]", "H[0]", "H[4]"]


def test_detect_canceling_account_errors_and_wrong_digest(monkeypatch):
    job = kd.Case("fault", (8, 1, 32, 5, 1, 1), 2)
    assert not kd.run_case(job).diffs
    original = law.accounts

    def altered(s):
        k, f, p, st = original(s)
        return k, f, p+1, st-1

    monkeypatch.setattr(law, "accounts", altered)
    monkeypatch.setattr(kd.xb, "digest", lambda g, s: "changed")
    result = kd.run_case(job)
    assert result.states == 3
    assert [d.split()[2] for d in result.diffs] == ["kinetic", "stagger"]*3+["fingerprint"]


def test_domain_observations():
    patterns = [(l == "accept", r == "accept") for _, l, r in kd.domain()]
    assert patterns == [(True, False)]*3+[(False, True)]
    for args in [(5, 0, 1, 5, 0, 0), (8, 2, 1, 5, 0, 0), (8, 1, -1, 5, 0, 2)]:
        with pytest.raises(ValueError):
            ref.Settings(*args)
