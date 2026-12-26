"""BB worked examples, cross-checks, import witnesses and fault sensitivity."""

from dataclasses import replace
from hashlib import sha256

import pytest

from experiments import walk_plasma4 as xb
from experiments import walk_waves_differential as bb
from impl import walk_waves_ref as ref
from simtheory.contracts import rational_phase_walk as old
from simtheory.contracts import walk_waves as prod


@pytest.fixture(scope="module")
def plan():
    return list(bb.jobs())


def test_schedule(plan):
    assert len(plan) == 297 and sum(a.steps for a in plan) == 3528
    assert [(a.index // 3, a.setup.mode) for a in plan[:12]] == list(xb.JOBS)
    assert all(a.steps == 136 for a in plan[:12])
    assert [(a.setup.q, a.setup.p, a.setup.s, a.setup.mode) for a in plan[12:39]] == [
        (q, p, s, mode) for q, p in old.SETTINGS for s in (1, 2, 3) for mode in range(3)
    ]
    assert [a.steps for a in plan[12:39]] == [8] * 6 + [136] + [8] * 20
    assert [(a.setup.F, a.steps) for a in plan[39:41]] == [(1, 8), (5, 8)]
    assert sum(a.setup.mesh.size * a.steps for a in plan) == 93312
    assert sum(a.setup.mesh.size * (a.steps + 1) for a in plan) == 100048
    seeds = plan[41:]
    assert len(seeds) == 256 and all(a.steps == 6 and len(set(a.setup.pulse)) > 1 for a in seeds)
    assert {a.setup.mesh for a in seeds} == {ref.Mesh(*s) for s in bb.SHAPES}
    assert {a.setup.F for a in seeds} == {1, 5, 13, 65, 65535}
    assert {a.setup.p for a in seeds} == {14, 16, 20, 44, 64}
    roots = [a.setup.start().root() for a in seeds]
    assert len(set(roots)) == 256
    assert sha256(b"".join(roots)).hexdigest() == "3dce2cded4a967faaf7f55a63f48bbc1a9183a3cf095c4d7fa8c646bd47d4212"


@pytest.mark.parametrize("index", range(12))
def test_wave_preparation_and_first_three_hops(plan, index):
    job = plan[index]
    m, mode = divmod(index, 3)
    assert bb.wave_weights(m) == xb.pattern(m)
    p = xb.launch(m, mode)
    r = job.setup.start()
    bb.compare_slice(r, p, 0)
    for t in range(1, 4):
        M = bb.compare_links(r, p)
        rn, j = ref.advance(r)
        pn = p.step()
        bb.compare_step(r, rn, j, p, pn, M)
        bb.compare_slice(rn, pn, t)
        r, p = rn, pn


@pytest.mark.parametrize("index", [12, 13, 14, 25, 38, 39, 40, 41, 42, 43, 44, 45, 46, 47, 48, 296])
def test_replay(plan, index):
    job = plan[index]
    row = bb.replay(job)
    bb.validate_row(job, row)
    assert len(row.reference) == 32 * (job.steps + 1)
    assert row.reference == row.production


def test_hand_vectors():
    assert ref.D.bit_length() == 438 and (ref.D**136).bit_length() == 59494
    assert ref.round_even(-355 * 3**17, 1808 * 16384) == -1548
    assert ref.link(-355, 16384, (1, 0), (1, 0), 1) == (ref.ternary(-1548), ref.D)
    assert ref.link(0, 1, (3, 4), (4, -3), 5) == ((0, -25 * ref.D), 25 * ref.D)
    assert ref.ternary(0) == (ref.D, 0)
    for j in range(6, 18):
        r = 3**j
        scale = ref.D // (r * r + 1)
        for sign in (-1, 1):
            assert ref.ternary(sign * 3 ** (17 - j)) == ((r * r - 1) * scale, sign * 2 * r * scale)
    for n, result in zip(range(-7, 8, 2), (-4, -2, -2, 0, 0, 2, 2, 4), strict=True):
        assert ref.round_even(n, 2) == result
    for sign in (-1, 1):
        assert ref.weight(ref.ternary(sign * 265720)) == ref.D**2
        with pytest.raises(ValueError, match="overflow"):
            ref.ternary(sign * 265721)


def test_atomic_overflow_and_time_cap(plan):
    cfg = plan[39].setup
    state = replace(cfg, pulse=((1 << 14, 0),) * 16).start()
    grid = bb.production(state.setup)
    roots = state.root(), grid.state_root()
    with pytest.raises(ValueError, match="overflow"):
        ref.advance(state)
    with pytest.raises(ValueError, match="overflow"):
        grid.step()
    assert (state.root(), grid.state_root()) == roots
    # Real terminal state on the inexpensive phase-off compatibility branch.
    r = plan[14].setup.start(profiles=bb.PROFILES)
    for _ in range(136):
        r, _ = ref.advance(r, profiles=bb.PROFILES)
    before = r.root()
    with pytest.raises(ValueError, match="time limit"):
        ref.advance(r, profiles=bb.PROFILES)
    assert before == r.root()


def test_curl_loop_and_gauge(plan):
    r, g = (job.setup.start() for job in plan[39:41])
    assert r.root().hex() == "9bf5e9c7b2158c9adc78574a51c71258292859488bc0a863c35b6d6491b50855"

    def link(i, d):
        return ref.link(-355 * r.e[i][d], r.B, (1, 0), (1, 0), 1)[0]

    loop = ref.mul(ref.mul(link(0, 0), link(1, 1)), ref.bar(ref.mul(link(4, 0), link(0, 1))))
    assert loop != (ref.D**4, 0)
    for t in range(9):
        if t:
            r, _ = ref.advance(r)
            g, _ = ref.advance(g)
        if t == 1:
            unit = r.B // 65536
            assert r.e[0] == (2 * unit, unit)
            assert r.b == (-unit,) + (0,) * 11 + (unit, 0, 0, 0)
            assert r.crossings() == ((0, 0),) * 16
        assert r.root() != g.root()
        for i, frame in enumerate(g.setup.frames):
            assert g.b[i] * r.B == r.b[i] * g.B
            for a, b in zip(r.psi[i], g.psi[i], strict=True):
                x, y = ref.mul(a, frame)
                assert (x * g.L, y * g.L) == (b[0] * 5 * r.L, b[1] * 5 * r.L)
        for u, v in ((r.v, g.v), (r.e, g.e), (r.crossings(), g.crossings())):
            assert all(x * g.B == y * r.B for z, w in zip(u, v, strict=True) for x, y in zip(z, w, strict=True))
    assert r.root().hex() == "f932a0c828a54b509379b59b5d472e7327103cf0ed70e2cbde085bf47dbcf219"


def test_quotient_and_seams():
    a = bb.random_setup(5)
    assert a.mesh.hops[0] == (1, 7, 7, 1)
    assert ref.Mesh(8, 4).hops[-1] == (24, 7, 30, 23)
    mapping = [a.mesh.index(x, y) for y in range(8) for x in range(8)]
    b = replace(
        a, mesh=ref.Mesh(8, 8), pulse=tuple(a.pulse[i] for i in mapping), frames=tuple(a.frames[i] for i in mapping)
    )
    r, full = a.start(), b.start()
    for _ in range(3):
        r, j = ref.advance(r)
        full, jf = ref.advance(full)
        assert (r.B, r.L, r.energy2) == (full.B, full.L, full.energy2)
        assert r.root() != full.root()
        for left, right in ((r.e, full.e), (r.b, full.b), (r.v, full.v), (r.psi, full.psi), (j, jf)):
            assert right == tuple(left[i] for i in mapping)


def test_locality():
    a = bb.random_setup(3)
    b = replace(a, pulse=((17, -19),) + a.pulse[1:])
    x, jx = ref.advance(a.start())
    y, jy = ref.advance(b.start())
    assert x.psi != y.psi
    for i in range(64):
        if i % 8 in range(2, 7) or i // 8 in range(2, 7):
            assert (x.e[i], x.b[i], x.v[i], x.psi[i], jx[i]) == (y.e[i], y.b[i], y.v[i], y.psi[i], jy[i])


@pytest.mark.parametrize(
    "key,value",
    [
        ("mode", False),
        ("F", True),
        ("pulse", ((True, 0),) * 16),
        ("s", 4),
        ("frames", [(1, 0)] * 16),
        ("frames", ((1, 1),) * 16),
        ("p", 7),
        ("q", -1),
        ("pulse", ((16385, 0),) * 16),
    ],
)
def test_validation(plan, key, value):
    with pytest.raises(ValueError):
        replace(plan[39].setup, **{key: value})


def test_legacy_profiles(plan):
    a = plan[12].setup
    with pytest.raises(ValueError, match="legacy inputs"):
        a.start()
    with pytest.raises(ValueError, match="legacy inputs"):
        replace(a, p=16).start(profiles=bb.PROFILES)
    with pytest.raises(ValueError, match="compatibility"):
        replace(a, pulse=((0, 0),) * 16)


@pytest.mark.parametrize("path", list(bb.PINS))
def test_pin_drift(tmp_path, path):
    bb.preflight()
    for name in bb.PINS:
        target = tmp_path / name
        target.parent.mkdir(exist_ok=True, parents=True)
        target.write_bytes((bb.ROOT / name).read_bytes() + (b" " if path == name else b""))
    with pytest.raises(ValueError, match="source drift") as failure:
        bb.verify_sources(tmp_path)
    assert path in str(failure.value)


def test_module_path(monkeypatch):
    monkeypatch.setattr(prod, "__file__", None)
    with pytest.raises(ValueError, match="wrong module"):
        bb.preflight()


@pytest.mark.parametrize("name", ["t", "L", "B", "e", "v", "b", "rho", "psi", "weights", "probe"])
def test_one_integer_fault(plan, name):
    r = plan[39].setup.start()
    p = bb.production(r.setup)
    if name in ("t", "L", "B"):
        object.__setattr__(p, name, getattr(p, name) + 1)
    elif name in ("weights", "psi"):
        item = p.psi[-1]
        data = getattr(item, name)
        value = data[-1] + 1 if name == "weights" else (data[-1][0], data[-1][1] + 1)
        object.__setattr__(item, name, data[:-1] + (value,))
    else:
        key = "j" if name == "probe" else name
        data = getattr(p, key)
        value = data[-1] + 1 if name in ("b", "rho") else (data[-1][0], data[-1][1] + 1)
        object.__setattr__(p, key, data[:-1] + (value,))
    with pytest.raises(ValueError, match=name):
        bb.compare_slice(r, p, 0)


def test_gauss_and_continuity_independently(plan, monkeypatch):
    r = plan[39].setup.start()
    p = bb.production(r.setup)
    rn, j = ref.advance(r)
    pn = p.step()
    original = prod.Mesh.div

    def faulty(self, field, i):
        return original(self, field, i) + int(i == 2 and (field is pn.e or field is pn.j))

    monkeypatch.setattr(prod.Mesh, "div", faulty)
    with pytest.raises(ValueError, match="Gauss"):
        bb.compare_slice(rn, pn, 1)
    with pytest.raises(ValueError, match="continuity"):
        bb.compare_step(r, rn, j, p, pn, ref.D)


def test_root_only_fault(plan, monkeypatch):
    normal = prod.Box.state_root

    def faulty(self):
        return bytes(32) if self.t == 3 else normal(self)

    monkeypatch.setattr(prod.Box, "state_root", faulty)
    assert bb.collect(plan[39]) == "curl[0] t=3: root mismatch"


def test_bad_streams(plan):
    job = plan[12]
    row = bb.replay(job)
    for broken in (
        replace(row, index=2),
        replace(row, steps=7),
        replace(row, production=bytes(288)),
        replace(row, projected=b""),
        replace(row, reference=row.reference[:-1]),
    ):
        with pytest.raises(ValueError):
            bb.validate_row(job, broken)
    with pytest.raises(ValueError, match="history count"):
        bb.report([row] * 296)
    with pytest.raises(ValueError, match="type"):
        bb.equal("coordinate", (0, (1,)), (0, (True,)))


@pytest.mark.parametrize("mode", [old.FEEDBACK_OFF, old.PHASE_OFF])
def test_ab_import_witnesses(mode):
    """Document local acceptance at this pin. Neither import is a replay."""
    q = 1 << 30
    origin_mode = old.FEEDBACK_OFF if mode == old.FEEDBACK_OFF else old.FULL
    setup = prod.Setup(prod.Mesh(4, 4), 17, 3, origin_mode, ((1, 0),) * 16, 1, ((1, -1),) * 16, q)
    uniform = old.RationalPhaseWalk.start(3, q, 17, origin_mode).step()
    grid = setup.start().step()
    bad = replace(uniform, mode=mode, V=0)
    imported = replace(grid, cfg=replace(setup, mode=mode), v=((0, 0),) * 16)
    correct = old.RationalPhaseWalk.start(3, q, 17, mode).step()
    replay = imported.cfg.start().step()
    assert bad.state_root() != correct.state_root()
    assert imported.state_root() != replay.state_root()
    assert bad.current == (0, 0) and imported.j == ((0, 0),) * 16
    if mode == old.FEEDBACK_OFF:
        vx = -355 * (correct.B >> 17)
        assert correct.V == vx != bad.V
        assert replay.v == ((vx, -vx),) * 16 != imported.v
    else:
        assert correct.L == replay.L == 4 * q * q
        assert bad.L == imported.L == 4 * q * q + 3217**2


@pytest.mark.parametrize("mode", [old.FEEDBACK_OFF, old.PHASE_OFF])
def test_controls_do_not_freeze_a_curl_pulse(mode):
    pulse = ((1, 0),) + ((0, 0),) * 15
    before = prod.Setup(prod.Mesh(4, 4), 14, 3, mode, ((1, 0),) * 16, 1, pulse).start()
    after = before.step()
    unit = after.B >> 16
    assert after.j == ((0, 0),) * 16
    assert (after.b[0], after.b[12]) == (-unit, unit)
    assert after.e[0] == (2 * unit, unit)
    assert before.e[0][0] * after.B != after.e[0][0] * before.B


def test_legacy_angle_and_scale_import_screens(plan):
    # These two v0.1 guards are absent from the permitted v0.2 text.
    job = plan[14]
    q = job.setup.q
    h = 904 * (q // 256 + 1)
    assert ref.link(h, q, ref.ONE, ref.ONE, 1, q)[1] == 4 * q * q + (q // 256 + 1) ** 2
    with pytest.raises(ValueError, match="outside pilot"):
        prod.phase(q, h, q)

    r, _ = ref.advance(job.setup.start(profiles=bb.PROFILES), profiles=bb.PROFILES)
    p = bb.production(job.setup).step()
    # A noncanonical 3/2 rescaling preserves physical fields and norm,
    # and even passes the bit-length test, but exceeds the legacy envelope.
    psi = tuple(tuple((x * 3 // 2, y * 3 // 2) for x, y in site) for site in r.psi)
    e = tuple((x * 9 // 4, y * 9 // 4) for x, y in r.e)
    changed = replace(r, L=3 * r.L // 2, psi=psi, e=e)
    changed.audit(profiles=bb.PROFILES)
    with pytest.raises(ValueError, match="legacy scale"):
        replace(p, L=changed.L, psi=tuple(old.Orbit((x, y, z, w)) for x, y, z, w in psi), e=e)


def test_nonuniform_import_screens(plan):
    # These are imported fields, deliberately not successors of genesis.
    job = plan[39]
    r, _ = ref.advance(job.setup.start())
    p = bb.production(job.setup).step()
    v = ((904 * r.B, 0),) * 16
    forged = replace(r, v=tuple((x + a, y + b) for (x, y), (a, b) in zip(r.v, v, strict=True)))
    forged.audit()
    with pytest.raises(ValueError, match="overflow"):
        ref.advance(forged)
    with pytest.raises(ValueError, match="overflow"):
        replace(p, v=forged.v)

    b = (p.b[0] + 1,) + p.b[1:]
    assert replace(p, b=b).state_root() != p.state_root()
    with pytest.raises(ValueError, match="magnetic flux"):
        replace(r, b=b).audit()
    b = (p.b[0] + 1, p.b[1] - 1) + p.b[2:]
    assert replace(p, b=b).state_root() != p.state_root()
    with pytest.raises(ValueError, match="curl of angle"):
        replace(r, b=b).audit()


def test_detect_bad_transport(plan, monkeypatch):
    normal = prod.Box.kick

    def faulty(self):
        h, edges, M = normal(self)
        x, y = edges[-1]
        return h, edges[:-1] + ((x, (y[0], y[1] + 1)),), M

    monkeypatch.setattr(prod.Box, "kick", faulty)
    assert "curl[0] t=1: transport[15][1][1]" in bb.collect(plan[39])


def test_reference_detects_work_and_compensator(plan):
    before = plan[42].setup.start()
    after, j = ref.advance(before)
    assert before.setup.mode == 1
    after.__dict__["compensation"] = (after.compensation[0] + 1,) + after.compensation[1:]
    with pytest.raises(ValueError, match="compensator"):
        ref.audit_step(before, after, j)
    before = plan[39].setup.start()
    after, j = ref.advance(before)
    after.__dict__["energy2"] = after.energy2 + 1
    with pytest.raises(ValueError, match="staggered work"):
        ref.audit_step(before, after, j)


def test_reference_sources_and_exact_arithmetic():
    import ast

    code = ast.parse((bb.ROOT / bb.REF).read_bytes())
    for node in ast.walk(code):
        if isinstance(node, ast.ImportFrom):
            assert node.module in {"dataclasses", "functools", "hashlib", "math"}
        assert not isinstance(node, ast.Import | ast.Div)
        if isinstance(node, ast.Constant):
            assert not isinstance(node.value, float | complex)


def test_import_genesis_checks(plan):
    # The reference creates genesis by prescription. Its local audit alone
    # is intentionally not a certificate for caller-constructed slices.
    r = plan[39].setup.start()
    p = bb.production(r.setup)
    psi = tuple(tuple((-x, -y) for x, y in site) for site in r.psi)
    forged = replace(r, psi=psi)
    forged.audit()
    assert forged.root() != r.root()
    with pytest.raises(ValueError, match="genesis"):
        replace(p, psi=tuple(old.Orbit((a, b, c, d)) for a, b, c, d in psi))
