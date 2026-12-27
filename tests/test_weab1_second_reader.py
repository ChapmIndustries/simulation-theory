"""Offline tests for the ED reader. Run this path alone with python -m pytest -v."""

import base64
import io
import json
import shutil
import zlib
from fractions import Fraction as F
from pathlib import Path

import pytest

from impl import weab1_second_reader as ed

ROOT = Path(__file__).resolve().parents[1]


@pytest.fixture
def packet(tmp_path):
    shutil.copytree(ROOT / ed.PACK, tmp_path / ed.PACK)
    shutil.copyfile(ROOT / ed.REG, tmp_path / ed.REG)
    return tmp_path / ed.PACK


def reject(packet, capsys, marker):
    assert ed.review(packet.parents[1]) == 2
    out = capsys.readouterr().out.splitlines()
    assert any(line.startswith("FAIL ") and marker in line for line in out)
    assert out[-1].startswith("FAIL local INVALID")
    assert not any("single science decision" in line for line in out)


def alter(packet, path, mutation):
    p = packet / path
    record = json.loads(p.read_bytes())
    mutation(record)
    if path == "job.json":
        del record["sha256"]
        record["sha256"] = ed.sha(ed.canonical(record))
    p.write_bytes(ed.canonical(record))
    # Refresh listed digests. Require specific semantic failures even with
    # internally updated checksums, independently of the extra index pin.
    index = packet / "SHA256SUMS"
    index.write_text(
        "".join(
            f"{ed.sha(f.read_bytes())}  ./{f.relative_to(packet).as_posix()}\n"
            for f in sorted(packet.rglob("*"))
            if f.is_file() and f != index
        )
    )


@pytest.mark.parametrize(
    ("field", "value", "marker"),
    [
        ("device", "ibm_kingston", "intent.device"),
        ("wire", False, "intent.wire"),
        ("shots", 8191, "intent.shots"),
        ("native_sha256", ["0" * 64] * 5, "intent.native_sha256"),
        ("attempt", 2, "exact intent.json SHA-256"),
    ],
)
def test_changed_intent(packet, capsys, field, value, marker):
    alter(packet, "intent.json", lambda r: r.update({field: value}))
    reject(packet, capsys, marker)


@pytest.mark.parametrize(
    ("mutation", "marker"),
    [
        (lambda rows: rows.reverse(), "ordered return"),
        (lambda rows: rows.pop(), "ordered return"),
        (lambda rows: rows[0].update(qasm3=rows[0]["qasm3"].rstrip()), "X_0 QASM"),
        (lambda rows: rows[0].update(bits=rows[0]["bits"][::-1]), "ordered bits"),
        (lambda rows: rows[2].update(counts={"0": 4096, "1": 4096}), "bins equal"),
        (lambda rows: rows[1].update(shots=8192.0), "X_pi shots"),
    ],
)
def test_resealed_return(packet, capsys, mutation, marker):
    alter(packet, "job.json", lambda r: mutation(r["return"]["rows"]))
    reject(packet, capsys, marker)


@pytest.mark.parametrize("seconds", [0, 21, True])
def test_usage_not_final_or_invalid(packet, capsys, seconds):
    alter(packet, ed.READS[1] + "/usage.json", lambda r: r.update(seconds=seconds))
    reject(packet, capsys, "reconciliation" if type(seconds) is int else "usage value")


def test_swapped_raw_shots_preserve_totals(packet, capsys):
    def swap(r):
        p = r["__value__"]["pub_results"][0]
        arr = p["__value__"]["data"]["__value__"]["fields"]["c"]["__value__"]["array"]
        buf = bytearray(zlib.decompress(base64.b64decode(arr["__value__"])))
        i, j = (buf.index(b, len(buf) - 8192) for b in (0, 1))
        buf[i], buf[j] = buf[j], buf[i]
        arr["__value__"] = base64.b64encode(zlib.compress(buf)).decode()

    alter(packet, ed.READS[0] + "/raw.json", swap)
    reject(packet, capsys, "X_0 all ordered bits")


def test_wrong_raw_width(packet, capsys):
    def widen(r):
        p = r["__value__"]["pub_results"][0]
        p["__value__"]["data"]["__value__"]["fields"]["c"]["__value__"]["num_bits"] = 2

    alter(packet, ed.READS[1] + "/raw.json", widen)
    reject(packet, capsys, "expected one bit")


def test_missing_read(packet, capsys):
    (packet / ed.READS[0] / "raw.json").unlink()
    reject(packet, capsys, "MISSING")


def test_bad_index(packet, capsys):
    p = packet / "SHA256SUMS"
    p.write_bytes(p.read_bytes() + p.read_bytes().splitlines(keepends=True)[0])
    reject(packet, capsys, "line 11 unique")


def test_unlisted_file(packet, capsys):
    (packet / "extra").write_bytes(b"unexpected")
    reject(packet, capsys, "bundle inventory")


def test_receipt_identity(packet, capsys):
    alter(packet, "receipt.json", lambda r: r.update(job="other"))
    reject(packet, capsys, "receipt binds")


def test_duplicate_json_key():
    with pytest.raises(ValueError, match="duplicate"):
        ed.load(b'{"shots":8192,"shots":8192}')


def test_strict_boundary():
    for x, y in [(F(2, 25), F(0)), (F(0), F(2, 25))]:
        assert ed.bound(x, y) == ed.LIMIT
        assert not ed.bound(x, y) < ed.LIMIT
    assert ed.bound(F(655, 8192), F(0)) < ed.LIMIT < ed.bound(F(0), F(656, 8192))


def test_descriptive_controls_and_miss(monkeypatch, capsys):
    # Fixed draws all at index 100. Degenerate samples are valid here.
    monkeypatch.setattr(ed, "draw_blocks", lambda seed: iter([[100] * 8192] * 1000))
    assert not ed.science([8192, 0, 4096, 0, 8192])
    lines = capsys.readouterr().out
    assert "FAIL science single_0" in lines and "FAIL single science decision PPF" in lines


def test_order_statistic_ties(monkeypatch):
    good = [0] * 8192
    bad = [8191] * 8192
    for count in (994, 995):
        monkeypatch.setattr(ed, "draw_blocks", lambda seed, n=count: iter([good] * n + [bad] * (1000 - n)))
        t, u, b, band = ed.score(8191, 8192, 1)
        assert t == F(1, 8192)
        assert u == int(count == 994)
        assert (b < ed.LIMIT) == (count == 995)
        assert band == ([(8192, 8192)] if count == 994 else [(7537, 8192)])


@pytest.mark.parametrize("directory", ed.READS)
def test_numpy_decode_all(directory):
    np = pytest.importorskip("numpy")
    raw = json.loads((ROOT / ed.PACK / directory / "raw.json").read_bytes())
    for pub in raw["__value__"]["pub_results"]:
        field = pub["__value__"]["data"]["__value__"]["fields"]["c"]
        payload = field["__value__"]["array"]["__value__"]
        a = np.load(io.BytesIO(zlib.decompress(base64.b64decode(payload))), allow_pickle=False)
        assert a.shape == (8192, 1) and a.dtype == np.uint8
        assert (a.ravel() + 48).tobytes() == ed.bits(pub).encode("ascii")
