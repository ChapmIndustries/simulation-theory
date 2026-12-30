"""Every experiment script still imports against the current package.

Experiments are not run in CI (most take minutes to hours), so a change to the package or to a shared helper
could break one silently. Importing each script catches renamed or removed names at once. A script may skip
only because an optional dependency outside the CI set is missing (the IBM runtime, Aer, matplotlib).
"""

import ast
import json
import os
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OPTIONAL = {"qiskit_aer", "qiskit_ibm_runtime", "matplotlib", "requests", "scipy"}

PROBE = r"""
import importlib.util, json, sys, pathlib
out = {}
for path in sorted(pathlib.Path("experiments").glob("*.py")):
    spec = importlib.util.spec_from_file_location("exp_" + path.stem, path)
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module  # as when run as a script: dataclasses look their module up here
    try:
        spec.loader.exec_module(module)
        out[path.name] = "ok"
    except ModuleNotFoundError as e:
        out[path.name] = "missing:" + str(e.name).split(".")[0]
    except BaseException as e:  # report, do not stop at the first broken script
        out[path.name] = "error:" + type(e).__name__ + ": " + str(e)[:200]
print(json.dumps(out))
"""


def test_every_experiment_script_imports():
    env = dict(os.environ, PYTHONPATH=os.pathsep.join([str(ROOT / "src"), str(ROOT / "experiments")]),
               MPLBACKEND="Agg")
    r = subprocess.run([sys.executable, "-c", PROBE], cwd=ROOT, env=env, capture_output=True, text=True,
                       timeout=600)
    assert r.returncode == 0, r.stderr[-2000:]
    results = json.loads(r.stdout.strip().splitlines()[-1])
    assert len(results) == len(list((ROOT / "experiments").glob("*.py")))
    broken = {name: status for name, status in results.items()
              if status != "ok" and not (status.startswith("missing:") and status[8:] in OPTIONAL)}
    assert not broken, json.dumps(broken, indent=1)


def test_experiment_helpers_live_in_the_package() -> None:
    """Check nested imports too, including script-mode fallbacks and literal dynamic imports."""
    folder = ROOT / "experiments"
    scripts = sorted(folder.rglob("*.py"))
    siblings = {p.stem for p in scripts}
    violations: list[str] = []
    for path in scripts:
        for node in ast.walk(ast.parse(path.read_bytes(), filename=str(path))):
            names: list[str] = []
            if isinstance(node, ast.Import):
                names = [item.name for item in node.names]
            elif isinstance(node, ast.ImportFrom):
                names = [node.module or "experiments"]
            elif isinstance(node, ast.Call) and node.args:
                call = node.func
                target = call.attr if isinstance(call, ast.Attribute) else getattr(call, "id", "")
                arg = node.args[0]
                if target in {"import_module", "__import__"} and isinstance(arg, ast.Constant):
                    if isinstance(arg.value, str):
                        names = [arg.value]
                elif target in {"spec_from_file_location", "run_path"}:
                    # Include paths assembled with pathlib's division operator.
                    for part in ast.walk(node.args[-1]):
                        if isinstance(part, ast.Constant) and isinstance(part.value, str):
                            if part.value.endswith(".py") and Path(part.value).stem in siblings:
                                names.append(Path(part.value).stem)
            for name in names:
                top = name.lstrip(".").partition(".")[0]
                rest = name.lstrip(".").partition(".")[2]
                if top == "experiments" and rest.startswith("_"):
                    continue  # compiled native extensions (_qct, _rm18, ...) are built in experiments/
                if top == "experiments" or top in siblings:
                    violations.append(f"{path.name}:{node.lineno} imports {name}")
    assert not violations, "\n".join(violations)
