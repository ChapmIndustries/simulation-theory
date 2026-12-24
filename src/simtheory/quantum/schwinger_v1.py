"""Schwinger quantum records, registration v1: exact finite-sample pass rule, bound circuits, strict records.

This module replaces the archived bootstrap rule (see docs/ARCHIVE.md) for any hardware run. It exists
because the contract owner's review of the draft (docs/reviews/REVIEW_Schwinger_Contract_ChatGPT_2026-12-13.md)
withheld the freeze on seven findings. What changed, finding by finding:

  P1-01  The draft's upper bounds were the largest of 1000 bootstrap resamples, read as a 99.9% bound. That
         reading is not a coverage guarantee. Here every test is a finite-sample inequality that holds for
         any distribution of the kept shots, decided in exact rational arithmetic (no bootstrap, no floats,
         no random numbers): Hoeffding for the density, Weissman's L1 bound for the six-outcome distribution.
  P1-02  The estimand is stated: the distribution of outcomes CONDITIONAL on measured total charge 0. Raw and
         kept densities and distances are both recorded. A pass is postselected agreement.
  P1-03  Each record carries the logical circuit as a gate list with exact rational angles. The checker
         regenerates that list from the contract and the tick, so a substituted circuit is caught even if
         its hashes were recomputed. The transpiled circuit is audited before submission (its noiseless
         output must equal the contract's distribution) and the audit can be repeated from the stored text.
  P1-04  Hardware records have a strict schema; a hardware run verifies only with its calibration file.
  P1-05  Device choice, compilation, runtime options and retries are fixed in the registration.
  P1-06  The claim is narrowed to what Z-basis counts can show; the wrong-model table
         (experiments/schwinger_wrong_models.py) lists which wrong models the rule rejects and which are
         observationally identical. Test C (absolute distance) was added because the draft passed a field
         at 3/4 strength.
  P1-07  accept() is the one verdict: it verifies the whole chain and recomputes every statistic first.

Three tests per circuit on the kept shots (K of them), each with false-pass probability at most 1/100 for
independent identically distributed shots:

  A  density     |density - exact| < margin - sqrt(LN_A / 2K)                     LN_A >= ln(1 / alpha)
  B  the field   S = TV(p, q) - ratio * TV(p, f) < -(1 + ratio) * sqrt(LN_B / 2K)  LN_B >= ln(62 / alpha)
  C  distance    TV(p, q) < ceiling - sqrt(LN_B / 2K)

q is the contract's exact distribution, f the exact field-free one. 62 = 2^6 - 2 is the number of proper
non-empty subsets of the six charge-0 outcomes (Weissman et al. 2003: P(|p_hat - p|_1 >= e) <= 62 exp(-K e^2 / 2)).
S moves by at most (1 + ratio) times the total-variation distance between two distributions. Each
inequality is squared and cleared of denominators, so the decision is a comparison of two integers.

The run passes only if every registered test passes (an intersection-union test: a false run-level pass needs
the false test to pass, so its probability is at most alpha with no division by the number of tests). The
guarantee covers shot noise only. It does not cover drift during the job, correlated readout errors, or
errors that conserve charge; those are what the registered margins are for.
"""

from __future__ import annotations

import re
from fractions import Fraction
from typing import Any

from simtheory.contracts import schwinger as sw
from simtheory.quantum import record as R

SCHEMA = "simtheory.schwinger_record/1"
CONTRACT = "CONTRACT_Schwinger_v0.2"

