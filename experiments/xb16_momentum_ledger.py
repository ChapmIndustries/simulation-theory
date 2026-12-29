"""XB-16. Run 'replay DIRECTORY' then 'score DIRECTORY' with PYTHONPATH=src:.

Scratch files are disposable, locally generated crops of the original run.
The SHA checks detect accidental changes. Use only your own replay output.
"""

import argparse
import json
from collections.abc import Iterator
from fractions import Fraction as F
from hashlib import sha256
from pathlib import Path

import numpy as np

from simtheory import momentum_ledger as ml
from simtheory.contracts import free_recoil as law
from simtheory.recoil_transcript import record

RADII = (4, 6, 8, 10)
HALF = max(RADII) + 1
PINS = {
    "pulse4": "0e165f0e40a308c883a733ce67b45aaf912f69597a3a118c939d8f3b3bd1f617",
    "pulse8": "52294efd528e678f7baf5356da6c02fe65639faac79d66299b5499bdd4993c54",
    "neutral4": "388a417ede560bff5d19f7077d9935a5f3f859bb012e4446263ab1bbafce1ec0",
    "neutral8": "5c554d8ab72ee1b778646789d81806679f3287c49fb63109d08b3cb2ed78890a",
    "live4": "7e1508db414442bc3f9533a876e7c0353047bd74f71fd2cdbda76f8de2f54fb6",
    "live8": "e9295e2a5e876b57e23eb465e6f49f6ebfdcc71668de841be235cf14670d40e6",
    "frozen4": "9760b2ba25c313f181b0ba100010df435f5de861b4d010906fcc456806550c34",
    "frozen8": "36abf332eab699725c859f6235b8b29505b93ea4361580d20acda5905988eafa",
}


def encode(s: law.State) -> bytes:
    """Retain every field sample needed by the observer, without rescaling."""
    c = len(s.b) // 2
    a = slice(c - HALF, c + HALF + 1)
    values = [s.t, s.F]
    for v in (*s.P, *s.field_p):
        values.extend((v.numerator, v.denominator))
    values.extend(s.e[:, a, a].flat)
    values.extend(s.b[a, a].flat)
    for (k, x, y), n in sorted(s.j.items()):
        values.extend((k, x, y, n))
    return (" ".join(map(hex, values)) + "\n").encode("ascii")


def replay(folder: Path) -> None:
    folder.mkdir(parents=True, exist_ok=True)
    for tag, pin in PINS.items():
        mode, q = tag[:-1], int(tag[-1])
        s = law.start(q, mode)
        digest, cache = sha256(), sha256()
        heights: list[int] = []
        with (folder / tag).open("xb") as out:
            for t in range(law.END[mode] + 1):
                if t:
                    s = law.step(s)
                    record(digest, s)
                    if mode == "pulse" or t in (2, 3, 216) or t >= 217:
                        law.audit(s)
                        heights.append(t)
                    if t % 54 == 0:
                        print(tag, t, "bits", s.F.bit_length(), flush=True)
                row = encode(s)
                cache.update(row)
                out.write(row)
        law.check(digest.hexdigest() == pin, tag + " transcript")
        print(tag, "audits", heights, "transcript", pin, "crop", cache.hexdigest(), flush=True)
        (folder / (tag + ".sha256")).write_text(cache.hexdigest() + "\n", encoding="ascii")


TARGETS = {
    4: ("0.0055446924", "0.0034909443", "0.0033173486", "-0.0033951235"),
    8: ("0.0057632938", "0.0033186849", "0.0033507306", "-0.0034202812"),
}
COLD = (F(660, 3631696), F(1331, 3631696))
WITNESS = (F(539, 7263392), F(-5929, 7263392))
PULSE = (F(11, 16*122**2), F(-11, 16*122**2))


def frames(folder: Path, tag: str) -> Iterator[ml.Frame]:
    digest = sha256()
    n = 2 * HALF + 1
    count = 0
    with (folder / tag).open("rb") as fh:
        for row in fh:
            digest.update(row)
            a = [int(v, 16) for v in row.split()]
            law.check(a[0] == count, "height")
            count += 1
            p = F(a[2], a[3]), F(a[4], a[5])
            pf = F(a[6], a[7]), F(a[8], a[9])
            offset = 10 + 3*n*n
            mesh = np.array(a[10:offset], dtype=object).reshape((3, n, n))
            j = np.zeros_like(mesh[:2])
            for start in range(offset, len(a), 4):
                k, x, y, amount = a[start:start+4]
                law.check(k in (0, 1) and max(abs(x), abs(y)) <= 2, "source radius")
                j[k, HALF+y, HALF+x] = amount
            yield ml.Frame(a[0], a[1], p, pf, mesh[:2], mesh[2], j)
    law.check(count == law.END[tag[:-1]] + 1, "incomplete " + tag)
    law.check(digest.hexdigest() == (folder / (tag + ".sha256")).read_text().strip(), "changed " + tag)


def size(v: law.Vec) -> F:
    return max(map(abs, v))


def display(v: law.Vec) -> list[str]:
    # Binary conversion is for printing only, never for a comparison.
    return [format(float(x), ".12g") for x in v]


