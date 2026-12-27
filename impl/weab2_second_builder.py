"""FE. Independent WE-AB-2 builder from the draft table and v0.2 only.

Run directly to print the exact logical checks. No project imports, network
access, noise draws, golden output or production circuit as input.
"""
from dataclasses import dataclass
from fractions import Fraction
from math import prod

SHOTS = 8192
ORDER = ("X0", "Xpi", "Outside", "Tag0", "TagPi", "MidZ", "MidX", "all0", "all1")
LAYOUT = {
    "fake_fez": (141, 142, 143, 136, 123, 124),
    "fake_kingston": (152, 151, 150, 149, 148, 147),
    "fake_torino": (36, 29, 28, 27, 17, 8),
}
C, P0, P1, P2, P3, E = range(6)
# Shift only. The coin and phase are inserted before the corresponding row.
SHIFT = (
    (((C, P0), (P0, C)), 2),
    (((P0, P1),), 11),
    (((P1, P2), (P2, P3)), 8),
    (((P2, P3),), 13),
    (((P1, P2), (P0, P1)), 8),
    (((P0, C), (C,), (C, P0)), 13),
    (((C, P0),), 14),
)
CODES = ((0, 0), (2, 3), (9, 10), (1, 14), (12, 11), (4, 5), (8, 8), (6, 7))
W, H = 12, 10
# At hop 7 these columns label the *outputs*, no longer the arms.
ROUTE = (
    tuple((2 + min(t, 3), 2 + max(0, t - 3)) for t in range(7)) + ((6, 5),),
    tuple((2 + max(0, t - 3), 2 + min(t, 3)) for t in range(7)) + ((5, 6),),
)


def require(test, what):
    if not test:
        raise ValueError(what)


@dataclass(frozen=True)
class Field:
    bz: tuple
    ax: tuple
    ay: tuple
    ex: tuple
    ey: tuple

    def link(self, start, end):
        x, y = start
        if end == (x + 1, y):
            return self.ax[y][x]
        require(end == (x, y + 1), "unexpected hop")
        return self.ay[y][x]

    def audit(self):
        for y in range(H):
            for x in range(W):
                b = self.ax[y][x] + self.ay[y][(x + 1) % W]
                b -= self.ax[(y + 1) % H][x] + self.ay[y][x]
                require((b - self.bz[y][x]) % 4 == 0, ("curl", x, y))
        for x, y in set(ROUTE[0] + ROUTE[1]):
            require(not any((self.ex[y][x], self.ey[y][x],
                             self.ex[y][x - 1], self.ey[y - 1][x])), "electric")
            require(all(self.bz[j][i] == 0 for j in (y - 1, y)
                        for i in (x - 1, x)), "magnetic")
        phases = tuple(tuple(self.link(a, b) for a, b in zip(route, route[1:]))
                       for route in ROUTE)
        enclosed = sum(sum(row[2:5]) for row in self.bz[2:5])
        require((sum(phases[0][:6]) - sum(phases[1][:6]) - enclosed) % 4 == 0,
                "loop")
        return phases


def prepare(flux, outside=False):
    """Lift the fixed tick-zero magnetic slice. The electric vacuum is zero."""
    b, ax, ay = ([[0] * W for _ in range(H)] for _ in range(3))
    b[3][7 if outside else 3], b[3][8] = flux, -flux
    for y, row in enumerate(b):
        for x in range(1, W):
            ay[y][x] = (ay[y][x - 1] + row[x - 1]) % 4
        if y:
            ax[y][-1] = (ax[y - 1][-1] - ay[y - 1][-1] - b[y - 1][-1]) % 4
    vac = ((0,) * W,) * H
    return Field(*(tuple(map(tuple, a)) for a in (b, ax, ay)), vac, vac)


