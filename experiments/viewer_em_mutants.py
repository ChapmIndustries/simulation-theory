"""Run isolated source mutations against the same Node suite. No edits to the working tree."""

import difflib
import re
import shutil
import subprocess
from pathlib import Path
from tempfile import TemporaryDirectory

ROOT = Path(__file__).resolve().parents[1]
TARGET = "viewer/lattice_em.js"
SUPPORT = ("viewer/stledger.js", "tests/lattice_em.test.js", "tests/fixtures/lattice_em.json")
DRIFT = "Python parity drift"
SEAM = "kick across right seam"
CHOICE = "drift threshold and tie order"
DONOR = "donor priority and old stock"

# Each witness must fail by assertion in its own TAP result, even if other tests also fail.
EDITS = (
    ("Faraday sign", "t.bz[k] -= roundEven", "t.bz[k] += roundEven", DRIFT),
    ("Half up", "twice > den || (twice === den && (q & 1n))", "twice >= den", "signed half ties"),
    ("Right seam", "x === w - 1 ? k + 1 - w", "x === w - 1 ? k", SEAM),
    ("Strict threshold", "fields[best] >= 2n", "fields[best] > 2n", CHOICE),
    ("Last tie", "fields[d] > sign * fields[best]", "fields[d] >= sign * fields[best]", CHOICE),
    ("Spend arrivals", "remaining = s.neg[k]", "remaining = t.neg[k]", DONOR),
    ("Request before kick", "nx * t.px[k]", "nx * s.px[k]", SEAM),
    ("Reverse priority", "d = 0; d < 4 && remaining; d++", "d = 3; d >= 0 && remaining; d--", DONOR),
    ("Reverse current", "j[dest[d]] -= amount", "j[dest[d]] += amount", DONOR),
    ("Stale magnetic field", "t.bz[k] - t.bz[down]", "s.bz[k] - s.bz[down]", DRIFT),
    ("One site only", "k % width === sheet.column", "k === sheet.column", "sheet covers a complete column"),
    ("Big-endian planes", "setBigInt64(offset, v, true)", "setBigInt64(offset, v, false)", DRIFT),
    ("Narrow product", "nx * t.px[k]", "BigInt.asIntN(64, nx * t.px[k])", "wide request product"),
    ("Skip x activity", "(s.px[k] && !min(s.pos[k], s.pos[right])) || ", "", "inactive links and invalid states"),
    ("Skip successor check", "validate(t);", "validate(s);", "successor overflow and tick limits"),
    ("Drop tick", "s.height, s.tick]", "s.height, 0n]", "six tick cycle and canonical roots"),
)


def run(source, baseline=None, witness=None):
    with TemporaryDirectory(prefix="xc-") as tmp:
        base = Path(tmp)
        for name in SUPPORT:
            (base / name).parent.mkdir(exist_ok=True, parents=True)
            shutil.copyfile(ROOT / name, base / name)
        (base / TARGET).write_bytes(source.encode())
        result = subprocess.run(["node", "--test", "--test-reporter=tap"], cwd=base, timeout=60,
                                stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)

    tap = result.stdout
    names = re.findall(r"^(?:not )?ok [0-9]+ - (.+)$", tap, re.M)
    if not names or re.search(r"^# (?:skipped|cancelled|todo) [1-9]", tap, re.M):
        raise RuntimeError(f"Missing or incomplete test run\n{tap}")
    if baseline is None:
        if result.returncode or "not ok " in tap or not {e[3] for e in EDITS}.issubset(names):
            raise RuntimeError(f"Invalid pristine control\n{tap}")
        return names

    match = re.search(r"^not ok [0-9]+ - " + re.escape(witness) + r"\n.*?^  \.\.\.$", tap, re.M | re.S)
    if result.returncode != 1 or names != baseline or not match:
        raise RuntimeError(f"Survived or wrong failure for {witness}\n{tap}")
    block = match.group()
    if not re.search(r"""^  code: ['"]?ERR_ASSERTION['"]?$""", block, re.M):
        raise RuntimeError(f"Non-assertion failure for {witness}\n{block}")
    # Keep multiline diagnostics. Omit timing, machine-specific paths and stack.
    details = block[block.index("  error:"):].split("\n  stack:", 1)[0]
    return [block.splitlines()[0], *(line for line in details.splitlines() if line.strip())]


def main():
    original = (ROOT / TARGET).read_bytes().decode()
    baseline = run(original)
    print(f"Pristine control passed all {len(baseline)} tests.")
    for i, (label, old, new, witness) in enumerate(EDITS, 1):
        if original.count(old) != 1 or old == new:
            raise RuntimeError(f"Expected exactly one real edit for {label}")
        mutant = original.replace(old, new, 1)
        evidence = run(mutant, baseline, witness)
        diff = difflib.unified_diff(original.splitlines(), mutant.splitlines(),
                                    "a/" + TARGET, "b/" + TARGET, n=1, lineterm="")
        print(f"\n### M{i:02} {label} (killed)\n")
        for line in (*diff, *evidence):
            print("    " + line)
    print(f"\nKilled {len(EDITS)}/{len(EDITS)} mutants.")


if __name__ == "__main__":
    main()
