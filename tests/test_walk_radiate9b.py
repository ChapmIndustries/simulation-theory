"""Fast checks of the XB-9b observer and of failure detection, without large captures."""

import json
import runpy
import sys
from dataclasses import replace
from hashlib import sha256
from pathlib import Path

import pytest

np = pytest.importorskip("numpy")

from simtheory import walk_radiate9 as reference
from simtheory import walk_radiate9b as capture
from simtheory import walk_radiate9b_audit as audit
from simtheory import walk_radiate9b_controls as controls
from simtheory import walk_radiate9b_replay as replay
from simtheory.contracts import walk_radiate as r


def test_freeze(tmp_path, monkeypatch):
    capture.freeze()
    path = tmp_path / "changed.md"
    path.write_bytes(capture.PLAN.read_bytes() + b" ")
    monkeypatch.setattr(capture, "PLAN", path)
    with pytest.raises(ValueError, match="9b registration"):
        capture.freeze()


@pytest.mark.parametrize("q", (16, 32))
def test_projection(q):
    y, x = np.indices((q, q))
    scalar = (x + 2 * y + x * y) % 7
    grad = np.stack([np.roll(scalar, -1, a) - scalar for a in (1, 0)])
    coexact = r.dual((x * x - y * y) % 13)
    g = capture.longitudinal(grad + coexact + 3)
    np.testing.assert_allclose(g, grad, rtol=0, atol=3e-14)


def test_exact_sign():
    # 2 cos(pi/4) = sqrt(2). Consecutive Pell powers straddle zero
    # upon subtracting b sqrt(2) from the rational coefficient a.
    a, b = 1, 0
    for k in range(1, 141):
        a, b = a + 2 * b, a + b
        assert audit.signed(np.array([a, 0, -b, 0], object)) == (-1) ** k
    assert audit.signed(np.zeros(4, object)) == 0


def test_audit_detects_single_units(tmp_path, monkeypatch):
    monkeypatch.setattr(capture, "ROOT", tmp_path)
    law = r.Radiator(16, 16, 0, True)
    p = controls.prepare(16, [(15, 0, 0)])
    p[2, 0, 0, 4] = 1
    s = law.start(p)
    z = np.zeros_like(s.k)
    capture.observe(law, s, None, z, z, False)
    for _ in range(4):
        new, work, change = controls.step(law, s)
        capture.observe(law, new, s, work, change, False)
        s = new
    assert capture.state_hash(s, False) != capture.state_hash(replace(s, links=(s.links + 1) % 16), False)
    rows = [json.loads(line) for line in (tmp_path / "16-on.jsonl").read_text().splitlines()]
    for record in rows:
        for key in audit.VECTORS:
            record[key] = np.array(record[key], object)
    assert rows[2]["changed"] == 1 and not rows[2]["L"].any()
    assert rows[4]["L"].tolist() == [128, -112, 32, 16]
    audit.check(rows)
    for key in "WKHLST":
        rows[4][key][-1] += 1
        with pytest.raises(ValueError):
            audit.check(rows)
        rows[4][key][-1] -= 1


@pytest.mark.parametrize("gauge", (0, 1))
def test_control(gauge):
    law = r.Radiator(16, 16, gauge, True)
    controls.loop(law)
    controls.seam(law)
    with pytest.raises(ValueError, match="loop current"):
        controls.loop(law, 1)


def test_interference_errors():
    controls.interference(r)
    for fault in ("omit-P", "omit-time", "same-K", "same-Re", "half-cost"):
        with pytest.raises(ValueError, match="partner spinor|K sign|Re sign|S shift"):
            controls.interference(r, fault)


def test_standalone_entries_and_compatibility_exports(monkeypatch, tmp_path):
    scripts = Path(__file__).resolve().parents[1] / "experiments"
    monkeypatch.chdir(tmp_path)
    monkeypatch.setattr(sys, "path", sys.path.copy())
    monkeypatch.setitem(sys.modules, "experiments", None)
    entries = {
        "walk_radiate9": (reference, "freeze launch physical probes paired report"),
        "walk_radiate9b_capture": (capture, "PLAN PIN ROOT freeze parity state_hash longitudinal observe trace run_partner"),
        "walk_radiate9b_metrics": (capture, "measure"),
        "walk_radiate9b_replay": (replay, "CACHE suffix record Completed"),
        "walk_radiate9b_controls": (controls, "prepare step loop seam interference run"),
        "walk_radiate9b": (audit, "records signed check pair diagnostics emit"),
    }
    for name in entries:
        monkeypatch.setitem(sys.modules, name, None)
        monkeypatch.setitem(sys.modules, f"experiments.{name}", None)
    for name, (shared, names) in entries.items():
        entry = runpy.run_path(str(scripts / f"{name}.py"))
        for attr in names.split():
            assert entry[attr] is getattr(shared, attr)
    capture.freeze()
    assert not capture.ROOT.exists()


def test_cache_reader_checks_worker_and_content(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    case = (16, True)
    payload = ({"ledger": "test"}, [1, 2, 3])
    monkeypatch.setattr(reference, "paired", lambda requested: payload if requested == case else None)
    prior = sys.getprofile()
    replay.record(case)
    assert sys.getprofile() is prior
    with replay.Completed(4) as reader:
        assert list(reader.map(reference.paired, [case])) == [payload]
        with pytest.raises(ValueError, match="only paired"):
            list(reader.map(reference.launch, [case]))
        (replay.CACHE / "16-on").write_bytes(b"damaged")
        with pytest.raises(ValueError, match="cache"):
            list(reader.map(reference.paired, [case]))


def test_failed_capture_restores_profiler(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)

    def prior(frame, event, result):
        pass

    def interrupted(case):
        assert sys.getprofile() is not prior
        raise RuntimeError("interrupted")

    monkeypatch.setattr(reference, "paired", interrupted)
    original = sys.getprofile()
    try:
        sys.setprofile(prior)
        with pytest.raises(RuntimeError, match="interrupted"):
            replay.record((32, False))
        assert sys.getprofile() is prior
        assert not list(replay.CACHE.iterdir())
    finally:
        sys.setprofile(original)


def test_controls_registered_bytes(capsys):
    controls.run()
    out, err = capsys.readouterr()
    assert not err
    assert sha256(out.encode()).hexdigest() == "53607ba933c2c0e6b268ac7538b30975f02515e12e0614c9cceb8b6f25ffd19d"
