"""WE-AB-2. A four-bit position register for a static QuantumWalk v0.2 loop.

Only the state determines the link phases. The circuit never consults the
output histogram. All reference calculations, including the partial trace
and the midpoint change of basis, use integers. The SDK is optional here.
"""

from __future__ import annotations

from collections import Counter
from dataclasses import dataclass
from fractions import Fraction
from pathlib import Path
from typing import Any

from simtheory.contracts.lattice_em import EMState
from simtheory.contracts.quantum_walk import ZERO, norm2
from simtheory.contracts.quantum_walk_gauge import GaugeWalk, Layer, Links, Site
from simtheory.quantum.ibm_readonly import digest, need

REG_FILE = Path(__file__).resolve().parents[3] / "runs/2026-12-27_WE-AB-2_REGISTRATION_DRAFT.md"
REG = "17354db4f534429a0be5741e814aa64ce94fc4e2dd59c78ed44311a94033417d"
SHOTS = 8192
SEED = 2026
LIMIT_US = 40_000_000
LAYOUT = {
    "fake_fez": (141, 142, 143, 136, 123, 124),
    "fake_kingston": (152, 151, 150, 149, 148, 147),
    "fake_torino": (36, 29, 28, 27, 17, 8),
}
# Coherent right/wrong, tagged per exit, midpoint Z/X, readout per circuit.
FORECAST = {
    "fake_fez": (7728, 9, 3856, 7913, 7960, 7941),
    "fake_kingston": (7797, 5, 3892, 7939, 7969, 7905),
    "fake_torino": (7260, 14, 3618, 7541, 7628, 7515),
}
START, MEET, PLUS, MINUS = (2, 2), (5, 5), (6, 5), (5, 6)
SOURCE = ((1, 0), ZERO, ZERO, ZERO)
ARMS = (
    (START, START), ((3, 2), (2, 3)), ((4, 2), (2, 4)), ((5, 2), (2, 5)),
    ((5, 3), (3, 5)), ((5, 4), (4, 5)), (MEET, MEET), (PLUS, MINUS),
)
CODES = ((0, 0), (2, 3), (9, 10), (1, 14), (12, 11), (4, 5), (8, 8), (6, 7))
POSITION = {site: code for pair, codes in zip(ARMS, CODES, strict=True)
            for site, code in zip(pair, codes, strict=True)}
TURN = Layer(routes={site: (1, 0, 2, 3) for site in ARMS[3]})
SCHEDULE = (Layer(mix=True), Layer(), Layer(), TURN, Layer(), Layer(), Layer(mix=True))
# Interest is in the actual occupied subspace. At disjoint sites the
# channel is determined by (t,site), and can be erased without decoherence.
C, P0, P1, P2, P3, ENV = range(6)
MASKS = (2, 11, 8, 13, 8, 13, 14)
# -1 denotes the one-bit X restoring E,N order before the two paths meet.
MOVES = (
    ((C, P0), (P0, C)), ((P0, P1),), ((P1, P2), (P2, P3)), ((P2, P3),),
    ((P1, P2), (P0, P1)), ((P0, C), (-1, C), (C, P0)), ((C, P0),),
)
PHASE_WIRE = (C, P0, P0, P0, P2, P0, C)


@dataclass(frozen=True)
class Case:
    name: str
    logical: int
    native: int
    pairs: int
    flux: int = 0
    outside: bool = False
    tag: bool = False
    stop: int = 7
    x_basis: bool = False
    readout: int | None = None


CASES = (
    Case("X0", 22, 92, 11), Case("Xpi", 23, 93, 11, 2),
    Case("Outside", 22, 92, 11, 2, outside=True),
    Case("Tag0", 23, 99, 12, tag=True), Case("TagPi", 24, 100, 12, 2, tag=True),
    Case("MidZ", 10, 42, 5, stop=3), Case("MidX", 11, 45, 5, stop=3, x_basis=True),
    Case("all0", 1, 1, 0, readout=0), Case("all1", 2, 2, 0, readout=1),
)
BINS = tuple(f"{i:06b}" for i in range(64))


def registration() -> None:
    need(digest(REG_FILE.read_bytes().replace(b"\r\n", b"\n")) == REG, "registration hash")


def snapshot(f: int, outside: bool = False) -> EMState:
    need(type(f) is int and 0 <= f <= 3 and type(outside) is bool, "invalid flux")
    em = EMState.vacuum(12, 10)
    em.bz[3][7 if outside else 3], em.bz[3][8] = f, -f
    return em


