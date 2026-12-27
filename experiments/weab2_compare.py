"""FE differential against two production --dry-run directories and a fresh FE batch.

From the repo root with PYTHONPATH=src:. and the registered thread settings:
  python experiments/weab2_compare.py --sample work/fe
  python experiments/weab2_compare.py work/first work/second work/fe
Only FE circuits built locally are simulated. Never execute packet QASM.
"""
import argparse
import hashlib
import json
import math
import platform
import re
import struct
from collections import Counter
from difflib import unified_diff
from fractions import Fraction
from importlib.metadata import version
from itertools import chain
from pathlib import Path

from impl import weab2_second_builder as fe

ROOT = Path(__file__).resolve().parents[1]
REG = "6dddc033afe36ef296f118575572f13d5bc72f79ffc8467814426b08f131b988"
PINS = {
    "runs/2026-12-27_FE_REGISTRATION.md":
        "4034a9aca945947473adcc529ed58877d746c53a15b4fcfe3d6ee6c6ab43590d",
    "runs/2026-12-27_FE_BARRIER_CHECK.md":
        "7f3d7c6af693616aa75bc480a073974186b2a48120c279f0a541d28c6cab7cad",
    "impl/weab2_second_builder.py":
        "2e18ff93fe6bbeab542ae6bd120545fa01bea315b89eae5787fde4a4ec87a399",
    "runs/2026-12-27_WE-AB-2_REGISTRATION.md": REG,
    "docs/contracts/CONTRACT_QuantumWalk_v0.2.md":
        "1e5de98f6f4c7489eced7b45f984c495df7111b0441b1dd6f9287c6a5d305ca6",
}
SOFTWARE = {"numpy": "2.3.5", "qiskit": "2.6.3", "qiskit_aer": "0.18.4",
            "qiskit_ibm_runtime": "0.52.1", "qiskit_qasm3_import": "0.6.0"}
# Post-freeze calibration identities from gauge_packet.SNAPSHOTS at the FE base.
CAL = {
    "fake_fez": ["74e356537d86a2d6ca057a954556e5d140f2aeeca6c447a71a5710af6d45093f",
                 "7657d388bba0530c0c3cb7ebbb55d4f66c7cf5d21f81e55b4f97aaaf804b8693"],
    "fake_kingston": ["9947a3cf6902267afae47341b101029945d731b342ca88a1411c9ad11bfe8361",
                      "0ab157926fb5002a58ef1f5a240ffbe1adaf7facbebfb0f184f86d289785efa5"],
    "fake_torino": ["5ee2380a9ac055523b80cde987725216a1b63c1089b6e208bc08db5d2be626f8",
                    "116c5692ad5669219571ce4c13132fdd68394aa543537b5ccf14a6bd2df10b11"],
}
# Public predictions, used only in comparisons.
DIMS = [(22, 92, 11), (23, 93, 11), (22, 92, 11), (23, 99, 12), (24, 100, 12),
        (10, 42, 5), (11, 45, 5), (1, 1, 0), (2, 2, 0)]
IDEAL = [(8192, 0), (0, 8192), (8192, 0), (4096, 4096), (4096, 4096)] + [(8192,)] * 4
MEANS = {
    "fake_fez": [7728, 9, 9, 7728, 7728, 9, 3856, 3856, 3856, 3856, 7913, 7960, 7941, 7941],
    "fake_kingston": [7797, 5, 5, 7797, 7797, 5, 3892, 3892, 3892, 3892, 7939, 7969, 7905, 7905],
    "fake_torino": [7260, 14, 14, 7260, 7260, 14, 3618, 3618, 3618, 3618, 7541, 7628, 7515, 7515],
}


def sha(data):
    return hashlib.sha256(data).hexdigest()


def canonical(value):
    return json.dumps(value, sort_keys=True, separators=(",", ":"), allow_nan=False).encode()


def check_pins():
    for path, digest in PINS.items():
        fe.require(sha((ROOT / path).read_bytes().replace(b"\r\n", b"\n")) == digest, path)
    fe.require(platform.python_implementation() == "CPython"
               and platform.python_version_tuple()[:2] == ("3", "12"), "Python")
    fe.require(all(version(k) == v for k, v in SOFTWARE.items()), "package pins")


def devices():
    from qiskit_ibm_runtime.fake_provider import FakeFez, FakeKingston, FakeTorino

    for cls in (FakeFez, FakeKingston, FakeTorino):
        device = cls()
        pins = [sha((Path(device.dirname) / x).read_bytes())
                for x in (device.conf_filename, device.props_filename)]
        fe.require(pins == CAL[device.name], ("calibration", device.name))
        yield device


