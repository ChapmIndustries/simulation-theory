"""Exact initial states and backwards-compatible trajectory tables."""

import base64
import csv
import hashlib
import json
from dataclasses import replace
from itertools import groupby
from pathlib import Path

import pytest

from experiments import reactive_md_rm15 as rm
from experiments import rm15_score
from simtheory.contracts.reactive_bend import State


def test_initial_state() -> None:
    frame = State(17592186044416, (0, 1), ((1, 2, 3), (4, 5, 6)), ((0, -9, 8), (0, 9, -8)))
    raw = b"[8,17592186044416,0,[0,1],[[1,2,3],[4,5,6]],[[0,-9,8],[0,9,-8]]]\n"
    digest, text = rm.initial_state(frame)
    assert digest == hashlib.sha256(raw).hexdigest()
    assert (text + "\n").encode("ascii") == raw
    for other in (
        replace(frame, box=frame.box + 2),
        replace(frame, tick=1),
        replace(frame, species=frame.species[::-1]),
        replace(frame, x=frame.x[::-1]),
        replace(frame, p=((1, -9, 8), (-1, 9, -8))),
    ):
        assert rm.initial_state(other)[0] != digest


def test_starts_only(tmp_path: Path) -> None:
    plan, out = tmp_path / "plan", tmp_path / "out"
    plan.write_text("89 3 1000 15 1 1\n6 0 1000 0 1 1\n")
    rm.starts_only(plan, out)
    with out.open() as f:
        rows = list(csv.DictReader(f, delimiter="\t"))
    assert [r["law"] for r in rows] == ["6", "8", "9"]
    assert rows[0]["start_sha256"] == "0a56813c6b987412d48bd87a698efff237320a8c36245259534bc49deab8bf78"
    assert rows[1]["start_sha256"] == rows[2]["start_sha256"]
    for row in rows:
        state, b, e = rm.launch(*(int(row[k]) for k in rm.RAW[:4]))
        assert [str(b), str(e)] == [row["b"], row["E"]]
        assert json.loads(row["start_json"]) == [
            8,
            state.box,
            0,
            list(state.species),
            list(map(list, state.x)),
            list(map(list, state.p)),
        ]
        assert hashlib.sha256((row["start_json"] + "\n").encode("ascii")).hexdigest() == row["start_sha256"]
    plan.write_text("89 1 1000 0 1 1\n9 1 1000 0 1 1\n")
    with pytest.raises(ValueError, match="duplicate"):
        rm.starts_only(plan, tmp_path / "dup")


def test_raw_and_digest_columns(tmp_path: Path) -> None:
    pytest.importorskip("experiments._qct")
    plan, plain, tagged = (tmp_path / name for name in ("plan", "plain", "tagged"))
    plan.write_text("89 2 1500 9 1 1\n910 1 1500 0 1 1\n")
    rm.campaign(plan, plain, 1)
    rm.campaign(plan, tagged, 1, start_digest=True)
    original = tagged.read_bytes()
    assert b"".join(line.rsplit(b"\t", 1)[0] + b"\n" for line in original.splitlines()) == plain.read_bytes()
    assert rm15_score.read(plain, plan) == rm15_score.read(tagged, plan)
    for row in list(csv.reader(original.decode().splitlines(), delimiter="\t"))[1:]:
        state = rm.launch(*map(int, row[:4]))[0]
        assert row[-1] == rm.initial_state(state)[0]
    rm.campaign(plan, tagged, 1, resume=True, start_digest=True)
    assert tagged.read_bytes() == original
    with pytest.raises(ValueError, match="header"):
        rm.campaign(plan, tagged, 1, resume=True)
    first = original.splitlines()[1].split(b"\t")[-1]
    tagged.write_bytes(original.replace(first, b"0" * 64, 1))
    with pytest.raises(AssertionError, match="unmatched starts"):
        rm15_score.read(tagged, plan)
    tagged.write_bytes(original.replace(first, b"z" * 64, 1))
    with pytest.raises(ValueError, match="start_sha256"):
        rm.campaign(plan, tagged, 1, resume=True, start_digest=True)
    with pytest.raises(ValueError, match="start_sha256"):
        rm15_score.read(tagged, plan)


def test_packed_manifest() -> None:
    packed = Path("runs/2026-12-30_yc_digests.b64").read_bytes()
    raw = base64.b64decode(b"".join(packed.splitlines()), validate=True)
    assert len(raw) == 46470 * 32
    assert hashlib.sha256(raw).hexdigest() == "1e81a6df5dd929d7166fc35e0f2c721989644841a82f53feb88af07b0ee7ff12"
    with Path("runs/2026-12-29_rm15_primary_raw.tsv").open() as f:
        reader = csv.reader(f, delimiter="\t")
        assert next(reader) == rm.RAW
        keys = sorted(tuple(map(int, row[:4])) for row in reader)
    digests = dict(zip(keys, (raw[i : i + 32] for i in range(0, len(raw), 32)), strict=True))
    assert len(digests) == 46470 and len(set(digests.values())) == 30600
    for (law, c, t, i), digest in digests.items():
        if law == 9:
            assert digest == digests[8, c, t, i]
    groups = [(group, list(g)) for group, g in groupby(keys, key=lambda k: k[:3])]
    with Path("runs/2026-12-30_yc_starts.tsv").open() as f:
        rows = list(csv.reader(f, delimiter="\t"))[1:]
    for (label, batch), row in zip([*groups, (("ALL",) * 3, keys)], rows, strict=True):
        labels = "".join("\t".join(map(str, k)) + "\n" for k in batch).encode()
        lines = "".join(digests[k].hex() + "\n" for k in batch).encode()
        binary = b"".join(digests[k] for k in batch)
        assert row == [
            *map(str, label),
            str(len(batch)),
            *(hashlib.sha256(b).hexdigest() for b in (labels, lines, binary)),
        ]
