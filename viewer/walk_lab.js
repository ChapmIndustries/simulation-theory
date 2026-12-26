/* Lesson 9. Local dynamics only, CONTRACT_CoupledBlock_v0.2 / v0.3.
 * The lesson uses zero temporal gauge. No account or probe feeds a step.
 * The clock, amplitudes, fields, links, weights and currents are BigInts.
 */
(function (root) {
  "use strict";
  const node = typeof module !== "undefined" && module.exports;
  const EM = node ? require("./lattice_em.js") : root.LatticeEM;
  const Z = Object.freeze([0n, 0n]);
  const empty = () => [Z, Z, Z, Z];
  const norm = ([a, b]) => a * a + b * b;
  const weight = coin => norm(coin[0]) + norm(coin[1]) + norm(coin[2]) + norm(coin[3]);
  const total = cells => cells.reduce((n, coin) => n + weight(coin), 0n);
  const mod4 = x => x & 3n;
  const limit = 1n << 63n;

  function initial(name) {
    const pair = ["minus", "plus", "straight"].includes(name);
    const wide = name === "wide";
    if (!pair && !wide && !["one", "two", "onePlasma", "twoPlasma"].includes(name))
      throw new RangeError("unknown walk");
    const w = pair ? 33 : wide ? 3 : 5;
    const em = EM.vacuum(w, wide ? 4 : w, EM.PLASMA);
    if (name.endsWith("Plasma")) {
      em.pos.fill(EM.MASS);
      em.neg.fill(EM.MASS);
    }
    const units = pair ? 4n ** 12n : wide ? 4n : name.startsWith("two") ? 8n : 0n;
    const n = em.ex.length;
    const ax = Array(n).fill(wide ? 1n : 0n), ay = Array(n).fill(wide ? 3n : 0n);
    const walks = (pair ? [1n, -1n] : [1n]).map(q => {
      const cells = Array.from({ length: n }, empty);
      if (pair) cells[16 * w + 13][0] = [1n, 0n];
      else if (wide) {
        cells[0][2] = [(1n << 27n) + 1n, 0n];
        cells[0][3] = [0n, 1n];
      } else {
        for (let i = 0; i < w; i++) {
          cells[i * w][2] = [2n, 0n];
          cells[i][3] = [1n, 0n];
        }
      }
      return { q, cells, n0: total(cells), mixes: 0n, scale: q * units };
    });
    const background = walks[0].cells.map(c => pair ? 0n : -units * weight(c));
    return { name, em, ax, ay, units, walks, background };
  }

  function links(a, e) {
    return a.map((v, k) => {
      if (e[k] % 4n) throw new RangeError("electric link must be divisible by four");
      return mod4(v - e[k] / 4n);
    });
  }

  function rotate([a, b], exponent) {
    switch (mod4(exponent)) {
      case 0n: return [a, b];
      case 1n: return [-b, a];
      case 2n: return [-a, -b];
      case 3n: return [b, -a];
    }
  }

  function mixPair([a, b], [c, d]) {
    return [[a + c, b + d], [a - c, b - d]];
  }

  // Fixed local coins. The packet switch sits at one site for the whole run.
  function transport(s, walk, ax, ay) {
    const { em, name } = s, { q } = walk;
    const strips = em.width === 5;
    const reverse = strips && em.tick === 1n, mix = strips && em.tick === 2n;
    const turn = (name === "minus" && q === -1n) || (name === "plus" && q === 1n);
    if (mix && walk.scale % 2n) throw new RangeError("fractional charge per weight");
    const scale = mix ? walk.scale / 2n : walk.scale;
    const cells = Array.from({ length: em.ex.length }, empty);
    EM.sites(em, (k, right, up, left, down) => {
      const [e, n, w, south] = walk.cells[k];
      let out = walk.cells[k];
      if (reverse) out = [w, south, e, n];
      if (mix) out = [...mixPair(e, n), ...mixPair(w, south)];
      if (turn && k === 16 * em.width + 16) out = [w, n, e, south];
      const dest = [right, up, left, down];
      const phase = [ax[k], ay[k], -ax[left], -ay[down]];
      for (let d = 0; d < 4; d++) {
        if (!norm(out[d])) continue;
        const z = rotate(out[d], q * phase[d]);
        if (z.some(v => v <= -limit || v >= limit)) throw new RangeError("amplitude overflow");
        cells[dest[d]][d] = z;
      }
    });
    return { q, n0: walk.n0, cells, scale, mixes: walk.mixes + (mix ? 1n : 0n) };
  }

  // The east arrival at R and the west arrival here crossed the same link.
  function current(em, { cells, scale }) {
    const jx = [], jy = [];
    EM.sites(em, (k, right, up) => {
      jx[k] = scale * (norm(cells[right][0]) - norm(cells[k][2]));
      jy[k] = scale * (norm(cells[up][1]) - norm(cells[k][3]));
    });
    return { jx, jy };
  }

  function advance(s) {
    const ax = links(s.ax, s.em.ex), ay = links(s.ay, s.em.ey);
    const walks = s.walks.map(w => transport(s, w, ax, ay));
    const jx = Array(ax.length).fill(0n), jy = Array(ay.length).fill(0n);
    walks.forEach((w, i) => {
      const old = s.walks[i], j = current(s.em, w);
      if (total(w.cells) !== (w.n0 << w.mixes)) throw new Error("norm mismatch");
      EM.sites(s.em, (k, right, up, left, down) => {
        const delta = w.scale * weight(w.cells[k]) - old.scale * weight(old.cells[k]);
        if (delta + j.jx[k] - j.jx[left] + j.jy[k] - j.jy[down]) throw new Error("continuity");
        jx[k] += j.jx[k];
        jy[k] += j.jy[k];
      });
    });
    const em = EM.step(s.em, null, { jx, jy });
    EM.sites(em, (k, right, up, left, down) => {
      const rho = walks.reduce((r, w) => r + w.scale * weight(w.cells[k]), s.background[k]);
      if (em.ex[k] - em.ex[left] + em.ey[k] - em.ey[down] !== em.pos[k] - em.neg[k] + rho)
        throw new Error("joint Gauss");
      if (mod4(ax[k] + ay[right] - ax[up] - ay[k] - em.bz[k])) throw new Error("link curl");
    });
    return { ...s, em, ax, ay, walks };
  }

  function history(name) {
    const path = [initial(name)];
    const end = path[0].walks.length === 2 ? 16 : name === "wide" ? 1 : 4;
    for (let t = 0; t < end; t++) path.push(advance(path[t]));
    return path;
  }

  const api = { initial, advance, history, weight, transport, current, links };
  if (node) module.exports = api;
  else root.WalkLab = api;
})(globalThis);
