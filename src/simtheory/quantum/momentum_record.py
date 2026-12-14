"""Phase-sensitive witness for the Hadamard walk: records of the momentum measurement and their checker.

Why: the frozen hardware test (simtheory.quantum.record, PREREG v2) reads the walk in the position
basis. A device that produced the right positions with every phase between them erased would score
the same there. Here the register y is Fourier transformed before it is read
(simtheory.quantum.momentum_circuit), and the counts are the joint distribution of momentum k and
coin c. The exact prediction q(k, c) follows from the integer contract. The rival d(k, c) is the same
final state with the phases between different y erased: it is flat in k, d(k, c) = P(c) / N.

Statistic, per circuit: the interference contrast

    C = <p_hw - d, q - d> / <q - d, q - d>        (sums over the 2N outcomes)

C is 1 for the ideal walk. For ANY state whose y register carries no coherence between different y,
whatever its coin does, the expected C is exactly 0 (such a state is flat in k for each coin value,
and q - d sums to zero over k for each coin value). So a lower bound of C above 0 is a witness of
coherence between positions, and C itself is the fraction of the predicted interference that survives.

A circuit passes if both hold:

  contrast.   The bootstrap lower bound of C is above `threshold`. The bound is the smallest value among
              `bootstrap` resamples (exceeded downward with probability 1/(B+1) if the bootstrap were
              exact; C is linear in the counts, so the percentile bootstrap is well behaved; measured
              rates are in the run note).
  closeness.  K = TV(p_hw, q) - TV(q, d) / 2 has a bootstrap upper bound (the largest of the same
              resamples) below 0: over all outcomes, not only along q - d, the counts are within half
              the distance that separates the prediction from the phase-erased rival (so, by the
              triangle inequality, nearer to the prediction than to the rival). C alone is one
              projection of the distribution; a state can score C above 1 and still be far from q
              (half walk, half a single outcome: C = 1.5 at t = 3, total variation 3/8 from q; in the
              tests). Grok's review of pull request 48 asked for this to be part of the rule.

Because both must pass, the false-pass rate of a circuit is at most that of the contrast test alone.

Exactness: with N = 8 the prediction contains sqrt 2. Every number here is a + b*sqrt2 with a, b
exact fractions (class Q2), comparisons are decided exactly, and the bootstrap draws from the same
counter-based SplitMix64 stream as the other records. No qiskit, no numpy, no floating point.

STATUS: FROZEN. PREREG below (id hwalk-momentum-L-v1) was frozen on 2026-12-13, before any hardware
time, after two drafts built from snapshot dry runs and an outside review (Grok, pull request 48;
runs/2026-12-13_walk_momentum_plan.md). The threshold, the closeness limit and the verdict ticks were
chosen on those dry runs; nothing in it may change once a job has been submitted. verify() still
rejects hardware data under any registration whose status says DRAFT, and requires a device name and a
job id on hardware records.

That registration was used once (IBM Kingston, 2026-12-13, registered verdict FAIL) and is closed.
PREREG_V2 (id hwalk-momentum-L-v2, frozen 2026-12-14 after an outside review of the draft, pull request
59) is a second attempt at the same claim on another device: the same tests and limits, plus a phase
check that is recorded and published but has no part in the verdict
(runs/2026-12-14_walk_momentum_v2_registration.md).
"""

from __future__ import annotations

import bisect
from dataclasses import dataclass
from fractions import Fraction
from typing import Any

from simtheory.contracts import quantum_walk as qw
from simtheory.quantum import record as R

SCHEMA = "simtheory.walk_momentum_record/1"
CONTRACT = "CONTRACT_QuantumWalk_v0.1"

PREREG: dict[str, Any] = {
    "id": "hwalk-momentum-L-v1",
    "status": "frozen 2026-12-13, before any hardware time",
    "encoding": "steps-grow, then Fourier transform of the register without swaps",
    "start": "L",
    "ticks": [2, 3, 4, 5, 6],
    "verdict_ticks": [2, 3, 4],
    "shots": 8192,
    "threshold": "1/2",
    "bootstrap": 1000,
    "bound": "contrast: smallest of the resamples; closeness: largest of the same resamples",
    "closeness": "TV(p, q) < TV(q, phase-erased) / 2",
    "seed": 20261214,
    "family": ("the run passes only if every verdict tick passes, so a false run-level pass needs every one of "
               "them to pass, including whichever is false; each bound is the smallest of 1000 resamples (expected "
               "false-pass rate 1/1001 if the bootstrap were exact; measured rate in the run note); ticks 5 and 6 "
               "are measured and published with the same test but do not enter the verdict: the snapshot dry runs "
               "put the loss of half the contrast near there, and where it falls on the device is the result"),
    "device": "IBM Heron r2 or newer",
    "policy": ("one job holding all circuits on the least busy eligible device at submission; a failed or cancelled "
               "job is logged and resubmitted unchanged; the first completed job is the result and is published "
               "whatever it shows; no mitigation, raw counts only"),
    "run_rule": "contrast lower bound above 1/2 and closeness upper bound below 0, at each of t = 2, 3 and 4",
}

