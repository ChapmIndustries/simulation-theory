/* AE. Never feed a Python frame to the JS stepper. */
"use strict";
const assert = require("node:assert/strict");
const { createHash } = require("node:crypto");
const { readFileSync } = require("node:fs");
const { join } = require("node:path");
const { test } = require("node:test");
const P = require(process.env.WALK_PLASMA_MUTANT || "../viewer/walk_plasma_lab.js");
const fixture = require("./fixtures/walk_plasma_lab.json");
const Q = 1n << 30n, densities = [1, 2, 3], modes = ["full", "feedback-off", "phase-off"];
const hex = x => x.toString(16);
const line = values => JSON.stringify(values) + "\n";
const digest = values => createHash("sha256").update(line(values)).digest("hex");
const row = ({t, a, L, B, U, V, W, I, psi}) =>
  [Number(t), Number(a), ...[L, B, U, V, W, I, ...psi.flat()].map(hex)];
const weight = ([x, y]) => x*x + y*y;

test("AE rounding", () => {
  assert.throws(() => P.nearestEven(1n, 0n), RangeError);
  assert.throws(() => P.nearestEven(1n, -1n), RangeError);
  for (const sign of [-1n, 1n]) {
    const h = 1n << 4096n;
    assert.deepEqual([1n, 3n, 5n, 7n].map(n => P.nearestEven(sign*n, 2n)),
      [0n, 2n*sign, 2n*sign, 4n*sign]);
    assert.equal(P.nearestEven(sign*(h + 1n), 2n*h), sign);
    assert.equal(P.nearestEven(sign*(h - 1n), 2n*h), 0n);
  }
});

test("AE link", () => {
  const edge = Q/256n;
  for (const a of [-edge, -3217n, 0n, 1n, edge]) {
    const [b, c, d] = P.link(a);
    assert.deepEqual([b, c, d], [4n*Q*Q - a*a, 4n*Q*a, 4n*Q*Q + a*a]);
    assert.equal(b*b + c*c, d*d);
  }
  for (const a of [-edge - 1n, edge + 1n]) assert.throws(() => P.link(a), RangeError);
});

test("AE injection", () => {
  const u = P.start(3, "full");
  assert.deepEqual([u.s, u.mode, u.t, u.a, u.L, u.B, u.U, u.V, u.W, u.I],
    [3n, "full", 0n, 0n, 1n, 131072n, 1n, 0n, 0n, 0n]);
  assert.deepEqual(u.psi, [[1n, 0n], [0n, -1n], [1n, 0n], [0n, -1n]]);
  for (const s of [0, 4, true, "2"]) assert.throws(() => P.start(s, "full"));
  assert.throws(() => P.start(1, "disconnected"));
  assert.throws(() => P.step({...u, t: 1057n}), RangeError);
});

test("AE first hop", () => {
  const a = -3217n, b = 4n*Q*Q - a*a, c = 4n*Q*a, d = 4n*Q*Q + a*a;
  const u = P.start(1, "full");
  u.psi.forEach(Object.freeze);
  Object.freeze(u.psi);
  const x = P.step(Object.freeze(u));
  assert.deepEqual([x.t, x.a, x.L, x.U, x.V], [1n, a, d, 2n*d*d, -710n*d*d]);
  assert.deepEqual(x.psi, [[c-b, -b-c], [c-b, b+c], [b+c, b-c], [b+c, c-b]]);
  assert.deepEqual(P.velocity(x), [0n, 8n*d*d]);
});

test("AE second hop", () => {
  const [b, c, d] = P.link(-3217n);
  for (const s of densities) {
    const u = P.step(P.step(P.start(s, "full")));
    const [dx, mass] = P.velocity(u);
    assert.ok(dx > 0n);
    assert.equal(dx*d*d, -b*c*mass);
    assert.equal((u.B/131072n - u.U)*64n*mass, BigInt(s*s)*dx*u.B);
  }
});

