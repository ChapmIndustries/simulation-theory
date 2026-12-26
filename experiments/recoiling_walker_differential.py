"""ZB-1. From repository root use PYTHONPATH=src:. python experiments/recoiling_walker_differential.py."""

from __future__ import annotations

import hashlib
import sys
from collections.abc import Iterator
from dataclasses import dataclass
from pathlib import Path
from random import Random
from struct import pack

if __name__ == "__main__" and not __package__:
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from impl import recoiling_walker_ref as ref
from simtheory.contracts import recoiling_walker as prod
from simtheory.contracts.lattice_em import EMState
from simtheory.contracts.quantum_walk_gauge import GaugeWalk, Links

BASE = "cc755983685a16f9915fa4a287f4bc52e915da79"
ROOT = Path(__file__).resolve().parents[1]
PLAN = "runs/2026-12-26_recoiling_walker_cleanroom_REGISTRATION.md"
REG_SHA = "3c028f72f40476c90779a22337b4788271b64fb0ff2acfff1bc1f2fa0262d394"
YA_SHA = "0bd09035eb1a99672ac1a512b1f1ca3baadfbae3a7e6eacb48425aac4c72e4c1"
SEED = 0x5A4220261226
RULE = 0x454D0002
K, A, F = 4**12, 2**92, 2**128
M, G, D = 2**32, 2**64, 2**34
PINS = {
    "docs/contracts/CONTRACT_CoupledBlock_v0.1.md": "0c61190e1dd21d3b4772125a21f33cc8bfe4598c934127eb893425b395aedcf7",
    "docs/contracts/CONTRACT_CoupledBlock_v0.4.md": "aa777b85ab554a596580e2d921fc96aff7e6c302e3c04654c316873abd543d07",
    "docs/contracts/CONTRACT_LatticeEM_v0.2.md": "c96a83b2d65205b98195e42d2c109c7cd7119adb74d903b340121aedbe1d8dad",
    "impl/recoiling_walker_ref.py": "10a116c0e3fe571e03950a3a9d18bb910525bd050e0644bcbd3f35548b4c60e1",
    "runs/2026-12-26_recoiling_walker_REGISTRATION.md": "de41773dd5156c550b385cc5ec1d4aa50eb1efd664bcd00e0313487f89f42071",
    "src/simtheory/__init__.py": "4f5a7233e877185538adb401ef4aec5c41c8fdb79185bed1296d22050fbee23e",
    "src/simtheory/contracts/__init__.py": "b30edd33ba2e609ab0724f85eb4d94492a535ec0f7be36dc8c4df6475d0cac1e",
    "src/simtheory/contracts/backreaction.py": "84c8773081e721490c982921ce96dcfe0f506bc0e3f3e9951a64fa0d75f9e581",
    "src/simtheory/contracts/closed_system.py": "8b21286b32ccda32142ce31963817dda250ef4bdac0a4ae77a8de59598a9a341",
    "src/simtheory/contracts/coupled_block.py": "6a8d3ce061b687eed4a894bf844d4c2e783e577743414c13c8f87293b8b89f66",
    "src/simtheory/contracts/lattice_em.py": "84973ba0e2a19199d92a32298be51e80d733c3f477e6c70c51930be283ccb047",
    "src/simtheory/contracts/quantum_walk.py": "65c1ba186baf9b1c6ddcb2b21ddede859e7b410671a9f58986989fd63af52041",
    "src/simtheory/contracts/quantum_walk_gauge.py": "62dea25b4e927be7f5c2f70207cd1056ffb856ea38ae31b60ee9f74e279860ff",
    "src/simtheory/contracts/recoiling_walker.py": "8bd0b0165f8f22d2027d6a8bfcffad79aeebf8d8784fd13644afbad1ce214301",
}


class Difference(ValueError):
    """First mismatch, including the affected case and tick in the runner."""


def match(label: str, expected: object, got: object) -> None:
    if type(expected) is not type(got) or expected != got:
        raise Difference(f"{label}: ref={expected!r} production={got!r}")


