"""YC-1: edit real source copies in fresh processes, never touch the checkout."""

from __future__ import annotations

import os
import shutil
import subprocess
import sys
from pathlib import Path
from tempfile import TemporaryDirectory

ROOT = Path(__file__).resolve().parents[1]
ADAPTER = "coupled_ledger.py"
EDITS = (
    ("link", ADAPTER, "if block.parent_hash != parent.hash():", "if False:", "header_matrix"),
    ("height", ADAPTER, " or block.height != parent.height + 1:", ":", "header_matrix"),
    ("version", ADAPTER, "if block.ruleset != parent.ruleset or block.height", "if block.height", "header_matrix"),
    ("producer", ADAPTER, " or block.producer != L.ZERO32:", ":", "header_matrix"),
    ("parent-root", ADAPTER, "if trusted.state_root != clean.state_root():", "if False:", "background_and_parent"),
    (
        "genesis-link",
        ADAPTER,
        "if not trusted.height and trusted != _block(clean, None):",
        "if False:",
        "parent_authentication",
    ),
    ("child-root", ADAPTER, "if block.state_root != expected.state_root():", "if False:", "every_plane"),
    ("claim", ADAPTER, "if claimed is not None and _snapshot(claimed) != expected:", "if False:", "work_transfer"),
    ("second-field", ADAPTER, "if em != other:", "if False:", "two_em_copies"),
    ("origin", ADAPTER, "if type(state.origin) is not tuple:", "if False:", "genesis_origin_is"),
    ("anchor", ADAPTER, "if genesis(state).state_root != trusted_root:", "if False:", "test_codec"),
    ("selector", "coupled_pos.py", "return 1 + draw % n", "return 1", "post_commit_sampling"),
    ("suffix", "coupled_pos.py", " or header.hash() != link:", ":", "post_commit_sampling"),
    (
        "wire",
        "verify_tool.py",
        '                return REJECT, f"reject {n}"\n        if format_block(block) != parsed[0]:',
        '                return REJECT, f"reject {n}"\n        if False:',
        "test_verifier",
    ),
    (
        "seed",
        "ledger.py",
        'if seed is not None:\n            raise InvalidBlock("coupled rulesets use no gas seed")',
        'if False:\n            raise InvalidBlock("coupled rulesets use no gas seed")',
        "dispatch_and_independent_wire",
    ),
)


def trial(work: Path, selector: str) -> subprocess.CompletedProcess[str]:
    env = dict(
        os.environ, PYTHONPATH=str(work / "src"), PYTEST_DISABLE_PLUGIN_AUTOLOAD="1", PYTHONDONTWRITEBYTECODE="1"
    )
    return subprocess.run(
        [sys.executable, "-B", "-m", "pytest", "-xq", "--tb=short", "-k", selector, "tests"],
        cwd=work,
        env=env,
        capture_output=True,
        text=True,
        timeout=120,
    )


def main() -> None:
    with TemporaryDirectory() as tmp:
        work = Path(tmp)
        package = work / "src/simtheory"
        shutil.copytree(ROOT / "src/simtheory", package, ignore=shutil.ignore_patterns("__pycache__", "*.pyc"))
        for name in (
            "experiments/coupled_ledger_chain.py",
            "experiments/predict_coupled_ledger.py",
            "runs/2026-12-26_coupled_ledger_REGISTRATION.md",
            "tests/test_coupled_boundaries.py",
            "tests/test_coupled_ledger.py",
        ):
            (work / name).parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(ROOT / name, work / name)
        baseline = trial(work, " or ".join(sorted({e[-1] for e in EDITS})))
        if baseline.returncode:
            raise RuntimeError(baseline.stdout + baseline.stderr)
        print("baseline PASS")
        for label, path, old, new, selector in EDITS:
            target = package / path
            original = target.read_text(encoding="utf-8")
            if original.count(old) != 1 or old == new:
                raise RuntimeError("edit no longer unique: " + label)
            edited = original.replace(old, new)
            compile(edited, str(target), "exec")
            target.write_text(edited, encoding="utf-8")
            result = trial(work, selector)
            target.write_text(original, encoding="utf-8")
            failures = [line for line in result.stdout.splitlines() if line.startswith("FAILED tests/")]
            if (
                result.returncode != 1
                or not failures
                or selector not in failures[0]
                or "ERROR collecting" in result.stdout
            ):
                raise RuntimeError(f"{label} survived or unusable\n{result.stdout}\n{result.stderr}")
            print("KILL", label, failures[0].split()[1])
        print(f"PASS {len(EDITS)}/{len(EDITS)}")


if __name__ == "__main__":
    main()
