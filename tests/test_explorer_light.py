"""Lesson 8. Compare every state root, including genesis, against the scalar Python law."""

import cmath
import hashlib
import json
import math
import shutil
import subprocess
from pathlib import Path

import pytest

from simtheory.contracts import lattice_em as em

ROOT = Path(__file__).resolve().parents[1]
VIEWER = ROOT / "viewer"
PLAN = ROOT / "runs" / "2026-12-25_explorer_lesson8_REGISTRATION.md"
PLAN_SHA = "e63911ca62e508e7d21f189ecd52d4e7932eab1c3b841175de06dce97cb10660"
QUARTER = (0, 818268, 1605091, 2330230, 2965821, 3487436, 3875032, 4113712, 4194304)
HALF = QUARTER + QUARTER[-2:0:-1]
SINE = HALF + tuple(-v for v in HALF)
NODE = shutil.which("node")


def test_offline_sources():
    html = (VIEWER / "explorer.html").read_bytes()
    for name in ("stledger", "lattice_em", "light_lab"):
        start = f'<script id="{name}">\n'.encode()
        assert html.count(start) == 1
        assert html.split(start)[1].split(b"</script>")[0] == (VIEWER / f"{name}.js").read_bytes()


def _initial(name):
    ruleset = em.RULESET_LATTICE_EM_V0 if name == "vacuum" else em.RULESET_PLASMA
    s = em.EMState.vacuum(224, 3, ruleset)

    def g(z):
        return max(0, 4096 - z * z) ** 4

    for j in range(s.height):
        if name != "vacuum":
            s.pos[j] = [1 << 28] * s.width
            s.neg[j] = s.pos[j].copy()
        if name in ("vacuum", "plasma"):
            for x in range(s.width):
                z = 4 * (x - 24)
                s.ey[j][x] = g(z) >> 26
                s.bz[j][x] = g(z + 3) >> 27
    return s


def _sheet(n, period):
    sample = SINE[(32 * n // period) % 32]
    m = min(n, 96)
    size = abs(sample) * m**2 * (288 - 2 * m) // 96**3
    return em.SheetDrive(0, -size if sample < 0 else size)


def _node(script):
    p = subprocess.run([NODE, "-e", script], cwd=ROOT, text=True, timeout=120, capture_output=True)
    assert p.returncode == 0, p.stderr
    return json.loads(p.stdout)


@pytest.fixture(scope="module")
def traces():
    assert hashlib.sha256(PLAN.read_bytes()).hexdigest() == PLAN_SHA
    return _node("""
const em = require('./viewer/lattice_em.js'), lab = require('./viewer/light_lab.js');
const results = {};
for (const mode of [lab.pulse, lab.sources]) {
  const trial = lab.experiment(mode);
  for (const {name} of trial.runs) results[name] = {roots: [], peaks: []};
  for (let n = 0; n <= mode.end; n++) {
    for (const {name, s, meter} of trial.runs) {
      const out = results[name];
      out.roots.push(em.stateRoot(s));
      if (name === 'vacuum' && (n === 64 || n === 128)) out.peaks.push(lab.peak(s));
      if (meter && n === mode.end) out.ratio = meter.amplitude(lab.probe) / meter.amplitude(0);
    }
    if (n < mode.end) trial.step();
  }
}
console.log(JSON.stringify(results));
""")


@pytest.mark.skipif(NODE is None, reason="needs Node.js")
@pytest.mark.parametrize("name,period", [("vacuum", None), ("plasma", None), ("low", 32), ("high", 16)])
def test_light_parity(traces, name, period):
    ticks = 320 if period else 128
    roots = traces[name]["roots"]
    assert len(roots) == ticks + 1
    s = _initial(name)
    counts, residuals = s.token_totals(), s.gauss_residuals()
    near = far = 0j
    peaks = []
    for n, root in enumerate(roots):
        assert s.tick == n
        assert s.state_root().hex() == root, (name, n)
        assert s.token_totals() == counts and s.gauss_residuals() == residuals, (name, n)
        if name == "vacuum" and n in (64, 128):
            distance = max(range(s.width), key=lambda x: abs(s.ey[0][x])) - 24
            assert abs(distance - n // 2) <= 2
            peaks.append(distance)
        if n == ticks:
            break
        if period and n >= 128:
            # Measurement only. Sample the pre-update field at ticks 128 through 319.
            w = math.sin(math.pi * (n - 128) / 192) ** 4 * cmath.exp(1j * math.tau * n / period)
            near += w * s.ey[0][0]
            far += w * s.ey[0][24]
        s = s.step(sheet=_sheet(n, period) if period else None)

    assert peaks == traces[name]["peaks"]
    note = f" peak distances={peaks}" if peaks else ""
    if period:
        assert abs(near) > 0
        ratio = abs(far) / abs(near)
        assert traces[name]["ratio"] == pytest.approx(ratio, abs=1e-12)
        if name == "low":
            assert ratio < 0.05
        else:
            assert 0.80 <= ratio <= 1.20
        note = f" A24/A0={ratio:.9f}"
    print(f"{name}: {len(roots)} roots matched, final={roots[-1]}{note}")


@pytest.mark.skipif(NODE is None, reason="needs Node.js")
def test_light_integer_edges():
    """Exercise both axes, a donor cap and a value that would lose bits as a JS Number."""
    result = _node("""
const em = require('./viewer/lattice_em.js'), assert = require('node:assert/strict');
const s = em.vacuum(5, 3, em.PLASMA);
s.pos.fill(em.MASS / 2n);
s.neg[0] = 3n;
s.ex[0] = -4n;
s.ey[0] = -12n;
s.bz[14] = (1n << 54n) + 1n;
const before = em.stateRoot(s);
const t = em.step(s, {column: 4, increment: -17n});
assert.equal(em.stateRoot(s), before);
assert.throws(() => em.step(s, {column: 0, increment: 1}), TypeError);
assert.throws(() => em.step(s, {column: 0, increment: 1n << 63n}), RangeError);
assert.throws(() => em.step(em.vacuum(3, 3), {column: 0, increment: 0n}), RangeError);
const d = em.vacuum(5, 3);
d.pos[0] = d.neg[0] = 1n;
d.ex[0] = d.ey[0] = d.ex[4] = 6n;
console.log(JSON.stringify([before, em.stateRoot(t), em.stateRoot(em.step(d))]));
""")
    s = em.EMState.vacuum(5, 3, em.RULESET_PLASMA)
    s.pos = [[em.MASS // 2] * 5 for _ in range(3)]
    s.neg[0][0], s.ex[0][0], s.ey[0][0], s.bz[2][4] = 3, -4, -12, (1 << 54) + 1
    t = s.step(sheet=em.SheetDrive(4, -17))
    assert (t.neg[0][1], t.neg[1][0]) == (2, 1)
    d = em.EMState.vacuum(5, 3)
    d.pos[0][0] = d.neg[0][0] = 1
    d.ex[0][0] = d.ey[0][0] = d.ex[0][4] = 6  # +x wins the tie. The electron crosses the seam.
    assert result == [s.state_root().hex(), t.state_root().hex(), d.step().state_root().hex()]