# The first registration was used once: job dcfhibtorb1c738v7kug on ibm_kingston, 2026-12-13, registered
# verdict FAIL (closeness at t = 2; runs/2026-12-13_walk_momentum_ibm_kingston.md). It is closed: no second
# job may ever be recorded under its id. PREREG_V2 is a new registration: the same circuits, the same two
# tests and the same limits (nothing is loosened), a new bootstrap seed, a device other than the one that
# failed, and a phase check in the same job. It is a second attempt after a failure, and says so.
V1_HARDWARE = {"id": "hwalk-momentum-L-v1", "device": "ibm_kingston", "job": "dcfhibtorb1c738v7kug",
               "verdict": "FAIL (closeness at t = 2)",
               "final_record_hash": "23a18836d2f14c143a2a6c4da14a159a48df39042dec18a3ee3d628f25d23869"}

PREREG_V2: dict[str, Any] = {
    **{k: PREREG[k] for k in ("encoding", "start", "ticks", "verdict_ticks", "shots", "threshold", "bootstrap",
                              "bound", "closeness", "run_rule")},
    "id": "hwalk-momentum-L-v2",
    "status": "frozen 2026-12-14 (UTC), before any hardware time on this registration",
    "seed": 20261215,
    "after": V1_HARDWARE,
    "exclude_devices": ["ibm_kingston"],
    "device": ("the least busy operational IBM Heron r2 or newer device at submission, other than the excluded "
               "devices; if none is available nothing is submitted and the registration stays open"),
    "policy": ("one job holding all 20 circuits; no job of any kind on the chosen device beforehand; a failed or "
               "cancelled job is logged and resubmitted unchanged; the first completed job is the result and is "
               "published whatever it shows; no mitigation, raw counts only"),
    "phase_check": {
        "momenta": [1],
        "shots": 8192,
        "circuit": ("per walk circuit and per listed momentum k: the register qubits are prepared in the plane "
                    "wave of momentum k (Hadamard and one phase gate each), the same Fourier transform follows, "
                    "on the walk circuit's physical qubits; the ideal outcome is momentum k, coin L, with certainty"),
        "reported": ("per circuit: shots with the ideal outcome, shots with each register bit wrong, shots with "
                     "the coin wrong"),
        "role": ("a diagnostic, published whatever it shows; it does not enter the verdict and no threshold is "
                 "registered for it. It tests the measuring transform and the readout on the chosen qubits, not "
                 "the walk. It was added because the first run's failure at t = 2 was partly consistent, after "
                 "the fact, with one stray phase on a register qubit"),
    },
    "family": ("as hwalk-momentum-L-v1: the run passes only if every verdict tick passes both tests. This is the "
               "second hardware attempt at the same claim, after one registered failure; a pass here does not "
               "erase that failure, and the two runs are to be reported together: one of two devices passed"),
    "claim_if_pass": ("on this device and calibration the measured (momentum, coin) distribution at t = 2, 3, 4 is "
                      "within the registered distance of the contract's prediction and carries more than half of "
                      "the predicted interference; not a claim about every device, and not advantage"),
    "claim_if_fail": ("two registered failures on two devices: the circuits as compiled do not meet the registered "
                      "closeness on current hardware without mitigation; the contrast results are reported as they are"),
}


