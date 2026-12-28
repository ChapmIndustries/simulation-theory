"""LB. Compare the independent GroverSlab row with the pinned public API."""

import ast
import hashlib
import json
import sys
from concurrent.futures import ProcessPoolExecutor, as_completed
from pathlib import Path

import numpy as np

from impl import grover_slab_ref as ref
from simtheory.contracts import grover_slab as api

ROOT = Path(__file__).resolve().parents[1]
RUNS = ROOT / "runs"
N, T = 1120, 512
ORIGINAL = "28fb4a050075229e21bb8f0455695a8e910075a9ddb1212b5183c2300a379367"
REGISTERED = "4b8d212a6b507d8ad7a50ed52c66b817ff2faa9ed6431a0d49d27a3117c164df"
REFERENCE = "30723ca1dcea1aa9d440270125061b1a91c86ed78f2f2517ce0522512052614f"
JOBS = (
    ("vacuum", 0, 0, "e91f646da3ac18"),
    ("cold3", 3, 0, "27e364fbfe5222"),
    ("cold5", 5, 0, "ef04fb8672f63c"),
    ("pinned", 5, 256, "405540766b656b"),
    ("hot256", 5, 256, "41ffdd8f1b9922"),
    ("hot512", 5, 512, "2c9b0586cabf46"),
    ("hot1024", 5, 1024, "14dd4f35b0c141"),
)
ARRAYS = "psi rho beta j links k e b a p charge heat support total".split()
ACCOUNTS = "K S field bare stagger thermal".split()
LINKS = {"psi", "j", "links", "e", "a", "p", "heat"}
SITES = {"rho", "beta", "b", "charge"}


def pinned_bytes(path, expected):
    body = path.read_bytes()
    if hashlib.sha256(body).hexdigest() != expected:
        raise ValueError(f"changed input {path.name}")
    return body