PREREG: dict[str, Any] = {
    "id": "schwinger-n4-v1",
    "status": "FROZEN 2026-12-13: approved by the contract owner (ChatGPT, review round 4, commit e3510b9); no hardware data existed",
    "sites": 4,
    "triple": [40, 9, 41],
    "hop": 2,
    "mass": 1,
    "field": 2,
    "ticks": [2, 3, 4, 5, 6, 7],
    "field_ticks": [3, 4, 5, 6, 7],
    "shots": 16384,
    "estimand": ("the distribution of Z-basis outcomes conditional on measured total charge 0; shots with any "
                 "other charge are counted, published and dropped; a pass is postselected agreement, not "
                 "unconditional device fidelity"),
    "max_discard": "1/2",
    "rule": "finite-sample",
    "alpha": "1/100",
    "ln_a": "4606/1000",
    "ln_b": "8733/1000",
    "outcomes": 6,
    "margin": "1/20",
    "ratio": "1/2",
    "ceiling": "1/10",
    "family": ("17 tests: A and C at 6 ticks, B at 5; the run passes only if all pass; each test has false-pass "
               "probability at most 1/100 under independent identically distributed shots, and so has the run; "
               "a statement about one tick alone carries the same per-test bound, not a simultaneous one"),
    "claim": ("agreement of the kept Z-basis outcome distribution with the contract at every registered tick, "
              "within the registered margins, and closer to the contract than to the same model without the "
              "electric field; NOT identification of the unitary: reversing the signs of mass and field together, "
              "or moving the phase layer to the start of the tick, gives the same Z-basis distributions"),
    "device": "IBM Heron revision 2 or newer, operational, not a simulator",
    "selection": ("fewest pending jobs at submission among the eligible devices that the executing account and "
                  "instance can reach; ties by device name in ascending order; if none is eligible nothing is "
                  "submitted and the run is postponed"),
    "software": {"qiskit": "2.6.3", "qiskit_ibm_runtime": "0.52.1"},
    "compile": {"optimization_level": 3, "seed_transpiler": 11, "layout": "chosen by the transpiler from the "
                "device's reported calibration at submission; no manual choice",
                "audit": "noiseless output of every transpiled circuit equals the contract within 1e-9 before submission"},
    "runtime": {"primitive": "SamplerV2", "dynamical_decoupling": False, "gate_twirling": False,
                "measure_twirling": False, "mitigation": "none other than the registered charge postselection"},
    "manifest": ("one job: the 6 science circuits in tick order, then for each of them an all-0 and an all-1 "
                 "readout circuit on the same physical qubits (18 circuits), every circuit with the registered shots; "
                 "the texts, hashes and measurement mappings of all 18 transpiled circuits are written to disk "
                 "before submission and their hash is in every record"),
    "retry": ("the script never cancels a job and waits for a queued or running job however long it takes; a "
              "network or retrieval error is never a reason to submit again: the same job id is fetched again; a "
              "new submission of the same 18 circuits is allowed only after the provider reports the earlier job "
              "as ERROR or CANCELLED, or as DONE with fewer than 18 results (kept on disk as DONE_PARTIAL); at "
              "most 3 submissions in total; the intent to submit is written to disk before the provider is "
              "called and the job id as soon as it exists; a submission whose outcome is unknown blocks every "
              "later submission until a person has reconciled it against the provider's job list, and that "
              "reconciliation is reported; a restarted script resumes the open job or finishes a result already "
              "on disk; the first job that returns all 18 results is the result, is written "
              "to disk before it is evaluated, and is published whatever it shows with every attempted job id; "
              "a finished run is never overwritten or repeated"),
    "run_rule": "every registered test passes",
}

# -- registrations after v1 ------------------------------------------------------------------------------
# An id is used once on hardware and then closed in code. The runner refuses a closed id.
CLOSED: dict[str, str] = {
    "schwinger-n4-v1": ("run once 2026-12-23 on ibm_kingston, job dcluafu3bgfs73dsjv50: registered FAIL, 16 of 17 "
                        "(test A, density, at tick 4: deviation 0.0401 against a limit of 0.0371); "
                        "runs/2026-12-23_schwinger_v1_ibm_kingston.md"),
    "schwinger-n4-v2": ("run once 2026-12-24 on ibm_fez, job dcmi4me3bgfs73dtg670: registered FAIL, 16 of 17 "
                        "(test C, distance, at tick 6: total variation 0.0963 against a limit of 0.0797); "
                        "runs/2026-12-24_schwinger_v2_ibm_fez.md"),
}

