"""WA-1. Apply one real source edit per temporary tree and run its named pytest witness."""

from __future__ import annotations

import hashlib
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
MODULE = Path("src/simtheory/contracts/backreaction.py")
TEST = "tests/test_backreaction.py::test_"
ORACLE = "tests/test_backreaction_oracle.py::test_random_flux_and_root[0]"
CIRCULATION = TEST + "circulating_currents_need_an_edge_check"
PHASE = TEST + "signed_phase_on_return_and_time_dependent_gauge"
MUTANTS = (
    ("x sign", "-cx[y][x] - jx[y][x]", "-cx[y][x] + jx[y][x]", CIRCULATION),
    ("drop y", "-cy[y][x] - jy[y][x]", "-cy[y][x]", CIRCULATION),
    ("wrong reverse", "norm2(here[3])", "norm2(here[2])", TEST + "post_mix_weights_and_reversed_y_seam"),
    ("pre-mix scale", "return units >> mixes", "return units", TEST + "post_mix_weights_and_reversed_y_seam"),
    ("link sign", "k - e // DEN", "k + e // DEN", PHASE),
    ("no scalar", "ready.gauge(temporal)", "replace(ready, links=links.gauge(temporal))", PHASE),
    ("lose grant", "-cx[y][x] - jx[y][x]", "-jx[y][x]", ORACLE),
    ("wrong curl", "b - new.bz[y - 1][x]", "b + new.bz[y - 1][x]", TEST + "moving_packet_front_and_terminal_sector"),
    (
        "global Gauss",
        "any(any(row) for row in self.gauss_residuals())",
        "sum(map(sum, self.gauss_residuals()))",
        TEST + "countercharge_and_local_gauss",
    ),
    ("unbound K", 'pack("<q", self.units)', 'pack("<q", 0)', ORACLE),
    (
        "overflow clip",
        "new.validate()",
        "new.ex[0][0] = max(-(1 << 63), new.ex[0][0])\n    new.validate()",
        TEST + "complete_wide_sum_and_true_overflow",
    ),
)


def check(source: str, nodes: list[str], *, mutant: bool) -> None:
    with tempfile.TemporaryDirectory(prefix="wa-") as tmp:
        base = Path(tmp)
        shutil.copytree(ROOT / "src", base / "src", ignore=shutil.ignore_patterns("__pycache__", "*.pyc"))
        (base / "tests").mkdir()
        for name in ("test_backreaction.py", "test_backreaction_oracle.py"):
            shutil.copyfile(ROOT / "tests" / name, base / "tests" / name)
        (base / MODULE).write_bytes(source.encode())
        env = dict(os.environ, PYTHONPATH=str(base / "src"), PYTEST_DISABLE_PLUGIN_AUTOLOAD="1")
        env.pop("PYTEST_ADDOPTS", None)
        result = subprocess.run(
            [sys.executable, "-B", "-m", "pytest", "-q", "--tb=short", "-rf", *nodes],
            cwd=base,
            env=env,
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            text=True,
            timeout=90,
        )
        if mutant:
            if result.returncode != 1 or f"FAILED {nodes[0]}" not in result.stdout:
                raise RuntimeError(f"survival or invalid kill: {nodes[0]}\n{result.stdout}")
        elif result.returncode != 0:
            raise RuntimeError(f"clean witnesses failed\n{result.stdout}")


def main() -> int:
    source = (ROOT / MODULE).read_text(encoding="utf-8")
    nodes = sorted({node for _, _, _, node in MUTANTS})
    check(source, nodes, mutant=False)
    print(f"PASS {len(nodes)} distinct clean witnesses")
    for name, old, new, node in MUTANTS:
        if source.count(old) != 1 or old == new:
            raise ValueError(f"stale edit for {name}")
        edited = source.replace(old, new)
        check(edited, [node], mutant=True)
        print(f"KILL {name} | {hashlib.sha256(edited.encode()).hexdigest()} | {node}")
    print(f"PASS {len(MUTANTS)} source mutants killed")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
