/* Explorer lesson 10. CoupledBlock v0.4, and the fixed v0.3 control.
 * Seven registered starts, unmixed, T=0. Only plane sizes and indices
 * are Numbers. Directions, clocks, positions and all accounts are BigInt.
 */
(function (root) {
  "use strict";
  const node = typeof module !== "undefined" && module.exports;
  const EM = node ? require("./lattice_em.js") : root.LatticeEM;
  const W = node ? require("./walk_lab.js") : root.WalkLab;
  const L = node ? require("./stledger.js") : root.STLedger;
  const M = EM.MASS, G = 1n << 64n, D = 4n * G / M;
  const abs = v => v < 0n ? -v : v;
  const min = (a, b) => a < b ? a : b;
  const norm = ([a, b]) => a*a + b*b;
  const weight = walk => walk.cells.reduce((n, c) => n + W.weight(c), 0n);
  const kinetic = b => (G / b.mass) * (b.px*b.px + b.py*b.py);
  const words = b => [b.x, b.y, b.mass, b.fuel, b.px, b.py, b.rx, b.ry];
  const index = (b, w) => Number(b.y) * w + Number(b.x);
  const zero = () => [0n, 0n];
  const empty = () => [zero(), zero(), zero(), zero()];
  const body = (x, y, mass, fuel) =>
    ({ x: BigInt(x), y: BigInt(y), mass, fuel, px: 0n, py: 0n, rx: 0n, ry: 0n });
  const grain = (i, w) => body(i % w, (i - i % w) / w, G, 1n << 100n);

  function checkBody(b, w, h) {
    const m = b.mass;
    if (!words(b).every(v => typeof v === "bigint")) throw new TypeError("integer body required");
    if (m < 1n || m > G || (m & (m - 1n))) throw new RangeError("mass must be a power of two");
    if (b.x < 0n || b.x >= w || b.y < 0n || b.y >= h ||
        b.rx < -m || b.rx >= m || b.ry < -m || b.ry >= m) throw new RangeError("invalid position");
    if (b.fuel < 0n) throw new RangeError("insufficient internal energy (fuel)");
    if (abs(b.px) > 2n*m || abs(b.py) > 2n*m) throw new RangeError("body speed exceeds one cell");
  }

  function drift(b, width, height, qx, qy, credit) {
    checkBody(b, width, height);
    const m = b.mass, px = b.px + qx, py = b.py + qy;
    const work = (G / m) * (qx * (b.px + px) + qy * (b.py + py));
    function move(cell, r, p, size) {
      const n = BigInt(size), u = r + p + m;
      // Truncation toward zero would drop a west or south hop.
      const hop = u / (2n*m) - (u % (2n*m) < 0n ? 1n : 0n);
      return [(cell + hop + n) % n, r + p - 2n*m*hop];
    }
    const [x, rx] = move(b.x, b.rx, px, width);
    const [y, ry] = move(b.y, b.ry, py, height);
    const next = { x, y, mass: m, fuel: b.fuel + credit - work, px, py, rx, ry };
    checkBody(next, width, height);
    if (kinetic(next) + next.fuel !== kinetic(b) + b.fuel + credit) throw new Error("body work");
    return next;
  }

  function initial(name) {
    const worked = name === "worked", west = name === "west", dense = name === "dense";
    const frozen = name === "frozen" || name === "frozenPlasma";
    const plasma = name === "plasma" || name === "frozenPlasma";
    if (!(worked || west || dense || frozen || plasma || name === "free")) throw new RangeError("unknown start");
    const w = dense ? 5 : worked || west ? 7 : 9, h = worked ? 7 : 5;
    const em = EM.vacuum(w, h, EM.PLASMA), n = w*h;
    if (plasma || dense) {
      em.pos.fill(dense ? M : 1n);
      em.neg.fill(dense ? M : 1n);
      em.ey.fill(4n);
    }
    const units = w === 9 ? 64n : 16n;
    const x = w === 9 ? 4 : worked ? 3 : 0, y = worked ? 3 : dense ? 0 : 2;
    const site = y*w + x, start = w === 9 ? site - 2 : site;
    const walks = [1n, -1n].map(q => {
      const cells = Array.from({ length: n }, empty);
      const d = dense ? (q === 1n ? 1 : 3) : west ? 2 : 0;
      cells[start][d] = [1n, 0n];
      return { q, cells, scale: q * units, mixes: 0n, n0: 1n };
    });
    const s = {
      name, em, units, walks, ax: Array(n).fill(0n), ay: Array(n).fill(0n),
      select: west ? -1n : 1n, site,
      tag: frozen ? null : body(x, y, 4n*units, 16n*units*G),
      grains: frozen ? null : Array.from({ length: n }, (_, i) => grain(i, w)),
      accounts: frozen ? [0n, 0n, 0n, 0n, 0n] : null,
    };
    const first = balances(s);
    s.origin = totals(s, first);
    s.initialEnergy = first.map(row => row[0]);
    return s;
  }

  function rotate([a,b], turn) {
    return [[a,b], [-b,a], [-a,-b], [b,-a]][Number(turn & 3n)];
  }

  // Pull one outgoing channel from each neighbour. The old tag alone
  // chooses the reversing source. The same oriented phase acts on a hop
  // regardless of whether the channel just turned.
  function stream(s, walk, site, ax, ay) {
    const { q, cells, scale } = walk;
    const after = [];
    function send(k, d, phase) {
      const channel = k === site && q === s.select && (d === 0 || d === 2) ? 2 - d : d;
      return rotate(cells[k][channel], q * phase);
    }
    EM.sites(s.em, (k, r, u, l, d) => {
      after[k] = [send(l, 0, ax[l]), send(d, 1, ay[d]), send(r, 2, -ax[k]), send(u, 3, -ay[k])];
    });
    const next = { ...walk, cells: after };
    const j = W.current(s.em, next);
    if (weight(next) !== walk.n0) throw new Error("walk norm");
    EM.sites(s.em, (k, r, u, l, d) => {
      if (scale * (W.weight(after[k]) - W.weight(cells[k])) + j.jx[k] - j.jx[l] + j.jy[k] - j.jy[d])
        throw new Error("walk continuity");
    });
    return [next, j];
  }

  function density(s, k) {
    return s.em.pos[k] - s.em.neg[k] +
      s.units * (W.weight(s.walks[0].cells[k]) - W.weight(s.walks[1].cells[k]));
  }

  function shadow(em, k, r, u) {
    const x = em.ex[k], y = em.ey[k], b = em.bz[k], p = em.px[k], q = em.py[k];
    const nx = min(em.pos[k], em.pos[r]), ny = min(em.pos[k], em.pos[u]);
    const curl = em.ey[r] - y - em.ex[u] + x;
    return [M * (x*x + y*y + b*(4n*b - curl)), nx*p*(p-x) + ny*q*(q-y)];
  }

  // The shared EM step limits grants to old donor stock. Read its actual
  // conventional current locally by inverting Ampere on each edge.
  function exchange(s, next, jp, jm, impulse) {
    const a = s.em, b = next.em;
    const jx = [], jy = [], rho = [];
    EM.sites(a, (k, r, u, l, d) => {
      jx[k] = a.ex[k] + b.bz[k] - b.bz[d] - b.ex[k];
      jy[k] = a.ey[k] + b.bz[l] - b.bz[k] - b.ey[k];
      rho[k] = density(s, k);
    });
    const cx = jx.map((v,k) => v - jp.jx[k] - jm.jx[k]);
    const cy = jy.map((v,k) => v - jp.jy[k] - jm.jy[k]);
    const bins = Array.from({ length: jx.length }, () => []);
    if (s.tag) {
      next.grains = s.grains.slice();
      s.grains.forEach((g, i) => bins[index(g, a.width)].push(i));
    } else {
      next.accounts = s.accounts.slice();
      next.accounts[3] += impulse;
    }
    EM.sites(a, (k, r, u, l, d) => {
      const nx = min(a.pos[k], a.pos[r]), ny = min(a.pos[k], a.pos[u]);
      const x = a.ex[k], y = a.ey[k], z = b.bz[k];
      const dx = x + b.ex[k], dy = y + b.ey[k];
      if (a.pos[k] !== b.pos[k] || b.neg[k] - a.neg[k] !== cx[k] - cx[l] + cy[k] - cy[d])
        throw new Error("carrier continuity");
      if ((nx && b.px[k] !== a.px[k] - x) || (ny && b.py[k] !== a.py[k] - y))
        throw new Error("carrier kick");
      const work = dx * (M*jx[k] + nx*b.px[k]) + dy * (M*jy[k] + ny*b.py[k]);
      const [f0, p0] = shadow(a, k, r, u), [f1, p1] = shadow(b, k, r, u);
      const out = z * (a.ey[r] + b.ey[r] - a.ex[u] - b.ex[u]);
      const incoming = b.bz[l]*dy - b.bz[d]*dx;
      if (f1+p1-f0-p0 + work + M*(out-incoming)) throw new Error("local work");
      const qx = x * (rho[k] + rho[r] + 2n*nx) + 4n*z*(jy[k] + jy[r]);
      const qy = y * (rho[k] + rho[u] + 2n*ny) - 4n*z*(jx[k] + jx[u]);
      if (s.tag) {
        const ids = bins[k];
        if (!ids.length && (work || qx || qy)) throw new Error("no local grain");
        ids.forEach((id, i) => {
          next.grains[id] = drift(s.grains[id], a.width, a.height,
            i ? 0n : qx, i ? 0n : qy, i ? 0n : D*work);
        });
      } else {
        const book = next.accounts;
        book[0] += M*(dx*jp.jx[k] + dy*jp.jy[k]);
        book[1] += M*(dx*jm.jx[k] + dy*jm.jy[k]);
        book[2] += dx*(nx*b.px[k] + M*cx[k]) + dy*(ny*b.py[k] + M*cy[k]);
        book[3] += qx;
        book[4] += qy;
      }
    });
  }

  // Rows are field, walks, tag + grains (or support), plasma.
  // Energy in 8G units. The v0.4 walk has no separate energy term.
  function balances(s) {
    const { em, units, accounts } = s;
    const field = [0n,0n,0n], walks = [0n,0n,0n], matter = [0n,0n,0n], plasma = [0n,0n,0n];
    EM.sites(em, (k, r, u, l, d) => {
      if (em.ex[k] - em.ex[l] + em.ey[k] - em.ey[d] !== density(s, k)) throw new Error("joint Gauss");
      if ((s.ax[k] + s.ay[r] - s.ax[u] - s.ay[k] - em.bz[k]) & 3n) throw new Error("link curl");
      const [f, p] = shadow(em, k, r, u);
      field[0] += D*f;
      plasma[0] += D*p;
      field[1] += 4n*em.bz[k]*(em.ey[k] + em.ey[r]);
      field[2] -= 4n*em.bz[k]*(em.ex[k] + em.ex[u]);
      plasma[1] += 2n*min(em.pos[k], em.pos[r])*em.px[k];
      plasma[2] += 2n*min(em.pos[k], em.pos[u])*em.py[k];
      for (const w of s.walks) {
        const [east, north, west, south] = w.cells[k].map(norm);
        walks[1] += 2n*units*(east - west);
        walks[2] += 2n*units*(north - south);
      }
    });
    if (s.tag) {
      for (const b of [s.tag, ...s.grains]) {
        matter[0] += kinetic(b) + b.fuel;
        matter[1] += b.px;
        matter[2] += b.py;
      }
    } else {
      walks[0] = D*(accounts[0] + accounts[1]);
      plasma[0] += D*accounts[2];
      matter[1] = accounts[3];
      matter[2] = accounts[4];
    }
    return [field, walks, matter, plasma];
  }

  function rows(s) {
    return balances(s).map(([h,x,y], i) => [h - s.initialEnergy[i], x, y]);
  }

  function totals(s, table = balances(s)) {
    const sum = [0,1,2].map(i => table.reduce((n, row) => n + row[i], 0n));
    if (!s.tag) sum[0] /= D; // ClosedBlock.origin uses 2M.
    return sum;
  }

  function advance(s) {
    const { em, tag, units, select } = s;
    const site = tag ? index(tag, em.width) : s.site;
    const coin = s.walks[select === 1n ? 0 : 1].cells[site];
    const impulse = select ? 4n*units*(norm(coin[0]) - norm(coin[2])) : 0n;
    const ax = W.links(s.ax, em.ex), ay = W.links(s.ay, em.ey);
    const [plus, jp] = stream(s, s.walks[0], site, ax, ay);
    const [minus, jm] = stream(s, s.walks[1], site, ax, ay);
    const jx = jp.jx.map((v,k) => v + jm.jx[k]), jy = jp.jy.map((v,k) => v + jm.jy[k]);
    const next = { ...s, ax, ay, walks: [plus, minus], em: EM.step(em, null, { jx, jy }) };
    if (tag) {
      next.tag = drift(tag, em.width, em.height, impulse, 0n, 0n);
      next.select = impulse ? -select : select;
    }
    exchange(s, next, jp, jm, impulse);
    if (totals(next).some((v,i) => v !== s.origin[i])) throw new Error("energy or momentum mismatch");
    return next;
  }

  function history(name) {
    const path = [initial(name)], end = path[0].em.width === 9 ? 6 : 3;
    while (path.length <= end) path.push(advance(path[path.length - 1]));
    return path;
  }

  // The v0.1 inner roots bind every complex amplitude and link.
  // Wide body and account integers use sign, byte count, magnitude.
  function jointRoot(s, emRoot = EM.stateRoot(s.em)) {
    const hash = (person, bytes) => L.blake2b256(person, Uint8Array.from(bytes));
    function put(out, v, n) {
      for (let i = 0; i < n; i++, v >>= 8n) out.push(Number(v & 255n));
    }
    const out = [];
    for (const w of s.walks) {
      const a = [...L.fromHex(emRoot)];
      for (const v of [w.q, s.em.tick, w.mixes, w.n0]) put(a, v, 8);
      w.cells.forEach((c, k) => {
        a.push(Number(s.ax[k]), Number(s.ay[k]));
        for (const v of c.flat()) put(a, v, 8);
      });
      out.push(...hash("st-coupled-v01", a));
    }
    put(out, s.units, 8);
    if (s.tag) put(out, s.select, 1);
    const parts = s.tag ? [s.origin, words(s.tag), ...s.grains.map(words)] : [s.accounts, s.origin];
    for (const part of parts) for (const v of part) {
      const bytes = [];
      for (let n = abs(v); n; n >>= 8n) bytes.push(Number(n & 255n));
      out.push(v < 0n ? 1 : 0);
      put(out, BigInt(bytes.length), 8);
      out.push(...bytes);
    }
    return L.hex(hash(s.tag ? "st-coupled-v04" : "st-coupled-v03", out));
  }

  function sparse(values) {
    const pairs = [];
    values.forEach((v, i) => { if (v) pairs.push(i + ":" + v); });
    return pairs.join(" ");
  }

  function snapshot(s) {
    const { em, units, walks, ax, ay } = s;
    const root = EM.stateRoot(em);
    const f = {
      width: em.width, height: em.height, tick: String(em.tick), units: String(units),
      root, joint: jointRoot(s, root), ax: sparse(ax), ay: sparse(ay),
      walks: walks.map(w => ({
        q: String(w.q), n0: String(w.n0), mixes: String(w.mixes), scale: String(w.scale),
        weight: String(weight(w)), cells: sparse(w.cells.flat(2)),
      })),
      origin: s.origin.map(String), totals: totals(s).map(String), rows: rows(s).map(a => a.map(String)),
    };
    for (const k of ["ex","ey","bz","pos","neg","px","py"]) f[k] = sparse(em[k]);
    if (s.tag) {
      f.select = String(s.select);
      f.tag = words(s.tag).map(String);
      f.grains = {};
      s.grains.forEach((b, i) => {
        const original = words(grain(i, em.width));
        if (words(b).some((v,k) => v !== original[k])) f.grains[i] = words(b).map(String);
      });
    } else f.accounts = s.accounts.map(String);
    return f;
  }

  const api = { initial, advance, history, snapshot, rows, jointRoot, drift, kinetic, totals, G, D };
  if (node) module.exports = api;
  else root.RecoilLab = api;
})(globalThis);
