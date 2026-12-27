"""Worked vectors, rejection boundaries and differential sensitivity for CB."""

from dataclasses import replace
from fractions import Fraction
from hashlib import sha256
from itertools import product

import pytest

from experiments import walk_light_differential as cb
from impl import walk_light_ref as ref
from simtheory.contracts import walk_light as prod


def cold(w=4, h=4):
    return ref.Setup(w, h, 14, 3, ref.FULL, 1, ((0, 0),) * (w * h), ((1, 0),) * (w * h))


def test_reference_impulse():
    cfg = cold()
    old = ref.Light.start(replace(cfg, pulse=((1, 0),) + cfg.pulse[1:]))
    first = old.step()
    u = first.B >> 16
    assert first.L == ref.D and first.B == ref.D**2 << 15
    assert first.b == (-u,) + (0,) * 11 + (u, 0, 0, 0)
    assert first.e[0] == (2 * u, u)
    assert first.v[0] == (-355 * 4 * u, 0)
    assert first.j == cfg.pulse and first.work == first.external == 0
    assert first.step().j != cfg.pulse
    assert old.step(cfg.pulse).root() == first.root()
    with pytest.raises(AttributeError):
        old.t = 1


def test_reference_generator_work():
    state = ref.Light.start(cold(8, 8)).step(((3, -2),) * 64)
    u = state.B >> 14
    assert state.e == ((-3 * u, 2 * u),) * 64 and state.b == (0,) * 64
    assert state.energy == -state.external == 64 * 13 * u * u
    assert state.work == 0 and not any(x or y for x, y in state.v)


@pytest.mark.parametrize("sign", [-1, 1])
def test_reference_phase(sign):
    for h, expected in ((903, 0), (904, 0), (905, 1), (2712, 2), (4520, 2)):
        assert ref.nearest(3**17 * sign * h, 1808 * 3**17) == sign * expected
    assert ref.rotor(0) == (ref.D, 0)
    r = 3**17
    rest = ref.D // (r * r + 1)
    assert ref.rotor(sign) == ((r * r - 1) * rest, sign * 2 * r * rest)
    x, y = ref.rotor(sign * 265720)
    assert x * x + y * y == ref.D**2 and sign * y > 0
    with pytest.raises(ValueError, match="phase range"):
        ref.rotor(sign * 265721)
    for size in (2, 3):
        cfg = replace(cold(), p=8, pulse=((size * sign, 0),) * 16)
        state = ref.Light.start(cfg)
        before = state.root()
        if size == 2:
            assert state.step().t == 1
        else:
            with pytest.raises(ValueError, match="phase range"):
                state.step()
            assert ref.Light.start(replace(cfg, mode=ref.PHASE_OFF)).step().t == 1
        assert state.root() == before


@pytest.mark.parametrize(
    "changes",
    [
        dict(p=7),
        dict(p=65),
        dict(s=0),
        dict(s=4),
        dict(s=True),
        dict(W=6),
        dict(mode=3),
        dict(mode=False),
        dict(F=65536),
        dict(q=1),
        dict(frame=((1, 1),) * 16),
        dict(frame=((True, 0),) * 16),
        dict(pulse=((0, 0),) * 15),
        dict(pulse=((0, 0, 0),) * 16),
        dict(pulse=((0, -16385),) * 16),
        dict(pulse=((0, False),) * 16),
    ],
)
def test_reference_invalid_setup(changes):
    with pytest.raises(ValueError):
        ref.Light.start(replace(cold(), **changes))


def test_reference_stripe_validation():
    cfg = cold()
    for bad in (
        cold(4, 8),
        replace(cfg, pulse=cfg.pulse[:-1] + ((1, 0),)),
        replace(cfg, frame=cfg.frame[:-1] + ((0, -1),)),
    ):
        with pytest.raises(ValueError):
            ref.Light.start(bad, 1)
    with pytest.raises(ValueError):
        ref.Light.start(cfg, True)
    with pytest.raises(ValueError):
        ref.Light.start(cfg, 1).step(cfg.pulse)


