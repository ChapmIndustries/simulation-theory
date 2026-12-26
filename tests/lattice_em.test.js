// Run from the repository root with node --test. All reference data come from Python.
"use strict";
const { test } = require("node:test");
const { strict: assert } = require("node:assert");
const em = require("../viewer/lattice_em.js");
const fixture = require("./fixtures/lattice_em.json");

const planes = ["ex", "ey", "bz", "pos", "neg", "px", "py"];
const modes = ["drift", "plasma", "sheet"];
const wide = (1n << 53n) + 1n;
const limit = 1n << 63n;
const plasma = () => em.vacuum(3, 3, em.PLASMA);

function integer(s) {
  assert.match(s, /^(0|-?[1-9][0-9]*)$/);
  return BigInt(s);
}

function unpack(s) {
  return s === "" ? [] : s.split(" ").map(integer);
}

test("fixture coverage", () => {
  assert.equal(fixture.seed, "0x584320261225");
  assert.equal(fixture.cases.length, 216);
  assert.equal(new Set(fixture.cases.map(c => c.frames[0].root)).size, 216);
  assert.equal(em.DRIFT, 2);
  assert.equal(em.PLASMA, 0x454d0002);
  assert.equal(em.MASS, 1n << 32n);
  const sizes = [[3, 3], [3, 4], [4, 3], [4, 5], [5, 4], [5, 3]];
  for (const [index, c] of fixture.cases.entries()) {
    const i = Math.floor(index / 3);
    assert.equal(c.mode, modes[index % 3]);
    assert.deepEqual([c.width, c.height], sizes[i % 6]);
    assert.equal(c.ruleset, c.mode === "drift" ? em.DRIFT : em.PLASMA);
    assert.equal(c.frames.length, 6);
    assert.equal(c.sheets.length, 5);
    const end = c.mode === "drift" ? limit : 2n * limit;
    assert.equal(integer(c.frames[0].tick), [0n, wide, end - 6n][Math.floor(i / 6) % 3]);
    if (c.mode === "sheet") {
      const [a, b, none, zero, big] = c.sheets;
      assert.equal(a[0], 0);
      assert.ok(integer(a[1]) > 0n && integer(a[1]) <= 17n);
      assert.equal(b[0], c.width - 1);
      assert.ok(integer(b[1]) < 0n && integer(b[1]) >= -17n);
      assert.equal(none, null);
      assert.deepEqual(zero, [big[0], "0"]);
      assert.equal(integer(big[1]), i % 2 ? -wide : wide);
    } else {
      assert.ok(c.sheets.every(sheet => sheet === null));
    }
  }
});

function checkFrame(c, s, frame, label) {
  assert.equal(s.width, c.width, label + " width");
  assert.equal(s.height, c.height, label + " height");
  assert.equal(s.ruleset, c.ruleset, label + " ruleset");
  assert.equal(s.tick, integer(frame.tick), label + " tick");
  let count = 0;
  for (const key of planes) {
    const expected = unpack(frame[key]);
    const empty = c.ruleset === em.DRIFT && (key === "px" || key === "py");
    assert.equal(expected.length, empty ? 0 : c.width * c.height, label + " fixture " + key);
    assert.equal(s[key].length, expected.length, label + " length " + key);
    for (const [k, value] of expected.entries()) {
      assert.equal(s[key][k], value, label + " " + key + "[" + k + "]");
    }
    count += expected.length;
  }
  assert.equal(em.stateRoot(s), frame.root, label + " root");
  return count;
}

for (const mode of modes) {
  test("Python parity " + mode, () => {
    const cases = fixture.cases.filter(c => c.mode === mode);
    assert.equal(cases.length, 72);
    let count = 0;
    for (const [i, c] of cases.entries()) {
      // Only genesis loads a fixture state. Feed each JS result into the next step.
      let s = em.vacuum(c.width, c.height, c.ruleset);
      s.tick = integer(c.frames[0].tick);
      for (const key of planes) s[key] = unpack(c.frames[0][key]);
      for (const [n, frame] of c.frames.entries()) {
        for (const key of planes) Object.freeze(s[key]);
        Object.freeze(s);
        count += checkFrame(c, s, frame, mode + " case " + i + " frame " + n);
        if (n === c.sheets.length) break;
        const d = c.sheets[n];
        const sheet = d && Object.freeze({ column: d[0], increment: integer(d[1]) });
        s = em.step(s, sheet);
      }
    }
    assert.equal(count, mode === "drift" ? 31680 : 44352);
  });
}

test("signed half ties", () => {
  for (const sign of [-1n, 1n]) {
    for (const [x, y] of [[2n, 0n], [3n, 1n], [5n, 1n], [6n, 2n], [10n, 2n]]) {
      assert.equal(em.roundEven(sign * x, 4n), sign * y, "round " + sign * x + "/4");
    }
  }
  assert.throws(() => em.roundEven(1n, 0n), TypeError);
  assert.throws(() => em.roundEven(1, 2n), TypeError);
});

test("drift threshold and tie order", () => {
  const s = em.vacuum(3, 3);
  s.pos[0] = 1n;
  s.ex[0] = s.ey[0] = 1n;
  assert.equal(em.step(s).pos[0], 1n);
  s.ex[0] = s.ey[0] = 2n;
  assert.equal(em.step(s).pos[1], 1n, "positive token goes right at tied threshold");
});

