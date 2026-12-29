"""Rebuild the two RM-9 movie event ledgers and their cadence sensitivity audit."""

from __future__ import annotations

import json
from collections import Counter
from hashlib import sha256
from pathlib import Path
from typing import Any

from simtheory import water_census as wc
from simtheory.bond_events import Event, Graph, classify, edges_text

PREFIX = "runs/2026-12-29_rm9_"
RECEIPT = "0a4fa5bc5b60e15b5c886f977e3117fa193b5ce8e1a8526686669cb264114138"
END = 655360
HOLD = 28672
TICK_PS = 0.0795352008653 / 1000  # RM-9 reported calibration. Presentation only.
WINDOWS = {"all": END, "hold": END - HOLD, "overview": END}
Key = tuple[str, str]
Rates = dict[tuple[str, str], Counter[Key]]
Record = dict[str, Any]


def _read(name: str, digest: str) -> Record:
    data = Path(f"{PREFIX}{name}.json").read_bytes()
    if sha256(data).hexdigest() != digest:
        raise ValueError(f"bad input digest {name}")
    return json.loads(data)


def _validate(doc: Record, receipt: Record) -> None:
    wc.validate_movie(doc)
    sp = tuple(doc["species"])
    trace = sha256()
    for frame, record in zip(doc["overview"], receipt["checkpoints"], strict=True):
        counts, _, _ = wc.census(sp, tuple(map(tuple, frame["bonds"])))
        trace.update(bytes.fromhex(record["ledger_root"]))
        if (
            (frame["t"], frame["root"], counts) != (record["tick"], record["gas_root"], tuple(record["counts"]))
            or record["final"] + record["heat"] + record["defect"] != receipt["initial"]
            or any(p + q for p, q in zip(record["momentum"], record["recoil"], strict=True))
        ):
            raise ValueError("checkpoint mismatch")
    if doc["overview"][-1]["t"] != END or trace.hexdigest() != receipt["checkpoint_trace"]:
        raise ValueError("incomplete movie or checkpoint digest mismatch")


def _line(*fields: object) -> str:
    return "\t".join(map(str, fields))


def _balance(old: Graph, new: Graph, before: wc.Counts, after: wc.Counts, edits: list[Event]) -> None:
    removed = [e for event in edits for e in event.lost]
    added = [e for event in edits for e in event.made]
    ids = [i for event in edits for i in event.ids]
    if (
        sorted(removed) != sorted(set(old) - set(new))
        or sorted(added) != sorted(set(new) - set(old))
        or len(set(ids)) != len(ids)
        or any(v + sum(event.delta[k] for event in edits) != after[k] for k, v in enumerate(before))
    ):
        raise ArithmeticError("incomplete event partition")


def _movie(side: str, receipt: Record, rates: Rates, snapshots: list[str], events: list[str]) -> None:
    doc = _read(side, receipt["movie_sha256"])
    _validate(doc, receipt)
    sp = tuple(doc["species"])
    overview = {f["t"]: f for f in doc["overview"]}
    detail = {f["t"]: f for f in doc["detail"]}
    timeline = sorted((overview | detail).items())
    old: Graph = ()
    last_overview: Graph = ()
    previous: wc.Counts = ()
    start = -1
    lost = made = changing = 0
    for t, frame in timeline:
        source = ("O" if t in overview else "") + ("D" if t in detail else "")
        bonds = tuple((i, j) for i, j in frame["bonds"])
        counts, _, other = wc.census(sp, bonds)
        residual = ",".join(f"{key}={n}" for key, n in sorted(other.items())) or "."
        snapshots.append(_line(side, t, source, *counts, residual))
        if t in overview:
            if t:
                rates[side, "overview"].update((e.kind, e.reaction) for e in classify(sp, last_overview, bonds))
            last_overview = bonds
        if t:
            changes = classify(sp, old, bonds)
            _balance(old, bonds, previous, counts, changes)
            changing += bool(changes)
            for e in changes:
                lost += len(e.lost)
                made += len(e.made)
                rates[side, "all"][e.kind, e.reaction] += 1
                if start >= HOLD:
                    rates[side, "hold"][e.kind, e.reaction] += 1
                ids = ",".join(map(str, e.ids))
                events.append(_line(side, start, t, ids, edges_text(e.lost), edges_text(e.made), e.kind, e.reaction))
        old, previous, start = bonds, counts, t
    print(side, "frames", len(timeline), "changed intervals", changing, "lost", lost, "made", made)


def _table(rates: Rates) -> list[str]:
    rows = [
        _line("kind", "equation", *(tag for side, w in rates for tag in (side + "_" + w, side + "_" + w + "_per_ps")))
    ]
    channels = {key for counts in rates.values() for key in counts}
    for side, w in rates:
        counts = rates[side, w]
        kinds: Counter[str] = Counter()
        for (kind, _), n in counts.items():
            kinds[kind] += n
        print(side, w, counts.total(), f"{counts.total() / (TICK_PS * WINDOWS[w]):.6f}/ps", sorted(kinds.items()))
    for key in [("*", "*"), *sorted(channels)]:
        cells: list[str] = []
        for (_side, w), counts in rates.items():
            n = counts.total() if key[0] == "*" else counts[key]
            cells.extend([str(n), f"{n / (TICK_PS * WINDOWS[w]):.6f}" if n else "0"])
        rows.append(_line(*key, *cells))
    return rows


def main() -> None:
    records = _read("receipts", RECEIPT)
    if tuple(records["labels"]) != wc.LABELS:
        raise ValueError("bad census labels")
    rates: Rates = {(side, w): Counter() for w in WINDOWS for side in "RP"}
    census = [_line("side", "tick", "source", *wc.LABELS, "other_components")]
    events = [_line("side", "t0", "t1", "ids", "lost", "made", "kind", "equation")]
    for side in "RP":
        _movie(side, records[side], rates, census, events)
    for name, rows in (("census", census), ("events", events), ("rates", _table(rates))):
        data = ("\n".join(rows) + "\n").encode("ascii")
        path = Path(f"{PREFIX}{name}.tsv")
        path.write_bytes(data)
        print(path, len(rows) - 1, len(data), sha256(data).hexdigest())


if __name__ == "__main__":
    main()
