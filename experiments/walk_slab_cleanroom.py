"""KD exact differential run. From project root with PYTHONPATH=src:."""
from __future__ import annotations

import hashlib
import random
from concurrent.futures import ProcessPoolExecutor
from dataclasses import dataclass, field
from pathlib import Path
from typing import NamedTuple

from experiments import walk_slab as xb
from impl import walk_slab_ref as ref
from simtheory.contracts import walk_slab as law

ROOT = Path(__file__).resolve().parents[1]
PLAN = ROOT / "runs/2026-12-28_walk_slab_cleanroom_REGISTRATION.md"
PIN = "86bbbed6273b27035cb739711dd4e221c2b01eea462db6ff5c9e96ee15d07bee"
SEED = 0x4B44584210
BANDS = ((0, 0), (1, 1), (2, 8), (9, 32), (33, 128), (129, 256),
         (257, 1024), (1025, 4096), (4096, 4096), (1, 16), (1, 512), (4097, 65536))
PROBES = ((8, 0, 1, 4, 1, 2), (8, 0, 1, 5, 4, 0),
          (8, 2, 1, 5, 1, 4), (8, 0, 1, 5, 1, 5))


def freeze(plan=PLAN):
    raw = plan.read_bytes()
    if hashlib.sha256(raw).hexdigest() != PIN:
        raise ValueError("KD plan changed")
    pins = [line.split() for line in raw.decode().splitlines() if line.startswith("- ")]
    if len(pins) != 5:
        raise ValueError("incomplete pin set")
    for _, path, expected in pins:
        if hashlib.sha256((ROOT / path).read_bytes()).hexdigest() != expected:
            raise ValueError(f"pin mismatch {path}")
    if law.RULE != ref.LAW or law.HEIGHT != 32 or law.MASS != ref.M:
        raise ValueError("law constants")
    xb.freeze()


class Case(NamedTuple):
    name: str
    args: tuple[int, ...]
    ticks: int

    def record(self):
        return line(self.name, *self.args, self.ticks)


def line(*values):
    return (" ".join(map(str, values)) + "\n").encode("ascii")