# -- exact numbers a + b*sqrt2 ----------------------------------------------------------------
@dataclass(frozen=True)
class Q2:
    """a + b*sqrt(2) with exact fractions; ordered exactly."""

    a: Fraction = Fraction(0)
    b: Fraction = Fraction(0)

    def __add__(self, o: Q2) -> Q2:
        return Q2(self.a + o.a, self.b + o.b)

    def __sub__(self, o: Q2) -> Q2:
        return Q2(self.a - o.a, self.b - o.b)

    def __mul__(self, o: Q2) -> Q2:
        return Q2(self.a * o.a + 2 * self.b * o.b, self.a * o.b + self.b * o.a)

    def scale(self, f: Fraction | int) -> Q2:
        return Q2(self.a * f, self.b * f)

    def inverse(self) -> Q2:
        n = self.a * self.a - 2 * self.b * self.b      # never 0 for a nonzero element: sqrt2 is irrational
        if n == 0:
            raise ZeroDivisionError("inverse of zero in Q(sqrt2)")
        return Q2(self.a / n, -self.b / n)

    def sign(self) -> int:
        sa, sb = (self.a > 0) - (self.a < 0), (self.b > 0) - (self.b < 0)
        if sa == sb or sb == 0:
            return sa
        if sa == 0:
            return sb
        return sa if self.a * self.a > 2 * self.b * self.b else sb     # opposite signs: larger square wins

    def __lt__(self, o: Q2) -> bool:
        return (self - o).sign() < 0

    def __gt__(self, o: Q2) -> bool:
        return (self - o).sign() > 0

    def text(self) -> list[str]:
        return [R.frac(self.a), R.frac(self.b)]

    def __float__(self) -> float:
        return float(self.a) + float(self.b) * 2 ** 0.5


ZERO = Q2()


def from_text(pair: list[str]) -> Q2:
    return Q2(Fraction(pair[0]), Fraction(pair[1]))


# -- exact targets --------------------------------------------------------------------------
def register_bits(ticks: int) -> int:
    return max(1, ticks.bit_length())


def _times_root(z: list[int], e: int) -> list[int]:
    """z * w^e in Z[w], w = exp(2 pi i / 8), w^4 = -1; z = z0 + z1 w + z2 w^2 + z3 w^3."""
    out = [0, 0, 0, 0]
    for i, v in enumerate(z):
        j = (i + e) % 8
        if j < 4:
            out[j] += v
        else:
            out[j - 4] -= v
    return out


def _norm2(z: list[int]) -> Q2:
    """|z|^2 for z in Z[w]: sum of squares + sqrt2 * (z0 z1 + z1 z2 + z2 z3 - z3 z0)."""
    return Q2(Fraction(sum(v * v for v in z)), Fraction(z[0] * z[1] + z[1] * z[2] + z[2] * z[3] - z[3] * z[0]))


def momentum_target(ticks: int, start: str = "L") -> dict[tuple[int, int], Q2]:
    """Exact q(k, c): probability of momentum k (0..N-1) and coin c (0 = L, 1 = R) after `ticks`."""
    left, right = ((1, 0), (0, 0)) if start == "L" else ((1, 0), (0, 1))
    w = qw.run(ticks, left, right)
    m = register_bits(ticks)
    n = 2 ** m
    step = 8 // n if n <= 8 else 0
    if not step:
        raise ValueError("registers above 3 qubits need roots of unity beyond the eighth")
    out: dict[tuple[int, int], Q2] = {}
    denom = n * (2 ** ticks) * w.n0
    for c in (0, 1):
        for k in range(n):
            acc = [0, 0, 0, 0]
            for x, amps in w.cells.items():
                y = (x + ticks) // 2
                re, im = amps[c]
                term = _times_root([re, 0, im, 0], (step * k * y) % 8)
                acc = [p + q for p, q in zip(acc, term)]
            out[(k, c)] = _norm2(acc).scale(Fraction(1, denom))
    return out


def dephased_target(q: dict[tuple[int, int], Q2]) -> dict[tuple[int, int], Q2]:
    """The rival: same coin weights, flat in k (no coherence between different y)."""
    n = len(q) // 2
    coin = {c: sum((q[(k, c)] for k in range(n)), ZERO) for c in (0, 1)}
    return {(k, c): coin[c].scale(Fraction(1, n)) for (k, c) in q}


def weights(ticks: int, start: str = "L") -> tuple[dict[tuple[int, int], Q2], Q2]:
    """(w, offset) with C(counts) = sum_o counts_o * w_o / shots - offset."""
    q = momentum_target(ticks, start)
    d = dephased_target(q)
    v = {o: q[o] - d[o] for o in q}
    norm = sum((x * x for x in v.values()), ZERO)
    if norm.sign() == 0:
        raise ValueError(f"t = {ticks}: the prediction has no interference in k; no contrast is defined")
    inv = norm.inverse()
    return {o: x * inv for o, x in v.items()}, sum((d[o] * v[o] for o in q), ZERO) * inv


