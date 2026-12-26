"""ZB-1 regression, independent witnesses and sensitivity to bad observations."""

import hashlib
from dataclasses import replace
from struct import error as StructError

import pytest

from experiments import recoiling_walker_differential as diff
from impl import recoiling_walker_ref as ref

M, G = 2**32, 2**64


def small(mass=64, select=1, wave=None):
    cells = [ref.Site()] * 49
    p = diff.beam(0) if wave is None else wave
    cells[24] = ref.Site(plus=p, minus=p)
    return diff.Case("example", 7, 7, tuple(cells), 16, (3, 3), mass, select, (None,) * 3, 256 * G)


def test_full_registered_differential(capsys):
    # Post-run replay fixture, deliberately outside the prospective runner.
    diff.main()
    out = capsys.readouterr().out
    assert "262 histories | 849 transitions | 1111 snapshots | 0 differences | 0 rejected" in out
    assert (
        "All roots SHA-256 3f33102ecd1b89cc0327efca467dc7ce4ce71d89846ce3ec49173978b56e70c8" in out
    )
    assert (
        hashlib.sha256(out.encode()).hexdigest()
        == "4d15feccab213019c3a66450db7672cd05e4794d57f1cb4124b4793c22423d22"
    )


@pytest.mark.parametrize(
    "name", [diff.PLAN, "impl/recoiling_walker_ref.py", "src/simtheory/contracts/backreaction.py"]
)
def test_pin_break_stops_before_genesis(name, monkeypatch):
    original = diff.Path.read_bytes

    def changed(p):
        raw = original(p)
        return raw + b"\n" if p == diff.ROOT / name else raw

    monkeypatch.setattr(diff.Path, "read_bytes", changed)
    monkeypatch.setattr(diff, "registered", lambda: pytest.fail("reached genesis"))
    with pytest.raises(diff.Difference, match=name):
        diff.main()


def test_pin_break_in_runner(monkeypatch):
    original = diff.Path.read_bytes

    def changed(p):
        return original(p) + (b"# changed\n" if p == diff.Path(diff.__file__) else b"")

    monkeypatch.setattr(diff.Path, "read_bytes", changed)
    with pytest.raises(diff.Difference, match="runner pin"):
        diff.verify_pins()


@pytest.mark.parametrize("mass,front", [(64, -1), (1024, -5)])
def test_section_six_recoil_and_terminal_divisibility(mass, front):
    c = small(mass)
    a, b = c.independent(), c.production()
    for t in range(4):
        root = diff.compare(a, b)
        if t == 1:
            assert [(i, s.ex) for i, s in enumerate(a.cells) if s.ex] == [(23, 16), (24, 16)]
            assert a.bodies[0].px == 64 and a.select == -1
            assert [a.bodies[i + 1].fuel for i in (23, 24)] == [c.grain - 4 * G * 16**2] * 2
        if mass == 64 and t:
            assert a.bodies[0] == ref.Body(
                3 + t, 3, 64, 192 * G if t == 1 else 0, 64 if t == 1 else 128, 0, -64, 0
            )
        if t < 3:
            a, b = a.step(), b.step()
    assert a.cells[25].b == front
    for parent in (a, b):
        with pytest.raises(ValueError, match="divisib"):
            parent.step()
    assert diff.compare(a, b) == root


def test_zero_net_q_still_exchanges_phases():
    p = ((1, 0), (0, 0), (0, 1), (0, 0))
    c = small(wave=p)
    a, b = c.independent(), c.production()
    new = a.step()
    diff.compare(new, b.step())
    assert (new.bodies[0], new.select) == (a.bodies[0], 1)
    assert new.cells[23].plus[2] == new.cells[25].minus[0] == (1, 0)
    assert new.cells[25].plus[0] == new.cells[23].minus[2] == (0, 1)


