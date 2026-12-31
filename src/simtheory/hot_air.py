"""RM-26/33. Periodic embedding of laws 16 and 21 with an RM-22 species bath.

The native object holds a private trial state. Only audited receipts go on
the trace. Replay reconstructs the same actors, bath and surface records.
"""

from __future__ import annotations

import ctypes as ct
import json
import sys
from collections.abc import Iterator
from dataclasses import dataclass
from functools import cache
from hashlib import sha256
from math import lcm
from pathlib import Path
from struct import Struct, iter_unpack, pack
from typing import Any

from simtheory import zeldovich_core as core
from simtheory.contracts import heat_bath as bath
from simtheory.contracts import reactive_bend as b
from simtheory.contracts.reactive_md import nitrogen as air
from simtheory.contracts.reactive_md import zeldovich_saddle as saddle

Q = b.Q
BASE = lcm(*air.MASS)
FACTOR = tuple(BASE // m for m in air.MASS)
Vector = tuple[int, int, int]
Row = tuple[int, ...]
Vecs = tuple[Vector, ...]
L, INT, P = ct.c_int64, ct.c_int, ct.c_void_p
LP = ct.POINTER(L)
Gate = ct.CFUNCTYPE(INT, L, INT, INT, INT, LP, LP)
Notice = ct.CFUNCTYPE(None, L, INT, INT, INT, INT)
Axes = Struct("<qqq")
DOMAIN = b"st-rm26-box-v1"


def canonical(value: object) -> bytes:
    return json.dumps(value, sort_keys=True, separators=(",", ":"), allow_nan=False).encode("ascii")


def check(test: bool, message: str) -> None:
    if not test:
        raise ArithmeticError(message)


@cache
def library() -> Any:
    if sys.byteorder != "little":
        raise RuntimeError("little-endian wire required")
    lib = ct.CDLL(str(Path(__file__).resolve().parents[2] / "experiments" / "_air_box.so"))
    lib.air_error.argtypes, lib.air_error.restype = [], ct.c_char_p
    lib.air_init.argtypes = [INT, L, ct.POINTER(INT), LP, LP, ct.POINTER(LP), Gate, Notice]
    lib.air_init.restype = P
    lib.air_free.argtypes, lib.air_free.restype = [P], None
    lib.air_run.argtypes = [P, INT, LP, P, ct.POINTER(LP)]
    lib.air_run.restype = INT
    return lib


@dataclass(frozen=True)
class Snapshot:
    """x, R and J as little-endian i64 triples, then sorted link ages and marks."""

    n: int
    wire: bytes
    rows: tuple[Row, ...]  # E, K_O, K_N, P_O xyz, P_N xyz, NO,N,strict NO,N,O

    def vectors(self, field: int) -> Iterator[tuple[Any, ...]]:
        width = self.n * Axes.size
        return iter_unpack("<qqq", self.wire[field * width : (field + 1) * width])

    @property
    def end(self) -> Row:
        return self.rows[-1]



def isolated_pairs(snap: Snapshot, sp: air.Species) -> tuple[b.Edge, ...]:
    """Read saturated links from a boundary wire, checking the native census."""
    check(snap.n == len(sp), "species width")
    start = 9 * snap.n * 8
    count = Struct("<q").unpack_from(snap.wire, start)[0]
    start += 8
    stop = start + count * Axes.size
    check(count >= 0 and stop + 8 <= len(snap.wire), "age extent")
    links: list[b.Edge] = []
    degree = [0] * snap.n
    for a, c, age in iter_unpack("<qqq", snap.wire[start:stop]):
        check(0 <= a < c < snap.n and 1 <= age <= 33, "age record")
        if age == 33:
            degree[a] += 1
            degree[c] += 1
            links.append((a, c))
    pairs = tuple((a, c) for a, c in links if degree[a] == degree[c] == 1)
    check(sum(sp[a] != sp[c] for a, c in pairs) == snap.end[9], "NO census")
    for element, col in ((air.N, 10), (b.O, 13)):
        check(sum(s == element and d == 0 for s, d in zip(sp, degree, strict=True)) == snap.end[col], "atom census")
    return pairs


def poisson_2sigma(count: int) -> tuple[float, float]:
    """Central Garwood limits by Poisson CDF inversion. Off ledger only."""
    import math

    if type(count) is not int or count < 0:
        raise ValueError("nonnegative integer count")
    tail = math.erfc(math.sqrt(2)) / 2

    def invert(k: int, p: float) -> float:
        # P(X <= k) decreases in the mean. Sum downward from k in log
        # space so exp(-mean) need not be representable by itself.
        lo, hi = 0.0, 2.0 * (k + 10)
        logs = [math.lgamma(i + 1) for i in range(k, -1, -1)]
        for _ in range(64):
            mid = (lo + hi) / 2
            log_mu = math.log(mid)
            cdf = math.fsum(math.exp((k - i) * log_mu - mid - v) for i, v in enumerate(logs))
            if cdf > p:
                lo = mid
            else:
                hi = mid
        return (lo + hi) / 2

    return (invert(count - 1, 1 - tail) if count else 0.0, invert(count, tail))


class Engine:
    """Law 16 gates entries. A law 21 frame selects the ungated saddle stencil."""

    def __init__(self, f: air.Frame, temperature: int, seed: int):
        air.surface_bins(air.ONN, temperature)
        if f.tick or not 0 < len(f.species) <= 4096 or not set(f.species) <= {b.O, air.N}:
            raise ValueError("N/O genesis")
        if type(seed) is not int or not 0 <= seed < 2**64 or not 24 * Q <= f.box <= 256 * Q:
            raise ValueError("seed or length")
        self.sp, self.temperature, self.seed = f.species, temperature, seed
        self.n = len(self.sp)
        self.events: list[Row] = []
        self._gate, self._notice = Gate(self._decide), Notice(self._notify)
        self.lib = library()
        self._tables = (LP * 6)(LP(), LP(), core._knots(2), LP(), core._knots(4), core._knots(5))

        def flat(rows: Vecs) -> Any:
            return (L * (3 * self.n))(*(v for xyz in rows for v in xyz))

        init = self.lib.air_init
        if isinstance(f, saddle.Frame):
            # A stale law-16-only build must never silently simulate law 21.
            init = self.lib.air_init_saddle
            init.argtypes, init.restype = self.lib.air_init.argtypes, P
        self.handle = init(
            self.n, f.box, (INT * self.n)(*self.sp), flat(f.x), flat(f.p), self._tables, self._gate, self._notice
        )
        if not self.handle:
            raise ValueError(self.lib.air_error())

    def close(self) -> None:
        if self.handle:
            self.lib.air_free(self.handle)
            self.handle = None

    def observe(self) -> bytes:
        """Enable a passive stream and return this block's sparse integer records."""
        if not self.handle:
            raise ValueError("closed box")
        fn = self.lib.air_observe
        fn.argtypes, fn.restype = [P, ct.POINTER(LP)], INT
        data = LP()
        size = fn(self.handle, ct.byref(data))
        return ct.string_at(data, 8 * size) if size else b""

    def _decide(self, tick: int, i: int, j: int, k: int, d: Any, p: Any) -> int:
        try:
            sp = self.sp[i], self.sp[j], self.sp[k]
            e, b2, opened = air.moving_entry(
                sp, (d[0], d[1], d[2]), tuple((p[a], p[a + 1], p[a + 2]) for a in (0, 3, 6))
            )
            label, retry = air.crossing_draw(self.seed, tick, (i, j, k), sp, self.temperature)
            admitted = int(label in opened)
            self.events.append(
                (
                    tick,
                    0,
                    i,
                    j,
                    k,
                    6 if sp == air.ONN else 7,
                    label,
                    retry,
                    admitted,
                    e.numerator,
                    e.denominator,
                    b2.numerator,
                    b2.denominator,
                )
            )
            # Compact sheet index in the high bits, admission in bit zero.
            return 2 * {0: 0, 2: 1, 3: 2, 4: 3}[label] + admitted
        except Exception:
            return -1

    def _notify(self, tick: int, i: int, j: int, k: int, kind: int) -> None:
        self.events.append((tick, kind, i, j, k))

    def run(self, steps: int = 8, momentum: bytes | None = None) -> Snapshot:
        if not self.handle or type(steps) is not int or not 0 <= steps <= 8:
            raise ValueError("box or length")
        if momentum is not None and len(momentum) != 24 * self.n:
            raise ValueError("momentum length")
        src = (L * (3 * self.n)).from_buffer_copy(momentum) if momentum is not None else None
        data = LP()
        stats = ct.create_string_buffer(224 * (steps + 1))
        self.events.clear()
        size = self.lib.air_run(self.handle, steps, src, stats, ct.byref(data))
        if size < 0:
            error = self.lib.air_error()
            self.close()
            raise ArithmeticError(error)
        raw = stats.raw
        rows = tuple(
            tuple(int.from_bytes(raw[j : j + 16], "little", signed=True) for j in range(i, i + 224, 16))
            for i in range(0, len(raw), 224)
        )
        return Snapshot(self.n, ct.string_at(data, 8 * size), rows)


def draw_row(rule: bath.SpeciesRadialLaw, sp: air.Species, t: int, kelvin: int) -> bytes:
    """Input zero gives the full RA02 vector D even on radial phases."""
    return b"".join(Axes.pack(*rule.synced_mass(t, i, air.MASS[s], kelvin, b.ZERO)) for i, s in enumerate(sp))


def contact(frame: Snapshot, sp: air.Species, vectors: bytes, full: bool) -> tuple[bytes, Row]:
    """Return new staggered momenta and old - new heat and recoil by element."""
    account = [0] * 8
    mom = bytearray()
    for s, r, j, d in zip(sp, frame.vectors(1), frame.vectors(2), iter_unpack("<qqq", vectors), strict=True):
        u = (r[0] + j[0], r[1] + j[1], r[2] + j[2])
        v = d if full else bath._radial(u, d)
        mom.extend(Axes.pack(v[0] - j[0], v[1] - j[1], v[2] - j[2]))
        account[s - 1] += FACTOR[s] * (b.dot(u, u) - b.dot(v, v))
        off = 2 + 3 * (s - 1)
        for a in range(3):
            account[off + a] += u[a] - v[a]
    return bytes(mom), tuple(account)


def check_contact(before: Row, after: Row, delta: Row) -> None:
    check(delta == tuple(x - y for x, y in zip(before[1:9], after[1:9], strict=True)), "species accounts")
    check(before[0] == after[0] + sum(delta[:2]), "bath energy")


def total_p(row: Row) -> Vector:
    return row[3] + row[6], row[4] + row[7], row[5] + row[8]


def audit(row: Row, origin: Row, account: Row) -> int:
    defect = row[0] + account[0] + account[1] - origin[0]
    check(abs(defect) * 10 <= air.DEN, "energy band")
    check(
        tuple(a + b1 + b2 for a, b1, b2 in zip(total_p(row), account[2:5], account[5:8], strict=True))
        == total_p(origin),
        "momentum",
    )
    return defect


def commit(parent: bytes, tick: int, snap: Snapshot, events: list[Row], account: Row, exchange: Row) -> bytes:
    meta = canonical((tick, snap.rows, events, account, exchange))
    return sha256(DOMAIN + parent + pack("<Q", len(meta)) + meta + snap.wire).digest()


def oxygen_stretch(rng: Any, temp: int) -> Vector:
    """Half a classical thermal bond. Rejection on the Q32 half-vector lattice."""
    from math import isqrt

    air.surface_bins(air.NOO, temp)
    radius = 4 * Q // 5
    while True:
        x, y, z = (rng.randrange(-radius, radius + 1) for _ in range(3))
        d2 = 4 * (x * x + y * y + z * z)
        if not 0 < 25 * d2 < 64 * Q * Q:
            continue
        rep, att, _, _ = air.radial(2, isqrt(d2))
        # O2 well depth 5.213 eV plus 1 micro-eV envelope slack.
        gap = (rep - att) * 1_000_000 + 5_213_001 * air.F
        check(gap >= 0, "stretch envelope")
        scaled = (gap * bath.KB_DEN << 144) // (air.F * 1_000_000 * bath.KB_NUM * temp)
        if bath._accepted(scaled, rng.getrandbits(128)):
            return x, y, z


def observations(raw: bytes) -> Iterator[Row]:
    """Sparse wire. Release=0, gain=1, admitted x/R=2, isolated touch=3."""
    check(len(raw) % 8 == 0, "observation alignment")
    words = tuple(v for (v,) in iter_unpack("<q", raw))
    start = previous = 0
    while start < len(words):
        check(start + 4 <= len(words), "short observation")
        tick, kind = words[start : start + 2]
        check(tick > 0 and tick >= previous and 0 <= kind <= 3, "observation order or kind")
        end = start + (23 if kind == 2 else 4)
        check(end <= len(words), "short admission")
        yield words[start:end]
        start, previous = end, tick


@dataclass(frozen=True)
class Census:
    """Right-continuous buffered graph summary from this phase until the next change."""

    tick: int
    free_n: frozenset[int]
    free_o: frozenset[int]
    n2: int
    o2: frozenset[b.Edge]
    no: frozenset[b.Edge]
    no_links: frozenset[b.Edge]


def census_changes(sp: air.Species, initial: tuple[b.Edge, ...], records: tuple[Row, ...]) -> Iterator[Census]:
    """Apply all simultaneous deltas before observing. Orient unlike edges N first."""
    from itertools import groupby

    edges = set(initial)
    check(len(edges) == len(initial) and set(sp) <= {air.N, b.O}, "initial graph")

    def summary(tick: int) -> Census:
        degree = [0] * len(sp)
        for a, c in edges:
            check(0 <= a < c < len(sp), "graph id")
            degree[a] += 1
            degree[c] += 1
        singles = {i for i, d in enumerate(degree) if not d}
        pairs = {(a, c) for a, c in edges if degree[a] == degree[c] == 1}

        def unlike(group: set[b.Edge]) -> frozenset[b.Edge]:
            return frozenset((a, c) if sp[a] == air.N else (c, a) for a, c in group if sp[a] != sp[c])

        return Census(
            tick,
            frozenset(i for i in singles if sp[i] == air.N),
            frozenset(i for i in singles if sp[i] == b.O),
            sum(sp[a] == sp[c] == air.N for a, c in pairs),
            frozenset((a, c) for a, c in pairs if sp[a] == sp[c] == b.O),
            unlike(pairs),
            unlike(edges),
        )

    yield summary(0)
    for tick, changes in groupby((r for r in records if r[1] < 2), key=lambda r: r[0]):
        seen: set[b.Edge] = set()
        for _, added, a, c in changes:
            edge = a, c
            check(edge not in seen and (edge in edges) != bool(added), "graph transition")
            seen.add(edge)
            if added:
                edges.add(edge)
            else:
                edges.remove(edge)
        yield summary(tick)


def low_conversion(n: int, o2: int, min_n: int, min_o2: int, max_no: int) -> bool:
    """Strict bound, including transient disappearance into other channels."""
    if any(type(x) is not int or x < 0 for x in (n, o2, min_n, min_o2, max_no)) or not n * o2:
        raise ValueError("physical counts")
    check(min_n <= n and min_o2 <= o2, "include genesis in minima")
    return 10 * min_n > 9 * n and 10 * min_o2 > 9 * o2 and 10 * max_no < min(n, o2)