def tv_q2(p: dict[tuple[int, int], Q2], q: dict[tuple[int, int], Q2]) -> Q2:
    acc = ZERO
    for o in q:
        x = p.get(o, ZERO) - q[o]
        acc = acc + x.scale(x.sign())
    return acc.scale(Fraction(1, 2))


def closeness(counts: dict[tuple[int, int], int], q: dict[tuple[int, int], Q2], half_gap: Q2) -> Q2:
    """K = TV(p, q) - half_gap, exactly; negative when the counts are close to the prediction."""
    n = sum(counts.values())
    return tv_q2({o: Q2(Fraction(c, n)) for o, c in counts.items()}, q) - half_gap


def contrast(counts: dict[tuple[int, int], int], w: dict[tuple[int, int], Q2], offset: Q2) -> Q2:
    n = sum(counts.values())
    return sum((w[o].scale(c) for o, c in counts.items()), ZERO).scale(Fraction(1, n)) - offset


# -- counts ---------------------------------------------------------------------------------
def kc_counts(raw: dict[str, int], ticks: int) -> dict[tuple[int, int], int]:
    """Bitstrings as qiskit prints them (highest clbit first; clbit 0 = coin) -> counts of (k, c).

    The circuit leaves out the Fourier transform's final swaps, so k is the register read bit-reversed.
    """
    m = register_bits(ticks)
    out: dict[tuple[int, int], int] = {}
    for bits, n in raw.items():
        z = int(bits.replace(" ", ""), 2)
        k = int(format(z >> 1, f"0{m}b")[::-1], 2)
        out[(k, z & 1)] = out.get((k, z & 1), 0) + n
    return out


def bootstrap_bounds(counts: dict[tuple[int, int], int], w: dict[tuple[int, int], Q2], offset: Q2,
                     q: dict[tuple[int, int], Q2], half_gap: Q2,
                     n_boot: int, seed: int) -> tuple[Q2, Q2]:
    """(smallest contrast, largest closeness) among n_boot multinomial resamples.

    Stream as in record.bootstrap_upper: draw k of resample b is fixed by (seed, b, k) alone.
    """
    keys = sorted(counts)
    cum, run = [], 0
    for key in keys:
        run += counts[key]
        cum.append(run)
    n = run
    low: Q2 | None = None
    high: Q2 | None = None
    for b in range(n_boot):
        tally = [0] * len(keys)
        base = b * n
        for k in range(n):
            tally[bisect.bisect_right(cum, (R.splitmix64(seed, base + k) * n) >> 64)] += 1
        boot = {keys[i]: tally[i] for i in range(len(keys)) if tally[i]}
        c, g = contrast(boot, w, offset), closeness(boot, q, half_gap)
        if low is None or c < low:
            low = c
        if high is None or g > high:
            high = g
    assert low is not None and high is not None
    return low, high


def evaluate(counts: dict[tuple[int, int], int], ticks: int, prereg: dict[str, Any]) -> dict[str, Any]:
    w, offset = weights(ticks, prereg["start"])
    q = momentum_target(ticks, prereg["start"])
    d = dephased_target(q)
    half_gap = tv_q2(d, q).scale(Fraction(1, 2))
    low, high = bootstrap_bounds(counts, w, offset, q, half_gap, prereg["bootstrap"], prereg["seed"] + ticks)
    pass_contrast = low > Q2(Fraction(prereg["threshold"]))
    pass_close = high < ZERO
    return {
        "contrast": contrast(counts, w, offset).text(),
        "contrast_lower": low.text(),
        "tv_prediction": tv_q2({o: Q2(Fraction(c, sum(counts.values()))) for o, c in counts.items()}, q).text(),
        "tv_limit": half_gap.text(),
        "closeness_upper": high.text(),
        "coherent": low > ZERO,
        "pass_contrast": pass_contrast,
        "pass_closeness": pass_close,
        "pass": pass_contrast and pass_close,
    }


def phase_result(raw: dict[str, int], ticks: int, k: int) -> dict[str, Any]:
    """Counts of the phase check for momentum k: ideal outcome, each register bit wrong, coin wrong."""
    m = register_bits(ticks)
    hit, coin_wrong, bit_wrong = 0, 0, [0] * m
    for (got, c), n in kc_counts(raw, ticks).items():
        hit += n if (got, c) == (k, 0) else 0
        coin_wrong += n if c else 0
        for j in range(m):
            bit_wrong[j] += n if (got ^ k) >> j & 1 else 0
    return {"momentum": k, "shots": sum(raw.values()), "ideal_outcome": hit,
            "momentum_bit_wrong": bit_wrong, "coin_wrong": coin_wrong}


