/* ZE-1. Fixtures are observations only. Neither starts nor successors come from JSON. */
"use strict";
const assert = require("node:assert/strict");
const { test } = require("node:test");
const fs = require("node:fs");
const path = require("node:path");
const R = require(process.env.RECOIL_MUTANT || "../viewer/recoil_lab.js");
const oracle = require("./fixtures/recoil_lab.json");
const lengths = { free: 7, frozen: 7, plasma: 7, frozenPlasma: 7, worked: 4, west: 4, dense: 4 };
const G = 1n << 64n, M = 1n << 32n;
const weight = c => c.flat().reduce((n, v) => n + v * v, 0n);

function freeze(obj) {
  if (obj && typeof obj === "object" && !Object.isFrozen(obj)) {
    Object.values(obj).forEach(freeze);
    Object.freeze(obj);
  }
  return obj;
}

test("ZE coverage", () => {
  assert.deepEqual(Object.keys(oracle).sort(), Object.keys(lengths).sort());
  assert.equal(Object.values(oracle).reduce((n, frames) => n + frames.length, 0), 40);
  assert.equal(R.G, G);
  assert.equal(R.D, 4n * G / M);
});

if (!process.env.RECOIL_MUTANT) {
  test("ZE offline scripts", () => {
    const read = file => fs.readFileSync(path.join(__dirname, "../viewer", file), "utf8");
    const html = read("explorer.html");
    for (const name of ["stledger", "lattice_em", "walk_lab", "recoil_lab"]) {
      const chunks = html.split('<script id="' + name + '">\n');
      assert.equal(chunks.length, 2, name);
      assert.equal(chunks[1].split("</script>")[0], read(name + ".js"), name);
    }
  });
}

// Independent checks on live data, including zero slots omitted by the sparse fixture.
function invariants(s, where) {
  const { em, walks: [plus, minus], units, origin } = s;
  const { width: w, height: h, ex, ey, bz, pos, neg } = em;
  for (const walk of [plus, minus]) {
    assert.equal(walk.cells.length, w * h, where);
    assert.equal(walk.cells.reduce((n, c) => n + weight(c), 0n), 1n, where);
    assert.equal(walk.mixes, 0n, where);
  }
  for (let k = 0; k < w * h; k++) {
    const left = k % w ? k - 1 : k + w - 1, right = k % w === w - 1 ? k + 1 - w : k + 1;
    const down = (k + w * h - w) % (w * h), up = (k + w) % (w * h);
    const rho = pos[k] - neg[k] + units * (weight(plus.cells[k]) - weight(minus.cells[k]));
    assert.equal(ex[k] - ex[left] + ey[k] - ey[down], rho, where + " Gauss " + k);
    assert.equal((s.ax[k] + s.ay[right] - s.ax[up] - s.ay[k] - bz[k]) % 4n, 0n, where + " curl " + k);
  }
  const rows = R.rows(s);
  assert.equal(rows.length, 4, where);
  assert.deepEqual([0, 1, 2].map(i => rows.reduce((sum, row) => sum + row[i], 0n)),
    [0n, origin[1], origin[2]], where + " energy, Px, Py");
  if (!s.tag) return;
  assert.equal(s.grains.length, w * h, where);
  for (const b of [s.tag, ...s.grains]) {
    for (const key of ["x", "y", "mass", "fuel", "px", "py", "rx", "ry"])
      assert.equal(typeof b[key], "bigint", where + " " + key);
    assert.ok(b.fuel >= 0n && b.x >= 0n && b.y >= 0n && b.x < w && b.y < h, where);
    for (const r of [b.rx, b.ry]) assert.ok(-b.mass <= r && r < b.mass, where);
    for (const p of [b.px, b.py]) assert.ok(-2n * b.mass <= p && p <= 2n * b.mass, where);
  }
}

