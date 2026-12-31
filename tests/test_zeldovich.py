"""Law 15 tests. Mutations run against live functions in isolated namespaces."""

from __future__ import annotations

import csv
import hashlib
import inspect
import math
import random
from dataclasses import replace
from decimal import localcontext
from fractions import Fraction
from pathlib import Path

import pytest

from experiments import zeldovich as z
from simtheory import qct
from simtheory.contracts import reactive_bend as b
from simtheory.contracts import reactive_md as md
from simtheory.contracts.reactive_md import nitrogen as n

Q = b.Q
ZERO = b.ZERO
NATIVE = pytest.mark.skipif(not Path(z.__file__).with_name("_air.so").exists(), reason="build experiments/_air.so")


def chain() -> n.Frame:
    # A nonuniform chain, including a switched bond and an edge across the periodic seam.
    x = tuple((round(a * Q) % (70 * Q), 0, 0) for a in (-1.23, 0.0, 1.19, 2.83, 3.88))
    return n.Frame(70 * Q, (2, 1, 2, 2, 0), x, (ZERO,) * 5)


def _force_oracle() -> None:
    f = chain()
    snap = f.forces()
    assert snap.bonds == ((0, 1), (1, 2), (3, 4))
    assert snap == n._evaluate(f.species, b.neighbours(f.box, f.x), set(range(5)))
    assert all(sum(v[k] for v in snap.kick) == 0 for k in range(3))
    # Compute energy independently for this chain, interpolated knots at exact hundredths.
    aa: list[float] = []
    rep = 0.0
    for r, kind in zip((1.23, 1.19, 1.64, 1.05), (4, 4, 5, 3), strict=True):
        v, _, a, _ = n.table(kind)[round(200 * r)]
        rep += v / n.F
        aa.append(a / n.F)
    expected = rep - sum(a * a / math.hypot(*aa[max(i - 1, 0) : i + 2]) for i, a in enumerate(aa))
    assert snap.potential / b.U == pytest.approx(expected, abs=2e-7)
    # Nothing here calls the implementation's force formula to compute the expected gradient.
    h = 1 << 16
    for i, (x, _, _) in enumerate(f.x):
        energy: list[float] = []
        for dx in (-h, h):
            points = list(f.x)
            points[i] = ((x + dx) % f.box, 0, 0)
            energy.append(replace(f, x=tuple(points)).forces().potential / b.U)
        assert snap.kick[i][0] / 2**28 == pytest.approx((energy[0] - energy[1]) * Q / (2 * h), abs=2e-6)
        assert snap.kick[i][1:] == (0, 0)


def _pair_oracle() -> None:
    for a, d, r, well in (
        (2, 2, 1.097685, 9.905180),
        (1, 2, 1.15077, 6.624661),
        (2, 0, 1.03621, 3.598039),
        (0, 1, 0.96966, 4.621),
        (1, 1, 1.20752, 5.213),
        (0, 0, 0.74144, 4.7446),
    ):
        f = n.Frame(16 * Q, (a, d), (ZERO, (round(r * Q), 0, 0)), (ZERO, ZERO))
        assert f.forces().potential / b.U == pytest.approx(-well, abs=1e-6)
        assert f.forces().bonds == ((0, 1),)
        assert abs(f.forces().kick[0][0]) < 20000
        separated = replace(f, x=(ZERO, (2 * Q, 0, 0)))
        assert separated.forces() == b.Evaluation(0, (ZERO, ZERO), ())
        assert f.forces() == replace(f, species=(d, a)).forces()
    # Check the cubic against an independent analytic Morse potential away from all knots.
    r = 1.2368
    width = (
        math.tau
        * 2.99792458
        * 2358.57
        * math.sqrt((14.003074 / 2) * 1.66053906660e-27 / (2 * 9.905180 * 1.602176634e-19))
    )
    g = math.exp(-width * (r - 1.097685))
    rep, att, dr, da = n.radial(5, round(r * Q))
    assert (rep - att) / n.F == pytest.approx(9.905180 * g * (g - 2), abs=1e-7)
    assert (dr - da) / n.F == pytest.approx(2 * 9.905180 * width * g * (1 - g), abs=3e-5)


