"""YE-1. Each fresh copy contains one source edit mirrored in its offline script."""

import hashlib
import re
import subprocess
from pathlib import Path
from tempfile import TemporaryDirectory

ROOT = Path(__file__).resolve().parents[1]
JS = "viewer/walk_lab.js"
HTML = "viewer/explorer.html"
TEST = "tests/walk_lab.test.js"
FILES = (JS, HTML, TEST, "viewer/stledger.js", "viewer/lattice_em.js", "tests/fixtures/walk_lab.json")

# Each named witness must fail by assertion even if a different test hits an internal guard.
EDITS = (
    ("west phase", "-ax[left]", "ax[left]", "oriented seams"),
    ("south phase", "-ay[down]", "ay[down]", "oriented seams"),
    ("south destination", "[right, up, left, down]", "[right, up, left, up]", "oriented seams"),
    ("link sign", "mod4(v - e[k] / 4n)", "mod4(v + e[k] / 4n)", "link lag"),
    ("truncate link", "if (e[k] % 4n)", "if (false)", "link lag"),
    ("stale phase", "transport(s, w, ax, ay)", "transport(s, w, s.ax, s.ay)", "detector swap"),
    ("reverse x current", "- norm(cells[k][2])", "+ norm(cells[k][2])", "edge currents"),
    ("north endpoint", "norm(cells[up][1])", "norm(cells[k][1])", "edge currents"),
    ("narrow square", "norm(cells[k][2])", "BigInt(Number(norm(cells[k][2])))", "edge currents"),
    ("skip second pair", "...mixPair(w, south)", "w, south", "mix and scale"),
    ("imaginary difference", "a - c, b - d", "a - c, b + d", "mix and scale"),
    ("pre-mix charge", "walk.scale / 2n", "walk.scale", "mix and scale"),
    ("late reversal", "reverse = strips && em.tick === 1n", "reverse = strips && em.tick === 2n", "strip reversal"),
    ("shift turn", "k === 16 * em.width + 16", "k === 16 * em.width + 15", "turn routing"),
    ("unsigned charge", "scale: q * units", "scale: units", "signed scale"),
    ("packet strength", "pair ? 4n ** 12n", "pair ? 4n ** 13n", "first arrivals"),
)


def suite(files):
    with TemporaryDirectory(prefix="ye-") as tmp:
        for path, data in files.items():
            target = Path(tmp) / path
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(data)
        result = subprocess.run(
            ["node", "--test", "--test-reporter=tap", TEST],
            cwd=tmp, timeout=90, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True,
        )
    tap = result.stdout
    names = re.findall(r"^(?:not )?ok [0-9]+ - (.+)$", tap, re.M)
    stats = dict(re.findall(r"^# (tests|pass|fail|cancelled|skipped|todo) (\d+)$", tap, re.M))
    if (
        not names or len(names) != len(set(names))
        or stats.get("tests") != str(len(names))
        or any(stats.get(key) != "0" for key in ("cancelled", "skipped", "todo"))
        or int(stats.get("pass", -1)) + int(stats.get("fail", -1)) != len(names)
    ):
        raise RuntimeError(f"Incomplete TAP run\n{tap[-2000:]}")
    return result.returncode, names, tap


def main():
    files = {p: (ROOT / p).read_bytes() for p in FILES}
    code, baseline, tap = suite(files)
    if code or re.search(r"^not ok ", tap, re.M) or not {row[3] for row in EDITS}.issubset(baseline):
        raise RuntimeError(f"Invalid pristine control\n{tap[-2000:]}")
    print(f"PASS pristine control | {len(baseline)} tests | {JS} SHA-256 {hashlib.sha256(files[JS]).hexdigest()}")
    source = files[JS]
    if files[HTML].count(source) != 1:
        raise RuntimeError("Expected one embedded copy of the clean source")
    seen = set()
    for i, (label, old, new, test) in enumerate(EDITS, 1):
        if old == new or source.count(old.encode()) != 1:
            raise RuntimeError(f"Expected exactly one real edit for {label}")
        mutant = source.replace(old.encode(), new.encode(), 1)
        digest = hashlib.sha256(mutant).hexdigest()
        if digest in seen:
            raise RuntimeError(f"Duplicate mutant for {label}")
        seen.add(digest)
        # Keep byte equality true. Only a failure in the named physics test counts.
        page = files[HTML].replace(source, mutant, 1)
        code, names, tap = suite({**files, JS: mutant, HTML: page})
        match = re.search(r"^not ok \d+ - " + re.escape(test) + r"\n.*?^  \.\.\.$", tap, re.M | re.S)
        if code != 1 or names != baseline or not match:
            raise RuntimeError(f"Survivor or wrong failure for {label} in {test}\n{tap[-2000:]}")
        if not re.search(r"""^  code: ['"]?ERR_ASSERTION['"]?$""", match.group(), re.M):
            raise RuntimeError(f"Not an assertion in {test}\n{match.group()[:1200]}")
        print(f"KILL M{i:02} {label} | {test} | ERR_ASSERTION | SHA-256 {digest}")
    print(f"PASS {len(seen)}/{len(EDITS)} distinct mutants killed")


if __name__ == "__main__":
    main()
