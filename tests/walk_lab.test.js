/* YE-1. Independent JS starts, no resetting the walk to a Python successor. */
"use strict";
const assert = require("node:assert/strict");
const { test } = require("node:test");
const fs = require("node:fs");
const path = require("node:path");
const lab = require("../viewer/walk_lab.js");
const EM = require("../viewer/lattice_em.js");
const fixtures = require("./fixtures/walk_lab.json");
const lengths = { one: 5, two: 5, onePlasma: 5, twoPlasma: 5, minus: 17, plus: 17, straight: 17, wide: 2 };
const fields = ["ex", "ey", "bz", "pos", "neg", "px", "py"];
const K = 4n ** 12n, a = (1n << 27n) + 1n;

function freeze(o) {
  if (o && typeof o === "object" && !Object.isFrozen(o)) {
    for (const child of Object.values(o)) freeze(child);
    Object.freeze(o);
  }
  return o;
}

function compare(actual, encoded, n, where) {
  assert.equal(actual.length, n, where);
  const expected = Array(n).fill(0n);
  let previous = -1;
  for (const pair of encoded ? encoded.split(" ") : []) {
    const [index, value] = pair.split(":");
    const i = Number(index);
    assert.ok(Number.isInteger(i) && previous < i && i < n && BigInt(value) !== 0n, where);
    expected[i] = BigInt(value);
    previous = i;
  }
  for (let i = 0; i < n; i++) assert.equal(actual[i], expected[i], where + "[" + i + "]");
}

test("offline sources and coverage", () => {
  assert.deepEqual(Object.keys(fixtures).sort(), Object.keys(lengths).sort());
  const read = name => fs.readFileSync(path.join(__dirname, "../viewer", name), "utf8");
  const html = read("explorer.html");
  for (const name of ["stledger", "lattice_em", "walk_lab"]) {
    const parts = html.split('<script id="' + name + '">\n');
    assert.equal(parts.length, 2);
    assert.equal(parts[1].split("</script>")[0], read(name + ".js"), name);
  }
});

for (const [name, length] of Object.entries(lengths)) {
  test("Python parity " + name, () => {
    const ref = fixtures[name];
    assert.equal(ref.length, length);
    let s = lab.initial(name);
    for (let t = 0; t < length; t++) {
      if (t) s = lab.advance(freeze(s));
      const f = ref[t], em = s.em, n = em.width * em.height, label = name + " tick " + t + " ";
      assert.equal(em.tick, BigInt(t));
      assert.equal(em.tick, BigInt(f.tick));
      assert.equal(s.units, BigInt(f.units));
      for (const key of fields) compare(em[key], f[key], n, label + key);
      assert.equal(EM.stateRoot(em), f.root, label + "EM root");
      for (const key of ["ax", "ay", "background"]) compare(s[key], f[key], n, label + key);
      assert.equal(s.walks.length, f.walks.length);
      s.walks.forEach((w, i) => {
        const r = f.walks[i], prefix = label + "walk " + i + " ";
        for (const key of ["q", "n0", "mixes", "scale"]) assert.equal(w[key], BigInt(r[key]), prefix + key);
        compare(w.cells.flat(2), r.cells, 8 * n, prefix + "channels");
        const raw = w.cells.reduce((v, c) => v + lab.weight(c), 0n);
        assert.equal(raw, BigInt(r.weight));
        assert.equal(raw, w.n0 << w.mixes);
        assert.equal(raw * w.scale, s.units * w.q * w.n0);
      });
      // Compute divergence independently, including genesis and both mobile signs.
      for (let k = 0; k < n; k++) {
        const left = k % em.width ? k - 1 : k + em.width - 1;
        const down = (k + n - em.width) % n;
        const rho = s.walks.reduce((v, w) => v + w.scale * lab.weight(w.cells[k]), s.background[k]);
        assert.equal(em.ex[k] - em.ex[left] + em.ey[k] - em.ey[down],
          em.pos[k] - em.neg[k] + rho, label + "Gauss at " + k);
      }
    }
  });
}

test("detector swap", () => {
  for (const name of ["one", "two", "onePlasma", "twoPlasma"]) {
    const path = lab.history(name), on = name.startsWith("two"), k = on ? 8n : 0n;
    for (let i = 0; i < 25; i++) {
      assert.equal(path[1].em.ex[i], i % 5 === 4 ? 4n * k : 0n);
      assert.equal(path[1].em.ey[i], i >= 20 ? k : 0n);
    }
    const back = path[2].walks[0].cells[0];
    assert.deepEqual(back.slice(0, 2), [[2n, 0n], [on ? -1n : 1n, 0n]]);
    const w = path[3].walks[0], east = lab.weight(w.cells[1]), north = lab.weight(w.cells[5]);
    assert.deepEqual([east, north], on ? [1n, 9n] : [9n, 1n]);
    assert.equal(w.n0 << w.mixes, 50n);
    assert.equal(w.cells.reduce((sum, c) => sum + lab.weight(c), 0n) - east - north, 40n);
    assert.equal(path[4].em.bz[0], on ? -11n : 0n);
  }
});

