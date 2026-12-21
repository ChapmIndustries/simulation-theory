"""Grok mutation tests for fhp_excess_viscosity.py (brief CH, 2026-12-20).

Each named mutant is a source-level edit applied to a private copy of the
experiment file, loaded via importlib from that copy. A killer predicate
fails on the mutant and passes on an unchanged copy loaded the same way.
No mutant is a no-op and no test relies on uninitialised memory.
Delivered by Grok in chat; indentation restored and the unchanged-copy
control moved to the same private-copy loader by Claude.
"""
import importlib.util
import shutil
import sys
import tempfile
from pathlib import Path

import pytest

pytest.importorskip("numpy")

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "experiments" / "fhp_excess_viscosity.py"
EXP = ROOT / "experiments"


def _load(path: Path, name: str):
    for p in (EXP, ROOT / "src"):
        if str(p) not in sys.path:
            sys.path.insert(0, str(p))
    spec = importlib.util.spec_from_file_location(name, path)
    assert spec is not None and spec.loader is not None
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


def _copy(edit_from: str, edit_to: str, label: str):
    """Load a private copy of the source; edit_from == edit_to gives the control."""
    td = Path(tempfile.mkdtemp(prefix=f"grok_{label}_"))
    try:
        text = SRC.read_text()
        assert edit_from in text, f"target string not found for {label}"
        new = text.replace(edit_from, edit_to, 1)
        if edit_from != edit_to:
            assert new != text, f"mutant {label} is a no-op"
        path = td / f"{label}.py"
        path.write_text(new)
        return _load(path, f"grok_{label}")
    finally:
        shutil.rmtree(td, ignore_errors=True)


def _first_return(mod):
    return abs((mod.prediction()[3] - mod.boltzmann()[3]) - 0.000232004531426) < 1e-12


def _c1(mod):
    return abs(mod.prediction()[1] - 0.1708984375) < 1e-12


def _e64(mod):
    excess = (mod.prediction() - mod.boltzmann())[3:].sum()
    return abs(excess - 0.032737627517163) < 1e-12


def _nu64(mod):
    return abs(mod.prediction().sum() - 0.125 - 0.697861084292846) < 1e-12


MUTANTS = [
    ("zero_contact", "out[0, 0, I, J] = out[0, 0, J, I] = local[6:]",
     "out[0, 0, I, J] = out[0, 0, J, I] = 0", _first_return),
    ("drop_chi", "c.append(stress @ single / 3)", "c.append(stress @ single)", _c1),
    ("singles_only", "out = a @ pair @ a.T", "out = np.zeros_like(pair)", _e64),
    ("ignore_pairs", "local = v @ np.r_[single, pair[0, 0, I, J]]",
     "local = v @ np.r_[single, np.zeros(15)]", _e64),
    ("double_stress", "stress = np.prod(CVEC, axis=1)",
     "stress = 2 * np.prod(CVEC, axis=1)", _nu64),
]


@pytest.mark.parametrize("label,old,new,killer", MUTANTS, ids=[m[0] for m in MUTANTS])
def test_mutant_killed_and_control_passes(label, old, new, killer):
    assert not killer(_copy(old, new, label)), "mutant was not killed"
    assert killer(_copy(old, old, label + "_control")), "killer failed on unchanged copy"
