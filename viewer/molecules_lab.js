/* Explorer 16. Plays precomputed ReactiveMD movies (tests/fixtures/molecules_lab.json).
 * Positions are wrapped box fractions in 1/65536 steps. Bonds are the contract's own
 * bond list at each frame. This file only decodes, groups and draws. */
(function (global) {
  "use strict";
  const COLOR = { H: "#f2f2f2", O: "#e0352b", N: "#3557d4", C: "#3b3b3b" };
  const EDGE = { H: "#9aa0a6", O: "#8f1c15", N: "#1d3487", C: "#111" };
  const RADIUS = { H: 0.32, O: 0.55, N: 0.56, C: 0.58 };
  const NAME = { H: "hydrogen", O: "oxygen", N: "nitrogen", C: "carbon" };

  function bytes(b64) {
    const s = atob(b64), out = new Uint8Array(s.length);
    for (let i = 0; i < s.length; i++) out[i] = s.charCodeAt(i);
    return out;
  }

  /** Turn one fixture movie into typed arrays and per-frame groups. */
  function decode(movie) {
    const n = movie.species.length, raw = bytes(movie.positions), F = movie.frames;
    if (raw.length !== 6 * n * F) throw new Error("positions length");
    const pos = new Float32Array(3 * n * F);
    for (let i = 0; i < 3 * n * F; i++) pos[i] = (raw[2 * i] | raw[2 * i + 1] << 8) / 65536 * movie.box;
    const flat = bytes(movie.bonds), bonds = [];
    let k = 0;
    for (const c of movie.bondCounts) {
      const f = [];
      for (let j = 0; j < c; j++, k += 2) f.push([flat[k], flat[k + 1]]);
      bonds.push(f);
    }
    if (k !== flat.length || bonds.length !== F) throw new Error("bonds length");
    const frames = bonds.map(b => groups(movie.species, b));
    return { ...movie, n, pos, bondList: bonds, frames, series: series(frames) };
  }

  /** Connected atoms, their formula and the census for one frame. */
  function groups(species, bonds) {
    const n = species.length, parent = Array.from({ length: n }, (_, i) => i);
    const find = i => { while (parent[i] !== i) i = parent[i] = parent[parent[i]]; return i; };
    for (const [i, j] of bonds) parent[find(i)] = find(j);
    const sets = new Map();
    for (let i = 0; i < n; i++) {
      const r = find(i);
      if (!sets.has(r)) sets.set(r, []);
      sets.get(r).push(i);
    }
    const census = {};
    const owner = new Array(n);
    const list = [...sets.values()].map((atoms, g) => {
      const f = formula(atoms.map(i => species[i]));
      census[f] = (census[f] || 0) + 1;
      for (const a of atoms) owner[a] = g;
      return { atoms, formula: f };
    });
    return { list, census, owner };
  }

  /** Hill-like order as the Python generator writes it: C first, then N, H, O. */
  function formula(symbols) {
    const c = {};
    for (const s of symbols) c[s] = (c[s] || 0) + 1;
    let order = c.C ? "CNHO" : c.N ? "NHO" : "HO";
    for (const s of "CNHO") if (!order.includes(s)) order += s;
    return [...order].filter(s => c[s]).map(s => s + (c[s] > 1 ? c[s] : "")).join("");
  }

  const isMolecule = f => f.length > 1 && !/^[HONC]$/.test(f);

  /** Counts of each formula over time and the first frame it appeared. */
  function series(frames) {
    const counts = {}, first = {};
    frames.forEach((fr, t) => {
      for (const [f, c] of Object.entries(fr.census)) {
        if (!counts[f]) { counts[f] = new Array(frames.length).fill(0); first[f] = t; }
        counts[f][t] = c;
      }
    });
    return { counts, first };
  }

  /** Positions for one frame with every molecule kept whole across the wrap. */
  function layout(m, t) {
    const L = m.box, half = L / 2, base = 3 * m.n * t, out = new Float32Array(3 * m.n);
    const at = (i, k) => m.pos[base + 3 * i + k];
    const adj = Array.from({ length: m.n }, () => []);
    for (const [i, j] of m.bondList[t]) { adj[i].push(j); adj[j].push(i); }
    const done = new Uint8Array(m.n);
    for (const g of m.frames[t].list) {
      const root = g.atoms[0];
      for (let k = 0; k < 3; k++) out[3 * root + k] = at(root, k);
      done[root] = 1;
      const queue = [root];
      while (queue.length) {
        const i = queue.shift();
        for (const j of adj[i]) {
          if (done[j]) continue;
          for (let k = 0; k < 3; k++) {
            let d = at(j, k) - at(i, k);
            d -= L * Math.round(d / L);
            out[3 * j + k] = out[3 * i + k] + d;
          }
          done[j] = 1;
          queue.push(j);
        }
      }
      // Wrap the whole molecule by its centre so it stays inside the box.
      for (let k = 0; k < 3; k++) {
        let c = 0;
        for (const a of g.atoms) c += out[3 * a + k];
        c /= g.atoms.length;
        const shift = c - (((c % L) + L) % L);
        if (shift) for (const a of g.atoms) out[3 * a + k] -= shift;
      }
    }
    for (let i = 0; i < out.length; i++) out[i] -= half;
    return out;
  }

  /** Draw atoms, bonds and the box on a 2D canvas. view = {yaw, pitch}. */
  function draw(ctx, w, h, m, t, view, focus) {
    const xyz = layout(m, t), L = m.box;
    const cy = Math.cos(view.yaw), sy = Math.sin(view.yaw), cp = Math.cos(view.pitch), sp = Math.sin(view.pitch);
    const dist = 2.6 * L, scale = Math.min(w, h) * 1.55;
    const proj = (x, y, z) => {
      const x1 = cy * x + sy * z, z1 = -sy * x + cy * z;
      const y1 = cp * y - sp * z1, z2 = sp * y + cp * z1;
      const s = scale / (dist + z2);
      return [w / 2 + x1 * s, h / 2 - y1 * s, z2, s];
    };
    ctx.clearRect(0, 0, w, h);
    // Box edges.
    const c = L / 2, corners = [];
    for (const x of [-c, c]) for (const y of [-c, c]) for (const z of [-c, c]) corners.push(proj(x, y, z));
    ctx.strokeStyle = "rgba(160,190,205,.45)";
    ctx.lineWidth = 1;
    ctx.beginPath();
    for (let a = 0; a < 8; a++) for (let b = a + 1; b < 8; b++) {
      const d = (a ^ b);
      if (d === 1 || d === 2 || d === 4) { ctx.moveTo(corners[a][0], corners[a][1]); ctx.lineTo(corners[b][0], corners[b][1]); }
    }
    ctx.stroke();
    const P = [];
    for (let i = 0; i < m.n; i++) P.push(proj(xyz[3 * i], xyz[3 * i + 1], xyz[3 * i + 2]));
    const owner = m.frames[t].owner, lone = m.frames[t].list.map(g => g.atoms.length === 1);
    const dim = i => focus && m.frames[t].list[owner[i]].formula !== focus;
    const items = [];
    for (let i = 0; i < m.n; i++) items.push({ z: P[i][2], i });
    for (const [i, j] of m.bondList[t]) items.push({ z: (P[i][2] + P[j][2]) / 2 + 0.01, bond: [i, j] });
    items.sort((a, b) => b.z - a.z);
    for (const it of items) {
      if (it.bond) {
        const [i, j] = it.bond, a = P[i], b = P[j];
        ctx.globalAlpha = dim(i) ? 0.15 : 1;
        ctx.strokeStyle = "#6f7b82";
        ctx.lineWidth = Math.max(2, 0.16 * (a[3] + b[3]) / 2);
        ctx.lineCap = "round";
        ctx.beginPath(); ctx.moveTo(a[0], a[1]); ctx.lineTo(b[0], b[1]); ctx.stroke();
        continue;
      }
      const i = it.i, s = m.species[i], p = P[i], r = Math.max(2.5, RADIUS[s] * p[3]);
      ctx.globalAlpha = dim(i) ? 0.15 : lone[owner[i]] ? 0.55 : 1;
      const g = ctx.createRadialGradient(p[0] - r * 0.35, p[1] - r * 0.35, r * 0.1, p[0], p[1], r);
      g.addColorStop(0, "#fff");
      g.addColorStop(0.35, COLOR[s]);
      g.addColorStop(1, EDGE[s]);
      ctx.fillStyle = g;
      ctx.beginPath(); ctx.arc(p[0], p[1], r, 0, 2 * Math.PI); ctx.fill();
    }
    ctx.globalAlpha = 1;
  }

  /** "H2O" -> "H₂O" for plain text. */
  const SUB = "₀₁₂₃₄₅₆₇₈₉";
  const display = f => f === "HO" ? "OH" : f;
  const pretty = f => display(f).replace(/\d/g, d => SUB[d]);

  const api = Object.freeze({ COLOR, NAME, display, decode, groups, formula, layout, draw, pretty, isMolecule });
  if (typeof module !== "undefined" && module.exports) module.exports = api;
  else global.MoleculesLab = api;
})(globalThis);
