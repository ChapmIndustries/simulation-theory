"""Killers for two record_engine mutants that the characterization rows miss.

Found by Grok in its audit of the shared verdict engine (brief FB, 2026-12-21);
reworked by Claude to the harness of test_record_mutations.py: each edit is
applied to a private copy of the engine, and an unchanged copy loaded the same
way must give the opposite answer.
"""

import importlib.util
import sys
from dataclasses import fields
from pathlib import Path

import pytest

from simtheory.quantum import record as W
from simtheory.quantum import record_engine

CIRCUIT = {
    "physical_qubits": [0, 1, 2],
    "logical_qasm3": "x", "logical_qasm3_blake2b": W.blake(b"x"),
    "transpiled_qasm3": "y", "transpiled_qasm3_blake2b": W.blake(b"y"),
}
BACKEND = {"kind": "fake", "calibration_blake2b": W.blake(b"cal")}


def _errors(copy, ticks, readout):
    """Build a chain with the given engine copy and return verify()'s errors."""
    config = {f.name: getattr(W._ENGINE, f.name) for f in fields(W._ENGINE)}
    prereg = dict(W.PREREG, ticks=list(ticks), shots=512, min_others=0)
    with pytest.MonkeyPatch.context() as patch:
        patch.setattr(W, "E", copy)
        patch.setattr(W, "_ENGINE", copy.Engine(**config))
        patch.setattr(W, "PREREG", prereg)
        records, parent = [], None
        for t in ticks:
            r = W.build(t, {"000": 512}, BACKEND, CIRCUIT, readout, parent, prereg, {})
            records.append(r)
            parent = r["record_hash"]
        return W.verify(records)


def _copy(tmp_path, name, source):
    path = tmp_path / (name + ".py")
    path.write_text(source, encoding="utf-8")
    spec = importlib.util.spec_from_file_location(name, path)
    assert spec and spec.loader
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    try:
        spec.loader.exec_module(module)
    finally:
        del sys.modules[name]
    return module


KILLERS = [
    # Readout totals that agree with each other but not with the shot count.
    ("readout_shots_ignore",
     'sum(ro["all0"].values()) == sum(ro["all1"].values()) == r.get("shots")',
     'sum(ro["all0"].values()) == sum(ro["all1"].values())',
     (3,), {"all0": {"000": 500}, "all1": {"111": 500}}, "readout"),
    # A correct two-record chain: the mutant forgets the parent and flags record 2.
    ("parent_reset", 'parent = r.get("record_hash")', "parent = None",
     (3, 4), {"all0": {"000": 512}, "all1": {"111": 512}}, "parent link broken"),
]


@pytest.mark.parametrize("label,old,new,ticks,readout,needle", KILLERS, ids=[k[0] for k in KILLERS])
def test_killer(label, old, new, ticks, readout, needle, tmp_path):
    source = Path(record_engine.__file__).read_text(encoding="utf-8")
    assert source.count(old) == 1 and old != new
    readout = dict(readout, physical_qubits=[0, 1, 2])
    control = _copy(tmp_path, label + "_control", source)
    mutant = _copy(tmp_path, label + "_mutant", source.replace(old, new, 1))
    hit = [any(needle in e for e in _errors(m, ticks, readout)) for m in (control, mutant)]
    # The readout check should fire on the original and not on the mutant;
    # the parent check should stay quiet on the original and fire on the mutant.
    assert hit == ([True, False] if label == "readout_shots_ignore" else [False, True])