def verify_pins(root: Path = ROOT) -> None:
    """Fail closed before constructing either genesis, also on a shadowed import."""
    for name, expected in {PLAN: REG_SHA, **PINS}.items():
        path = root / name
        match(name, expected, hashlib.sha256(path.read_bytes()).hexdigest())
        if path.suffix == ".py":
            key = (
                name.removeprefix("src/")
                .removesuffix(".py")
                .replace("/", ".")
                .removesuffix(".__init__")
            )
            module = sys.modules[key]
            match(key, path.resolve(), Path(str(module.__file__)).resolve())
    # The plan pins this runner with only REG_SHA normalized to break the hash cycle.
    line = f'REG_SHA = "{REG_SHA}"'.encode()
    code = Path(__file__).read_bytes()
    match("registration marker", 1, code.count(line))
    digest = hashlib.sha256(code.replace(line, b'REG_SHA = "UNSET"')).hexdigest()
    if f"Runner normalized SHA-256 {digest}\n" not in (root / PLAN).read_text(encoding="utf-8"):
        raise Difference("runner pin")


@dataclass(frozen=True)
class Case:
    label: str
    w: int
    h: int
    cells: ref.Sites
    k: int
    site: ref.Pair
    mass: int
    select: int
    times: tuple[ref.Grid | None, ...]
    fuel: int = 1 << 104
    grain: int = F
    explicit: bool = True

    def independent(self) -> ref.World:
        if type(self.site) is not tuple or len(self.site) != 2 or not ref.integers(self.site):
            raise ValueError("tag site pair")
        return ref.World.start(
            self.w,
            self.h,
            self.cells,
            self.k,
            self.site,
            self.mass,
            self.select,
            self.fuel,
            self.grain,
            explicit_links=self.explicit,
        )

    def production(self) -> prod.RecoilBlock:
        em = EMState.vacuum(self.w, self.h, RULE)
        planes = em.grids()
        plus, minus = {}, {}
        for i, cell in enumerate(self.cells):
            y, x = divmod(i, self.w)
            for g, v in zip(planes, cell[:7], strict=True):
                g[y][x] = v
            if cell.plus != ref.EMPTY:
                plus[x, y] = cell.plus
            if cell.minus != ref.EMPTY:
                minus[x, y] = cell.minus
        links = None
        if self.explicit:
            rows = [self.cells[j : j + self.w] for j in range(0, len(self.cells), self.w)]
            links = Links(
                tuple(tuple(s.ax for s in row) for row in rows),
                tuple(tuple(s.ay for s in row) for row in rows),
            )
        return prod.RecoilBlock.start(
            em,
            plus,
            minus,
            units=self.k,
            site=self.site,
            mass=self.mass,
            select=self.select,
            tag_fuel=self.fuel,
            grain_fuel=self.grain,
            links=links,
        )


def beam(d: int, z: ref.Pair = (1, 0)) -> ref.Packet:
    values = list(ref.EMPTY)
    values[d] = z
    return values[0], values[1], values[2], values[3]