# schwinger-n4-v2: the same model, circuits, shots, tests and margins as v1, on a device other than the one v1
# used. Nothing is loosened because v1 failed. Drafted by Grok (brief NA, 2026-12-23) and put into code by
# Claude; the device rule follows the precedent of hwalk-momentum-L-v2 (fewest pending jobs, the failed
# device excluded) rather than Grok's lowest-two-qubit-error rule, which needs a calibration field whose name
# differs between device families. Frozen 2026-12-24 by a status-only commit after two outside reads.
PREREG_V2: dict[str, Any] = {
    **PREREG,
    "id": "schwinger-n4-v2",
    "status": "FROZEN 2026-12-24 after two outside reads (Grok: freeze; Gemini: freeze with three wording edits, applied)",
    "selection": ("fewest pending jobs at submission among the eligible devices that the executing account and "
                  "instance can reach, excluding every device named in 'exclude'; ties by device name in "
                  "ascending order; if none is eligible nothing is submitted and the run is postponed"),
    "exclude": ["ibm_kingston"],
    "prior": ("schwinger-n4-v1 on ibm_kingston, 2026-12-23, job dcluafu3bgfs73dsjv50: registered FAIL, 16 of 17; "
              "the only miss was test A at tick 4 (0.0401 against 0.0371); that id is closed and never rerun"),
    "reading": ("PASS shows postselected agreement on one more device and calibration, nothing more, and does not "
                "undo the v1 FAIL: the headline would be one of two devices. FAIL on a second device would say that "
                "4-site, 7-tick circuits at these margins are beyond the two unmitigated Heron devices tested so far "
                "at this circuit depth and shot count. Either result is published"),
}

REGISTRATIONS: dict[str, dict[str, Any]] = {"v1": PREREG, "v2": PREREG_V2}


def closed(prereg: dict[str, Any]) -> bool:
    return prereg.get("id") in CLOSED


BACKEND_KEYS = {"name", "kind", "job", "attempts", "calibration_blake2b", "retrieved_utc", "pending_jobs",
                "eligible", "manifest_blake2b"}
RETRY_STATES = ("ERROR", "CANCELLED", "DONE_PARTIAL")     # the only earlier-attempt states that allow a new submission
MAX_SUBMISSIONS = 3
_MEASURE = re.compile(r"^\s*\w+\[(\d+)\] = measure \$(\d+);\s*$")
_UTC = re.compile(r"^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}Z$")
SOFTWARE_KEYS = {"python", "qiskit", "qiskit_aer", "qiskit_ibm_runtime", "repo_commit"}
AUDIT_LIMIT = Fraction(1, 10 ** 9)


def frozen(prereg: dict[str, Any]) -> bool:
    return str(prereg.get("status", "")).startswith("FROZEN")


# -- exact targets and bit order
def params_of(prereg: dict[str, Any]) -> sw.Params:
    a, b, c = prereg["triple"]
    return sw.Params(prereg["sites"], (a, b, c), prereg["hop"], prereg["mass"], prereg["field"])


def targets(tick: int, prereg: dict[str, Any]) -> tuple[dict[int, Fraction], dict[int, Fraction], Fraction]:
    """Exact (model distribution, field-free distribution, model density) at a tick, final diagonal dropped."""
    p = params_of(prereg)
    q = sw.run(tick, p, final_diagonal=False)
    f = sw.run(tick, p.free(), final_diagonal=False)
    return q.distribution(), f.distribution(), q.density()


def basis_counts(raw: dict[str, int]) -> dict[int, int]:
    """Bitstrings as qiskit prints them (highest qubit first) -> counts by basis index (qubit 0 = bit 0)."""
    out: dict[int, int] = {}
    for bits, n in raw.items():
        z = int(bits.replace(" ", ""), 2)
        out[z] = out.get(z, 0) + n
    return out