def histogram(memory):
    fe.require(isinstance(memory, str) and len(memory) == fe.SHOTS * 6
               and not set(memory) - {"0", "1"}, "memory")
    counts = Counter(memory[i:i+6] for i in range(0, len(memory), 6))
    return {f"{j:06b}": counts[f"{j:06b}"] for j in range(64)}


def sample(directory):
    """Supplementary barrier check. One FE-ordered batch per fake backend."""
    from qiskit import qasm3
    from qiskit_aer import AerSimulator

    directory.mkdir(parents=True, exist_ok=False)
    for device in devices():
        name = device.name
        native = [fe.compile_on(fe.schedule(key), device, fe.LAYOUT[name]) for key in fe.ORDER]
        simulator = AerSimulator.from_backend(device, max_parallel_threads=1, seed_simulator=2026)
        result = simulator.run(native, shots=fe.SHOTS, memory=True).result()
        fe.require(result.success and len(result.results) == len(native), "FE Aer")
        rows = {}
        for j, key in enumerate(fe.ORDER):
            shots = result.get_memory(j)
            fe.require(len(shots) == fe.SHOTS and all(len(x) == 6 for x in shots), "width")
            mem = "".join(shots)
            fe.require({w: n for w, n in histogram(mem).items() if n} == result.get_counts(j),
                       "FE Aer histogram")
            rows[key] = [sha(qasm3.dumps(native[j]).encode()), mem]
        data = canonical(rows)
        with (directory / (name + ".json")).open("xb") as out:
            out.write(data)
        print(name, "FE ordered shots", fe.SHOTS * len(native), "sha256", sha(data), flush=True)


def packet(data):
    obj = json.loads(data)
    fe.require(set(obj) == {"body", "sha256"} and canonical(obj) == data, "packet encoding")
    fe.require(sha(canonical(obj["body"])) == obj["sha256"], "body digest")
    return obj["body"]


def em_root(name):
    """Post-freeze only. Apply lattice_em.py's encoding to FE's own fields."""
    if name.startswith("all"):
        return None
    field = fe.prepare(2 if name in ("Xpi", "Outside", "TagPi") else 0, name == "Outside")
    header = struct.pack("<4Q", 2, 12, 10, 0)
    cells = list(chain.from_iterable(field.bz))
    data = header + bytes(240 * 8) + struct.pack("<120q", *cells) + bytes(240 * 8)
    return hashlib.blake2b(data, digest_size=32, person=b"st-em-root").hexdigest()


def gate_audit(qc, wires, gate, expected_edges, law):
    """Verify compiled order and map. Reduce to measured wires for the statevector."""
    from qiskit import QuantumCircuit
    from qiskit.quantum_info import Statevector

    reduced = QuantumCircuit(6)
    measured, edges = [], []
    fe.require(qc.num_clbits == 6, "bit count")
    for inst in qc.data:
        ids = tuple(qc.find_bit(q).index for q in inst.qubits)
        op = inst.operation.name
        if op == "barrier":
            fe.require(set(ids) == set(wires), "partial barrier")
        elif op == "measure":
            measured.append((ids[0], qc.find_bit(inst.clbits[0]).index))
        else:
            fe.require(not measured, "late unitary")
            if len(ids) > 1:
                fe.require(op == gate, "entangler")
                edges.append(ids)
            reduced.append(inst.operation, [wires.index(i) for i in ids])
    fe.require(sorted(measured) == sorted(zip(wires, range(6))), "measurement map")
    fe.require(tuple(edges) == expected_edges, "edge order")
    probabilities = Statevector.from_instruction(reduced).probabilities()
    errors = [abs(float(p) - n / fe.SHOTS) for p, n in zip(probabilities, law, strict=True)]
    fe.require(all(e <= 1e-9 for e in errors), ("probabilities", errors))
    return max(errors)