def build_phase_check(ticks: int, prereg: dict[str, Any], raws: list[dict[str, int]],
                      circuits: list[dict[str, Any]]) -> dict[str, Any]:
    """The phase-check part of a record: raw counts, circuit texts and the counts read from them."""
    ks = prereg["phase_check"]["momenta"]
    return {"raw_counts": [dict(sorted(r.items())) for r in raws], "circuits": circuits,
            "result": [phase_result(r, ticks, k) for r, k in zip(raws, ks, strict=True)]}


def build(ticks: int, raw_counts: dict[str, int], backend: dict[str, Any], circuit: dict[str, Any],
          readout: dict[str, Any], parent: str | None, prereg: dict[str, Any] | None = None,
          software: dict[str, str] | None = None, phase_check: dict[str, Any] | None = None) -> dict[str, Any]:
    prereg = PREREG if prereg is None else prereg
    rec: dict[str, Any] = {
        "schema": SCHEMA,
        "contract": CONTRACT,
        "prereg": prereg,
        "prereg_hash": R.blake(R.canonical(prereg)),
        "ticks": ticks,
        "shots": sum(raw_counts.values()),
        "backend": backend,
        "circuit": circuit,
        "raw_counts": dict(sorted(raw_counts.items())),
        "readout": readout,
        "software": software or {},
        "result": evaluate(kc_counts(raw_counts, ticks), ticks, prereg),
        "parent": parent,
    }
    if phase_check is not None:
        rec["phase_check"] = phase_check
    rec["record_hash"] = R.record_hash(rec)
    return rec


def run_verdict(records: list[dict[str, Any]]) -> bool:
    """Every verdict tick is present and passes."""
    if not records:
        return False
    passed = {r["ticks"]: r["result"]["pass"] for r in records}
    return all(passed.get(t) is True for t in records[0]["prereg"]["verdict_ticks"])


# The second registration was used once as well: job dcfjinlorb1c738va6h0 on ibm_fez, 2026-12-14, registered
# verdict PASS (runs/2026-12-14_walk_momentum_v2_ibm_fez.md). Both ids are closed; a further job needs a new one.
V2_HARDWARE = {"id": "hwalk-momentum-L-v2", "device": "ibm_fez", "job": "dcfjinlorb1c738va6h0",
               "verdict": "PASS (t = 2, 3, 4)",
               "final_record_hash": "db033856551f29f1b3707ba1cdcd24ec97f89c99a90f420709333b02ef61bf12"}
_CLOSED_JOBS = {V1_HARDWARE["job"]: V1_HARDWARE["id"], V2_HARDWARE["job"]: V2_HARDWARE["id"]}


def _phase_check_problems(r: dict[str, Any], t: int, prereg: dict[str, Any]) -> list[str]:
    spec = prereg.get("phase_check")
    pc = r.get("phase_check")
    if spec is None:
        return [] if pc is None else ["phase check recorded under a registration that has none"]
    if not isinstance(pc, dict):
        return ["the registered phase check is missing"]
    ks, width = spec["momenta"], register_bits(t) + 1
    raws, circs = pc.get("raw_counts"), pc.get("circuits")
    if not (isinstance(raws, list) and isinstance(circs, list) and len(raws) == len(circs) == len(ks)):
        return ["phase check does not hold one circuit per registered momentum"]
    out = []
    for k, raw, circ in zip(ks, raws, circs):
        if not R._bits_ok(raw, width) or sum(raw.values()) != spec["shots"]:
            out.append(f"phase check k={k}: counts are not {width}-bit strings summing to the registered shots")
            continue
        if not isinstance(circ, dict) or circ.get("momentum") != k:
            out.append(f"phase check k={k}: circuit entry missing or for another momentum")
            continue
        for kind in ("logical", "transpiled"):
            text = circ.get(f"{kind}_qasm3")
            if not isinstance(text, str) or R.blake(text.encode()) != circ.get(f"{kind}_qasm3_blake2b"):
                out.append(f"phase check k={k}: {kind} circuit text missing or does not match its hash")
        if circ.get("initial_physical_qubits") != r.get("circuit", {}).get("physical_qubits"):
            out.append(f"phase check k={k}: not laid out on this walk circuit's physical qubits")
    if not out and pc.get("result") != [phase_result(raw, t, k) for raw, k in zip(raws, ks)]:
        out.append("phase check result does not follow from its counts")
    return out