# -- the logical circuit, as data ------------------------------------------------------------------
def logical_gates(tick: int, prereg: dict[str, Any]) -> list[list[Any]]:
    """The registered circuit for a tick: [name, qubits, angle] with the angle an exact multiple of alpha.

    "x" prepares the vacuum; "hop" is exp(-i angle (XX + YY) / 2); "rz" is exp(-i angle Z / 2) and "rzz" is
    exp(-i angle ZZ / 2); the last tick's phase layer is dropped (it cannot change a Z-basis count); every
    qubit is then measured into the classical bit of the same index. Angles are strings "p/q", in units of
    alpha = atan2(b, a) for the triple (a, b, c).
    """
    p = params_of(prereg)
    n = p.sites
    gates: list[list[Any]] = [["x", [q], "0"] for q in range(0, n, 2)]
    one, two = sw.diagonal_coefficients(p)
    bonds = list(range(0, n - 1, 2)) + list(range(1, n - 1, 2))
    for k in range(tick):
        gates += [["hop", [b, b + 1], R.frac(Fraction(p.hop))] for b in bonds]
        if k < tick - 1:
            gates += [["rz", [q], R.frac(2 * c)] for q, c in sorted(one.items())]
            gates += [["rzz", [q0, q1], R.frac(2 * c)] for (q0, q1), c in sorted(two.items())]
    return gates


def measure_map(qasm_text: Any, sites: int) -> list[int] | None:
    """Physical qubit read into each classical bit, parsed from a transpiled circuit's OpenQASM 3 text.

    Returns None unless the text measures exactly `sites` distinct physical qubits into classical bits
    0 .. sites - 1, once each. Pure Python, so the checker can tie the recorded qubits to the stored circuit.
    """
    if not isinstance(qasm_text, str):
        return None
    found: dict[int, int] = {}
    for line in qasm_text.splitlines():
        if "measure" not in line:
            continue
        m = _MEASURE.match(line)
        if m is None or int(m.group(1)) in found:
            return None
        found[int(m.group(1))] = int(m.group(2))
    if sorted(found) != list(range(sites)) or len(set(found.values())) != sites:
        return None
    return [found[i] for i in range(sites)]


def manifest(prereg: dict[str, Any], device: str, entries: list[list[Any]]) -> dict[str, Any]:
    """What is submitted, fixed before submission: the 18 circuits in order, as [role, tick, text hash, qubits]."""
    return {"registration": R.blake(R.canonical(prereg)), "device": device, "shots": prereg["shots"],
            "circuits": entries}


def manifest_entries(records: list[dict[str, Any]]) -> list[list[Any]]:
    """The manifest entries a set of records implies (science circuits in order, then the readout pairs)."""
    sci, ro = [], []
    for r in records:
        c: dict[str, Any] = r["circuit"] if isinstance(r.get("circuit"), dict) else {}
        o: dict[str, Any] = r["readout"] if isinstance(r.get("readout"), dict) else {}
        sci.append(["science", r.get("ticks"), c.get("transpiled_qasm3_blake2b"), c.get("physical_qubits")])
        for fill in ("all0", "all1"):
            ro.append([fill, r.get("ticks"), o.get(f"{fill}_qasm3_blake2b"), o.get("physical_qubits")])
    return sci + ro


# -- the rule ----------------------------------------------------------------------------------------
def _beats(gap: Fraction, ln_bound: Fraction, kept: int, scale: Fraction = Fraction(1)) -> bool:
    """gap > scale * sqrt(ln_bound / (2 * kept)), decided exactly (gap must be positive)."""
    return gap > 0 and 2 * kept * gap * gap > scale * scale * ln_bound