def test_signed_ties_drift_and_recovery():
    assert [ref.nearest(j * M // 2) for j in range(-7, 8, 2)] == [-4, -2, -2, 0, 0, 2, 2, 4]
    body = ref.Body(0, 4, 8, 16 * G)
    first = body.advance(5, 5, 0, (-8, 8))
    assert first == ref.Body(0, 0, 8, 0, -8, 8, -8, -8)
    drift = first.advance(5, 5, 0, (0, 0))
    assert drift == ref.Body(4, 0, 8, 0, -8, 8, 0, 0)
    assert drift.advance(5, 5, 0, (8, -8)) == body._replace(x=4, y=0)


def test_four_way_donor_and_no_regrant():
    # Stock 2. Ask one each east/north/west/south. The eastern neighbour
    # requests 3 east but cannot spend the one arriving on this tick.
    c = small(select=0)
    sites = [s._replace(pos=2, neg=2) for s in c.cells]
    sites[24] = sites[24]._replace(px=M // 2, py=M // 2)
    sites[23] = sites[23]._replace(px=-M // 2)
    sites[17] = sites[17]._replace(py=-M // 2)
    sites[25] = sites[25]._replace(px=3 * M // 2)
    c = replace(c, cells=tuple(sites))
    new = c.independent().step()
    diff.compare(new, c.production().step())
    g = new.cells
    assert (g[24].ex, g[24].ey, g[23].ex, g[17].ey, g[25].ex) == (1, 1, 0, 0, 2)
    assert (g[24].neg, g[25].neg, g[31].neg, g[26].neg) == (0, 1, 3, 4)


def test_vacancy_rejects_nonzero_exchange_without_mutation():
    c = small(select=0)
    cells = tuple(
        s._replace(
            ex=M // 2,
            pos=M if i % 7 < 2 else 0,
            neg=M if i % 7 < 2 else 0,
            px=M // 2 if not i % 7 else 0,
        )
        for i, s in enumerate(c.cells)
    )
    c = replace(c, cells=cells)
    a, b = c.independent().step(), c.production().step()
    root = diff.compare(a, b)
    assert a.bodies[1] == ref.Body(1, 0, G, 0, G, 0, -G)
    with pytest.raises(ValueError, match="empty grain"):
        a.step()
    with pytest.raises(ValueError, match="without a local grain"):
        b.step()
    assert diff.compare(a, b) == root


@pytest.mark.parametrize(
    "change", [{"mass": 16}, {"fuel": 64 * G - 1}, {"grain": 4 * G * 16**2 - 1}]
)
def test_speed_or_budget_rejection_is_atomic(change):
    c = replace(small(), **change)
    a, b = c.independent(), c.production()
    root = diff.compare(a, b)
    for parent in (a, b):
        with pytest.raises(ValueError):
            parent.step()
    assert diff.compare(a, b) == root


def test_shape_integers_and_codec_boundaries():
    c = small()
    with pytest.raises(ValueError, match="site pair"):
        replace(c, site=(0, 0, 64), fuel=0).independent()
    a = c.independent()
    with pytest.raises(ValueError):
        replace(a, k=True)
    with pytest.raises(ValueError):
        replace(a, select=False)
    with pytest.raises(ValueError):
        a.step(((False,) * 7,) * 7)
    with pytest.raises(ValueError):
        a.step(((0,) * 6,) * 7)
    with pytest.raises(ValueError):
        replace(a, tick=1, origin=None)
    with pytest.raises(ValueError):
        replace(a, origin=(1, 0, 0))
    with pytest.raises(ValueError):
        replace(a, bodies=tuple(reversed(a.bodies)))
    with pytest.raises(StructError):
        diff.encode_em(replace(a, tick=1 << 64))
    with pytest.raises(ValueError, match="ion limit"):
        diff.encode_em(replace(a, cells=tuple(s._replace(pos=M + 1, neg=M + 1) for s in a.cells)))
    assert ref.wide(0) == bytes(9)
    assert ref.wide(-256) == b"\x01\x02" + bytes(8) + b"\x01"
    with pytest.raises(ValueError):
        ref.wide(True)


def test_dynamic_gauge_covariance_both_implementations():
    c = diff.seeded(70)
    a, b = c.independent(), c.production()
    alt, other = c.independent(), c.production()
    old_chi = (0,) * (c.w * c.h)
    for tick, phase in enumerate(c.times, 1):
        assert phase is not None
        chi = tuple((tick + i * i + tick * i) % 4 for i in range(c.w * c.h))
        t = tuple(
            tuple((v + chi[y * c.w + x] - old_chi[y * c.w + x]) % 4 for x, v in enumerate(row))
            for y, row in enumerate(phase)
        )
        a, b = a.step(phase), b.step(phase)
        alt, other = alt.step(t), other.step(t)
        assert diff.compare(a, b) != diff.compare(alt, other)
        assert a.bodies == alt.bodies and a.select == alt.select
        for i, (r, u, _, _) in enumerate(ref.stencil(c.w, c.h)):
            s, h = a.cells[i], alt.cells[i]
            assert s[:7] == h[:7]
            assert (h.ax, h.ay) == ((s.ax + chi[r] - chi[i]) % 4, (s.ay + chi[u] - chi[i]) % 4)
            for sign in (-1, 1):
                assert h.walk(sign) == tuple(ref.turn(z, sign * chi[i]) for z in s.walk(sign))
        old_chi = chi


def test_default_lift_on_nontrivial_faces():
    c = diff.seeded(129)
    a = c.independent()
    assert not c.explicit and any(s.b % 4 for s in a.cells)
    assert all(s.ax == 0 for i, s in enumerate(a.cells) if i % c.w != c.w - 1)
    assert all(s.ay == 0 for s in a.cells[:: c.w])
    assert diff.run_case(c) == diff.run_case(replace(c, cells=a.cells, explicit=True))
    bad = (a.cells[0]._replace(b=a.cells[0].b + 1), *a.cells[1:])
    with pytest.raises(ValueError, match="net flux"):
        ref.lift(c.w, c.h, bad)


@pytest.mark.parametrize(
    "name",
    ["selector", "tag.rx", "grain", "negative em", "phase", "account", "inner root", "outer root"],
)
def test_detect_corruption_before_or_at_root(name, monkeypatch):
    """Isolated in-memory faults. No source edits or persistence."""
    c = small()
    a, b = c.independent().step(), c.production().step()
    clean = diff.compare(a, b)
    if name == "selector":
        object.__setattr__(b, "select", 1)
        pattern = "selector"
    elif name == "tag.rx":
        object.__setattr__(b, "tag", replace(b.tag, rx=0))
        pattern = "tag.rx"
    elif name == "grain":
        g, h, *tail = b.grains
        object.__setattr__(
            b, "grains", (replace(g, fuel=g.fuel + 1), replace(h, fuel=h.fuel - 1), *tail)
        )
        pattern = r"grain\[0\].fuel"
    elif name == "negative em":
        b._negative._em.py[0][0] = 1
        pattern = "-1 py"
    elif name == "phase":
        # Same norm, support, energy and momentum, different Gaussian component.
        object.__setattr__(
            b._positive, "walk", replace(b.plus, cells={(2, 3): diff.beam(2, (0, 1))})
        )
        pattern = r"\(2,3\) W"
    elif name == "account":
        monkeypatch.setattr(type(b), "totals", lambda self: (0, 0, 0))
        pattern = "account total"
    elif name == "inner root":
        monkeypatch.setattr(type(b._positive), "state_root", lambda self: bytes(32))
        pattern = "v0.1 root"
    else:
        monkeypatch.setattr(type(b), "state_root", lambda self: bytes(32))
        pattern = "v0.4 root"
    if name not in ("inner root", "outer root"):
        # A matching joint hash must not mask a decoded difference.
        monkeypatch.setattr(type(b), "state_root", lambda self: clean)
    with pytest.raises(diff.Difference, match=pattern):
        diff.compare(a, b)


def test_nontrivial_commitment_vector():
    """Post-run checkpoint with nonzero fluxes, negative origins and a default lift."""
    c = diff.seeded(129)
    a = c.independent()
    em = diff.encode_em(a)
    assert (a.w, a.h, a.n0) == (4, 5, 23)
    assert em.hex() == "21724806771837a9e5926a6b0f3fc07b7f0df1e4556fdc6b01e50130841b23a1"
    assert (
        diff.encode_walk(a, 1, em).hex()
        == "d91f4a9a77c8f532edf626c28bc784aed2ecaf7d330875780ec37f79758c0f4c"
    )
    assert (
        diff.encode_walk(a, -1, em).hex()
        == "b2381f5b544fb4c77044875f8a213e03b01025c8759a03f3016d3937790b8801"
    )
    assert (
        diff.compare(a, c.production()).hex()
        == "db01e73524459a43389f9520ca0d3c211662a5632c3cf632a8966e66e3702bad"
    )


def test_observed_coverage():
    """Descriptive first-run counts. Derive requests independently with Fraction."""
    from fractions import Fraction

    positive = negative = asks = limited = unequal = equal = hops = rectangles = 0
    for index in range(256):
        case = diff.seeded(index)
        a = case.independent()
        if a.w != a.h:
            rectangles += 1
        adj = ref.stencil(a.w, a.h)
        for phase in case.times:
            tag = a.bodies[0]
            if a.select:
                p = a.cells[tag.y * a.w + tag.x].walk(a.select)
                if ref.weight(p[0]) != ref.weight(p[2]):
                    unequal += 1
                elif p[0] != p[2]:
                    equal += 1
            if 64 <= index < 192:
                requests: list[list[int]] = []
                for z, (r, u, _, _) in zip(a.cells, adj, strict=True):
                    wants = []
                    for j, kick in ((r, z.px - z.ex), (u, z.py - z.ey)):
                        value = Fraction(min(z.pos, a.cells[j].pos) * kick, M)
                        if value.denominator == 2:
                            if value > 0:
                                positive += 1
                            else:
                                negative += 1
                        wants.append(round(value))
                    requests.append(wants)
                for i, (_, _, l, d) in enumerate(adj):
                    remaining = a.cells[i].neg
                    for qty in (*requests[i], -requests[l][0], -requests[d][1]):
                        if qty > 0:
                            asks += 1
                            if qty > remaining:
                                limited += 1
                            remaining -= min(remaining, qty)
            new = a.step(phase)
            hops += sum(
                old[:2] != nxt[:2] for old, nxt in zip(a.bodies[1:], new.bodies[1:], strict=True)
            )
            a = new
    assert (positive, negative, asks, limited) == (1059, 1138, 13203, 9727)
    assert (unequal, equal, hops, rectangles) == (187, 49, 512, 210)
