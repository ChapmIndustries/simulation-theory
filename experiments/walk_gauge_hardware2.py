"""WE-AB-2. Local replay, one interactive Fez attempt, same-ID retrieval and offline scoring."""

from __future__ import annotations

import argparse
import sys
from fractions import Fraction
from pathlib import Path
from typing import Any, NoReturn

from simtheory.quantum import gauge_walk_hw2 as g
from simtheory.quantum import weab2_live as live
from simtheory.quantum.ibm_readonly import Reject, digest, encode, need, parse
from simtheory.quantum.weab2_batch import audit as audit
from simtheory.quantum.weab2_batch import device, prepare, save, software, timing

Data = dict[str, Any]


def rehearse(name: str) -> Data:
    """Rebuild from trusted code only. Never execute text or options supplied by a packet."""
    g.registration()
    sw = software()
    backend, pins = device(name)
    from qiskit_aer import AerSimulator

    circuits, rows = prepare(backend)
    budget = timing(backend, circuits, g.LAYOUT[name])
    sim = AerSimulator.from_backend(backend, seed_simulator=g.SEED, max_parallel_threads=1)
    result = sim.run(circuits, shots=g.SHOTS, memory=True).result()
    need(result.success and len(result.results) == len(rows), "Aer batch")
    for i, row in enumerate(rows):
        bits = result.get_memory(i)
        need(len(bits) == g.SHOTS and all(len(b) == 6 for b in bits), "shot width")
        memory = "".join(bits)
        counts = g.histogram(memory)
        need({k: n for k, n in counts.items() if n} == result.get_counts(i), "Aer histogram")
        row.update(memory=memory, counts=counts)
    score = g.decision(name, [row["counts"] for row in rows])
    body = {"schema": "WE-AB-2/local/1", "registration": g.REG, "backend": name,
            "snapshot_sha256": pins, "software": sw, "layout": list(g.LAYOUT[name]),
            "seed_simulator": g.SEED, "seed_transpiler": 11, "optimization_level": 0,
            "routing": "none", "shots": g.SHOTS, "timing": budget, "circuits": rows, "score": score}
    return {"body": body, "sha256": digest(encode(body))}


def verify(path: Path) -> Data:
    """Byte replay, including seeded shot order. No trust in self-reported scores or hashes."""
    with path.open("rb") as handle:
        data = handle.read(2_000_001)
    need(len(data) <= 2_000_000, "oversize packet")
    packet = parse(data)
    need("intent" not in packet, "hardware verification requires --job and --intent")
    body = packet["body"]
    need(encode(packet) == data and digest(encode(body)) == packet["sha256"], "packet digest or encoding")
    need(body["registration"] == g.REG and body["schema"] == "WE-AB-2/local/1", "packet type")
    name = body["backend"]
    need(name in g.LAYOUT, "snapshot only")
    need(encode(rehearse(name)) == data, "seeded replay differs")
    return packet


def report(packet: Data) -> bool:
    hardware = "intent" in packet
    body = packet["intent"] if hardware else packet["body"]
    score = packet["return"]["score"] if hardware else body["score"]
    timing_row = body["timing"]
    if hardware:
        print("HARDWARE CLAIM / ORIGIN UNVERIFIED | job", packet["return"]["job"], "| forecast uses fake_fez")
    usage = packet["return"]["seconds"] if hardware else 0
    print(body["backend"], "layout", *body["layout"], "packet_sha256", digest(encode(packet)))
    print("  us serial", timing_row["serial_us"], "planned", timing_row["estimate_us"],
          "ceiling", timing_row["limit_us"], "QPU used s", usage)
    offset = 0
    for row in body["circuits"]:
        size = 2 if offset < 10 else 1
        span = slice(offset, offset + size)
        print(f"  {row['case']:7} depth={row['depth'][0]}/{row['depth'][1]} CZ={row['cz']}",
              "observed", *score["events"][span], "forecast", *score["forecast"][span])
        offset += size
    print("  max absolute forecast error", score["max_abs_error"], "shots")
    print(" ", *(f"{key}={float(Fraction(score[key])):.6f}" for key in ("C", "N", "T", "guarded_gap", "guarded_mid")))
    print("  slack", *(f"{k}={float(Fraction(v)):.6f}" for k, v in sorted(score["slack"].items())))
    print("  hardware science" if hardware else "  local", score["verdict"])
    return score["verdict"] == "PASS"