def verify(records: list[dict[str, Any]], prereg: dict[str, Any] | None = None, recompute: bool = True,
           calibration: bytes | None = None) -> list[str]:
    """Re-check a run against a pre-registration. Returns a list of problems (empty = valid). Pure Python.

    Proves that every verdict follows from the stored counts under `prereg`, and that the records are
    complete, consistent and unaltered since hashing. It cannot prove that a device produced the counts.
    A run with kind "hardware" is always rejected while the pre-registration is a draft.
    """
    prereg = PREREG if prereg is None else prereg
    problems: list[str] = []
    parent = None
    first = records[0] if records else {}
    for i, r in enumerate(records):
        tag = f"record {i} (t={r.get('ticks')})"
        if r.get("schema") != SCHEMA:
            problems.append(f"{tag}: unknown schema")
        if r.get("record_hash") != R.record_hash(r):
            problems.append(f"{tag}: record hash mismatch")
        if r.get("parent") != parent:
            problems.append(f"{tag}: parent link broken")
        if r.get("prereg_hash") != R.blake(R.canonical(r.get("prereg"))):
            problems.append(f"{tag}: prereg hash mismatch")
        if r.get("prereg") != prereg or r.get("contract") != CONTRACT:
            problems.append(f"{tag}: not the expected pre-registration or contract")
        if r.get("backend") != first.get("backend") or r.get("software") != first.get("software"):
            problems.append(f"{tag}: backend, job or software differs within the run")
        if "DRAFT" in str(prereg.get("status", "")) and r.get("backend", {}).get("kind") == "hardware":
            problems.append(f"{tag}: hardware data recorded under a draft pre-registration")
        raw_bk = r.get("backend")
        bk: dict[str, Any] = raw_bk if isinstance(raw_bk, dict) else {}
        if bk.get("kind") == "hardware" and not all(
                isinstance(bk.get(f), str) and bk.get(f) for f in ("name", "job", "calibration_blake2b")):
            problems.append(f"{tag}: hardware record without device name, job id or calibration hash")
        t = r.get("ticks")
        if not isinstance(t, int) or t not in prereg["ticks"]:
            problems.append(f"{tag}: tick is not registered")
            parent = r.get("record_hash")
            continue
        width = register_bits(t) + 1
        if not R._bits_ok(r.get("raw_counts"), width):
            problems.append(f"{tag}: raw counts are not {width}-bit strings with positive integer counts")
        elif r.get("shots") != sum(r["raw_counts"].values()) or r.get("shots") != prereg["shots"]:
            problems.append(f"{tag}: shot count wrong")
        circ = r.get("circuit", {})
        for kind in ("logical", "transpiled"):
            text = circ.get(f"{kind}_qasm3")
            if not isinstance(text, str) or R.blake(text.encode()) != circ.get(f"{kind}_qasm3_blake2b"):
                problems.append(f"{tag}: {kind} circuit text missing or does not match its hash")
        ro = r.get("readout", {})
        nq = len(circ.get("physical_qubits", []))
        if ro.get("physical_qubits") != circ.get("physical_qubits") or not (
                R._bits_ok(ro.get("all0"), nq) and R._bits_ok(ro.get("all1"), nq)
                and sum(ro["all0"].values()) == sum(ro["all1"].values()) == r.get("shots")):
            problems.append(f"{tag}: readout calibration is not for this circuit's physical qubits")
        problems += [f"{tag}: {p}" for p in _phase_check_problems(r, t, prereg)]
        if bk.get("kind") == "hardware":
            if bk.get("name") in prereg.get("exclude_devices", []):
                problems.append(f"{tag}: device {bk.get('name')} is excluded by this registration")
            if bk.get("job") in _CLOSED_JOBS and prereg.get("id") != _CLOSED_JOBS[str(bk.get("job"))]:
                problems.append(f"{tag}: this job belongs to another registration")
        if recompute and not any(p.startswith(tag) for p in problems):
            if evaluate(kc_counts(r["raw_counts"], t), t, prereg) != r.get("result"):
                problems.append(f"{tag}: result does not follow from the counts")
        parent = r.get("record_hash")
    if calibration is not None and R.blake(calibration) != first.get("backend", {}).get("calibration_blake2b"):
        problems.append("calibration file does not match the hash in the records")
    ticks = [r.get("ticks") for r in records]
    if ticks != prereg["ticks"]:
        problems.append(f"run holds ticks {ticks}, pre-registered {prereg['ticks']} in that order")
    return problems
