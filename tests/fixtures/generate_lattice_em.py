"""Build lattice_em.json with the scalar Python contract. Use --check for read-only CI."""

import argparse
import hashlib
import json
import sys
from pathlib import Path
from random import Random

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / "src"))
from simtheory.contracts import lattice_em as em

OUT = HERE / "lattice_em.json"
SEED = 0x584320261225
SHAPES = ((3, 3), (3, 4), (4, 3), (4, 5), (5, 4), (5, 3))
MODES = ("drift", "plasma", "sheet")
PLANES = ("ex", "ey", "bz", "pos", "neg", "px", "py")
WIDE = (1 << 53) + 1


def initial(i: int, mode: str, rng: Random) -> em.EMState:
    w, h = SHAPES[i % len(SHAPES)]
    drift = mode == "drift"
    s = em.EMState.vacuum(w, h, em.RULESET_LATTICE_EM_V0 if drift else em.RULESET_PLASMA)
    limit = 1 << (63 if drift else 64)
    s.tick = (0, WIDE, limit - 6)[(i // len(SHAPES)) % 3]

    def grid(values):
        return [[rng.choice(values) for _ in range(w)] for _ in range(h)]

    s.ex, s.ey, s.bz = grid(range(-4, 5)), grid(range(-4, 5)), grid(range(-9, 10))
    if i % 4 == 0:
        s.bz[-1][-1] = (-1) ** (i // 4) * WIDE
    if drift:
        s.pos, s.neg = grid(range(5)), grid(range(5))
    else:
        m = em.MASS
        s.pos = grid((0, 1, m // 4, m // 2, m // 2 + 1, m - 1, m))
        s.neg = grid(range(9))
        for axis, momentum in enumerate((s.px, s.py)):
            for y in range(h):
                for x in range(w):
                    if s.link_densities(x, y)[axis]:
                        momentum[y][x] = rng.randint(-13, 13)
    return s


def frame(s: em.EMState) -> dict:
    # One decimal string per plane, x fastest. JSON numbers would round wide integers in JS.
    fields = {key: " ".join(str(v) for row in getattr(s, key) for v in row) for key in PLANES}
    return {"tick": str(s.tick), "root": s.state_root().hex(), **fields}


def trajectory(i: int, m: int) -> dict:
    rng = Random(SEED + 3 * i + m)
    mode = MODES[m]
    s = initial(i, mode, rng)
    drives: list[em.SheetDrive | None] = [None] * 5
    if mode == "sheet":
        a, b, c = rng.randint(1, 17), rng.randint(1, 17), rng.randrange(s.width)
        drives = [em.SheetDrive(0, a), em.SheetDrive(s.width - 1, -b), None,
                  em.SheetDrive(c, 0), em.SheetDrive(c, (-1) ** i * WIDE)]
    counts, residuals = s.token_totals(), s.gauss_residuals()
    frames = [frame(s)]
    for sheet in drives:
        s = s.step(sheet=sheet)
        if s.token_totals() != counts or s.gauss_residuals() != residuals:
            raise ValueError(f"{mode} {i} tick {s.tick} failed a Python conservation check")
        frames.append(frame(s))
    return {
        "mode": mode, "width": s.width, "height": s.height, "ruleset": s.ruleset,
        "sheets": [None if d is None else [d.column, str(d.increment)] for d in drives],
        "frames": frames,
    }


def build() -> bytes:
    cases = [trajectory(i, m) for i in range(72) for m in range(3)]
    if len({c["frames"][0]["root"] for c in cases}) != 216:
        raise ValueError("duplicate initial roots")
    # One trajectory per line for readable diffs. Pin LF even on Windows.
    rows = ",\n".join(json.dumps(c, separators=(",", ":")) for c in cases)
    return ('{"seed":"' + hex(SEED) + '","cases":[\n' + rows + '\n]}\n').encode("ascii")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="fail on any fixture drift, without writing")
    args = parser.parse_args()
    data = build()
    if args.check:
        if not OUT.is_file() or OUT.read_bytes() != data:
            sys.exit(f"Missing or stale {OUT.name}. Review Python changes and rerun {Path(__file__).name}.")
    else:
        OUT.write_bytes(data)
    print(f"{OUT.name}  {len(data)} bytes  SHA-256 {hashlib.sha256(data).hexdigest()}")