def trace(text, *, drop_final=False):
    """Parse only the pinned exporter's small straight-line subset as data.

    Normalize register names and simultaneous gates, keeping each wire's
    operation order and every synchronization point. No QASM execution.
    """
    lines = text.splitlines()
    if lines[:2] != ["OPENQASM 3.0;", 'include "stdgates.inc";']:
        raise ValueError("preamble")
    decl = re.fullmatch(r"bit\[6\] (\w+);", lines[2])
    if not decl:
        raise ValueError("bits")
    cb = decl[1]
    qdecl = re.fullmatch(r"qubit\[6\] (\w+);", lines[3])
    if qdecl and cb == qdecl[1]:
        raise ValueError("duplicate register")

    def wire(token):
        pattern = re.escape(qdecl[1]) + r"\[([0-5])\]" if qdecl else r"\$(\d+)"
        m = re.fullmatch(pattern, token)
        if not m:
            raise ValueError("wire")
        return int(m[1])

    groups, group, read = [], {}, []
    for line in lines[4 if qdecl else 3:]:
        meas = re.fullmatch(re.escape(cb) + r"\[([0-5])\] = measure (.+);", line)
        if meas:
            read.append((wire(meas[2]), int(meas[1])))
            continue
        if read or not line.endswith(";"):
            raise ValueError("unexpected statement")
        gate, rest = line[:-1].split(" ", 1)
        ids = tuple(wire(q) for q in rest.split(", "))
        if gate == "barrier":
            groups.append((group, tuple(sorted(ids))))
            group = {}
        elif gate in ("h", "x", "cx", "z", "cz", "sx", "rz(pi/2)", "rz(pi)"):
            for q in ids:
                group.setdefault(q, []).append((gate, ids))
        else:
            raise ValueError("unrecognized gate")
    if (drop_final and not group and len(groups) == 1
            and groups[0][1] == tuple(sorted(q for q, _ in read))):
        group, _ = groups.pop()
    return bool(qdecl), groups, group, sorted(read)


def same_program(name, trusted, actual):
    """Allow just the redundant full final fence on the six-X readout check."""
    if actual == trusted:
        return True
    try:
        return trace(trusted, drop_final=name == "all1") == trace(actual, drop_final=name == "all1")
    except (ValueError, IndexError):
        return False


def preflight():
    """Audit the two floating representations against all 64 exact bins."""
    for device in devices():
        layout = fe.LAYOUT[device.name]
        maximum = 0.0
        for name in fe.ORDER:
            plan, law = fe.schedule(name), fe.ideal(name)
            a = gate_audit(fe.logical(plan), tuple(range(6)), "cx", fe.resources(plan)[2], law)
            b = gate_audit(fe.compile_on(plan, device, layout), layout, "cz",
                           fe.resources(plan, layout)[2], law)
            maximum = max(maximum, a, b)
        print(device.name, "FE logical/native bins", 2 * 64 * len(fe.ORDER),
              "max absolute error", f"{maximum:.4g}", flush=True)


def score_record(rows, means):
    events = list(chain.from_iterable(rows[k] for k in fe.ORDER))
    ok, gap = fe.decision(rows)
    # Combine each threshold and its radius as a single rational number.
    p = [Fraction(n, fe.SHOTS) for n in events]
    c, n, t = p[0] - p[2], p[0] - p[4], p[6] - p[8]
    mid = p[10] + p[11] - Fraction(21, 20)
    slack = dict(hits=min(p[0], p[3], p[4]) - Fraction(33, 40),
                 tag_low=min(p[6:10]) - Fraction(3, 8), tag_high=Fraction(23, 40) - max(p[6:10]),
                 switch=c - Fraction(3, 4), noise=Fraction(1, 10) - abs(n),
                 dephased=Fraction(1, 10) - abs(t), gap=gap,
                 midpoint=mid - Fraction(13, 20), readout=min(p[12:]) - Fraction(33, 40))
    fe.require(ok == (min(slack.values()) > 0), "strict decision inconsistency")
    residual = [v - w for v, w in zip(events, means, strict=True)]
    return dict(events=events, forecast=means, max_abs_error=max(map(abs, residual)),
                C=str(c), N=str(n), T=str(t), guarded_gap=str(gap + Fraction(11, 20)),
                guarded_mid=str(mid), slack={k: str(v) for k, v in slack.items()},
                verdict="PASS" if ok else "FAIL")


def timing(device, native, layout):
    delay = device.default_rep_delay
    fe.require(math.isfinite(delay) and delay > 0, "repetition delay")
    durations = []
    for qc in native:
        durations.extend(device.target["reset"][q,].duration for q in layout)
        for inst in qc.data:
            if inst.operation.name != "barrier":
                ids = tuple(qc.find_bit(b).index for b in inst.qubits)
                durations.append(device.target[inst.operation.name][ids].duration)
    fe.require(all(math.isfinite(t) and t >= 0 for t in durations), "duration")
    serial = math.ceil(1e6 * (2 + fe.SHOTS * (len(native) * delay + math.fsum(durations))))
    baseline = 2_000_000 + 350 * len(native) * fe.SHOTS
    return dict(serial_us=serial, baseline_us=baseline, estimate_us=max(serial, baseline),
                limit_us=40_000_000, used_us=0)


