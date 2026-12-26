/* Full BE-1 parity. The short behavioral witnesses are in walk_waves_witness.test.js. */
"use strict";
const assert = require("node:assert/strict");
const {test} = require("node:test");
const {createHash} = require("node:crypto");
const {readFileSync} = require("node:fs");
const {join} = require("node:path");
const W = require("../viewer/walk_waves_lab.js");
const oracle = require("./fixtures/walk_waves_lab.json");
const hex = n => n.toString(16);
const digest = data => createHash("sha256").update(JSON.stringify(data) + "\n").digest("hex");
const words = (s, r) => [s.e[r], s.v[r], s.j[r], s.rho[r], ...s.psi[r].flat()].map(hex);

test("BE offline module and only the two plotted Python arrays", () => {
  const read = file => readFileSync(join(__dirname, "../viewer", file), "utf8");
  const html = read("explorer.html");
  const embedded = tag => {
    const pieces = html.split(tag);
    assert.equal(pieces.length, 2);
    return pieces[1].split("</script>")[0];
  };
  assert.equal(embedded('<script id="walk_waves_lab">\n'), read("walk_waves_lab.js"));
  const data = JSON.parse(embedded('<script type="application/json" id="xb4waves">'));
  assert.deepEqual(data, oracle.cases.map(({field,density}) => ({field,density})));
});

test("BE known preparation, full inventory and exact period order", () => {
  assert.deepEqual([oracle.ticks, oracle.width, oracle.cases.map(c => c.m)], [136,32,[0,1,2,3]]);
  assert.deepEqual([W.W,W.T], [32,136]);
  const [p0,p1,p2,p3] = oracle.cases.map(c => c.period.map(BigInt));
  const later = ([a,b], [c,d]) => a*d > b*c;
  assert.ok(later(p1,p0) && later(p0,p2) && later(p2,p3));
  for (const m of [0,1,2,3]) {
    const ref = oracle.cases[m], b = W.baseline(m);
    assert.equal(b, m === 0 ? 1 : 0);
    const pair = [ref.period.map(BigInt), oracle.cases[b].period.map(BigInt)];
    assert.equal(W.verdict(...pair, "Longer"), m === 1);
    assert.equal(W.verdict(...pair, "Shorter"), m !== 1);
    assert.equal(W.hundredths(pair[0]), [3750,3780,3593,2896][m]);
  }
});

for (let m = 0; m < 4; m++) test("BE independent full XB-4 evolution m=" + m, () => {
  const ref = oracle.cases[m];
  const field = [], raw = [], digests = [];
  assert.deepEqual([ref.field.length,ref.density.length,ref.current.length], [137,137,136]);
  let s = W.start(m);
  const f = 2n*W.D*W.D;
  for (let t = 0; t <= 136; t++) {
    const old = s;
    if (t) s = W.step(old);
    const where = "m=" + m + " t=" + t;
    assert.deepEqual([s.t,s.m,s.rho.length], [BigInt(t),m,32], where);
    assert.equal(s.B, t ? old.B*f : 1n << 44n, where);
    const mobile = 9n*(s.B >> 6n);
    assert.equal(s.rho.reduce((a,b) => a+b, 0n), 32n*mobile, where);
    if (!m || t < 2) assert.ok(s.rho.every(n => n === mobile), where);
    for (let r = 0; r < 32; r++) {
      const l = (r+31)%32;
      if (t) {
        assert.equal(s.rho[r] - f*old.rho[r] + 2n*(s.j[r] - s.j[l]), 0n, where);
        assert.equal(s.e[r] + s.j[r], f*old.e[r], where);
        assert.equal(s.v[r], f*(old.v[r]-355n*old.e[r]), where);
      }
    }
    if ([0,1,2,4].includes(t)) {
      for (const r of [0,1,7,16,31]) raw.push([t,r,hex(s.B),...words(s,r)]);
    }
    if ([0,1,2,4,16,136].includes(t)) {
      digests.push([t, digest([hex(s.B), ...s.e.flatMap((_,r) => words(s,r))])]);
    }
    const out = W.sample(s);
    for (const key of ["field","density","current"]) {
      const row = out[key];
      assert.equal(row.length, 32);
      assert.ok(row.every(Number.isSafeInteger));
      const i = key === "current" ? t-1 : t;
      assert.deepEqual(row, i < 0 ? Array(32).fill(0) : ref[key][i], where + " " + key);
      if (key !== "current") assert.ok(row.every(x => Math.abs(x) <= 3 * 2**47), "graph bounds");
    }
    if (m && t === 2) assert.ok(Math.min(...out.density) < 0 && Math.max(...out.density) > 0);
    field.push(out.field);
  }
  assert.deepEqual(raw, ref.snapshots);
  assert.deepEqual(digests, ref.digests);
  const {count,period} = W.timing(m, field);
  assert.equal(count, [3,3,3,4][m]);
  assert.equal(count, ref.count);
  assert.deepEqual(period, ref.period.map(BigInt));
  assert.throws(() => W.step(s), RangeError);
});
