"""BE-1. A fault counts only when its named numerical assertion fails in the complete short suite."""

import hashlib
import os
import re
import subprocess
from pathlib import Path
from tempfile import TemporaryDirectory

ROOT = Path(__file__).resolve().parents[1]
JS = ROOT / "viewer/walk_waves_lab.js"
TEST = ROOT / "tests/walk_waves_witness.test.js"
WITNESSES = (
    "rounding", "balanced digits", "injection", "kick", "arrivals", "current and density",
    "feedback", "samples", "filtered peaks", "mode projection", "display", "prediction",
)
# Every pattern must match once in the original. No mutation touches an expected value.
EDITS = (
    ("odd ties", "q % 2n === 1n", "q % 2n === 0n", "rounding"),
    ("reverse radii", "BigInt(17-i)", "BigInt(6+i)", "balanced digits"),
    ("reverse phase", "2n*R*d", "-2n*R*d", "balanced digits"),
    ("allow one excess digit", "a > 265720n", "a > 265721n", "balanced digits"),
    ("start on site", "(2*r + 1)*m", "(2*r)*m", "injection"),
    ("reverse carrier", "(r+k)%4", "(32-r+k)%4", "injection"),
    ("forget phase memory", "s.v[r] - 355n", "-355n", "kick"),
    ("wrong coupling", "355n*s.e[r]", "354n*s.e[r]", "kick"),
    ("double bin", "1808n*s.B", "904n*s.B", "arrivals"),
    ("east and south from right", "a = s.psi[l]", "a = s.psi[p]", "arrivals"),
    ("east link at head", "1n), links[l]),", "1n), links[r]),", "arrivals"),
    ("reverse north difference", "b[0], b[1], -1n", "b[1], b[0], -1n", "arrivals"),
    ("forward west phase", "b[3], 1n), conj(links[r])", "b[3], 1n), links[r]", "arrivals"),
    ("reverse south phase", "a[3], -1n), links[l]", "a[3], -1n), conj(links[l])", "arrivals"),
    ("east flux at tail", "weights[right(r)][0]", "weights[r][0]", "current and density"),
    ("west flux at head", "weights[r][2]", "weights[right(r)][2]", "current and density"),
    ("count north twice", "a+b+c+d", "a+b+c+b", "current and density"),
    ("reverse feedback", "f*s.e[r] - j[r]", "f*s.e[r] + j[r]", "feedback"),
    ("truncate negatives", "-1n - ((-n - 1n) / B)", "n / B", "samples"),
    ("reverse density scale", "scaled(x - mobile", "scaled(mobile - x", "samples"),
    ("halve plot scale", "x << 62n", "x << 61n", "samples"),
    ("single site projection", "weight*BigInt(row[r])", "w[0]*BigInt(row[0])", "mode projection"),
    ("binomial order 15", "*(17n-j)/j", "*(16n-j)/j", "filtered peaks"),
    ("omit final difference", "t <= T-9", "t < T-9", "filtered peaks"),
    ("drop exact maximum", "y <= 0n", "y < 0n", "filtered peaks"),
    ("whole tick peaks", "BigInt(t-1)*d + prev", "BigInt(t-1)*d", "filtered peaks"),
    ("divide by peak count", "b*d*BigInt(count-1)", "b*d*BigInt(count)", "filtered peaks"),
    ("round down", "200n*n + d", "200n*n", "display"),
    ("always compare to flat", "0 ? 1 : 0", "0 ? 0 : 0", "prediction"),
    ("round before comparison", "a*d > c*b", "hundredths([a,b]) > hundredths([c,d])", "prediction"),
    ("reverse shorter", "a*d < c*b", "a*d > c*b", "prediction"),
)


def suite(source: str) -> set[str]:
    # Load and test a fresh module, with the same fixture and witnesses for each edit.
    with TemporaryDirectory(prefix="be-") as folder:
        module = Path(folder).resolve() / JS.name
        module.write_bytes(source.encode())
        env = dict(os.environ, WALK_WAVES_MUTANT=str(module), NO_COLOR="1")
        subprocess.run(
            ["node", "-e", "require(process.env.WALK_WAVES_MUTANT)"], cwd=ROOT, env=env, timeout=15, check=True
        )
        run = subprocess.run(
            ["node", "--test", "--test-reporter=tap", str(TEST)],
            cwd=ROOT, env=env, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, timeout=60,
        )

    output = run.stdout
    names, failures = [], set()
    for item in re.finditer(r"^(not )?ok \d+ - BE ([^\n]+)\n(.*?)(?=^(?:not )?ok |\Z)", output, re.M | re.S):
        failed, name, details = item.groups()
        names.append(name)
        if failed:
            if not re.search(r"""^  code: ['"]?ERR_ASSERTION['"]?$""", details, re.M):
                raise RuntimeError(f"Non-assertion failure in {name}\n{details[:1000]}")
            failures.add(name)
    stats = {k: int(v) for k, v in re.findall(r"^# (tests|pass|fail|cancelled|skipped|todo) (\d+)$", output, re.M)}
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
    for number, (label, old, new, witness) in enumerate(EDITS, 1):
        if old == new or source.count(old) != 1:
            raise RuntimeError(f"Need one edit for {label}")
        mutant = source.replace(old, new, 1)
        digest = hashlib.sha256(mutant.encode()).hexdigest()
        if digest in seen:
            raise RuntimeError(f"Duplicate mutant: {label}")
        seen.add(digest)
        if witness not in suite(mutant):
            raise RuntimeError(f"Missing assertion: {label} | BE {witness}")
        print(f"KILL M{number:02} {label} | BE {witness} | ERR_ASSERTION | SHA-256 {digest}")
    if len(seen) < 16:
        raise RuntimeError("Too few distinct edits")
    print(f"PASS {len(seen)}/{len(EDITS)} distinct mutants killed")


if __name__ == "__main__":
    main()
