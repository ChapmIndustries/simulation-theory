"""ZE-1: apply each single source edit to a fresh JS copy and require a named behavioral assertion."""

import hashlib
import os
import re
import shutil
import subprocess
from pathlib import Path
from tempfile import TemporaryDirectory

ROOT = Path(__file__).resolve().parents[1]
JS = ROOT / "viewer/recoil_lab.js"
TEST = ROOT / "tests/recoil_lab.test.js"
DEPENDENCIES = ("lattice_em.js", "walk_lab.js", "stledger.js")
# Each witness must fail by assertion, not just hit a runtime guard or stale script.
EDITS = (
    ("fixed contact site", "tag ? index(tag, em.width) : s.site", "s.site", "ZE contact and coast"),
    ("retain selector", "impulse ? -select : select", "select", "ZE contact and coast"),
    ("wrong west sign", "west ? -1n : 1n", "1n", "ZE west seam"),
    ("reverse hop", "(cell + hop + n) % n", "(cell - hop + n) % n", "ZE drift and refund"),
    ("forget remainder", "r + p - 2n*m*hop", "0n", "ZE drift and refund"),
    ("extra tag fuel", "16n*units*G", "32n*units*G", "ZE worked reversal and rejection"),
    ("allow fuel debt", "b.fuel < 0n", "b.fuel < -1n", "ZE body rejection"),
    ("permit x overspeed", "abs(b.px) > 2n*m", "abs(b.px) > 3n*m", "ZE body rejection"),
    ("permit y overspeed", "abs(b.py) > 2n*m", "abs(b.py) > 3n*m", "ZE body rejection"),
    ("pay last grain", "bins[index(g, a.width)].push(i)", "bins[index(g, a.width)].unshift(i)", "ZE local recipients"),
    ("unsigned phase", "q * phase", "phase", "ZE dense transport"),
    ("forward south phase", "send(u, 3, -ay[k])", "send(u, 3, ay[k])", "ZE dense transport"),
    ("reverse plasma bias", "em.ey.fill(4n)", "em.ey.fill(-4n)", "ZE plasma transfer"),
    ("wrong frozen species", "west ? -1n : 1n", "west || frozen ? -1n : 1n", "ZE parity frozen"),
    (
        "omit support Px",
        "s.initialEnergy[i], x, y",
        "s.initialEnergy[i], !s.tag && i === 2 ? 0n : x, y",
        "ZE contact and coast",
    ),
    ("reverse chart Py", "s.initialEnergy[i], x, y", "s.initialEnergy[i], x, -y", "ZE plasma transfer"),
    ("absolute energy", "h - s.initialEnergy[i]", "h", "ZE parity free"),
    (
        "drop subcell coordinates",
        "words(s.tag), ...s.grains",
        "words(s.tag).slice(0,6), ...s.grains",
        "ZE parity worked",
    ),
)


def suite(source: str) -> tuple[list[str], set[str]]:
    # Use precisely the same non-embedded path for the pristine control and every edit.
    with TemporaryDirectory(prefix="ze-") as tmp:
        module = Path(tmp).resolve() / JS.name
        module.write_bytes(source.encode("utf-8"))
        for dep in DEPENDENCIES:
            shutil.copyfile(JS.with_name(dep), module.with_name(dep))
        env = dict(os.environ, RECOIL_MUTANT=str(module))
        subprocess.run(["node", "-e", "require(process.env.RECOIL_MUTANT)"], cwd=ROOT, env=env, check=True, timeout=15)
        run = subprocess.run(
            ["node", "--test", "--test-reporter=tap", str(TEST)],
            cwd=ROOT,
            env=env,
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            text=True,
            timeout=90,
        )
    output = run.stdout
    stats = {k: int(v) for k, v in re.findall(r"^# (tests|pass|fail|cancelled|skipped|todo) (\d+)$", output, re.M)}
    names, failures = [], set()
    for item in re.finditer(r"^(not )?ok \d+ - ([^\n]+)\n(.*?)(?=^(?:not )?ok |\Z)", output, re.M | re.S):
        failed, name, details = item.groups()
        names.append(name)
        if failed:
            if not re.search(r"""^  code: ['"]?ERR_ASSERTION['"]?$""", details, re.M):
                raise RuntimeError(f"{name} failed without an assertion\n{details[:1200]}")
            failures.add(name)
    expected = {
        "tests": 16,
        "pass": 16 - len(failures),
        "fail": len(failures),
        "cancelled": 0,
        "skipped": 0,
        "todo": 0,
    }
    if len(set(names)) != 16 or len(names) != 16 or stats != expected or run.returncode != int(bool(failures)):
        raise RuntimeError(f"Incomplete test inventory or abnormal exit\n{output[-1500:]}")
    return names, failures


def main() -> None:
    source = JS.read_bytes().decode("utf-8")
    baseline, failed = suite(source)
    if failed or not {edit[3] for edit in EDITS}.issubset(baseline):
        raise RuntimeError(f"Pristine failures or missing witness: {failed}, {baseline}")
    print(f"PASS pristine | {len(baseline)} behavioral tests | SHA-256 {hashlib.sha256(source.encode()).hexdigest()}")
    seen = set()
    for number, (label, old, new, witness) in enumerate(EDITS, 1):
        if old == new or source.count(old) != 1:
            raise RuntimeError(f"Expected a single source edit for {label}")
        mutant = source.replace(old, new, 1)
        digest = hashlib.sha256(mutant.encode()).hexdigest()
        if digest in seen:
            raise RuntimeError(f"Repeated mutant: {label}")
        seen.add(digest)
        names, failures = suite(mutant)
        if names != baseline or witness not in failures:
            raise RuntimeError(f"Survivor, missing witness or changed inventory: {label}, {witness}, {failures}")
        print(f"KILL M{number:02} {label} | {witness} | ERR_ASSERTION | SHA-256 {digest}")
    if len(seen) < 10:
        raise RuntimeError("Too few distinct edits")
    print(f"PASS {len(seen)}/{len(EDITS)} distinct mutants killed")


if __name__ == "__main__":
    main()
