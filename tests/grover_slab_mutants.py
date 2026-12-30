"""Execute isolated single faults. Run python tests/grover_slab_mutants.py."""
import difflib
import hashlib
import os
import shutil
import subprocess
import sys
from pathlib import Path
from tempfile import TemporaryDirectory

ROOT = Path(__file__).resolve().parents[1]
LAW = "src/simtheory/contracts/grover_slab.py"
OBS = "src/simtheory/grover_slab.py"
TEST = "tests/test_grover_slab.py"
NORTH = "north_and_first_heat"
MATCH = "scattering_by_linear_system"

FAULTS = (
    ("crossing", LAW, "j = xb.arrived(w)", "j = -xb.arrived(w)", "east_plasma_boundary"),
    ("Faraday", LAW, "s.b - (f // 4)", "s.b + (f // 4)", NORTH),
    ("dual", LAW, "s.e + xb.dual(b)", "s.e - xb.dual(b)", NORTH),
    ("cold", LAW, "4 * (old - e)", "4 * (old + e)", "east_plasma_boundary"),
    ("plasma", LAW, "flux = p // 4", "flux = p // 2", NORTH),
    ("surface", LAW, "charge + xb.div(flux)", "charge - xb.div(flux)", "east_plasma_boundary"),
    ("power", LAW, "s.support + work", "s.support - work", NORTH),
    ("stagger", LAW, "-g.n * xb.dot(p,", "g.n * xb.dot(p,", NORTH),
    ("thermal", LAW, "16 * (2 * m - 1)", "16 * (2 * m + 1)", NORTH),
    ("relax", LAW, "(m - 1) * centered", "m * centered", NORTH),
    ("switch", LAW, "g.n * xb.switching", "0 * xb.switching", "unreduced_frozen_vacuum"),
    ("sign", OBS, "a[i] * a[i + 2]", "-a[i] * a[i + 2]", "lock_and_flux"),
    ("taper", OBS, "weight /= weight.sum()", "weight[:] = 1 / len(weight)", "lock_and_flux"),
    ("interface", OBS, "range(length):", "range(length - 1):", MATCH),
    ("slope", OBS, "2 * math.tan(w / 2)", "4 * math.tan(w / 2)", MATCH),
)


def stream(label, raw):
    print(label, len(raw), "SHA-256", hashlib.sha256(raw).hexdigest())
    sys.stdout.flush()
    sys.stdout.buffer.write(raw)
    sys.stdout.flush()


def run(folder, name=""):
    target = TEST + ("::test_" + name if name else "")
    cmd = [sys.executable, "-m", "pytest", "-q", "--tb=short", "-x", target]
    env = dict(os.environ, PYTHONPATH="src:.", OPENBLAS_NUM_THREADS="1",
               PYTHONDONTWRITEBYTECODE="1", PYTEST_DISABLE_PLUGIN_AUTOLOAD="1")
    p = subprocess.run(cmd, cwd=folder, capture_output=True, env=env, check=False)
    print("command", *cmd, "exit", p.returncode)
    stream("stdout", p.stdout)
    stream("stderr", p.stderr)
    return p


def main():
    with TemporaryDirectory() as tmp:
        root = Path(tmp)
        for path in ("pyproject.toml", TEST, "experiments/grover_slab.py", "runs/2026-12-28_grover_slab_REGISTRATION.md"):
            (root / path).parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(ROOT / path, root / path)
        # Only the relevant frozen dependencies, no quantum or hardware code.
        package = Path("src/simtheory")
        (root / package).mkdir(parents=True)
        shutil.copyfile(ROOT / package / "__init__.py", root / package / "__init__.py")
        shutil.copytree(ROOT / package / "contracts", root / package / "contracts",
                        ignore=shutil.ignore_patterns("__pycache__"))
        for path in (ROOT / package).glob("*.py"):
            shutil.copyfile(path, root / package / path.name)
        print("unmodified control")
        if run(root).returncode:
            raise RuntimeError("control failed")
        rejected = 0
        for index, (fault, path, before, after, target) in enumerate(FAULTS, 1):
            src = (ROOT / path).read_text()
            if src.count(before) != 1:
                raise RuntimeError(f"ambiguous mutation {fault}")
            mutant = src.replace(before, after)
            print(f"M{index:02d}", fault)
            print("".join(difflib.unified_diff(src.splitlines(True), mutant.splitlines(True),
                                               "a/" + path, "b/" + path, n=2)), end="")
            (root / path).write_text(mutant)
            trial = run(root, target)
            (root / path).write_text(src)
            if (trial.returncode == 1 and b"FAILED " in trial.stdout and
                    (b"AssertionError" in trial.stdout or b"ValueError" in trial.stdout or
                     b"assert " in trial.stdout) and b"ERROR collecting" not in trial.stdout):
                rejected += 1
            else:
                print("SURVIVED OR INVALID", fault)
        print("rejected", rejected, "of", len(FAULTS))
        return int(rejected != len(FAULTS))


if __name__ == "__main__":
    raise SystemExit(main())
