"""schwinger-n4-v3. DRAFT for review. Only local, pinned calibration snapshots can run.

Keep the v1 scoring code. Bind the six science records and one record per probe to
one expanded manifest and one chain. On replay rebuild the entire proposed batch
from the trusted snapshot and registration, taking only counts and provenance
from the file. No registration drift, abbreviated run or hardware result accepted.
"""

from __future__ import annotations

from collections import Counter
from collections.abc import Iterable
from copy import deepcopy
from decimal import Decimal, localcontext
from fractions import Fraction
from math import ceil, log, sqrt
from typing import Any

from simtheory.quantum import hardware as hw
from simtheory.quantum import record as R
from simtheory.quantum import schwinger_hw as H
from simtheory.quantum import schwinger_v1 as V
from simtheory.quantum.schwinger_noise import PREREG_NOISE

Data = dict[str, Any]
Pair = tuple[int, int]
PROBE_SCHEMA = "simtheory.schwinger_cz_echo/1"

PREREG_V3: Data = {
    **deepcopy(V.PREREG),
    "id": "schwinger-n4-v3",
    "status": "DRAFT",
    "prior": [
        "v1 ibm_kingston dcluafu3bgfs73dsjv50 FAIL 16/17 (A at 4), closed",
        "v2 ibm_fez dcmi4me3bgfs73dtg670 FAIL 16/17 (C at 6), closed",
        "schwinger-n4-noise-v1, Fez layout, one seed: r=0.004 PASS, r=0.008 FAIL. No fitted threshold.",
    ],
    "question": (
        "Do all 17 conditional science checks pass, and where do the isolated-pair echo intervals fall "
        "relative to the two simulation reference rates? The comparison is descriptive."
    ),
    "manifest": (
        "One job, same shots throughout. Six science circuits in tick order, all0 then all1 for each tick in "
        "tick order, then four probes per distinct unordered physical CZ edge in lexicographic order. Count "
        "every science CZ including routing, across all six layouts. Probe order (k,input) = (0,00), (0,11), "
        "(64,00), (64,11). Before submission bind every circuit text, hash, measurement map and index. "
        "Every record binds the entire manifest. Publish all counts, attempts, calibration and chain."
    ),
    "retry": (
        "One submission maximum. Journal intent before sending and job ID immediately. Never cancel or repeat. "
        "Wait for that job only. Reconcile uncertain submission with the provider, retrieve only the same ID. "
        "Persist raw data before scoring. Publish even on error, cancellation, partial, excess or invalid data. "
        "Any incomplete or invalid batch is INVALID, with no second draw. Report recoverable science separately. "
        "No diagnostic value, precision or verdict authorizes exclusion, retuning or a retry."
    ),
    "probe": {
        "k": 64,
        "construction": (
            "Prepare 00 or X on both for 11, H on both, barrier, k repetitions of CZ then barrier, H on both, "
            "measure lower physical index to c[0], higher to c[1]. Fixed pair, optimization 0, routing disabled. "
            "Reject any missing, extra, rerouted or non-CZ entangler before execution."
        ),
        "estimate": (
            "A=(n00-n11)/N on all shots. Ck=(A(k,00)-A(k,11))/2. For independent pair depolarization with "
            "average infidelity r, C64/C0=(1-4r/3)^64. Invert as 3/4*(1-(C64/C0)^(1/64)). Finite-sample "
            "ratio and root bias, coherent buildup or cancellation, changing SPAM and context can distort it."
        ),
        "uncertainty": (
            "For M pairs use e=ceil(sqrt(2*N*ln(160*M)))/N, simultaneous 95% Hoeffding over 4M arms. "
            "If min(C0,C64)<=e or C64>C0 mark UNRESOLVED. Else invert [(C64-e)/(C0+e), "
            "min(1,(C64+e)/(C0-e))] in reverse order. Strict comparisons on ratios before rounding."
        ),
        "low": "0.004",
        "high": "0.008",
        "aggregation": (
            "LOW only if all upper endpoints are below low, HIGH only if all lower endpoints exceed high. "
            "Any UNRESOLVED pair makes the reading UNRESOLVED. All other cases including ties are OPEN. "
            "Show every pair and occurrence count. No weighting or selection for the decision."
        ),
    },
    "reading": {
        "LOW": {
            "PASS": "Agreement with LOW echo proxies on every pair.",
            "FAIL": "Miss with LOW echo proxies on every pair. This result alone does not reject the noise model.",
        },
        "HIGH": {
            "PASS": "Agreement with HIGH echo proxies on every pair.",
            "FAIL": "Miss with HIGH echo proxies on every pair. The cause remains undetermined.",
        },
        "OPEN": {"PASS": "agreement, noise comparison inconclusive", "FAIL": "miss, noise comparison inconclusive"},
        "UNRESOLVED": {"PASS": "agreement, proxy unresolved", "FAIL": "miss, proxy unresolved"},
    },
    "snapshot": {
        "calibrations": deepcopy(PREREG_NOISE["calibration_blake2b"]),
        "aer": "0.18.4",
        "seed": 2026,
    },
}


