"""Each private engine must pass its characterization row before the edit kills it."""

import importlib.util
import sys
from dataclasses import fields
from pathlib import Path

import pytest
import test_record_characterization as cases

from simtheory.quantum import record_engine

MUTANTS = [
    ("accept_zero", "v > 0", "v >= 0", cases.W, "zero"),
    ("skip_parent", 'r.get("parent") != parent', "False", cases.M, "header"),
    ("strict_quorum", ">= need", "> need", cases.W, "valid"),
    ("trust_result", "if recompute and not errors", "if False and not errors", cases.M, "result"),
    ("shift_stream", "seed, base + k", "seed, base + k + 1", cases.M, "valid"),
]


@pytest.mark.parametrize("label,old,new,mod,case", MUTANTS, ids=[m[0] for m in MUTANTS])
def test_mutation(label, old, new, mod, case, tmp_path):
    source = Path(record_engine.__file__).read_text(encoding="utf-8")
    assert source.count(old) == 1 and old != new
    row = next(r for r in cases.ROWS if r[:2] == (mod, case))
    for control in (True, False):
        name = label + ("_control" if control else "_mutant")
        path = tmp_path / (name + ".py")
        path.write_text(source if control else source.replace(old, new, 1), encoding="utf-8")
        spec = importlib.util.spec_from_file_location(name, path)
        assert spec and spec.loader
        copy = importlib.util.module_from_spec(spec)
        with pytest.MonkeyPatch.context() as patch:
            patch.setitem(sys.modules, name, copy)
            spec.loader.exec_module(copy)
            config = {f.name: getattr(mod._ENGINE, f.name) for f in fields(mod._ENGINE)}
            patch.setattr(mod, "E", copy)
            patch.setattr(mod, "_ENGINE", copy.Engine(**config))
            if control:
                cases.test_record(*row, patch)
            else:
                with pytest.raises(AssertionError):
                    cases.test_record(*row, patch)
