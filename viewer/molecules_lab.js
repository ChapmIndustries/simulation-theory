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
    const pos = new Float32Array(3 * n * F), q = new Uint16Array(3 * n * F);
    for (let i = 0; i < 3 * n * F; i++) { q[i] = raw[2 * i] | raw[2 * i + 1] << 8; pos[i] = q[i] / 65536 * movie.box; }
    const flat = bytes(movie.bonds), bonds = [];
    let k = 0;
    for (const c of movie.bondCounts) {
      const f = [];
      for (let j = 0; j < c; j++, k += 2) f.push([flat[k], flat[k + 1]]);
      bonds.push(f);
    }
    if (k !== flat.length || bonds.length !== F) throw new Error("bonds length");
    const frames = bonds.map(b => groups(movie.species, b));
    return { ...movie, n, pos, q, bondList: bonds, flatBonds: flat, frames, series: series(frames),
      hashes: bytes(movie.blockHashes), cellRoots: bytes(movie.cellRoots) };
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


  // ------------------------------------------------------------ 3D ledger
  // Mirrors tests/fixtures/generate_molecules_lab.py. Needs STLedger.blake2b256.
  const CODE = { H: 0, O: 1, N: 2, C: 3 };
  const H = (person, data) => global.STLedger.blake2b256(person, data);
  function cat(parts) {
    let n = 0; for (const p of parts) n += p.length;
    const out = new Uint8Array(n); let k = 0;
    for (const p of parts) { out.set(p, k); k += p.length; }
    return out;
  }
  const u32 = v => Uint8Array.of(v & 255, v >>> 8 & 255, v >>> 16 & 255, v >>> 24 & 255);
  function le(v, size) {
    let x = BigInt(v); if (x < 0n) x += 1n << BigInt(8 * size);
    const out = new Uint8Array(size);
    for (let i = 0; i < size; i++) { out[i] = Number(x & 255n); x >>= 8n; }
    if (x) throw new RangeError("integer too large");
    return out;
  }
  const hexBytes = h => Uint8Array.from(h.match(/../g), b => parseInt(b, 16));
  const hexOf = b => Array.from(b, x => x.toString(16).padStart(2, "0")).join("");
  const big = h => h[0] === "-" ? -BigInt("0x" + h.slice(1)) : BigInt("0x" + h);

  /** Account address of every atom in frame t, computed from its 16-bit coordinates. */
  function cellsOf(m, t, q = m.q) {
    const G = m.grid, base = 3 * m.n * t, out = new Array(m.n);
    for (let i = 0; i < m.n; i++) {
      const c = k => q[base + 3 * i + k] * G >>> 16;
      out[i] = (c(2) * G + c(1)) * G + c(0);
    }
    return out;
  }
  function merkle(G, leaves) {
    let level = leaves;
    while (level.length > 1) {
      const nxt = [];
      for (let k = 0; k + 1 < level.length; k += 2) nxt.push(H("st-chem-node", cat([level[k], level[k + 1]])));
      if (level.length % 2) nxt.push(level[level.length - 1]);
      level = nxt;
    }
    return H("st-chem-root", cat([u32(G), level[0]]));
  }
  /** Root over all G^3 cell accounts with the positions this page shows. */
  function viewRoot(m, t, q = m.q) {
    const G = m.grid, cells = Array.from({ length: G ** 3 }, () => []), own = cellsOf(m, t, q), base = 3 * m.n * t;
    own.forEach((a, i) => cells[a].push(i));
    return merkle(G, cells.map((members, addr) => {
      const parts = [u32(addr % G), u32(Math.floor(addr / G) % G), u32(Math.floor(addr / (G * G)))];
      for (const i of members) {
        parts.push(u32(i), Uint8Array.of(CODE[m.species[i]]));
        for (let k = 0; k < 3; k++) { const v = q[base + 3 * i + k]; parts.push(Uint8Array.of(v & 255, v >> 8)); }
      }
      return H("st-chem-view", cat(parts));
    }));
  }
  function bondsDigest(m, t) {
    let start = 0;
    for (let i = 0; i < t; i++) start += 2 * m.bondCounts[i];
    return H("st-chem-bonds", m.flatBonds.subarray(start, start + 2 * m.bondCounts[t]));
  }
  const same = (a, b) => a.length === b.length && a.every((v, i) => v === b[i]);
  const storedHash = (m, h) => h ? m.hashes.subarray(32 * (h - 1), 32 * h) : hexBytes(m.genesis.hash);

  function checkGenesis(m) {
    const g = m.genesis, view = viewRoot(m, 0), bonds = bondsDigest(m, 0);
    const body = cat([u32(m.ruleset), le(m.boxInt, 8), u32(m.n), Uint8Array.from(m.species, s => CODE[s]), le(m.seed, 8),
      u32(m.grid), hexBytes(g.cellRoot), view, bonds, le(big(g.energy), 32), le(big(m.den), 32),
      le(m.band[0], 8), le(m.band[1], 8), ...g.momentum.map(v => le(v, 8))]);
    const hash = H("st-chem-genesis", body);
    return same(hash, hexBytes(g.hash)) ? { ok: true, hash: hexOf(hash) } : { ok: false, why: "genesis hash" };
  }

  /** Re-check block h (1..frames-1): the frame shown, its bonds, the energy audit and the link to its parent.
   * tamper = {q, heat} optionally replaces what the page holds. */
  function checkBlock(m, h, tamper = {}) {
    const q = tamper.q || m.q, heat = tamper.heat !== undefined ? tamper.heat : big(m.heat[h - 1]);
    const energy = big(m.energy[h - 1]), before = h > 1 ? big(m.energy[h - 2]) : big(m.genesis.energy);
    const view = viewRoot(m, h, q), bonds = bondsDigest(m, h);
    const body = cat([storedHash(m, h - 1), u32(h), u32(m.ticksPerFrame), u32(m.heatEntriesPerBlock),
      m.cellRoots.subarray(32 * (h - 1), 32 * h), view, bonds, le(energy, 32), le(heat, 32)]);
    const hash = H("st-chem-block", body);
    let drift = energy + heat - before; if (drift < 0n) drift = -drift;
    const audit = drift * BigInt(m.band[1]) <= BigInt(m.band[0]) * big(m.den);
    if (!same(hash, storedHash(m, h)))
      return { ok: false, audit, why: tamper.q ? "the frame you are watching does not match the cell accounts this block committed"
        : "this block no longer hashes to the header the next block points to" + (audit ? "" : ", and the energy books do not balance") };
    if (!audit) return { ok: false, audit, why: "energy audit" };
    return { ok: true, audit, hash: hexOf(hash), drift };
  }

  /** "H2O" -> "H₂O" for plain text. */
  const SUB = "₀₁₂₃₄₅₆₇₈₉";
  const display = f => f === "HO" ? "OH" : f;
  const pretty = f => display(f).replace(/\d/g, d => SUB[d]);

  const api = Object.freeze({ COLOR, NAME, CODE, display, decode, cellsOf, viewRoot, checkGenesis, checkBlock, big, hexOf, groups, formula, layout, draw, pretty, isMolecule });
  if (typeof module !== "undefined" && module.exports) module.exports = api;
  else global.MoleculesLab = api;
})(globalThis);
