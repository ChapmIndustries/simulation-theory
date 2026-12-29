"""SC differential audit. Run once per case from the repository root with PYTHONPATH=src:."""

from __future__ import annotations

import argparse
from fractions import Fraction
from hashlib import sha256
from pathlib import Path

from impl import heat_bath2_ref as bath
from impl import reactive_md_v06_ref as md
from simtheory import chem_resolution, mixture_shell
from simtheory.contracts import heat_bath as live
from simtheory.contracts import reactive_bend as bend
from simtheory.contracts.reactive_md import SYNCHRONIZED as boundary
from simtheory.contracts.reactive_md import ADAPTIVE as adaptive
from simtheory.contracts.reactive_md.blocks import Boundary

PINS = {
    "runs/2026-12-29_sc_clean_room_REGISTRATION.md": "7a90c2d8f9852f77769d6eabb9131acc8cee9c8ebd48f6cfa93d33d063c46406",
    "runs/2026-12-29_rm7_REGISTRATION.md": "26d8f7ed2978d358a92d5d95a629f6d8b1fe0d1db9489ce11c63a950a4caadaf",
    "runs/2026-12-29_reactive_md_rm8_REGISTRATION.md": "93e093f4e5a9ee9199687f68f4b72be7a3303208fbfcad1d0f2efd228dfcfdff",
    "impl/heat_bath2_ref.py": "30f21f45a5a9f63b572ee1af643053984784493778dc575e30c30e42b9eb9586",
    "impl/reactive_md_v06_ref.py": "8da3454e760693cfb3f6c50e17c7d93b10dd163d6fe9dd337f3d1d3fc640b5f8",
}
# These published projections are checked only after producing the stream.
HISTORY = {
    "H0": (
        "9f442cd5a81fdf0fb503a72a6d1c8185bde1bcbe365ff0b067341455151200d4",
        "f2434e962df04911fc2f0f744e05f498545b0adef62d178d520c7228d75b2698",
    ),
    "H5": (
        "3f1d46f6fad7ae2bc180337e4845b1fbd979fbaf38d409e2c5569dfa66f959db",
        "6747ca2f7ef125b0593e1af5e8a6cea6d2bf2efc56250b47304440eeb694cfbe",
    ),
    "H11": (
        "29f8c9524253dbf6623518ffa71748cb74b21183140a609a3e09690e51239cb4",
        "f742a735bb9e053996a6932f98afef054ad4961ae9ba812fb0d7c265172c52a1",
    ),
    "water": (
        "a81dae1a1a99f8a151bcb96d49941500c6537a8fbbaab95fcb86cd7543875f54",
        "62461863c22654dcb76f3b8e67ed09e9decc141e212eae20f8c60ba73a946c12",
    ),
}
IGNITION = "ad688f9bd5cc48d33325cb6ae5c1e070d2937e868e2e636cb56d706e30b3382b"
SWITCH = "9c2bc3db75bc6c07cc6e7723a81df10989ab74fb34f808c22eefd7e6f0eefbe2"
COMMON = "04a010bbfebc9a2121f1778b0be8b9bd829dc47ec6be20c66f29cc74ce502c45"


def frame(s: bend.State) -> bath.Frame:
    return bath.Frame(s.box, s.tick, s.species, s.x, s.p)


def at_limit(peak: int) -> bool:
    return 100 * peak <= 96 * (4 * bath.B * bath.U)


