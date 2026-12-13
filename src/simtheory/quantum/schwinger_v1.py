"""Schwinger quantum records, registration v1: exact finite-sample pass rule, bound circuits, strict records.

This module replaces the draft rule of simtheory.quantum.schwinger_record for any hardware run. It exists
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

from fractions import Fraction
from typing import Any

from simtheory.contracts import schwinger as sw
from simtheory.quantum import record as R
from simtheory.quantum import schwinger_record as SR

SCHEMA = "simtheory.schwinger_record/1"
CONTRACT = "CONTRACT_Schwinger_v0.2"

PREREG: dict[str, Any] = {
    "id": "schwinger-n4-v1",
    "status": "CANDIDATE: awaiting the contract owner's approval; hardware submission is refused until FROZEN",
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
    "selection": ("fewest pending jobs at submission among eligible devices; ties by device name in ascending "
                  "order; if none is eligible nothing is submitted and the run is postponed"),
    "compile": {"optimization_level": 3, "seed_transpiler": 11, "layout": "chosen by the transpiler from the "
                "device's reported calibration at submission; no manual choice",
                "audit": "noiseless output of every transpiled circuit equals the contract within 1e-9 before submission"},
    "runtime": {"primitive": "SamplerV2", "dynamical_decoupling": False, "gate_twirling": False,
                "measure_twirling": False, "mitigation": "none other than the registered charge postselection"},
    "manifest": ("one job: the 6 science circuits in tick order, then for each of them an all-0 and an all-1 "
                 "readout circuit on the same physical qubits (18 circuits), every circuit with the registered shots"),
    "retry": ("the script never cancels a job; a job that ends in error, is cancelled by the provider, or returns "
              "fewer than 18 results is logged with its id and final state and resubmitted unchanged, at most "
              "3 submissions in total; the first job that returns all 18 results is the result and is published "
              "whatever it shows; every attempted job id is published"),
    "run_rule": "every registered test passes",
}

BACKEND_KEYS = {"name", "kind", "job", "attempts", "calibration_blake2b", "retrieved_utc", "pending_jobs",
                "eligible"}
SOFTWARE_KEYS = {"python", "qiskit", "qiskit_aer", "qiskit_ibm_runtime", "repo_commit"}
AUDIT_LIMIT = Fraction(1, 10 ** 9)


def frozen(prereg: dict[str, Any]) -> bool:
    return str(prereg.get("status", "")).startswith("FROZEN")


# -- the logical circuit, as data ------------------------------------------------------------------
def logical_gates(tick: int, prereg: dict[str, Any]) -> list[list[Any]]:
    """The registered circuit for a tick: [name, qubits, angle] with the angle an exact multiple of alpha.

    "x" prepares the vacuum; "hop" is exp(-i angle (XX + YY) / 2); "rz" is exp(-i angle Z / 2) and "rzz" is
    exp(-i angle ZZ / 2); the last tick's phase layer is dropped (it cannot change a Z-basis count); every
    qubit is then measured into the classical bit of the same index. Angles are strings "p/q", in units of
    alpha = atan2(b, a) for the triple (a, b, c).
    """
    p = SR.params_of(prereg)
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


# -- the rule ----------------------------------------------------------------------------------------
def _beats(gap: Fraction, ln_bound: Fraction, kept: int, scale: Fraction = Fraction(1)) -> bool:
    """gap > scale * sqrt(ln_bound / (2 * kept)), decided exactly (gap must be positive)."""
    return gap > 0 and 2 * kept * gap * gap > scale * scale * ln_bound


def evaluate(counts: dict[int, int], tick: int, prereg: dict[str, Any]) -> dict[str, Any]:
    sites = prereg["sites"]
    q, f, nu = SR.targets(tick, prereg)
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
        "result": evaluate(SR.basis_counts(raw_counts), tick, prereg),
        "parent": parent,
    }
    rec["record_hash"] = R.record_hash(rec)
    return rec


# -- checking a run ----------------------------------------------------------------------------------
def _hex(x: Any) -> bool:
    return isinstance(x, str) and len(x) >= 32 and all(ch in "0123456789abcdef" for ch in x)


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
    if not (isinstance(b["retrieved_utc"], str) and len(b["retrieved_utc"]) == 20 and b["retrieved_utc"].endswith("Z")):
        out.append("retrieval time missing")
    att = b["attempts"]
    if not (isinstance(att, list) and 1 <= len(att) <= 3 and all(
            isinstance(a, dict) and set(a) == {"job", "state"} and isinstance(a["job"], str) and a["job"]
            and isinstance(a["state"], str) and a["state"] for a in att)):
        out.append("attempt log is not 1 to 3 entries of job id and final state")
    elif att[-1]["job"] != b["job"] or att[-1]["state"] != "DONE" or any(a["state"] == "DONE" for a in att[:-1]):
        out.append("the recorded job is not the first completed attempt")
    if not isinstance(software, dict) or set(software) != SOFTWARE_KEYS or not all(
            isinstance(v, str) and v for v in software.values()):
        out.append("software block does not name python, qiskit, aer, runtime and the repository commit")
    elif b["kind"] == "hardware" and (len(software["repo_commit"]) != 40 or not _hex(software["repo_commit"])):
        out.append("hardware run from a modified or unknown source tree")
    if b["kind"] == "hardware":
        if not frozen(prereg):
            out.append("hardware data recorded under a registration that is not frozen")
        el = b["eligible"]
        if not (isinstance(el, list) and el and all(
                isinstance(e, list) and len(e) == 2 and isinstance(e[0], str) and isinstance(e[1], int) for e in el)):
            out.append("list of eligible devices with their pending jobs missing")
        elif min((e[1], e[0]) for e in el) != (b["pending_jobs"], b["name"]):
            out.append("the device is not the one the registered selection rule picks from the recorded list")
    return out


def verify(records: list[dict[str, Any]], prereg: dict[str, Any] | None = None,
           calibration: bytes | None = None) -> list[str]:
    """Re-check a run against the registration. Returns a list of problems (empty = valid). Pure Python.

    Proves that every verdict follows from the stored counts under `prereg`, that every record carries the
    registered circuit for its tick, and that the records are complete, consistent and unaltered since
    hashing. A hardware run is valid only with its calibration file. It cannot prove that a device produced
    the counts: that rests on the published job ids, which the provider can confirm.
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
            audit_ok = Fraction(str(circ.get("audit_max_abs_diff"))) <= AUDIT_LIMIT
        except (TypeError, ValueError, ZeroDivisionError):
            audit_ok = False
        if not audit_ok:
            problems.append(f"{tag}: no passing audit of the transpiled circuit against the contract")
        phys = circ.get("physical_qubits")
        if not (isinstance(phys, list) and len(phys) == sites and len(set(phys)) == sites
                and all(isinstance(x, int) and not isinstance(x, bool) and x >= 0 for x in phys)):
            problems.append(f"{tag}: physical qubits are not {sites} distinct qubit numbers")
        ro: dict[str, Any] = r["readout"] if isinstance(r.get("readout"), dict) else {}
        if ro.get("physical_qubits") != phys or not (
                R._bits_ok(ro.get("all0"), sites) and R._bits_ok(ro.get("all1"), sites)
                and sum(ro["all0"].values()) == sum(ro["all1"].values()) == prereg["shots"]):
            problems.append(f"{tag}: readout calibration is not for this circuit's physical qubits and shots")
        if not any(p.startswith(tag) for p in problems):
            if evaluate(SR.basis_counts(r["raw_counts"]), tick, prereg) != r.get("result"):
                problems.append(f"{tag}: result does not follow from the counts")
        parent = r.get("record_hash")
    cal_hash = first["backend"].get("calibration_blake2b") if isinstance(first.get("backend"), dict) else None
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
    ok = all(evaluate(SR.basis_counts(r["raw_counts"]), r["ticks"], prereg)["pass"] for r in records)
    return ("PASS" if ok else "FAIL"), []