def hops(links: Links, t: int) -> tuple[int, int]:
    """Read the two actual oriented hops. At tick 7 index by output."""
    values = []
    for arm, site in enumerate(ARMS[t - 1]):
        direction = 1 - arm if 4 <= t <= 6 else arm
        dest, k = links.hop(site, direction)
        need(dest == ARMS[t][arm], "wrong contract edge")
        values.append(k)
    return values[0], values[1]


def loop(links: Links) -> int:
    return sum(a - b for a, b in (hops(links, t) for t in range(1, 7))) % 4


def inject(em: EMState) -> GaugeWalk:
    need((em.width, em.height, em.tick) == (12, 10, 0), "geometry or EM tick")
    root = em.state_root()
    for x, y in POSITION:
        need(not any(em.outward(x, y)), "electric field on path")
        need(all(em.bz[j][i] == 0 for j in (y - 1, y) for i in (x - 1, x)), "incident flux")
    links = Links.from_em(em)
    need(all(links.curl(x, y) == b % 4 for y, row in enumerate(em.bz)
             for x, b in enumerate(row)), "curl")
    enclosed = sum(em.bz[y][x] for x in range(2, 5) for y in range(2, 5))
    need(loop(links) == enclosed % 4 and root == em.state_root(), "loop or EM mutation")
    return GaugeWalk.start(links, {START: SOURCE})


def _input(w: GaugeWalk, stop: int, tag: bool, x_basis: bool) -> None:
    need(w == GaugeWalk.start(w.links, {START: SOURCE}) and
         (w.links.width, w.links.height) == (12, 10), "unit E injection at tick zero required")
    need(type(stop) is int and 0 <= stop <= 7 and type(tag) is bool and
         type(x_basis) is bool and (not x_basis or stop == 3) and (not tag or stop >= 3), "prefix")


def _slot(t: int, site: Site, d: int, tag: int) -> int:
    return (tag << 5) | (POSITION[site] << 1) | (d if t in (0, 6, 7) else 0)


def amplitudes(w: GaugeWalk, stop: int = 7, *, tag: bool = False,
               x_basis: bool = False) -> tuple[dict[int, tuple[int, int]], int]:
    """Unnormalized Gaussian amplitudes and common squared denominator.

    At tick 3 split the integer state into orthogonally labelled sectors.
    Each sector retains its raw amplitudes. Denominators add, even after
    the final mixer. MidX is the unnormalized four-bit Walsh transform.
    """
    _input(w, stop, tag, x_basis)
    sectors = {0: w}
    den = 1
    for t, layer in enumerate(SCHEDULE[:stop], 1):
        sectors = {e: a.step(layer) for e, a in sectors.items()}
        den <<= int(layer.mix)
        if tag and t == 3:
            sectors = {POSITION[p] >> 3: GaugeWalk.start(w.links, {p: coin})
                       for p, coin in sectors[0].cells.items()}
            need(set(sectors) == {0, 1}, "path labels")
        need(sum(a.denominator for a in sectors.values()) == den, "normalization")
        for sector in sectors.values():
            need(sector.weight() == sector.denominator and set(sector.cells) <= set(ARMS[t]), "norm or path")
    out: dict[int, tuple[int, int]] = {}
    for e, state in sectors.items():
        for p, coin in state.cells.items():
            for d, z in enumerate(coin):
                if z == ZERO:
                    continue
                i = _slot(stop, p, d, e)
                need(d < 2 and i not in out, "ambiguous encoding")
                out[i] = z
    if x_basis:
        for bit in (P0, P1, P2, P3):
            after = {}
            for i in range(64):
                a, b = out.get(i & ~(1 << bit), ZERO), out.get(i | (1 << bit), ZERO)
                s = -1 if i & (1 << bit) else 1
                value = a[0] + s * b[0], a[1] + s * b[1]
                if value != ZERO:
                    after[i] = value
            out, den = after, 2 * den
    need(sum(map(norm2, out.values())) == den, "encoded norm")
    return out, den


def reference(w: GaugeWalk, stop: int = 7, *, tag: bool = False, x_basis: bool = False) -> tuple[list[int], int]:
    values, den = amplitudes(w, stop, tag=tag, x_basis=x_basis)
    return [norm2(values.get(z, ZERO)) for z in range(64)], den


