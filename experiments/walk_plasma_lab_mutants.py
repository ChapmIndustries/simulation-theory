"""AE. Each real, loadable single edit must fail its designated short Node assertion."""

import hashlib
import os
import re
import subprocess
from pathlib import Path
from tempfile import TemporaryDirectory

ROOT = Path(__file__).resolve().parents[1]
JS = ROOT / "viewer/walk_plasma_lab.js"
TEST = ROOT / "tests/walk_plasma_lab.test.js"
WITNESSES = ("rounding", "link", "injection", "first hop", "second hop", "accounts", "controls",
             "interpolation", "mean", "samples", "preview")
EDITS = (
    ("ties to odd", "q % 2n === 1n", "q % 2n === 0n", "rounding"),
    ("reverse link", "4n*Q*a", "-4n*Q*a", "link"),
    ("remove phase memory", "w.V - 355n*w.U", "-355n*w.U", "samples"),
    ("wrong coupling", "355n*w.U", "354n*w.U", "first hop"),
    ("conjugate east", "hop(e, n, 1n, -1n, b, c)", "hop(e, n, 1n, -1n, b, -c)", "first hop"),
    ("unconjugated west", "hop(west, south, 1n, 1n, b, -c)", "hop(west, south, 1n, 1n, b, c)", "first hop"),
    ("linear density", "512n*w.s*w.s", "512n*w.s", "second hop"),
    ("reverse field response", "U = before - applied", "U = before + applied", "second hop"),
    ("disable full feedback", 'w.mode === "feedback-off" ? 0n : j', 'w.mode !== "phase-off" ? 0n : j', "controls"),
    ("reconnect probe", 'w.mode === "feedback-off" ? 0n : j', "j", "controls"),
    ("reconnect phase", 'w.mode === "phase-off" ? w.V : w.V', "w.V", "controls"),
    ("old field work", "(before + U)*applied", "2n*before*applied", "accounts"),
    ("drop probe impulse", "I: -j", "I: -applied", "controls"),
    ("swap velocity sign", "e - west,", "west - e,", "second hop"),
    ("skip exact landing", "next.U > 0n", "next.U >= 0n", "interpolation"),
    ("unscaled crossing", "old.U * (next.B / old.B)", "old.U", "interpolation"),
    ("divide by crossing count", "BigInt(times.length - 1)", "BigInt(times.length)", "mean"),
    ("truncate period", "(20n*n + d)", "(20n*n)", "mean"),
    ("truncate negative samples", "n / d - (n % d < 0n ? 1n : 0n)", "n / d", "samples"),
    ("omit final tick", "while (w.t < ticks)", "while (w.t < ticks - 1)", "preview"),
)


def suite(source: str) -> set[str]:
    with TemporaryDirectory(prefix="ae-") as folder:
        module = Path(folder).resolve() / JS.name
        module.write_bytes(source.encode())
        env = dict(os.environ, WALK_PLASMA_MUTANT=str(module))
        subprocess.run(["node", "-e", "require(process.env.WALK_PLASMA_MUTANT)"],
                       cwd=ROOT, env=env, timeout=15, check=True)
        run = subprocess.run(
            ["node", "--test", "--test-reporter=tap", str(TEST)],
            cwd=ROOT, env=env, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, timeout=60,
        )

    output = run.stdout
    stats = {k: int(v) for k, v in re.findall(r"^# (tests|pass|fail|cancelled|skipped|todo) (\d+)$", output, re.M)}
    names, failures = [], set()
    for item in re.finditer(r"^(not )?ok \d+ - AE ([^\n]+)\n(.*?)(?=^(?:not )?ok |\Z)", output, re.M | re.S):
        failed, name, details = item.groups()
        names.append(name)
        if failed:
            if not re.search(r"""^  code: ['"]?ERR_ASSERTION['"]?$""", details, re.M):
                raise RuntimeError(f"Runtime failure in {name}\n{details[:1000]}")
            failures.add(name)
    n, k = len(WITNESSES), len(failures)
    expected = {"tests": n, "pass": n - k, "fail": k, "cancelled": 0, "skipped": 0, "todo": 0}
    if tuple(names) != WITNESSES or stats != expected or run.returncode != int(bool(failures)):
        raise RuntimeError(f"Wrong inventory or abnormal exit\n{output[-1200:]}")
    return failures


def main() -> None:
    source = JS.read_bytes().decode()
    if failed := suite(source):
        raise RuntimeError(f"Pristine failures: {failed}")
    print(f"PASS pristine | {len(WITNESSES)} witnesses | SHA-256 {hashlib.sha256(source.encode()).hexdigest()}")
    seen = set()
    for i, (label, old, new, witness) in enumerate(EDITS, 1):
        if old == new or source.count(old) != 1:
            raise RuntimeError(f"Need one edit for {label}")
        mutant = source.replace(old, new, 1)
        digest = hashlib.sha256(mutant.encode()).hexdigest()
        if digest in seen:
            raise RuntimeError(f"Duplicate mutant: {label}")
        seen.add(digest)
        if witness not in suite(mutant):
            raise RuntimeError(f"Missing assertion: {label} | AE {witness}")
        print(f"KILL M{i:02} {label} | AE {witness} | ERR_ASSERTION | SHA-256 {digest}")
    if len(seen) < 15:
        raise RuntimeError("Too few distinct edits")
    print(f"PASS {len(seen)}/{len(EDITS)} distinct mutants killed")


if __name__ == "__main__":
    main()
