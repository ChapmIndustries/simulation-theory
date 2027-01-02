"""NB differential. Execute this file for the full registered comparison and hashes."""

from __future__ import annotations

import hashlib
import json
import random
from collections import Counter
from collections.abc import Iterable, Iterator
from itertools import combinations_with_replacement
from pathlib import Path
from typing import NamedTuple

from experiments import rm43, rm44
from impl import bond_order_ref as ref
from simtheory.contracts.reactive_md import bond_order as bo, mixed

Q = 1 << 32
BOX = 20 * Q
DRAWS = 4096
SEED = 0x434D001B
REF_PIN = "0eadba92e953243d1d2142a6ac9cab176fb49b8ed0dd35cb5aa635c1a599893b"
ROOT = Path(__file__).resolve().parents[1]
Vec = tuple[int, int, int]
Vecs = tuple[Vec, ...]
Sites = tuple[int, ...]
Edges = tuple[tuple[int, int], ...]
Answer = tuple[int, Vecs, Edges]


class Case(NamedTuple):
    tag: str
    sp: Sites
    x: Vecs
    seed: int = 7
    temp: int = 2000
    ids: Sites | None = None
    box: int = BOX


def panel43() -> Iterator[Case]:
    for name, target in rm43.TARGETS.items():
        for tag, x in target.starts():
            yield Case(f"43/{name}/{tag}", target.species, x, box=rm43.BOX)


def panel44() -> Iterator[Case]:
    for name, molecule in {**rm44.PANEL, **rm44.CONTROLS}.items():
        for tag, x in molecule.starts():
            yield Case(f"44/{name}/{tag}", molecule.species, x, box=rm44.BOX)


