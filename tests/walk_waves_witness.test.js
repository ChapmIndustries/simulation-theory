/* BE. Fast numerical witnesses run unchanged against the clean module and
 * each single edit. The separate full-history suite checks all 137 slices. */
"use strict";
const { test } = require("node:test");
const assert = require("node:assert/strict");
const W = require(process.env.WALK_WAVES_MUTANT || "../viewer/walk_waves_lab.js");
const { cases } = require("./fixtures/walk_waves_lab.json");
const square = ([x, y]) => x*x + y*y;
const line = value => Array(32).fill(value);

test("BE rounding", () => {
  const h = 1n << 4096n;
  for (const s of [-1n, 1n]) {
    assert.deepEqual([1n, 3n, 5n, 7n].map(x => W.nearestEven(s*x, 2n)),
      [0n, 2n*s, 2n*s, 4n*s]);
    assert.equal(W.nearestEven(s*(h - 1n), 2n*h), 0n);
    assert.equal(W.nearestEven(s*(h + 1n), 2n*h), s);
  }
  assert.equal(W.nearestEven(-355n*3n**17n, 1808n << 14n), -1548n);
});

test("BE balanced digits", () => {
  let D = 1n;
  for (let j = 6n; j <= 17n; j++) D *= 9n**j + 1n;
  assert.equal(W.D, D);
  assert.deepEqual(W.link(0n), [D, 0n]);
  // A single nonzero digit has a known numerator, including all 11 zero factors.
  for (let j = 6n; j <= 17n; j++) {
    const r = 3n**j, scale = D / (r*r + 1n);
    for (const s of [-1n, 1n]) {
      assert.deepEqual(W.link(s * 3n**(17n-j)), [(r*r - 1n)*scale, s*2n*r*scale]);
    }
  }
  for (const a of [265721n, -265721n]) assert.throws(() => W.link(a), RangeError);
  for (const a of [2n, 1548n, 265720n]) {
    const [x, y] = W.link(a);
    assert.equal(x*x + y*y, D*D);
    assert.deepEqual(W.link(-a), [x, -y]);
  }
});

test("BE injection", () => {
  const turns = [[1n, 0n], [0n, 1n], [-1n, 0n], [0n, -1n]];
  for (const {m, field} of cases) {
    const u = W.start(m);
    assert.deepEqual([u.t, u.B], [0n, 1n << 44n]);
    // The injected field has no discarded fraction in XB-4's floor units.
    assert.deepEqual(W.pattern(m).map(x => Number(x << 18n)), field[0]);
    assert.deepEqual(u.e, W.pattern(m));
    assert.deepEqual(u.v, line(0n));
    assert.deepEqual(u.j, line(0n));
    assert.deepEqual(u.rho, line(9n << 38n));
    for (let i = 0; i < 32; i++) {
      const a = turns[i % 4], b = turns[(i + 3) % 4];
      assert.deepEqual(u.psi[i], [a, b, a, b]);
    }
  }
});

test("BE kick", () => {
  const f = 2n*W.D*W.D;
  let old = W.start(1);
  for (let t = 1; t <= 2; t++) {
    const u = W.step(old);
    assert.equal(u.B, f*old.B);
    assert.equal(u.t, BigInt(t));
    for (let i = 0; i < 32; i++) {
      assert.equal(u.v[i], f*(old.v[i] - 355n*old.e[i]));
      if (t === 1) assert.equal(u.j[i], 0n);
    }
    old = u;
  }
});

test("BE arrivals", () => {
  // Direct amplitudes distinguish phases even if all arrival weights agree.
  for (const {m, snapshots} of cases) {
    let u = W.start(m);
    for (let tick = 1; tick <= 2; tick++) {
      u = W.step(u);
      for (const r of [0, 1, 7, 16, 31]) {
        const row = snapshots.find(([t, i]) => t === tick && i === r);
        assert.deepEqual(u.psi[r].flat().map(x => x.toString(16)), row.slice(7),
          'mode ' + m + ', tick ' + tick + ', site ' + r);
      }
    }
  }
});

test("BE current and density", () => {
  const C = 9n << 36n, old = W.step(W.start(3)), u = W.step(old);
  const f = 2n*W.D*W.D;
  assert.ok(u.j.some(x => x > 0n) && u.j.some(x => x < 0n));
  for (let i = 0; i < 32; i++) {
    const l = (i+31) % 32, r = (i+1) % 32;
    assert.equal(u.j[i], C*(square(u.psi[r][0]) - square(u.psi[i][2])));
    assert.equal(u.rho[i], C*u.psi[i].map(square).reduce((a, b) => a+b));
    assert.equal(u.rho[i] - f*old.rho[i], 2n*(u.j[l] - u.j[i]));
  }
});

test("BE feedback", () => {
  const old = W.step(W.start(2)), u = W.step(old);
  const f = 2n*W.D*W.D;
  assert.ok(u.j.some(x => x !== 0n));
  assert.deepEqual(u.e, old.e.map((x, i) => f*x - u.j[i]));
});

test("BE samples", () => {
  for (const {m, field, density, current} of cases) {
    let u = W.start(m);
    for (let t = 0; t <= 2; t++) {
      if (t) u = W.step(u);
      const out = W.sample(u);
      assert.deepEqual(out.field, field[t]);
      assert.deepEqual(out.density, density[t]);
      assert.deepEqual(out.current, t ? current[t-1] : line(0));
    }
  }
});

test("BE filtered peaks", () => {
  // Constant offset and the hand example in test_walk_plasma4.py. The last
  // peak lands exactly at 127, the last usable centered difference.
  const pulses = Array.from({length: 137}, () => line(2**47));
  const constant = W.timing(0, pulses);
  assert.equal(constant.count, 0);
  assert.equal(constant.period, null);
  for (const t of [10, 10, 12, 69, 127]) pulses[t][0]++;
  const peaks = W.timing(0, pulses);
  assert.equal(peaks.count, 3);
  assert.ok(peaks.period);
  const [n, d] = peaks.period, sum = 7072n + 4862n;
  assert.equal(2n*sum*n, (117n*sum - 7072n)*d);
});

test("BE mode projection", () => {
  for (const {m, field, count, period} of cases) {
    const out = W.timing(m, field);
    assert.equal(out.count, count);
    assert.deepEqual(out.period, period.map(BigInt));
  }
});

test("BE display", () => {
  const h = 1n << 4096n;
  assert.equal(W.hundredths(null), null);
  assert.equal(W.hundredths([7499n*h, 200n*h]), 3750);
  assert.equal(W.hundredths([7499n*h - 1n, 200n*h]), 3749);
});

test("BE prediction", () => {
  const ref = [1, 0, 0, 0];
  for (const {m, period} of cases) {
    assert.equal(W.baseline(m), ref[m]);
    const base = cases[ref[m]].period.map(BigInt);
    assert.equal(W.verdict(period.map(BigInt), base, "Longer"), m === 1);
    assert.equal(W.verdict(period.map(BigInt), base, "Shorter"), m !== 1);
  }
  // These two periods print identically. The cross-product still distinguishes them.
  const h = 1n << 200n;
  const larger = [37n*h + 1n, h], smaller = [111n, 3n];
  assert.equal(W.verdict(larger, smaller, "Longer"), true);
  assert.equal(W.verdict(smaller, larger, "Shorter"), true);
});
