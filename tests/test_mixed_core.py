"""Native-free regression tests for the shared RM-36 interfaces."""

from __future__ import annotations

import ctypes as ct
import json
import math
from dataclasses import replace
from hashlib import sha256
from pathlib import Path
from typing import Any
from unittest.mock import Mock

import pytest

from simtheory import mixed_box_core as box, mixed_paths as mp, mixed_sources_core as src
from simtheory.contracts import reactive_bend as b
from simtheory.contracts.reactive_md import activated_oxidation as ao, mixed


def test_table_pins_and_receipt(tmp_path: Path) -> None:
    folder = tmp_path / "law25_1"
    folder.mkdir()
    meta = dict(
        law=25,
        draw=1,
        placement=364231,
        bath=364232,
        preparation=364233,
        initial_root="genesis",
        frame_root="end",
        root="chain",
        blocks=mp.END // 8,
        tick=mp.END,
        max_residual=1,
        den=10,
    )
    (folder / "metadata.json").write_text(json.dumps(meta))
    row = {k: str(v) for k, v in meta.items()}
    for name in ("audit.tsv", "census.tsv", "starts.jsonl", "links.jsonl"):
        (folder / name).write_text(name)
    for path in folder.iterdir():
        row[path.stem + "_sha256"] = sha256(path.read_bytes()).hexdigest()
    verified, fields = src.authenticate(tmp_path, row, 1)
    assert verified == folder and math.isclose(float(str(fields["peak_eV"])), 0.1)
    assert fields["root"] == "chain" and fields["draw"] == 1
    (folder / "links.jsonl").write_bytes(b"changed")
    with pytest.raises(ValueError, match="links_sha256"):
        src.authenticate(tmp_path, row, 1)

    table = tmp_path / "events.tsv"
    box.write_table(table, [{"tick": 7, "ids": "N1,O5"}])
    original = b"tick\tids\n7\tN1,O5\n"
    assert table.read_bytes() == original
    table.write_bytes(original.replace(b"\n", b"\r\n"))
    assert src.read(table, sha256(original).hexdigest()) == [{"tick": "7", "ids": "N1,O5"}]


def test_separation_needs_range_and_direction() -> None:
    p = ((-1, 0, 0), (1, 0, 0))
    f = mixed.Frame(box.VAC, (2, 1), (b.ZERO, (6 * b.Q, 0, 0)), p)
    assert box.outgoing(f, (0,), 6.0)
    assert not box.outgoing(f, (0,), 6.01)
    assert not box.outgoing(replace(f, p=p[::-1]), (0,), 4.0)
    assert not box.outgoing(replace(f, x=(b.ZERO, (b.Q, 0, 0))), (0,), 0.5)
    assert not box.outgoing(f, (0, 1), 1.0)