for (const [name, length] of Object.entries(lengths)) {
  test("ZE parity " + name, () => {
    assert.equal(oracle[name].length, length);
    let s = R.initial(name);
    const origin = s.origin.slice();
    for (let t = 0; t < length; t++) {
      if (t) s = R.advance(freeze(s));
      const where = name + " tick " + t;
      assert.equal(s.em.tick, BigInt(t), where);
      assert.deepEqual(s.origin, origin, where);
      assert.deepEqual(R.snapshot(s), oracle[name][t], where);
      invariants(s, where);
    }
  });
}

test("ZE contact and coast", () => {
  for (const [mobile, pinned] of [["free", "frozen"], ["plasma", "frozenPlasma"]]) {
    const a = R.history(mobile), b = R.history(pinned);
    assert.deepEqual(a.map(s => s.tag.x), [4n, 4n, 4n, 5n, 6n, 7n, 8n]);
    assert.deepEqual(a.map(s => s.select), [1n, 1n, 1n, -1n, 1n, 1n, 1n]);
    assert.deepEqual(a.map(s => s.tag.px), [0n, 0n, 0n, 256n, 512n, 512n, 512n]);
    assert.deepEqual(a.slice(3).map(s => s.tag.rx), [-256n, -256n, -256n, -256n]);
    assert.deepEqual(a.slice(3).map(s => s.tag.fuel), [768n * G, 0n, 0n, 0n]);
    assert.deepEqual(a.map(s => R.rows(s)[1][1]), [256n, 256n, 256n, 0n, -256n, -256n, -256n]);
    assert.deepEqual(b.map(s => R.rows(s)[1][1]), [256n, 256n, 256n, 0n, 0n, 0n, 0n]);
    assert.ok(b.every(s => s.tag === null && s.grains === null));
    for (let t = 0; t <= 3; t++) {
      assert.deepEqual(a[t].em, b[t].em);
      assert.deepEqual(a[t].walks, b[t].walks);
    }
    assert.notDeepEqual(a[4].em.ex, b[4].em.ex);
  }
  const free = R.history("free")[3], held = R.history("frozen")[3];
  assert.deepEqual(free.em.ex, Array.from({ length: 45 }, (_, i) => i === 21 || i === 22 ? 64n : 0n));
  const cost = 2n * 64n ** 2n * 4n * G;
  assert.deepEqual(R.rows(free), [[cost, 0n, 0n], [0n, 0n, 0n], [-cost, 256n, 0n], [0n, 0n, 0n]]);
  assert.deepEqual(R.rows(held), [[cost, 0n, 0n], [-cost, 0n, 0n], [0n, 256n, 0n], [0n, 0n, 0n]]);
  // Each sign crosses a different edge and supplies half the work.
  const perSign = -M * 64n ** 2n;
  assert.deepEqual(held.accounts, [perSign, perSign, 0n, 256n, 0n]);
});

test("ZE plasma transfer", () => {
  const a = R.advance(R.initial("plasma")), b = R.advance(R.initial("frozenPlasma"));
  for (const s of [a, b]) assert.deepEqual(R.rows(s).map(row => row[2]), [0n, 0n, 360n, -360n]);
  assert.equal(a.tag.py, 0n);
  assert.ok(a.grains.every(g => g.py === 8n && g.ry === 8n));
  assert.equal(b.accounts[4], 360n);

  // Supplemental boundary check outside the seven registered histories.
  // Each donor receives a request for two electrons but owns just one.
  // The fields and grain work must use the one grant. RecoilBlock at
  // cc75598 gives the joint root below for this one-step variant.
  const limited = R.initial("plasma"), drive = 7n*M/4n;
  limited.em.ey.fill(drive);
  limited.initialEnergy[0] = 45n * R.D * M * drive**2n;
  limited.origin = [limited.initialEnergy[0] + limited.initialEnergy[2], 256n, 0n];
  const granted = R.advance(freeze(limited));
  assert.ok(granted.em.ey.every(v => v === drive - 1n));
  assert.ok(granted.em.neg.every(v => v === 1n));
  const paid = (1n << 100n) + R.D*(2n*drive - 1n)*(M - drive);
  assert.ok(granted.grains.every(g => g.fuel + g.py**2n === paid && g.py === 2n*drive));
  assert.equal(R.jointRoot(granted), "dfb5f8e6f0442b84beeb45773abafbf21c5f6e48b6cb9c60a1fee1b854eba01a");
});