def evaluate(counts: dict[int, int], tick: int, prereg: dict[str, Any]) -> dict[str, Any]:
    sites = prereg["sites"]
    q, f, nu = targets(tick, prereg)
    ratio, margin, ceiling = Fraction(prereg["ratio"]), Fraction(prereg["margin"]), Fraction(prereg["ceiling"])
    ln_a, ln_b = Fraction(prereg["ln_a"]), Fraction(prereg["ln_b"])
    total = sum(counts.values())
    kept = {z: c for z, c in counts.items() if sw.charge(z, sites) == 0}
    k = sum(kept.values())
    discard = 1 - Fraction(k, total)
    usable = k > 0 and discard <= Fraction(prereg["max_discard"])
    field_tick = tick in prereg["field_ticks"]
    out: dict[str, Any] = {
        "kept": k,
        "discard": R.frac(discard),
        "density_raw": R.frac(sw.density_of_counts(counts, sites)),
        "density_exact": R.frac(nu),
        "density_free": R.frac(sum((p * sw.particles(z, sites) for z, p in f.items()), Fraction(0)) / sites),
        "tv_raw_model": R.frac(R.tv(counts, q)),
        "tv_model_vs_free": R.frac(R.tv_exact(q, f)),
    }
    if k == 0:
        out.update(density_kept=None, deviation=None, tv_kept_model=None, tv_kept_free=None, stat=None,
                   pass_agreement=False, pass_field=False if field_tick else None, pass_distance=False)
        out["pass"] = False
        return out
    dev = abs(sw.density_of_counts(kept, sites) - nu)
    tvq, tvf = R.tv(kept, q), R.tv(kept, f)
    s = tvq - ratio * tvf
    pass_a = usable and _beats(margin - dev, ln_a, k)
    pass_b = usable and _beats(-s, ln_b, k, 1 + ratio)
    pass_c = usable and _beats(ceiling - tvq, ln_b, k)
    out.update(density_kept=R.frac(sw.density_of_counts(kept, sites)), deviation=R.frac(dev),
               tv_kept_model=R.frac(tvq), tv_kept_free=R.frac(tvf), stat=R.frac(s),
               pass_agreement=pass_a, pass_field=pass_b if field_tick else None, pass_distance=pass_c)
    out["pass"] = pass_a and pass_c and (pass_b or not field_tick)
    return out


def build(tick: int, raw_counts: dict[str, int], backend: dict[str, Any], circuit: dict[str, Any],
          readout: dict[str, Any], parent: str | None, prereg: dict[str, Any] | None = None,
          software: dict[str, str] | None = None) -> dict[str, Any]:
    prereg = PREREG if prereg is None else prereg
    gates = logical_gates(tick, prereg)
    circuit = dict(circuit, logical_gates=gates, logical_gates_blake2b=R.blake(R.canonical(gates)))
    rec: dict[str, Any] = {
        "schema": SCHEMA,
        "contract": CONTRACT,
        "prereg": prereg,
        "prereg_hash": R.blake(R.canonical(prereg)),
        "ticks": tick,
        "shots": sum(raw_counts.values()),
        "backend": backend,
        "circuit": circuit,
        "raw_counts": dict(sorted(raw_counts.items())),
        "readout": readout,
        "software": software or {},
        "result": evaluate(basis_counts(raw_counts), tick, prereg),
        "parent": parent,
    }
    rec["record_hash"] = R.record_hash(rec)
    return rec


# -- checking a run ----------------------------------------------------------------------------------
def _hex(x: Any, length: int = 64) -> bool:
    return isinstance(x, str) and len(x) == length and all(ch in "0123456789abcdef" for ch in x)


def _count(x: Any) -> bool:
    return type(x) is int and x >= 0