test("kick across right seam", () => {
  const s = em.vacuum(5, 3, em.PLASMA);
  s.pos.fill(em.MASS);
  s.neg[9] = 2n;
  s.ex[9] = -2n;
  const t = em.step(s);
  assert.equal(t.px[9], 2n);
  assert.equal(t.neg[5], 2n, "both electrons wrap within row one");
  assert.equal(t.ex[9], 0n);
});

test("donor priority and old stock", () => {
  const s = plasma();
  s.pos.fill(em.MASS);
  s.neg[0] = 5n;
  s.px[0] = s.py[0] = s.px[1] = 2n;
  s.px[2] = s.py[6] = -2n;
  const t = em.step(s);
  assert.equal(t.neg[1], 2n, "first grant stays put until the next tick");
  assert.equal(t.neg[3], 2n);
  assert.equal(t.neg[2], 1n);
  assert.equal(t.neg[6], 0n);
  assert.equal(t.ex[2], -1n, "reverse crossing has opposite current");
});

test("wide request product", () => {
  const s = plasma();
  s.pos.fill(em.MASS / 2n + 1n);
  s.neg[0] = 1n << 53n;
  s.px[0] = wide;
  // The fractional part after dividing by MASS is 1/2 + 2^-32.
  const grant = (1n << 52n) + (1n << 21n) + 1n;
  const t = em.step(s);
  assert.equal(t.neg[1], grant, "round the full product");
  assert.equal(t.ex[0], grant);
});

test("six tick cycle and canonical roots", () => {
  // CONTRACT_LatticeEM_v0.2 section 6. The grids repeat, the tick does not.
  const s = em.vacuum(5, 3, em.PLASMA);
  for (const k of [1, 6, 11]) {
    s.pos.fill(em.MASS, k, k + 3);
    s.neg.fill(em.MASS, k, k + 3);
    s.neg[k] -= 4n;
    s.neg[k + 2] += 4n;
    s.ex[k] = s.ex[k + 1] = 4n;
    s.px[k] = s.px[k + 1] = 2n;
  }
  assert.equal(em.stateRoot(s), "d77cacf057b553ea5f47f35452342665332b8538f546b33113331b0681f9b355");
  let t = s;
  for (let i = 0; i < 6; i++) t = em.step(t);
  for (const key of planes) assert.deepEqual(t[key], s[key]);
  assert.equal(t.tick, 6n);
  assert.equal(em.stateRoot(t), "4dc026051a39f12be2eb456e2191d40458f9e606171261d9e124e9f4368919fe");
});

test("sheet covers a complete column", () => {
  const s = plasma();
  const t = em.step(s, { column: 2, increment: -wide });
  for (const k of [2, 5, 8]) assert.equal(t.ey[k], -wide, "sheet at " + k);
  assert.deepEqual(em.step(s, { column: 0, increment: 0n }), em.step(s));
});

test("sheet can cancel intermediate overflow", () => {
  const s = plasma();
  const max = limit - 1n;
  s.ey.fill(max);
  for (const k of [2, 5, 8]) s.bz[k] = 1n;
  assert.throws(() => em.step(s), RangeError);
  const t = em.step(s, { column: 0, increment: -1n });
  for (const k of [0, 3, 6]) assert.deepEqual(t.ey.slice(k, k + 3), [max, max, max - 1n]);
});

test("inactive links and invalid states", () => {
  const s = plasma();
  s.pos[0] = 1n;
  s.px[0] = 1n;
  assert.throws(() => em.stateRoot(s), RangeError, "inactive x link");
  s.px[0] = 0n;
  s.py[0] = 1n;
  assert.throws(() => em.step(s), RangeError);
  for (const [key, value, error] of [
    ["pos", em.MASS + 1n, RangeError], ["neg", -1n, RangeError], ["ex", 1, TypeError],
    ["bz", -limit - 1n, RangeError], ["ey", limit, RangeError],
  ]) {
    const bad = plasma();
    bad[key][0] = value;
    assert.throws(() => em.stateRoot(bad), error);
  }
  assert.throws(() => em.step({ ...plasma(), ex: [] }), RangeError);
  assert.throws(() => em.vacuum(2, 3), RangeError);
  assert.throws(() => em.vacuum(3, 3, 0), RangeError);
});

test("invalid sheets", () => {
  const s = plasma();
  for (const column of [-1, 3]) assert.throws(() => em.step(s, { column, increment: 1n }), RangeError);
  assert.throws(() => em.step(s, { column: 1n, increment: 1n }), TypeError);
  assert.throws(() => em.step(s, { column: 1, increment: 1 }), TypeError);
  assert.throws(() => em.step(s, { column: 1, increment: limit }), RangeError);
  assert.throws(() => em.step(em.vacuum(3, 3), { column: 0, increment: 0n }), RangeError);
});

test("successor overflow and tick limits", () => {
  const s = plasma();
  s.ey.fill(-limit);
  assert.throws(() => em.step(s, { column: 0, increment: -1n }), RangeError, "underflow");
  for (const [ruleset, end] of [[em.DRIFT, limit], [em.PLASMA, 2n * limit]]) {
    const last = em.vacuum(3, 3, ruleset);
    last.tick = end - 2n;
    const t = em.step(last);
    assert.equal(t.tick, end - 1n);
    assert.throws(() => em.step(t), RangeError);
    assert.throws(() => em.stateRoot({ ...t, tick: end }), RangeError);
  }
});
