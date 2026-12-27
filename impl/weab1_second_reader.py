"""Offline second reading of the exact WE-AB-1 snapshot. No SDK or project imports.

Run from any directory with Python 3.11+. Optional argument = repository root.
Exit 0 = local science PASS, 1 = valid science miss, 2 = invalid local packet.
An external evidence gap never becomes a claim of provider authentication.
"""

import argparse
import ast
import base64
import bisect
import cmath
import hashlib
import json
import math
import re
import sys
import zlib
from datetime import datetime
from fractions import Fraction as F
from itertools import accumulate, groupby
from pathlib import Path

BASE = "9adeaa0a17b1d5ea05676b248ac9ef6a8f6e7bc0"
SOURCE = "90a0dfe61d47e8d31225123b31b226ca23bab987"
REG = "runs/2026-12-26_gauge_walk_hw_REGISTRATION.md"
PACK = "runs/2026-12-27_WE-AB-1_ibm_fez"
READS = ("read-dxvpfk60", "read-unqs8joh")
LOG = "WE-AB-1_live_log.txt"
JOB = "dco937ss3rfc73bhjf80"
PLAN = "7a9226aa12cbef7fc8bbe69fc0a2e35621c6d1cf91e5d731d709147a8237dc41"
INTENT = "fd7ab73a229fbd1ec3dce74d73bf35ad9aa61634e8386e036bacbfad2b0314ad"
# Extra snapshot anchor, not an external signature or a provider record.
INDEX = "ab2640e30a0ca72a03037ba7610b03665b1a6c76c1d7418ff47cc49369ce0678"
DEVICE = "ibm_fez"
N, REPS, RANK = 8192, 1000, 995
NAMES = ["X_0", "X_pi", "single_0", "all0", "all1"]
IDEALS = [N, 0, N // 2, N, 0]
DEPTHS = [8, 9, 11, 1, 2]
MARGIN, LIMIT = F(1, 50), F(1, 10)
MASK = (1 << 64) - 1
OPTIONS = {
    "dynamical_decoupling": {"enable": False},
    "execution": {"init_qubits": True, "meas_type": "classified"},
    "twirling": {"enable_gates": False, "enable_measure": False},
}
VERSIONS = {
    "numpy": "2.3.5",
    "qiskit": "2.6.3",
    "qiskit_aer": "0.18.4",
    "qiskit_ibm_runtime": "0.52.1",
    "qiskit_qasm3_import": "0.6.0",
    "repo_commit": SOURCE,
}


def sha(data):
    return hashlib.sha256(data).hexdigest()


def canonical(obj):
    return json.dumps(obj, sort_keys=True, separators=(",", ":"), allow_nan=False).encode("ascii")


def need(test, reason):
    if not test:
        raise ValueError(reason)


def unique(pairs):
    obj = dict(pairs)
    need(len(obj) == len(pairs), "duplicate JSON member")
    return obj


def load(data):
    obj = json.loads(data.decode("utf-8"), object_pairs_hook=unique)
    canonical(obj)  # also reject NaN or infinity
    return obj


def show(ok, label):
    print("PASS" if ok else "FAIL", label)
    return bool(ok)


class Audit:
    """Keep local integrity distinct from science and external corroboration."""

    def __init__(self):
        self.failed = 0

    def check(self, ok, label):
        self.failed += int(not show(ok, label))
        return ok

    def same(self, left, right, label):
        # JSON comparison distinguishes false from 0 and 8192.0 from 8192.
        return self.check(canonical(left) == canonical(right), label)


def files(a, folder):
    expected = {"intent.json", "receipt.json", "job.json", LOG}
    expected.update(f"{r}/{kind}.json" for r in READS for kind in ("raw", "status", "usage"))
    paths = list(folder.rglob("*"))
    need(not folder.is_symlink() and not any(p.is_symlink() for p in paths), "symlink in bundle")
    actual = {p.relative_to(folder).as_posix() for p in paths if p.is_file()}
    a.check(
        actual == expected | {"SHA256SUMS"},
        f"bundle inventory difference {sorted(actual ^ (expected | {'SHA256SUMS'}))}",
    )
    index = (folder / "SHA256SUMS").read_bytes()
    a.check(sha(index) == INDEX, f"SHA256SUMS snapshot {sha(index)}")
    # Read known paths once. Never follow a path supplied by an index line.
    data = {p: (folder / p).read_bytes() for p in sorted(actual & expected)}
    seen = set()
    for no, line in enumerate(index.decode("ascii").splitlines(), 1):
        m = re.fullmatch(r"([0-9a-f]{64})  \./([A-Za-z0-9_./-]+)", line)
        if not m or m[2] not in expected:
            a.check(False, f"SHA256SUMS line {no} malformed or unknown path")
            continue
        p = m[2]
        digest = sha(data[p]) if p in data else "MISSING"
        a.check(p not in seen and digest == m[1], f"SHA256SUMS line {no} unique {p} {digest}")
        seen.add(p)
    a.check(seen == expected == set(data), "all ten payloads covered")
    return data


def registration(a, content):
    need(a.check(sha(content) == PLAN, f"frozen plan SHA-256 {sha(content)}"), "wrong registration")
    text = content.decode("utf-8")
    rows = [[x.strip() for x in line.strip("|").split("|")] for line in text.splitlines() if line.startswith("|")]
    circuits = [r for r in rows if len(r) == 7 and r[0].isdigit()]
    a.same(
        [(int(r[0]), r[1], int(r[-1])) for r in circuits],
        list(zip(range(1, 6), NAMES, IDEALS)),
        "registered order, labels and ideal zeros",
    )
    pins = [r for r in rows if len(r) == 2 and re.fullmatch("[a-f0-9]{64}", r[1])]
    need(a.same([r[0] for r in pins], NAMES, "five named frozen native digests"), "bad pins")
    manifests = [r[-1] for r in rows if r[0].startswith("Heron ")]
    digest = sha(canonical([[name, h, N] for name, h in pins]))
    a.same(manifests, [digest, digest], f"registered manifest from compact triples {digest}")
    return [p[1] for p in pins], digest


def journal(a, data, pins, manifest):
    intent, receipt, job = (load(data[x + ".json"]) for x in ("intent", "receipt", "job"))
    actual = sha(data["intent.json"])
    a.check(actual == INTENT, f"exact intent.json SHA-256 {actual}")
    a.same(receipt, {"job": JOB, "intent_sha256": actual}, f"receipt binds intent to {JOB}")
    a.check(canonical(job["intent"]) == data["intent.json"], "embedded intent matches exact standalone bytes")
    a.check(canonical(job["receipt"]) == data["receipt.json"], "embedded receipt matches exact standalone bytes")
    seal = sha(canonical({k: v for k, v in job.items() if k != "sha256"}))
    a.check(seal == job["sha256"], f"job.sha256 without self field {seal}")
    for field, target in {
        "registration": PLAN,
        "schema": "WE-AB-1/CC-1",
        "kind": "hardware",
        "attempt": 1,
        "private": False,
        "device": DEVICE,
        "wire": 0,
        "names": NAMES,
        "shots": N,
        "native_sha256": pins,
        "manifest": manifest,
        "max_execution_time": 20,
        "estimate_us": 2_000_000 + 350 * 5 * N,
        "planned_ms": 16_336,
        "options": OPTIONS,
    }.items():
        a.same(
            intent[field], target, f"intent.{field} matches {target if field != 'native_sha256' else 'frozen order'}"
        )
    sw = intent["software"]
    a.check(bool(re.fullmatch(r"3\.12\.\d+", sw["python"])), f"declared Python {sw['python']}")
    for key, value in VERSIONS.items():
        a.same(sw[key], value, f"declared {key} {value}")

    queues = intent["queues"]
    need(
        all(len(pair) == 2 and all(type(x) is int and x >= 0 for x in pair) for pair in queues.values()),
        "bad [revision, pending] queue entry",
    )
    best = min((pending, name) for name, (rev, pending) in queues.items() if rev >= 2)
    a.check(best[1] == intent["device"] == DEVICE, f"minimum among recorded queues {queues} -> {best}")
    cal = intent["calibration"]
    chash = sha(canonical(cal))
    a.check(chash == intent["calibration_sha256"], f"calibration SHA-256 {chash}")
    a.check(
        cal["backend_name"] == DEVICE and bool(cal["last_update_date"]),
        f"calibration matches {DEVICE} updated {cal['last_update_date']}",
    )
    wire = {p["name"]: p["value"] for p in cal["qubits"][0]}
    gates = {g["gate"] for g in cal["gates"] if g["qubits"] == [0]}
    a.check(
        {"T1", "T2", "readout_error"} <= wire.keys() and {"rz", "sx", "x", "measure"} <= gates,
        f"wire 0 calibration and gate entries present, readout_error={wire.get('readout_error')}",
    )
    result = job["return"]
    for key, target in {"job": JOB, "backend": DEVICE, "status": "DONE", "primitive": "sampler"}.items():
        a.same(result[key], target, f"return.{key} {target}")
    return intent, result


def check_log(a, data, intent):
    lines = [x.strip() for x in data[LOG].decode().splitlines() if x.strip()]
    approve = "APPROVE WE-AB-1 20s " + INTENT
    events = [
        f"Reviewed commit {SOURCE} registration {PLAN} manifest {intent['manifest']}",
        "[driver typed REVIEWED WE-AB-1]",
        "REVIEWED WE-AB-1",
        "Witness and archive intent.json before authorizing " + INTENT,
        "Billing instance SHA-256 " + intent["instance_sha256"],
        f"Selected {DEVICE} queues {intent['queues']} estimate us {intent['estimate_us']}",
        f"[driver typed {approve}]",
        approve,
        "Archive this job ID with the witness now " + JOB,
        "INVALID usage pending",
        "HOLD. Preserve the journal and reconcile provider history. Never resubmit.",
    ]
    a.check(
        all(lines.count(e) == 1 for e in events)
        and [s for s in lines if s in events] == events
        and lines[-1].endswith("exit 2"),
        "log binds review, intent, billing hash, selection, driver prompts, ID and pending HOLD exit 2",
    )
    a.check(
        any("SamplerV2(" in s for s in lines) and any("Instance was not set" in s for s in lines),
        "log records SamplerV2 and automatic instance selection",
    )


def ideal_zero(gates):
    """Apply single-wire gates to |0>. Only the frozen grammar is supported."""
    x, y = 1 + 0j, 0j
    for op in gates:
        if op == "barrier":
            continue
        if op == "x":
            x, y = y, x
        elif op == "h":
            x, y = (x + y) / math.sqrt(2), (x - y) / math.sqrt(2)
        elif op == "z":
            y = -y
        elif op == "sx":
            a, b = (1 + 1j) / 2, (1 - 1j) / 2
            x, y = a * x + b * y, b * x + a * y
        else:
            theta = {"rz(pi/2)": math.pi / 2, "rz(pi)": math.pi}[op]
            f = cmath.exp(0.5j * theta)
            x, y = x * f.conjugate(), y * f
    need(abs(abs(x) ** 2 + abs(y) ** 2 - 1) < 1e-12, "ideal state norm")
    return abs(x) ** 2


def native(a, intent, rows, pins, manifest):
    need(a.same([r["name"] for r in rows], NAMES, "one ordered return of five entries"), "row order")
    h = ["rz(pi/2)", "sx", "rz(pi/2)"]
    bar = "barrier"
    operations = [
        h + [bar, bar, "x"] + h,
        h + [bar, "rz(pi)", bar, "x"] + h,
        h + [bar] + h + [bar, bar, "x"] + h,
        [],
        ["x"],
    ]
    logical = ["hxh", "hzxh", "hhxh", "", "x"]
    triples = []
    for i, (r, ops) in enumerate(zip(rows, operations, strict=True)):
        name = r["name"]
        text = r["qasm3"]
        digest = sha(text.encode("utf-8"))
        a.check(digest == pins[i] == intent["native_sha256"][i], f"{name} QASM UTF-8 = intent = plan {digest}")
        expected = ["OPENQASM 3.0;", 'include "stdgates.inc";', "bit[1] c;"]
        expected += [gate + " $0;" for gate in ops] + ["c[0] = measure $0;"]
        depth = len(ops) - ops.count(bar) + 1
        a.check(
            text == "\n".join(expected) + "\n" and depth == DEPTHS[i],
            f"{name} exact sequence, angles, barriers, only $0 -> c[0], depth {depth}, no 2Q",
        )
        parsed = [line.removesuffix(" $0;") for line in text.splitlines()[3:-1]]
        ideal = IDEALS[i] / N
        a.check(
            max(abs(ideal_zero(g) - ideal) for g in (logical[i], parsed)) <= 1e-9,
            f"{name} logical and native ideal P(0)={ideal:g} within 1e-9",
        )
        a.same(r["shots"], N, f"{name} shots {N}")
        triples.append([name, digest, r["shots"]])
    digest = sha(canonical(triples))
    a.check(digest == manifest == intent["manifest"], f"returned ordered manifest {digest}")


def unwrap(obj, kind):
    need(set(obj) == {"__type__", "__value__"} and obj["__type__"] == kind, f"expected {kind}")
    return obj["__value__"]


def bits(pub):
    """Decode only the observed scalar c / uint8 NPY v1 format. No pickle."""
    data = unwrap(unwrap(pub, "SamplerPubResult")["data"], "DataBin")
    need(
        data["shape"] == [] and data["field_names"] == ["c"] and set(data["fields"]) == {"c"},
        "expected one scalar c register",
    )
    box = unwrap(data["fields"]["c"], "BitArray")
    need(type(box["num_bits"]) is int and box["num_bits"] == 1, "expected one bit")
    encoded = unwrap(box["array"], "ndarray")
    compressed = base64.b64decode(encoded, validate=True)
    stream = zlib.decompressobj()
    buf = stream.decompress(compressed, N + 1024)
    need(stream.eof and not stream.unused_data and not stream.unconsumed_tail, "incorrect zlib framing")
    need(buf[:8] == b"\x93NUMPY\x01\x00", "expected NPY v1")
    end = 10 + int.from_bytes(buf[8:10], "little")
    need(end <= 1024 and buf[end - 1 : end] == b"\n", "bad header length")
    head = ast.literal_eval(buf[10:end].decode("ascii"))
    need(
        head == {"descr": "|u1", "fortran_order": False, "shape": (N, 1)}
        and head["fortran_order"] is False
        and all(type(x) is int for x in head["shape"]),
        "wrong dtype, order or dimensions",
    )
    payload = buf[end:]
    need(len(payload) == N and set(payload) <= {0, 1}, "shot length or nonbinary byte")
    return payload.translate(bytes.maketrans(b"\x00\x01", b"01")).decode("ascii")


def read_raw(a, data, directory, rows):
    def get(kind):
        return load(data[f"{directory}/{kind}.json"])

    status = get("status")
    a.same(status, {"job": JOB, "state": "DONE"}, f"{directory} status and job")
    seconds = get("usage")["seconds"]
    need(type(seconds) is int and seconds >= 0, "invalid usage value")
    result = unwrap(get("raw"), "PrimitiveResult")
    meta = result["metadata"]
    pubs = result["pub_results"]
    need(
        a.check(meta["version"] == 2 and len(pubs) == 5, f"{directory} version 2 with 5 ordered PUBs"),
        "incomplete return",
    )
    a.check(
        all(pub["__value__"]["metadata"]["circuit_metadata"] == {} for pub in pubs)
        and not ({"job", "job_id", "backend", "backend_name"} & (result.keys() | meta.keys())),
        f"{directory} inventory confirms no raw job/backend identity or circuit labels",
    )
    spans = unwrap(meta["execution"]["execution_spans"], "ExecutionSpans")["spans"]
    need(len(spans) == 1, "expected one recorded execution span")
    span = unwrap(spans[0], "DoubleSliceSpan")
    start, stop = (datetime.fromisoformat(unwrap(span[k], "datetime")) for k in ("start", "stop"))
    a.same(
        span["data_slices"],
        {str(i): [[N], 0, 1, 0, N] for i in range(5)},
        f"{directory} all five span slices cover 8192 shots",
    )
    a.check(
        stop > start,
        f"{directory} span {start.isoformat()} to {stop.isoformat()} "
        f"({(stop - start).total_seconds():.6f} s, no zone, not billed time)",
    )
    sequences = []
    for name, pub, row in zip(NAMES, pubs, rows, strict=True):
        s = bits(pub)
        counts = {b: s.count(b) for b in "01"}
        a.check(
            sum(counts.values()) == N,
            f"{directory} {name} register c width 1 uint8 ({N},1) "
            f"n0={counts['0']} n1={counts['1']} ASCII bits SHA-256 {sha(s.encode())}",
        )
        a.same(s, row["bits"], f"{directory} {name} all ordered bits equal return")
        a.same(counts, row["counts"], f"{directory} {name} bins equal return")
        sequences.append(s)
    return sequences, seconds


def reconcile(a, data, result):
    rows = result["rows"]
    first, x = read_raw(a, data, READS[0], rows)
    second, y = read_raw(a, data, READS[1], rows)
    a.check(
        data[f"{READS[0]}/raw.json"] == data[f"{READS[1]}/raw.json"] and first == second,
        "raw files and decoded sequences identical, one batch only",
    )
    # Directory names do not establish time order. The log documents pending usage.
    a.check(
        x == 0 and 0 < y <= 20 and type(result["seconds"]) is int and result["seconds"] == y,
        f"local reconciliation {READS[0]}={x}s pending, {READS[1]}={y}s, return={result['seconds']}s within 20s",
    )
    a.check(sum(map(len, first)) == 40960, "40960 shots including both complete readout controls")
    return [s.count("0") for s in first]


def draw_blocks(seed):
    """Consecutive SplitMix64 draws. For 8192 bins multiply-high takes the top 13 bits."""
    state = seed
    for _ in range(REPS):
        block = []
        for _ in range(N):
            state = (state + 0x9E3779B97F4A7C15) & MASK
            z = state
            z ^= z >> 30
            z = z * 0xBF58476D1CE4E5B9 & MASK
            z ^= z >> 27
            z = z * 0x94D049BB133111EB & MASK
            z ^= z >> 31
            block.append(z >> 51)
        yield block


def bound(observed, upper):
    return max(observed, upper) + MARGIN


def score(n0, target, seed):
    """Direct order statistic plus inversion for every possible empirical count."""
    radius = math.ceil(N * (LIMIT - MARGIN)) - 1
    lo, hi = max(0, target - radius), min(N, target + radius)
    errors = []
    diff = [0] * (N + 2)
    for draws in draw_blocks(seed):
        draws.sort()
        # In sorted 0,1 bins a shot is zero exactly when draw < n0.
        zeros = bisect.bisect_left(draws, n0)
        errors.append(abs(zeros - target))
        # This resample is in [lo,hi] iff left <= n0 <= right, including ties.
        left = draws[lo - 1] + 1 if lo else 0
        right = draws[hi] if hi < N else N
        if left <= right:
            diff[left] += 1
            diff[right + 1] -= 1
    accepted = [lo <= k <= hi and votes >= RANK for k, votes in enumerate(accumulate(diff[:-1]))]
    intervals = []
    for valid, group in groupby(range(N + 1), key=accepted.__getitem__):
        if valid:
            run = list(group)
            intervals.append((run[0], run[-1]))
    t = F(abs(n0 - target), N)
    u = F(sorted(errors)[RANK - 1], N)
    b = bound(t, u)
    need(accepted[n0] == (b < LIMIT), "inversion and direct verdict disagree")
    return t, u, b, intervals


def science(zeros):
    results = []
    for i, name in enumerate(NAMES[:3], 1):
        n = zeros[i - 1]
        seed = 20261225 + i
        t, u, b, intervals = score(n, IDEALS[i - 1], seed)
        show(True, f"{name} seed={seed} exact n0 bands inclusive {intervals}, inversion agrees")
        results.append(
            show(b < LIMIT, f"science {name} n0={n} n1={N - n} T={t} U={u} B={b} ({float(b):.9f}) strict B<1/10")
        )
    for name, n in zip(NAMES[3:], zeros[3:], strict=True):
        show(True, f"complete descriptive {name} n0={n} n1={N - n}, no value gate")
    contrast = F(zeros[0] - zeros[1], N)
    show(contrast > F(21, 25), f"forecast only signed contrast={contrast} ({float(contrast):.12f}) > 0.84")
    return show(all(results), "single science decision " + "".join("P" if v else "F" for v in results))


def limitations():
    # Each FAIL here means external corroboration is absent from this fixed archive.
    for gap in (
        "inputs: intent.native_sha256 gives digests only. Recover provider PUBs, ordered text, wire and shots. "
        "Raw circuit_metadata is empty. Row names and QASM are local bindings.",
        "outputs: raw lacks job ID and backend. Obtain an independent authenticated read of job, "
        "device, five ordered c streams, timestamps, privacy, sampler options and status.",
        "usage: confirm final ledger seconds, pending zero, allocation before launch and sub-job history. "
        "No timestamped history in usage.json. Span length is a different quantity.",
        "one attempt: attempt=1 and two matching reads cannot rule out omitted runs. "
        "Reconcile account history with instance_sha256, selection and submission times.",
        "selection: verify complete operational nonsimulator inventory, revisions, queues, "
        "wire availability and contemporaneous calibration with provider records.",
        "authorization: driver text is not a verified identity. Obtain separate approval for source and budget, "
        "independently timed freeze and witness archives of pre-send intent and returned job ID.",
        "provenance: obtain build and launch evidence for clean source, actual versions, transpiler options, "
        "ideal and round-trip audits and single-call journal. A version string alone cannot establish execution.",
    ):
        show(False, "[external] " + gap)


def review(root):
    a = Audit()
    print("WE-AB-1 independent local reader | snapshot", BASE)
    try:
        pins, manifest = registration(a, (root / REG).read_bytes())
        data = files(a, root / PACK)
        intent, result = journal(a, data, pins, manifest)
        check_log(a, data, intent)
        native(a, intent, result["rows"], pins, manifest)
        zeros = reconcile(a, data, result)
    except (
        ValueError,
        OSError,
        SyntaxError,
        KeyError,
        IndexError,
        TypeError,
        AttributeError,
        zlib.error,
        RecursionError,
        OverflowError,
    ) as exc:
        a.check(False, f"required evidence unreadable: {type(exc).__name__} {str(exc)[:120]}")
    if a.failed:
        show(False, f"local INVALID ({a.failed} failed checks), no science acceptance")
        return 2
    show(True, "local evidence complete under pending-usage reconciliation")
    print("Local scoring | DECLARED external gaps below are separate from the science gate")
    ok = science(zeros)
    limitations()
    show(ok, "local decision | provider origin UNVERIFIED")
    return 0 if ok else 1


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path, nargs="?", default=Path(__file__).resolve().parents[1])
    sys.exit(review(parser.parse_args().root))