def differences(label, expected, actual):
    """List every changed leaf, respecting JSON types and order of lists."""
    if isinstance(expected, dict) and isinstance(actual, dict):
        for k in sorted(set(expected) | set(actual)):
            if k not in expected:
                yield f"{label}.{k}: unexpected {actual[k]!r}"
            elif k not in actual:
                yield f"{label}.{k}: missing"
            else:
                yield from differences(f"{label}.{k}", expected[k], actual[k])
    elif isinstance(expected, (tuple, list)) and isinstance(actual, (tuple, list)):
        if len(expected) != len(actual):
            yield f"{label}: expected length {len(expected)}, found {len(actual)}"
        for j, (left, right) in enumerate(zip(expected, actual)):
            yield from differences(f"{label}[{j}]", left, right)
    elif type(expected) is not type(actual) or expected != actual:
        yield f"{label}: expected {expected!r}, found {actual!r}"


def memory_diff(left, right):
    """Zero-based shot indices in packet order, production first."""
    fe.require(len(left) == len(right) == 6 * fe.SHOTS, "length")
    for i in range(0, len(left), 6):
        if left[i:i+6] != right[i:i+6]:
            yield (i // 6, left[i:i+6], right[i:i+6])


def compare(device, first, second, samples):
    from qiskit import qasm3

    name = device.name
    layout = fe.LAYOUT[name]
    issues = []
    filename = name + ".json"
    fe.require(not (first / filename).samefile(second / filename), "same replay input")
    raw = (first / filename).read_bytes()
    replay = (second / filename).read_bytes()
    body = packet(raw)
    other = packet(replay)
    paired_data = (samples / filename).read_bytes()
    draws = json.loads(paired_data)
    fe.require(canonical(draws) == paired_data, "FE batch encoding")
    fe.require(set(draws) == set(fe.ORDER), "FE batch")
    print(name, "packet", sha(raw), "fresh_byte_match", raw == replay)
    if raw != replay:
        issues.extend(differences("replay", body, other))
        issues.append("replay packet differs")
    header = dict(schema="WE-AB-2/local/1", registration=REG, backend=name,
                  software=dict(SOFTWARE, python=platform.python_version()),
                  layout=list(layout), snapshot_sha256=CAL[name], seed_simulator=2026,
                  seed_transpiler=11, optimization_level=0, routing="none", shots=fe.SHOTS)
    issues.extend(differences("header", header,
                              {k: v for k, v in body.items() if k not in ("timing", "circuits", "score")}))
    print("  conf,props", *CAL[name])
    print("  FE memory file", sha(canonical(draws)))
    rows = body["circuits"]
    fe.require([r["case"] for r in rows] == list(fe.ORDER), "circuit order")
    scores, means, compiled = {}, [], []
    worst, exact, shot_diffs, bin_diffs = 0.0, 0, 0, 0
    for j, key in enumerate(fe.ORDER):
        row = rows[j]
        plan = fe.schedule(key)
        law = fe.ideal(key)
        d, nd, edges = fe.resources(plan, layout)
        dims = d, nd, len(edges)
        issues.extend(differences(key + ".registered_dimensions", DIMS[j], dims))
        issues.extend(differences(key + ".registered_ideal", IDEAL[j], fe.score(key, law)))
        qc = fe.logical(plan)
        tc = fe.compile_on(plan, device, layout)
        compiled.append(tc)
        issues.extend(differences(key + ".compiled", dims,
                                  (qc.depth(), tc.depth(), tc.count_ops().get("cz", 0))))
        worst = max(worst, gate_audit(qc, tuple(range(6)), "cx", fe.resources(plan)[2], law),
                    gate_audit(tc, layout, "cz", edges, law))
        data = [qasm3.dumps(qc), qasm3.dumps(tc)]
        fe.require(len(row["qasm3"]) == 2 and all(type(s) is str for s in row["qasm3"]), "QASM")
        for k, kind in enumerate(("logical", "native")):
            trusted, actual = data[k], row["qasm3"][k]
            if key in ("all0", "all1") and re.search(r"\bbarrier\b", actual):
                issues.append(key + " " + kind + " production readout barrier")
            if actual != trusted:
                print("  QASM DIFF", key, kind, "FE", sha(trusted.encode()),
                      "production", sha(actual.encode()))
                print("".join(unified_diff(trusted.splitlines(True), actual.splitlines(True),
                                           fromfile="FE", tofile="packet", n=1)), end="")
                if not same_program(key, trusted, actual):
                    issues.append(key + " " + kind + " differs beyond redundant all1 barrier")
            else:
                exact += 1
        den = 1 if key.startswith("all") else 2 if key == "MidZ" else 32 if key == "MidX" else 4
        expected = dict(case=key, depth=[d, nd], cz=len(edges), em_root=em_root(key),
                        weights=[mass * den // fe.SHOTS for mass in law], denominator=den,
                        sha256=[sha(s.encode()) for s in row["qasm3"]], counts=histogram(row["memory"]))
        issues.extend(differences(key, expected,
                                  {k: v for k, v in row.items() if k not in ("memory", "qasm3")}))
        fe.require(type(row["denominator"]) is int and row["denominator"] > 0
                   and len(row["weights"]) == 64, "weights")
        ideal_counts = [Fraction(n * fe.SHOTS, row["denominator"]) for n in row["weights"]]
        for z, (a, b) in enumerate(zip(law, ideal_counts, strict=True)):
            if a != b:
                issues.append(f"{key} ideal {z:06b} FE {a} production {b}")
        if fe.score(key, law) != fe.score(key, ideal_counts):
            issues.append(f"{key} ideal score FE {fe.score(key, law)} production {fe.score(key, ideal_counts)}")
        scores[key] = fe.score(key, list(expected["counts"].values()))
        avg = fe.forecast(key, device.target, layout)
        rounded = tuple(map(round, avg))
        means.extend(rounded)
        errors = tuple(a - b for a, b in zip(scores[key], rounded, strict=True))
        print(" ", key, "ideal", *fe.score(key, law), "mean", *(f"{x:.6f}" for x in avg),
              "rounded", *rounded, "observed", *scores[key], "delta", *errors)
        native_hash, own = draws[key]
        fe.require(native_hash == sha(data[1].encode()), "FE native identity")
        own_counts = histogram(own)
        for diff in memory_diff(row["memory"], own):
            shot_diffs += 1
            print("  PAIRED SHOT DIFF", key, *diff)
        for diff in differences(key, expected["counts"], own_counts):
            bin_diffs += 1
            print("  PAIRED BIN DIFF", diff)
    budget = timing(device, compiled, layout)
    issues.extend(differences("timing", budget, body["timing"]))
    fe.require(budget["estimate_us"] <= budget["limit_us"], "time cap")
    issues.extend(differences("registered_forecast", MEANS[name], means))
    registered = score_record(scores, means)
    issues.extend(differences("score", registered, body["score"]))
    if registered["verdict"] != "PASS":
        issues.append("local PASS prediction missed")
    print("  QASM exact", exact, "/ 18 | max FE probability error", f"{worst:.3g}",
          "| paired shot differences", shot_diffs, "| paired bin differences", bin_diffs)
    print("  forecast max |delta|", registered["max_abs_error"], "gap excess",
          registered["slack"]["gap"], "verdict", registered["verdict"],
          "estimated us", budget["estimate_us"], "QPU us", budget["used_us"])
    for issue in issues:
        print("  MISMATCH", issue)
    print("  primary mismatches", len(issues))
    return not issues, not (shot_diffs or bin_diffs)


def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("--sample", type=Path, metavar="NEW_DIR")
    parser.add_argument("directories", nargs="*", type=Path)
    args = parser.parse_args()
    if len(args.directories) != (0 if args.sample else 3):
        parser.error("use --sample NEW_DIR or give FIRST SECOND FE directories")
    try:
        check_pins()
        if args.sample:
            preflight()
            sample(args.sample)
            return 0
        print("FE pins OK", platform.python_version(), SOFTWARE)
        print("Order of each pair D+ D-. Delta = draws minus rounded means.")
        results, invalid = [], False
        for device in devices():
            try:
                results.append(compare(device, *args.directories))
            except Exception as exc:
                print(device.name, "INVALID", type(exc).__name__, str(exc))
                invalid = True
        if invalid or len(results) != 3:
            print("FE INVALID")
            return 2
        primary, paired = map(all, zip(*results))
        print("FE", "PASS" if primary else "FAIL", "| supplementary paired check",
              "PASS" if paired else "FAIL")
        return 0 if primary and paired else 1
    except Exception as exc:
        print("FE INVALID", type(exc).__name__, str(exc))
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