def _drift_oracle() -> None:
    for e, m in enumerate((1032, 16383, 14339)):
        p = (64 * m, 192 * m, -320 * m)
        f = n.Frame(21 * Q, (e,), (ZERO,), (p,))
        moved = f.step()
        assert moved.x == ((0, 2, f.box - 2),)
        assert moved.undo() == f
        assert f.energy() == Fraction(sum(v * v for v in p), 1024 * b.U * m)


def _sampling_oracle() -> None:
    for c, ma, mb in ((6, 16383, 14339), (7, 14339, 16383)):
        f, impact, energy, internal, gap = z.launch(c, 0)
        mu = ma * 2 * mb / (ma + 2 * mb) / 1024
        assert f.momentum() == ZERO and f.tick == 0
        assert f.forces().bonds == ((1, 2),)
        assert qct.air_mu(c) == pytest.approx(mu)
        g = random.Random(23020261230 * 10000000 + c * 1000000)
        assert impact == pytest.approx(3 * math.sqrt(g.random()))
        assert energy == pytest.approx(-qct.KB * z.PROPOSAL[c] * math.log((1 - g.random()) * (1 - g.random())))
        v = b.plus(f.p, f.forces().kick)
        u = 16 * Q * md.DT_FS
        assert (v[0][0] / (u * 1024)) ** 2 * qct.AMU / (2 * mu) == pytest.approx(energy, abs=1e-9)
        assert sum(
            ((x - y) / (u * mb)) ** 2 for x, y in zip(v[1], v[2], strict=True)
        ) * mb * qct.AMU / 4096 == pytest.approx(internal, abs=1e-9)
        assert gap == pytest.approx(f.forces().potential / b.U + (9.90518 if c == 6 else 5.213) + 1e-6, abs=1e-11)
        assert f == z.launch(c, 0)[0]


def _statistics_oracle() -> None:
    assert z.weights(2500, 2500, 0.2, 0.3) == (1.0, 1.0)
    h, g = z.weights(10500, 2000, 0.1, 1.2)
    d = (1 / 2000 - 1 / 10500) / qct.KB
    assert h == pytest.approx(math.exp(-0.1 * d))
    assert g == pytest.approx(math.exp(-1.2 * d) * 5.25**2 * math.sqrt(5.25**3))
    vals = [3e-10 * math.exp(-38400 / t) for t in z.TEMPS]
    assert z.activation(vals) == pytest.approx(38400.0)
    assert z.activation([0.0, 1.0, 1.0]) is None
    for t, v in zip(z.TEMPS, vals, strict=True):
        assert z.reference(6, t) == pytest.approx(v, rel=1e-12, abs=0)
        assert z.reference(7, t) == pytest.approx(9.7e-15 * t**1.01 * math.exp(-3120 / t), rel=1e-12, abs=0)
    assert z.passes(1 / 3, 3, 32640) and z.passes(3, 1 / 3, 44160)
    assert not any((z.passes(0.33, 1, 38400), z.passes(1, 3.01, 38400), z.passes(1, 1, 44161), z.passes(1, 1, None)))
    assert z.jackknife([1.0] + [0.0] * 29) == pytest.approx(29 / 30)


MUTATIONS = (
    ("omit_right_star", n, "_evaluate", "stars[e[0]] | stars[e[1]]", "stars[e[0]]", _force_oracle),
    ("drop_saturation", n, "_evaluate", "b.nearest(a * a, s)", "a", _force_oracle),
    ("wrong_gradient", n, "_evaluate", "2 * factor - sum", "factor - sum", _force_oracle),
    ("wrong_repulsion", n, "_evaluate", "dr - b.nearest", "-dr - b.nearest", _force_oracle),
    ("drop_reaction", n, "_evaluate", "kicks[j][k] -= z", "kicks[j][k] -= 0", _force_oracle),
    ("double_force", n, "_evaluate", "r << 12", "r << 11", _force_oracle),
    ("order_threshold", n, "_evaluate", "2 * a > s", "a > s", _force_oracle),
    ("drop_ownership", n, "_local", "if site in own", "if True", _force_oracle),
    ("lose_seam", n, "_local", "(a + k) % n", "(a + k)", _force_oracle),
    ("half_drift", n, "_drift", "128 * MASS", "256 * MASS", _drift_oracle),
    ("wrong_mass", n, "_drift", "MASS[e]", "MASS[min(e,1)]", _drift_oracle),
    ("wrong_depth", n, "radial", "return rep, att,", "return rep, att//2,", _pair_oracle),
    ("wrong_slope", n, "_cubic", "200 * slope", "199 * slope", _pair_oracle),
    ("uniform_b", qct, "sample_air", "sqrt(g.random())", "g.random()", _sampling_oracle),
    ("no_stagger", qct, "sample_air", "frame.forces().kick, -1", "frame.forces().kick, 1", _sampling_oracle),
    ("wrong_gamma", z, "weights", "** 3.5", "** 2.5", _statistics_oracle),
    ("reverse_radial", z, "weights", "-gap * delta", "gap * delta", _statistics_oracle),
    ("omit_T_power", z, "reference", "temp**1.01", "temp", _statistics_oracle),
    ("slope_sign", z, "activation", "return -sum", "return sum", _statistics_oracle),
    ("open_boundary", z, "passes", "<= 5760", "< 5760", _statistics_oracle),
)