class Parser(argparse.ArgumentParser):
    def error(self, message: str) -> NoReturn:
        # argparse normally echoes rejected argv, which could contain pasted credentials.
        super().error("invalid arguments, see --help")


def main(argv: list[str] | None = None) -> int:
    parser = Parser(description=__doc__, allow_abbrev=False)
    action = parser.add_mutually_exclusive_group(required=True)
    action.add_argument("--dry-run", type=Path, metavar="NEW_DIR", help="all three local noise models")
    action.add_argument("--backend", choices=tuple(g.LAYOUT), help="one local snapshot")
    action.add_argument("--verify", "--check", type=Path, metavar="FILE", help="offline seeded replay or witnessed result")
    action.add_argument("--live", metavar="REVIEWED_COMMIT", help="interactive, one real ibm_fez job")
    action.add_argument("--collect", action="store_true", help="read only the witnessed job")
    parser.add_argument("--job", help="independently recorded job ID")
    parser.add_argument("--intent", help="independently recorded intent SHA-256")
    parser.add_argument("--key-file", type=Path, metavar="JSON", help="path to an IBM Cloud API key file")
    parser.add_argument("--out", type=Path, metavar="NEW_JSON")
    args = parser.parse_args(argv)
    if (args.backend is None) != (args.out is None):
        parser.error("--out is required with --backend only")
    online = args.live is not None or args.collect
    pins = args.job is not None or args.intent is not None
    if args.key_file is not None and not online:
        parser.error("--key-file is only for --live or --collect")
    if pins and not (args.collect or args.verify is not None):
        parser.error("receipt pins require --verify or --collect")
    if (args.collect or pins) and not (args.job and args.intent):
        parser.error("hardware verification and collection require --job and --intent")
    try:
        g.registration()
        if online or pins:
            if args.live is not None:
                packet = live.launch(args.live, args.key_file)
            elif args.collect:
                packet = live.collect(args.job, args.intent, args.key_file)
            else:
                packet = live.verify(args.verify, args.job, args.intent)
            return 0 if report(packet) else 1
        print("WE-AB-2 | local Aer | registration", g.REG)
        print("9 x 8192 | simulator seed 2026 | transpiler seed 11 | no hardware verdict")
        if args.verify is not None:
            return 0 if report(verify(args.verify)) else 1
        if args.backend is not None:
            packet = rehearse(args.backend)
            save(args.out, packet)
            return 0 if report(packet) else 1
        args.dry_run.mkdir(parents=True, exist_ok=False)
        outcomes = {}
        for name in g.LAYOUT:
            packet = rehearse(name)
            save(args.dry_run / (name + ".json"), packet)
            outcomes[name] = report(packet)
        print("all-device forecast", "MATCH" if all(outcomes.values()) else "MISMATCH")
        return 0 if outcomes["fake_fez"] else 1
    except (Exception, SystemExit, KeyboardInterrupt) as exc:
        # Do not interpolate SDK exceptions, account identifiers, file contents or rejected inputs.
        reason = exc.code if isinstance(exc, Reject) else "operation did not complete"
        if online and reason not in {
            "missing or invalid credential", "interactive approval required", "reviewed source", "prior intent",
            "review absent", "approval absent", "usage pending", "reported usage exceeds 40 s",
            "already collected, use --verify", "dirty or changed checkout", "insufficient or ambiguous allocation",
            "stale or future calibration", "time estimate exceeds ceiling", "pre-send drift", "Fez unavailable",
            "frozen Fez layout", "compiled layout", "batch would split", "Fez QASM manifest",
        }:
            reason = "preflight, submission or evidence check incomplete"
        print("INVALID", reason, file=sys.stderr)
        if online:
            print("HOLD. Preserve the journal, reconcile provider history and never resubmit.", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
