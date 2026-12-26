"""ZC-1. Compile each changed source and require a targeted pytest failure."""

from __future__ import annotations

import os
import shutil
import subprocess
import sys
from hashlib import sha256
from pathlib import Path
from tempfile import TemporaryDirectory
from xml.etree import ElementTree

ROOT = Path(__file__).resolve().parents[1]
CONE = "src/simtheory/coupled_cone.py"
AUDIT = "src/simtheory/coupled_audit.py"
PUB = "src/simtheory/coupled_publication.py"
TRIALS = "experiments/coupled_audit_trials.py"
S = "tests/test_reactive_stencil.py::test_"
A = "tests/test_coupled_audit.py::test_"
P = "tests/test_coupled_anchors.py::test_"
EDITS = (
    ("grant", CONE, ".neg[i ^ 2]", ".neg[i]", S+"second_ring_changes_grant[False]"),
    ("current", CONE, "fx -= jx", "fx += jx", S+"one_hop_phase_across_seam[negative]"),
    ("reverse", CONE, "-q * links[p][0]", "q * links[p][0]", S+"one_hop_phase_across_seam[positive]"),
    ("phase", CONE, "c.ax - ex // DEN", "c.ax", S+"one_hop_phase_across_seam[paired]"),
    ("sign", CONE, "(-1 if i else 1)", "1", S+"one_hop_phase_across_seam[paired]"),
    ("mix", CONE, "_scale(state.units, w.mixes)", "state.units", S+"nonzero_mix_checkpoint[False]"),
    ("curl", CONE, "bz[p] - bz[d] + fx", "bz[p] + fx", S+"combined_ampere_range[False]"),
    ("overread", CONE, "for p in plan[0]}", "for p in self._grid._grow(plan[0])}", A+"guarded_reads[charged-1]"),
    ("sector", CONE, "if any(v.em[0] % DEN", "if False and any(v.em[0] % DEN", A+"nonzero_checkpoint_and_sector_end"),
    ("start", CONE, " or chain[0].height != start", "", A+"nonzero_checkpoint_and_sector_end"),
    ("target", CONE, "if any(value != read_owner", "if False and any(value != read_owner",
     A+"bound_output_and_rehashed_mismatch"),
    ("origin", CONE, "and before.origin != after.origin", "and False", A+"shifted_origin_and_phase_charge"),
    ("work", AUDIT, "        _work(before, after)", "        pass", A+"global_checks[transfer]"),
    ("snapshot", AUDIT, "after = CL._checkpoint(states[i], chain[i])", "after = states[i]",
     A+"stale_snapshot_root_outside_sample"),
    ("amplitudes", AUDIT, "predicted[p] != read_owner(after, p)", "predicted[p].em != read_owner(after, p).em",
     A+"all_and_partial_coverage[minus]"),
    ("links", AUDIT, "predicted[p] != read_owner(after, p)", "predicted[p].coins != read_owner(after, p).coins",
     A+"all_and_partial_coverage[seam]"),
    ("beacon", AUDIT, "child.hash() + beacon", "child.hash()", A+"sampler_coverage_and_binding"),
    ("bias", AUDIT, "if value < limit:", "if True:", A+"rejection_sampling"),
    ("tip", PUB, " or bound[-1].hash() != tip_hash", "", P+"binding_and_detachment"),
    ("parent", PUB, " or h.parent_hash != p.hash()", "", P+"rehashed_bad_pair[edit0]"),
    ("tails", TRIALS, "* 2600 >= total", "* 26 >= total", A+"exact_tail_gate[1-2]"),
)


def stage(root: Path) -> None:
    shutil.copytree(ROOT/"src/simtheory", root/"src/simtheory", ignore=shutil.ignore_patterns("__pycache__", "*.pyc"))
    data = "runs/2026-12-26_coupled_ledger"
    shutil.copytree(ROOT/data, root/data)
    for file in ("pyproject.toml", TRIALS, "experiments/coupled_cone2_bench.py",
                 "runs/2026-12-26_coupled_local_replay_REGISTRATION.md",
                 *(p.split("::")[0] for p in (A, S, P))):
        (root/file).parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(ROOT/file, root/file)


def check(root: Path, cases: list[str], *, mutant: bool) -> None:
    env = dict(os.environ, PYTHONPATH=str(root/"src"), PYTEST_DISABLE_PLUGIN_AUTOLOAD="1",
               PYTEST_ADDOPTS="", PYTHONOPTIMIZE="", PYTHONHASHSEED="0")
    cmd = [sys.executable, "-B", "-m", "pytest", "-q", "--junitxml=result.xml", *cases]
    report = root/"result.xml"
    report.unlink(missing_ok=True)
    proc = subprocess.run(cmd, cwd=root, env=env, capture_output=True, text=True, timeout=60)
    tree = ElementTree.parse(report)
    nodes = tree.findall(".//testcase")
    failures = tree.findall(".//failure")
    if (proc.returncode != int(mutant) or len(nodes) != len(cases) or len(failures) != int(mutant)
            or tree.findall(".//error") or tree.findall(".//skipped")
            or (mutant and nodes[0].get("name") != cases[0].split("::")[-1])):
        raise RuntimeError(f"unexpected outcome {cases}\n{proc.stdout}\n{proc.stderr}")


def main() -> None:
    cases = sorted({row[-1] for row in EDITS})
    with TemporaryDirectory() as d:
        stage(Path(d))
        check(Path(d), cases, mutant=False)
    print(f"baseline {len(cases)} passed")
    for name, file, old, new, case in EDITS:
        with TemporaryDirectory() as d:
            root = Path(d)
            stage(root)
            path = root/file
            source = path.read_text(encoding="utf-8")
            if source.count(old) != 1 or old == new:
                raise RuntimeError("non-unique edit " + name)
            changed = source.replace(old, new)
            compile(changed, file, "exec")
            path.write_bytes(changed.encode())
            check(root, [case], mutant=True)
            print(f"KILL {name} {sha256(path.read_bytes()).hexdigest()} {case}")
    print(f"PASS {len(EDITS)} single edits killed")


if __name__ == "__main__":
    main()
