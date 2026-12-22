"""Grok CC mutants (CH). Mutate private copies of the shared pair recursion."""
import importlib.util
from pathlib import Path

import pytest

pytest.importorskip("numpy")
from simtheory import fhp_closure as fc


def _copy(tmp_path, old, new, label):
    source = Path(fc.__file__).read_text(encoding="utf-8")
    assert old in source
    edited = source.replace(old, new, 1)
    assert (edited == source) == (old == new)
    path = tmp_path / f"{label}.py"
    path.write_text(edited, encoding="utf-8")
    spec = importlib.util.spec_from_file_location(label, path)
    assert spec and spec.loader
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod.pair_prediction(128, 64, 0.25), mod.boltzmann(0.25, 64)


def _first_return(c, b):
    return abs(c[3] - b[3] - 0.000232004531426) < 1e-12


def _c1(c, b):
    return abs(c[1] - 0.1708984375) < 1e-12


def _e64(c, b):
    return abs((c - b)[3:].sum() - 0.032737627517163) < 1e-12


def _nu64(c, b):
    return abs(c.sum() - 0.125 - 0.697861084292846) < 1e-12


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
def test_mutant_killed_and_control_passes(tmp_path, label, old, new, killer):
    assert old != new
    assert not killer(*_copy(tmp_path, old, new, label)), "mutant was not killed"
    assert killer(*_copy(tmp_path, old, old, label + "_control")), "killer failed on unchanged copy"