def _backend_problems(b: Any, software: Any, prereg: dict[str, Any]) -> list[str]:
    out: list[str] = []
    if not isinstance(b, dict) or set(b) != BACKEND_KEYS:
        return ["backend block does not have exactly the registered fields"]
    if b["kind"] not in ("hardware", "fake-snapshot"):
        out.append("backend kind is neither hardware nor fake-snapshot")
    if not (isinstance(b["name"], str) and b["name"]):
        out.append("backend name missing")
    if not _hex(b["calibration_blake2b"]):
        out.append("calibration hash missing")
    if not (isinstance(b["retrieved_utc"], str) and _UTC.match(b["retrieved_utc"])):
        out.append("retrieval time missing")
    if not _hex(b["manifest_blake2b"]):
        out.append("manifest hash missing")
    if not _count(b["pending_jobs"]):
        out.append("pending-job count is not a non-negative integer")
    att = b["attempts"]
    if not (isinstance(att, list) and 1 <= len(att) <= MAX_SUBMISSIONS and all(
            isinstance(a, dict) and set(a) == {"job", "state"} and isinstance(a["job"], str) and a["job"]
            and isinstance(a["state"], str) and a["state"] for a in att)):
        out.append("attempt log is not 1 to 3 entries of job id and final state")
    elif att[-1]["job"] != b["job"] or att[-1]["state"] != "DONE":
        out.append("the recorded job is not the completed attempt")
    elif any(a["state"] not in RETRY_STATES for a in att[:-1]) or len({a["job"] for a in att}) != len(att):
        out.append("an earlier attempt did not end in a state that allows a new submission, or a job id repeats")
    if not isinstance(software, dict) or set(software) != SOFTWARE_KEYS or not all(
            isinstance(v, str) and v for v in software.values()):
        out.append("software block does not name python, qiskit, aer, runtime and the repository commit")
    elif b["kind"] == "hardware":
        if not _hex(software["repo_commit"], 40):
            out.append("hardware run from a modified or unknown source tree")
        if any(software[k] != v for k, v in prereg["software"].items()):
            out.append("hardware run with software versions other than the registered ones")
    if b["kind"] == "hardware":
        if not frozen(prereg):
            out.append("hardware data recorded under a registration that is not frozen")
        el = b["eligible"]
        if not (isinstance(el, list) and el and all(
                isinstance(e, list) and len(e) == 2 and isinstance(e[0], str) and _count(e[1]) for e in el)):
            out.append("list of eligible devices with their pending jobs missing")
        elif min((e[1], e[0]) for e in el) != (b["pending_jobs"], b["name"]):
            out.append("the device is not the one the registered selection rule picks from the recorded list")
        elif any(e[0] in prereg.get("exclude", []) for e in el):
            out.append("the list of eligible devices includes a device the registration excludes")
    return out