def layers(field, *, tag=False, mid=None):
    """Emit tuples of parallel operations on little-endian wires."""
    phases = field.audit()
    for t, (ops, mask) in enumerate(SHIFT, 1):
        if t in (1, 7):
            yield (("h", C),)
            bit, a, b = C, 0, 1
        else:
            bit = P2 if t == 5 else P0
            a, b = ((code >> (bit - 1)) & 1 for code in CODES[t - 1])
        require(a != b, "source bit")
        delta = ((a - b) * (phases[0][t - 1] - phases[1][t - 1])) % 4
        if delta:
            yield ((("", "s", "z", "sdg")[delta], bit),)
        for op in ops:
            yield (("cx" if len(op) == 2 else "x", *op),)
        yield tuple(("x", i + 1) for i in range(4) if mask >> i & 1)
        if t == 3:
            if tag:
                yield (("cx", P3, E),)
            if mid:
                if mid == "MidX":
                    yield tuple(("h", i) for i in range(1, 5))
                return


def schedule(name):
    require(name in ORDER, "unknown circuit")
    if name.startswith("all"):
        return () if name == "all0" else (tuple(("x", i) for i in range(6)),)
    field = prepare(2 if name in ("Xpi", "Outside", "TagPi") else 0,
                    name == "Outside")
    return tuple(layers(field, tag=name.startswith("Tag"),
                        mid=name if name.startswith("Mid") else None))


def logical(plan):
    from qiskit import QuantumCircuit

    circuit = QuantumCircuit(6, 6)
    for layer in plan:
        for gate, *indices in layer:
            getattr(circuit, gate)(*indices)
        circuit.barrier()
    circuit.measure(range(6), range(6))
    return circuit


def compile_on(plan, backend, layout):
    from qiskit import transpile

    return transpile(logical(plan), backend=backend, initial_layout=list(layout),
                     seed_transpiler=11, optimization_level=0, routing_method="none")


def resources(plan, layout=tuple(range(6))):
    # Barrier-synchronized critical path. H is three gates and CX is 3+1+3.
    costs = {"x": 1, "h": 3, "cx": 7, "s": 1, "z": 1, "sdg": 1}
    edges = []
    depth = 1
    for layer in plan:
        wires = [q for _, *qs in layer for q in qs]
        require(len(set(wires)) == len(wires), "nonparallel layer")
        depth += max(costs[gate[0]] for gate in layer)
        edges.extend((layout[i], layout[j]) for g, i, *rest in layer
                     if g == "cx" for j in rest)
    return len(plan) + 1, depth, tuple(edges)


def rotate(z, k):
    a, b = z
    return ((a, b), (-b, a), (-a, -b), (b, -a))[k % 4]


def add(table, key, z):
    a, b = table.get(key, (0, 0))
    table[key] = a + z[0], b + z[1]


def weight(z):
    return z[0] ** 2 + z[1] ** 2