def _require(ok: bool, message: str) -> None:
    if not ok:
        raise ValueError(message)


def _counts(raw: dict[str, int], width: int) -> None:
    _require(R._bits_ok(raw, width) and all(type(n) is int for n in raw.values())
             and sum(raw.values()) == PREREG_V3["shots"], f"invalid {width}-bit counts or shot total")


def _rate(ratio: Fraction) -> str:
    """Nine decimal places for publication only. The cut points use exact rational powers."""
    with localcontext() as ctx:
        ctx.prec = 40
        x = Decimal(ratio.numerator) / Decimal(ratio.denominator)
        return format(Decimal("0.75") * (1 - x ** (Decimal(1) / PREREG_V3["probe"]["k"])), ".9f")


def _band(lower_ratio: Fraction, upper_ratio: Fraction) -> str:
    p = PREREG_V3["probe"]
    if lower_ratio > (1 - 4 * Fraction(p["low"]) / 3) ** p["k"]:
        return "LOW"
    if upper_ratio < (1 - 4 * Fraction(p["high"]) / 3) ** p["k"]:
        return "HIGH"
    return "OPEN"


def estimate(arms: list[dict[str, int]], pairs: int) -> Data:
    """One pair in manifest order. No charge filtering. A noisy or inverted echo is still data."""
    _require(len(arms) == 4 and type(pairs) is int and pairs >= 1, "need four arms and a positive pair count")
    n = PREREG_V3["shots"]
    for raw in arms:
        _counts(raw, 2)
    a, b, c, d = [raw.get("00", 0) - raw.get("11", 0) for raw in arms]
    c0, ck = Fraction(a - b, 2 * n), Fraction(c - d, 2 * n)
    # Each arm is a mean of N values in [-1,1]. Union bound 8M exp(-N e^2/2) <= 0.05.
    e = Fraction(ceil(sqrt(2 * n * log(160 * pairs))), n)
    out: Data = {"C0": R.frac(c0), "C64": R.frac(ck), "epsilon": R.frac(e)}
    if min(c0, ck) <= e or ck > c0:
        return dict(out, band="UNRESOLVED", r=None, interval=None)
    lo, hi = (ck - e) / (c0 + e), min(Fraction(1), (ck + e) / (c0 - e))
    return dict(out, band=_band(lo, hi), r=_rate(ck / c0), interval=[_rate(hi), _rate(lo)])


def reading(verdict: str, bands: list[str]) -> Data:
    """Secondary interpretation, after the primary verdict has been computed."""
    table = PREREG_V3["reading"]
    _require(verdict in ("PASS", "FAIL") and bool(bands) and all(b in table for b in bands), "no reading")
    if "UNRESOLVED" in bands:
        band = "UNRESOLVED"
    else:
        band = bands[0] if len(set(bands)) == 1 else "OPEN"
    return {"primary": verdict, "band": band, "interpretation": table[band][verdict]}


