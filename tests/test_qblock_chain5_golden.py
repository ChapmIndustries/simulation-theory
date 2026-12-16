"""The chain 5 golden file replays from its own contents: pulses and sidecars come from the JSON, not from helpers."""

from __future__ import annotations

import importlib.util
import json
import sys
from pathlib import Path
from typing import Any

import pytest

from simtheory.quantum import qblock as qb
from simtheory.quantum import qblock_chain5 as c5

ROOT = Path(__file__).resolve().parents[1]
GOLDEN = ROOT / "experiments" / "golden" / "qblock_chain5_golden.json"
DATA: dict[str, Any] = json.loads(GOLDEN.read_text())


def _module(name: str) -> Any:
    spec = importlib.util.spec_from_file_location(name, ROOT / "experiments" / f"{name}.py")
    assert spec and spec.loader
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


demo = _module("quantum_block_demo")


def table(index: int) -> bytes:
    """The beacon of the golden file: its own table, and nothing from index 5000 on."""
    if index >= DATA["pulses_missing_from"]:
        raise c5.PulseMissing(str(index))
    return bytes.fromhex(DATA["pulses"][str(index)])


def sidecars(entry: dict[str, str] | None) -> qb.Sidecars | None:
    if entry is None:
        return None
    return qb.Sidecars(*(bytes.fromhex(entry[k]) for k in ("logical", "executed", "calibration")))


def fresh() -> c5.Chain5:
    g, m = demo.setup()
    assert g.to_bytes().hex() == DATA["genesis"] and m.to_bytes().hex() == DATA["manifest"]
    return c5.Chain5.start(g, m, table, DATA["start_pulse"], DATA["stride"])


def test_generator_reproduces_the_committed_file() -> None:
    built = _module("qblock_chain5_golden").build()
    assert json.dumps(built, indent=2, sort_keys=True) + "\n" == GOLDEN.read_text()


def test_blocks_replay_from_the_file_alone() -> None:
    chain = fresh()
    assert chain.chain_tip.hex() == DATA["start_chain_tip"]
    for block in DATA["blocks"]:
        chain = chain.append(bytes.fromhex(block["record"]), sidecars(block["sidecars"]))
        assert chain.basis == block["basis_after"]
        assert chain.chain_tip.hex() == block["chain_tip_after"]
        assert chain.quantum_tip.hex() == block["quantum_tip_after"]
    assert chain.basis == DATA["final_basis"] and chain.quantum_height == DATA["final_quantum_height"]
    assert (chain.verified_blocks, chain.unverified_blocks) == (DATA["verified_blocks"], DATA["unverified_blocks"])
    assert [list(t) for t in chain.trajectory()] == DATA["trajectory"]


def after_block_1() -> c5.Chain5:
    block = DATA["blocks"][0]
    assert DATA["rejects_apply_after_block"] == 1
    return fresh().append(bytes.fromhex(block["record"]), sidecars(block["sidecars"]))


@pytest.mark.parametrize("case", DATA["rejected"], ids=[c["name"] for c in DATA["rejected"]])
def test_each_reject_gives_its_recorded_identifier(case: dict[str, Any]) -> None:
    base = after_block_1()
    with pytest.raises(c5.Reject) as ei:
        base.append(bytes.fromhex(case["record"]), sidecars(case["sidecars"]))
    assert ei.value.code == case["rule"]


def test_the_good_records_the_rejects_were_cut_from_are_accepted() -> None:
    base = after_block_1()
    alt = DATA["accepted_alternatives_after_block_1"]
    a = base.append(bytes.fromhex(alt["fail"]))
    b = base.append(bytes.fromhex(alt["reveal"]), sidecars(alt["sidecars"]))
    assert a.basis == b.basis and (a.verified_blocks, b.verified_blocks) == (1, 2)


def test_every_core_byte_identifier_has_a_reject() -> None:
    covered = {c["rule"] for c in DATA["rejected"]}
    # Not reachable from a byte record against this table: schedule and genesis (set at start), overflow
    # (needs a schedule near 2**64), the beacon outcomes (need another adapter), reason (typed builder only).
    assert covered == {
        c5.R_FORMAT, c5.R_KIND, c5.R_HEIGHT, c5.R_PARENT, c5.R_SELECT, c5.R_BEACON_MISMATCH, c5.R_SIDECAR,
        c5.R_RECORD, c5.R_JOB_REUSED, c5.R_ACCEPTANCE, c5.R_VERDICT, c5.R_SUCCESSOR, c5.R_SUCCESSOR_ROOT,
        c5.R_QUANTUM,
    }  # fmt: skip


def test_successor_vectors() -> None:
    assert len(DATA["successor_vectors"]) == 4 * len(qb.NEUTRAL) * 3
    for v in DATA["successor_vectors"]:
        assert c5.forced_successor5(table(v["pulse_index"]), v["basis"], v["height"]) == v["successor"]