def circuit(w: GaugeWalk, stop: int = 7, *, tag: bool = False, x_basis: bool = False) -> Any:
    """Build an unmeasured prefix. No flux argument or classical output oracle."""
    from qiskit import QuantumCircuit

    _input(w, stop, tag, x_basis)
    qc = QuantumCircuit(6, 6)
    for t in range(1, stop + 1):
        if SCHEDULE[t - 1].mix:
            qc.h(C)
            qc.barrier()
        # Put i**(k1-k0) on the source bit. i**k0 is a common phase.
        wire = PHASE_WIRE[t - 1]
        a, b = hops(w.links, t)
        if wire != C:
            left, right = CODES[t - 1]
            mask = 1 << (wire - 1)
            need(bool(left & mask) != bool(right & mask), "unresolved phase")
            if left & mask:
                a, b = b, a
        phase = (None, qc.s, qc.z, qc.sdg)[(b - a) % 4]
        if phase is not None:
            phase(wire)
            qc.barrier()
        for src, dest in MOVES[t - 1]:
            if src < 0:
                qc.x(dest)
            else:
                qc.cx(src, dest)
            qc.barrier()
        qc.x([i + 1 for i in range(4) if MASKS[t - 1] & (1 << i)])
        qc.barrier()
        if tag and t == 3:
            qc.cx(P3, ENV)
            qc.barrier()
    if x_basis:
        qc.h([P0, P1, P2, P3])
        qc.barrier()
    return qc


def build(case: Case) -> tuple[Any, list[int], int, str | None]:
    """Measured circuit, exact 64-bin weights, denominator and snapshot root."""
    from qiskit import QuantumCircuit

    if case.readout is not None:
        qc = QuantumCircuit(6, 6)
        if case.readout:
            qc.x(range(6))
        weights, den, root = [0] * 64, 1, None
        weights[63 * case.readout] = 1
    else:
        em = snapshot(case.flux, case.outside)
        w = inject(em)
        root = em.state_root().hex()
        qc = circuit(w, case.stop, tag=case.tag, x_basis=case.x_basis)
        weights, den = reference(w, case.stop, tag=case.tag, x_basis=case.x_basis)
    qc.measure(range(6), range(6))
    return qc, weights, den, root


def events(rows: list[dict[str, int]]) -> list[int]:
    """Score every shot. Only the unused bit(s) specified by each marginal are summed out."""
    need(len(rows) == len(CASES), "batch size")
    result = []
    for case, counts in zip(CASES, rows, strict=True):
        need(set(counts) == set(BINS) and all(type(n) is int and n >= 0 for n in counts.values())
             and sum(counts.values()) == SHOTS, "raw bins")
        if case.readout is not None:
            result.append(counts[BINS[63 * case.readout]])
        elif case.stop == 3:
            result.append(sum(n for key, n in counts.items() if
                              (key[1:5].count("1") % 2 == 0 if case.x_basis else key[1:5] in ("0001", "1110"))))
        else:
            result.extend(counts[BINS[j]] + counts[BINS[j + 32]] for j in (12, 15))
    return result


def histogram(memory: str) -> dict[str, int]:
    need(type(memory) is str and len(memory) == SHOTS * 6 and set(memory) <= {"0", "1"}, "shot memory")
    raw = Counter(memory[i:i + 6] for i in range(0, len(memory), 6))
    return {key: raw[key] for key in BINS}


def decision(backend: str, rows: list[dict[str, int]]) -> dict[str, Any]:
    """Positive slack on every registered inequality is required."""
    observed = events(rows)
    right, wrong, split, z, x, read = FORECAST[backend]
    expected = [right, wrong, wrong, right, right, wrong] + [split] * 4 + [z, x, read, read]
    p = [Fraction(n, SHOTS) for n in observed]
    r = Fraction(1, 40)
    c, noise, tag = p[0] - p[2], p[0] - p[4], p[6] - p[8]
    separation = c - max(abs(noise), abs(tag)) - 4 * r
    witness = p[10] + p[11] - 1 - 2 * r
    slack = {
        "hits": min(p[0], p[3], p[4]) - r - Fraction(4, 5),
        "tag_low": min(p[6:10]) - r - Fraction(7, 20),
        "tag_high": Fraction(3, 5) - max(p[6:10]) - r,
        "switch": c - 2 * r - Fraction(7, 10),
        "noise": Fraction(3, 20) - abs(noise) - 2 * r,
        "dephased": Fraction(3, 20) - abs(tag) - 2 * r,
        "gap": separation - Fraction(11, 20),
        "midpoint": witness - Fraction(13, 20),
        "readout": min(p[12:]) - r - Fraction(4, 5),
    }
    return {"events": observed, "forecast": expected,
            "max_abs_error": max(abs(a - b) for a, b in zip(observed, expected, strict=True)),
            "C": str(c), "N": str(noise), "T": str(tag), "guarded_gap": str(separation),
            "guarded_mid": str(witness), "slack": {k: str(v) for k, v in slack.items()},
            "verdict": "PASS" if min(slack.values()) > 0 else "FAIL"}
