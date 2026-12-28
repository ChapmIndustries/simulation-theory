"""MB. Replay XB-11 with the contract module as an opaque second engine."""
import argparse
from concurrent.futures import ProcessPoolExecutor, as_completed
from dataclasses import dataclass, fields
from hashlib import sha256
from pathlib import Path

import numpy as np

from impl import walker_magnetized_plasma_ref as ref
from simtheory.contracts import walker_magnetized_plasma as api


FREEZE = "2d2e730129d36d393717b766712454e0e8e95be22dd9ebe6e7ff5f33dc0c2482"
REG = "d08516d7aeee6962c3eca14e2bd6687afeb1958042154f2b221edea46694d81e"
# LA record 009. Used only after both final records have been hashed.
TARGET = {
    "C0": "35167337d6ad78e1ffceafb73ad565ab67cae0cd2729aa1c801e41371721b8f4",
    "C3": "801ca5830e7418df4958b4d9cfb7fc68c6e61e15d6a61ec25e25252bc4712311",
    "C5": "e2c2e00ee3a904a8772ffdd42925044a658a99e6519c4120e387d19016a555a6",
    "O0": "848eec5347dfeae3384071b4e396aa809e166cb976588efd03ae1e4325bb12c6",
    "O1": "eb9be97b88385468cc52b2ddb1ad4506f1a114a3e73929fa5108970c03d24ebb",
    "S88": "fd0ab25bfa1fa6080f27f5a855835d847b899c1b1c75384745f66902080a3d6c",
    "S84": "483b29fba312146e694b90ea0e5f1441fe78a3915603eb081f25cb816bba1755",
    "S48": "9d2209be4693ae54f3019f8c06049a43f0d587baca592d078fbae2e047168a7e",
    "S44": "20ff47c3cdc54dc9c841d7bfe6978ecc0bb3f9936fad7654d2e1d92c53576fc8",
    "P": "e95d3f35823eff8a0b79a5b1a34dcd071b5ec89f624d09d6023d69f5c3913e34",
}
# KA registration, lines 38-62, in increasing x. No numerical preparation.
LAUNCH = (
    (30, -116, -106, -12, -40, -19, -25, 46),
    (480, -1343, -972, 78, -382, -149, -411, 483),
    (3623, -8950, -5227, 1485, -2333, -677, -3473, 2751),
    (17927, -43020, -20433, 10486, -10945, -2685, -20433, 10486),
    (68330, -170669, -64662, 51536, -45111, -10486, -97589, 27955),
    (211129, -602118, -172533, 206235, -176851, -43020, -413896, 35128),
    (421125, -1714497, -328960, 617332, -603990, -170669, -1441530, -156491),
    (49858, -3440939, -307879, 1146106, -1603586, -602118, -3736873, -1146106),
    (-2587970, -3664153, 112580, 597704, -2713337, -1714497, -6245446, -3231285),
    (-6979546, 630679, 177346, -1691880, -1240436, -3440939, -5004549, -3490015),
    (-5979467, 6159990, -170731, -820582, 4729845, -3664153, 311969, 1985924),
    (2343276, 5870992, 2152101, 6159990, 7923063, 630679, 2152101, 6159990),
    (10320740, 1932363, 2869416, -828682, 1675264, 6159990, -1624047, 11676862),
    (3566753, -277978, 4861754, 9382971, -8279512, 5870992, 2128980, -6650197),
    (623856, -509490, 8185, 1090626, -3926773, 1932363, 521821, -1303381),
    (-216609, -251602, -771665, 136963, -1557803, -277978, 247315, -136963),
    (-182781, -85389, -462855, 54186, -349930, -509490, 2044, 138382),
    (-72235, -24280, -164814, 39034, -37523, -251602, -44055, 81725),
    (-21986, -6494, -44605, 18277, 4901, -85389, -26023, 26585),
    (-6055, -1801, -10351, 6494, 3804, -24280, -10351, 6494),
    (-1430, -490, -1917, 1746, 1097, -5543, -3094, 1095),
    (-257, -116, -245, 323, 170, -901, -651, 83),
    (-30, -15, -16, 32, 10, -84, -79, -6),
)