def as_counts(weights, denominator):
    require(sum(weights.values()) == denominator, "norm")
    require(all((v * SHOTS) % denominator == 0 for v in weights.values()),
            "nonintegral ideal counts")
    return tuple(weights.get(i, 0) * SHOTS // denominator for i in range(64))


def integer_circuit(plan):
    """Unnormalized sparse Gaussian-integer propagation. One factor 2 per H."""
    psi, den = {0: (1, 0)}, 1
    for layer in plan:
        for g, i, *rest in layer:
            mask, new = 1 << i, {}
            for word, z in psi.items():
                on = bool(word & mask)
                if g == "h":
                    add(new, word & ~mask, z)
                    add(new, word | mask, rotate(z, 2 * on))
                elif g == "cx":
                    add(new, word ^ (on << rest[0]), z)
                elif g == "x":
                    add(new, word ^ mask, z)
                else:
                    power = {"s": 1, "z": 2, "sdg": 3}[g]
                    add(new, word, rotate(z, on * power))
            den *= 2 if g == "h" else 1
            psi = {w: z for w, z in new.items() if z != (0, 0)}
            require(sum(map(weight, psi.values())) == den, "gate norm")
    return as_counts({w: weight(z) for w, z in psi.items()}, den)


def paths(field, *, tag=False, mid=None):
    """Independent coordinate walk on reachable E,N modes. e labels projections."""
    field.audit()
    state, den = {(2, 2, 0, 0): (1, 0)}, 1
    for t in range(1, 8):
        mix = t in (1, 7)
        out = {}
        for (x, y, channel, e), z in state.items():
            for c in (0, 1) if mix else (channel,):
                swap = t == 4 and (x, y) in ((5, 2), (2, 5))
                d = c ^ swap
                u, v = x + 1 - d, y + d
                k = field.link((x, y), (u, v)) + 2 * (mix and channel and c)
                branch = int((u, v) == (2, 5)) if tag and t == 3 else e
                add(out, (u, v, d, branch), rotate(z, k))
        den *= 2 if mix else 1
        require(sum(map(weight, out.values())) == den, ("tick norm", t))
        state = out
        if mid and t == 3:
            position = {(5, 2): 1, (2, 5): 14}
            amps = {position[x, y]: z for (x, y, _, _), z in state.items()}
            if mid == "MidZ":
                return as_counts({2 * p: weight(z) for p, z in amps.items()}, den)
            walsh = {}
            for p, z in amps.items():
                for j in range(16):
                    add(walsh, 2 * j, rotate(z, 2 * (p & j).bit_count()))
            return as_counts({w: weight(z) for w, z in walsh.items()}, den * 16)
    counts = {}
    for (x, y, channel, e), z in state.items():
        require((x, y) == (6 - channel, 5 + channel), "detector")
        counts[(e << 5) + 2 * (6 + channel) + channel] = weight(z)
    return as_counts(counts, den)


def ideal(name):
    law = integer_circuit(schedule(name))
    if not name.startswith("all"):
        ref = paths(prepare(2 * (name in ("Xpi", "TagPi", "Outside")),
                            name == "Outside"), tag=name in ("Tag0", "TagPi"),
                    mid=name if name in ("MidZ", "MidX") else None)
        require(ref == law, ("path/circuit", name))
    return law


def score(name, law):
    require(name in ORDER and len(law) == 64, "score inputs")
    if name in ORDER[:5]:
        return (law[12] + law[44], law[15] + law[47])
    if name.startswith("all"):
        return (law[0 if name == "all0" else 63],)
    total = 0
    for word, mass in enumerate(law):
        p = (word >> 1) & 15
        if (p in (1, 14) if name == "MidZ" else p.bit_count() % 2 == 0):
            total += mass
    return (total,)


def forecast(name, target, layout):
    """Unrounded expected scored counts. Noise applied to all six bits."""
    law = list(map(float, ideal(name)))
    for j, q in enumerate(layout):
        p = target["measure"][(q,)].error
        require(0 <= p <= 1, "readout error")
        law = [(1 - p) * mass + p * law[k ^ (1 << j)] for k, mass in enumerate(law)]
    edges = resources(schedule(name), layout)[2]
    errors = [target["cz"][pair].error for pair in edges]
    require(all(0 <= p <= 1 for p in errors), "CZ error")
    survival = prod(1 - p for p in errors)
    return score(name, [survival * mass + (1 - survival) * SHOTS / 64 for mass in law])


def decision(scores):
    """Return the joint strict decision and excess over the contrast gate."""
    require(set(scores) == set(ORDER), "score names")
    for name in ORDER:
        row = scores[name]
        require(len(row) == (2 if name in ORDER[:5] else 1)
                and all(type(v) is int and v >= 0 for v in row)
                and sum(row) <= SHOTS, ("score range", name))
    a, b, o, t, u, z, x, lo, hi = [
        tuple(Fraction(v, SHOTS) for v in scores[name]) for name in ORDER]
    r = Fraction(1, 40)
    c, n, h = a[0] - b[0], abs(a[0] - o[0]), abs(t[0] - u[0])
    excess = c - max(n, h) - 4 * r - Fraction(55, 100)
    ok = (min(a[0], b[1], o[0], lo[0], hi[0]) - r > Fraction(4, 5)
          and min(t + u) - r > Fraction(35, 100)
          and max(t + u) + r < Fraction(60, 100)
          and c - 2 * r > Fraction(7, 10)
          and max(n, h) + 2 * r < Fraction(15, 100)
          and excess > 0
          and z[0] + x[0] - 1 - 2 * r > Fraction(65, 100))
    return ok, excess


if __name__ == "__main__":
    for name in ORDER:
        plan = schedule(name)
        d, nd, edges = resources(plan)
        law = ideal(name)
        print(name, "depth", d, nd, "CZ", len(edges), "score", score(name, law),
              "nonzero", {f"{k:06b}": v for k, v in enumerate(law) if v})
