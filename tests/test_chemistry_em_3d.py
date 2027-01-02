"""Native-free checks of the charged 3D law and its rejection paths."""

from dataclasses import replace
from fractions import Fraction as F
from itertools import product
from random import Random

import pytest

from simtheory.contracts import chemistry_em as ce
from simtheory.contracts import chemistry_em_3d as law
from simtheory.contracts import reactive_bend as md
from simtheory.contracts.lattice_em_3d import RULESET_EDGE_CURL_3D, EMState3D

A, D, R = ce.A, ce.D, ce.R
BAND = F(1, 10)
LABELS = (1, -1)


def vertical() -> tuple[md.State, EMState3D]:
    frame = md.State(4 * A, (0, 1), ((A // 2, A // 2, A // 2), (A // 2, A // 2, 3 * A // 2)), (md.ZERO,) * 2)
    em = EMState3D.vacuum(4, 4, 4)
    for i, j, k in product(range(2), repeat=3):
        em.ez[k][j][i] = em.pos[k][j][i] = em.neg[k + 1][j][i] = R // 8
    return frame, em


def test_vertical() -> None:
    frame, em = vertical()
    s = law.CHEMISTRY_EM_3D.State(frame, LABELS, em, BAND)
    assert law.CHEMISTRY_EM_3D.RULESET == 0x454D000A
    assert s.energy.field == s.energy.total == F(49, 16)
    assert s.electric == ((0, 0, 7 << 25), (0, 0, -(7 << 25)))
    nxt, work = s.step()
    assert nxt.frame.p == s.electric
    assert nxt.frame.x[0][2] == A // 2 + round(F(7 << 25, 1032))
    assert nxt.frame.x[1][2] == 3 * A // 2 + round(F(-(7 << 25), 16383))
    assert nxt.em.bx[0][1][0] == R // 32
    assert nxt.em.by[0][0][1] == -R // 32
    assert nxt.energy.field - s.energy.field == work.rounding - work.delivered
    assert nxt.energy.kinetic == work.electric > 0 and work.chemical == 0
    assert nxt.energy.total - s.reference == work.mismatch + work.rounding


def test_split_and_gather() -> None:
    assert law._split(1, A // 2) == ((0, 1), (1, 0))
    assert law._split(3, A // 2) == ((0, 1), (1, 2))
    assert law._split(-3, A // 2) == ((0, -1), (1, -2))
    p = (A // 4, A // 2, 3 * A // 4)
    f = md.State(4 * A, (0,), (p,), (md.ZERO,))
    em = EMState3D.vacuum(4, 4, 4)
    em.ex[1][1][0] = em.ey[1][0][0] = em.ez[0][0][1] = R
    assert law.electric(em, f, (1,)) == ((ce.IMPULSE * 3 // 8, ce.IMPULSE * 9 // 16, ce.IMPULSE // 8),)
    assert dict(law.cloud(p, 4))[0, 1, 1] == 9 * R // 32
    assert law.corrected(((1, 3, -3),), ((0, 0, 0),)) == ((0, 2, -2),)


def test_seams() -> None:
    rng = Random(5001)
    n = 5
    for _ in range(72):
        start = tuple((rng.choice((0, A)) + rng.randrange(-md.Q // 8, md.Q // 8)) % (n * A) for _ in range(3))
        end = tuple((p + rng.randrange(-md.Q // 3, md.Q // 3)) % (n * A) for p in start)
        f = md.State(n * A, (0,), ((start[0], start[1], start[2]),), (md.ZERO,))
        g = replace(f, x=((end[0], end[1], end[2]),))
        j = law.current(f, g, (1,))
        assert law.current(g, f, (1,)) == {k: -v for k, v in j.items()} == law.current(f, g, (-1,))
        assert not law.current(f, g, (0,))
        before, after = law.deposit(f, (1,))[0], law.deposit(g, (1,))[0]
        assert sum(sum(row) for plane in before for row in plane) == R
        for x, y, z in product(range(n), repeat=3):
            div = (
                j.get((0, x, y, z), 0)
                - j.get((0, (x - 1) % n, y, z), 0)
                + j.get((1, x, y, z), 0)
                - j.get((1, x, (y - 1) % n, z), 0)
                + j.get((2, x, y, z), 0)
                - j.get((2, x, y, (z - 1) % n), 0)
            )
            assert after[z][y][x] - before[z][y][x] == -div
        planar = ce.current(f, g, (1,))
        for a, x, y in product(range(2), range(n), range(n)):
            assert sum(j.get((a, x, y, z), 0) for z in range(n)) == planar[a][y][x]


@pytest.mark.parametrize("steps", [1, 32])
def test_receipts(steps: int) -> None:
    frame, em = vertical()
    # Charge-free transverse perturbation, asymmetric B including nonzero div B.
    for z, y, x in product(range(4), repeat=3):
        em.ex[z][y][x] += R // 32 + z + 3 * y
        em.ey[z][y][x] -= R // 64 + x * z
    em.by[1][0][0] = R // 37
    em.bz[0][1][0] = -R // 73
    s = law.State(frame, LABELS, em, BAND, steps=steps)
    for _ in range(4):
        nxt, w = s.step()
        assert nxt.support != md.ZERO and nxt.momentum == s.momentum
        assert nxt.energy.field - s.energy.field == w.rounding - w.delivered
        assert nxt.energy.kinetic - s.energy.kinetic == w.electric + w.chemical
        assert nxt.frame.x[0] != frame.x[0]
        if not s.frame.tick:
            assert nxt.frame.x[0][2] > frame.x[0][2] and nxt.frame.x[1][2] < frame.x[1][2]
        assert nxt.em.token_totals() == (R, R)
        assert not any(any(row) for plane in nxt.em.gauss_residuals() for row in plane)
        assert nxt == law.State(
            nxt.frame, LABELS, nxt.em, BAND, reference=s.reference, support=nxt.support, steps=steps
        )
        s = nxt
    # Pinned on base 33ca732, including the intentional legacy div B defect.
    assert s.root() == {
        1: "96e9094a2c6fe0d74132c1934df057918989dc907ba8177fab92f1994040c953",
        32: "8dbcad4d999340eadf6356660dfa131f3935652013abe1e0c598dea4927dfbe0",
    }[steps]


def test_paired_chemistry() -> None:
    pos = ((A // 2,) * 3, (A // 2 + md.Q, A // 2, A // 2))
    f = md.State(4 * A, (0, 0), pos, (md.ZERO,) * 2)
    s = law.State(f, (0, 0), EMState3D.vacuum(4, 4, 4), BAND, steps=32)
    nxt, w = s.step()
    assert s.chemical.bonds and w.chemical == nxt.energy.kinetic > 0
    assert w.electric == w.delivered == w.rounding == 0
    assert nxt.energy.potential < s.energy.potential
    assert nxt.frame.momentum() == md.ZERO


def test_snapshot() -> None:
    f, em = vertical()
    s = law.State(f, LABELS, em, BAND)
    original = s.root()
    assert len(original) == 64 and original != law.State(f, LABELS, em, BAND, steps=32).root()
    assert original != law.State(f, LABELS, em, BAND / 2).root()
    em.ez[0][0][0] += 1
    s.em.ez[0][0][0] -= 1
    assert original == s.root() and s.em.ez[0][0][0] == R // 8
    with pytest.raises(ValueError, match="Gauss"):
        law.State(f, LABELS, em, BAND)


def test_guards() -> None:
    f, em = vertical()
    for labels in ((True, -1), (2, -2), (0, -1), (1,)):
        with pytest.raises(ValueError, match="label"):
            law.State(f, labels, em, BAND)
    for steps in (True, 16, 64):
        with pytest.raises(ValueError, match="schedule"):
            law.State(f, LABELS, em, BAND, steps=steps)
    with pytest.raises(TypeError):
        law.State(f, LABELS, None, BAND)  # type: ignore[arg-type]
    with pytest.raises(ValueError, match="geometry"):
        law.State(replace(f, tick=1), LABELS, em, BAND)
    with pytest.raises(ValueError, match="genesis"):
        law.State(f, LABELS, em, BAND, reference=F(0))
    with pytest.raises(TypeError, match="support"):
        law.State(f, LABELS, em, BAND, support=(0, 0, True))
    with pytest.raises(ValueError, match="band"):
        law.State(f, LABELS, em, F(11, 100))
    with pytest.raises(ValueError, match="binding"):
        law.State(f, (-1, 1), em, BAND)
    with pytest.raises(ValueError, match="endpoint"):
        law.current(f, replace(f, x=tuple(reversed(f.x))), LABELS)
    with pytest.raises(ValueError, match="microdrift"):
        law.subcycle(f, ((0, 0, 1 << 60), md.ZERO))
    frozen = law.State(f, LABELS, em, F())
    with pytest.raises(ValueError, match="energy band"):
        frozen.step()
    assert frozen.em == em


def test_fail_closed(monkeypatch: pytest.MonkeyPatch) -> None:
    f, em = vertical()
    s = law.State(f, LABELS, em, BAND)
    with monkeypatch.context() as m:
        m.setattr(law, "current", lambda *args: {})
        with pytest.raises(ValueError, match="continuity"):
            s.step()
    for support, w in (((1, 0, 0), F(0)), (md.ZERO, F(1))):
        with monkeypatch.context() as m:

            def broken(*args: object, v: law.Vec = support, work: F = w) -> tuple[law.Vec, F, F]:
                return v, work, F()

            m.setattr(law, "_receipt", broken)
            with pytest.raises(ValueError, match="momentum" if support != md.ZERO else "work"):
                s.step()


def test_predictor() -> None:
    frame, em = vertical()
    for z, p in enumerate(em.ex):
        for j, row in enumerate(p):
            for i in range(len(row)):
                row[i] = (j + 1 + z) * R // 10
    s = law.State(frame, LABELS, em, BAND, steps=32)
    trial, _, _ = law.subcycle(frame, s.electric)
    pred, _ = law.advance(em, frame, trial, LABELS)
    k = law.corrected(s.electric, law.electric(pred, frame, LABELS))
    other = law.corrected(s.electric, law.electric(pred, trial, LABELS))
    assert k != s.electric and k != other
    end, we, wm = law.subcycle(frame, k)
    nxt, w = s.step()
    assert nxt.frame == end and (we, wm) == (w.electric, w.chemical)


def test_column(monkeypatch: pytest.MonkeyPatch) -> None:
    f, _ = vertical()
    p, q = f.x
    g = replace(f, x=((p[0] + 512, p[1], p[2]), q))
    monkeypatch.setattr(ce, "_legs", lambda *args: ())
    with pytest.raises(ValueError, match="column"):
        law.current(f, g, LABELS)



def test_edge_ties() -> None:
    frame = md.State(4 * A, (0,), ((A, A, A),), (md.ZERO,))
    em = EMState3D.vacuum(4, 4, 4)
    for z, row in enumerate(((0, 2), (3, 4))):
        for y, strength in enumerate(row):
            em.ex[z][y] = [strength] * 4
    old = law.State(frame, (0,), em, BAND)
    em.ruleset = RULESET_EDGE_CURL_3D
    assert law.CHEMISTRY_EM_3D.EDGE_CURL == 0x454D000B
    live = law.State(frame, (0,), em, BAND, ruleset=law.EDGE_CURL)
    assert live.root() != old.root()
    legacy, _ = old.step()
    nxt, work = live.step()
    assert legacy.em.by[0][1][0] == 0 and legacy.em.magnetic_divergence()[0][0][0] == 1
    assert nxt.em == em.step() and nxt.em.by[0][1][0] == -1
    assert not any(any(row) for plane in nxt.em.magnetic_divergence() for row in plane)
    assert nxt.energy.total - live.reference == work.rounding
    assert nxt.ruleset == live.ruleset and nxt.em.ruleset == 0x454D0009
    assert live.em == em and live.step() == (nxt, work)


@pytest.mark.parametrize("steps", [1, 32])
@pytest.mark.parametrize("rule", [law.EDGE_CURL, law.CIC])
def test_edge_xyz(steps: int, rule: int) -> None:
    f, em = vertical()
    em.ruleset = RULESET_EDGE_CURL_3D
    for z, y, x in product(range(4), repeat=3):
        em.ex[z][y][x] += R // 32 + z + 3*y
        em.ey[z][y][x] -= R // 64 + x*z
        em.bx[z][y][x] = 11*y - 8*z
    s = law.State(f, LABELS, em, BAND, steps=steps, ruleset=rule)
    for _ in range(6):
        nxt, w = s.step()
        assert all(a != b for a, b in zip(nxt.frame.x[0], s.frame.x[0], strict=True))
        assert {k[0] for k in law.current(s.frame, nxt.frame, LABELS)} == {0, 1, 2}
        assert nxt.momentum == s.momentum and nxt.support != md.ZERO
        assert nxt.energy.field - s.energy.field == w.rounding - w.delivered
        assert nxt.energy.kinetic - s.energy.kinetic == w.chemical + w.electric
        assert nxt.em.token_totals() == (R, R)
        assert not any(any(row) for cube in (nxt.em.gauss_residuals(), nxt.em.magnetic_divergence())
                       for plane in cube for row in plane)
        restored = law.State(nxt.frame, LABELS, nxt.em, BAND, steps=steps, reference=s.reference,
                             support=nxt.support, ruleset=rule)
        assert restored == nxt and restored.root() == nxt.root()
        s = restored


def test_edge_rejections(monkeypatch: pytest.MonkeyPatch) -> None:
    f, em = vertical()
    for bad in (True, -1, 0x454D0009):
        with pytest.raises(ValueError, match="ruleset"):
            law.State(f, LABELS, em, BAND, ruleset=bad)
    with pytest.raises(ValueError, match="incompatible"):
        law.State(f, LABELS, em, BAND, ruleset=law.EDGE_CURL)
    em.ruleset = RULESET_EDGE_CURL_3D
    with pytest.raises(ValueError, match="incompatible"):
        law.State(f, LABELS, em, BAND)
    s = law.State(f, LABELS, em, BAND, ruleset=law.EDGE_CURL)
    before = s.root()
    em.bx[0][0][0] = 1
    with pytest.raises(ValueError, match="magnetic divergence"):
        law.State(f, LABELS, em, BAND, ruleset=law.EDGE_CURL)
    real = EMState3D.step

    def corrupt(m: EMState3D) -> EMState3D:
        candidate = real(m)
        candidate.bz[2][1][0] += 1
        return candidate

    monkeypatch.setattr(EMState3D, "step", corrupt)
    with pytest.raises(ValueError, match="magnetic divergence"):
        s.step()
    assert before == s.root()


def test_v01_ruleset_rejects_edge_curl_field() -> None:
    """Codex P2 on PR 159: the v0.1 law must not silently run on a v0.2 field."""
    frame, em = vertical()
    em = replace(em, ruleset=RULESET_EDGE_CURL_3D)
    with pytest.raises(ValueError, match="incompatible field law"):
        law.CHEMISTRY_EM_3D.State(frame, LABELS, em, BAND)


def test_z_rounding_ties() -> None:
    """C3. Both tie parities in the apportioned cloud, corrector and free drift."""
    for sign in (-1, 1):
        for odd in (1, 3, 5, 7):
            z = A * odd // 8
            point = (256, 512, z)
            # This upper corner receives 2*1*2 tokens before the z split.
            assert dict(law.cloud(point, 4))[1, 1, 1] == round(F(odd, 2))
            assert law._split(4 * sign, z)[1] == (1, round(F(sign * odd, 2)))
            vz = sign * odd
            assert law.corrected((md.ZERO,), ((0, 0, vz),)) == ((0, 0, round(F(vz, 2))),)
            pz = vz * ce.P_SCALE * ce.SUBSTEPS * md.MASS[0] // 2
            f = md.State(4 * A, (0,), ((A, A, A),), ((0, 0, pz),))
            moved, _, _ = law.subcycle(f, (md.ZERO,))
            assert moved.x[0][2] == A + ce.SUBSTEPS * round(F(vz, 2))


def test_subcycle_seam() -> None:
    """C4. Cross z during the first microstep in either direction."""
    for sign in (-1, 1):
        z = 4 * A - 1 if sign == 1 else 0
        pz = sign * ce.P_SCALE * md.MASS[0] * md.Q
        f = md.State(4 * A, (0,), ((1, 2, z),), ((0, 0, pz),))
        nxt, we, wm = law.subcycle(f, (md.ZERO,))
        assert nxt.x == ((1, 2, (z + sign * md.Q) % f.box),)
        assert nxt.p == f.p and we == wm == 0 and nxt.tick == 1


def test_horizontal_speed() -> None:
    """C7. Test individual x, y and the joint norm at and just over the limit."""
    limit = md.Q // ce.SUBSTEPS
    scale = ce.P_SCALE * ce.SUBSTEPS * md.MASS[0]
    for dx, dy in ((limit, 0), (0, -limit), (limit + 1, 0), (0, -limit - 1), (limit, -1), (1, limit)):
        f = md.State(4 * A, (0,), ((A, A, A),), ((scale * dx, scale * dy, 0),))
        if dx * dx + dy * dy > limit**2:
            with pytest.raises(ValueError, match="microdrift"):
                law.subcycle(f, (md.ZERO,))
        else:
            assert law.subcycle(f, (md.ZERO,))[0].x == ((A + 32 * dx, A + 32 * dy, A),)


def test_validate_after_current() -> None:
    """C9. The vacuum step is legal. Subtracting negative J then overflows."""
    f = md.State(4 * A, (0, 0), (md.ZERO, md.ZERO), (md.ZERO,) * 2)
    g = replace(f, x=(md.ZERO, (256, 0, 0)), tick=1)
    em = EMState3D.vacuum(4, 4, 4, RULESET_EDGE_CURL_3D)
    em.pos, em.neg = law.deposit(f, LABELS)
    for plane in em.ex:
        for row in plane:
            row[:] = [2**63 - 1] * 4
    assert law.current(f, g, LABELS) == {(0, 0, 0, 0): -2 * D}
    before = em.state_root()
    with pytest.raises(OverflowError, match="int64"):
        law.advance(em, f, g, LABELS)
    assert before == em.state_root()


def test_root_vector() -> None:
    """C10/C25. Commit the label bytes 02 00 and the raw 32-byte inner root."""
    f, em = vertical()
    assert f.root().hex() == "ce9ead234da8f4e00a962bd20f5db46bf5b908ed248aec21795bf3d30252ac35"
    assert em.state_root().hex() == "b5fb183414b2fd0e8a18b9275ff558a304418e4fb310dcbf2a016f60d27625d1"
    assert law.State(f, LABELS, em, BAND).root() == "ab2b30749d2dfa35347392408a927627f1307a0315298305f55b98ef4fa6586a"
    em.ruleset = RULESET_EDGE_CURL_3D
    assert em.state_root().hex() == "c1178782e23df39daa00e37cde0acee9ae39ec7ebc919353a11d722e84fe507e"
    s = law.State(f, LABELS, em, BAND, ruleset=law.EDGE_CURL)
    assert s.root() == "a1827023c0a74b264712e2c14c4a75581312557ece031b9e74bb3e5f2f7b42f7"
    live = law.State(f, LABELS, em, BAND, ruleset=law.CIC)
    assert live.root() == "edccac6669cef21f92406ab25cc6ee0ac82b4ffa9317ba9d6c3c47745414ddad"
    assert live.electric == ((0, 0, 176160768), (0, 0, -176160768))


def test_staggered_chemical_kick() -> None:
    """C17. K uses incoming and outgoing momenta even with no charge."""
    p = 1 << 32
    f = md.State(4 * A, (0, 0), ((A, A, A), (A + md.Q, A, A)), ((p, 0, 0), (-p, 0, 0)))
    s = law.State(f, (0, 0), EMState3D.vacuum(4, 4, 4), BAND, steps=1)
    ix = f.forces().kick[0][0]
    assert ix != 0 and s.electric == (md.ZERO, md.ZERO)
    assert s.energy.kinetic == F(2 * p * (p + ix), 4 * md.MASS[0] * md.U)
    nxt, w = s.step()
    assert nxt.frame.p[0][0] == p + ix
    assert nxt.energy.kinetic - s.energy.kinetic == w.chemical != 0 and w.electric == 0


def test_cic_weights_locality_and_ties() -> None:
    """Exact adjoint test with independently deposited sign grids on a triple seam."""
    assert law.CHEMISTRY_EM_3D.CIC == 0x454D000C
    n = 5
    origin = (n - 1) * A
    p = (origin + 256, origin + 761, origin + A // 8 + 17)
    f = md.State(n * A, (0,), (p,), (md.ZERO,))
    em = EMState3D.vacuum(n, n, n, RULESET_EDGE_CURL_3D)
    em.pos, em.neg = law.deposit(f, (1,))
    for i, grid in enumerate(em.grids()[:3]):
        for x, y, z in product(range(n), repeat=3):
            grid[z][y][x] = (x * y + 3 * z - 7 * x + i + 1) * (R // 16) + 1

    def read(i: int, x: int, y: int, z: int) -> int:
        assert {x, y, z} <= {n - 2, n - 1, 0}
        return em.grids()[i][z][y][x]

    expected: list[int] = []
    for i, grid in enumerate(em.grids()[:3]):
        dot = sum(grid[z][y][x] * (em.pos[z][y][x] + em.pos[(z + (i == 2)) % n][
            (y + (i == 1)) % n][(x + (i == 0)) % n]) for x, y, z in product(range(n), repeat=3))
        expected.append(dot)
    assert law.cic_sum(p, n, read) == tuple(expected)
    assert law.gather_cic(f, (1,), read)[0] == tuple(round(F(v * ce.IMPULSE, ce.SCALE)) for v in expected)
    assert law.gather_cic(f, (0,), read) == (md.ZERO,)
    with pytest.raises(ValueError, match="denominator"):
        law.gather_cic(f, (1,), read, denominator=0)
    # A rational constant field with kick exactly +1/2, +3/2, -5/2.
    assert law.gather_cic(f, (1,), lambda i, *_: R * (1, 3, -5)[i], denominator=2 * ce.IMPULSE) == ((0, 2, -2),)


def test_cic_self_force_identity() -> None:
    """K_i(u) = [G(u-e_i)-G(u+e_i)]/2 is odd. Each pair of terms
    w_a*w_b*K_i(a-b) and w_b*w_a*K_i(b-a) cancels, including a=b.
    Check the actual pre-round numerators, not just a small integer kick.
    """
    from experiments import rm56

    g, den = rm56.green(rm56.N)
    for p, v in g.items():
        assert v == g[-p[0] % rm56.N, -p[1] % rm56.N, -p[2] % rm56.N]
    assert den > 0
    for offset in product(rm56.OFFSETS, rm56.OFFSETS, rm56.OFFSETS):
        for sign in (-1, 1):
            assert rm56.single(offset, sign) == (md.ZERO, md.ZERO)


def test_cic_pair() -> None:
    from experiments import rm56

    for axes, d in product(range(1, 4), range(1, 7)):
        u = d * D
        delta = (u, u if axes > 1 else 0, u if axes > 2 else 0)
        f, sample, den = rm56.pair(delta)
        pos, neg = law.gather_cic(f, LABELS, sample, denominator=den)
        assert md.dot(pos, delta) > 0 and pos == tuple(-v for v in neg)
        assert pos == tuple(round(v * ce.IMPULSE) for v in rm56.reference(delta))
    # At x=3/4, 2 cells, the old home-link kicks point apart.
    f, sample, den = rm56.pair((5 * D // 4, 0, 0), (3 * D // 4, 0, 0))
    assert sample(0, 0, 0, 0) < 0 and sample(0, 2, 0, 0) < 0
    assert law.gather_cic(f, LABELS, sample, denominator=den) == ((161411140, 0, 0), (-161411140, 0, 0))


def test_cic_header() -> None:
    f, em = vertical()
    with pytest.raises(ValueError, match="incompatible"):
        law.State(f, LABELS, em, BAND, ruleset=law.CIC)
    em.ruleset = RULESET_EDGE_CURL_3D
    em.bx[2][1][0] = 1
    with pytest.raises(ValueError, match="magnetic divergence"):
        law.State(f, LABELS, em, BAND, ruleset=law.CIC)


def test_cic_predictor() -> None:
    f, em = vertical()
    em.ruleset = RULESET_EDGE_CURL_3D
    s = law.State(f, LABELS, em, BAND, steps=32, ruleset=law.CIC)
    trial = law.subcycle(f, s.electric)[0]
    pred = law.advance(em, f, trial, LABELS)[0]
    proposed = law.electric(pred, f, LABELS, ruleset=law.CIC)
    assert proposed != law.electric(pred, f, LABELS)
    assert proposed != law.electric(pred, trial, LABELS, ruleset=law.CIC)
    moved, we, wm = law.subcycle(f, law.corrected(s.electric, proposed))
    nxt, w = s.step()
    assert nxt.frame == moved and (w.electric, w.chemical) == (we, wm)
