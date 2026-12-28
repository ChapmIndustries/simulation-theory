/* Explorer 15. XB-8 on a fixed uniform field. Port order E,N,W,S,
 * then row, column, power. Store 128 BigInts per port: z^128 = -1.
 * The common divisor doubles per hop. Observation never feeds a hop. */
(function (global) {
  "use strict";
  const D = 128, Q = 256, U = 1n << 160n, F = 1n << 100n;
  const phase = j => j & 255;
  const axis = [0, 1];
  // JS BigInt division truncates. XB-8 floors, even for negative currents.
  const floor = (a, b) => a < 0n ? -1n - ((-1n - a) / b) : a / b;

  function clock(t) {
    if (!Number.isSafeInteger(t) || t < 0) throw new RangeError("XB-8 tick");
  }

  function check(a, n) {
    if (!Array.isArray(a) || a.length !== 4*n*n*D) throw new RangeError("XB-8 state size");
    for (let i = 0; i < a.length; i++)
      if (typeof a[i] !== "bigint") throw new TypeError("XB-8 coefficients must be BigInts");
  }

  // Write a signed power directly into its unique arrival slot.
  function put(out, base, power, value) {
    out[base + (power & 127)] = power & 128 ? -value : value;
  }

  class Crossed {
    constructor(n, e, b, gauge = 0) {
      if (![4,8,16,32].includes(n) || ![0,1].includes(gauge) ||
          ![e,b].every(v => Number.isInteger(v) && v >= -D && v < D) || b*n % Q !== 0)
        throw new RangeError("XB-8 grid, gauge or phase domain");
      // All differences of uniform vacuum fields vanish. Store one copy.
      Object.assign(this, {n, e, b, gauge, ex: 4*e, bz: b});
      Object.freeze(this);
    }

    links(t) {
      clock(t);
      const {n, e, b, gauge} = this;
      const ax = [], ay = [];
      for (let i = 0; i < n*n; i++) {
        const x = i % n - n/2, y = Math.floor(i/n) - n/2;
        ax.push(phase((gauge ? -b*y : 0) - e*(t % Q)));
        ay.push(phase(gauge ? 0 : b*x));
      }
      return [ax, ay];
    }

    frame(a) {
      const {n, b} = this;
      check(a, n);
      const out = new Array(a.length);
      for (let i = 0; i < 4*n*n; i++) {
        const x = i % n - n/2, y = Math.floor(i/n) % n - n/2;
        const j = -b*x*y;
        for (let k = 0; k < D; k++) put(out, i*D, k+j, a[i*D+k]);
      }
      return out;
    }

    stream(a, t) { return hop(this, a, t, false); }
    step(a, t) { return hop(this, a, t, true); }
  }

  // Fuse the reflection and shift. In either gauge the X link is
  // independent of x, and the Y link of y, including across a seam.
  function hop(walk, a, t, mix) {
    const n = walk.n, stride = n*n*D;
    const [ax, ay] = walk.links(t);
    check(a, n);
    const out = new Array(a.length).fill(0n);
    for (let i = 0; i < n*n; i++) {
      const x = i % n, y = Math.floor(i/n);
      const east  = 2*stride + D*(y*n + (x+1)%n);
      const north = 3*stride + D*(((y+1)%n)*n + x);
      const west  = D*(y*n + (x+n-1)%n);
      const south = stride + D*(((y+n-1)%n)*n + x);
      for (let k = 0; k < D; k++) {
        const p = i*D+k;
        const E = a[p], N = a[p+stride], W = a[p+2*stride], S = a[p+3*stride];
        if (!(E || N || W || S)) continue;
        // G has -1 on its diagonal and +1 elsewhere.
        const sum = mix ? E + N + W + S : 0n;
        put(out, east,  k+ax[i], mix ? sum - E - E : E);
        put(out, north, k+ay[i], mix ? sum - N - N : N);
        put(out, west,  k-ax[i], mix ? sum - W - W : W);
        put(out, south, k-ay[i], mix ? sum - S - S : S);
      }
    }
    return out;
  }

  // Reproduce the prepared superposition, including the opposite
  // circular excitation for b < 0. The null test uses another launch.
  function launch(walk) {
    const {n, b, gauge} = walk, stride = n*n*D;
    if (gauge !== 0) throw new RangeError("prepare XB-8 in gauge A");
    const a = new Array(4*stride).fill(0n);
    if (!b) {
      for (let d = 0; d < 4; d++) a[d*stride + D*(n+1)*n/2] = 1n;
      return a;
    }
    const m = n === 16 ? 274n : 187n;
    const levels = n === 16 ? [[907n,422n],[729n,685n]] : [[952n,306n],[859n,513n]];
    for (const [level, [re, im]] of levels.entries()) {
      const h = new Array(a.length).fill(0n);
      for (let i = 0; i < n*n; i++) {
        const x = i % n - n/2, y = Math.floor(i/n) - n/2;
        const r2 = BigInt(x*x + y*y);
        const amp = 65536n * BigInt(2*n-3)**r2 / BigInt(2*n)**r2;
        const j = b*x*y/2;
        for (let d = 0; d < 4; d++) {
          const base = d*stride + i*D;
          put(h, base, j, level ? m*BigInt(x)*amp : 1000n*amp);
          if (level) put(h, base, j+64, -m*BigInt(y)*amp*(b > 0 ? 1n : -1n));
        }
      }
      const sh = walk.stream(h, 0);
      for (let i = 0; i < a.length; i++) {
        // Multiply by i via a signed quarter turn inside each port.
        const ish = i & 64 ? sh[i-64] : -sh[i+64];
        a[i] += 1000n*h[i] - re*sh[i] - im*ish;
      }
    }
    return a;
  }

  function isqrt(x) {
    if (x < 2n) return x;
    let a = 1n << BigInt((x.toString(2).length+1) >> 1);
    for (;;) {
      const next = (a + x/a) >> 1n;
      if (next >= a) return a;
      a = next;
    }
  }

  // Same integer half-angle enclosures as the Python readout. A sign
  // change reflects BOTH endpoints before we select the lower bound.
  function bounds(j) {
    const k = phase(j);
    if (k > D) return bounds(Q-k);
    if (k > 64) {
      const [lo, hi] = bounds(D-k);
      return [-hi, -lo];
    }
    if (!k) return [U,U];
    if (k === 64) return [0n,0n];
    const [a,b] = bounds(2*k);
    return [isqrt((U+a)*(U/2n)), 1n+isqrt((U+b)*(U/2n))];
  }

  const cos = Array.from({length:D}, (_,k) => bounds(k)[0]);
  const sin = Array.from({length:D}, (_,k) => bounds(64-k)[0]);
  function weights(a) {
    const stride = a.length/4;
    const sums = [0n,0n,0n,0n];
    for (let i = 0; i < a.length; i += D) {
      let p = 0n, r = 0n;
      for (let k = 0; k < D; k++) {
        const v = a[i+k];
        if (v) {
          p += v*cos[k];
          r += v*sin[k];
        }
      }
      sums[Math.floor(i/stride)] += p*p + r*r;
    }
    return sums;
  }

  function current([east,north,west,south], den) {
    return [floor((west-east)*F, den), floor((south-north)*F, den)];
  }

  // The three speed markers use triangular weights. The rotation
  // count instead subtracts a centred, unweighted 21-slice mean.
  function analyse(path, b) {
    if (path.length !== 121) throw new RangeError("XB-8 requires ticks 0 to 120");
    const m = [0,40,80].map(start => axis.map(k => {
      let sum = 0n;
      for (let j = 0; j < 39; j++)
        sum += path[start+j][k] * BigInt(20-Math.abs(19-j));
      return floor(sum, 400n);
    }));
    const v = axis.map(k => floor(m[2][k]-m[0][k], 80n));
    if (!b) return {m, v, turns:null};
    let turns = 0, x = 0n, y = 0n;
    for (let t = 10; t <= 110; t++) {
      const [u,w] = axis.map(k => {
        let sum = 0n;
        for (let j = t-10; j <= t+10; j++) sum += path[j][k];
        return path[t][k] - floor(sum, 21n);
      });
      const det = x*w-y*u;
      if (y <= 0n && w > 0n && det > 0n) turns++;
      if (w <= 0n && y > 0n && det < 0n) turns--;
      x = u;
      y = w;
    }
    return {m, v, turns};
  }

  function run(e, b, onSlice) {
    const walk = new Crossed(16, e, b);
    let a = launch(walk);
    const den = weights(a).reduce((x,y) => x+y);
    const path = [[0n,0n]];
    if (onSlice) onSlice(0, a, path[0]);
    for (let t = 0; t < 120; t++) {
      a = walk.step(a,t);
      const delta = current(weights(a), den << BigInt(2*(t+1)));
      path.push(axis.map(k => path[t][k]+delta[k]));
      if (onSlice) onSlice(t+1, a, path[t+1]);
    }
    return {path, ...analyse(path,b)};
  }

  const api = Object.freeze({Q, D, U, F, Crossed, launch, weights, current, analyse, run});
  if (typeof module !== "undefined" && module.exports) module.exports = api;
  else global.WalkCrossedLab = api;
})(globalThis);
