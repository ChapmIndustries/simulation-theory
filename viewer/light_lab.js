/* Two pairs of live experiments. The table, geometry and time windows are fixed in
 * runs/2026-12-25_explorer_lesson8_REGISTRATION.md. The meter never feeds the step. */
(function (root) {
  "use strict";
  const node = typeof module !== "undefined" && module.exports;
  const em = node ? require("./lattice_em.js") : root.LatticeEM;
  const width = 224, origin = 24, probe = 24;
  const period = { low: 32, high: 16 };
  const quarter = [0n, 818268n, 1605091n, 2330230n, 2965821n, 3487436n, 3875032n, 4113712n, 4194304n];
  const pulse = { names: ["vacuum", "plasma"], end: 128 };
  const sources = { names: ["low", "high"], end: 320 };

  function bell(z) {
    const a = 4096n - z * z;
    return a > 0n ? a ** 4n : 0n;
  }

  function initial(name) {
    if (!pulse.names.includes(name) && !sources.names.includes(name)) throw new RangeError("unknown run");
    const s = em.vacuum(width, 3, name === "vacuum" ? em.DRIFT : em.PLASMA);
    if (s.ruleset === em.PLASMA) {
      s.pos.fill(em.MASS / 16n);
      s.neg.fill(em.MASS / 16n);
    }
    if (pulse.names.includes(name)) {
      for (let i = 0; i < s.ey.length; i++) {
        const z = 4n * BigInt(i % width - origin);
        s.ey[i] = bell(z) >> 26n;
        s.bz[i] = bell(z + 3n) >> 27n;
      }
    }
    return s;
  }

  function advance(s, name) {
    if (pulse.names.includes(name)) return em.step(s);
    if (!sources.names.includes(name)) throw new RangeError("unknown run");
    const n = s.tick, m = n < 96n ? n : 96n;
    const i = Number(n * (32n / BigInt(period[name])) % 32n);
    const r = i % 16, sample = quarter[r <= 8 ? r : 16 - r];
    const level = sample * m * m * (288n - 2n * m) / (96n ** 3n);
    return em.step(s, { column: 0, increment: i < 16 ? level : -level });
  }

  // Read-only diagnostics. In these transverse runs all three rows are identical.
  function peak(s) {
    const abs = x => x < 0n ? -x : x;
    let best = 0;
    for (let x = 1; x < width; x++) if (abs(s.ey[x]) > abs(s.ey[best])) best = x;
    return best - origin;
  }

  // Accumulate two quadratures of the chosen rhythm from the pre-step fields.
  // Each value used for drawing stays separate from the integer state.
  function meter(name) {
    const re = new Float64Array(width), im = new Float64Array(width);
    let weight = 0;
    return {
      sample(s) {
        const n = Number(s.tick);
        if (n < 128 || n >= sources.end) return;
        const w = Math.sin(Math.PI * (n - 128) / 192) ** 4, a = 2 * Math.PI * n / period[name];
        const c = w * Math.cos(a), b = w * Math.sin(a);
        for (let x = 0; x < width; x++) {
          const e = Number(s.ey[x]);
          re[x] += c * e;
          im[x] += b * e;
        }
        weight += w;
      },
      amplitude(x) { return 2 * Math.hypot(re[x], im[x]) / weight; },
    };
  }

  function experiment(mode) {
    const runs = mode.names.map(name => ({ name, s: initial(name), meter: mode === sources ? meter(name) : null }));
    return {
      runs,
      get tick() { return Number(runs[0].s.tick); },
      step() {
        if (this.tick >= mode.end) return;
        for (const run of runs) {
          if (run.meter) run.meter.sample(run.s);
          run.s = advance(run.s, run.name);
        }
      },
    };
  }

  const api = { pulse, sources, origin, probe, initial, advance, peak, experiment };
  if (node) module.exports = api;
  else root.LightLab = api;
})(globalThis);
