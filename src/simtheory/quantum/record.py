"""Quantum experiment records: what a quantum "block" stores, and how anyone re-checks it.

Roadmap Phase 5: a quantum block is an experimental record, not a bit-exact state. It stores the
circuit hashes, the initial state, the backend and a hash of its calibration data, the shot count,
the raw counts, the readout-calibration counts and the pre-registered statistical test with its
result. Verification is statistical, but the *verdict* is exactly reproducible: this module needs
no qiskit and no numpy, does every distance in exact rational arithmetic, and draws its bootstrap
from a counter-based SplitMix64 stream, so every machine recomputes the same bytes.

The test (PREREG v2, frozen 2026-12-12 before any hardware time; v1 is in the run note and was
dropped after the snapshot dry run showed it would fail): Hadamard walk in the "steps-grow"
encoding (register y = number of right moves, x = 2y - t, increment only on the bits tick k can
reach), coin |L> start, t = 3, 4, 5, 6, 7, 8192 shots each. For one circuit, with p_hw the
measured histogram of y, q the exact quantum distribution (integer contract) and c the classical
binomial walk,

    S = TV(p_hw, q) - RATIO * TV(p_hw, c),      RATIO = 1/2

and the circuit passes if the bootstrap one-sided 99.5% upper bound of S is below 0. Budget: 1% false
passes per circuit, Bonferroni over five circuits, so any claim about the run holds at simultaneous 95%.
The percentile bootstrap is slightly liberal at the boundary, so the 99.5% quantile was calibrated by
simulation to keep the worst measured false-pass rate at 0.7% (experiments/quantum_bootstrap_coverage.py;
empirical support, not a guarantee: 14 of 2,000, Wilson 95% interval 0.42-1.17%) (hardware is
clearly closer to the quantum answer than to the classical one). The run passes if t = 3 passes
and at least three of t = 4, 5, 6, 7 pass.

Records chain: each holds the hash of the previous record of the same run, and its own hash is
BLAKE2b-256 over canonical JSON (sorted keys, no spaces, ASCII) of every other field.
"""

from __future__ import annotations

import bisect
import hashlib
import json
from fractions import Fraction
from math import comb
from typing import Any

from simtheory.contracts import quantum_walk as qw

SCHEMA = "simtheory.quantum_record/1"
CONTRACT = "CONTRACT_QuantumWalk_v0.1"

PREREG: dict[str, Any] = {
    "id": "hwalk-steps-grow-L-v2",
    "encoding": "steps-grow",
    "start": "L",
    "ticks": [3, 4, 5, 6, 7],
    "shots": 8192,
    "ratio": "1/2",
    "bootstrap": 1000,
    "quantile": "995/1000",
    "family": ("Bonferroni over the 5 circuits (1% false-pass budget per circuit, simultaneous 95%); the percentile "
               "bootstrap runs slightly liberal at the boundary (up to 1.3% at a nominal 99% bound), so the bound "
               "is taken at 99.5%, measured worst case 0.7% (experiments/quantum_bootstrap_coverage.py)"),
    "seed": 20261212,
    "min_others": 3,
    "device": "IBM Heron r2 or newer; Eagle-class devices excluded (the snapshot dry run fails there)",
    "policy": ("one job holding all circuits on the least busy eligible device at submission; a failed or cancelled "
               "job is logged and resubmitted unchanged; the first completed job is the result and is published "
               "whatever it shows; no mitigation, raw counts only"),
    "run_rule": "t=3 passes and at least 3 of t=4,5,6,7 pass",
}