def test_native_interface_without_extension(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """A motionless separated pair has zero work, kick and energy in every segment."""
    path = tmp_path / "absent.so"
    lib = Mock()
    loader = Mock(return_value=lib)
    monkeypatch.setattr(ct, "CDLL", loader)
    frame = ao.FluxFrame(box.VAC, (0, 1), (b.ZERO, (6 * b.Q, 0, 0)), (b.ZERO, b.ZERO))

    def segment(*args: Any) -> None:
        n, side, ticks, species, marks = args[:5]
        pos, _, kick, wire, stat, fallback, vparams = args[8:]
        assert vparams is None  # law-27/RM-47 constants only for selectors 3-5
        assert (n, side, ticks, tuple(species)) == (2, frame.box, 1, frame.species)
        assert tuple(marks) == ao.flux_marks(frame.species, frame.seed, frame.temperature)
        assert (stat[6], stat[8]) == (1, 2)
        potential = ct.create_string_buffer(16)
        assert fallback(pos, kick, potential) == 1
        assert potential.raw == bytes(16)
        wire.raw = bytes(64)
        stat[6], stat[9] = ticks, 3

    def graph_data(size: Any) -> list[int]:
        size._obj.value = 6
        return [0, 2, 258, 1, 1, 0]

    lib.mixed_segment.side_effect = segment
    lib.rm36_graphs.side_effect = graph_data
    try:
        child, ev, raw, stats = box.advance(path, frame, 1, vacuum=True)
        assert child == frame.step() and ev == child.forces()
        assert stats == [0] * 6 + [3, 0]
        assert box.audit(raw, 0, 0, 0, 0, partial=True) == (0, 0, 0)
        assert box.graphs(path) == [(0, ((0, 1), (1, 2))), (1, ())]
        loader.assert_called_once_with(str(path))
        with pytest.raises(ArithmeticError, match="native extent"):
            box.advance(path, frame, box.PERIOD + 1)
        lib.mixed_segment.side_effect = None
        lib.mixed_segment.return_value = b"bad segment"
        with pytest.raises(ArithmeticError, match="bad segment"):
            box.advance(path, frame, 1)
    finally:
        box.library.cache_clear()


def test_competition_selector_and_vacuum_work(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    from simtheory.contracts.reactive_md import nitrogen_competition as nc

    path = tmp_path / "unbuilt.so"
    lib = Mock()
    frame = nc.Frame(box.VAC, (2, 1), (b.ZERO, (6 * b.Q, 0, 0)), (b.ZERO, b.ZERO), seed=19)

    def segment(*args: Any) -> None:
        assert tuple(args[4]) == nc.marks(frame.species, frame.seed, frame.temperature)
        stat = args[12]
        assert (stat[6], stat[8]) == (1, 3)
        stat[9] = 7

    def audit(data: bytes, count: int, ref: bytes, out: Any) -> int:
        assert count == 3 and int.from_bytes(ref, "little", signed=True) == -8
        assert data == wire
        out.raw = (13).to_bytes(16, "little")
        return 1

    monkeypatch.setattr(ct, "CDLL", Mock(return_value=lib))
    lib.mixed_segment.side_effect = segment
    lib.rm36_audit.side_effect = audit
    wire = b"".join(x.to_bytes(16, "little", signed=True) for x in (-9, 0, 5, 14, -11, -16))
    try:
        child, ev, _, stat = box.advance(path, frame, 1, vacuum=True)
        assert child == frame.step() and ev == child.forces() and stat[-2:] == [7, 0]
        assert box.vacuum_audit(path, wire, -8, 1) == box.audit(wire, -9, 0, 1, -8, partial=True) == (-11, 3, 13)
        lib.rm36_audit.side_effect = None
        lib.rm36_audit.return_value = 0
        with pytest.raises(ArithmeticError, match="vacuum work"):
            box.vacuum_audit(path, wire, -8, 1)
    finally:
        box.library.cache_clear()


def test_competition_receipt_and_replay(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    from shutil import copytree

    from simtheory import mixed_reference as ref

    folder = tmp_path / "law30_0"
    folder.mkdir()
    # Exercise the full 384-boundary reader with a stationary synthetic ledger.
    counts = {s: box.INITIAL.get(s, 0) for s in (*ref.SPECIES, "C", "other_atoms")}
    box.write_table(folder / "census.tsv", [dict(tick=t, **counts) for t in (0, mp.END)])
    box.write_table(folder / "audit.tsv", [
        dict(tick=t, gas=7, heat=-2, defect=-1, peak_abs_segment=1, root="end")
        for t in range(box.PERIOD, mp.END + 1, box.PERIOD)
    ])
    for name in ("starts.jsonl", "links.jsonl"):
        (folder / name).write_bytes(b"")
    meta = dict(
        law=30, draw=0, registration=box.PIN_G, tick=mp.END, blocks=mp.END // 8,
        placement=363231, bath=363232, preparation=363233, initial_root="begin", root="end", frame_root="frame",
        den=box.DEN, energy0=4, initial_heat=0, initial_recoil=[0] * 3, max_residual=1, counters=[0] * 6,
        element_counts=dict(H=67, O=103, N=32, C=24), marks={}, carbon_marks=[], temperatures=dict.fromkeys("HONC", 2000),
    )
    metadata = folder / "metadata.json"
    metadata.write_text(json.dumps(meta))
    audits: list[dict[str, object]] = []
    snapshots, row = box.read_box(tmp_path, 30, 0, [0, mp.END], audits, repaired=True)
    assert snapshots[mp.END] == counts and len(audits) == 384
    assert row["replay"] == "unrequested" and row["root"] == "end"
    assert math.isclose(float(str(row["temperature"])), 2000)
    metadata.write_text(json.dumps(dict(meta, registration=box.BOX_PIN)))
    with pytest.raises(ArithmeticError, match="identity"):
        box.read_box(tmp_path, 30, 0, [0, mp.END], [], repaired=True)

    # Law 25 must still match the earlier ledger, and its held-out
    # draw 4 requires a byte-identical repeat.
    control = tmp_path / "law25_0"
    folder.rename(control)
    metadata = control / "metadata.json"
    metadata.write_text(json.dumps(dict(meta, law=25, registration=box.BOX_PIN)))
    monkeypatch.setattr(box, "ROOT", tmp_path)
    (tmp_path / "runs").mkdir()
    old = dict(law=25, draw=0, initial_root="begin", frame_root="frame", root="end", **box.hashes(control))
    box.write_table(tmp_path / "runs" / (box.STEM_C + "receipts.tsv"), [old])
    assert box.read_box(tmp_path, 25, 0, [0, mp.END], [], repaired=True)[1]["replay"] == "pinned"
    (control / "links.jsonl").write_bytes(b"corrupt")
    with pytest.raises(ArithmeticError, match="original streams"):
        box.read_box(tmp_path, 25, 0, [0, mp.END], [], repaired=True)
    (control / "links.jsonl").write_bytes(b"")
    held = tmp_path / "law25_4"
    control.rename(held)
    (held / "metadata.json").write_text(json.dumps(dict(
        meta, law=25, draw=4, registration=box.PIN_E, placement=367231, bath=367232, preparation=367233,
    )))
    with pytest.raises(ArithmeticError, match="missing primary repeat"):
        box.read_box(tmp_path, 25, 4, [0, mp.END], [], repaired=True)
    repeat = copytree(held, tmp_path / "repeat25_4")
    assert box.read_box(tmp_path, 25, 4, [0, mp.END], [], repaired=True)[1]["replay"] == "identical"
    (repeat / "audit.tsv").write_bytes(b"corrupt")
    with pytest.raises(ArithmeticError, match="replay"):
        box.read_box(tmp_path, 25, 4, [0, mp.END], [], repaired=True)


def test_native_errors_are_propagated(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    path = tmp_path / "stub.so"
    with monkeypatch.context() as endian:
        endian.setattr(box.sys, "byteorder", "big")
        with pytest.raises(RuntimeError, match="little-endian"):
            box.library(path)
    lib = Mock()
    monkeypatch.setattr(ct, "CDLL", Mock(return_value=lib))
    frame = mixed.Frame(box.VAC, (0, 1), (b.ZERO, (6 * b.Q, 0, 0)), (b.ZERO, b.ZERO))

    def segment(*args: Any) -> bytes:
        pos, _, kick, _, _, fallback, _ = args[8:]
        assert fallback(pos, kick, ct.create_string_buffer(16)) == 0
        return b"secondary native failure"

    lib.mixed_segment.side_effect = segment
    monkeypatch.setattr(box.transfer, "correct_edges", Mock(side_effect=ValueError("primary fallback failure")))
    try:
        with pytest.raises(ValueError, match="primary fallback failure"):
            box.advance(path, frame, 1)
    finally:
        box.library.cache_clear()
