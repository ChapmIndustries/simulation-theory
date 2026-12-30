"""Launch substitution and exact joint outcome accounting."""

import base64
import csv
import hashlib
from pathlib import Path

import pytest

from experiments import yc_replay as yc
from impl import qct_ref as xd
from simtheory.contracts.reactive_bend import State

KEY = (6, 2, 1000, 0)


def fixture() -> tuple[xd.Launch, list[str]]:
    # H moving away from intact O2 just outside the launch sphere.
    m, r = xd.BOX // 2, 3 * xd.Q // 5
    x = ((m - 3 * xd.Q, m, m), (m, m - r, m), (m, m + r, m))
    f = State(xd.BOX, (xd.H, xd.O, xd.O), x, ((-2, 0, 0), (1, 0, 0), (1, 0, 0)))
    launch = xd.Launch(KEY, 0.0, 1.0, f)
    return launch, [*map(str, KEY), "0.0", "1.0", launch.digest(), launch.state_text()]


def test_supply_and_restore() -> None:
    start, row = fixture()
    sampler = xd.launch
    assert yc.unpack(KEY, row, row) == start
    result = yc.replay(start)
    assert result[6:8] == ["1", "0"]
    assert result[19] == row[6]
    assert xd.launch is sampler


@pytest.mark.parametrize("index", [0, 4, 5, 6, 7])
def test_reject_bad_key_scalar_digest_or_noncanonical_json(index: int) -> None:
    _, row = fixture()
    bad = row.copy()
    bad[index] += " "
    with pytest.raises(ValueError):
        yc.unpack(KEY, bad, row)


def test_resume_and_report(tmp_path: Path) -> None:
    start, _ = fixture()
    row = yc.replay(start)
    starts = {KEY: start}
    actual = {KEY: row}
    detail, summary = tmp_path / "detail", tmp_path / "summary"
    with pytest.raises(ValueError, match="wrong replay launch"):
        yc.check(starts, {KEY: [*row[:19], "wrong", *row[20:]]})
    with pytest.raises(ValueError, match="missing"):
        yc.report(starts, actual, {}, detail, summary)
    source = row[:19]
    source[12] = "128"
    yc.report(starts, {KEY: source}, actual, detail, summary)
    text = summary.read_text().splitlines()
    assert "union\tstatus\t1\t1\t0" in text
    for name in ("valid", "bit7", "fate"):
        assert f"union\t{name}\t1\t0\t1" in text


def test_matched_evidence(tmp_path: Path) -> None:
    expected = xd.select(yc.SOURCE)
    keys = sorted(xd.load_rows(yc.SOURCE, xd.FIELDS))
    binary = base64.b64decode(Path("runs/2026-12-30_yc_digests.b64").read_bytes())
    lookup = {k: binary[32 * i : 32 * i + 32].hex() for i, k in enumerate(keys)}
    detail = Path("runs/2026-12-30_yc_detail.tsv")
    summary = Path("runs/2026-12-30_yc_summary.tsv")
    with detail.open() as f:
        rows = list(csv.reader(f, delimiter="\t"))[1:]
    starts: yc.Launches = {}
    actual: yc.Rows = {}
    for k, row in zip(sorted(expected), rows, strict=True):
        starts[k] = yc.unpack(k, [*row[:6], lookup[k], row[-1]], expected[k])
        actual[k] = row[: len(yc.HEADER)]
    hashes = "".join(starts[k].digest() + "\n" for k in sorted(expected)).encode()
    assert hashlib.sha256(hashes).hexdigest() == "f2b639a7fb81b1585c1910e25250b5ad4dd842dfef2562ebbefdf9f3b9f5e989"
    yc.report(starts, expected, actual, tmp_path / "detail", tmp_path / "summary")
    assert (tmp_path / "detail").read_bytes() == detail.read_bytes()
    assert (tmp_path / "summary").read_bytes() == summary.read_bytes()
    with Path("runs/2026-12-30_yc_native.tsv").open() as f:
        native = list(csv.reader(f, delimiter="\t"))[1:]
    for k, row in zip(sorted(expected), native, strict=True):
        assert row[:4] == expected[k][:4] and row[19] == lookup[k]
        diff = sorted(set(xd.differences(expected[k], row)) - {"common"})
        assert row[20] == (",".join(diff) or "-") and row[21] == actual[k][6]
        assert int(row[23]) == (row[22] == actual[k][21])