def cz_uses(circuits: Iterable[Any]) -> Counter[Pair]:
    """Physical wires of every entangling operation, including any introduced during routing."""
    uses: Counter[Pair] = Counter()
    for tc in circuits:
        for inst in tc.data:
            if inst.operation.name == "barrier" or len(inst.qubits) < 2:
                continue
            _require(inst.operation.name == "cz" and len(inst.qubits) == 2, "expected only CZ entanglers")
            a, b = sorted(tc.find_bit(q).index for q in inst.qubits)
            uses[a, b] += 1
    return uses


def probe(backend: Any, pair: Pair, k: int, bit: int) -> Any:
    """A balanced X-basis echo. Literal CZ count and physical map are checked after compilation."""
    from qiskit import QuantumCircuit, qasm3, transpile

    _require(k in (0, PREREG_V3["probe"]["k"]) and bit in (0, 1) and pair[0] < pair[1], "bad probe recipe")
    _require(pair in backend.target["cz"], "unsupported physical CZ pair")
    circuit = QuantumCircuit(2, 2, name=f"echo_{pair[0]}_{pair[1]}_{k}_{bit}")
    if bit:
        circuit.x([0, 1])
    circuit.h([0, 1])
    circuit.barrier()
    for _ in range(k):
        circuit.cz(0, 1)
        circuit.barrier()
    circuit.h([0, 1])
    circuit.measure([0, 1], [0, 1])
    tc = transpile(circuit, backend, initial_layout=list(pair), optimization_level=0, routing_method="none",
                   seed_transpiler=PREREG_V3["compile"]["seed_transpiler"])
    active = {tc.find_bit(q).index for inst in tc.data for q in inst.qubits}
    _require(active == set(pair) and cz_uses([tc]) == Counter({pair: k})
             and V.measure_map(qasm3.dumps(tc), 2) == list(pair), "probe layout or CZ count changed")
    _require(H.distance(tc, {3 * bit: 1}) <= float(V.AUDIT_LIMIT), "probe failed noiseless audit")
    return tc


def prepare(backend: Any) -> tuple[list[Any], list[Data], list[Data], Data]:
    """Extend the original 18 in place in the submission order, never by a second sample call."""
    from qiskit import qasm3

    p = PREREG_V3
    _require(backend.name in p["snapshot"]["calibrations"], "v3 is snapshot-only")
    circuits, blocks, man = H.prepare(backend, p)
    uses = cz_uses(circuits[:len(blocks)])
    _require(len(circuits) == 18 and len(blocks) == 6 and bool(uses), "incomplete science plan")
    probes = []
    for pair, count in sorted(uses.items()):
        for k in (0, p["probe"]["k"]):
            for bit in (0, 1):
                tc = probe(backend, pair, k, bit)
                text = qasm3.dumps(tc)
                digest = R.blake(text.encode())
                info = {"index": len(circuits), "pair": list(pair), "science_uses": count,
                        "k": k, "input": str(bit) * 2, "qasm3": text, "qasm3_blake2b": digest}
                man["circuits"].append(["echo", [k, str(bit) * 2], digest, list(pair)])
                probes.append(info)
                circuits.append(tc)
    return circuits, blocks, probes, man


def check_snapshot(name: str, calibration: bytes | None, software: Data) -> None:
    snapshot = PREREG_V3["snapshot"]
    _require(calibration is not None and R.blake(calibration) == snapshot["calibrations"].get(name),
             "missing or changed snapshot calibration")
    pins = dict(PREREG_V3["software"], qiskit_aer=snapshot["aer"])
    _require(hw.SEED_SIMULATOR == snapshot["seed"] and all(software.get(k) == v for k, v in pins.items()),
             "wrong simulator seed or software versions")