def launch(pinned):
    body = pinned_bytes(RUNS / "2026-12-28_grover_slab_REGISTRATION.md", ORIGINAL)
    rows = ast.literal_eval("(" + body.decode().split("\nLAUNCH = (", 1)[1].split("\n)", 1)[0] + "\n)")
    assert len(rows) == 23 and all(len(r) == 8 for r in rows)
    psi = np.zeros((4, N, 8), object)
    if pinned:
        psi[1, N // 2, 0], psi[3, N // 2, 0] = 1, -1
    else:
        for i, row in enumerate(rows, N // 2 - 11):
            psi[:, i, 0], psi[:, i, 4] = row[::2], row[1::2]
    return psi


def adapted(s, key):
    a = getattr(s, key)
    if key in LINKS:
        return a.squeeze(axis=1)
    if key in SITES:
        return a.squeeze(axis=0)
    return a


def digest(s):
    h = hashlib.sha256()
    for name in ARRAYS:
        for item in getattr(s, name).flat:
            v = int(item)
            size = (v.bit_length() + 8) // 8
            h.update(size.to_bytes(2, "little"))
            h.update(v.to_bytes(size, "little", signed=True))
    return h.hexdigest()


def history(h, links, bias):
    departures = (links - bias + 8) % 16 - 8
    h.update(departures.astype("i1").tobytes())
    return int(np.count_nonzero(departures))


def positive(v):
    # Strict lower bound in the physical embedding, sufficient here.
    bounds = ref.enclosure(128)
    return (v[0] << 128) + sum(min(a * lo, a * hi) for a, (lo, hi) in zip(v[1:], bounds, strict=True)) > 0


class Comparison:
    """Compare all entries directly, retaining counts and first differing value."""

    def __init__(self):
        self.count = {}
        self.diffs = {}
        self.first = None
        self.failed = {}

    def require(self, tick, key, ok):
        if not ok:
            self.failed.setdefault(key, tick)

    def compare(self, t, group, key, left, right):
        l, r = np.asarray(left, dtype=object), np.asarray(right, dtype=object)
        if l.shape != r.shape:
            self.require(t, key + ".shape", False)
            if self.first is None:
                self.first = [t, key, "shape", l.shape, r.shape]
            return
        self.count[group] = self.count.get(group, 0) + l.size
        neq = np.not_equal(l, r)
        n = int(np.count_nonzero(neq))
        if n:
            self.diffs[key] = self.diffs.get(key, 0) + n
            if self.first is None:
                i = int(np.argmax(neq))
                index = tuple(map(int, np.unravel_index(i, l.shape)))
                self.first = [t, key, index, int(l.flat[i]), int(r.flat[i])]

    def snapshot(self, t, model, grid, row, native, prev=None):
        self.require(t, "schema", set(vars(native)) == {"t", "d", "den", *ARRAYS})
        self.require(t, "clock", row.t == t == native.t)
        self.compare(
            t,
            "settings",
            "grid",
            (model.n, model.start, model.width, model.m, model.f),
            (grid.n, grid.start, grid.length, grid.m, grid.factor),
        )
        self.compare(t, "settings", "bias", model.bias, grid.bias[:, 0])
        self.compare(t, "settings", "active", model.active, grid.active[:, 0])
        for key, expected, received in (("t", row.t, native.t), ("d", row.d, native.d), ("den", row.D, native.den)):
            self.compare(t, "state", key, expected, received)
        for name in ARRAYS:
            self.compare(t, "state", name, getattr(row, name), adapted(native, name))

        native_terms = api.balances(grid, native)
        expected = ((2 * row.D**2 // row.d) * row.k, row.support, row.field, row.bare, row.stagger, row.thermal)
        for key, x, y in zip(ACCOUNTS, expected, native_terms, strict=True):
            self.compare(t, "balances", "account." + key, x, y)
        self.compare(t, "balances", "joint", sum(expected), sum(native_terms))
        self.require(t, "checksum", np.array_equal(sum(native_terms), native.total))
        if prev is not None:
            dk = native.k - 4 * prev.k
            work = native.support - grid.factor**2 * prev.support + (2 * native.den**2 // native.d) * dk
            self.compare(t, "increments", "switch", row.switch, dk)
            self.compare(t, "increments", "work", row.work, work)

        # Validate the empty exterior independently on both rows.
        for name in sorted(LINKS | SITES):
            for label, a, bias in (
                ("ref", getattr(row, name), model.bias),
                ("base", adapted(native, name), grid.bias[:, 0]),
            ):
                if name == "links":
                    a = a - bias
                edge = np.take(a, [0, 1, -2, -1], axis=int(name in LINKS))
                self.require(t, label + ".guard." + name, not edge.any())


def run_job(job):
    name, width, m, prefix = job
    pin = name == "pinned"
    seed = launch(pin)
    model, grid = ref.Model(N, 23, width, m), api.Grid(N, 23, width, m)
    row = model.prepare(seed.copy())
    native = api.start(grid, seed[:, None].copy())
    prev = None
    cmp = Comparison()
    hr, hn = hashlib.sha256(), hashlib.sha256()
    changes = [0, 0]
    response = False
    for t in range(T + 1):
        if t:
            prev = native
            row = model.step(row)
            native = api.step(grid, prev)
            changes[0] += history(hr, row.links, model.bias)
            changes[1] += history(hn, native.links, grid.bias)
        cmp.snapshot(t, model, grid, row, native, prev)
        cmp.require(t, "fixed links", changes == [0, 0])
        response |= bool(row.p.any())
        if not m:
            cmp.require(t, "cold", not row.heat.any())
        if not width or pin:
            cmp.require(t, "plasma null", not any(a.any() for a in (row.p, row.heat, row.charge)))
        if pin:
            cmp.require(
                t,
                "pinned",
                np.array_equal(row.psi, (1 << t) * seed)
                and not any(a.any() for a in (row.e, row.b, row.a, row.j, row.k, row.support)),
            )
        if t in (128, 256, 384):
            print(name, "through", t, "diffs", sum(cmp.diffs.values()), flush=True)
    if width and not pin:
        cmp.require(T, "response", response)
        if m:
            cmp.require(T, "positive heat", positive(row.thermal))
    dr, dn = digest(row), digest(native)
    cmp.require(T, "digest", dr == dn and dr.startswith(prefix))
    cmp.require(T, "link history", hr.digest() == hn.digest())
    cmp.require(
        T,
        "coverage",
        cmp.count
        == {
            "state": (90 * N + 15) * (T + 1),
            "balances": 28 * (T + 1),
            "increments": 8 * T,
            "settings": (4 * N + 5) * (T + 1),
        },
    )
    return dict(
        job=name,
        snapshots=T + 1,
        counts=cmp.count,
        diffs=cmp.diffs,
        first=cmp.first,
        failures=cmp.failed,
        state=[dr, dn],
        histories=[hr.hexdigest(), hn.hexdigest()],
        departures=changes,
        response=response,
        positive_heat=positive(row.thermal),
        passed=not cmp.failed and not cmp.diffs,
    )


PROBES = (
    "n24",
    "negative-width",
    "overflow",
    "negative-m",
    "fractional-m",
    "boolean-m",
    "zero",
    "extra-power",
    "float",
    "boolean",
    "shape",
    "guard",
)


def probe(case, subject):
    from fractions import Fraction

    n = 24 if case == "n24" else 32
    start = 15 if case == "overflow" else 0
    width = -1 if case == "negative-width" else 3
    m = {"negative-m": -1, "fractional-m": Fraction(3, 2), "boolean-m": True}.get(case, 4)
    psi = np.zeros((4, n, 8), object)
    psi[:, n // 2, 0] = (1, -1, 1, 1)
    if case == "zero":
        psi.fill(0)
    if case == "extra-power":
        psi[0, n // 2, 1] = 1
    if case == "float":
        psi[0, n // 2, 0] = 1.0
    if case == "boolean":
        psi[0, n // 2, 0] = True
    if case == "shape":
        psi = psi[:, :-1]
    if case == "guard":
        psi[0, 0, 0] = 1
    stage = "grid"
    try:
        g = (api.Grid if subject else ref.Model)(n, start, width, m)
        stage = "start"
        if subject:
            api.start(g, psi[:, None].copy())
        else:
            g.prepare(psi)
    except Exception as exc:
        return f"reject/{stage}/{type(exc).__name__}"
    return "accept"


def main():
    if not __debug__:
        raise RuntimeError("run without -O")
    pinned_bytes(RUNS / "2026-12-28_grover_slab_cleanroom_REGISTRATION.md", REGISTERED)
    pinned_bytes(ROOT / "impl/grover_slab_ref.py", REFERENCE)
    pinned_bytes(RUNS / "2026-12-28_grover_slab_REGISTRATION.md", ORIGINAL)
    print("registration", REGISTERED, "reference", REFERENCE, flush=True)
    print("project modules", sorted(k for k in sys.modules if k.startswith(("simtheory", "impl."))))
    disagreements = []
    for case in PROBES:
        left, right = probe(case, False), probe(case, True)
        if (left == "accept") != (right == "accept"):
            disagreements.append(case)
        print("UNSCORED", case, left, right)
    print("acceptance disagreements", disagreements, flush=True)
    results = []
    with ProcessPoolExecutor(max_workers=7) as pool:
        futures = {pool.submit(run_job, job): job[0] for job in JOBS}
        for task in as_completed(futures):
            try:
                out = task.result()
            except Exception as exc:
                print("INCOMPLETE", futures[task], type(exc).__name__, str(exc), flush=True)
                continue
            results.append(out)
            print(json.dumps(out, sort_keys=True), flush=True)
    passed = len(results) == len(JOBS) and all(r["passed"] for r in results)
    print(
        "PASS" if passed else "FAIL",
        len(results),
        "jobs",
        sum(r["snapshots"] for r in results),
        "snapshots",
        sum(r["counts"]["state"] for r in results),
        "state integers",
        sum(sum(r["diffs"].values()) for r in results),
        "integer differences",
    )
    return 0 if passed else 1


if __name__ == "__main__":
    raise SystemExit(main())
