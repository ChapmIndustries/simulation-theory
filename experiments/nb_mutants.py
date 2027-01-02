"""NB. Run one isolated single edit or a pristine control. See runs/2027-01-01_nb.md."""

from __future__ import annotations

import argparse
import hashlib
import os
import shutil
import subprocess
import sys
from pathlib import Path
from tempfile import TemporaryDirectory

ROOT = Path(__file__).resolve().parents[1]
MODEL = Path("src/simtheory/contracts/reactive_md/bond_order.py")
TEST = Path("tests/test_bond_order_valence.py")
PIN = "586407aa015ff15e685bc48e45d3f3e600b18427439e8fa3620fa08622e35f2c"
EDITS = {
    "M01": ("3940, 2770, 1710", "3941, 2770, 1710"),
    "M02": ("3940, 2770, 1710", "3940, 2771, 1710"),
    "M03": ("3940, 2770, 1710", "3940, 2770, 1711"),
    "M04": ("b.O: 2", "b.O: 3"),
    "M05": ("(CC, CN, CO, NN)", "(CC, CO, NN)"),
    "M06": ("if kind != CO or kinds[f] != CO:", "if True:"),
    "M07": ("free = free - s[f]", "free = free - _ONE"),
    "M08": ("u[1] * w[1] + u[2] * w[2]", "u[1] * w[1]"),
    "M09": ("s[f] * demand[f]", "demand[f]"),
    "M10": ("_ration(p + q, total)", "_ONE"),
    "M11": ("supply - demand.scale(ratio)", "supply"),
    "M12": ("6 * _mul(t.x, F - t.x)", "5 * _mul(t.x, F - t.x)"),
    "M13": ("b.nearest(-100 * F, hi - lo)", "b.nearest(100 * F, hi - lo)"),
    "M14": ("t = isqrt(depth.x * F * F // _depth(kind))",
            "t = 1 + isqrt(depth.x * F * F // _depth(kind))"),
    "M15": ("depth.scale(dt).grad", "{}"),
    "M16": ("support * _Weight(t, depth.scale(dt).grad)", "_Weight(t, depth.scale(dt).grad)"),
    "M17": ("1 if k in PROMOTED else v.NU[k]", "v.NU[k]"),
    "M18": ("v.ramp(used[k] - v.CENTRES", "v.ramp(used[k] - full[e][0] - v.CENTRES"),
    "M19": ("if kinds[f] != CO}", "if True}"),
    "M20": ("support.x - base", "target.x - base"),
    "M21": ("10000 * b.dot(edges[e], edges[e]) <", "10000 * b.dot(edges[e], edges[e]) <="),
    "M22": ("sheets[i if sp[i] == air.N else j] == 6", "sheets[i if sp[i] == air.N else j] == 4"),
    "M23": ("extra[f] -= _mul(a, _mul(target.x - base, slope))", "extra[f] += _mul(a, _mul(target.x - base, slope))"),
    "M24": ('b"bond-order" + bytes.fromhex', 'b"valence" + bytes.fromhex'),
}


def run(name: str) -> int:
    source = (ROOT / MODEL).read_text(encoding="utf-8")
    if hashlib.sha256(source.encode()).hexdigest() != PIN:
        raise ValueError("unexpected law-28 source")
    if name != "control":
        before, after = EDITS[name]
        if source.count(before) != 1:
            raise ValueError(f"ambiguous mutation {name}")
        source = source.replace(before, after)
    compile(source, str(MODEL), "exec")
    with TemporaryDirectory(prefix="nb-") as temp:
        base = Path(temp)
        for directory in ("src/simtheory", "src/simtheory/contracts", "src/simtheory/contracts/reactive_md"):
            (base / directory).mkdir(parents=True, exist_ok=True)
            for path in (ROOT / directory).glob("*.py"):
                shutil.copyfile(path, base / directory / path.name)
        (base / MODEL).write_text(source, encoding="utf-8")
        (base / TEST.parent).mkdir()
        shutil.copyfile(ROOT / TEST, base / TEST)
        shutil.copyfile(ROOT / "pyproject.toml", base / "pyproject.toml")
        env = dict(os.environ, PYTHONPATH=str(base / "src"), PYTEST_DISABLE_PLUGIN_AUTOLOAD="1", PYTHONHASHSEED="0")
        args = [sys.executable, "-B", "-m", "pytest", "-q", "--tb=short", str(TEST)]
        print(name, "model", hashlib.sha256(source.encode()).hexdigest(),
              "tests", hashlib.sha256((base / TEST).read_bytes()).hexdigest(), flush=True)
        return subprocess.run(args, cwd=base, env=env, check=False).returncode


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("case", choices=["control", *EDITS])
    raise SystemExit(run(parser.parse_args().case))