@pytest.mark.parametrize("name,mod,fn,old,new,oracle", MUTATIONS, ids=[r[0] for r in MUTATIONS])
def test_mutant(name, mod, fn, old, new, oracle, monkeypatch):
    oracle()
    src = inspect.getsource(getattr(mod, fn))
    assert src.count(old) == 1
    scope = dict(vars(mod))
    exec(compile(src.replace(old, new), name, "exec"), scope)
    monkeypatch.setattr(mod, fn, scope[fn])
    with pytest.raises(AssertionError):
        oracle()


def test_domain_policy_and_inversion():
    z.check_pin()
    assert md.ZELDOVICH.ID == n.LAW == 15 and n.RULESET == 0x434D000E and n.DOMAIN == b"st-chem-v14"
    f = chain()
    h = hashlib.blake2b(digest_size=32, person=b"st-chem-v14")
    for u in (0x434D000E, 15, 70 * Q, 0, 5):
        h.update(u.to_bytes(8, "little"))
    h.update(bytes(f.species))
    for v in (*f.x, *f.p):
        for a in v:
            h.update(a.to_bytes(8, "little", signed=True))
    assert h.hexdigest() == f.root()
    assert replace(f, tick=1).root() != f.root()
    end = n.apply_block(f, 10, f.energy(), Fraction(1, 100))
    assert end.momentum() == ZERO and end.tick == 10
    for _ in range(10):
        end = end.undo()
    assert end == f
    with pytest.raises(ValueError):
        n.apply_block(f, 3, f.energy(), 0)
    with pytest.raises(ValueError):
        n.apply_block(f, 0, 0.0, 1)
    with pytest.raises(ValueError):
        replace(f, species=(0, 0, 2, 1, True))
    with pytest.raises(ValueError):
        replace(f, tick=2**64 - 1).step()
    with pytest.raises(ValueError):
        f.undo()
    with pytest.raises(ValueError):
        b.State(f.box, f.species, f.x, f.p)
    with pytest.raises(ValueError):
        qct.sample(15, 0, 2000, 0, 2.0)
    with pytest.raises(ValueError):
        qct.sample_air(5, 2000, 0)
    with pytest.raises(ValueError):
        replace(f, p=((2**60, 0, 0), *f.p[1:])).step()
    assert n.apply_block(f, 0, f.energy() + 1, 1) == f


def test_decimal_environment():
    orig = n.table(5)
    with localcontext() as ctx:
        ctx.prec = 5
        n.table.cache_clear()
        assert n.table(5) == orig


def test_extra_atom_and_permutation():
    f = chain()
    far = n.Frame(f.box, (*f.species, 2), (*f.x, (26 * Q, 0, 0)), (*f.p, ZERO)).forces()
    assert far.kick == (*f.forces().kick, ZERO) and far.potential == f.forces().potential
    rev = replace(f, x=f.x[::-1], species=f.species[::-1]).forces()
    assert rev.potential == f.forces().potential and rev.kick == f.forces().kick[::-1]