def verify(records: list[dict[str, Any]], prereg: dict[str, Any] | None = None,
           calibration: bytes | None = None) -> list[str]:
    """Re-check a run against the registration. Returns a list of problems (empty = valid). Pure Python.

    Proves that every verdict follows from the stored counts under `prereg`, that every record carries the
    registered circuit for its tick, that the recorded qubits are the ones the stored circuit texts measure,
    that the 18 circuits are the ones in the pre-submission manifest, and that the records are complete,
    consistent and unaltered since hashing. A hardware run is valid only with its calibration file.

    Two things it cannot do. It has no quantum software, so it does not check that the stored transpiled text
    implements the registered gates: that is the hardware audit (experiments/schwinger_run.py --check), which
    simulates every stored circuit and fails closed. And nothing here proves that a device produced the
    counts: that rests on the published job ids, which the provider can confirm.
    """
    prereg = PREREG if prereg is None else prereg
    sites = prereg["sites"]
    if not records:
        return ["no records"]
    problems: list[str] = []
    first = records[0]
    problems += [f"run: {p}" for p in _backend_problems(first.get("backend"), first.get("software"), prereg)]
    hardware = isinstance(first.get("backend"), dict) and first["backend"].get("kind") == "hardware"
    parent = None
    for i, r in enumerate(records):
        tag = f"record {i} (t={r.get('ticks')})"
        tick: Any = r.get("ticks")
        if r.get("schema") != SCHEMA:
            problems.append(f"{tag}: unknown schema")
        if r.get("record_hash") != R.record_hash(r):
            problems.append(f"{tag}: record hash mismatch")
        if r.get("parent") != parent:
            problems.append(f"{tag}: parent link broken")
        if r.get("prereg") != prereg or r.get("contract") != CONTRACT \
                or r.get("prereg_hash") != R.blake(R.canonical(prereg)):
            problems.append(f"{tag}: not the expected registration or contract")
        if r.get("backend") != first.get("backend") or r.get("software") != first.get("software"):
            problems.append(f"{tag}: backend, job or software differs within the run")
        if not R._bits_ok(r.get("raw_counts"), sites):
            problems.append(f"{tag}: raw counts are not {sites}-bit strings with positive integer counts")
        elif r.get("shots") != sum(r["raw_counts"].values()) or r.get("shots") != prereg["shots"]:
            problems.append(f"{tag}: shot count wrong")
        circ: dict[str, Any] = r["circuit"] if isinstance(r.get("circuit"), dict) else {}
        if tick not in prereg["ticks"]:
            problems.append(f"{tag}: tick is not registered")
        else:
            gates = logical_gates(tick, prereg)
            if circ.get("logical_gates") != gates or circ.get("logical_gates_blake2b") != R.blake(R.canonical(gates)):
                problems.append(f"{tag}: logical circuit is not the registered circuit for this tick")
        for kind in ("logical", "transpiled"):
            text = circ.get(f"{kind}_qasm3")
            if not isinstance(text, str) or R.blake(text.encode()) != circ.get(f"{kind}_qasm3_blake2b"):
                problems.append(f"{tag}: {kind} circuit text missing or does not match its hash")
        comp = prereg["compile"]
        if circ.get("seed_transpiler") != comp["seed_transpiler"] \
                or circ.get("optimization_level") != comp["optimization_level"]:
            problems.append(f"{tag}: compiled with settings other than the registered ones")
        try:
            audit_ok = 0 <= Fraction(str(circ.get("audit_max_abs_diff"))) <= AUDIT_LIMIT
        except (TypeError, ValueError, ZeroDivisionError):
            audit_ok = False
        if not audit_ok:
            problems.append(f"{tag}: no passing audit of the transpiled circuit against the contract")
        phys = circ.get("physical_qubits")
        if not (isinstance(phys, list) and len(phys) == sites and len(set(phys)) == sites and all(_count(x) for x in phys)):
            problems.append(f"{tag}: physical qubits are not {sites} distinct qubit numbers")
        elif measure_map(circ.get("transpiled_qasm3"), sites) != phys:
            problems.append(f"{tag}: recorded physical qubits are not the ones the stored transpiled circuit measures")
        ro: dict[str, Any] = r["readout"] if isinstance(r.get("readout"), dict) else {}
        for fill in ("all0", "all1"):
            text = ro.get(f"{fill}_qasm3")
            if not isinstance(text, str) or R.blake(text.encode()) != ro.get(f"{fill}_qasm3_blake2b") \
                    or measure_map(text, sites) != phys:
                problems.append(f"{tag}: {fill} readout circuit missing, altered or measuring other qubits")
        if ro.get("physical_qubits") != phys or not (
                R._bits_ok(ro.get("all0"), sites) and R._bits_ok(ro.get("all1"), sites)
                and sum(ro["all0"].values()) == sum(ro["all1"].values()) == prereg["shots"]):
            problems.append(f"{tag}: readout calibration is not for this circuit's physical qubits and shots")
        if not any(p.startswith(tag) for p in problems):
            if evaluate(basis_counts(r["raw_counts"]), tick, prereg) != r.get("result"):
                problems.append(f"{tag}: result does not follow from the counts")
        parent = r.get("record_hash")
    cal_hash = first["backend"].get("calibration_blake2b") if isinstance(first.get("backend"), dict) else None
    if isinstance(first.get("backend"), dict) and first["backend"].get("manifest_blake2b") != R.blake(R.canonical(
            manifest(prereg, str(first["backend"].get("name")), manifest_entries(records)))):
        problems.append("the records do not match the manifest written before submission")
    if calibration is None:
        if hardware:
            problems.append("a hardware run verifies only together with its calibration file")
    elif R.blake(calibration) != cal_hash:
        problems.append("calibration file does not match the hash in the records")
    ticks = [r.get("ticks") for r in records]
    if ticks != prereg["ticks"]:
        problems.append(f"run holds ticks {ticks}, registered {prereg['ticks']} in that order")
    return problems


def accept(records: list[dict[str, Any]], prereg: dict[str, Any] | None = None,
           calibration: bytes | None = None) -> tuple[str, list[str]]:
    """The one verdict: ("PASS" | "FAIL" | "INVALID", problems). Never trusts a stored pass flag."""
    prereg = PREREG if prereg is None else prereg
    problems = verify(records, prereg, calibration)
    if problems:
        return "INVALID", problems
    ok = all(evaluate(basis_counts(r["raw_counts"]), r["ticks"], prereg)["pass"] for r in records)
    return ("PASS" if ok else "FAIL"), []