def test_reference_source_atomicity():
    state = ref.Light.start(cold())
    before = state.root()
    for source in (
        [(0, 0)] * 16,
        ((0, 0),) * 17,
        ((0,),) * 16,
        ((0, True),) * 16,
        ((-16385, 0),) * 16,
        ((0, 1),) + ((0, 0),) * 15,
    ):
        with pytest.raises(ValueError):
            state.step(source)
        assert state.root() == before
    assert state.step(((16384, -16384),) * 16).t == 1


@pytest.mark.parametrize("mode", [ref.FULL, ref.FEEDBACK_OFF, ref.PHASE_OFF])
def test_reference_signed_lift(mode):
    w = 8
    indices = tuple((x + y) % w for y in range(w) for x in range(w))
    frames = ((5, 12), (-12, 5), (13, 0), (0, -13))
    cfg = replace(
        cold(w, w),
        F=13,
        mode=mode,
        frame=tuple(frames[r % 4] for r in indices),
        pulse=tuple((3 - r, (r * r % 5) - 2) for r in indices),
    )
    box, ring = ref.Light.start(cfg), ref.Light.start(cfg, 1)
    for t in range(5):
        if t:
            # A winding current and a transverse sheet, divergence free in both layouts.
            drive = tuple((r - t, 2 * t - r) for r in range(w))
            box = box.step(tuple(drive[r] for r in indices))
            ring = ring.step(drive)
        for key in ("t", "B", "L", "work", "external", "energy"):
            assert getattr(box, key) == getattr(ring, key)
        for key in ("e", "v", "b", "rho", "j"):
            assert getattr(box, key) == tuple(getattr(ring, key)[r] for r in indices)
        for i, r in enumerate(indices):
            sign = (-1) ** (i // w)
            assert box.psi[i] == tuple((sign * x, sign * y) for x, y in ring.psi[r])


def test_reference_local_cone():
    cfg = cold(12, 8)
    a = ref.Light.start(cfg)
    b = ref.Light.start(replace(cfg, pulse=cfg.pulse[:-1] + ((2, -1),)))
    for t in range(1, 4):
        a, b = a.step(), b.step()
        if t == 1:
            assert a.psi[11] != b.psi[11] and a.psi[84] != b.psi[84]
        for i in range(96):
            y, x = divmod(i, 12)
            if max(min(11 - x, x + 1), min(7 - y, y + 1)) > t:
                for key in ("e", "v", "b", "psi", "rho", "j"):
                    assert getattr(a, key)[i] == getattr(b, key)[i]


def test_freeze_and_integrity(tmp_path):
    pins = cb.verify()
    assert len(pins) == 8
    local = tmp_path / cb.REG
    local.parent.mkdir()
    local.write_bytes(b"changed\n")
    with pytest.raises(ValueError, match="CB registration mismatch"):
        cb.verify_files(tmp_path)
    local.write_bytes((cb.BASE / cb.REG).read_bytes())
    first = tmp_path / pins[1][1]
    first.parent.mkdir(parents=True)
    first.write_bytes(b"changed\n")
    with pytest.raises(ValueError, match="pin mismatch"):
        cb.verify_files(tmp_path)


def test_seeded_matrix():
    cases = [cb.seeded(i) for i in range(256)]
    assert len({c.key for c in cases}) == len({c.cfg for c in cases}) == 256
    assert sum(c.stripe for c in cases) == 128
    assert {(c.cfg.s, c.cfg.mode, c.stripe) for c in cases} == set(product(range(1, 4), range(3), range(2)))
    assert {c.cfg.p for c in cases} == {20, 24, 32, 44, 64}
    assert {c.cfg.F for c in cases} == {1, 5, 13, 65, 65535}
    assert len({src for c in cases for src in c.sources}) == 1536
    roots = sha256()
    for c in cases:
        a = ref.Light.start(c.cfg, c.stripe)
        roots.update(a.root())
        assert len(c.sources) == 6
        for src in c.sources:
            assert len(src) == len(a.e) and any(x or y for x, y in src)
            assert max(abs(v) for pair in src for v in pair) <= 3 << (c.cfg.p - 17)
            assert not any(a.grid.divergence(src))
    assert roots.hexdigest() == "62dfab9ee40c651f4972b3801a20ea608c1d10d64826c34058e286195a007942"


@pytest.mark.parametrize(
    "index, expected",
    [
        (0, "d92f7d37c761802853e16d7cee8f8adb6291d548f7998ae1935c35605b5496a6"),
        (1, "360f403a828dcfad71b3f5c518dcad28f836b096c73d5060500002ae2b58fa6e"),
        (255, "8db8ca38adcb048bbef92b2728372d2e2ce2424419cf2e2d1e269ecde2ab08fa"),
    ],
)
def test_seeded_endpoints(index, expected):
    case = cb.seeded(index)
    (row,) = cb.replay([case])
    assert not row.error and len(row.left) == 7
    assert row.left == row.right and row.left[-1].hex() == expected


def test_rounding_enclosure(monkeypatch):
    assert cb.certified(1 << 32, (1, Fraction(1, 3))) == 1 << 31
    assert cb.certified(1 << 32, (1, Fraction(-1, 2))) == 0
    assert cb.sheet(20, False)[0] == (70 << 24, -(70 << 24))
    assert cb.sheet(40, False) == ((0, 0),) * 24
    assert cb.sheet(18, True)[4] == (70 << 24, -(70 << 24))
    monkeypatch.setattr(cb, "cosine", lambda _: (cb.SCALE // 2, 1))
    with pytest.raises(ArithmeticError):
        cb.certified(1, (1, Fraction(1, 3)))


def test_every_registered_preparation():
    cases = [cb.standing(*key, mode) for key in cb.WAVES for mode in range(3)]
    cases += [cb.driven(*key) for key in cb.DRIVES]
    assert len(cases) == 22 and sum(len(c.sources) for c in cases) == 1952
    for case in cases:
        a, b = cb.start_pair(case)
        cb.compare(a, b, 0)
        if case.upper is not None:
            for t, src in enumerate(case.sources, 1):
                assert src == cb.xb.sheets(t, case.upper)
        a, b = cb.advance(case, 1, a, b)
        cb.compare(a, b, 1)


def test_framing():
    groups = []
    raw = bytearray()
    for j in range(10):
        group = []
        for i in range(3 if j < 6 else 1):
            row = cb.Row(str(i), 1, 2)
            row.left = [bytes([j, t, i]).ljust(32, b"\0") for t in range(3)]
            group.append(row)
        groups.append(group)
        raw += sha256(b"".join(r.left[t] for t in range(3) for r in group)).digest()
    assert cb.nested(groups, "left") == sha256(raw).hexdigest()
    groups[1][0].left.pop()
    with pytest.raises(ValueError):
        cb.nested(groups, "left")
    with pytest.raises(cb.Difference, match="group sizes"):
        cb.report(groups)


def test_wire_format_and_bounds():
    assert ref.encode(0) == bytes(5)
    assert ref.encode(-256) == bytes([1, 2, 0, 0, 0, 0, 1])
    assert ref.encode(256) == bytes([0, 2, 0, 0, 0, 0, 1])
    assert ref.D.bit_length() == 438
    a = ref.Light.start(cold(), 1)
    assert len(tuple(a.integers())) == 12 + 17 * 4
    b = prod.Light.start(cb.to_production(cold()), 1)
    for _ in range(136):
        a, b = a.step(), b.step()
    left, right = cb.compare(a, b, 136)
    for state in (a, b):
        with pytest.raises(ValueError):
            state.step()
    assert a.root() == left == right == b.state_root()


def bump(values):
    if isinstance(values, tuple):
        return (bump(values[0]), *values[1:])
    return values + 1


@pytest.mark.parametrize("name", ["L", "work", "external", "v", "e", "b", "psi", "B", "rho", "j", "energy"])
def test_first_field_including_unhashed_caches(name):
    case = cb.seeded(0)
    a, b = cb.advance(case, 1, *cb.start_pair(case))
    clone = replace(a, **{name: bump(getattr(a, name))})
    if name in ("B", "rho", "j", "energy"):
        assert a.root() == clone.root()
    with pytest.raises(cb.Difference) as exc:
        cb.compare(clone, b, 1)
    assert str(exc.value).split()[0] == name + "[0]" * {"v": 2, "e": 2, "b": 1, "psi": 3, "rho": 1, "j": 2}.get(name, 0)


@pytest.mark.parametrize("fault", ["root", "exception", "channel"])
def test_diagnostic_keeps_following_history(monkeypatch, fault):
    original = prod.Light.state_root
    law = ref.Light.step

    def bad_root(state):
        if state.cfg.mode == 0 and state.t == 2:
            if fault == "exception":
                raise ValueError("injected")
            if fault == "root":
                return bytes(32)
        return original(state)

    def altered(state, source):
        out = law(state, source)
        if fault == "channel" and out.grid.mode == 0 and out.t == 2:
            return replace(out, psi=bump(out.psi))
        return out

    monkeypatch.setattr(prod.Light, "state_root", bad_root)
    monkeypatch.setattr(ref.Light, "step", altered)
    bad, good = cb.replay([cb.seeded(0), cb.seeded(1)])
    assert bad.error.startswith("seed=0xcb260000 tick=2 ")
    assert {"root": "root expected=", "exception": "production.root ValueError", "channel": "psi[0][0][0]"}[
        fault
    ] in bad.error
    assert not good.error and len(good.right) == 7


def test_wrong_sheet_detected_before_advance(monkeypatch):
    c = cb.driven(2, True)
    monkeypatch.setattr(cb.xb, "sheets", lambda t, upper: ((0, 0),) * 24)
    (bad,) = cb.replay([c])
    assert "tick=1" in bad.error and "source[" in bad.error


def test_import_scope():
    # A slice may satisfy algebraic constraints but have impossible provenance.
    cfg = replace(cold(), mode=ref.FEEDBACK_OFF)
    a = ref.Light.start(cfg).step()
    b = prod.Light.start(cb.to_production(cfg)).step()
    cb.compare(a, b, 1)
    for changes in (dict(work=1, external=-1), dict(v=((a.B, 0),) * 16)):
        alt = replace(a, **changes)
        alt.check()
        altered = replace(b, **changes)
        cb.compare(alt, altered, 1)
        assert alt.root() != a.root()
    outside = ((904 * a.B, 0),) * 16
    probe = replace(a, v=outside)
    probe.check()
    with pytest.raises(ValueError, match="phase range"):
        probe.step()
    with pytest.raises(ValueError, match="phase overflow"):
        replace(b, v=outside)


def test_parent_denies_missing_and_corrupted_results(capsys):
    groups = []
    for index in range(266):
        group = []
        for slot in range(3 if index < 6 else 1):
            n = 80 if index < 6 else 128 if index < 10 else 6
            entry = cb.Row(f"{index}/{slot}", 1, n)
            entry.left = [bytes(32)] * (n + 1)
            entry.right = entry.left.copy()
            group.append(entry)
        groups.append(group)
    groups[0][1].right.pop()
    groups[6][0].left[3] = b"!" * 32
    groups[10][0].error = "injected failure"
    assert cb.report(groups) == 1
    out = capsys.readouterr().out
    assert "0/1 tick=80 incomplete" in out and "6/0 tick=3 root stream" in out
    assert "injected failure" in out and "PASS" not in out


def test_active_walk_can_have_nonzero_divergence():
    case = cb.seeded(0)
    a, b = cb.start_pair(case)
    for t in (1, 2):
        old = a
        a, b = cb.advance(case, t, a, b)
        cb.compare(a, b, t)
        assert not any(a.grid.divergence(case.sources[t - 1]))
    div_j = a.grid.divergence(a.j)
    assert any(div_j)
    f = 2 * (ref.D * a.grid.F**2) ** 2
    assert div_j == tuple(f * r - q for r, q in zip(old.rho, a.rho, strict=True))


def test_nontrivial_frames_and_clock_type():
    c = cb.seeded(0)
    a, b = cb.start_pair(c)
    with pytest.raises(cb.Difference, match="reference.t"):
        cb.compare(a, b, False)
    with pytest.raises(cb.Difference, match="frame"):
        cb.compare(replace(a, grid=replace(a.grid, frame=bump(a.grid.frame))), b, 0)
    with pytest.raises(cb.Difference, match="neighbors"):
        cb.compare(replace(a, grid=replace(a.grid, nbr=bump(a.grid.nbr))), b, 0)