test("first arrivals", () => {
  for (const [name, sign] of [["minus", -1n], ["plus", 1n], ["straight", 0n]]) {
    const path = lab.history(name);
    assert.equal(path.length, 17);
    for (const x of [15, 16]) {
      assert.equal(path[4].em.ex[16 * 33 + x], sign * K);
      for (let d = 0; d < 12; d++) {
        const north = (16 + d) * 33 + x, south = (15 - d) * 33 + x;
        const value = -sign * (K / 4n ** BigInt(d + 1));
        for (let t = 0; t < 5 + d; t++) {
          assert.equal(path[t].em.bz[north], 0n);
          assert.equal(path[t].em.bz[south], 0n);
        }
        const em = path[5 + d].em;
        assert.equal(em.bz[north], value);
        assert.equal(em.bz[south], -value);
        assert.equal(em.ex[north + 33], -value);
      }
    }
    if (!sign) for (const { em } of path) for (const k of ["ex", "ey", "bz"]) assert.ok(em[k].every(v => v === 0n));
    if (sign === -1n) {
      assert.deepEqual(path.slice(12).map(({ em }, i) => em.bz[(23 + i) * 33 + 16]), [256n, 64n, 16n, 4n, 1n]);
      const last = freeze(path[16]);
      assert.throws(() => lab.advance(last), /divisible by four/);
    }
  }
});

test("oriented seams", () => {
  const s = lab.initial("wide");
  const w = lab.transport(s, s.walks[0], s.ax, s.ay);
  assert.deepEqual(w.cells[2][2], [0n, -a]);
  assert.deepEqual(w.cells[9][3], [-1n, 0n]);
  const { em } = lab.advance(s);
  assert.equal(em.ex[2], 4n * a * a);
  assert.equal(em.ey[9], 4n);
});

test("edge currents", () => {
  const s = lab.initial("wide"), w = s.walks[0];
  const flux = lab.current(s.em, lab.transport(s, w, s.ax, s.ay));
  assert.equal(flux.jx[2], -4n * a * a);
  assert.equal(flux.jy[9], -4n);
  w.cells[1][0] = [3n, 4n];
  w.cells[3][1] = [2n, 0n];
  w.cells[0][2] = [1n, -1n];
  w.cells[0][3] = [3n, 0n];
  const { jx, jy } = lab.current(s.em, w);
  assert.equal(jx[0], 4n * (25n - 2n));
  assert.equal(jy[0], 4n * (4n - 9n));
});

test("link lag", () => {
  assert.deepEqual(lab.links([1n, 2n], [4n, -4n]), [0n, 3n]);
  assert.deepEqual(lab.links([0n, 0n], [4n, 8n]), [3n, 2n]);
  assert.throws(() => lab.links([0n], [-1n]), /divisible by four/);
});

test("mix and scale", () => {
  const s = lab.initial("two"), w = s.walks[0];
  s.em.tick = 2n;
  w.cells[0] = [[2n, 1n], [-1n, 3n], [4n, -2n], [1n, 6n]];
  const next = lab.transport(s, w, s.ax, s.ay);
  assert.equal(next.scale, 4n);
  assert.equal(next.mixes, 1n);
  assert.deepEqual(next.cells[1][0], [1n, 4n]);
  assert.deepEqual(next.cells[5][1], [3n, -2n]);
  assert.deepEqual(next.cells[4][2], [5n, 4n]);
  assert.deepEqual(next.cells[20][3], [3n, -8n]);
  w.scale = 3n;
  assert.throws(() => lab.transport(s, w, s.ax, s.ay), /fractional charge/);
});

test("strip reversal", () => {
  const s = lab.initial("two");
  s.em.tick = 1n;
  s.walks[0].cells[0] = [[3n, 0n], [4n, 0n], [2n, 0n], [1n, 0n]];
  const w = lab.transport(s, s.walks[0], s.ax, s.ay);
  assert.deepEqual([w.cells[1][0], w.cells[5][1], w.cells[4][2], w.cells[20][3]],
    [[2n, 0n], [1n, 0n], [3n, 0n], [4n, 0n]]);
});

test("turn routing", () => {
  const k = 16 * 33 + 16;
  for (const name of ["minus", "plus", "straight"]) {
    const s = lab.initial(name);
    for (const w of s.walks) {
      w.cells[k][0] = [1n, 0n];
      const moved = lab.transport(s, w, s.ax, s.ay);
      const turns = name === (w.q === 1n ? "plus" : "minus");
      assert.equal(lab.weight(moved.cells[k - 1]), turns ? 1n : 0n);
      assert.equal(lab.weight(moved.cells[k + 1]), turns ? 0n : 1n);
      assert.equal(lab.weight(moved.cells[k - 2]), 1n);
    }
  }
});

test("signed scale", () => {
  assert.deepEqual(lab.initial("minus").walks.map(w => w.scale), [K, -K]);
  assert.deepEqual(lab.initial("straight").walks.map(w => w.scale), [K, -K]);
  assert.equal(lab.initial("one").walks[0].q, 1n);
  assert.equal(lab.initial("one").walks[0].scale, 0n);
});

test("whole Ampere sum", () => {
  const em = EM.vacuum(3, 3, EM.PLASMA), top = (1n << 63n) - 1n;
  const jx = Array(9).fill(0n), jy = Array(9).fill(0n);
  em.bz[0] = top;
  em.bz[6] = -top;
  jx[0] = top + 1n;
  jy[1] = 2n;
  const after = EM.step(freeze(em), null, freeze({ jx, jy }));
  assert.equal(after.ex[0], top - 1n);
  assert.equal(after.ey[1], top - 2n);
  assert.throws(() => EM.step(em, null, { jx: Array(9).fill(0n), jy }), /int64/);
  assert.throws(() => EM.step(em, null, { jx: [1n], jy }), /shape/);
  assert.throws(() => EM.step(em, null, { jx: Array(9).fill(0), jy }), TypeError);
});