test("AE accounts", () => {
  for (const mode of modes) {
    let u = P.start(3, mode);
    for (let t = 1; t <= 24; t++) {
      const old = u;
      u = P.step(u);
      const [e, n, w, south] = u.psi.map(weight);
      const dx = e - w, mass = e + n + w + south, j = 4608n*dx;
      assert.equal(dx, south - n);
      assert.deepEqual(P.velocity(u), [dx, mass]);
      assert.equal(mass << 15n, u.B);
      assert.equal(u.B, (u.L*u.L) << BigInt(t + 17));
      assert.equal(u.I, -j);
      assert.equal(u.W + u.U*u.U, (u.B >> 17n)**2n);
      assert.equal(old.U*(u.B/old.B) - u.U, mode === "feedback-off" ? 0n : j);
    }
  }
});

test("AE controls", () => {
  const [live, probe, silent] = modes.map(mode => P.step(P.step(P.start(2, mode))));
  assert.equal(live.U < (live.B >> 17n), true);
  assert.deepEqual(probe.psi, live.psi);
  assert.ok(probe.V < 0n && probe.I < 0n);
  assert.deepEqual([silent.a, silent.V, silent.I], [0n, 0n, 0n]);
  for (const u of [probe, silent]) {
    assert.equal(u.U << 17n, u.B);
    assert.equal(u.W, 0n);
  }
});

test("AE interpolation", () => {
  const sample = (U, next) => P.crossing({t: 5n, U, B: 7n}, {t: 6n, U: next, B: 35n});
  assert.deepEqual(sample(3n, -10n), [140n, 25n]);
  assert.deepEqual(sample(1n, 0n), [30n, 5n]);
  for (const args of [[0n, -1n], [-1n, 1n], [2n, 1n]]) assert.equal(sample(...args), null);
});

test("AE mean", () => {
  assert.equal(P.meanInterval([]), null);
  assert.equal(P.meanInterval([[3n, 2n]]), null);
  assert.deepEqual(P.meanInterval([[3n, 2n], [5n, 1n], [34n, 3n]]), [59n, 12n]);
  assert.equal(P.tenths(null), null);
  const h = 1n << 4096n;
  assert.equal(P.tenths([749n*h, 20n*h]), 375);
  assert.equal(P.tenths([749n*h - 1n, 20n*h]), 374);
});

// Stop before a reversed feedback sign can hit the link guard. We want
// incorrect numbers to trigger an assertion, never a crash.
test("AE samples", () => {
  for (const ref of fixture.cases) {
    let u = P.start(ref.s, ref.mode);
    for (let t = 0; t <= 32; t++) {
      if (t) u = P.step(u);
      assert.deepEqual(P.plotPoint(u), ref.plot[t], ref.mode + " tick " + t);
    }
  }
});

test("AE preview", () => {
  const ref = fixture.cases.find(r => r.mode === "full" && r.s === 3);
  const view = P.trace(3, "full", 32);
  assert.deepEqual(view.plot, ref.plot.slice(0, 33));
  assert.equal(view.count, 1);
  assert.equal(P.trace(1, "feedback-off", 32).periodTenths, null);
});