def draws(count: int) -> Iterator[Case]:
    rng = random.Random(SEED)
    for i in range(count):
        # Three quarters guarantee all four species. Other draws include dimers.
        required = [0, 1, 2, 3] if i % 4 else []
        n = rng.randint(max(2, len(required)), 10)
        species = required + [rng.randrange(4) for _ in range(n - len(required))]
        rng.shuffle(species)
        box = (7, 13, 20, 27)[(i // 4) % 4] * Q
        span = (3 * Q // 4, Q, 3 * Q // 2, 2 * Q, 3 * Q)[i % 5]
        centre = 0 if i % 2 else box // 2
        positions: list[Vec] = []
        for _ in species:
            a, b, c = ((centre + rng.randint(-span, span)) % box for _ in range(3))
            positions.append((a, b, c))
        ids = tuple(rng.sample(range(100000), n)) if i % 3 else None
        yield Case(
            f"draw/{i}",
            tuple(species),
            tuple(positions),
            rng.getrandbits(56),
            (2000, 2500, 3000)[(i // 3) % 3],
            ids,
            box,
        )


def probes() -> Iterator[Case]:
    yield Case("empty", (), ())
    yield Case("isolated", (2,), ((0, 0, 0),), 2**64 - 1)
    # Test every type against the radial switches, contact, halo and zero.
    for i, j in combinations_with_replacement(range(4), 2):
        lo, hi = bo.PARAM[bo.KINDS[i][j]][3:]
        for t in (lo, hi, 252):
            for delta in (-1, 0, 1, 2):
                r = (t * Q + 50) // 100 + delta
                yield Case(f"edge/{i}{j}/{t}/{delta}", (i, j), ((0, 0, 0), (BOX - r, 0, 0)))
        yield Case(f"zero/{i}{j}", (i, j), ((0, 0, 0), (0, 0, 0)))
    # Directed examples exercise the basin, shared demand, occupancy and sheet barriers.
    motifs: tuple[tuple[str, Vecs], ...] = (
        ("COOH", ((0, 0, 0), (1176, 0, 0), (-805, 1070, 0), (-1520, 465, 90))),
        ("CCCH", ((0, 0, 0), (1310, 20, 0), (3100, 70, 0), (-1520, 10, 10))),
        ("NNCH", ((0, 0, 0), (1410, 0, 0), (3040, -270, 150), (-1150, 0, -110))),
        ("COHH", ((0, 0, 0), (1300, 0, 0), (1800, 820, 0), (1800, -820, 0))),
        ("NHHHH", ((0, 0, 0), (575, 575, 575), (575, -575, -575), (-575, 575, -575), (-575, -575, 575))),
        ("HOOH", ((-280, 930, 90), (0, 0, 0), (1410, 0, 0), (1840, 220, -790))),
        ("HHOH", ((-790, 0, 0), (0, 0, 0), (955, 41, 0), (1450, 790, 0))),
        ("NOO", ((-1750, 0, 0), (0, 0, 0), (1700, 0, 0))),
    )
    for name, points in motifs:
        x: Vecs = tuple((BOX // 2 + round_q(a), BOX // 2 + round_q(b), BOX // 2 + round_q(c)) for a, b, c in points)
        for nonce in range(24) if name == "NOO" else (7,):
            yield Case(f"motif/{name}/{nonce}", tuple(map("HONC".index, name)), x, nonce)


def round_q(a: int) -> int:
    # Integer milliangstrom inputs have no half ties after multiplication by Q.
    return (a * Q + 500) // 1000


def encoded(value: object) -> bytes:
    return (json.dumps(value, separators=(",", ":")) + "\n").encode("ascii")


def compare(label: str, cases: Iterable[Case], expected: int) -> None:
    digests = [hashlib.sha256() for _ in range(3)]
    mismatches: Counter[str] = Counter()
    examples: list[str] = []
    totals: Counter[str] = Counter()
    bad = 0
    for case in cases:
        tag, sp, x, seed, temp, ids, box = case
        digests[0].update(encoded(case))
        totals["cases"] += 1
        totals["components"] += 3 * len(sp)
        totals["all_four"] += int(len(set(sp)) == 4)
        graph = mixed.neighbours(box, x)
        other = ref.neighbours(box, x)
        sheets = mixed.marks(sp, seed, temp, ids)
        alt = ref.marks(sp, seed, temp, ids)
        active = {
            e: d for e, d in graph.items() if not ({sp[e[0]], sp[e[1]]} == {1, 2} and 6 in (sheets[e[0]], sheets[e[1]]))
        }
        totals["removed_NO"] += len(graph) - len(active)
        totals["seam"] += int(
            any(any(abs(a - b) > box // 2 for a, b in zip(x[i], x[j], strict=True)) for i, j in graph)
        )
        pair = bo.pairs(sp, active)
        independent = ref.pairs(sp, dict(active))
        prod = bo.evaluate(sp, graph, seed=seed, temperature=temp, ids=ids)
        clean = ref.evaluate(sp, other, seed=seed, temperature=temp, ids=ids)
        values: tuple[tuple[Answer, Answer], ...] = (
            ((pair.potential, pair.kick, pair.bonds), (prod.potential, prod.kick, prod.bonds)),
            ((independent.potential, independent.kick, independent.bonds), (clean.potential, clean.kick, clean.bonds)),
        )
        for h, answer in zip(digests[1:], values, strict=True):
            h.update(encoded((tag, *answer)))
        errors: list[str] = []
        if graph != other:
            errors.append("graph")
        if sheets != alt:
            errors.append("marks")
        for stage, a, b in zip(("pairs", "full"), *values, strict=True):
            for field, left, right in zip(("energy", "kick", "bonds"), a, b, strict=True):
                if left != right:
                    errors.append(f"{stage}.{field}")
            for energy, kick, _ in (a, b):
                assert type(energy) is int and len(kick) == len(sp)
                assert all(len(v) == 3 and all(type(k) is int for k in v) for v in kick)
                assert all(sum(v) == 0 for v in zip(*kick, strict=True)), tag
        if errors:
            bad += 1
            mismatches.update(errors)
            if len(examples) < 3:
                examples.append(f"{tag} {errors} {values!r}")
    print(label, dict(totals), "different cases", bad, "by field", dict(mismatches))
    for key, h in zip(("inputs", "production", "reference"), digests, strict=True):
        print(label, key, h.hexdigest())
    assert totals["cases"] == expected
    assert not bad, "\n".join(examples)
    assert digests[1].digest() == digests[2].digest()


def check_inputs() -> None:
    rm43.verify()
    rm44.verify()
    for path, pin in (
        (Path(ref.__file__), REF_PIN),
        (
            ROOT / "runs/2027-01-01_nb_REGISTRATION.md",
            "4b2f51e23ffe06f302b80a3d9605aa10d27ee475095b6f8c020a0056222c05a9",
        ),
    ):
        assert hashlib.sha256(path.read_bytes().replace(b"\r\n", b"\n")).hexdigest() == pin


def test_bond_order_differential() -> None:
    check_inputs()
    compare("RM43", panel43(), 50)
    compare("RM44", panel44(), 50)
    compare("random", draws(DRAWS), DRAWS)
    compare("supplement", probes(), 163)


if __name__ == "__main__":
    test_bond_order_differential()
