"""WE-AB-4. Offline four-site Z4 ring. No client, credential or submission path."""

from __future__ import annotations

import argparse
import math
import platform
import sys
from collections import Counter
from copy import deepcopy
from fractions import Fraction as F
from importlib.metadata import version
from pathlib import Path
from typing import Any

from simtheory.contracts.lattice_em import EMState
from simtheory.contracts.quantum_walk import ZERO, norm2
from simtheory.contracts.quantum_walk_gauge import EMPTY, GaugeWalk, Layer, Links
from simtheory.quantum.gauge_packet import SNAPSHOTS
from simtheory.quantum.ibm_readonly import Reject, digest, encode, need, parse
from simtheory.quantum.schwinger_hw import distance
from simtheory.quantum.weab2_batch import device, save

Data = dict[str, Any]
ROOT = Path(__file__).resolve().parents[3]
REG_FILE = ROOT / "runs/2026-12-30_gauge_walk_hw4_REGISTRATION.md"
REG = "8cdd80038c933d0db18d7baca20484941835e35f9b9bcf9a3edc86be505ab081"
EVIDENCE = ROOT / "runs/quantum/2026-12-30_gauge_walk_hw4.json"
LOCAL_SHA = "fb484f0e1c55021fcc83b9c89c2f90247762ae6d58bea4fb3964fe1a8eefc6da"
PINS = {"numpy": "2.3.5", "qiskit": "2.6.3", "qiskit-aer": "0.18.4",
        "qiskit-ibm-runtime": "0.53.0", "qiskit-qasm3-import": "0.6.0"}
DEVICES = ("fake_fez", "fake_kingston")
MANIFEST = dict.fromkeys(DEVICES, "89f5bd267fc212a55bd887867e52d4ee2bf680253990caa9cd35c26858ece270")
LAYOUT = (2, 3, 4)
N, SEED, LIMIT, GRID = 3072, 20261230, 19, 10**9
NAMES = tuple(f"k{k}{s}" for k in range(2, 7) for s in ("z", "p")) + ("all0", "all1")
EVENT = (0, 0, 5, 5, 2, 2, 5, 5, 0, 0, 0, 7)
RING = tuple((-j % 4, j) for j in range(4))
BENDS = tuple((x, (y+1) % 4) for x, y in RING)
MIX = Layer(mix=True, routes={p: (3, 2, 0, 1) for p in RING})
TURN = Layer(routes={p: (2, 3, 1, 0) for p in BENDS})


def registration() -> list[list[int]]:
    raw = REG_FILE.read_bytes().replace(b"\r\n", b"\n")
    need(digest(raw) == REG, "registration")
    need((N, SEED, LIMIT, GRID, LAYOUT) == (3072, 20261230, 19, 10**9, (2, 3, 4)), "settings")
    need(all(h.encode() in raw for model in DEVICES for h in SNAPSHOTS[model]), "device pins")
    rows = [s.split("|") for s in raw.decode().splitlines() if s.startswith(("| k", "| all"))]
    need(tuple(r[1].strip() for r in rows) == NAMES and tuple(int(r[3]) for r in rows) == EVENT, "order")
    return [[int(s) for s in r[2].split()] for r in rows]


def software() -> Data:
    need(platform.python_implementation() == "CPython" and sys.version_info[:2] == (3, 12)
         and {k: version(k) for k in PINS} == PINS, "software")
    return dict(PINS, python=platform.python_version())


def snapshot(f: int) -> EMState:
    need(type(f) is int and f in (0, 2), "flux")
    em = EMState.vacuum(4, 4)
    em.bz[3][0], em.bz[1][3] = f, -f
    return em


def step(w: GaugeWalk) -> GaugeWalk:
    """One Hadamard and two radius-one ticks. Only the contracts update state."""
    return w.step(MIX).step(TURN)


def edge(links: Links, j: int, c: int) -> int:
    p, a = links.hop(RING[j], 1-c)
    q, b = links.hop(p, 2+c)
    need(q == RING[(j+1-2*c) % 4], "ring geometry")
    return (a+b) % 4