function replay(ref) {
  const {s, mode} = ref;
  const label = s + " " + mode, stream = createHash("sha256");
  const times = [], snaps = [], abs = x => x < 0n ? -x : x;
  let u = P.start(s, mode), peak = [0n, 1n], down, up;
  for (let t = 0; t <= fixture.ticks; t++) {
    const prev = u;
    if (t) u = P.step(prev);
    const where = label + " at " + t;
    assert.deepEqual([u.s, u.mode, u.t], [BigInt(s), mode, BigInt(t)], where);
    assert.equal(typeof u.a, "bigint");
    assert.ok(abs(u.a) <= Q/256n);
    const encoded = row(u);
    stream.update(line(encoded));
    if ([0, 1, 2, 4, 16].includes(t)) snaps.push(encoded);
    const [e, n, w, south] = u.psi.map(weight);
    const dx = e - w, m = e + n + w + south;
    assert.equal(dx, south - n, where);
    assert.equal(m << 15n, u.B, where);
    assert.equal(u.I, -512n*BigInt(s*s)*dx, where);
    assert.equal(u.W + u.U*u.U, (u.B >> 17n)**2n, where);
    if (mode !== "full") assert.equal(u.U << 17n, u.B, where);
    if (mode === "phase-off") assert.equal(dx, 0n, where);
    if (mode !== "phase-off" && t === 2) assert.ok(dx > 0n, where);
    if (t <= 64 && abs(dx)*peak[1] > peak[0]*m) peak = [abs(dx), m];
    if (!t) continue;
    const cross = P.crossing(prev, u);
    assert.equal(cross !== null, prev.U > 0n && u.U <= 0n, where);
    if (cross) {
      times.push(cross);
      down ??= [BigInt(t), dx, m];
    }
    if (prev.U < 0n && u.U >= 0n) up ??= dx;
  }
  assert.deepEqual(snaps, ref.snapshots, label);
  assert.equal(stream.digest("hex"), ref.traceSha256, label);
  const full = mode === "full", T = P.meanInterval(times);
  assert.equal(times.length, full ? [9, 18, 28][s - 1] : 0, label);
  assert.equal(times.length, ref.count, label);
  assert.equal(T && digest(T.map(hex)), ref.periodSha256, label);
  assert.equal(P.tenths(T), full ? [1133, 565, 375][s - 1] : null, label);
  assert.equal(P.tenths(T), ref.periodTenths, label);
  const view = P.trace(s, mode, fixture.window);
  assert.equal(view.plot.length, 257);
  assert.deepEqual(view.plot, ref.plot, label);
  assert.equal(view.count, ref.windowCount, label);
  assert.equal(view.periodTenths, ref.windowTenths, label);
  if (full) {
    const [t, dx, m] = down, [num, den] = T;
    assert.ok(num > 0n && den > 0n);
    assert.ok(abs(4n*t*den - num) <= 8n*den, label + " quarter period");
    assert.ok(dx > 0n && peak[0] > 0n);
    // Post-run regression. AE-1 predicted all three would clear 80%.
    const clearsGate = 5n*dx*peak[1] >= 4n*m*peak[0];
    assert.equal(clearsGate, s !== 3, label + " registered velocity gate");
    assert.equal(1000000n*dx*peak[1]/(m*peak[0]), [952009n, 895625n, 728699n][s - 1]);
    assert.ok(up < 0n, label + " return");
  } else assert.equal(T, null);
  return T;
}

// Mutants must pass loading and face every short witness above. A stale embed or
// a different digest alone can never qualify as a behavioral kill.
if (!process.env.WALK_PLASMA_MUTANT) {
  test("AE offline module", () => {
    const read = file => readFileSync(join(__dirname, "../viewer", file), "utf8");
    const parts = read("explorer.html").split('<script id="walk_plasma_lab">\n');
    assert.equal(parts.length, 2);
    assert.equal(parts[1].split("</script>")[0], read("walk_plasma_lab.js"));
  });

  test("AE short prediction missed at 1/64", () => {
    // Post-run regression. Preserve the miss. Three crossings supply just two intervals.
    const full = fixture.cases.filter(r => r.mode === "full");
    const missed = full.filter(r => r.windowTenths !== r.periodTenths);
    assert.deepEqual(missed.map(r => r.s), [1]);
    assert.deepEqual([missed[0].windowCount, missed[0].windowTenths, missed[0].periodTenths], [3, 1134, 1133]);
  });

  test("AE full histories and inverse square root comparison", () => {
    assert.deepEqual([fixture.ticks, fixture.window, fixture.cases.length], [1024, 256, 9]);
    const periods = [];
    for (const s of densities) {
      for (const mode of modes) {
        const ref = fixture.cases.find(r => r.s === s && r.mode === mode);
        assert.ok(ref, s + " " + mode);
        const period = replay(ref);
        if (mode === "full") periods.push(period);
      }
    }
    const [[p, q]] = periods;
    for (let i = 1; i < periods.length; i++) {
      const [a, b] = periods[i - 1], [c, d] = periods[i];
      assert.ok(a*d > c*b);
      const diff = BigInt(i + 1)*c*q - p*d;
      assert.ok(100n*(diff < 0n ? -diff : diff) <= p*d);
    }
  });
}