def rm7(key: int) -> bool:
    ignition = mixture_shell.genesis()
    start = bath.Ledger(frame(ignition), bath.Law(seed=key))
    ref = bath.trajectory(start, 4160)
    repo = live.trajectory(live.Ledger(ignition, live.ScheduledLaw(seed=key)), 4160)
    gas, ledger = (sha256(), sha256()), (sha256(), sha256())
    peak = failure = mismatches = 0
    for t in range(4161):
        a = next(ref) if t else start
        b, _, _ = next(repo)
        roots = a.gas.root(), b.gas.root().hex()
        ledgers = a.root(), b.root().hex()
        law = b.law
        fields = (
            isinstance(law, live.ScheduledLaw)
            and a.gas == frame(b.gas)
            and a.gas.tick == t
            and a.law.words() == (law.seed, law.delay, law.period, law.hot, law.cold, law.ramp)
            and (a.heat, a.defect, a.recoil, a.hits) == (b.heat, b.defect, b.recoil, b.hits)
        )
        if not fields or roots[0] != roots[1] or ledgers[0] != ledgers[1]:
            mismatches += 1
            print("DIFF", key, t, "fields_equal", fields, "gas", *roots, "ledger", *ledgers, flush=True)
        for side in (0, 1):
            gas[side].update(bytes.fromhex(roots[side]))
            ledger[side].update(bytes.fromhex(ledgers[side]))
        peak = max(peak, abs(a.defect))
        if not t:
            failure += int(roots[0] != IGNITION)
            print(key, "gas0", roots[0], "ledger0", ledgers[0], flush=True)
        if t <= 4096 and (a.hits or a.heat or a.recoil != bath.ZERO):
            failure += 1
        if t in (4096, 4160):
            if t == 4096:
                failure += int(roots[0] != SWITCH or gas[0].hexdigest() != COMMON)
            else:
                failure += int(a.hits == 0)
            print(
                key,
                "t",
                t,
                "diff_to_date",
                mismatches,
                "hits",
                a.hits,
                "heat",
                a.heat,
                "recoil",
                a.recoil,
                "D",
                a.defect,
                "peak_abs_D",
                peak,
                "prefix_screen",
                at_limit(peak),
            )
            print("gas", roots[0], "ledger", ledgers[0])
            for side in (0, 1):
                print(
                    ("ref", "repo")[side],
                    "gas_stream",
                    gas[side].hexdigest(),
                    "ledger_stream",
                    ledger[side].hexdigest(),
                    flush=True,
                )
    if next(ref, None) is not None or next(repo, None) is not None:
        raise RuntimeError("unexpected extra RM-7 row")
    print("RM7", key, "genesis+children", 4161, "mismatched_rows", mismatches, "failed_controls", failure)
    return not (mismatches or failure)


def same(a: md.State, b: Boundary) -> bool:
    return a.frame == frame(b.cycle.frame) and b.cycle.n == 8 and (a.reference, a.band) == (b.reference, b.band)


def rm8(case: str) -> bool:
    cycle = chem_resolution.genesis(case, 8)
    band = Fraction(1, 100000 if case == "water" else 10)
    a = md.State.genesis(frame(cycle.frame), band)
    b = boundary.State.genesis(cycle, band)
    states, postings = (sha256(), sha256()), (sha256(), sha256())
    errors = inverse_errors = free = 0
    print(case, "genesis", a.root(), b.root(), flush=True)
    if not same(a, b) or a.root() != b.root():
        print("DIFF", case, 0, "genesis", a.root(), b.root())
        errors += 1
    for block in range(1, 65537):
        x = md.audit_block(a)
        y = adaptive.audit_block(b, fast=False)
        if block <= 16:
            if md.undo(x) != a or adaptive.undo(y) != b:
                inverse_errors += 1
                print("UNDO", case, block)
        a, b = x.child, y.state
        physical = a.root(), b.root()
        posted = x.root(), y.root()
        fields = (
            same(a, b),
            x.parent_root == y.parent,
            x.counts == y.counts,
            x.energies == y.energies,
            x.bounds == y.bounds,
        )
        if physical[0] != physical[1] or posted[0] != posted[1] or not all(fields):
            errors += 1
            print(
                "DIFF",
                case,
                block,
                "state,parent,counts,A,H",
                fields,
                "states",
                *physical,
                "postings",
                *posted,
                flush=True,
            )
        free += x.counts.count(1)
        for side, counts in enumerate((x.counts, y.counts)):
            states[side].update(bytes.fromhex(physical[side]))
            postings[side].update(bytes(counts))
            postings[side].update(bytes.fromhex(posted[side]))
        if block % 16384 == 0:
            print(
                case,
                "block",
                block,
                "end_tick",
                a.frame.tick,
                "state",
                physical[0],
                "receipt",
                posted[0],
                "diff_to_date",
                errors,
                flush=True,
            )
    historical = True
    for side in (0, 1):
        hashes = (states[side].hexdigest(), postings[side].hexdigest())
        print(
            ("ref", "repo")[side],
            "state_stream",
            hashes[0],
            "schedule_posting_stream",
            hashes[1],
            "published",
            hashes == HISTORY[case],
        )
        historical &= hashes == HISTORY[case]
    print(
        "RM8", case, "blocks", 65536, "free_atom_blocks", free, "mismatched_rows", errors, "undo_errors", inverse_errors
    )
    return historical and not (errors or inverse_errors)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("case", choices=["291207", "291208", *HISTORY])
    case = parser.parse_args().case
    for path, expected in PINS.items():
        if sha256(Path(path).read_bytes()).hexdigest() != expected:
            raise RuntimeError(f"seal mismatch {path}")
    ok = rm8(case) if case in HISTORY else rm7(int(case))
    print(case, "PASS" if ok else "FAIL")
    raise SystemExit(0 if ok else 1)


if __name__ == "__main__":
    main()
