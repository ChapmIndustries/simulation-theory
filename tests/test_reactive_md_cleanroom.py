"""OB. Run with pytest -q -s. See the run note for the lossless diff stream.

Only the test observer imports production. It supplies the demo start and
the meaning of "bond", both absent from the v0.1 text. The frozen reference
has no dependency on production or on the observer.
"""
import argparse
import base64
import json
import lzma
from collections import Counter, defaultdict
from dataclasses import dataclass, replace
from decimal import ROUND_HALF_EVEN, Context, Decimal, localcontext
from fractions import Fraction
from hashlib import sha256
from importlib.util import module_from_spec, spec_from_file_location
from io import BytesIO
from math import isqrt
from pathlib import Path
from random import Random
from struct import pack, unpack
from textwrap import wrap

import numpy as np
import pytest

from experiments import reactive_md_water as demo
from impl import reactive_md_ref as R
from simtheory.contracts import reactive_md as prod

REF_SHA = "5a639f51c306a649c8303f07febe614c5bf43c9783fba8c21dd619146f6ab819"
WATER_ROOT = "935fddacf4f702bc8e595ee8f8552d70c043b1048830d22ef26100f1328893d3"
COLUMNS = ("VR", "VA", "dVR", "dVA", "W", "dW")
ON = tuple(int(Fraction(row[3])**2 * R.U) for row in R.SPEC)
TICKS = 128
CASES = (*range(96), "water")
BEGIN, END = "BEGIN OB DELTAS 1", "END OB DELTAS 1"


