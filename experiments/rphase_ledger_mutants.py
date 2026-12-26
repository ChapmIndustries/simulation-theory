"""AC-1. Independently compile edited source and run a named clean witness per fault."""

from __future__ import annotations

import os
import shutil
import subprocess
import sys
from hashlib import sha256
from pathlib import Path
from tempfile import TemporaryDirectory

ROOT = Path(__file__).resolve().parents[1]
R, A = "rphase_ledger.py", "rphase_audit.py"
# No edit to a fixture, expected value or test. The final two columns name
# the witness file suffix and exact test function suffix.
EDITS = (
    ("genesis-law", R, "if law != LAW:", "if False:", "wire", "genesis_codec"),
    ("genesis-anchor", R, "if state.state_root() != trusted_root:", "if False:", "wire", "genesis_codec"),
    ("genesis-domain", R, 'b"st-rp-genesis"', 'b"st-genesis"', "wire", "wire"),
    ("genesis-height", R, "if state.t != 0:", "if False:", "wire", "genesis_codec"),
    ("law", R, "block.ruleset != LAW or ", "", "ledger", "header"),
    ("link", R, "if block.parent_hash != parent.hash():", "if False:", "ledger", "header"),
    ("height", R, "if block.height != parent.height + 1:", "if False:", "ledger", "header"),
    ("producer", R, " or block.producer != L.ZERO32:", ":", "ledger", "header"),
    ("mass", R, "if block.mass or block.momentum", "if block.momentum", "ledger", "header"),
    ("genesis-link", R, "if not clean.t and block != genesis(clean):", "if False:", "ledger", "header"),
    ("parent-root", R, " or block.state_root != clean.state_root():", ":", "ledger", "checkpoint"),
    ("parent-clock", R, "block.height != clean.t or ", "", "ledger", "checkpoint"),
    ("cached-scale", R, " or state.B != fresh.B:", ":", "ledger", "checkpoint"),
    ("cached-weights", R, " or w != fresh.orbit.weights:", ":", "ledger", "checkpoint"),
    ("claim", R, "if claimed is not None and _clean(claimed) != expected:", "if False:", "ledger", "checkpoint"),
    ("successor", R, "if block.state_root != expected.state_root():", "if False:", "ledger", "chain"),
    ("signed-witness", R, "values.append(-v if data[pos] else v)", "values.append(v)", "ledger", "witness"),
    ("seed", "ledger.py", 'if seed is not None:\n            raise InvalidBlock("rational phase uses no gas seed")',
     'if False:\n            raise InvalidBlock("rational phase uses no gas seed")', "wire", "dispatch"),
    ("text-hash", "verify_tool.py", 'return REJECT, f"reject {n}"\n        if format_block(block) != parsed[0]:',
     'return REJECT, f"reject {n}"\n        if False:', "wire", "cli"),
    ("no-beacon", A, "pin.publication + beacon", "pin.publication + bytes(32)", "audit", "draw_reference"),
    ("replacement", A, "swaps.get(place, place)", "place", "audit", "draw_reference"),
    ("modulo-bias", A, "if value < limit:", "if True:", "audit", "rejection_sampling"),
    ("unindexed", A, " + bytes([index]) + payload", " + payload", "audit", "cell_binding"),
    ("tip", A, "if prev.hash() != pin.tip_hash:", "if False:", "audit", "anchor_binding"),
    ("manifest", A, " or commitment(pin.tip_hash, manifest) != pin.publication:", ":", "audit", "anchor_binding"),
    ("middle-link", A, " or block.parent_hash != prev.hash()", "", "audit", "disconnected_path"),
    ("vector", A, "if row(child, vector) != manifest[h - 1]:", "if False:", "audit", "opening_binding"),
    ("cell", A, "if vector[32 * i:32 * (i + 1)] != expected:", "if False:", "audit", "false_cell"),
)


def witness(work: Path, nodes: list[str]) -> subprocess.CompletedProcess[str]:
    env = dict(os.environ, PYTHONPATH=str(work / "src"), PYTHONDONTWRITEBYTECODE="1",
               PYTEST_DISABLE_PLUGIN_AUTOLOAD="1", PYTEST_ADDOPTS="")
    return subprocess.run(
        [sys.executable, "-B", "-m", "pytest", "-q", "--tb=short", "-p", "no:cacheprovider", *nodes],
        cwd=work, env=env, capture_output=True, text=True, timeout=120, check=False,
    )


def node(group: str, test: str) -> str:
    return f"tests/test_rphase_{group}.py::test_{test}"


def main() -> None:
    with TemporaryDirectory() as folder:
        work = Path(folder)
        pkg = work / "src/simtheory"
        shutil.copytree(ROOT / "src/simtheory", pkg, ignore=shutil.ignore_patterns("__pycache__", "*.pyc"))
        (work / "tests").mkdir()
        for group in ("ledger", "audit", "wire"):
            file = f"tests/test_rphase_{group}.py"
            shutil.copyfile(ROOT / file, work / file)
        clean = sorted({node(e[-2], e[-1]) for e in EDITS})
        result = witness(work, clean)
        if result.returncode or f"{len(clean)} passed" not in result.stdout:
            raise RuntimeError(result.stdout + result.stderr)
        print("PASS clean", len(clean))
        digests = set()
        for name, file, before, after, group, test in EDITS:
            path = pkg / file
            source = path.read_text(encoding="utf-8")
            if source.count(before) != 1 or before == after:
                raise RuntimeError("nonunique or empty edit " + name)
            edited = source.replace(before, after)
            compile(edited, file, "exec")
            digest = sha256(edited.encode()).hexdigest()
            if digest in digests:
                raise RuntimeError("duplicate mutant")
            digests.add(digest)
            target = node(group, test)
            try:
                path.write_bytes(edited.encode())
                result = witness(work, [target])
            finally:
                path.write_bytes(source.encode())
            lines = [line for line in result.stdout.splitlines() if line.startswith("FAILED ")]
            if (result.returncode != 1 or len(lines) != 1 or lines[0].split()[1] != target
                    or "1 failed" not in result.stdout or "ERROR" in result.stdout or "skipped" in result.stdout):
                raise RuntimeError(f"{name} survived or unusable\n{result.stdout}\n{result.stderr}")
            print("KILL", name, digest, target)
        print(f"PASS kills={len(digests)}/{len(EDITS)}")


if __name__ == "__main__":
    main()
