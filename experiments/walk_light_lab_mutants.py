"""CE-2. Require a named numerical assertion against each distinct JavaScript edit."""

import hashlib
import json
import subprocess
from pathlib import Path
from tempfile import TemporaryDirectory

ROOT = Path(__file__).resolve().parents[1]
JS = ROOT / "viewer/walk_light_lab.js"
TEST = ROOT / "tests/walk_light_lab.test.js"
NAMES = (
    "carrier",
    "source",
    "phase",
    "transport",
    "current",
    "faraday",
    "ampere",
    "sample",
    "harmonic",
    "envelope",
    "direction",
)
EDITS = (
    ("carrier phase", "(r+k)%4", "(r+k+1)%4", "carrier"),
    ("reverse source", "- (B >> 44n)", "+ (B >> 44n)", "source"),
    ("halve source", "B >> 44n", "B >> 45n", "source"),
    ("lose phase memory", "old.v[r] - 355n", "-355n", "phase"),
    ("wrong kick gain", "355n*old.e[r]", "354n*old.e[r]", "phase"),
    ("double bin", "1808n*old.B", "904n*old.B", "transport"),
    ("east at head", "[u,v] = links[prev(r)]", "[u,v] = links[r]", "transport"),
    ("conjugate east", "1n), [u,v]", "1n), [u,-v]", "transport"),
    ("wrong north phase", "[-u,v]", "[-u,-v]", "transport"),
    ("wrong west phase", "[x,-y]", "[x,y]", "transport"),
    ("wrong south phase", "[-x,-y]", "[-x,y]", "transport"),
    ("halve charge", "**2n << 36n", "**2n << 35n", "current"),
    ("wrong density law", "BigInt(old.s)**2n", "BigInt(old.s)*3n", "current"),
    ("reverse current", "r => unit *", "r => -unit *", "current"),
    ("reverse Faraday", "+ (f/2n)*", "- (f/2n)*", "faraday"),
    ("halve curl", "(f/2n)*", "(f/4n)*", "faraday"),
    ("other neighbor", "old.e[next(r)]", "old.e[prev(r)]", "faraday"),
    ("lose magnetic history", "f*old.b[r]", "0n*old.b[r]", "faraday"),
    ("wrong dual curl", "- b[prev(r)]", "- b[next(r)]", "ampere"),
    ("disconnect walk", "- j[r] -", "- 0n*j[r] -", "ampere"),
    ("reverse walk", "- j[r] -", "+ j[r] -", "ampere"),
    ("raw readout", "x << 92n", "x << 91n", "sample"),
    ("raw scale", "x, 1n << 56n", "x, 1n << 57n", "sample"),
    ("change drive phase", "x + BigInt(b[r])*y", "x - BigInt(b[r])*y", "harmonic"),
    ("drop cosine", "BigInt(a[r])*x", "BigInt(a[r])*0n", "harmonic"),
    ("halve harmonic", "1n << 136n", "1n << 137n", "harmonic"),
    ("double envelope", "2n) >> 56n", "2n) >> 55n", "envelope"),
    ("drop quadrature", "+ BigInt(b[r])**2n", "+ 0n", "envelope"),
    ("standing counts", "flow > 0n", "flow >= 0n", "direction"),
    ("reverse direction", "flow > 0n", "flow < 0n", "direction"),
    ("omit last step", "r < 18", "r < 17", "direction"),
    ("include wrong step", "let r = 10", "let r = 9", "direction"),
)


def failures(source: str) -> set[str]:
    # The test module catches only Node AssertionErrors. Any other
    # exception, load error, timeout or abnormal exit aborts this check.
    with TemporaryDirectory(prefix="ce-light-") as tmp:
        target = Path(tmp).resolve() / JS.name
        target.write_bytes(source.encode())
        helper = JS.with_name("walk_waves_lab.js")
        target.with_name(helper.name).write_bytes(helper.read_bytes())
        result = subprocess.run(
            ["node", str(TEST), "--witnesses", str(target)],
            cwd=ROOT,
            stdout=subprocess.PIPE,
            check=True,
            timeout=60,
        )
    rows = json.loads(result.stdout)
    if tuple(name for name, _ in rows) != NAMES or any(status not in ("PASS", "ERR_ASSERTION") for _, status in rows):
        raise RuntimeError(f"Incomplete or invalid witnesses {rows!r}")
    return {name for name, status in rows if status == "ERR_ASSERTION"}


def main() -> None:
    clean = JS.read_bytes().decode()
    if bad := failures(clean):
        raise RuntimeError(f"Pristine module failed {bad!r}")
    print(f"PASS pristine {len(NAMES)} witnesses SHA-256 {hashlib.sha256(clean.encode()).hexdigest()}")
    seen = set()
    for i, (label, old, new, witness) in enumerate(EDITS, 1):
        if clean.count(old) != 1 or old == new:
            raise RuntimeError(f"Expected exactly one change for {label}")
        changed = clean.replace(old, new, 1)
        digest = hashlib.sha256(changed.encode()).hexdigest()
        if digest in seen:
            raise RuntimeError(f"Duplicate edit {label}")
        seen.add(digest)
        if witness not in failures(changed):
            raise RuntimeError(f"Missing assertion for {label} in {witness}")
        print(f"KILL M{i:02} {label} | {witness} | ERR_ASSERTION | SHA-256 {digest}")
    if len(seen) < 16:
        raise RuntimeError("Too few distinct kills")
    print(f"PASS {len(seen)}/{len(EDITS)} distinct JS mutants killed by assertion")


if __name__ == "__main__":
    main()
