"""Grok OF survivors B4, B7 and E5, exercised without a native library."""

import json
from dataclasses import replace
from hashlib import sha256
from pathlib import Path

import pytest

from experiments import rm39_capture as r
from simtheory import mixed_box_core as box, mixed_paths as mp, mixed_sources_core as src
from simtheory.contracts.reactive_md import mixed


def test_b4_outgoing_uses_relative_velocity() -> None:
    # H goes left faster despite its smaller momentum magnitude.
    f = mixed.Frame(18 * box.Q, (src.H, src.C), ((0, 0, 0), (6 * box.Q, 0, 0)), ((-2, 0, 0), (-10, 0, 0)))
    assert box.outgoing(f, (0,), 4.0)
    assert box.outgoing(f, (1,), 4.0)
    assert not box.outgoing(replace(f, p=((2, 0, 0), (10, 0, 0))), (0,), 4.0)


def test_b7_receipt_drift(tmp_path: Path) -> None:
    folder = tmp_path / "law25_0"
    folder.mkdir()
    meta = dict(
        law=25,
        draw=0,
        placement=363231,
        bath=363232,
        preparation=363233,
        initial_root=0,
        frame_root=1,
        root=2,
        tick=mp.END,
        blocks=mp.END // 8,
        den=10,
    )
    row = {key: str(value) for key, value in meta.items()}
    for name in ("audit.tsv", "census.tsv", "starts.jsonl", "links.jsonl"):
        (folder / name).write_bytes(b"")
        row[Path(name).stem + "_sha256"] = sha256(b"").hexdigest()

    def receipt(peak: int) -> dict[str, str]:
        raw = json.dumps(dict(meta, max_residual=peak)).encode()
        (folder / "metadata.json").write_bytes(raw)
        return dict(row, metadata_sha256=sha256(raw).hexdigest())

    assert src.authenticate(tmp_path, receipt(1), 0)[0] == folder
    bad = receipt(2)
    with pytest.raises(ValueError, match="^drift$"):
        src.authenticate(tmp_path, bad, 0)


def test_e5_echo_energy_from_fields(monkeypatch: pytest.MonkeyPatch) -> None:
    r.verify_45b()
    # Authenticate the registered run first. Use the reduced witness only here.
    n, width, radius, end = 80, 8, 4, 200
    monkeypatch.setattr(r, "verify_45b", lambda: None)
    monkeypatch.setattr(r, "BOXES", (n,))
    monkeypatch.setattr(r, "WIDTH", width)
    monkeypatch.setattr(r, "RADIUS", radius)
    monkeypatch.setattr(r, "END_45B", end)
    h = n // 2
    e = [0] * n
    b = [max(0, 256 - (i - h) ** 2) ** 2 << 28 for i in range(n)]
    v, u = [0] * (n + 2 * end), [0] * end + b + [0] * end
    initial = 4 * sum(z * z for z in b)
    peak = tick = 0
    for t in range(1, end + 1):
        e, b = r.line_step(e, b, width)
        v, u = r.line_step(v, u, 0)
        total = 0
        for i in range(h - radius, h + radius + 1):
            x, y, z = e[i] - v[i + end], e[i + 1] - v[i + end + 1], b[i] - u[i + end]
            # Twice the face-averaged electric term plus magnetic and curl terms.
            total += x * x + y * y + 2 * z * (4 * z - (x - y))
        if total > peak:
            peak, tick = total, t
    assert peak > 0
    assert r.line_echo(n) == (r.UNIT * initial, r.UNIT * peak / 2, tick)