test("ZE worked reversal and rejection", () => {
  const states = R.history("worked"), last = states[3];
  assert.deepEqual(states.slice(1).map(({ tag: b }) => [b.x, b.px, b.fuel]),
    [[4n, 64n, 192n * G], [5n, 128n, 0n], [6n, 128n, 0n]]);
  assert.equal(last.em.bz[3 * 7 + 4], -1n);
  const before = R.snapshot(last);
  assert.throws(() => R.advance(freeze(last)), /divis|exact/i);
  assert.deepEqual(R.snapshot(last), before);
});

test("ZE west seam", () => {
  const [start, a, b] = R.history("west");
  assert.deepEqual([start.select, a.select], [-1n, 1n]);
  assert.deepEqual([a.tag.px, a.tag.x, a.tag.rx], [-64n, 0n, -64n]);
  assert.deepEqual(a.walks[0].cells[20][2], [1n, 0n]);
  assert.deepEqual(a.walks[1].cells[15][0], [1n, 0n]);
  assert.deepEqual([b.tag.x, b.tag.rx, b.tag.px], [6n, 0n, -64n]);
});

test("ZE dense transport", () => {
  const p = R.history("dense"), a = p[1];
  assert.ok(p.every(s => s.tag.px === 0n && s.tag.py === 0n));
  assert.equal(R.rows(a)[3][2], -2n * 25n * 4n * M);
  assert.deepEqual(a.walks[0].cells[5][1], [0n, -1n]);
  assert.deepEqual(a.walks[1].cells[20][3], [0n, -1n]);
  assert.deepEqual(a.em.ey, Array.from({ length: 25 }, (_, i) => i === 0 || i === 20 ? -16n : 0n));
});

test("ZE drift and refund", () => {
  const a = { x: 0n, y: 2n, mass: 8n, fuel: 100n * G, px: 0n, py: 0n, rx: 0n, ry: 0n };
  const b = R.drift(freeze(a), 5, 3, -8n, 8n, 0n);
  assert.deepEqual(b, { ...a, y: 0n, fuel: 84n * G, px: -8n, py: 8n, rx: -8n, ry: -8n });
  const c = R.drift(freeze(b), 5, 3, 0n, 0n, 0n);
  assert.deepEqual(c, { ...b, x: 4n, rx: 0n, ry: 0n });
  assert.deepEqual(R.drift(freeze(c), 5, 3, 8n, -8n, 1n), { ...a, x: 4n, y: 0n, fuel: a.fuel + 1n });
});

test("ZE body rejection", () => {
  const tag = R.initial("worked").tag;
  for (const mass of [0n, 3n, G + 1n, 64])
    assert.throws(() => R.drift({ ...tag, mass }, 7, 7, 0n, 0n, 0n), /mass|integer/i);
  assert.throws(() => R.drift({ ...tag, ry: tag.mass }, 7, 7, 0n, 0n, 0n), /position/i);
  assert.throws(() => R.drift({ ...tag, fuel: 64n * G - 1n }, 7, 7, 64n, 0n, 0n), /fuel|energy/i);
  for (const [x, y] of [[129n, 0n], [0n, -129n]])
    assert.throws(() => R.drift({ ...tag, fuel: 1000n * G }, 7, 7, x, y, 0n), /speed/i);
});

test("ZE local recipients", () => {
  const a = R.history("free")[2];
  // Only ID 0 may pay on the crowded edge. Its old site needs no work.
  const grains = a.grains.slice();
  grains[0] = { ...grains[0], x: 3n, y: 2n };
  const b = R.advance(freeze({ ...a, grains }));
  assert.equal(b.grains[0].fuel, grains[0].fuel - 4n * G * 64n ** 2n);
  assert.deepEqual(b.grains[21], grains[21]);
  const vacant = a.grains.slice();
  vacant[21] = { ...vacant[21], x: 0n, y: 0n };
  assert.throws(() => R.advance(freeze({ ...a, grains: vacant })), /grain|vacan|empty/i);
});