# Replication 1 of the frozen test above (registered 2026-12-12 before any hardware time on a second device).
# PREREG v2 is unchanged: same circuits, shots, statistic, bound, seed and run rule. Only the device rule is
# narrowed, so that the second session cannot land on the device of the first run.
REPLICATION: dict[str, Any] = {
    "id": "hwalk-v2-replication-1",
    "of_prereg": "hwalk-steps-grow-L-v2",
    "of_prereg_hash": "e51d4ab6",   # first 8 hex digits; verify_replication checks the full hash in the records
    "first_run": {"device": "ibm_fez", "job": "dceq1vvamn1s73arur40",
                  "final_record_hash": "4af4d0e116f5e46cfb11988da3da4cc52242b7fdf635ce953e1d7c1d95ef89dd"},
    "exclude_devices": ["ibm_fez"],
    "device": ("the least busy operational IBM Heron r2 or newer device at submission, other than the excluded "
               "devices; if no such device is available nothing is submitted and the replication stays open"),
    "policy": ("one job holding all 15 circuits; no job of any kind on the chosen device beforehand; a failed or "
               "cancelled job is logged and resubmitted unchanged; the first completed job is the result and is "
               "published whatever it shows; no mitigation, raw counts only"),
    "verdict": ("REPLICATED if the run passes the PREREG v2 run rule (t=3 passes and at least 3 of t=4,5,6,7 "
                "pass); NOT REPLICATED otherwise. The number of circuits passing (0 to 5) is reported either way."),
    "reported_without_a_gate": ("per circuit: TV to quantum, TV to classical, S and its bound on both devices side "
                                "by side; two-qubit gate counts; readout fidelities. No claim is registered about "
                                "which device is better."),
    "claim_if_replicated": ("the pass is not specific to one device or one calibration session; still distribution "
                            "fidelity (level Q1) on 3 to 4 qubits, not coherence beyond it and not advantage"),
}

_MASK = (1 << 64) - 1


def replication_hash() -> str:
    return blake(canonical(REPLICATION))


def prereg_hash() -> str:
    return blake(canonical(PREREG))


# -- canonical bytes and hashes -----------------------------------------------------------
def canonical(obj: Any) -> bytes:
    return json.dumps(obj, sort_keys=True, separators=(",", ":"), ensure_ascii=True).encode()


def blake(data: bytes) -> str:
    return hashlib.blake2b(data, digest_size=32).hexdigest()


def record_hash(record: dict[str, Any]) -> str:
    return blake(canonical({k: v for k, v in record.items() if k != "record_hash"}))


def frac(x: Fraction) -> str:
    return f"{x.numerator}/{x.denominator}"


