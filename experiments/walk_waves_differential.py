"""BB exact differential. From the checkout run python experiments/walk_waves_differential.py."""

from __future__ import annotations

import argparse
import os
import random
import sys
from concurrent.futures import ProcessPoolExecutor
from dataclasses import dataclass
from hashlib import blake2b, sha256
from itertools import product
from math import isqrt
from pathlib import Path
from struct import pack

ROOT = Path(__file__).resolve().parents[1]
LAW = "src/simtheory/contracts/walk_waves.py"
REF = "impl/walk_waves_ref.py"
OLD = "src/simtheory/contracts/rational_phase_walk.py"
PINS = {
    "docs/contracts/CONTRACT_RationalPhaseWalk_v0.2.md": "7b3f25ac4424489626f7305d812eece175882c23c189a5f7ed25eaff6206440a",
    "runs/2026-12-26_walk_plasma4_REGISTRATION.md": "236d07dd3773705d4c0ee3762cf007e9aa4d5c97d6a4032a42b6cf4f4166059c",
    LAW: "fbd2dcc403f0439632b7a2d155826f0445d0e1ac36bc85461b52d3bad133bf03",
    OLD: "d8386d4686f44763a20f98e5a9f84e680381c89acec5cef843283c9d9f830723",
    "experiments/walk_plasma4.py": "988a801eb77b627766eb785037fcedfd431a10110fcf3f6c08a2a06095fad53a",
    "src/simtheory/walk_plasma_xb4.py": "bd32d3dd6d7f3f6e3a238208961f1bcd4bdd536b1c023911ebabaab01ae84121",
    "runs/2026-12-26_bb_pin_addendum.md": "c84892d746e89ae3d6e6454623a6670c6f35aadaebe2d8d111e7cc0871b11c51",
    "runs/2026-12-26_walk_waves_cleanroom_REGISTRATION.md": "db3e320550fd115406f27fbfbb0d37792713135e286d608daba65f555b6d846f",
    REF: "b05cf9d606fd6f6ff1f25cb611bc58d992d5d24e085f89d2cb1c0e5e749d39c8",
}
# From the published XB-4 stdout. Never used to construct a step.
WAVE_SHA = "94d0eb348bddcc305d2491ecdb70dc2fc081f2f7c57fad15ccb8c1be3e076506"
LEGACY_SHA = "68c15d81aafad58968b254966494a2be9473cdd24542902d933858bbd8ccc055"
PROFILES = ((1 << 30, 17), (1 << 31, 17), (1 << 30, 18))
SHAPES = ((4, 4, 0), (4, 8, 0), (8, 4, 0), (8, 8, 0), (4, 4, 1), (8, 8, 1), (12, 12, 1), (16, 16, 1))
SEED = 0xBB260000


def check(ok, label):
    if not ok:
        raise ValueError(label)


def verify_sources(root=ROOT):
    for name, expected in PINS.items():
        actual = sha256((root / name).read_bytes()).hexdigest()
        check(actual == expected, f"source drift {name} {actual}")


verify_sources()
sys.path[:0] = [str(ROOT), str(ROOT / "src")]
from impl import walk_waves_ref as ref  # noqa: E402
from simtheory.contracts import rational_phase_walk as old  # noqa: E402
from simtheory.contracts import walk_waves as prod  # noqa: E402


def preflight():
    verify_sources()
    for module, path in ((ref, REF), (prod, LAW), (old, OLD)):
        source = getattr(module, "__file__", None)
        check(source and Path(source).resolve() == ROOT / path, "wrong module " + path)
    check(PROFILES == old.SETTINGS and prod.D == ref.D, "constants")