def records_from(blocks: list[Data], probes: list[Data], counts: list[dict[str, int]], backend: Data,
                 software: Data) -> list[Data]:
    """Use v1.build/evaluate for the primary. Every fourth probe closes one pair, the last closes the job."""
    p = PREREG_V3
    offset = 3 * len(blocks)
    _require(len(counts) == offset + len(probes) and len(probes) > 0 and len(probes) % 4 == 0,
             "missing or extra results")
    for i, raw in enumerate(counts):
        _counts(raw, 4 if i < offset else 2)
    records = H.records_from(blocks, counts[:offset], backend, software, p)
    primary = "PASS" if all(r["result"]["pass"] for r in records) else "FAIL"
    bands = []
    for i, circuit in enumerate(probes, start=offset):
        rec: Data = {
            "schema": PROBE_SCHEMA, "contract": V.CONTRACT, "prereg_hash": records[0]["prereg_hash"],
            "backend": backend, "software": software, "shots": p["shots"], "circuit": circuit,
            "raw_counts": dict(sorted(counts[i].items())), "parent": records[-1]["record_hash"],
        }
        if (i + 1 - offset) % 4 == 0:
            rec["estimate"] = estimate(counts[i - 3:i + 1], len(probes) // 4)
            bands.append(rec["estimate"]["band"])
        if i + 1 == len(counts):
            rec["reading"] = reading(primary, bands)
        rec["record_hash"] = R.record_hash(rec)
        records.append(rec)
    return records


def _replay(records: list[Data], calibration: bytes | None) -> str:
    """Exact snapshot replay of the plan, not a redraw. Check the submitted chain before reconstruction."""
    p = PREREG_V3
    n = len(p["ticks"])
    _require(len(records) > n and R.canonical(records[0]["prereg"]) == R.canonical(p), "wrong or incomplete v3")
    backend, software = records[0]["backend"], records[0]["software"]
    problems = V._backend_problems(backend, software, p)
    _require(not problems, str(problems))
    _require(backend["kind"] == "fake-snapshot" and backend["job"].startswith("aer-local:")
             and bool(backend["job"].removeprefix("aer-local:").strip())
             and backend["attempts"] == [{"job": backend["job"], "state": "DONE"}]
             and backend["eligible"] == [] and backend["pending_jobs"] == 0, "v3 requires one local job")
    name = backend["name"]
    check_snapshot(name, calibration, software)
    _require(backend["calibration_blake2b"] == p["snapshot"]["calibrations"][name], "wrong calibration hash")
    parent = None
    for i, r in enumerate(records):
        _require(r["parent"] == parent and r["record_hash"] == R.record_hash(r), f"chain mismatch at record {i}")
        _require(r["backend"] == backend and r["software"] == software, f"job or software changed at record {i}")
        parent = r["record_hash"]

    # The name has already matched the registered snapshot list. No arbitrary backend lookup.
    device, kind = hw.get_backend(name)
    _require(kind == "fake-snapshot" and device.name == name and hw.calibration_blob(device) == calibration,
             "replay backend differs from the snapshot")
    _, blocks, probes, man = prepare(device)
    _require(backend["manifest_blake2b"] == R.blake(R.canonical(man)), "full manifest mismatch")
    # Fresh independent audit in H.prepare. A different BLAS can give a different
    # last bit of the original residual. Check its bound, not platform equality.
    for row, block in zip(records[:n], blocks, strict=True):
        residual = row["circuit"]["audit_max_abs_diff"]
        _require(isinstance(residual, str) and 0 <= Fraction(residual) <= V.AUDIT_LIMIT, "bad circuit audit")
        block["circuit"]["audit_max_abs_diff"] = residual
    counts = [r["raw_counts"] for r in records[:n]]
    counts.extend(r["readout"][fill] for r in records[:n] for fill in ("all0", "all1"))
    counts.extend(r["raw_counts"] for r in records[n:])
    expected = records_from(blocks, probes, counts, backend, software)
    # Byte comparison also distinguishes JSON booleans from integers and forbids unbound fields.
    for i, (stored, rebuilt) in enumerate(zip(records, expected, strict=True)):
        _require(R.canonical(stored) == R.canonical(rebuilt), f"record {i} differs from replay")
    return str(expected[-1]["reading"]["primary"])


def accept(records: list[Data], calibration: bytes | None) -> tuple[str, list[str]]:
    """Validate a snapshot including exact regenerated probe texts, all maps, statistics and links."""
    try:
        return _replay(records, calibration), []
    except (Exception, SystemExit) as exc:  # H.prepare also uses SystemExit for a failed circuit audit
        return "INVALID", [f"v3 replay: {type(exc).__name__}: {exc}"]
