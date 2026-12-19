"""Codex P2 on PR 82: a provider job that ends ERROR or CANCELLED must be recorded, not dropped.

fetch() used to fold a terminal failure into Reject(PROVIDER), which _submit_one re-raises before
writing RESULT and result.json, so --resume then refused the run. Now fetch raises ProviderTerminal
(not a Reject), _submit_one records RESULT outcome ERROR, and the admission rule accepts that
journal as a FAIL close with every job exposed.
"""
from __future__ import annotations

import copy
import enum
from pathlib import Path
from types import SimpleNamespace
from typing import Any

import pytest

from experiments import qblock_hardware_run as run
from simtheory.quantum import qblock_chain5 as c
from simtheory.quantum import qblock_registration6_hw as hw
from tests.test_qrg6_hw_provenance import specimen


class _Status(enum.Enum):
    DONE = "DONE"
    ERROR = "ERROR"
    CANCELLED = "CANCELLED"


class _Job:
    def __init__(self, status: Any, backend: str) -> None:
        self._status, self._backend, self.private = status, backend, False

    def wait_for_final_state(self, timeout: float) -> None:
        return None

    def status(self) -> Any:
        return self._status

    def job_id(self) -> str:
        return "FAKEFEZ0000000001"

    def backend(self) -> Any:
        return SimpleNamespace(name=self._backend)


def _service(status: Any, backend: str) -> Any:
    return SimpleNamespace(job=lambda job_id: _Job(status, backend))


@pytest.mark.parametrize("status", ["ERROR", "CANCELLED", _Status.ERROR, _Status.CANCELLED, "error"])
def test_terminal_failure_is_not_a_reject(tmp_path: Path, status: Any) -> None:
    p = specimen()["policy"]
    with pytest.raises(run.ProviderTerminal) as err:
        run.fetch(_service(status, p.backend_name), "FAKEFEZ0000000001", p, tmp_path, start=0)
    assert not isinstance(err.value, hw.Reject)


def test_control_wrong_backend_on_done_job_is_still_a_reject(tmp_path: Path) -> None:
    p = specimen()["policy"]
    with pytest.raises(hw.Reject) as err:
        run.fetch(_service(_Status.DONE, "other_backend"), "FAKEFEZ0000000001", p, tmp_path, start=0)
    assert err.value.code == hw.PROVIDER


def test_reject_is_reraised_but_provider_terminal_is_caught_by_runner() -> None:
    """The runner's handler order: `except hw.Reject: raise` then `except Exception` (records ERROR)."""
    assert not issubclass(run.ProviderTerminal, hw.Reject)
    assert issubclass(run.ProviderTerminal, Exception)


def _error_journal_case() -> dict[str, Any]:
    case = copy.deepcopy(specimen())
    ev = case["events"]
    # INTENT, SUBMITTED, (no PROVIDER), RESULT ERROR, CLOSE FAIL exposing the job
    error_result = dict(kind="RESULT", height=1, attempt=1, at=ev[1]["at"] + 3, outcome="ERROR")
    close = hw.close_event(1, "FAIL", b"", [ev[2]["job_id"]])
    case["events"] = [ev[0], ev[1], ev[2], error_result, close]
    return case


def test_error_outcome_journal_shape_passes_attempt_rules() -> None:
    """check_attempts accepts an ERROR result without provider evidence (rec None = FAIL close)."""
    case = _error_journal_case()
    p = case["policy"]
    basis = case["events"][1]["basis"]
    end = hw.check_attempts(case["events"], 1, p, b"", None, basis, case["events"][1]["at"])
    assert end == len(case["events"])


def test_error_outcome_cannot_hide_a_pass() -> None:
    case = _error_journal_case()
    case["events"][3]["outcome"] = "PASS"          # PASS needs PROVIDER evidence in version 2
    p = case["policy"]
    basis = case["events"][1]["basis"]
    with pytest.raises(c.Reject):
        hw.check_attempts(case["events"], 1, p, b"", None, basis, case["events"][1]["at"])