@dataclass(frozen=True)
class Job:
    key: str
    box: ref.Box
    steps: int
    x: int = 0
    y: int = 0
    ports: tuple = (1, -1, 1, 1)
    imaginary: tuple = (0, 0, 0, 0)

    def launch(self):
        n = self.box.n
        mid = n//2
        a = np.zeros((n//self.box.repeat, n, 4, 2), dtype=object)
        if self.key in ("O0", "O1"):
            first = self.key == "O0"
            x, y = (-2, -2) if first else (1, 0)
            w = [1, 3, 4, 3, 1]
            for i in range(-2, 3):
                for j in range(-2, 3):
                    ports = ((2+i, 1-j, -1+i+j, 3-i) if first else
                             (1+j, 2-i+j, 3+j, -2+i))
                    a[mid+y+j, mid+x+i, :, 0] = [
                        p*w[i+2]*w[j+2] for p in ports]
        elif self.key == "P":
            a[0, mid, :, 0] = (0, 1, 0, -1)
        elif self.key in TARGET:
            a[0, mid-11:mid+12] = np.array(LAUNCH, object).reshape(23, 4, 2)
        else:
            v = a[0 if self.box.axial else mid+self.y, mid+self.x]
            v[:, 0], v[:, 1] = self.ports, self.imaginary
        return a


def schedule():
    for width in (0, 3, 5):
        yield Job(f"C{width}", ref.Box(1120, True, 23, width, 4, 0), 512)
    for i in range(2):
        yield Job(f"O{i}", ref.Box(128, False, 0, 3, 4, 4), 48)
    for a in (8, 4):
        for m in (8, 4):
            yield Job(f"S{a}{m}", ref.Box(1120, True, -560, 1120, a, m), 192)
    yield Job("P", ref.Box(1120, True, -560, 1120, 4, 4), 192)


def probes():
    north, south = (1, -1, 1, 1), (1, 1, 1, -1)
    east, west = (-1, 1, 1, 1), (1, 1, -1, 1)
    for i, x in enumerate((-8, -7, -6, 5, 6, 7)):
        yield Job(f"edge{i}", ref.Box(16, True, -8, 16, 8, 4),
                  4, x=x, ports=west if x < 0 else east)
    for diagonal in (False, True):
        prefix = "diag" if diagonal else "row"
        for label, start, width, a, m, ports in (
            ("empty", 0, 0, 4, 8, north), ("single", 0, 1, 4, 4, north),
            ("cold", 0, 3, 8, 0, east), ("north", 0, 3, 4, 4, north),
            ("south", 0, 3, 4, 4, south), ("seam", -8, 16, 8, 8, west),
        ):
            x = -8 if label == "seam" else 0
            yield Job(prefix+"-"+label, ref.Box(16, not diagonal, start, width, a, m),
                      5, x=x, ports=ports)
        yield Job(prefix+"-complex", ref.Box(16, not diagonal, -8, 16, 4, 8),
                  10, x=1, ports=(2, 0, -1, 1), imaginary=(0, 1, 2, -3))


def oracle(job):
    b = job.box
    g = api.Grid(b.n, b.inv_u, b.m, b.start, b.width, not b.axial)
    inp = np.zeros((4, b.n//b.repeat, b.n, 8), dtype=object)
    inp[..., ::4] = job.launch().transpose(2, 0, 1, 3)
    return g, api.start(g, inp)


def first(v):
    return np.moveaxis(v, 2, 0)


def record(r):
    return dict(t=r.tick, d=r.d, den=r.D, psi=first(r.psi), rho=r.rho,
                beta=r.beta, j=first(r.j), links=first(r.links), k=r.k,
                e=first(r.e), b=r.b, a=first(r.a), p=first(r.p),
                charge=r.c, support=r.support, total=r.initial)


def terminal(items):
    # XB-11 run note 205-208, XB-10b run note 177-180.
    h = sha256()
    for v in items:
        chunk = bytearray()
        for x in np.asarray(v, dtype=object).flat:
            value = int(x)
            size = (value.bit_length()+8)//8
            chunk.extend(size.to_bytes(2, "little"))
            chunk.extend(value.to_bytes(size, "little", signed=True))
        h.update(chunk)
    return h.hexdigest()


def integers(v):
    x = np.asarray(v)
    if x.dtype.kind == "O":
        if any(type(a) is not int and not isinstance(a, np.integer) for a in x.flat):
            raise TypeError("noninteger coefficient")
    elif x.dtype.kind not in "iub":
        raise TypeError("noninteger dtype")
    return x


@dataclass
class Tally:
    state: int = 0
    grid: int = 0
    energy: int = 0
    diffs: int = 0
    first_diff: str = ""

    def compare(self, t, group, name, a, b):
        x, y = integers(a), integers(b)
        if x.shape != y.shape:
            raise ValueError(f"{t} {name} shapes {x.shape} {y.shape}")
        # Avoid promotion of mixed uint64 and int64 to float64.
        if x.dtype.kind != y.dtype.kind:
            x, y = x.astype(object), y.astype(object)
        setattr(self, group, getattr(self, group)+x.size)
        bad = np.not_equal(x, y)
        n = np.count_nonzero(bad)
        self.diffs += n
        if n and not self.first_diff:
            idx = tuple(map(int, np.argwhere(bad)[0]))
            self.first_diff = (f"{t} {group}.{name}{idx} "
                               f"reference={x[idx]} oracle={y[idx]}")


def geometry(b):
    if b.start+b.width > b.n//2:
        raise ValueError("oracle requires a nonwrapping interval")
    y, x = np.indices((b.n//b.repeat, b.n)) - b.n//2
    layer = x if b.axial else (x+y+b.n//2) % b.n - b.n//2
    ion = ((layer >= b.start) & (layer < b.start+b.width))
    guard = (x < -b.n//2+2) | (x >= b.n//2-2)
    if not b.axial:
        for axis in (y, layer):
            guard |= (axis < -b.n//2+2) | (axis >= b.n//2-2)
    return ion, guard


def touched(r, guard):
    for v in (r.psi, r.rho, r.beta, r.j, r.e, r.b, r.a, r.p, r.c):
        if (v[guard] != 0).any():
            return True
    return bool((r.links[guard] != r.bias[guard]).any())


def compare_slice(tally, r, g, s, ion):
    b = r.box
    params = dict(n=b.n, density=b.inv_u, guide=b.m, first=b.start,
                  length=b.width, diagonal=not b.axial, bias=first(r.bias),
                  ion=ion, active=first(r.active), paired=r.active.all(axis=2))
    if set(params) != set(vars(g)):
        raise ValueError("unmapped grid field")
    for key, v in dict(params, factor=b.f, copies=b.repeat).items():
        tally.compare(r.tick, "grid", key, v, getattr(g, key))
    left = record(r)
    if tuple(left) != tuple(f.name for f in fields(s)) or set(left) != set(vars(s)):
        raise ValueError("unmapped state field or different declaration order")
    for key, v in left.items():
        tally.compare(r.tick, "state", key, v, getattr(s, key))
    accounts = r.accounts()
    values = api.balances(g, s)
    for key, value in zip(("walk", "support", "field", "square", "stagger"),
                          values, strict=True):
        tally.compare(r.tick, "energy", key, accounts[key], value)
    tally.compare(r.tick, "energy", "plasma", accounts["plasma"], values[3]+values[4])
    tally.compare(r.tick, "energy", "total", accounts["total"], sum(values))


def replay(job):
    tally = Tally()
    r = ref.Slice.prepare(job.box, job.launch())
    g, s = oracle(job)
    ion, guard = geometry(job.box)
    hit, switches = None, 0
    for tick in range(job.steps+1):
        if tick:
            old = r.links
            r = r.step()
            s = api.step(g, s)
            switches += np.count_nonzero(r.links != old)
        compare_slice(tally, r, g, s, ion)
        if hit is None and touched(r, guard):
            hit = tick
    a = terminal(record(r).values())
    b = terminal(getattr(s, field.name) for field in fields(s))
    target = TARGET.get(job.key)
    hashes_ok = a == b and (target is None or a == target)
    good = not tally.diffs and hashes_ok and (target is None or hit is None)
    line = (f"{job.key} steps={job.steps} slices={job.steps+1} "
            f"state={tally.state} energy={tally.energy} grid={tally.grid} "
            f"diffs={tally.diffs} switches={switches} guard_first={hit} "
            f"ref={a} api={b} LA={a == target if target else '-'}")
    return good, line + (f" first={tally.first_diff}" if tally.diffs else ""), tally


def safe_replay(job):
    try:
        return replay(job)
    except Exception as exc:
        return False, f"{job.key} incomplete {type(exc).__name__} {exc}", Tally()


def run(jobs, workers):
    good = True
    stats = []
    with ProcessPoolExecutor(max_workers=workers) as pool:
        pending = [pool.submit(safe_replay, job) for job in jobs]
        for future in as_completed(pending):
            ok, line, tally = future.result()
            print(line, flush=True)
            good &= ok
            stats.append(tally)
    print("complete" if good else "FAIL/INCOMPLETE", len(stats), "jobs",
          *(f"{name}={sum(getattr(s, name) for s in stats)}"
            for name in ("state", "energy", "grid", "diffs")), flush=True)
    return good


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--workers", type=int, default=1)
    parser.add_argument("--part", choices=("jobs", "probes", "all"), default="all")
    args = parser.parse_args()
    root = Path(__file__).resolve().parents[1]
    registration = root/"runs/2026-12-28_walker_magnetized_plasma_cleanroom_REGISTRATION.md"
    for path, pin in ((registration, REG), (Path(ref.__file__), FREEZE)):
        digest = sha256(path.read_bytes()).hexdigest()
        print(digest, path.name, flush=True)
        if digest != pin:
            raise ValueError("freeze mismatch")
    good = True
    if args.part != "probes":
        good &= run(schedule(), args.workers)
    if args.part != "jobs":
        good &= run(probes(), args.workers)
    return 0 if good else 1


if __name__ == "__main__":
    raise SystemExit(main())
