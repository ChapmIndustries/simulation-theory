"""Off-ledger RM-10 calibration. All search comparisons use actual integer energies."""

from __future__ import annotations

from fractions import Fraction
from math import acos, cos, degrees, radians, sin, sqrt
from typing import Any

from simtheory.contracts import reactive_bend as b
from simtheory.contracts.reactive_md import PEROXIDE as law

# Independent coordinates in chain order: adjacent distances (Å), then
# consecutive bends (degrees), then magnitude of the HOOH torsion (degrees).
Point = tuple[float, ...]
Species = tuple[int, ...]
Graph = dict[b.Edge, b.Vector]
TARGETS: dict[str, tuple[str, Point]] = {
    "H2": ("HH", (0.74144,)),
    "OH": ("OH", (0.96966,)),
    "O2": ("OO", (1.20752,)),
    "H2O": ("HOH", (0.958, 0.958, 104.4776)),
    "HO2": ("HOO", (0.971, 1.331, 104.29)),
    "H2O2": ("HOOH", (0.962, 1.4518, 0.962, 100.0, 100.0, 113.7)),
}
# J/mol, gas, ATcT 1.222 at 0 K and Burgess, doi:10.6028/jres.121.005 Table 11.
HF = {"H": 216034, "O": 246844, "H2": 0, "O2": 0, "OH": 37275, "H2O": -238905, "HO2": 15070, "H2O2": -129423}
ZPE = {"H": 0, "O": 0, "H2": 26070, "O2": 9420, "OH": 22140, "H2O": 55460, "HO2": 36700, "H2O2": 68350}
J_PER_MOL = Fraction("96485.3321233")  # per eV
CHANNELS = (
    ("H2", "H", "H"),
    ("OH", "O", "H"),
    ("O2", "O", "O"),
    ("H2O", "H", "OH"),
    ("HO2", "H", "O2"),
    ("HO2", "OH", "O"),
    ("H2O2", "OH", "OH"),
    ("H2O2", "H", "HO2"),
)


def _edges(q: Point, hand: int) -> Graph:
    """Place atoms 1 and 2 on the x axis. Only the coordinates before rounding are floats."""
    base = 8 * b.Q

    def place(x: float = 0, y: float = 0, z: float = 0) -> b.Vector:
        return base + round(x * b.Q), base + round(y * b.Q), base + round(z * b.Q)

    if len(q) == 1:
        xyz = [place(), place(q[0])]
    else:
        a = radians(q[2 if len(q) == 3 else 3])
        xyz = [place(q[0] * cos(a), q[0] * sin(a)), place(), place(q[1])]
        if len(q) == 6:
            c, t = radians(q[4]), hand * radians(q[5])
            y = q[2] * sin(c)
            xyz.append(place(q[1] - q[2] * cos(c), y * cos(t), y * sin(t)))
    return b.neighbours(16 * b.Q, tuple(xyz))


def _geometry(n: int, edges: Graph) -> Point:
    """Measure from the rounded lattice, not the search parameters."""
    ds = [edges[i, i + 1] for i in range(n - 1)]
    lengths = [sqrt(b.dot(d, d)) for d in ds]
    out = [v / b.Q for v in lengths]

    def angle(c: float) -> float:
        return degrees(acos(max(-1.0, min(1.0, c))))

    for j in range(n - 2):
        out.append(angle(-b.dot(ds[j], ds[j + 1]) / (lengths[j] * lengths[j + 1])))
    if n == 4:
        # Project each outward OH vector onto the plane normal to OO.
        u, v, w = ds
        vv = b.dot(v, v)
        top = b.dot(u, v) * b.dot(w, v) - vv * b.dot(u, w)
        left = vv * b.dot(u, u) - b.dot(u, v) ** 2
        right = vv * b.dot(w, w) - b.dot(w, v) ** 2
        out.append(angle(top / sqrt(left * right)))
    return tuple(out)


def _chain(sp: Species, edges: Graph) -> bool:
    raw = {e: b.radial(sp[e[0]] + sp[e[1]], b.dot(d, d)) for e, d in edges.items()}
    _, orders = b.terms(sp, edges, raw)
    bonds = {
        (i, j)
        for (i, j), d in edges.items()
        if orders.get((i, j), 0) > b.S // 2 and 10000 * b.dot(d, d) < (b.PARAM[sp[i] + sp[j]][3] * b.Q) ** 2
    }
    return bonds == {(i, i + 1) for i in range(len(sp) - 1)}


def _shift(q: Point, i: int, d: float) -> Point:
    return (*q[:i], q[i] + d, *q[i + 1 :])


def _energy(sp: Species, q: Point, hand: int) -> int:
    return law.potential(sp, _edges(q, hand))