def predict(f: int, k: int) -> tuple[Links, list[int], str]:
    """Audit the exact walk in both gauges. No simulator or registered histogram enters."""
    em = snapshot(f)
    root = em.state_root()
    chi = tuple((f//2 * (y//2),)*4 for y in range(4))
    w = GaugeWalk.start(Links.from_em(em), {RING[0]: (ZERO, ZERO, (1, 0), ZERO)})
    v = w.gauge(chi)
    for links, expected in ((w.links, [0, 0, 0, f]), (v.links, [0, f//2, 0, f//2])):
        need(all(links.curl(x, y) == val % 4 for y, row in enumerate(em.bz)
                 for x, val in enumerate(row)), "curl")
        forward = [edge(links, j, 0) for j in range(4)]
        need(forward == expected and sum(forward) % 4 == f and
             all(edge(links, j, 1) == -forward[j-1] % 4 for j in range(4)), "oriented links")
    need(type(k) is int and 2 <= k <= 6, "walk length")
    for i in range(1, k+1):
        old = w
        for layer, support, tick in ((MIX, BENDS, 2*i-1), (TURN, RING, 2*i)):
            a, b = w.step(layer), v.step(layer)
            need(a.unstep(layer) == w and b.unstep(layer) == v, "inverse")
            w, v = a, b
            need(w.t == tick and w.mixes == i and set(w.cells) <= set(support)
                 and w.weight() == v.weight() == w.denominator == 1 << i and w.gauge(chi) == v, "walk invariant")
        need(w == step(old), "macro step")
    weights = [norm2(w.cells.get(p, EMPTY)[d]) for d in (2, 3) for p in RING]
    need(em.state_root() == root and sum(weights) == w.denominator and N % w.denominator == 0, "readout")
    return v.links, [n*N//w.denominator for n in weights], root.hex()


def circuit(links: Links, steps: int) -> Any:
    """Compile the link action on all basis states, even for an initially empty site."""
    from qiskit import QuantumCircuit

    need(type(steps) is int and 1 <= steps <= 6, "steps")
    d = edge(links, 1, 0)
    need(d in (0, 1) and all(edge(links, j, c) == d*((j & 1)-c) % 4
                             for j in range(4) for c in (0, 1)), "unsupported gauge")
    qc = QuantumCircuit(3, 3)
    for _ in range(steps):
        qc.h(2)
        if d:
            qc.s(0)
            qc.sdg(2)
        qc.cx(0, 1)
        qc.cx(2, 1)
        qc.x(0)
        qc.barrier()
    qc.measure(range(3), range(3))
    return qc


def build(i: int) -> tuple[Any, list[int], str | None]:
    from qiskit import QuantumCircuit

    need(type(i) is int and 0 <= i < len(NAMES), "case")
    if i < 10:
        links, counts, root = predict(2*(i % 2), 2+i//2)
        return circuit(links, 2+i//2), counts, root
    qc = QuantumCircuit(3, 3)
    if i == 11:
        qc.x(range(3))
    qc.measure(range(3), range(3))
    return qc, [N if j == 7*(i-10) else 0 for j in range(8)], None


def audit(obj: Any, i: int, ideal: list[int], native: bool) -> None:
    wires = LAYOUT if native else (0, 1, 2)
    k = 2+i//2 if i < 10 else 0
    edges: list[tuple[int, ...]] = []
    measured: list[tuple[int, int]] = []
    barriers = 0
    need(obj.num_clbits == 3 and [(r.name, len(r)) for r in obj.cregs] == [("c", 3)], "register")
    for inst in obj.data:
        op = inst.operation.name
        q = tuple(obj.find_bit(bit).index for bit in inst.qubits)
        need(set(q) <= set(wires), "active wires")
        if op == "measure":
            need(len(q) == len(inst.clbits) == 1, "measure")
            measured.append((q[0], obj.find_bit(inst.clbits[0]).index))
            continue
        need(not measured and not inst.clbits, "readout boundary")
        if op == "barrier":
            barriers += 1
            need(set(q) == set(wires) and len(edges) == 2*barriers, "step boundary")
        elif len(q) == 2:
            need(op == ("cz" if native else "cx"), "entangler")
            edges.append(q)
        else:
            allowed = ("rz", "sx", "x") if native else ("h", "s", "sdg", "x")
            need(len(q) == 1 and op in allowed, "basis")
    need(sorted(measured) == list(zip(wires, range(3), strict=True)), "measurement map")
    need(barriers == k and edges == [(wires[0], wires[1]), (wires[2], wires[1])]*k, "controlled shifts")
    need(distance(obj, {j: F(x, N) for j, x in enumerate(ideal)}) <= 1e-9, "circuit vs contract")


def manifest(rows: list[Data]) -> str:
    entries: list[list[Any]] = []
    for name, row in zip(NAMES, rows, strict=True):
        hashes = [digest(s.encode()) for s in row["qasm3"]]
        need(name == row["case"] and len(hashes) == 2 and row["sha256"] == hashes, "QASM identity")
        entries.append([name, *hashes, N])
    return digest(encode(entries))


def compile_rows(backend: Any, parsed: dict[str, Any] | None = None) -> tuple[list[Any], list[Data]]:
    from qiskit import qasm3, transpile

    need(backend.name in DEVICES, "fake target")
    if parsed is None:
        parsed = {}
    registered = registration()
    circuits: list[Any] = []
    rows: list[Data] = []
    for i, name in enumerate(NAMES):
        qc, counts, root = build(i)
        need(counts == registered[i], "integer prediction " + name)
        tc = transpile(qc, backend, initial_layout=list(LAYOUT), optimization_level=0,
                       routing_method="none", seed_transpiler=11)
        need(tc.layout.final_index_layout() == list(LAYOUT), "layout")
        texts = [qasm3.dumps(obj) for obj in (qc, tc)]
        for native, obj in enumerate((qc, tc)):
            audit(obj, i, counts, bool(native))
            # The targets can emit identical text. Parse each distinct export once per run.
            text = texts[native]
            if text not in parsed:
                parsed[text] = qasm3.loads(text)
            audit(parsed[text], i, counts, bool(native))
        rows.append(dict(case=name, em_root=root, ideal=counts, qasm3=texts,
                         sha256=[digest(s.encode()) for s in texts],
                         depth=[qc.depth(), tc.depth()], operations=dict(tc.count_ops())))
        circuits.append(tc)
    return circuits, rows


def budget(inclusive_ps: list[int]) -> Data:
    shots = N*len(NAMES)
    need(len(inclusive_ps) == len(NAMES) and all(type(t) is int and 0 < t <= 400_000_000
                                                for t in inclusive_ps), "inclusive shot")
    serial = 2_000_000 + (sum(inclusive_ps)*N + 999_999)//1_000_000
    baseline = 2_000_000 + 350*shots
    upper = 4_000_000 + 400*shots
    need(max(serial, baseline) <= upper <= LIMIT*10**6 < 20_000_000, "planning ceiling")
    return dict(inclusive_ps=inclusive_ps, serial_us=serial, baseline_us=baseline, upper_us=upper)


def timing(backend: Any, circuits: list[Any]) -> Data:
    def seconds(x: Any, virtual: bool = False) -> F:
        need(type(x) in (int, float) and math.isfinite(x) and (x > 0 or (virtual and x == 0)), "duration")
        return F(str(x))

    table = {op: dict(backend.target[op]) for op in ("reset", "measure", "sx", "x", "rz", "cz")}
    start = seconds(backend.default_rep_delay) + sum(seconds(table["reset"][q,].duration) for q in LAYOUT)
    times: list[int] = []
    for tc in circuits:
        total = start
        for inst in tc.data:
            op = inst.operation.name
            if op != "barrier":
                qargs = tuple(tc.find_bit(q).index for q in inst.qubits)
                total += seconds(table[op][qargs].duration, op == "rz")
        times.append(math.ceil(total * 10**12))
    return budget(times)


def wilson(k: int, n: int = N) -> tuple[F, F]:
    """z=7/2. Directed rounding by the ceiling of the scaled square root."""
    need(type(k) is type(n) is int and 0 <= k <= n and n > 0, "binomial inputs")
    center, den = (8*k+49)*GRID, 8*n+98
    r = 49*GRID**2 * (49*n+16*k*(n-k))
    s = math.isqrt(r//n)
    s += int(n*s*s < r)
    return F((center-s)//den, GRID), F((center+s+den-1)//den, GRID)


def fit(counts: list[int], support: set[int], event: int) -> Data:
    """Multinomial MLE for uniform support plus a uniform replacement on all 8 words."""
    m = len(support)
    off = N - sum(counts[i] for i in support)
    rate = min(F(1), F(8*off, (8-m)*N))
    q = [rate/8 + ((1-rate)/m if i in support else 0) for i in range(8)]
    tv = sum(abs(F(k, N)-x) for k, x in zip(counts, q, strict=True))/2
    return {"off": off, "lambda": str(rate), "event": str(q[event]), "tv": str(tv)}


def noise_shape(counts: list[list[int]]) -> Data:
    errors = one = 0
    for i in (4, 9):
        for word, count in enumerate(counts[i]):
            d = (word ^ EVENT[i]).bit_count()
            if d:
                errors += count
                one += count * int(d == 1)
    if not errors:
        return dict(errors=0, one=0, verdict="INCONCLUSIVE")
    low, high = wilson(one, errors)
    return dict(errors=errors, one=one, L=str(low), U=str(high), verdict="PASS" if low > F(3, 7) else "FAIL")


def score(counts: list[list[int]]) -> Data:
    ideal = registration()
    need(type(counts) is list and len(counts) == len(NAMES), "batch")
    rows: list[Data] = []
    slack: dict[str, F] = {}
    lo: dict[str, F] = {}
    hi: dict[str, F] = {}
    wrong: dict[str, F] = {}
    for i, (name, h, ref, event) in enumerate(zip(NAMES, counts, ideal, EVENT, strict=True)):
        need(type(h) is list and len(h) == 8 and all(type(x) is int and x >= 0 for x in h)
             and sum(h) == N, "eight-bin counts")
        lo[name], hi[name] = wilson(h[event])
        p = F(ref[event], N)
        tv = F(sum(abs(x-y) for x, y in zip(h, ref, strict=True)), 2*N)
        slack[name+"/band"] = F(1, 5) + min(lo[name]-p, p-hi[name])
        slack[name+"/tv"] = F(18, 100)-tv
        row = dict(case=name, counts=h, word=event, L=str(lo[name]), U=str(hi[name]), tv=str(tv),
                   coherent=fit(h, {j for j in range(8) if ref[j]}, event))
        if i < 10:
            allowed = set(range((i//2) % 2, 8, 2))
            blind = fit(h, allowed, event)
            wrong[name] = wilson(blind["off"])[1]
            slack[name+"/parity"] = F(12, 100)-wrong[name]
            row.update(parity_U=str(wrong[name]), blind=blind)
            if i % 2:
                row["zero_flux"] = fit(h, {j for j in range(8) if ideal[i-1][j]}, event)
        rows.append(row)
    gaps: dict[str, str] = {}
    for a, b, threshold in (("k4z", "k4p", 45), ("k6p", "k6z", 45), ("k3z", "k3p", 25), ("k5z", "k5p", 25)):
        key = a+"-"+b
        delta = lo[a]-hi[b]
        gaps[key] = str(delta)
        slack[key] = delta-F(threshold, 100)
        if threshold == 45:
            slack[a+"/bright"] = lo[a]-F(3, 4)
            slack[key+"/blind"] = delta-F(1, 8)
    repeat = max(hi["k2z"]-lo["k2p"], hi["k2p"]-lo["k2z"])
    bound = hi["k4p"] + F(7, 4)*wrong["k4p"]
    slack["repeat"] = F(12, 100)-repeat
    slack["zero_flux"] = F(3, 4)-bound
    return dict(rows=rows, gaps=gaps, repeat_U=str(repeat), zero_flux_U=str(bound),
                slack={k: str(v) for k, v in slack.items()}, diagnostic=noise_shape(counts),
                verdict="PASS" if min(slack.values()) > 0 else "FAIL")


def evaluate(words: list[str]) -> Data:
    """One octal digit per shot, preserving leading zero words and order."""
    need(type(words) is list and len(words) == len(NAMES)
         and all(type(s) is str and len(s) == N and set(s) <= set("01234567") for s in words), "raw memory")
    return score([[s.count(str(i)) for i in range(8)] for s in words])


def sample(sim: Any, circuits: list[Any]) -> Data:
    result = sim.run(circuits, shots=N, seed_simulator=SEED, memory=True, max_parallel_threads=1).result()
    need(result.success is True and len(result.results) == len(NAMES), "Aer batch")
    words: list[str] = []
    for i in range(len(NAMES)):
        bits = result.get_memory(i)
        need(len(bits) == N and all(len(b) == 3 and set(b) <= {"0", "1"} for b in bits), "Aer register")
        need(encode(Counter(bits)) == encode(result.get_counts(i)), "Aer histogram")
        words.append("".join(str(int(b, 2)) for b in bits))
    return dict(words=words, score=evaluate(words))


def rehearse() -> Data:
    """Both target compilations and budgets must pass before the first shot."""
    from qiskit_aer import AerSimulator

    registration()
    sw = software()
    targets: Data = {}
    batches: Data = {}
    parsed: dict[str, Any] = {}
    for name in DEVICES:
        backend, pins = device(name)
        circuits, rows = compile_rows(backend, parsed)
        need(manifest(rows) == MANIFEST[name], "manifest")
        batches[name] = backend, circuits
        targets[name] = dict(snapshot=pins, circuits=rows, timing=timing(backend, circuits),
                             manifest=MANIFEST[name])
    trials = {"ideal": sample(AerSimulator(method="density_matrix"), batches[DEVICES[0]][1])}
    for name, (backend, circuits) in batches.items():
        trials[name] = sample(AerSimulator.from_backend(backend, method="density_matrix"), circuits)
    return dict(kind="WE-AB-4/local", registration=REG, software=sw, layout=list(LAYOUT),
                shots=N, seed=SEED, qpu_seconds=0, targets=targets, trials=trials)


def replayable(data: Data) -> Data:
    """Ignore only the CPython patch number. Preserve order, all words and every other field."""
    out = deepcopy(data)
    py = out["software"]["python"]
    need(type(py) is str and py.startswith("3.12.") and py[5:].isascii() and py[5:].isdigit(), "CPython")
    out["software"]["python"] = "3.12"
    return out


def verify(data: Data) -> None:
    registered = registration()
    expected = dict(kind="WE-AB-4/local", registration=REG, software=dict(PINS, python="3.12"),
                    layout=list(LAYOUT), shots=N, seed=SEED, qpu_seconds=0)
    copy = replayable(data)
    targets, trials = copy.pop("targets"), copy.pop("trials")
    need(encode(copy) == encode(expected) and set(targets) == set(DEVICES)
         and set(trials) == {"ideal", *DEVICES}, "plan")
    for name in DEVICES:
        entry = targets[name]
        rows = entry["circuits"]
        need(entry["snapshot"] == SNAPSHOTS[name] and manifest(rows) == MANIFEST[name] == entry["manifest"],
             "snapshot or QASM")
        need(encode([row["ideal"] for row in rows]) == encode(registered), "ideal counts")
        times = entry["timing"]
        need(encode(budget(times["inclusive_ps"])) == encode(times), "timing")
        for i, row in enumerate(rows):
            root = predict(2*(i % 2), 2+i//2)[2] if i < 10 else None
            need(row["em_root"] == root, "EM root")
    for batch in trials.values():
        need(encode(batch["score"]) == encode(evaluate(batch["words"])), "scores")


def frozen() -> Data:
    raw = EVIDENCE.read_bytes().replace(b"\r\n", b"\n")
    need(digest(raw) == LOCAL_SHA, "evidence pin")
    data = parse(raw)
    verify(data)
    return data


def check_replay(data: Data) -> None:
    verify(data)
    need(encode(replayable(data)) == encode(replayable(frozen())), "seeded replay")


def report(data: Data) -> int:
    print("WE-AB-4 LOCAL", REG, "QPU s 0")
    for name, target in data["targets"].items():
        print(name, target["manifest"], target["timing"])
    failed = False
    for name, trial in data["trials"].items():
        s = trial["score"]
        print(name, s["verdict"], "lower gaps", s["gaps"], "shape", s["diagnostic"])
        for row in s["rows"]:
            print(row["case"], row["counts"], "word", row["word"], "L U TV",
                  *(f"{float(F(row[key])):.9f}" for key in ("L", "U", "tv")))
        print("minimum slack", min((F(x), k) for k, x in s["slack"].items()))
        failed |= s["verdict"] != "PASS"
    return int(failed)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--rehearse", type=Path, metavar="NEW_JSON")
    group.add_argument("--verify", type=Path, metavar="LOCAL_JSON")
    group.add_argument("--frozen", action="store_true")
    args = parser.parse_args()
    try:
        if args.frozen:
            return report(frozen())
        if args.rehearse:
            need(not args.rehearse.exists(), "fresh path required")
            data = rehearse()
            save(args.rehearse, data)
        else:
            data = parse(args.verify.read_bytes())
        check_replay(data)
        return report(data)
    except (Exception, KeyboardInterrupt) as exc:
        print("INVALID/HOLD", exc.code if isinstance(exc, Reject) else type(exc).__name__, file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
