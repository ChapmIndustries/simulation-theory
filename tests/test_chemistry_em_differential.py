"""IC. Exact block comparisons. Full run with PYTHONPATH=src:. python3 -S tests/test_chemistry_em_differential.py."""

from __future__ import annotations

import json
import random
import subprocess
import sys
from collections import Counter
from collections.abc import Callable, Iterable
from dataclasses import replace
from fractions import Fraction
from functools import partial
from hashlib import blake2b, sha256
from pathlib import Path

from impl import chemistry_em_ref as ref
from simtheory.contracts import chemistry_em as ce
from simtheory.contracts import reactive_bend as b
from simtheory.contracts.lattice_em import EMState

SEED = 390037
Q, A, R = 1 << 32, 7 << 32, 98 << 48
BAND = Fraction(1, 10)
HISTORIES = (
    "00696970489f8106ec730bd91953ef3611097c5e57e5731cb153c09f51ad9d39",
    "bae4723c0079d93801a22fa7b768723cfc0e52f133fdac1b2258028eacf5d153",
)


def _freeze(grids: Iterable[Iterable[Iterable[int]]]) -> tuple[ce.Plane, ...]:
    return tuple(tuple(tuple(row) for row in g) for g in grids)


def _five(em: EMState) -> ref.Grids:
    ex, ey, bz, pos, neg = _freeze(em.grids())
    return ex, ey, bz, pos, neg


def _pins() -> None:
    reg = Path(__file__).resolve().parents[1] / "runs/2026-12-31_rm39_REGISTRATION.md"
    if sha256(reg.read_bytes()).hexdigest() != "d942e43d0934d80da439747b0cb56fdd5ed9981d488ccece97f9e785d973afc4":
        raise ValueError("registration changed")
    if sha256(Path(ref.__file__).read_bytes()).hexdigest() != "1605c6d394c1b2460f56fdc6756fa9ce582f18f55f7ef878580e67fe8e259d4c":
        raise ValueError("reference changed")


