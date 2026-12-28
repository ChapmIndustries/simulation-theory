"""Fast checks of the XB-9b observer and of failure detection, without large captures."""

import json
from dataclasses import replace

import pytest

np = pytest.importorskip("numpy")

from experiments import walk_radiate9b as audit
from experiments import walk_radiate9b_capture as capture
from experiments import walk_radiate9b_controls as controls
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
