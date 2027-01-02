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