# -- exact targets --------------------------------------------------------------------------
def quantum_target(ticks: int, start: str = "sym") -> dict[int, Fraction]:
    """Exact distribution of y = (x + t) / 2 from the integer contract."""
    left, right = ((1, 0), (0, 0)) if start == "L" else ((1, 0), (0, 1))
    w = qw.run(ticks, left, right)
    return {(x + ticks) // 2: p for x, p in w.distribution().items() if p}


def classical_target(ticks: int) -> dict[int, Fraction]:
    return {y: Fraction(comb(ticks, y), 2 ** ticks) for y in range(ticks + 1)}


def tv(counts: dict[int, int], target: dict[int, Fraction]) -> Fraction:
    """Total variation between an empirical histogram and an exact distribution, exactly."""
    n = sum(counts.values())
    keys = set(counts) | set(target)
    return Fraction(sum(abs(Fraction(counts.get(k, 0), n) - target.get(k, Fraction(0))) for k in keys)) / 2


# -- deterministic bootstrap ----------------------------------------------------------------
def splitmix64(seed: int, i: int) -> int:
    z = (seed + (i + 1) * 0x9E3779B97F4A7C15) & _MASK
    z = ((z ^ (z >> 30)) * 0xBF58476D1CE4E5B9) & _MASK
    z = ((z ^ (z >> 27)) * 0x94D049BB133111EB) & _MASK
    return z ^ (z >> 31)


def bootstrap_upper(counts: dict[int, int], q: dict[int, Fraction], c: dict[int, Fraction],
                    ratio: Fraction, n_boot: int, quantile: Fraction, seed: int) -> Fraction:
    """One-sided upper bound of S = TV(p, q) - ratio * TV(p, c) by multinomial resampling.

    Draw k of resample b is outcome bisect(cum, (splitmix64(seed, b * n + k) * n) >> 64), so the
    stream is fixed by (seed, b, k) alone. Returns the ceil(quantile * n_boot)-th smallest S.
    """
    keys = sorted(counts)
    cum, run = [], 0
    for k in keys:
        run += counts[k]
        cum.append(run)
    n = run
    stats = []
    for b in range(n_boot):
        tally = [0] * len(keys)
        base = b * n
        for k in range(n):
            tally[bisect.bisect_right(cum, (splitmix64(seed, base + k) * n) >> 64)] += 1
        boot = {keys[i]: tally[i] for i in range(len(keys)) if tally[i]}
        stats.append(tv(boot, q) - ratio * tv(boot, c))
    stats.sort()
    idx = -(-quantile.numerator * n_boot // quantile.denominator) - 1
    return stats[idx]


def evaluate(counts: dict[int, int], ticks: int, start: str, prereg: dict[str, Any]) -> dict[str, Any]:
    q, c = quantum_target(ticks, start), classical_target(ticks)
    ratio, quant = Fraction(prereg["ratio"]), Fraction(prereg["quantile"])
    tq, tc = tv(counts, q), tv(counts, c)
    stat = tq - ratio * tc
    upper = bootstrap_upper(counts, q, c, ratio, prereg["bootstrap"], quant, prereg["seed"] + ticks)
    return {
        "tv_quantum": frac(tq),
        "tv_classical": frac(tc),
        "tv_quantum_vs_classical": frac(tv_exact(q, c)),
        "stat": frac(stat),
        "upper": frac(upper),
        "pass": upper < 0,
    }


def tv_exact(p: dict[int, Fraction], q: dict[int, Fraction]) -> Fraction:
    keys = set(p) | set(q)
    return Fraction(sum(abs(p.get(k, Fraction(0)) - q.get(k, Fraction(0))) for k in keys)) / 2


# -- counts in the record -------------------------------------------------------------------
def y_counts(raw: dict[str, int]) -> dict[int, int]:
    """Bitstrings as qiskit prints them (highest clbit first; clbit 0 = coin) -> counts of y."""
    out: dict[int, int] = {}
    for bits, n in raw.items():
        y = int(bits.replace(" ", ""), 2) >> 1
        out[y] = out.get(y, 0) + n
    return out


def build(ticks: int, raw_counts: dict[str, int], backend: dict[str, Any], circuit: dict[str, Any],
          readout: dict[str, Any], parent: str | None, prereg: dict[str, Any] | None = None,
          software: dict[str, str] | None = None) -> dict[str, Any]:
    prereg = PREREG if prereg is None else prereg
    counts = y_counts(raw_counts)
    rec: dict[str, Any] = {
        "schema": SCHEMA,
        "contract": CONTRACT,
        "prereg": prereg,
        "prereg_hash": blake(canonical(prereg)),
        "ticks": ticks,
        "start": prereg["start"],
        "encoding": prereg["encoding"],
        "shots": sum(raw_counts.values()),
        "backend": backend,
        "circuit": circuit,
        "raw_counts": dict(sorted(raw_counts.items())),
        "readout": readout,
        "software": software or {},
        "result": evaluate(counts, ticks, prereg["start"], prereg),
        "parent": parent,
    }
    rec["record_hash"] = record_hash(rec)
    return rec


def run_verdict(records: list[dict[str, Any]]) -> bool:
    """First pre-registered tick passes and at least `min_others` of the others pass."""
    if not records:
        return False
    ticks = records[0]["prereg"]["ticks"]
    passed = {r["ticks"]: r["result"]["pass"] for r in records}
    need = records[0]["prereg"].get("min_others", 2)
    return bool(passed.get(ticks[0])) and sum(bool(passed.get(t)) for t in ticks[1:]) >= need


def _bits_ok(raw: Any, width: int) -> bool:
    return isinstance(raw, dict) and all(
        isinstance(k, str) and len(k) == width and set(k) <= {"0", "1"} and isinstance(v, int) and v > 0
        for k, v in raw.items())


def verify(records: list[dict[str, Any]], recompute: bool = True,
           calibration: bytes | None = None) -> list[str]:
    """Re-check a run. Returns a list of problems (empty = valid). Pure Python, no qiskit.

    What this proves: every verdict follows from the stored counts under the frozen pre-registration, the
    records are complete, consistent and unaltered since hashing, and the stored circuit texts and
    calibration file are the ones hashed. What it cannot prove on its own: that IBM really produced the
    counts. For that, the job id is retrievable from IBM by anyone with access to the job, and the
    pre-registration hash and final record hash are anchored in public git history (see the run note).
    """
    problems: list[str] = []
    parent = None
    first = records[0] if records else {}
    for i, r in enumerate(records):
        tag = f"record {i} (t={r.get('ticks')})"
        if r.get("schema") != SCHEMA:
            problems.append(f"{tag}: unknown schema")
        if r.get("record_hash") != record_hash(r):
            problems.append(f"{tag}: record hash mismatch")
        if r.get("parent") != parent:
            problems.append(f"{tag}: parent link broken")
        if r.get("prereg_hash") != blake(canonical(r.get("prereg"))):
            problems.append(f"{tag}: prereg hash mismatch")
        if r.get("prereg") != PREREG:
            problems.append(f"{tag}: not the frozen pre-registration")
        if (r.get("contract"), r.get("start"), r.get("encoding")) != (CONTRACT, PREREG["start"], PREREG["encoding"]):
            problems.append(f"{tag}: contract, start or encoding differs from the pre-registration")
        if r.get("backend") != first.get("backend") or r.get("software") != first.get("software"):
            problems.append(f"{tag}: backend, job or software differs within the run")
        t = r.get("ticks")
        width = (t.bit_length() + 1) if isinstance(t, int) else -1
        if not _bits_ok(r.get("raw_counts"), width):
            problems.append(f"{tag}: raw counts are not {width}-bit strings with positive integer counts")
        elif r.get("shots") != sum(r["raw_counts"].values()) or r.get("shots") != PREREG["shots"]:
            problems.append(f"{tag}: shot count wrong")
        circ = r.get("circuit", {})
        for kind in ("logical", "transpiled"):
            text = circ.get(f"{kind}_qasm3")
            if not isinstance(text, str) or blake(text.encode()) != circ.get(f"{kind}_qasm3_blake2b"):
                problems.append(f"{tag}: {kind} circuit text missing or does not match its hash")
        ro = r.get("readout", {})
        nq = len(circ.get("physical_qubits", []))
        if ro.get("physical_qubits") != circ.get("physical_qubits") or not (
                _bits_ok(ro.get("all0"), nq) and _bits_ok(ro.get("all1"), nq)
                and sum(ro["all0"].values()) == sum(ro["all1"].values()) == r.get("shots")):
            problems.append(f"{tag}: readout calibration is not for this circuit's physical qubits")
        if recompute and not any(p.startswith(tag) for p in problems):
            want = evaluate(y_counts(r["raw_counts"]), r["ticks"], PREREG["start"], PREREG)
            if want != r.get("result"):
                problems.append(f"{tag}: result does not follow from the counts")
        parent = r.get("record_hash")
    if calibration is not None and blake(calibration) != first.get("backend", {}).get("calibration_blake2b"):
        problems.append("calibration file does not match the hash in the records")
    ticks = sorted(int(r.get("ticks", -1)) for r in records)
    if ticks != PREREG["ticks"]:
        problems.append(f"run covers ticks {ticks}, pre-registered {PREREG['ticks']}")
    return problems


def verify_replication(records: list[dict[str, Any]], calibration: bytes | None = None) -> list[str]:
    """Re-check a replication run: verify() in full, plus the replication's own device rule.

    The records must be real hardware (never a snapshot), on a device outside REPLICATION["exclude_devices"],
    from a job other than the first run's, and must carry the hash of the registered REPLICATION.
    """
    problems = verify(records, calibration=calibration)
    for i, r in enumerate(records):
        b = r.get("backend", {})
        tag = f"record {i} (t={r.get('ticks')})"
        if b.get("kind") != "hardware":
            problems.append(f"{tag}: a replication must be a hardware run")
        if not all(isinstance(b.get(k), str) and b.get(k) for k in ("name", "job")):
            problems.append(f"{tag}: device name or job id missing")
        if b.get("name") in REPLICATION["exclude_devices"]:
            problems.append(f"{tag}: device {b.get('name')} is excluded by the replication rule")
        if b.get("job") == REPLICATION["first_run"]["job"]:
            problems.append(f"{tag}: this is the first run's job, not a replication")
        if b.get("replication") != {"id": REPLICATION["id"], "hash": replication_hash()}:
            problems.append(f"{tag}: records do not carry the registered replication")
        if not str(r.get("prereg_hash", "")).startswith(REPLICATION["of_prereg_hash"]):
            problems.append(f"{tag}: not the pre-registration this replication is of")
    return problems


def load(path: str) -> list[dict[str, Any]]:
    with open(path) as f:
        return [json.loads(line) for line in f if line.strip()]


def dump(records: list[dict[str, Any]], path: str) -> None:
    with open(path, "w") as f:
        for r in records:
            f.write(json.dumps(r, sort_keys=True) + "\n")


def calibration_path(records_path: str) -> str:
    """Where the calibration snapshot of a run file is stored: <run>.calibration.json.gz next to <run>.jsonl.

    Never the same path string as the records file (aliases through links are not examined): a substring replace of ".jsonl" returned the input unchanged for a path
    without that suffix, and the calibration file then overwrote the records (Codex review of PR #28).
    """
    stem = records_path[: -len(".jsonl")] if records_path.endswith(".jsonl") else records_path
    return stem + ".calibration.json.gz"