def registered() -> Iterator[Case]:
    track = [ref.Site()] * (33 * 33)
    track[16 * 33 + 13] = ref.Site(plus=beam(0), minus=beam(0))
    for label, m, sign in (
        ("H+", 64, 1),
        ("H-", 64, -1),
        ("H0", 64, 0),
        ("L+", 4, 1),
        ("L-", 4, -1),
    ):
        yield Case(label, 33, 33, tuple(track), K, (16, 16), m * K, sign, (None,) * 16, A, F, False)
    box = [ref.Site(ex=4, pos=1, neg=1, px=2 * M + 4, py=M // 2)] * 12
    box[0] = box[0]._replace(plus=beam(0), minus=beam(0))
    yield Case("E1", 4, 3, tuple(box), 4, (0, 0), 256, 0, (None,), A, F, False)


def mixed(rng: Random) -> tuple[ref.Packet, ref.Packet]:
    """Per-site neutrality without forcing the two directional currents to cancel."""
    a = [(rng.randint(-1, 1), rng.randint(-1, 1)) for _ in range(4)]
    if not any(x or y for x, y in a):
        a[0] = (1, 0)
    b = [ref.turn(z, rng.randrange(4)) for z in a]
    rng.shuffle(b)
    return (a[0], a[1], a[2], a[3]), (b[0], b[1], b[2], b[3])


def seeded(index: int) -> Case:
    """One seed per history. Generate the complete schedule before either run."""
    if not 0 <= index < 256:
        raise ValueError("case index")
    rng = Random(SEED + index)
    group = index // 64 if index < 192 else 3 + (index - 192) // 32
    family = ("vacuum", "plasma", "ties", "brake", "crowd")[group]
    steps = (4, 4, 1, 4, 2)[group]
    low = (3, 3, 3, 6, 7)[group]
    w, h = rng.randint(low, 9), rng.randint(low, 9)
    size = w * h
    at = rng.randrange(size)
    site = at % w, at // w
    s = rng.choice((-1, 0, 1))
    k, fuel, grain = 256, 1 << 104, F
    mass = 256 * k
    adj = ref.stencil(w, h)
    chi = [rng.randrange(4) for _ in range(size)]
    hx, hy = rng.randrange(4), rng.randrange(4)
    cells = [
        ref.Site(ax=(chi[r] - chi[i] + hx) % 4, ay=(chi[u] - chi[i] + hy) % 4)
        for i, (r, u, _, _) in enumerate(adj)
    ]
    explicit = True
    if group <= 2:
        occupied = rng.sample([i for i in range(size) if i != at], rng.randrange(8))
        for i in [at, *occupied]:
            a, b = mixed(rng)
            cells[i] = cells[i]._replace(plus=a, minus=b)
    if group < 2:
        # A dual curl has zero divergence. Each exact quarter costs at most
        # two bits. Active p starts within the flat part of a rounding bin.
        psi = [k * rng.randint(-2, 2) for _ in cells]
        ions = [k if group == 1 and rng.randrange(4) else 0 for _ in cells]
        if group == 1:
            ions[at] = ions[adj[at][0]] = k
        for i, (r, u, l, d) in enumerate(adj):
            cells[i] = cells[i]._replace(
                ex=psi[i] - psi[d],
                ey=psi[l] - psi[i],
                b=k * rng.randint(-8, 8),
                pos=ions[i],
                neg=ions[i],
                px=M * rng.randint(-2, 2) if ions[i] and ions[r] else 0,
                py=M * rng.randint(-2, 2) if ions[i] and ions[u] else 0,
            )
    elif group == 2:
        # Arbitrary old charge via Gauss. Curl-compatible nonflat phases.
        explicit = index % 2 == 0
        for i, c in enumerate(cells):
            cells[i] = c._replace(
                ax=rng.randrange(4),
                ay=rng.randrange(4),
                ex=4 * rng.randint(-3, 3),
                ey=4 * rng.randint(-3, 3),
            )
        for i, (r, u, l, d) in enumerate(adj):
            c = cells[i]
            rho = c.ex - cells[l].ex + c.ey - cells[d].ey
            base = rng.randrange(6)
            cells[i] = c._replace(
                pos=base + max(0, rho),
                neg=base + max(0, -rho),
                b=c.ax + cells[r].ay - cells[u].ax - c.ay + 4 * rng.randint(-3, 3),
            )
        for i, (r, u, _, _) in enumerate(adj):
            c = cells[i]
            cells[i] = c._replace(
                px=c.ex + (M // 2) * rng.choice((-5, -3, -1, 1, 3, 5))
                if c.pos and cells[r].pos
                else 0,
                py=c.ey + (M // 2) * rng.choice((-5, -3, -1, 1, 3, 5))
                if c.pos and cells[u].pos
                else 0,
            )
    elif group == 3:
        # A second packet coming west brakes the tag without refunding a hop.
        s, mass, fuel = rng.choice((-1, 1)), 4 * k, 4 * k * G
        other = adj[adj[at][0]][0]
        for i, a, b in ((at, beam(0), beam(1)), (other, beam(1), beam(2))):
            p, m = (a, b) if s == 1 else (b, a)
            cells[i] = cells[i]._replace(plus=p, minus=m)
    else:
        # Two north/south pairs drive real grain hops. The second tick
        # applies a nonzero local impulse in a bin with two old residents.
        k, s, grain = 1 << rng.randint(20, 26), 0, 1 << 132
        mass = 64 * k
        cells = [c._replace(b=G // (4 * k)) for c in cells]
        for i in (at, adj[adj[adj[at][0]][0]][3]):
            cells[i] = cells[i]._replace(plus=beam(1), minus=beam(3))
    times = tuple(
        tuple(tuple(rng.randrange(4) for _ in range(w)) for _ in range(h)) for _ in range(steps)
    )
    return Case(
        f"{family}/{index}", w, h, tuple(cells), k, site, mass, s, times, fuel, grain, explicit
    )


def encode_em(a: ref.World) -> bytes:
    """LatticeEM v0.2 §3 A3. The reference never constructs a production state."""
    if any(s.pos > M for s in a.cells):
        raise ValueError("ion limit")
    preimage = bytearray(pack("<4Q", RULE, a.w, a.h, a.tick))
    for column in zip(*(s[:7] for s in a.cells), strict=True):
        preimage.extend(pack(f"<{len(column)}q", *column))
    return hashlib.blake2b(preimage, digest_size=32, person=b"st-em-root").digest()


def encode_walk(a: ref.World, sign: int, em_root: bytes) -> bytes:
    """CoupledBlock v0.1 §4. Include empty sites. Mixing is identically zero."""
    preimage = bytearray(em_root)
    preimage.extend(pack("<qQQQ", sign, a.tick, 0, a.n0))
    for s in a.cells:
        preimage.extend((s.ax, s.ay))
        for z in s.walk(sign):
            if any(abs(component) >= 1 << 63 for component in z):
                raise OverflowError("symmetric amplitude range")
            preimage.extend(pack("<qq", *z))
    return hashlib.blake2b(preimage, digest_size=32, person=b"st-coupled-v01").digest()


def read_books(b: prod.RecoilBlock) -> ref.Books:
    """Resolve production reductions into separately comparable sector triples."""
    em = b.em
    pe = fx = fy = px = py = 0
    for y in range(em.height):
        for x in range(em.width):
            nx, ny = em.link_densities(x, y)
            ux, uy = em.px[y][x], em.py[y][x]
            pe += nx * ux * (ux - em.ex[y][x]) + ny * uy * (uy - em.ey[y][x])
            px += 2 * nx * ux
            py += 2 * ny * uy
            fx += 4 * em.ey[y][x] * (em.bz[y][x] + em.bz[y][x - 1])
            fy -= 4 * em.ex[y][x] * (em.bz[y][x] + em.bz[y - 1][x])

    def momentum(walk: GaugeWalk) -> ref.Triple:
        weights = [
            sum(re * re + im * im for re, im in col)
            for col in zip(*walk.cells.values(), strict=True)
        ]
        return 0, 2 * b.units * (weights[0] - weights[2]), 2 * b.units * (weights[1] - weights[3])

    et, tx, ty = b.tag.fuel + b.tag.kinetic(), b.tag.px, b.tag.py
    mech, mx, my = b.mechanical()
    return ref.Books(
        (D * (prod.shadow(em) - pe), fx, fy),
        (D * pe, px, py),
        momentum(b.plus),
        momentum(b.minus),
        (et, tx, ty),
        (mech - et, mx - tx, my - ty),
        b.totals(),
    )


def compare(a: ref.World, b: prod.RecoilBlock) -> bytes:
    """Compare decoded data *before* commitment checks, including both EM copies."""
    match("units", a.k, b.units)
    match("selector", a.select, b.select)
    match("origin", a.origin, b.origin)
    match("body count", len(a.bodies), 1 + len(b.grains))
    for j, (one, two) in enumerate(zip(a.bodies, (b.tag, *b.grains), strict=True)):
        name = f"grain[{j - 1}]" if j else "tag"
        words = (two.x, two.y, two.mass, two.fuel, two.px, two.py, two.rx, two.ry)
        if tuple(one) != words or not ref.integers(words):
            for field, x, y in zip(ref.Body._fields, one, words, strict=True):
                match(f"{name}.{field}", x, y)
        match(f"{name}.kinetic", one.kinetic(), two.kinetic())

    # Read both stored copies. An adapter that only inspects b.em can overlook
    # disagreements in the private negative sector until hashing.
    sectors = ((1, b._positive, b.plus), (-1, b._negative, b.minus))
    columns = tuple(zip(*(s[:7] for s in a.cells), strict=True))
    for sign, inner, walk in sectors:
        em = inner.em
        match(
            f"{sign} EM header",
            (RULE, a.w, a.h, a.tick),
            (em.ruleset, em.width, em.height, em.tick),
        )
        for key, col in zip(("ex", "ey", "bz", "pos", "neg", "px", "py"), columns, strict=True):
            grid = getattr(em, key)
            match(f"{sign} {key} rows", a.h, len(grid))
            for row, values in enumerate(grid):
                want = col[row * a.w : (row + 1) * a.w]
                if want != tuple(values) or not all(type(x) is int for x in values):
                    match(f"{key} width", a.w, len(values))
                    for x, val in enumerate(values):
                        match(f"{sign} {key}[{row}][{x}]", want[x], val)
        match(
            f"{sign} walk header",
            (sign, a.tick, 0, a.n0, a.w, a.h),
            (walk.charge, walk.t, walk.mixes, walk.n0, walk.links.width, walk.links.height),
        )
        match(f"{sign} total weight", a.n0, walk.weight())
        match(f"{sign} support", sum(c.walk(sign) != ref.EMPTY for c in a.cells), len(walk.cells))
        for i, c in enumerate(a.cells):
            y, x = divmod(i, a.w)
            actual = walk.cells.get((x, y), ref.EMPTY)
            if c.walk(sign) != actual:
                for d, z, observed in zip("ENWS", c.walk(sign), actual, strict=True):
                    match(f"{sign} ({x},{y}) {d}", z, observed)
            if (c.ax, c.ay) != (walk.links.ax[y][x], walk.links.ay[y][x]):
                raise Difference(f"{sign} links ({x},{y})")
    expected, actual_books = ref.account(a), read_books(b)
    for label, left, right in zip(ref.Books._fields, expected, actual_books, strict=True):
        match(f"account {label}", left, right)
    match("conservation", a.origin, expected.total)
    em_hash = encode_em(a)
    raw = {}
    for sign, inner, _ in sectors:
        match(f"{sign} EM root", em_hash, inner.em.state_root())
        raw[sign] = encode_walk(a, sign, em_hash)
        match(f"{sign} v0.1 root", raw[sign], inner.state_root())
    root = a.root(lambda world, sign: raw[sign])
    match("v0.4 root", root, b.state_root())
    return root


def witness(case: Case, a: ref.World, before: ref.World | None) -> None:
    """Predictions independent of the other implementation."""
    tag, t = a.bodies[0], a.tick
    if case.label in ("H+", "H-", "H0", "L+", "L-"):
        match("YA totals", (A + 1089 * F, 4 * K, 0), a.origin)
        light = case.mass == 4 * K
        s = case.select
        if not s or t <= 3:
            match("no launch", True, all(c.ex == c.ey == c.b == 0 for c in a.cells))
            match("rest", ref.Body(16, 16, case.mass, A), tag)
        else:
            momentum = (8 if light and t >= 5 else 4) * K
            x, rx = (16 + t - 3, -4 * K) if light else (16, 4 * K * (t - 3))
            fuel = A - (G // case.mass) * momentum**2
            match("trajectory", ref.Body(x, 16, case.mass, fuel, momentum, 0, rx, 0), tag)
            match("selector history", s if light and t >= 5 else -s, a.select)
            for d in range(11):
                if t <= 6 + d:
                    north = (
                        -s * (d + (1 if light else 5)) * (K // 4 ** (d + 2)) if t == 6 + d else 0
                    )
                    match(f"north d={d}", north, a.cells[(16 + d) * 33 + 17].b)
                    match(f"south d={d}", -north, a.cells[(15 - d) * 33 + 17].b)
    elif case.label == "E1" and t == 1:
        for i, c in enumerate(a.cells):
            match("E1 plasma", (5, 0, 0, 1, 1, 2 * M, M // 2), c[:7])
            match(
                "E1 recoil",
                ref.Body(i % 4, i // 4, G, F + 9 * M * D - 64, 8, 0, 8, 0),
                a.bodies[i + 1],
            )
    elif case.label.startswith("brake/") and t in (1, 2):
        match("brake", (4 * case.k, 0) if t == 1 else (0, case.fuel), (tag.px, tag.fuel))
    elif case.label.startswith("crowd/") and t == 2 and before is not None:
        x, y = case.site
        dest = ((x + 1) % a.w, y)
        ids = [j for j, g in enumerate(before.bodies) if j and (g.x, g.y) == dest]
        match("shared site", 2, len(ids))
        changes = tuple(a.bodies[j].px - before.bodies[j].px for j in ids)
        match("lowest ID impulse", (G, 0), changes)


def run_case(case: Case) -> tuple[bytes, ...]:
    result = []
    previous = None
    for t, phase in enumerate((None, *case.times)):
        try:
            if t == 0:
                a, b = case.independent(), case.production()
            else:
                previous = a
                a, b = a.step(phase), b.step(phase)
            match("tick", t, a.tick)
            result.append(compare(a, b))
            witness(case, a, previous)
        except Exception as exc:
            raise Difference(f"{case.label} t={t} {type(exc).__name__}: {exc}") from exc
    return tuple(result)


def digest(roots: list[bytes]) -> str:
    return hashlib.sha256(b"".join(roots)).hexdigest()


def main() -> None:
    verify_pins()
    print("ZB-1 registration SHA-256", REG_SHA)
    print("Base", BASE, "| source pins OK")
    ya: list[bytes] = []
    random_roots: list[bytes] = []
    starts = set()
    sites = turns = histories = steps_done = 0
    for case in registered():
        roots = run_case(case)
        histories += 1
        steps_done += len(roots) - 1
        ya.extend(roots)
        sites += case.w * case.h * len(roots)
        if case.select:
            turns += len(roots)
    match("turn snapshots", 68, turns)
    match("YA snapshots", 87, len(ya))
    match("YA fixture", YA_SHA, digest(ya))
    print("YA-1: 4 turns / 64 steps / 68 snapshots; incl. H0 and E1: 6 / 81 / 87")
    print("YA-1 SHA-256", digest(ya))
    for family, lo, hi, steps in (
        ("vacuum", 0, 64, 4),
        ("plasma", 64, 128, 4),
        ("ties", 128, 192, 1),
        ("brake", 192, 224, 4),
        ("crowd", 224, 256, 2),
    ):
        group: list[bytes] = []
        for i in range(lo, hi):
            case = seeded(i)
            match("family", f"{family}/{i}", case.label)
            roots = run_case(case)
            match("depth", steps + 1, len(roots))
            histories += 1
            steps_done += len(roots) - 1
            starts.add(roots[0])
            group.extend(roots)
            sites += case.w * case.h * len(roots)
        random_roots.extend(group)
        print(f"{family} {hi - lo} / {(hi - lo) * steps} / {len(group)} SHA-256 {digest(group)}")
    match("unique seeded genesis", 256, len(starts))
    match("seeded snapshots", 1024, len(random_roots))
    snapshots = len(ya) + len(random_roots)
    match("coverage", (262, 849, 1111), (histories, steps_done, snapshots))
    print("Seeded: 256 / 768 / 1024 SHA-256", digest(random_roots))
    print("All roots SHA-256", digest(ya + random_roots))
    print(
        f"site-snapshots {sites} | EM values {7 * sites} | Gaussian channels {8 * sites} | bodies {sites + snapshots}"
    )
    print(
        f"PASS ZB-1 | {histories} histories | {steps_done} transitions | {snapshots} snapshots | 0 differences | 0 rejected"
    )


if __name__ == "__main__":
    main()
