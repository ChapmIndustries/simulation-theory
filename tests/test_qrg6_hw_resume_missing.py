"""Resume when a saved evidence file is missing (crash window between the journal
and the fsynced file). Grok PR 80 review, finding N8: this raised a raw
FileNotFoundError; it must be a controlled Reject. Control: nothing deleted admits."""
from __future__ import annotations

from pathlib import Path

import pytest

from experiments import qblock_hardware_run as run
from simtheory.quantum import qblock as q
from simtheory.quantum import qblock_chain5 as c
from simtheory.quantum import qblock_registration6_hw as hw
from tests import test_qblock_registration6_hw as old
from tests.test_qrg6_hw_provenance import specimen


def _replay(out: Path, missing: str | None) -> hw.HardwareChain:
    x = specimen()
    journal = hw.JournalFile(out / "attempts.jsonl", x["reg"].hash())
    for e in x["events"][1:-1]:
        journal.append(e)
    ev = x["events"][3]
    run.save(out / "provider.json", hw.encode(ev["record"]))
    run.save(out / "results.raw.json", bytes.fromhex(ev["raw_hex"]))
    bins = list(hw.derive_counts(bytes.fromhex(ev["raw_hex"])))
    run._save_result(out, dict(height=1, basis=q.VACUUM, job_id=old.JOB_ID,
                               outcome="PASS", hardware=False, counts=bins))
    if missing is not None:
        (out / missing).unlink()
    bundle = dict(logical_qpy={str(b): bytes([b]).hex() for b in q.NEUTRAL},
                  transpiled_qpy={str(b): (b"executed-" + bytes([b])).hex() for b in q.NEUTRAL})
    return run._resume(old._runner_state(x, False), bundle, out, hardware=False)


def test_control_nothing_missing_admits(tmp_path: Path) -> None:
    assert _replay(tmp_path, None).denominator == (1, 0, 1)


@pytest.mark.parametrize(("missing", "code"), [
    (run.RESULT_FILE, hw.JOURNAL),
    ("provider.json", hw.PROVIDER),
    ("results.raw.json", hw.PROVIDER),
])
def test_missing_evidence_is_a_reject(tmp_path: Path, missing: str, code: str) -> None:
    with pytest.raises(c.Reject) as err:
        _replay(tmp_path, missing)
    assert err.value.code == code
    assert b'"kind":"CLOSE"' not in (tmp_path / "attempts.jsonl").read_bytes()
