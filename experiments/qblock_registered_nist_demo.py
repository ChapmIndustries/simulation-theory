"""Retrospective NIST replay. No evidence of prospective publication or hardware."""

import json
import sys
from dataclasses import replace
from pathlib import Path
from tempfile import TemporaryDirectory
from typing import Any

from simtheory.ledger import H
from simtheory.quantum import qblock as q
from simtheory.quantum import qblock_chain5 as c
from simtheory.quantum import qblock_registration6 as r
from simtheory.quantum.qblock_beacon import BeaconAdapter, BeaconDescriptor

DIR = Path(__file__).parent / "golden"
FIRST = 2066072
PIN = bytes.fromhex("ae2fc7e88420a17f75bb9dc7a6ae5312ce8409b2816600bae536317ae6a7953b")


def setup() -> tuple[q.Genesis, q.Manifest]:
    m = q.Manifest(tuple((b, b, H(q.P_LOGICAL, bytes([b]))) for b in q.NEUTRAL))
    return q.Genesis(b"s" * 32, m.digest(), b"r" * 32), m


def reveal(state: r.RegisteredChain6, pulse: bytes, counts: tuple[int, ...] | None = None) -> tuple[bytes, ...]:
    s = state.chain
    h = s.quantum_height + 1
    side = q.Sidecars(bytes([s.basis]), b"executed", b"calibration")
    inner = q.Chain(s.genesis, s.manifest, s.basis, h - 1, s.quantum_tip, s.used)
    if counts is None:
        counts = q.synthetic_counts(s.basis, state.identity[0] + h.to_bytes(8, "little"))
    rec = inner.build(counts, "synthetic", str(h), s.basis, side)
    b = c.forced_successor5(pulse, s.basis, h)
    rec = replace(rec, successor_basis=b, successor_state_root=q.state_root(s.genesis.region_id, b))
    return (
        c.RevealRec(s.chain_tip, h, s.sel(h), pulse, rec.to_bytes()).to_bytes(),
        side.logical,
        side.executed,
        side.calibration,
    )


def snapshot(state: r.RegisteredChain6) -> dict[str, Any]:
    s = state.chain
    return dict(
        height=s.quantum_height,
        basis=s.basis,
        registration_hash=state.identity[0].hex(),
        outer=s.chain_tip.hex(),
        inner=s.quantum_tip.hex(),
        used=sorted(s.used),
        verified_unverified_missing=state.denominator,
        history=s.history,
    )


def authority(desc: BeaconDescriptor, archive: dict[str, Any]) -> r.MemoryRegistry:
    with TemporaryDirectory() as tmp:
        path = Path(tmp) / "archive.json"
        path.write_text(json.dumps(archive))
        adapter = BeaconAdapter(path, desc, PIN, FIRST)
    return r.MemoryRegistry(desc.to_bytes(), adapter, retrospective=True)


def build() -> dict[str, Any]:
    data = json.loads((DIR / "nist_beacon_chain2_pulses_2066072_2066091.json").read_bytes())
    desc = BeaconDescriptor(
        2,
        data["not_before"],
        data["not_after"],
        bytes.fromhex(data["pulses"][0]["certificateId"]),
        int(data["modulus_hex"], 16),
    )
    archive = dict(
        version=1, beacon_id=desc.beacon_id().hex(), certificate_der=data["certificate_der_hex"], pulses=data["pulses"]
    )
    g, m = setup()
    p = r.ExperimentPolicy(b"N" * 32, 6)
    values = [bytes.fromhex(x["outputValue"]) for x in data["pulses"]]
    reg = r.Registration(p.experiment_id, desc.beacon_id(), g.hash(), FIRST, 1, 6, FIRST, values[0], p.digest())
    args = (reg.to_bytes(), g.to_bytes(), m.to_bytes(), desc.to_bytes(), p.to_bytes(), r.RETRO)
    state = authority(desc, archive).open(*args)
    states = [snapshot(state)]
    rows = []
    for h in range(1, 7):
        row = reveal(state, values[h])
        state = state.append(row[0], q.Sidecars(*row[1:]))
        states.append(snapshot(state))
        rows.append([x.hex() for x in row])
    names = ("registration", "genesis", "manifest", "descriptor", "policy", "evidence")
    return dict(
        status="retrospective synthetic histograms; pulses already public",
        archive=archive,
        wire={k: v.hex() for k, v in zip(names, args, strict=True)},
        states=states,
        records=rows,
        order=["outer", "logical", "executed", "calibration"],
        domains=[
            "st-qb-c6-reg",
            "st-qb-c6-beacon",
            "st-qb-c6-policy",
            c.P_START5.decode(),
            c.P_SELECT5.decode(),
            c.P_REVEAL5.decode(),
            c.P_FAIL5.decode(),
            q.P_GENESIS.decode(),
            q.P_BLOCK.decode(),
            q.P_MANIFEST.decode(),
        ],
    )


def replay(data: dict[str, Any]) -> r.RegisteredChain6:
    w = data["wire"]
    desc = BeaconDescriptor.from_bytes(bytes.fromhex(w["descriptor"]))
    args = tuple(
        bytes.fromhex(w[k]) for k in ("registration", "genesis", "manifest", "descriptor", "policy", "evidence")
    )
    rows = [tuple(bytes.fromhex(v) for v in row) for row in data["records"]]
    return r.replay_registered(
        authority(desc, data["archive"]), args[0], args[1], args[2], args[3], args[4], args[5], rows
    )


if __name__ == "__main__":
    path = Path(sys.argv[1]) if len(sys.argv) > 1 else DIR / "qblock_registered_nist6.json"
    path.write_text(json.dumps(build(), indent=2) + "\n")
    result = json.loads(path.read_bytes())
    assert json.loads(json.dumps(snapshot(replay(result)))) == result["states"][-1]
    print(result["status"])
    for item in result["states"]:
        print(item["height"], item["outer"], item["inner"])