def test_raw_checks(tmp_path, monkeypatch):
    monkeypatch.setattr(z, "COUNTS", {6: 1})
    path = tmp_path / "raw.tsv"
    with path.open("w") as f:
        w = csv.writer(f, delimiter="\t")
        w.writerow(z.RAW)
        w.writerow((6, 0, 1, 0.1, 0.1, 0.1, 5, 1, 0, 1, 1, 1, 0, "ab" * 32))
    with pytest.raises(ValueError, match="outcome"):
        z.read(path)
    path.write_text(path.read_text().splitlines()[0] + "\n")
    with pytest.raises(ValueError, match="key"):
        z.read(path)


@NATIVE
@pytest.mark.parametrize("case", [6, 7])
def test_native_triads(case):
    g = random.Random(2300 + case)
    mid = qct.BOX // 2
    for _ in range(80):
        positions = tuple(tuple(mid + g.randint(-Q, Q) for _ in range(3)) for _ in range(3))
        f = n.Frame(qct.BOX, qct.AIR_SPECIES[case], positions, (ZERO,) * 3)
        assert z.native(case, f, -1)[1].p == f.forces().kick
        end = z.native(case, f, 12)[1]
        for _ in range(12):
            f = f.step()
        assert end == f
    f = z.launch(case, 0)[0]
    with pytest.raises(ValueError):
        z.native(13 - case, f)
    with pytest.raises(ArithmeticError):
        z.native(case, replace(f, x=(ZERO, *f.x[1:])), 1)


@NATIVE
@pytest.mark.parametrize("case,index,hit", [(6, 100, True), (7, 0, True), (6, 0, False), (7, 1, False)])
def test_python_path(case, index, hit):
    # Independent observer, full Python replay, no C++ force calls during replay.
    f = z.launch(case, index)[0]
    obs, end = z.native(case, f)
    contact = -1
    links: set[tuple[int, int]] = set()
    since: dict[int, int] = {}
    retained = seen = started = False
    initial = f.energy()
    for t in range(obs[0] + 1):
        if t:
            f = f.step()
        if t % 100 == 0:
            assert abs(f.energy() - initial) < Fraction(1, 1000)
        cross: dict[tuple[int, int], int] = {}
        for i, j in ((0, 1), (0, 2), (1, 2)):
            d2 = sum((u - v) ** 2 for u, v in zip(f.x[i], f.x[j], strict=True))
            cross[i, j] = d2
            if i == 0 and d2 <= (2 * Q) ** 2 and contact < 0:
                contact = t
            on = 150 if i == 0 else (145 if case == 6 else 160)
            if d2 * 10000 < (on * Q) ** 2:
                links.add((i, j))
            if d2 >= (2 * Q) ** 2:
                links.discard((i, j))
        for j in (1, 2):
            if links != {(0, j)}:
                since.pop(j, None)
                continue
            seen = True
            closest = min(cross[0, 3 - j], cross[1, 2])
            if closest <= (2 * Q) ** 2:
                since.pop(j, None)
            elif closest * 25 > (11 * Q) ** 2 and t - contact <= math.floor(300 / qct.DT):
                started = True
                since.setdefault(j, t)
            if j in since and t - since[j] >= math.ceil(200 / qct.DT):
                retained = True
                assert t == obs[0] and j == obs[5]
    assert retained == hit and obs[1] == int(hit)
    assert obs[2:5] == (contact, int(seen), int(started))
    assert f == end
    if not hit:
        assert links == {(1, 2)}
        u = tuple(2 * v - w - y for v, w, y in zip(*f.x, strict=True))
        assert b.dot(u, u) > (6 * Q) ** 2 and b.dot(u, f.p[0]) > 0


def test_envelope_and_knots():
    # Inspect the stationary points of every inner Hermite polynomial,
    # allowing for the at-most-three Q40 floors per interpolated column.
    for kind in (2, 5):
        tab = n.table(kind)
        threshold = 2 * n.PARAM[kind][3]
        low = math.inf
        for (r, u, a, v), (s, w, c, y) in zip(tab[:threshold], tab[1 : threshold + 1], strict=True):
            start, finish, du, dv = r - a, s - c, u - v, w - y
            cubic = 2 * (start - finish) + du + dv
            quad = 3 * (finish - start) - 2 * du - dv
            disc = quad**2 - 3 * cubic * du
            points = [0.0, 1.0]
            if cubic and disc >= 0:
                points.extend((-quad + sign * math.sqrt(disc)) / (3 * cubic) for sign in (-1, 1))
            elif not cubic and quad:
                points.append(-du / (2 * quad))
            low = min(low, *(start + t * (du + t * (quad + t * cubic)) for t in points if 0 <= t <= 1))
        assert (low - 6) / n.F + float(n.PARAM[kind][0]) + 1e-6 > 0
        assert tab[-1] == (0, 0, 0, 0)