def _positive(sp: Species, q: Point, hand: int, center: int) -> bool:
    """Exact Sylvester test on the central Hessian after positive diagonal rescaling."""
    n = len(q)
    steps = [0.001 if i < len(sp) - 1 else 0.1 for i in range(n)]
    # A_ij = 4 h_i h_j H_ij in integer energy units. No float subtractions.
    a = [[0] * n for _ in q]
    for i, h in enumerate(steps):
        left, right = _shift(q, i, -h), _shift(q, i, h)
        a[i][i] = 4 * (_energy(sp, left, hand) + _energy(sp, right, hand) - 2 * center)
        for j, k in enumerate(steps[:i]):
            a[i][j] = a[j][i] = sum(
                sign * (_energy(sp, _shift(p, j, k), hand) - _energy(sp, _shift(p, j, -k), hand))
                for p, sign in ((left, -1), (right, 1))
            )
    # Fraction-free elimination. Pivots are the successive leading principal minors.
    last = 1
    for i in range(n):
        pivot = a[i][i]
        if pivot <= 0:
            return False
        for j in range(i + 1, n):
            for k in range(i + 1, n):
                a[j][k] = (pivot * a[j][k] - a[j][i] * a[i][k]) // last
        last = pivot
    return True


def _relax(sp: Species, ref: Point, hand: int) -> dict[str, Any]:
    lengths = len(sp) - 1
    scales = tuple(0.02 if i < lengths else 2.0 for i in range(len(ref)))
    start = tuple(r + hand * (6.0 if i == 5 else scales[i]) for i, r in enumerate(ref))
    q = start
    value = _energy(sp, q, hand)
    converged = True
    for power in range(16):
        for _ in range(256):
            old = value
            for i, scale in enumerate(scales):
                origin = q
                for sign in (-1, 1):
                    p = _shift(origin, i, sign * scale / 2**power)
                    trial = _energy(sp, p, hand)
                    if trial < value:
                        q, value = p, trial
            if value == old:
                break
        else:
            converged = False
            break
    edges = _edges(q, hand)
    measured = _geometry(len(sp), edges)
    errors = tuple(x - r for x, r in zip(measured, ref, strict=True))
    ok = all(abs(e) <= (0.003 if i < lengths else 1.0 if i == 5 else 0.3) for i, e in enumerate(errors))
    chain = _chain(sp, edges)
    positive = _positive(sp, q, hand, value)
    return {
        "hand": hand,
        "start": start,
        "potential_units": value,
        "measured": measured,
        "errors": errors,
        "converged": converged,
        "intended_graph": chain,
        "positive_hessian": positive,
        "pass": converged and ok and chain and positive,
    }


def _threshold(energies: dict[str, int], parent: str, parts: tuple[str, ...]) -> dict[str, Any]:
    d0 = (sum(HF[x] for x in parts) - HF[parent]) / J_PER_MOL
    shift = (ZPE[parent] - sum(ZPE[x] for x in parts)) / J_PER_MOL
    de = d0 + shift
    model = Fraction(sum(energies[x] for x in parts) - energies[parent], b.U)
    return {
        "De_eV": float(model),
        "reference_De_eV": float(de),
        "error_eV": float(model - de),
        "derived_D0_eV": float(model - shift),
        "reference_D0_eV": float(d0),
        "pass": abs(model - de) <= Fraction(1, 20),
    }


def measure() -> dict[str, Any]:
    """Use the lower minimum from each pair for all relaxed-fragment thresholds."""
    minima: dict[str, Any] = {}
    energies = {"H": 0, "O": 0}
    for name, (chain, ref) in TARGETS.items():
        sp = tuple(b.O if x == "O" else b.H for x in chain)
        lo, hi = (_relax(sp, ref, hand) for hand in (-1, 1))
        a, c = lo["potential_units"], hi["potential_units"]
        energies[name] = min(a, c)
        agree = abs(a - c) * 10**6 <= b.U and all(
            abs(x - y) <= (0.0001 if i < len(sp) - 1 else 0.01)
            for i, (x, y) in enumerate(zip(lo["measured"], hi["measured"], strict=True))
        )
        minima[name] = {
            "reference": ref,
            "minima": [lo, hi],
            "agree": agree,
            "pass": agree and lo["pass"] and hi["pass"],
        }
    atoms = {name: _threshold(energies, name, tuple(chain)) for name, (chain, _) in TARGETS.items()}
    channels = {f"{p}->{x}+{y}": _threshold(energies, p, (x, y)) for p, x, y in CHANNELS}
    return {
        "geometry": minima,
        "atomizations": atoms,
        "channels": channels,
        "pass": all(row["pass"] for table in (minima, atoms, channels) for row in table.values()),
    }
