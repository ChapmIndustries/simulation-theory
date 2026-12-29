"""Single-edit mutants. Run at repository root with PYTHONPATH=src:."""
import importlib.util
import linecache
import os
import re
import subprocess
import sys
from hashlib import sha256
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
LAW = "simtheory.contracts.near_far"
OBS = "simtheory.near_far"
EDITS = [
    (LAW, "no feedback", "s.n, coin(s)", "s.n, 256"),
    (LAW, "truncate bin", "256*s.k+2*s.D**2*s.Q**2", "256*s.k"),
    (LAW, "double charge", '"live8": (8,', '"live8": (4,'),
    (LAW, "packet units", "2*D*s.Q**2*x", "2*D*x"),
    (LAW, "powered leak", "0 if powered else work", "work"),
    (LAW, "neutral leak", 'if s.mode == "neutral" else dp', "if False else dp"),
    (LAW, "time centering", "m*s.e[k, i, i]+e[k, i, i]", "2*m*s.e[k, i, i]"),
    (LAW, "wall transparent", "-m*s.b[wall]-b[wall]", "0*b[wall]"),
    (LAW, "omit heat", "heat = 8*", "heat = 0*"),
    (LAW, "wrong taper", "(d[layer]-15)**2", "(d[layer]-16)**2"),
    (LAW, "wrong layer kick", "px += 4*m*", "px -= 4*m*"),
    (LAW, "reverse flux", "m2*v + mw.boundary", "m2*v - mw.boundary"),
    (OBS, "one component", "2*amp**2*elliptic(w)", "amp**2*elliptic(w)"),
    (OBS, "wrong delay", "7+3*r:144+3*r", "7+2*r:144+2*r"),
    (OBS, "DC orientation", "dc[1]-dc[0], dc[2]-dc[1]", "dc[0]-dc[1], dc[1]-dc[2]"),
    (OBS, "loose radius", "max(f) <= 1.03*", "max(f) <= 1.05*"),
    (OBS, "ignore bin", 'feedback = row["first_loaded"] is not None', "feedback = True"),
    (OBS, "loose return", "rms[1] < .5*rms[0]", "rms[1] <= .5*rms[0]"),
]


def exercise(i):
    import pytest

    key, label, old, new = EDITS[i]
    original = ROOT/"src"/(key.replace(".", "/")+".py")
    code = original.read_text()
    assert code.count(old) == 1 and old != new
    body = code.replace(old, new)
    print(label, old, "->", new, "mutant SHA-256", sha256(body.encode()).hexdigest(), flush=True)
    # Preserve __file__ for the frozen registration lookup. Disk bytes are unchanged.
    pkg = __import__(key.rsplit(".", 1)[0], fromlist=["__name__"])
    spec = importlib.util.spec_from_file_location(key, original)
    module = importlib.util.module_from_spec(spec)
    sys.modules[key] = pkg.near_far = module
    linecache.cache[str(original)] = (len(body), None, body.splitlines(True), str(original))
    exec(compile(body, str(original), "exec"), module.__dict__)
    return pytest.main(["-q", "--tb=line", "-p", "no:cacheprovider", "tests/test_near_far.py"])


def run():
    count = 0
    for i, (_, label, _, _) in enumerate(EDITS):
        cmd = [sys.executable, "tests/near_far_mutants.py", str(i)]
        print("command", cmd, flush=True)
        p = subprocess.run(cmd, cwd=ROOT, capture_output=True,
                           env=dict(os.environ, PYTEST_DISABLE_PLUGIN_AUTOLOAD="1"))
        for name, data in (("stdout", p.stdout), ("stderr", p.stderr)):
            print(name, len(data), "SHA-256", sha256(data).hexdigest(), flush=True)
            sys.stdout.buffer.write(data)
            sys.stdout.buffer.flush()
        ok = (p.returncode == 1 and b"FAILED tests/test_near_far.py::" in p.stdout
              and re.search(rb"\d+ failed", p.stdout)
              and not any(x in p.stdout+p.stderr for x in
                          (b"ERROR ", b"FileNotFoundError", b"ImportError", b"SyntaxError", b"ModuleNotFoundError")))
        print(label, "exit", p.returncode, "KILLED" if ok else "REVIEW", flush=True)
        count += int(bool(ok))
    print(f"KILLED {count}/{len(EDITS)}")
    return int(count != len(EDITS))


if __name__ == "__main__":
    sys.exit(exercise(int(sys.argv[1])) if len(sys.argv) > 1 else run())