def seeded(seed):
    """Generator fixed before inspection. Positions are in milliangstroms before jitter."""
    rng = Random(seed)
    L = 24 * R.U
    e = (0,) * 10 if seed < 48 else (0, 1, 1, 0, 0, 1, 0, 1, 1, 0)
    xyz = [(-480, 0, 0), (475, 0, 0), (1950, 50, 0), (3070, -50, 100),
           (6050, 5800, 6020), (6890, 5820, 6010), (7130, 6900, 6000),
           (11900, 11900, 11700), (13200, 11850, 11600), (23999, 16000, 4000)]
    X, P = [], []
    for i, point in enumerate(xyz):
        X.append(tuple((v * R.U // 1000 + rng.randint(-40000, 40000)) % L
                       for v in point))
        P.append(tuple(R.MASS[e[i]] * rng.randint(-14000, 14000) + rng.randint(-512, 512)
                       for _ in range(3)))
    X[-1] = (L-10, *X[-1][1:])
    P[-1] = (1548, -516, -2580)
    return R.Frame(L, e, tuple(X), tuple(P))


def derived_engine():
    """Post-freeze diagnostic only. Change the three width inputs in a fresh module."""
    spec = spec_from_file_location("ob_diagnostic", R.__file__)
    alternative = module_from_spec(spec)
    spec.loader.exec_module(alternative)
    with localcontext(Context(prec=40, rounding=ROUND_HALF_EVEN)):
        h, o = Decimal("1.00794"), Decimal("15.9994")
        pi = Decimal("3.14159265358979323846264338327950288")
        # cm^-1 -> inverse seconds, kg and joules -> inverse metres, then inverse A
        factor = 2 * pi * Decimal("2.99792458e10") * Decimal("1e-10")
        ratio = Decimal("1.66053906660e-27") / (2 * Decimal("1.602176634e-19"))
        rows = []
        for row, mu, wn in zip(R.SPEC, (h/2, h*o/(h+o), o/2),
                               ("4401.21", "3737.76", "1580.19"), strict=True):
            a = factor * Decimal(wn) * (ratio * mu / Decimal(row[0])).sqrt()
            rows.append((*row[:2], str(a), *row[3:]))
        alternative.SPEC = tuple(rows)
    return alternative


def from_prod(s):
    assert int(s.ruleset) == R.RULE
    assert s.X.dtype == s.P.dtype == np.int64 and s.species.dtype == np.int8
    f = R.Frame(int(s.box), tuple(s.species.tolist()), tuple(map(tuple, s.X.tolist())),
                tuple(map(tuple, s.P.tolist())), int(s.tick))
    assert tuple(s._mass[:, 0].tolist()) == tuple(R.MASS[k] for k in f.e)
    return f


def to_prod(f):
    return prod.ChemState(f.L, np.array(f.e, dtype=np.int8), np.array(f.X, dtype=np.int64),
                          np.array(f.P, dtype=np.int64), f.tick)


def encoded(f):
    return (pack("<4Q", R.RULE, f.L, f.tick, len(f.e)) + bytes(f.e)
            + b"".join(pack("<3q", *row) for field in (f.X, f.P) for row in field))


def momentum(f):
    return tuple(map(sum, zip(*f.P)))


@dataclass(frozen=True)
class View:
    f: R.Frame
    root: str
    graph: tuple
    counts: dict
    interactions: tuple


def observe(f, force):
    """Independent DFS and integer predicate on reference data, agreed after freeze."""
    edges = force.edges
    z = [0] * len(f.e)
    for p in edges:
        z[p.i] += p.units * p.w
        z[p.j] += p.units * p.w
    adj = [set() for _ in f.e]
    for p in edges:
        if p.sigma >= ON[p.kind]:
            continue
        a, b = (R.order(z[i] - p.units * p.w - R.Q * f.e[i])[0] for i in (p.i, p.j))
        if a*b // R.Q > R.Q//2:
            adj[p.i].add(p.j)
            adj[p.j].add(p.i)
    counts = Counter()
    seen = set()
    for i in range(len(adj)):
        if i in seen:
            continue
        todo, atoms = [i], [0, 0]
        while todo:
            j = todo.pop()
            if j not in seen:
                seen.add(j)
                atoms[f.e[j]] += 1
                todo.extend(adj[j] - seen)
        key = "".join(el + (str(n) if n > 1 else "") for el, n in zip("HO", atoms) if n)
        counts["OH" if key == "HO" else key] += 1
    graph = tuple(sorted((i, j) for i, a in enumerate(adj) for j in a if j > i))
    kinds = Counter(p.kind for p in edges)
    return View(f, f.root().hex(), graph, dict(sorted(counts.items())), tuple(kinds[k] for k in range(3)))


def repository_view(s):
    f = from_prod(s)
    force = s.forces()  # Always current X, including after inverse updates.
    graph = tuple(sorted(prod.bonds(s, force)))
    counts = dict(sorted(prod.census(s, force).items()))
    kinds = Counter(f.e[i] + f.e[j] for i, j in zip(force.pairs_i.tolist(), force.pairs_j.tolist()))
    return View(f, s.state_root().hex(), graph, counts, tuple(kinds[k] for k in range(3)))


def changes(left, right):
    """Yield field, index, component, left and right. Do not use root equality as a proxy."""
    a, b = left.f, right.f
    for name, v, w in (("L", a.L, b.L), ("tick", a.tick, b.tick), ("N", len(a.e), len(b.e))):
        if v != w:
            yield name, None, None, v, w
    for i, (v, w) in enumerate(zip(a.e, b.e, strict=True)):
        if v != w:
            yield "e", i, None, v, w
    for name, u, v in (("X", a.X, b.X), ("P", a.P, b.P)):
        for i, (x, y) in enumerate(zip(u, v, strict=True)):
            for axis in range(3):
                if x[axis] != y[axis]:
                    yield name, i, axis, x[axis], y[axis]
    if left.root != right.root:
        yield "root", None, None, left.root, right.root
    for ij in sorted(set(left.graph) ^ set(right.graph)):
        yield "bond", *ij, int(ij in left.graph), int(ij in right.graph)
    for key in sorted(left.counts.keys() | right.counts.keys()):
        if left.counts.get(key) != right.counts.get(key):
            yield "census", key, None, left.counts.get(key), right.counts.get(key)
    for k, (x, y) in enumerate(zip(left.interactions, right.interactions, strict=True)):
        if x != y:
            yield "edges", k, None, x, y


def group(case):
    return "water" if case == "water" else "H" if case < 48 else "mix"


class Audit:
    def __init__(self, out=None):
        self.out = out
        self.digest = sha256()
        self.counters = defaultdict(Counter)
        self.first = {}
        self.rows = 0
        self.events = []

    def add(self, case, leg, t, field, index, axis, x, y):
        key = (case, leg, t, field, index, axis, x, y)
        line = (json.dumps(key, separators=(",", ":")) + "\n").encode()
        self.digest.update(line)
        if self.out is not None:
            self.out.write(line)
        self.rows += 1
        label = "tables" if leg == "T" else group(case) + leg
        self.counters[label][field] += 1
        self.first.setdefault((label, field), key)
        if field in ("bond", "census", "edges"):
            self.events.append(key)

    def visit(self, case, leg, a, b):
        label = group(case) + leg
        c = self.counters[label]
        c["views"] += 1
        different = encoded(a.f) != encoded(b.f)
        if different:
            c["states"] += 1
        fields = set()
        for row in changes(a, b):
            self.add(case, leg, a.f.tick, *row)
            fields.add(row[0])
        assert different == bool(fields & {"L", "tick", "N", "e", "X", "P"})
        c["census_views"] += int("census" in fields)
        c["bond_views"] += int("bond" in fields)

    def summary(self, label):
        print(label, "diffs", self.rows, self.digest.hexdigest())
        for key, counts in self.counters.items():
            print(label, key, dict(sorted(counts.items())))
        for (key, field), event in self.first.items():
            if key.endswith("F") and field in ("X", "P"):
                print("first", event)
        print(label, "observer events", len(self.events), self.events[:12])


def table_audit(audit, engine, record=None, read=None):
    for kind in range(3):
        rows = engine.table(kind)
        if read is None:
            native = prod.pair_tables(kind)
            assert set(native) == set(COLUMNS)
            assert all(len(col) == len(rows) and col.dtype == np.int64 for col in native.values())
        for j, key in enumerate(COLUMNS):
            values = [row[j] for row in rows]
            if read is None:
                column = native[key].tolist()
            else:
                offset = unpack(f"<{len(rows)}q", read.read(8 * len(rows)))
                column = [x + d for x, d in zip(values, offset, strict=True)]
            if record is not None:
                record.write(pack(f"<{len(rows)}q", *(y-x for x, y in zip(values, column, strict=True))))
            for k, (x, y) in enumerate(zip(values, column, strict=True)):
                if x != y:
                    audit.add(f"table{kind}", "T", k, key, None, None, x, y)


def write_series(record, series):
    # Delta of (repository - reference), in field/atom/axis/time order.
    for attr in ("X", "P"):
        for i in range(len(series[0][0].f.e)):
            for j in range(3):
                ds = [getattr(b.f, attr)[i][j] - getattr(a.f, attr)[i][j] for a, b in series]
                assert ds[0] == 0
                record.write(pack(f"<{TICKS}q", *(v-u for u, v in zip(ds, ds[1:]))))


def decode(path, out):
    """Expand the measured deltas without executing the production integrator."""
    raw = path.read_text(encoding="utf-8").split("\n" + BEGIN + "\n")[1].split("\n" + END)[0]
    src = BytesIO(lzma.decompress(base64.b64decode(raw)))
    audit = Audit(out)
    table_audit(audit, R, read=src)
    for case in CASES:
        if case == "water":
            L, n = unpack("<QQ", src.read(16))
            e = tuple(src.read(n))
            X, P = (tuple(unpack("<3q", src.read(24)) for _ in e) for _ in range(2))
            f = R.Frame(L, e, X, P)
            assert f.root().hex() == WATER_ROOT
        else:
            f = seeded(case)
        d = [[0, *unpack(f"<{TICKS}q", src.read(TICKS*8))] for _ in range(6*len(f.e))]
        for v in d:
            for t in range(1, TICKS+1):
                v[t] += v[t-1]
        series = []
        for t in range(TICKS+1):
            it = iter(row[t] for row in d)
            X, P = (tuple(tuple(x + next(it) for x in row) for row in fld) for fld in (f.X, f.P))
            b = replace(f, X=X, P=P)
            series.append((observe(f, R.evaluate(f)), observe(b, R.evaluate(b))))
            if t != TICKS:
                f = R.step(f)
        for a, b in series:
            audit.visit(case, "F", a, b)
        for a, b in reversed(series[:-1]):
            audit.visit(case, "R", a, b)
    assert src.read() == b""
    return audit


def write_water(record, f):
    record.write(pack("<QQ", f.L, len(f.e)) + bytes(f.e))
    for fld in (f.X, f.P):
        for row in fld:
            record.write(pack("<3q", *row))


def coverage(c, f, force, view, prior):
    for p in force.edges:
        c[f"pair{p.kind}"] += 1
        if 0 < p.w < R.Q:
            c[f"switch{p.kind}"] += 1
    c["cross_terms"] += sum(v != 0 for v in force.correction)
    if prior is not None:
        c["graph_changes"] += view.graph != prior.graph
        c["census_changes"] += view.counts != prior.counts
        c["wraps"] += sum(abs(a-b) > f.L//2 for row, other in zip(f.X, prior.f.X)
                          for a, b in zip(row, other))


def run_suite(record=None, out=None):
    assert sha256(Path(R.__file__).read_bytes()).hexdigest() == REF_SHA
    assert R.RULE == prod.RULESET_REACTIVE_MD_V01 and R.MASS == prod.MASS_INT
    assert R.OFF == prod.SIGMA_CUT
    primary, derived = Audit(out), Audit()
    alt = derived_engine()
    table_audit(primary, R, record)
    table_audit(derived, alt)
    print("table stage", primary.rows, derived.rows)
    counts, failures = Counter(), []
    affected = Counter()
    for case in CASES:
        try:
            if case == "water":
                native = demo.initial_state(1)
                f = from_prod(native)
                assert f.root().hex() == WATER_ROOT
                if record is not None:
                    write_water(record, f)
            else:
                f = seeded(case)
                native = to_prod(f)
            initial_e, initial_mom = f.e, momentum(f)
            g = alt.Frame(f.L, f.e, f.X, f.P)
            series = []
            bad = set()
            for t_index in range(2*TICKS+1):
                forward = t_index <= TICKS
                leg, t = ("F", t_index) if forward else ("R", 2*TICKS-t_index)
                if t_index and forward:
                    f, g = R.step(f), alt.step(g)
                    native.step()
                if not forward:
                    f, g = R.unstep(f), alt.unstep(g)
                    native.unstep()
                force = R.evaluate(f)
                a, b, c = observe(f, force), repository_view(native), observe(g, alt.evaluate(g))
                primary.visit(case, leg, a, b)
                derived.visit(case, leg, c, b)
                for side, view in enumerate((a, b, c)):
                    if (view.f.tick != t or view.f.e != initial_e or momentum(view.f) != initial_mom):
                        failures.append((case, leg, t, "invariant", side))
                    if not forward and view != series[t][side]:
                        failures.append((case, leg, t, "inverse", side))
                if forward:
                    coverage(counts, f, force, a, series[-1][0] if series else None)
                    series.append((a, b, c))
                if a.root != b.root:
                    bad.add("root")
                if a.f.X != b.f.X:
                    bad.add("X")
                if a.f.P != b.f.P:
                    bad.add("P")
                if a.counts != b.counts:
                    bad.add("census")
            affected.update(bad)
            if record is not None:
                write_series(record, [(a, b) for a, b, _ in series])
        except Exception as exc:
            failures.append((case, "exception", repr(exc)))
    primary.summary("printed")
    derived.summary("derived")
    print("affected cases", dict(sorted(affected.items())))
    print("reference coverage F incl genesis", dict(sorted(counts.items())))
    print("invariant, inverse or case failures", failures)
    assert not failures
    assert all(counts[key] > 0 for key in ("pair0", "pair1", "pair2", "switch0", "switch1",
                                         "switch2", "cross_terms", "wraps", "graph_changes"))
    return primary, derived


@pytest.fixture(autouse=True)
def isolate_decimal_context():
    with localcontext():
        yield


def test_third_edge_and_wrapped_bins():
    # A-B and B-C in the switch. C-D changes A through lambda_BC.
    # Moving only E (four edges from A) cannot change A.
    def chain(d, e):
        L = 26 * R.U + 2
        x = tuple(((v*R.U//100 - R.U//2) % L, 0, 0) for v in (0, 135, 270, d, e))
        return R.Frame(L, (0,)*5, x, ((0, 0, 0),)*5)

    joined, tail, broken = chain(370, 470), chain(370, 600), chain(480, 600)
    alternate = derived_engine()
    for engine in (R, alternate):
        a, b, c = (engine.evaluate(f).impulse[0] for f in (joined, tail, broken))
        assert a == b and a != c
    assert R.census(joined) == (4, 0, 0)
    assert R.census(tail) == (3, 0, 0)
    assert R.census(broken) == (3, 0, 0)
    for f in (joined, tail, broken):
        s = to_prod(f)
        s.step()
        assert encoded(alternate.step(f)) == encoded(from_prod(s))


def test_molecule_observer():
    for e, x, expected in (
        ((0, 0), (0, 741), {"H2": 1}),
        ((1, 0), (0, 970), {"OH": 1}),
        ((1, 1), (0, 1208), {"O2": 1}),
        ((0, 1, 0), (0, 970, 1940), {"H2O": 1}),
        ((1, 0), (0, 1500), {"H": 1, "O": 1}),
    ):
        f = R.Frame(10*R.U, e, tuple((v*R.U//1000, 0, 0) for v in x), ((0, 0, 0),)*len(e))
        a = observe(f, R.evaluate(f))
        assert a.counts == expected and a == repository_view(to_prod(f))
        assert sum(R.census(f)) == len(e)-1


def test_comparator_controls():
    f = seeded(0)
    a = observe(f, R.evaluate(f))
    shifted = replace(f, P=((f.P[0][0] + 1, *f.P[0][1:]), *f.P[1:]))
    assert {r[0] for r in changes(a, observe(shifted, R.evaluate(shifted)))} == {"P", "root"}
    altered = replace(a, counts={**a.counts, "OH": 1})
    assert list(changes(a, altered)) == [("census", "OH", None, None, 1)]
    assert len(list(changes(a, replace(a, graph=(*a.graph, (0, 9)))))) == 1


def test_signed_ties_boundaries_and_coincidence():
    f = R.Frame(6*R.U, (0,), ((0, 0, 0),), ((516, 1548, -2580),))
    s = to_prod(f)
    s.step()
    assert R.step(f) == from_prod(s) == replace(f, X=((0, 2, f.L-2),), tick=1)
    assert R.unstep(R.step(f)) == f
    assert R.apply_block(f, 1, 0) == R.step(f)
    with pytest.raises(OverflowError):
        R.step(replace(f, P=((1 << 62, 0, 0),)))
    small = R.Frame(2*R.U, (0, 0), ((R.U, 0, 0), (0, 0, 0)), ((0, 0, 0),)*2)
    assert next(R.pairs(small)).dx == (-R.U, 0, 0)
    with pytest.raises(ValueError):
        to_prod(small)
    alt = derived_engine()
    for kind, species in enumerate(((0, 0), (0, 1), (1, 1))):
        for bound in (ON[kind], R.OFF[kind]):
            # Construct exact sigma = bound-1 and bound via a second axis.
            for goal in (bound-1, bound):
                x = isqrt(goal * R.U)
                y = isqrt(goal * R.U - x*x)
                y += int(x*x + y*y < goal*R.U)
                assert (x*x+y*y)//R.U == goal
                p = replace(small, L=8*R.U, e=species, X=((x, y, 0), (0, 0, 0)))
                a, b = observe(p, R.evaluate(p)), repository_view(to_prod(p))
                assert a == b
                assert bool(a.graph) == (goal < ON[kind])
                assert sum(a.interactions) == int(goal < R.OFF[kind])
        for dist in (0, R.U//16, 4*R.U):
            p = replace(small, L=8*R.U, e=species, X=((dist, 0, 0), (0, 0, 0)))
            s = to_prod(p)
            v = alt.Frame(p.L, p.e, p.X, p.P)
            literal = R.step(p)
            s.step()
            other = from_prod(s)
            assert encoded(alt.step(v)) == encoded(other)
            assert R.unstep(literal) == p
            assert (literal != other) == (dist == R.U//16)
            if dist == R.U//16:
                print("short pair", kind, literal.P[0][0], other.P[0][0])
    assert R.census(small) == (1, 0, 0)


def test_ramp_and_block():
    xs = [-1, 0, 1, R.Q//4-1, R.Q//4, R.Q//4+1, R.Q, 2*R.Q]
    b, hp = prod._h(np.array(xs, dtype=np.int64))
    assert [R.order(x) for x in xs] == list(zip(b.tolist(), hp.tolist()))
    f = seeded(1)
    root = f.root()
    with pytest.raises(ValueError, match="energy band"):
        R.apply_block(f, 2, Fraction(0))
    assert f.root() == root
    s = to_prod(f)
    with pytest.raises(prod.EnergyBandError):
        prod.apply_block(s, 2, 100000, 0)
    assert s.state_root() == root


@pytest.fixture(scope="module")
def comparison():
    with localcontext():
        return run_suite()


def test_pinned_difference_record_and_census(comparison):
    """Post-run regression guard. A different failure must still fail CI."""
    primary, _ = comparison
    assert not primary.events
    assert sum(c["views"] for c in primary.counters.values()) == 24929
    assert primary.rows == 752147
    assert primary.digest.hexdigest() == "a0c3a1fcffe3085f7b555028a220908e07ca1427b49ad2ee01ee248749abd535"


@pytest.mark.xfail(strict=True, raises=AssertionError,
                   reason="OB primary FAIL: printed widths lose digits, see run note ERRATA 1")
def test_registered_zero_differences(comparison):
    primary, _ = comparison
    assert primary.rows == 0


def test_derived_widths(comparison):
    _, derived = comparison
    assert derived.rows == 0


def main():
    parser = argparse.ArgumentParser(description="Expand or capture OB measurements")
    modes = parser.add_mutually_exclusive_group(required=True)
    modes.add_argument("--capture", type=Path, help="create an appendix from a new comparison")
    modes.add_argument("--expand", type=Path, help="read the measured appendix in the handoff")
    parser.add_argument("jsonl", type=Path)
    args = parser.parse_args()
    with args.jsonl.open("xb") as out:
        if args.expand:
            audit = decode(args.expand, out)
        else:
            data = BytesIO()
            audit, derived = run_suite(data, out)
            assert derived.rows == 0
            payload = base64.b64encode(lzma.compress(data.getvalue())).decode("ascii")
            with args.capture.open("x", encoding="ascii") as dest:
                dest.write("\n" + BEGIN + "\n" + "\n".join(wrap(payload, 96)) + "\n" + END + "\n")
    print("JSONL", audit.rows, audit.digest.hexdigest())
    if args.expand:
        assert audit.rows == 752147
        assert audit.digest.hexdigest() == "a0c3a1fcffe3085f7b555028a220908e07ca1427b49ad2ee01ee248749abd535"


if __name__ == "__main__":
    main()