def score(folder: Path) -> bool:
    misses: dict[str, list[str]] = {"1": [], "2": [], "3": [], "4": []}
    fronts: dict[int, law.Vec] = {}
    ledger = sha256()
    ticks = cases = 0
    for tag in PINS:
        mode, q = tag[:-1], int(tag[-1])
        seq = frames(folder, tag)
        old = next(seq)
        total = dict.fromkeys(RADII, law.ZERO)
        first: dict[int, int] = {}
        nonzero = dict.fromkeys(RADII, 0)
        rel = law.RELEASE[mode]
        for new in seq:
            t = new.t
            ticks += 1
            witness = ml.pivot_gradient(new)

            def gate(group: int, ok: bool, label: str, *, height: int = t, row: str = tag) -> None:
                if not ok:
                    misses[str(group)].append(f"{row}/{height}/{label}")

            gate(1, ml.add(new.P, new.field_p) == law.ZERO, "whole")
            if t == 2 and mode != "neutral":
                gate(3, witness == WITNESS and sum(new.field_p) == F(1991, 3631696), "cold")
            if t >= rel:
                gate(3, not ml.charge(new.e)[1:-1, 1:-1].any() and witness == law.ZERO
                     and new.P != law.ZERO and new.field_p != law.ZERO, "release")
                if mode == "pulse":
                    gate(3, new.P == PULSE, "pulse")
                if t > rel:
                    gate(3, new.P == old.P and not new.j.any(), "coast")
            if mode == "live" and t == 216:
                gate(4, F("0.00001") <= size(witness) <= F("0.02"), "pivot")
            if mode == "live" and t == 221:
                gate(4, F("0.0050") <= size(new.P) <= F("0.0055"), "recoil")

            show = (mode == "live" and t in (2, 216, 217, 221) or mode == "pulse" and t in (3, 16)
                    or mode == "frozen" and t == 216)
            if show:
                print(tag, t, "P", display(new.P), "pivot", display(witness))
            for d in ml.observe(old, new, RADII):
                cases += 1
                r = d.radius
                total[r] = ml.add(total[r], d.flux)
                checks = (d.kick_error, d.field_error, d.remainder, d.routing,
                          ml.sub(ml.add(new.P, d.inside), total[r]))
                for name, value in zip(("kick", "mesh", "balance", "routing", "integral"), checks, strict=True):
                    gate(1, value == law.ZERO, f"R{r}/{name}")
                vectors = (d.inside, d.change, d.kick, d.electric_force, d.magnetic_force,
                           d.electric_flux, d.magnetic_flux, d.routing, total[r], witness)
                terms = [hex(n) for pair in vectors for v in pair for n in (v.numerator, v.denominator)]
                ledger.update((f"{tag} {t} {r} " + " ".join(terms) + "\n").encode("ascii"))
                if mode == "neutral":
                    gate(1, all(v == law.ZERO for v in vectors), f"R{r}/neutral")
                if d.flux != law.ZERO:
                    nonzero[r] += 1
                    if r not in first:
                        first[r] = t
                        scaled = 16**r * size(d.flux)
                        print(tag, "front", r, t, display(d.flux), "scaled", f"{float(scaled):.12g}")
                        gate(2, t == r+2, f"R{r}/arrival")
                        gate(2, F("0.0001") <= scaled <= F("0.1"), f"R{r}/scale")
                        gate(2, fronts.setdefault(r, d.flux) == d.flux, f"R{r}/common")
                if t == 2 and mode != "neutral":
                    gate(3, d.inside == COLD, f"R{r}/inside")
                if mode == "live" and t == 216:
                    for label, v in (("inside", d.inside), ("integral", total[r])):
                        gate(4, F("0.0003") <= size(v) <= F("0.02"), f"R{r}/{label}")
                    for label, v in (("electric", d.electric_flux), ("magnetic", d.magnetic_flux)):
                        gate(4, F("0.000001") <= size(v) <= F("0.01"), f"R{r}/{label}")
                    if r == 8:
                        gate(4, all(abs(v - F(w)) <= F("0.00000001") for v, w in
                                    zip((*d.inside, *total[r]), TARGETS[q], strict=True)), "cut8")
                if mode == "live" and t == 221:
                    gate(4, d.inside != law.ZERO and new.field_p != d.inside, f"R{r}/wave")
                if show:
                    if r == 4:
                        print("forces E B", display(d.electric_force), display(d.magnetic_force))
                    print(r, "inside", display(d.inside), "cum", display(total[r]),
                          "E", display(d.electric_flux), "B", display(d.magnetic_flux))
            old = new
        if mode != "neutral" and set(first) != set(RADII):
            misses["2"].append(tag + "/missing front")
        print(tag, "nonzero flux counts", nonzero, flush=True)
    law.check(ticks == 1338 and cases == 5352, "coverage")
    print("ticks", ticks, "box steps", cases, "ledger", ledger.hexdigest())
    print("history misses", json.dumps(misses, sort_keys=True))
    return not any(misses.values())


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("action", choices=("replay", "score"))
    parser.add_argument("directory", type=Path)
    args = parser.parse_args()
    if args.action == "replay":
        replay(args.directory)
    elif not score(args.directory):
        raise SystemExit(1)


if __name__ == "__main__":
    main()