def wave_weights(m):
    """Enclose 2^30 cos(pi m(2r+1)/32) and certify its nearest-even bin."""
    scale = 1 << 96

    def bounds(k):
        # Endpoints in units of 1/scale. Doubling reaches a quadrant
        # boundary within five steps since the period is 64.
        k %= 64
        k = min(k, 64 - k)
        if k == 0:
            return scale, scale
        if k == 16:
            return 0, 0
        if k > 16:
            lo, hi = bounds(32 - k)
            return -hi, -lo
        lo, hi = bounds(2 * k)
        # First quadrant: cos(x) = +sqrt((1 + cos(2x))/2).
        return (isqrt((scale + lo) * (scale // 2)), isqrt((scale + hi) * (scale // 2)) + 1)

    def nearest(value):
        q, r = divmod(value << 30, scale)
        return q + int(2 * r > scale or (2 * r == scale and q % 2 == 1))

    weights = []
    for r in range(32):
        lo, hi = bounds(m * (2 * r + 1))
        w = nearest(lo)
        if w != nearest(hi):
            raise ArithmeticError(f"unresolved pulse bin at m={m}, r={r}")
        weights.append(w)
    return tuple(weights)


@dataclass(frozen=True)
class Job:
    group: str
    index: int
    steps: int
    setup: ref.Setup


def random_setup(i):
    rng = random.Random(SEED + i)
    mesh = ref.Mesh(*SHAPES[i % 8])
    p = (14, 16, 20, 44, 64)[i % 5]
    F = (1, 5, 13, 65, 65535)[i // 5 % 5]
    limit = 1 << (p - 14)
    pulse = tuple((rng.randint(-limit, limit), rng.randint(-limit, limit)) for _ in range(mesh.size))
    check(len(set(pulse)) > 1, f"constant pulse {i}")
    # Ordered quarter turns of one axial point and, when possible, one
    # non-axial Pythagorean point. No angle rounding or rejection sampling.
    bases = [(F, 0)]
    if F % 5 == 0:
        bases.append((3 * (F // 5), 4 * (F // 5)))
    elif F == 13:
        bases.append((5, 12))
    pool = [z for x, y in bases for z in ((x, y), (-y, x), (-x, -y), (y, -x))]
    frames = tuple(rng.choice(pool) for _ in pulse)
    return ref.Setup(mesh, p, 1 + (i // 3) % 3, i % 3, frames, F, pulse)


def jobs():
    for m, mode in product(range(4), range(3)):
        w = wave_weights(m)
        pulse = tuple((x, -w[r - 1]) for r, x in enumerate(w))
        yield Job("wave", 3 * m + mode, 136, ref.Setup(ref.Mesh(32, 32, 1), 44, 3, mode, (ref.ONE,) * 32, 1, pulse))
    mesh = ref.Mesh(4, 4)
    for i, ((q, p), s, mode) in enumerate(product(PROFILES, range(1, 4), range(3))):
        a = ref.Setup(mesh, p, s, mode, (ref.ONE,) * 16, 1, ((1, -1),) * 16, q)
        yield Job("legacy", i, 136 if i == 6 else 8, a)
    for i, F in enumerate((1, 5)):
        frames = tuple((3, 4) if i and (k // 4 + k % 4) % 2 else (F, 0) for k in range(16))
        yield Job("curl", i, 8, ref.Setup(mesh, 14, 3, 0, frames, F, ((1, 0),) + (ref.ZERO,) * 15))
    for i in range(256):
        yield Job("seeded", i, 6, random_setup(i))


def production(a):
    m = a.mesh
    return prod.Setup(prod.Mesh(m.width, m.height, m.diagonal), a.p, a.s, a.mode, a.frames, a.F, a.pulse, a.q).start()


def equal(name, x, y):
    """First differing coordinate, even for integers beyond decimal conversion limits."""
    if type(x) is not type(y):
        raise ValueError(f"{name} type {type(x).__name__} vs {type(y).__name__}")
    if type(x) is tuple:
        check(len(x) == len(y), name + " shape")
        for i, (u, v) in enumerate(zip(x, y, strict=True)):
            equal(f"{name}[{i}]", u, v)
    elif x != y:
        if type(x) is int:
            raise ValueError(f"{name} integer mismatch, delta={x - y:#x}"[:180])
        raise ValueError(name + " mismatch")


def compare_slice(r, p, t):
    a, c = r.setup, p.cfg
    equal("mesh", (a.mesh.width, a.mesh.height, a.mesh.diagonal), (c.mesh.w, c.mesh.h, c.mesh.diagonal))
    equal("neighbours", a.mesh.hops, c.mesh.near)
    for key in ("p", "s", "mode", "q", "F", "frames", "pulse"):
        equal(key, getattr(a, key), getattr(c, key))
    equal("clock", r.t, t)
    for key in ("t", "L", "B", "e", "v", "b", "rho"):
        equal(key, getattr(r, key), getattr(p, key))
    equal("psi", r.psi, tuple(o.psi for o in p.psi))
    equal("weights", r.weights, tuple(o.weights for o in p.psi))
    equal("probe", r.crossings(), p.j)
    # Compare residuals even in feedback-off, where rho alone is not the field source.
    n = a.s**2 * (r.B >> 6)
    rg, init = ref.div(a.mesh, r.e), ref.div(a.mesh, a.pulse)
    check(sum(p.b) == 0 and c.mesh.w * c.mesh.h * n == a.mesh.copies * sum(p.rho), "flux or charge")
    for i in range(a.mesh.size):
        g = rg[i] - init[i] * (r.B >> a.p) + n - r.rho[i] - r.compensation[i]
        bg = c.mesh.div(c.pulse, i) * (p.B >> c.p)
        pg = c.mesh.div(p.e, i) - bg
        if c.mode != 1:
            pg += c.s**2 * (p.B >> 6) - p.rho[i]
        check(g == pg == 0, f"Gauss[{i}]")
    x, y = r.root(), p.state_root()
    equal("root", x, y)
    check(type(x) is bytes and len(x) == 32, "root size")
    return x, y


def compare_links(r, p):
    """Compare transient data before advancing either history."""
    a = r.setup
    kicked, edges, M = p.kick()
    for i, around in enumerate(a.mesh.hops):
        for d, head in enumerate(around[:2]):
            h = r.v[i][d] - (0 if a.mode == 2 else 355 * r.e[i][d])
            equal(f"h[{i}][{d}]", h, kicked[i][d])
            num, den = (a.q * h, 904 * r.B) if a.q else (3**17 * h, 1808 * r.B)
            equal(f"bin[{i}][{d}]", ref.round_even(num, den), prod.nearest_even(num, den))
            z, m = ref.link(h, r.B, a.frames[i], a.frames[head], a.F, a.q)
            equal("M", m, M)
            equal(f"transport[{i}][{d}]", z, edges[i][d])
    return M


def compare_step(r, rn, j, p, pn, M):
    equal("arrival current", j, pn.j)
    f = 2 * M * M
    equal("L growth", r.L * M, rn.L)
    equal("field scale growth", f * r.B, rn.B)
    equal("production scale growth", f * p.B, pn.B)
    for i, net in enumerate(ref.div(r.setup.mesh, j)):
        pd = p.cfg.mesh.div(pn.j, i)
        mobile = rn.rho[i] - f * r.rho[i] + net
        other = pn.rho[i] - f * p.rho[i] + pd
        check(mobile == other == 0, f"continuity[{i}]")
        comp = rn.compensation[i] - f * r.compensation[i] - (net if r.setup.mode == 1 else 0)
        if p.cfg.mode == 1:
            change = p.cfg.s**2 * ((pn.B - f * p.B) >> 6) - pn.rho[i] + f * p.rho[i] - pd
        else:
            change = 0
        check(comp == change == 0, f"compensator[{i}]")


def legacy_root(r, j, baseline, work, impulse):
    """Independent v0.1 framing for the uniform projection, outside the v0.2 law."""
    a = r.setup
    equal("legacy scale", (r.L, r.B, r.t), (baseline.L, baseline.B, baseline.t))
    equal("legacy accounts", (work, impulse), (baseline.W, baseline.I))
    for i, site in enumerate(r.psi):
        equal(f"legacy site[{i}]", site, baseline.site(i % 4, i // 4))
        equal(
            f"legacy edges[{i}]",
            (r.e[i], r.v[i], r.b[i], j[i]),
            ((baseline.U, -baseline.U), (baseline.V, -baseline.V), 0, baseline.current),
        )
    values = (
        0x52500001,
        4,
        4,
        355,
        904,
        256,
        65544,
        a.s,
        a.q,
        a.p,
        a.mode,
        a.s**2,
        256,
        -(a.s**2),
        64,
        4,
        64,
        r.t,
        r.t,
        r.L,
        r.e[0][0],
        r.v[0][0],
        work,
        impulse,
        *(x for z in r.psi[0] for x in z),
    )
    stream = bytearray()
    for value in values:
        k = (abs(value).bit_length() + 7) // 8
        stream.extend(pack("<BI", int(value < 0), k))
        stream.extend(abs(value).to_bytes(k, "little"))
    raw = blake2b(stream, person=b"st-rphase-v01", digest_size=32).digest()
    equal("projected root", raw, baseline.state_root())
    return raw


@dataclass(frozen=True)
class Row:
    group: str
    index: int
    steps: int
    size: int
    reference: bytes
    production: bytes
    projected: bytes


def replay(job):
    """A failure identifies the row and first failing tick. Never copy one path to the other."""
    a = job.setup
    x, y, z = bytearray(), bytearray(), bytearray()
    active = False
    work = impulse = t = 0
    try:
        r = a.start(profiles=PROFILES)
        p = production(a)
        j = r.crossings()
        base = old.RationalPhaseWalk.start(a.s, a.q, a.p, a.mode) if a.q else None
        for t in range(job.steps + 1):
            if t:
                M = compare_links(r, p)
                rn, jn = ref.advance(r, profiles=PROFILES)
                pn = p.step()
                compare_step(r, rn, jn, p, pn, M)
                if base is not None:
                    base = base.step()
                    f = 2 * M * M
                    src = ref.ZERO if a.mode == 1 else jn[0]
                    twice = sum((f * r.e[0][d] + rn.e[0][d]) * src[d] for d in range(2))
                    check(twice % 2 == 0, "legacy work parity")
                    work = f * f * work + twice // 2
                    impulse = f * impulse - (jn[0][0] - f * j[0][0])
                r, j, p = rn, jn, pn
            u, v = compare_slice(r, p, t)
            x.extend(u)
            y.extend(v)
            if base is not None:
                z.extend(legacy_root(r, j, base, work, impulse))
            if job.group == "wave":
                check(not any(r.b), "longitudinal magnetic field")
                for values in (r.e, r.v, j):
                    check(all(edge[1] == -values[k - 1][0] for k, edge in enumerate(values)), "shift")
                if a.mode:
                    check(
                        all(e[0] == w[0] * (r.B >> 44) for e, w in zip(r.e, a.pulse, strict=True)),
                        "moving control field",
                    )
                active |= any(edge != ref.ZERO for edge in j)
            if job.group == "curl" and t == 1:
                unit = r.B >> 16
                equal("curl b", r.b, tuple(unit * ((i == 12) - (i == 0)) for i in range(16)))
                equal("curl e", r.e[0], (2 * unit, unit))
                equal("curl j", j, (ref.ZERO,) * 16)
        if job.group == "wave":
            check(active == (a.mode != 2), "probe activity")
            check(r.L.bit_length() == 59494, "wave L bits")
        return Row(job.group, job.index, t, a.mesh.size, bytes(x), bytes(y), bytes(z))
    except Exception as exc:
        raise ValueError(f"{job.group}[{job.index}] t={t}: {exc}") from exc


def collect(job):
    try:
        return replay(job)
    except Exception as exc:
        return str(exc)


def validate_row(job, row):
    check(isinstance(row, Row), "missing result")
    equal(
        "row identity",
        (job.group, job.index, job.steps, job.setup.mesh.size),
        (row.group, row.index, row.steps, row.size),
    )
    check(type(row.reference) is bytes and len(row.reference) == 32 * (job.steps + 1), "stream length")
    equal("root stream", row.reference, row.production)
    check(
        type(row.projected) is bytes and len(row.projected) == (len(row.reference) if job.setup.q else 0),
        "projection length",
    )


def report(rows):
    expected = list(jobs())
    check(len(rows) == len(expected) == 297, "history count")
    for spec, row in zip(expected, rows, strict=True):
        validate_row(spec, row)
    check(sum(r.steps for r in rows) == 3528, "transition count")
    for group in ("wave", "legacy", "curl", "seeded", "all"):
        batch = [r for r in rows if group == "all" or r.group == group]
        steps = sum(r.steps for r in batch)
        sites = sum((r.steps + 1) * r.size for r in batch)
        hops = sum(r.steps * r.size for r in batch)
        left = sha256(b"".join(r.reference for r in batch)).hexdigest()
        right = sha256(b"".join(r.production for r in batch)).hexdigest()
        equal(group, left, right)
        if group == "wave":
            equal("XB-4 digest", left, WAVE_SHA)
        if group == "legacy":
            projection = sha256(b"".join(r.projected for r in batch)).hexdigest()
            equal("XB-3 projection digest", projection, LEGACY_SHA)
            print(f"legacy projected_roots_sha256={projection}")
        if group == "seeded":
            check(len({r.reference[:32] for r in batch}) == 256, "duplicate seeded preparation")
        print(
            f"{group} histories={len(batch)} transitions={steps} slices={steps + len(batch)} "
            f"gauss_sites={sites} continuity_sites={hops} channel_pairs={4 * sites} "
            f"oriented_edges={2 * hops} differences=0"
        )
        print(f"{group} reference_roots_sha256={left}")
        print(f"{group} production_roots_sha256={right}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--workers", type=int, default=min(6, os.cpu_count() or 1))
    args = parser.parse_args()
    try:
        preflight()
        for path, digest in PINS.items():
            print("sha256", digest, path)
        print(f"first_seed={SEED:#x}", flush=True)
        with ProcessPoolExecutor(max_workers=args.workers, initializer=preflight) as pool:
            rows = list(pool.map(collect, jobs()))
        failures = [r for r in rows if isinstance(r, str)]
        for why in failures:
            print("FAIL", why)
        check(not failures, f"{len(failures)} failed histories")
        preflight()
        report(rows)
    except Exception as exc:
        print("BB differential=FAIL", exc)
        return 1
    print("BB differential=PASS")
    return 0


if __name__ == "__main__":
    sys.exit(main())