def test_score_denominator(tmp_path, monkeypatch):
    monkeypatch.setattr(z, "COUNTS", {6: 60, 7: 60})
    raw = tmp_path / "data.tsv"
    with raw.open("w") as f:
        w = csv.writer(f, delimiter="\t")
        w.writerow(z.RAW)
        for c in (6, 7):
            for i in range(60):
                # Half of each group is a miss with a different radial draw.
                hit = i < 30
                w.writerow(
                    (
                        c,
                        i,
                        1,
                        0.1,
                        0.2,
                        0.3 if hit else 0.6,
                        z.WAIT + 10 if hit else z.LIMIT + 10,
                        1 if hit else 2,
                        10,
                        int(hit),
                        int(hit),
                        int(hit),
                        0,
                        "ab" * 32,
                    )
                )
    z.score(raw, tmp_path / "result")
    with (tmp_path / "result_rates.tsv").open() as f:
        rows = list(csv.DictReader(f, delimiter="\t"))
    assert len(rows) == 6
    for row in rows:
        c, t = int(row["case"]), int(row["T"])
        prop = 10500 if c == 6 else 2500
        m = math.exp(-0.3 * (1 / t - 1 / prop) / qct.KB)
        p = (prop / t) ** 3.5 * m / (1 + m)
        assert float(row["p"]) == pytest.approx(p, rel=1e-12)
        scale = 9 * math.pi * 1e-9 * math.sqrt(8 * qct.KB * t / (math.pi * qct.AMU * qct.air_mu(c)))
        assert float(row["k"]) == pytest.approx(scale * p, rel=1e-12, abs=0)
        assert float(row["k_all_timeouts"]) == pytest.approx(scale * p * (1 + m), rel=1e-12, abs=0)
        assert float(row["ess_hit"]) == pytest.approx(30)
    assert float(rows[4]["p"]) == 0.5


def test_ledger_receipt():
    law = md.ZELDOVICH
    assert law.N == 8 and law.RULESET == 0x434D000E and law.DOMAIN == b"st-chem-v14"
    frame = z.launch(6, 0)[0]
    state = law.genesis(frame, Fraction(1, 100))
    receipt = law.audit_block(state)
    assert receipt.counts == (8, 8, 8) and len(receipt.energies) == 9
    assert law.apply_block(state) == law.verify(state, receipt)
    assert law.undo(receipt) == state and receipt.state.height == 1
    assert receipt.energies[0] == state.reference == frame.energy() * law.DEN
    assert receipt.state.frame == n.apply_block(frame, 8, frame.energy(), state.band)
    assert law.potential(frame.species, b.neighbours(frame.box, frame.x)) == frame.forces().potential
    assert law.start(chain(), Fraction(1, 10)).frame.p == tuple(
        tuple(7 * v for v in row) for row in chain().forces().kick
    )
    assert state.root() != replace(state, band=Fraction(1, 11)).root()
    assert receipt.root() != replace(receipt, parent="1" * 64).root()
    for corrupt in (
        replace(receipt, parent="a" * 64),
        replace(receipt, energies=(True, *receipt.energies[1:])),
        replace(receipt, energies=(*receipt.energies[:4], 123, *receipt.energies[5:])),
        replace(receipt, state=replace(receipt.state, reference=0)),
    ):
        with pytest.raises(ValueError):
            law.verify(state, corrupt)
        with pytest.raises(ValueError):
            law.undo(corrupt)
    with pytest.raises(ValueError):
        law.genesis(frame, Fraction(11, 100))
    with pytest.raises(ValueError):
        law.genesis(frame, 0.0)
    with pytest.raises(ValueError):
        law.apply_block(replace(state, reference=state.reference + 1))
    with pytest.raises(ValueError):
        law.genesis(receipt.state.frame, 0)
    with pytest.raises(ValueError):
        law.audit_block(law.genesis(frame, 0))
