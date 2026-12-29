"""Single-edit, fresh-interpreter XB-15 behavioural mutation checks."""

import hashlib
import importlib.util
import linecache
import os
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "src/simtheory/contracts/free_recoil.py"
TEST = "tests/test_free_recoil.py"
CASES = {
    "coarse": ("BINS = 4096", "BINS = 256"),
    "truncate": (" + Q*Q*k.denominator)", ")"),
    "fixed-angle": ("bin_index(s.register, s.Q)", "BINS"),
    "register-leak": ('self.mode == "frozen"', 'self.mode == "neutral"'),
    "reverse-turn": ("u*a-v*b, v*a+u*b, u*c-v*d, v*c+u*d", "u*a+v*b, -v*a+u*b, u*c+v*d, -v*c+u*d"),
    "late-release": ('"pulse": 3,', '"pulse": 4,'),
    "neutral-radiates": ('if s.mode == "neutral":', 'if s.mode == "never":'),
    "fixed-centre": ("s.X[0]+s.P[0]/s.M, s.X[1]+s.P[1]/s.M", "s.X[0], s.X[1]"),
    "stationary-source": ("_weights, snapshot(X)", "_weights, snapshot(s.X)"),
    "sample-floor": ("2*S*x.numerator + x.denominator", "2*S*x.numerator"),
    "wrong-leg": ("w*(ay[0]-by[0])*bx[i]", "w*(ay[0]-by[0])*ax[i]"),
    "reverse-faraday": ("4*b0-_curl(e0)", "4*b0+_curl(e0)"),
    "reverse-ampere": ("m*e0+_dual(b)", "m*e0-_dual(b)"),
    "no-electric": ("[charge*m*ex, charge*m*ey, 0]", "[0, 0, 0]"),
    "reverse-magnetic": ("(8*k-4)*val*pair", "(4-8*k)*val*pair"),
    "old-work": ("m*e0[k, i+y, i+x]+e[k, i+y, i+x]", "2*m*e0[k, i+y, i+x]"),
    "half-kick": ("z = 2*F*F", "z = 4*F*F"),
    "wrong-mass": ("return 16*self.Q**2", "return 8*self.Q**2"),
    "free-kinetic": ("s.k+work-(T-s.T)", "s.k+work"),
    "no-refunds": ("s.k+work-(T-s.T)", "s.k+min(work, R(0))-(T-s.T)"),
}


class Calls:
    def __init__(self) -> None:
        self.kills: list[str] = []
        self.invalid = False

    def pytest_runtest_makereport(self, item, call) -> None:
        if call.excinfo is None:
            return
        if call.when == "call" and isinstance(call.excinfo.value, (AssertionError, ValueError, ArithmeticError)):
            self.kills.append(item.name)
        else:
            self.invalid = True


def changed(name: str) -> str:
    a, b = CASES[name]
    src = SRC.read_text(encoding="utf8")
    if src.count(a) != 1 or a == b:
        raise ValueError(name)
    return src.replace(a, b)


def child(name: str) -> int:
    import simtheory.contracts as package

    body = changed(name)
    key = "simtheory.contracts.free_recoil"
    spec = importlib.util.spec_from_file_location(key, SRC)
    assert spec is not None
    mod = importlib.util.module_from_spec(spec)
    sys.modules[key] = mod
    vars(package)["free_recoil"] = mod
    linecache.cache[str(SRC)] = (len(body), None, body.splitlines(True), str(SRC))
    exec(compile(body, str(SRC), "exec"), mod.__dict__)
    calls = Calls()
    code = pytest.main(["-p", "no:cacheprovider", "-q", "--tb=no", "--no-summary", TEST], plugins=[calls])
    if code == 1 and calls.kills and not calls.invalid:
        print("CALL-FAIL", *calls.kills)
        return 1
    return 0 if code == 0 else 2


def main() -> None:
    count = 0
    for name in CASES:
        cmd = [sys.executable, "tests/free_recoil_mutants.py", name]
        print(name, hashlib.sha256(changed(name).encode()).hexdigest(), cmd)
        p = subprocess.run(cmd, cwd=ROOT, capture_output=True,
                           env=dict(os.environ, PYTEST_DISABLE_PLUGIN_AUTOLOAD="1"))
        for label, blob in (("stdout", p.stdout), ("stderr", p.stderr)):
            print(label, len(blob), "SHA-256", hashlib.sha256(blob).hexdigest(), flush=True)
            sys.stdout.buffer.write(blob)
            sys.stdout.buffer.flush()
        killed = p.returncode == 1 and b"CALL-FAIL " in p.stdout and not p.stderr and b"ERROR" not in p.stdout
        print("exit", p.returncode, name, "KILL" if killed else "REVIEW", flush=True)
        count += int(killed)
    print(f"KILLED {count}/{len(CASES)}")
    if count != len(CASES):
        raise SystemExit(1)


if __name__ == "__main__":
    if len(sys.argv) == 2:
        raise SystemExit(child(sys.argv[1]))
    main()
