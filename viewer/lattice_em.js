/* LatticeEM v0.1 / v0.2 with the v0.3 external sheet. See docs/contracts/CONTRACT_LatticeEM_*.
 * Flat, x-fastest planes. Only dimensions, indices and the ruleset use safe JS Numbers.
 * Keep BigInts in normal arrays so an out-of-range result cannot silently wrap.
 */
(function (root) {
  "use strict";
  const node = typeof module !== "undefined" && module.exports;
  const ledger = node ? require("./stledger.js") : root.STLedger;
  const DRIFT = 2, PLASMA = 0x454d0002, MASS = 1n << 32n, LIMIT = 1n << 63n;
  const planes = ["ex", "ey", "bz", "pos", "neg", "px", "py"];
  const min = (a, b) => a < b ? a : b;

  function roundEven(x, den) {
    if (typeof x !== "bigint" || typeof den !== "bigint" || den <= 0n)
      throw new TypeError("expected BigInt numerator and positive BigInt denominator");
    // BigInt division truncates toward zero. Round the magnitude, then restore its sign.
    const a = x < 0n ? -x : x, twice = 2n * (a % den);
    let q = a / den;
    if (twice > den || (twice === den && (q & 1n))) q++;
    return x < 0n ? -q : q;
  }

  function size(width, height, ruleset) {
    if (ruleset !== DRIFT && ruleset !== PLASMA) throw new RangeError("unknown EM ruleset");
    if (!Number.isSafeInteger(width) || !Number.isSafeInteger(height) ||
        width < 3 || height < 3 || width * height > 0xffffffff)
      throw new RangeError("invalid EM dimensions");
    return width * height;
  }

  function planeSize(key, ruleset, n) {
    return ruleset === DRIFT && (key === "px" || key === "py") ? 0 : n;
  }

  function vacuum(width, height, ruleset = DRIFT) {
    const n = size(width, height, ruleset);
    const s = { width, height, ruleset, tick: 0n };
    for (const key of planes) s[key] = Array(planeSize(key, ruleset, n)).fill(0n);
    return s;
  }

  // Visit each node with its periodic neighbours in donor priority order.
  function sites({ width: w, height: h }, visit) {
    const n = w * h;
    for (let k = 0; k < n; k++) {
      const x = k % w;
      visit(k, x === w - 1 ? k + 1 - w : k + 1, (k + w) % n,
            x === 0 ? k - 1 + w : k - 1, (k + n - w) % n);
    }
  }

  function int64(x) {
    if (typeof x !== "bigint") throw new TypeError("expected BigInt");
    if (x < -LIMIT || x >= LIMIT) throw new RangeError("outside signed int64");
  }

  function validate(s) {
    const n = size(s.width, s.height, s.ruleset), plasma = s.ruleset === PLASMA;
    if (typeof s.tick !== "bigint" || s.tick < 0n || s.tick >= (plasma ? 2n * LIMIT : LIMIT))
      throw new RangeError("invalid tick");
    for (const key of planes) {
      const len = planeSize(key, s.ruleset, n);
      if (!Array.isArray(s[key]) || s[key].length !== len) throw new RangeError("invalid plane " + key);
      for (const x of s[key]) int64(x);
    }
    sites(s, (k, right, up) => {
      if (s.pos[k] < 0n || s.neg[k] < 0n) throw new RangeError("negative count");
      if (!plasma) return;
      if (s.pos[k] > MASS) throw new RangeError("ion density exceeds MASS");
      if ((s.px[k] && !min(s.pos[k], s.pos[right])) || (s.py[k] && !min(s.pos[k], s.pos[up])))
        throw new RangeError("momentum on an inactive link");
    });
  }

  function step(s, sheet = null, current = null) {
    validate(s);
    const { width, height, ruleset, tick } = s, plasma = ruleset === PLASMA;
    if (sheet !== null) {
      if (typeof sheet !== "object" || Array.isArray(sheet) || !Number.isSafeInteger(sheet.column))
        throw new TypeError("expected a sheet with an integer column");
      if (!plasma || sheet.column < 0 || sheet.column >= width)
        throw new RangeError("sheet requires a plasma box and an in-range column");
      int64(sheet.increment);
    }
    const t = { width, height, ruleset, tick: tick + 1n };
    for (const key of planes) t[key] = s[key].slice();
    const zeros = () => Array(width * height).fill(0n);
    const jx = zeros(), jy = zeros(), rx = plasma && zeros(), ry = plasma && zeros();
    // CoupledBlock adds conventional walk current. Accumulate with electron grants
    // in wide integers before checking the complete Ampere sum. Never spend a
    // walk charge as an electron or modify the caller's current arrays.
    if (current !== null) {
      if (!plasma || sheet !== null) throw new RangeError("walk current needs an undriven plasma grid");
      for (const [input, total] of [[current.jx, jx], [current.jy, jy]]) {
        if (!Array.isArray(input) || input.length !== total.length) throw new RangeError("current shape");
        for (let k = 0; k < input.length; k++) {
          if (typeof input[k] !== "bigint") throw new TypeError("expected BigInt current");
          total[k] = input[k];
        }
      }
    }

    // Faraday and the plasma kick both read the old E.
    sites(s, (k, right, up) => {
      const curl = s.ey[right] - s.ey[k] - s.ex[up] + s.ex[k];
      t.bz[k] -= roundEven(curl, 4n);
      if (!plasma) return;
      const nx = min(s.pos[k], s.pos[right]), ny = min(s.pos[k], s.pos[up]);
      if (nx) t.px[k] -= s.ex[k];
      if (ny) t.py[k] -= s.ey[k];
      rx[k] = roundEven(nx * t.px[k], MASS);
      ry[k] = roundEven(ny * t.py[k], MASS);
    });

    sites(s, (k, right, up, left, down) => {
      const dest = [right, up, left, down];
      // Use the same crossings for charge and conventional current. A reversed
      // crossing belongs to the neighbour's outgoing link and changes sign.
      function send(d, amount, sign) {
        const grid = sign > 0n ? t.pos : t.neg, j = d % 2 ? jy : jx;
        grid[k] -= amount;
        grid[dest[d]] += amount;
        if (d < 2) j[k] += amount * sign;
        else j[dest[d]] -= amount * sign;
      }
      if (plasma) {
        let remaining = s.neg[k]; // Arrivals cannot be spent on this tick.
        const requests = [rx[k], ry[k], -rx[left], -ry[down]];
        for (let d = 0; d < 4 && remaining; d++) {
          if (requests[d] <= 0n) continue;
          const count = min(remaining, requests[d]);
          send(d, count, -1n);
          remaining -= count;
        }
      } else if (s.pos[k] || s.neg[k]) {
        const fields = [s.ex[k], s.ey[k], -s.ex[left], -s.ey[down]];
        function drift(sign) {
          let best = 0;
          for (let d = 1; d < 4; d++) if (sign * fields[d] > sign * fields[best]) best = d;
          if (sign * fields[best] >= 2n) send(best, 1n, sign);
        }
        if (s.pos[k]) drift(1n);
        if (s.neg[k]) drift(-1n);
      }
    });

    // Ampere. Only the complete successor (including the sheet) must fit int64.
    sites(s, (k, right, up, left, down) => {
      t.ex[k] += t.bz[k] - t.bz[down] - jx[k];
      t.ey[k] += t.bz[left] - t.bz[k] - jy[k];
      if (sheet && k % width === sheet.column) t.ey[k] += sheet.increment;
    });
    validate(t);
    return t;
  }

  function stateRoot(s) {
    validate(s);
    const count = s.ruleset === PLASMA ? 7 : 5;
    const data = new Uint8Array(8 * (4 + count * s.width * s.height));
    const view = new DataView(data.buffer);
    let offset = 0;
    for (const v of [s.ruleset, s.width, s.height, s.tick]) {
      view.setBigUint64(offset, BigInt(v), true);
      offset += 8;
    }
    for (const key of planes) { // Drift has empty momentum arrays, contributing zero bytes.
      for (const v of s[key]) {
        view.setBigInt64(offset, v, true);
        offset += 8;
      }
    }
    return ledger.hex(ledger.blake2b256("st-em-root", data));
  }

  const api = { DRIFT, PLASMA, MASS, vacuum, step, stateRoot, roundEven, sites };
  if (node) module.exports = api;
  else root.LatticeEM = api;
})(globalThis);