def population():
    main = [(p, length, 4096, 640) for p in (20, 16, 10, 8) for length in (0, 3, 5, 7)]
    main += [(16, 7, 0, 640), (16, 0, 224, 320), (16, 7, 224, 320)]
    for j, (p, length, fuel, t) in enumerate(main):
        yield Case(f"X{j:02}", (p, length, fuel, 1320, 650, 670), t)
    rng = random.Random(SEED)
    draw = rng.randint
    for block in range(12):
        periods = list(range(4, 65, 2))
        rng.shuffle(periods)
        for offset, p in enumerate(periods):
            i = 31*block + offset
            w = draw(5, 48)
            o = draw(0, w-2)
            match i % 4:
                case 0:
                    a, length = draw(0, w-1), 0
                case 1:
                    a = draw(0, o)
                    length = o-a+1
                case 2:
                    a = o+1
                    length = draw(1, w-a)
                case 3:
                    j = draw(0, w-3)
                    a = j if j < o else j+2
                    length = draw(1, (o if a < o else w)-a)
            fuel = draw(*BANDS[(i//4) % 12])
            yield Case(f"R{i:03}", (p, length, fuel, w, o, a), draw(2*p, 2*p+2*w))


@dataclass
class Result:
    name: str
    states: int = 0
    cells: int = 0
    holds: int = 0
    resumes: int = 0
    terminal: str = "-"
    accounts: str = "-"
    diffs: list[str] = field(default_factory=list)

    def compare(self, tick, key, left, right):
        if type(left) is not type(right) or left != right:
            self.diffs.append(f"{self.name} {tick} {key} ref={left!r} repo={right!r}")

    def plane(self, tick, name, a, b):
        if type(a) is not type(b):
            self.compare(tick, name+".type", type(a).__name__, type(b).__name__)
        self.compare(tick, name+".length", len(a), len(b))
        if a != b:
            for i in range(max(len(a), len(b))):
                self.compare(tick, f"{name}[{i}]", a[i] if i < len(a) else None,
                             b[i] if i < len(b) else None)


def compare_state(r, tick, c, a, s):
    """Return the four reference accounts after raw value comparisons."""
    headers = ("tick", "phase", "x", "y", "K", "D")
    right = (s.tick, s.phase, s.x, s.y, s.k, s.d)
    for label, u, v in zip(headers, (*a.header(c), a.D), right, strict=True):
        r.compare(tick, label, u, v)
    for label, u, v in (("X", a.X, s.ex), ("Y", a.Y, s.ey), ("B", a.B, s.b), ("p", a.p, s.p)):
        r.plane(tick, label, u, v)
    book = ref.energy(c, a)
    left = book.onboard, book.field, book.kinetic, book.stagger
    right = law.accounts(s)
    for label, u, v in zip(("onboard", "field", "kinetic", "stagger"), left, right, strict=True):
        r.compare(tick, label, u, v)
    r.compare(tick, "total", book.total, sum(right))
    expected = 4 * (16**tick) * c.fuel
    for side, value in (("ref", book.total), ("repo", sum(right))):
        if value != expected:
            r.diffs.append(f"{r.name} {tick} {side}.total={value} expected={expected}")
    lh, rh = 0, 0
    for i in range(c.width):
        u = ref.local_h(c, a, i)
        v = law._site_energy(s.ex[i], s.ey[i], s.ey[(i+1) % c.width], s.b[i], s.p[i])
        if u != v:
            r.compare(tick, f"H[{i}]", u, v)
        lh += u
        rh += v
    for side, value in (("ref", lh+left[0]), ("repo", rh+right[0])):
        if value != expected:
            r.diffs.append(f"{r.name} {tick} {side}.sites+K={value} expected={expected}")
    r.states += 1
    r.cells += c.width
    return left


def run_case(job):
    r = Result(job.name)
    tick, stage = 0, "setup"
    acc = hashlib.sha256()
    try:
        c, g = ref.Settings(*job.args), law.Setup(*job.args)
        r.compare(0, "settings", c.record(), tuple(vars(g).values()))
        a, s = ref.genesis(c), law.initial(g)
        held = False
        for tick in range(job.ticks+1):
            if tick:
                old_phase = a.m
                stage = "ref.step"
                a = ref.step(c, a)
                stage = "repo.step"
                s = law.step(g, s)
                r.holds += a.m == old_phase
                r.resumes += held and a.m != old_phase
                held = a.m == old_phase
            stage = "compare"
            accounts = compare_state(r, tick, c, a, s)
            acc.update(line(tick, *accounts))
        stage = "fingerprint"
        r.terminal = hashlib.sha256(a.records(c)).hexdigest()
        r.compare(tick, "fingerprint", r.terminal, xb.digest(g, s))
        r.accounts = acc.hexdigest()
    except Exception as exc:
        r.diffs.append(f"{job.name} {tick} {stage} {exc!r} unavailable={r.states}..{job.ticks}")
    return r


def domain():
    for args in PROBES:
        verdicts = []
        for constructor in (ref.Settings, law.Setup):
            try:
                constructor(*args)
                verdicts.append("accept")
            except ValueError as exc:
                verdicts.append(f"reject({exc})")
        yield args, *verdicts


def main():
    print("KD registration SHA-256", PIN, flush=True)
    try:
        freeze()
        cases = list(population())
        if len(cases) != 391 or len(set(cases)) != 391:
            raise ValueError("case count")
        print("population SHA-256", hashlib.sha256(b"".join(c.record() for c in cases)).hexdigest(), flush=True)
        with ProcessPoolExecutor(max_workers=6) as pool:
            results = list(pool.map(run_case, cases))
        failures = []
        for job, r in zip(cases, results, strict=True):
            failures.extend(r.diffs)
            if (job.name != r.name or r.states != job.ticks+1 or
                    r.cells != (job.ticks+1)*job.args[3] or "-" in (r.terminal, r.accounts)):
                failures.append(f"{job.name} incomplete")
        print("id states holds resumptions final_sha256 account_history_sha256")
        for r in results[:19]:
            print(r.name, r.states, r.holds, r.resumes, r.terminal, r.accounts)
        for group, jobs, rows in (("XB-10", cases[:19], results[:19]), ("seeded", cases[19:], results[19:]),
                                  ("all", cases, results)):
            summary = hashlib.sha256()
            for r in rows:
                summary.update(line(r.name, r.states, r.holds, r.resumes, r.terminal, r.accounts))
            print(group, "cases", len(rows), "ticks", sum(j.ticks for j in jobs),
                  "states", sum(r.states for r in rows), "sites", sum(r.cells for r in rows),
                  "holds", sum(r.holds for r in rows), "resumptions", sum(r.resumes for r in rows),
                  "summary_sha256", summary.hexdigest())
        for args, left, right in domain():
            print("unscored setup", args, "ref", left, "repo", right)
        print("differences", len(failures), "first", failures[0] if failures else "none")
        for failure in failures:
            print("DIFF", failure)
        print("KD", "FAIL" if failures else "PASS")
        return int(bool(failures))
    except Exception as exc:
        print("KD FAIL", repr(exc))
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
