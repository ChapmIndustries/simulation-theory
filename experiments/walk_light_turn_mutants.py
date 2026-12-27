"""DD. Reject distinct single changes using the short numerical checks from the Node suite."""

import hashlib
import json
import subprocess
from pathlib import Path
from tempfile import TemporaryDirectory

ROOT = Path(__file__).resolve().parents[1]
JS = ROOT / "viewer/walk_light_turn.js"
TEST = ROOT / "tests/walk_light_turn.test.js"
NAMES = (
    "injection",
    "kick",
    "arrivals",
    "current",
    "faraday",
    "ampere",
    "projection",
    "selection",
    "verdict",
    "difference",
    "clock",
)
EDITS = (
    ("mirror swapped", 'tag === "NE" ? 1 : -1', 'tag === "NE" ? -1 : 1', "injection"),
    ("forward dual", "p[add(r,-sign)]", "p[add(r,sign)]", "injection"),
    ("north carrier", "[1n,0n],[0n,-1n],[1n,0n]", "[1n,0n],[0n,1n],[1n,0n]", "injection"),
    ("lost kick memory", "mix(old.v[r],old.e[r]", "mix([0n,0n],old.e[r]", "kick"),
    ("reverse kick", "old.e[r],-gain", "old.e[r],gain", "kick"),
    ("kick while off", "? 0n : 355n", "? 355n : 355n", "kick"),
    ("phase bin scale", "1808n*old.B", "904n*old.B", "arrivals"),
    ("east link head", "links[left][0]", "links[r][0]", "arrivals"),
    ("north carrier sign", "plusI(mul(mix(c", "minusI(mul(mix(c", "arrivals"),
    ("north coin", "c[0],c[1],-1n", "c[0],c[1],1n", "arrivals"),
    ("west phase", "bar(links[r][0])", "links[r][0]", "arrivals"),
    ("south phase", "bar(links[r][1])", "links[r][1]", "arrivals"),
    ("north sender", "c = old.psi[down]", "c = old.psi[up]", "arrivals"),
    ("east arrival site", "norm(psi[right][0])", "norm(psi[r][0])", "current"),
    ("north arrival site", "norm(psi[up][1])", "norm(psi[r][1])", "current"),
    ("halve charge", "unit = 1n << 38n", "unit = 1n << 37n", "current"),
    ("flip curl", "- (f/4n)*curl", "+ (f/4n)*curl", "faraday"),
    ("omit magnetic memory", "f*old.b[r]", "0n*old.b[r]", "faraday"),
    ("one x step in r", "add(r,2),add(r,sign)", "add(r,1),add(r,sign)", "faraday"),
    ("wrong y neighbor", "old.e[up][0]", "old.e[right][0]", "faraday"),
    ("reconnect feedback", 'mode === "feedback-off"', 'mode === "phase-off"', "ampere"),
    ("reverse current", "b[r] - b[down] - x", "b[r] - b[down] + x", "ampere"),
    ("stale magnetic field", "b[left] - b[r]", "old.b[left] - old.b[r]", "ampere"),
    ("halve projection", "B0) << 24n", "B0) << 23n", "projection"),
    ("omit y projection", "+ w[r][1]*e[r][1]", "+ 0n", "projection"),
    ("first direction only", "c.tag === tag && c.mode", "c.mode", "selection"),
    ("first mode only", "c.tag === tag && c.mode === mode", "c.tag === tag", "selection"),
    ("reverse winner", "ne > se", "ne < se", "verdict"),
    ("break tie", 'ne === se ? "tie"', 'ne === se ? "NE"', "verdict"),
    ("use pole prediction", "? data.measured", "? data.predicted", "difference"),
    (
        "subtract printed rates",
        "? data.measured",
        '? (Number(select(data,"SE",mode).rate)-Number(select(data,"NE",mode).rate)).toFixed(9)',
        "difference",
    ),
    ("skip first tick", "Number(rate)*t", "Number(rate)*(t+1)", "clock"),
    ("half a turn", "angle:360*cycles", "angle:180*cycles", "clock"),
    ("radians as cycles", "t/(2*Math.PI)", "t", "clock"),
)


def check(source: str, witness: str | None = None) -> None:
    """Demand all green on clean code and exactly the named failed assertion on each mutant."""
    with TemporaryDirectory(prefix="dd-turn-") as tmp:
        target = Path(tmp).resolve() / JS.name
        target.write_bytes(source.encode())
        helper = JS.with_name("walk_waves_lab.js")
        target.with_name(helper.name).write_bytes(helper.read_bytes())
        args = ["node", str(TEST), "--witnesses", str(target)]
        if witness is not None:
            args.append(witness)
        result = subprocess.run(args, check=True, stdout=subprocess.PIPE, cwd=ROOT, timeout=60)
    rows = json.loads(result.stdout)
    expected = [[name, "PASS"] for name in NAMES] if witness is None else [[witness, "ERR_ASSERTION"]]
    if rows != expected:
        raise RuntimeError(f"Expected {expected!r}, received {rows!r}")


def main() -> None:
    clean = JS.read_text(encoding="utf-8")
    check(clean)
    print(f"PASS pristine {len(NAMES)} numerical checks")
    seen = set()
    for i, (name, before, after, witness) in enumerate(EDITS, 1):
        if clean.count(before) != 1 or before == after or witness not in NAMES:
            raise RuntimeError(f"Bad change or unknown check for {name}")
        mutant = clean.replace(before, after, 1)
        digest = hashlib.sha256(mutant.encode()).hexdigest()
        if digest in seen:
            raise RuntimeError(f"Duplicate change for {name}")
        seen.add(digest)
        check(mutant, witness)
        print(f"KILL M{i:02} {name} | {witness} | ERR_ASSERTION | SHA-256 {digest}")
    if len(seen) < 12:
        raise RuntimeError("Fewer than 12 distinct mutants")
    print(f"PASS {len(seen)}/{len(EDITS)} distinct JS mutants killed by assertion")


if __name__ == "__main__":
    main()