def _seed_field(frame: b.State, labels: ce.Labels) -> EMState:
    """Corner deposits from distances. Route each signed share to a common nearby vertex."""
    n = frame.box // A
    em = EMState.vacuum(n, n)
    cx, cy = ((z + A // 2) // A for z in frame.x[0][:2])
    for (x, y, _), q in zip(frame.x, labels, strict=True):
        if q == 0:
            continue
        x -= x % 256
        y -= y % 256
        for i in (x // A, x // A + 1):
            for j in (y // A, y // A + 1):
                count = R * (A - abs(i * A - x)) * (A - abs(j * A - y)) // (A * A)
                (em.pos if q > 0 else em.neg)[j % n][i % n] += count
                dx, dy = (cx - i + 1) % n - 1, (cy - j + 1) % n - 1
                if max(abs(dx), abs(dy)) > 1:
                    raise AssertionError("nonlocal fixture")
                em.ex[j % n][min(i, i + dx) % n] += q * count * dx
                em.ey[min(j, j + dy) % n][cx % n] += q * count * dy
    return em


def _local(rng: random.Random, index: int) -> ce.State:
    n, kind = rng.randint(3, 7), index % 5
    species = ((0, 0), (0, 1), (1, 1), (1, 0, 0), (0, 1, 1, 0))[kind]
    q = rng.choice((-1, 1))
    labels = (q, -q, 0) if kind == 3 else (q, -q) * (len(species) // 2)
    # Every fourth origin targets a seam in both coordinates. Other rows
    # alternate an interior point and a single face on either axis.
    origin: list[int] = []
    launch: list[int] = []
    for axis in (0, 1):
        mode = index % 4
        if mode in (0, axis + 1):
            sense = rng.choice((-1, 1))
            edge = 0 if mode == 0 else rng.randrange(1, n) * A
            origin.append((edge - sense * rng.randint(1, 65536)) % (n * A))
            launch.append(sense * rng.randint(Q // 1300, Q // 850))
        else:
            origin.append(rng.randrange(n * A))
            launch.append(rng.randint(-Q // 1600, Q // 1600))

    def length(lo: int, hi: int) -> int:
        return rng.randint(lo * Q // 100, hi * Q // 100)

    lo, hi = ((72, 181), (92, 191), (116, 210), (96, 142), (95, 155))[kind]
    dx, dy = length(lo, hi), length(-12, 12)
    offsets = [(0, 0), (dx, dy)]
    if kind == 3:
        offsets.append((length(-46, 12), length(95, 145)))
    if kind == 4:
        offsets.extend([(0, length(236, 265)), (dx, length(236, 265))])
    for _ in range(rng.randrange(4)):
        offsets = [(-v, u) for u, v in offsets]
    x = tuple(((origin[0] + u) % (n*A), (origin[1] + v) % (n*A), 0) for u, v in offsets)
    p: list[b.Vector] = []
    for i, e in enumerate(species):
        m = b.MASS[e]
        u, v = launch if i == 0 else [rng.randint(-Q // 1600, Q // 1600) for _ in range(2)]
        p.append((m * u + rng.randrange(m), m * v + rng.randrange(m), 0))
    frame = b.State(n*A, species, x, tuple(p))
    em = _seed_field(frame, labels)
    for j in range(n):
        for i in range(n):
            d = rng.randint(-R // 64, R // 64)
            em.ex[j][i] += d
            em.ey[j][(i+1) % n] += d
            em.ex[(j+1) % n][i] -= d
            em.ey[j][i] -= d
            em.bz[j][i] = rng.randint(-R // 64, R // 64)
    return ce.State(frame, labels, em, BAND)


def _cold(axis: int) -> ce.State:
    """RM-37 genesis rebuilt with the field polarity indexed along the selected axis."""
    em = EMState.vacuum(4, 4)
    points: list[b.Vector] = []
    for j in range(4):
        for i in range(4):
            sign = 1 if (i, j)[axis] < 2 else -1
            (em.ex, em.ey)[axis][j][i] = sign * R // 8
            for q in (1, -1):
                u, v = (8 - q*sign)*A//16, (2-q)*A//4
                points.append((i*A + (u, v)[axis], j*A + (v, u)[axis], 0))
    frame = b.State(4*A, (0, axis)*16, tuple(points), (b.ZERO,)*32)
    labels = (1, -1)*16
    em.pos, em.neg = ce.deposit(frame, labels)
    return ce.State(frame, labels, em, Fraction(49, 800000))


def _contact(gap: int, charged: bool) -> ce.State:
    em = EMState.vacuum(4, 4)
    x = ((A//2, A//2, 0), (3*A//2, A//2, 0), (3*A//2 + gap, A//2, 0))
    frame = b.State(4*A, (0, 1, 0), x, (b.ZERO,)*3)
    labels = (1, -1, 0) if charged else (0, 0, 0)
    if charged:
        for j in (0, 1):
            for i in (0, 1):
                em.ex[j][i] = em.pos[j][i] = em.neg[j][i+1] = R//4
    return ce.State(frame, labels, em, BAND)


def _same(where: str, name: str, live: object, other: object) -> None:
    if live != other:
        raise AssertionError(f"{where} {name}: production={live!r}, reference={other!r}")


def _replay(case: str, s: ce.State, steps: int, counts: Counter[str]) -> str:
    n = s.frame.box // A
    t = ref.State(n, s.frame.species, s.frame.x, s.frame.p, s.labels, _five(s.em), s.band)
    digest = sha256()
    for tick in range(steps + 1):
        at = f"{case} block {tick}"
        f = s.frame
        _same(at, "atoms", (f.tick, f.box, f.species, f.x, f.p, s.labels), (t.tick, t.n*A, t.species, t.x, t.p, t.labels))
        _same(at, "grids", _freeze(s.em.grids()), t.grids)
        _same(at, "accounts", (s.support, s.reference, s.band), (t.support, t.reference, t.band))
        _same(at, "electric", s.electric, t.electric)
        _same(at, "potential", s.chemical.potential, t.potential)
        _same(at, "kick", s.chemical.kick, t.kick)
        _same(at, "bonds", s.chemical.bonds, t.bonds)
        for term in ("field", "kinetic", "potential", "instantaneous", "bath", "total"):
            _same(at, term, getattr(s.energy, term), getattr(t.energy, term))
        root = s.root()
        _same(at, "root", root, t.root())
        digest.update(bytes.fromhex(root))
        counts["boundaries"] += 1
        if tick == steps:
            break
        try:
            a, w = s.step()
            c, z = t.step()
        except Exception as exc:
            raise AssertionError(f"{at} unexpected rejection {exc!r}") from exc
        _same(at, "current", _freeze(ce.current(f, a.frame, s.labels)), ref.current(n, t.x, c.x, t.labels))
        for term in ("electric", "chemical", "delivered", "rounding"):
            _same(at, term, getattr(w, term), getattr(z, term))
        if case.startswith("random"):
            dx, dy = (abs(u - v) for u, v in zip(f.x[0][:2], a.frame.x[0][:2], strict=True))
            active = [u//A != v//A for u, v in zip(f.x[0][:2], a.frame.x[0][:2], strict=True)]
            counts["random_both_faces"] += int(all(active))
            counts["random_both_seams"] += int(min(dx, dy) > n*A//2)
            counts["random_interior"] += int(not any(active))
            counts["random_chemical_work"] += int(bool(w.chemical))
            counts["random_faraday_work"] += int(bool(w.rounding))
        counts["steps"] += 1
        s, t = a, c
    return digest.hexdigest()


def _reject(operation: Callable[[], object], at: str) -> None:
    try:
        operation()
    except (ValueError, TypeError, OverflowError):
        return
    raise AssertionError(f"{at} accepted")


def _invalid() -> int:
    seed = _contact(Q, True)
    cases = ("gauss", "binding", "overflow", "labels", "neutrality", "z", "band", "support", "speed", "zero_band")
    for case in cases:
        em, frame, labels, band, support = seed.em, seed.frame, seed.labels, BAND, (0, 0)
        if case == "gauss":
            em.ex[0][0] += 1
        elif case == "binding":
            em.pos[0][0] += 1
            em.neg[0][0] += 1
        elif case == "overflow":
            em.bz[0][0] = 1 << 63
        elif case == "labels":
            labels = (True, -1, 0)
        elif case == "neutrality":
            labels = (1, 0, 0)
        elif case == "z":
            frame = replace(frame, p=((0, 0, 1), b.ZERO, b.ZERO))
        elif case == "band":
            band = Fraction(11, 100)
        elif case == "support":
            support = (0, 1)
        elif case == "speed":
            frame = replace(frame, p=((2*Q*1032, 0, 0), b.ZERO, b.ZERO))
        elif case == "zero_band":
            band = Fraction()
        if case in ("speed", "zero_band"):
            a = ce.State(frame, labels, em, band)
            c = ref.State(4, frame.species, frame.x, frame.p, labels, _five(em), band)
            _reject(a.step, case + " production step")
            _reject(c.step, case + " reference step")
        else:
            _reject(partial(ce.State, frame, labels, em, band, support=support), case + " production")
            _reject(partial(ref.State, 4, frame.species, frame.x, frame.p, labels, _five(em),
                            band, support=support), case + " reference")
    return len(cases)


def _panel(full: bool) -> dict[str, object]:
    _pins()
    rng = random.Random(SEED)
    stats: Counter[str] = Counter()
    size, cold, contact = (640, 4096, 256) if full else (32, 4, 4)
    digest = sha256()
    for i in range(size):
        digest.update(bytes.fromhex(_replay(f"random {i}", _local(rng, i), 1, stats)))
    histories = [_replay(f"cold {axis}", _cold(axis), cold, stats) for axis in (0, 1)]
    if full:
        _same("RM-37", "history hashes", tuple(histories), HISTORIES)
    contacts = [_replay(f"contact {k}", _contact(gap, charged), contact, stats)
                for k, (gap, charged) in enumerate(((99*Q//100, True), (3*Q//2, False), (3*Q//2, True)))]
    _same("panel", "step count", stats["steps"], size + 2*cold + 3*contact)
    _same("panel", "boundary count", stats["boundaries"], stats["steps"] + size + 5)
    for key in ("random_both_faces", "random_both_seams", "random_interior", "random_chemical_work", "random_faraday_work"):
        if not stats[key]:
            raise AssertionError("missing " + key)
    return dict(seed=SEED, random_states=size, counts=dict(stats), random_digest=digest.hexdigest(),
                cold_histories=histories, contact_histories=contacts, rejections=_invalid(), differences=0)


def test_exact_panel() -> None:
    assert _panel(False)["differences"] == 0


def _orbit(
    n: int, kinds: ref.Kinds, x: ref.Vectors, p: ref.Vectors, e: ref.Vectors
) -> tuple[ref.Vectors, ref.Vectors, Fraction, Fraction]:
    """Independent controller over frozen primitives. Fuse adjacent half kicks at the 31 interior knots."""
    we = wm = Fraction()
    for knot in range(33):
        weight = 1 if knot in (0, 32) else 2
        force = ref._chemistry(n, kinds, x)[1]
        old = p
        for _ in range(weight):
            p = tuple(ref._sum3(a, b1, c) for a, b1, c in zip(p, force, e, strict=True))
        sums = tuple(ref._sum3(u, v, (0, 0, 0)) for u, v in zip(old, p, strict=True))
        we += weight * ref._matter_dot(kinds, sums, e) / 4096
        wm += weight * ref._matter_dot(kinds, sums, force) / 4096
        if knot < 32:
            moved: list[ref.Vec] = []
            for atom, a, v in zip(kinds, x, p, strict=True):
                scale = 2048 * ref.MASS[atom]
                dx, dy, dz = (round(Fraction(u, scale)) for u in v)
                _same("planar drift", "z", dz, 0)
                moved.append(((a[0] + dx) % (n*A), (a[1] + dy) % (n*A), 0))
            x = tuple(moved)
    return x, p, we, wm


def _subcycle_case(case: str, frame: b.State, labels: ref.Kinds, em: EMState, steps: int) -> int:
    n, kinds, x, p = frame.box // A, frame.species, frame.x, frame.p
    grids, support = _five(em), (0, 0)
    s = ce.State(frame, labels, em, BAND, ruleset=ce.SUBCYCLE32)
    genesis = Fraction()
    initial = (0, 0)
    for tick in range(steps + 1):
        at = f"{case} boundary {tick}"
        _same(at, "atoms", (s.frame, s.labels), (b.State(n*A, kinds, x, p, tick), labels))
        _same(at, "fields and signs", _five(s.em), grids)
        curl = ref._curl(n, grids[0], grids[1])
        e = ref._gather(n, x, labels, grids[0], grids[1])
        chem = ref._chemistry(n, kinds, x)
        _same(at, "forces", (s.electric, s.chemical.potential, s.chemical.kick, s.chemical.bonds), (e, *chem))
        z = ((0, 0, 0),) * len(kinds)
        base = ref._energy(n, grids, curl, kinds, z, z, chem[0])
        k = ref._matter_dot(kinds, p, p) / 4096
        terms = base.field, k, base.potential, base.instantaneous + k, Fraction(), base.total + k
        _same(at, "energy", tuple(getattr(s.energy, name) for name in ref.Energy._fields), terms)
        px, py = ref._momentum(n, grids, z, support)
        total = 64*px + ref.S*sum(v[0] for v in p), 64*py + ref.S*sum(v[1] for v in p)
        if tick == 0:
            initial, genesis = total, base.total + k
        _same(at, "momentum", total, initial)
        _same(at, "accounts", (s.ruleset, s.band, s.support, s.reference), (0x454D0007, BAND, support, genesis))
        # Both inner encoders are already exercised against the pinned reference in _panel.
        h = blake2b(digest_size=32, person=b"st-chem-em-v01")
        h.update((0x454D0007).to_bytes(8, "little") + s.frame.root() + s.em.state_root())
        h.update(bytes(q + 1 for q in labels))
        for v1 in (*support, genesis.numerator, genesis.denominator, BAND.numerator, BAND.denominator):
            h.update(ref._signed(v1))
        _same(at, "outer digest", s.root(), h.hexdigest())
        if tick == steps:
            break
        trial = _orbit(n, kinds, x, p, e)[0]
        predicted = ref._advance(n, grids, curl, *ref.current(n, x, trial, labels), trial, labels)
        gathered = ref._gather(n, x, labels, predicted[0], predicted[1])
        mid = tuple((ref._nearest(a+c, 2), ref._nearest(d+f, 2), 0)
                    for (a, d, _), (c, f, _) in zip(e, gathered, strict=True))
        newx, p, we, wm = _orbit(n, kinds, x, p, mid)
        jx, jy = ref.current(n, x, newx, labels)
        new = ref._advance(n, grids, curl, jx, jy, newx, labels)
        support, w, rounding = ref._exchange(n, grids, new, curl, jx, jy, support, mid)
        nxt, work = s.step()
        _same(at, "current", _freeze(ce.current(s.frame, nxt.frame, labels)), (jx, jy))
        _same(at, "receipt", (work.electric, work.chemical, work.delivered, work.rounding), (we, wm, w, rounding))
        s, grids, x = nxt, new, newx
    return s.frame.tick


def _subcycle_panel() -> dict[str, int]:
    _pins()
    rng = random.Random(390038)
    lengths: list[int] = []
    for i in range(12):
        old = _local(rng, i)
        p = tuple((64*a, 64*d, 0) for a, d, _ in old.frame.p)
        lengths.append(_subcycle_case(f"local {i}", replace(old.frame, p=p), old.labels, old.em, 1))
    for partner in (0, 1):
        x = ((3*Q, A//2, 0), (4*Q, A//2, 0))
        frame = b.State(4*A, (0, partner), x, (b.ZERO, b.ZERO))
        lengths.append(_subcycle_case(f"contact {partner}", frame, (1, -1), _seed_field(frame, (1, -1)), 6))
    _same("SUBCYCLE32", "case lengths", lengths, [1]*12 + [6]*2)
    return dict(seed=390038, cases=len(lengths), steps=sum(lengths), boundaries=sum(lengths)+len(lengths), differences=0)


def test_subcycle_panel() -> None:
    assert _subcycle_panel()["differences"] == 0


def test_standalone_reference() -> None:
    code = """
import runpy, sys
from fractions import Fraction
mod = runpy.run_path(sys.argv[1])
z = ((0, 0, 0),) * 3
s = mod["State"](3, (0, 1), ((0, 0, 0), (1 << 32, 0, 0)), z[:2], (0, 0), (z,)*5, Fraction(1, 10))
assert s.step()[0].tick == 1
assert not any(k.split(".")[0] in ("simtheory", "experiments", "impl") for k in sys.modules)
"""
    subprocess.run([sys.executable, "-I", "-S", "-B", "-c", code, str(Path(ref.__file__).resolve())], check=True)


if __name__ == "__main__":
    try:
        print(json.dumps(_panel(True), sort_keys=True))
        print("SUBCYCLE32", json.dumps(_subcycle_panel(), sort_keys=True))
    except Exception as error:
        print(json.dumps({"first_failure": repr(error)}))
        raise
