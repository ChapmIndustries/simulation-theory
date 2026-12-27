/* Explorer 13. Driven transverse XB-5 sector only. Each stripe r=x+y
 * stores the x component. The y component is its negative. The applied
 * current is input to a replay, never synthesized from a fitted curve. */
(function (root) {
  "use strict";
  const common = typeof module !== "undefined" && module.exports;
  const {D, link, nearestEven} = common ? require("./walk_waves_lab.js") : root.WalkWavesLab;
  const W = 24, T = 128, sites = Array.from({length:W}, (_,i) => i);
  const f = 2n * D * D;
  const next = r => (r + 1) % W, prev = r => (r + W - 1) % W;
  const mix = ([x,y], [a,b], sign) => [x + sign*a, y + sign*b];
  const mul = ([x,y], [a,b]) => [x*a - y*b, x*b + y*a];
  const norm = ([x,y]) => x*x + y*y;

  function start(s) {
    if (s !== 2 && s !== 3) throw new RangeError("XB-5 density");
    const turns = [[1n,0n], [0n,1n], [-1n,0n], [0n,-1n]];
    const psi = sites.map(r => [0,3,0,3].map(k => turns[(r+k)%4].slice()));
    const zeros = () => sites.map(() => 0n);
    return {s, t:0n, B:1n << 44n, e:zeros(), v:zeros(), j:zeros(), b:zeros(), psi};
  }

  function step(old, sheet) {
    if (old.t >= 128n) throw new RangeError("XB-5 drive window");
    if (!Array.isArray(sheet) || sheet.length !== W ||
        !sites.every(r => Number.isSafeInteger(sheet[r]) && Math.abs(sheet[r]) <= 2**44))
      throw new RangeError("invalid source sheet");
    const h = sites.map(r => old.v[r] - 355n*old.e[r]);
    const links = h.map(x => link(nearestEven(3n**17n*x, 1808n*old.B)));
    const psi = sites.map(r => {
      const a = old.psi[prev(r)], z = old.psi[next(r)];
      const [u,v] = links[prev(r)], [x,y] = links[r];
      // The y kick is opposite the x kick. Both y hops also change
      // the sign of the carrier when moving to our representatives.
      return [
        mul(mix(a[0], a[1], 1n), [u,v]),
        mul(mix(a[0], a[1], -1n), [-u,v]),
        mul(mix(z[2], z[3], 1n), [x,-y]),
        mul(mix(z[2], z[3], -1n), [-x,-y])
      ];
    });
    const B = f*old.B, unit = BigInt(old.s)**2n << 36n;
    const j = sites.map(r => unit * (norm(psi[next(r)][0]) - norm(psi[r][2])));
    // Faraday first. The factor f is even, so halving it is exact.
    const b = sites.map(r => f*old.b[r] + (f/2n)*(old.e[next(r)] - old.e[r]));
    const e = sites.map(r => f*old.e[r] + b[r] - b[prev(r)] - j[r] - (B >> 44n)*BigInt(sheet[r]));
    return {s:old.s, t:old.t+1n, B, e, v:h.map(x => f*x), j, b, psi};
  }

  // Only observation uses Q80 and Q24. Keep the same two roundings as
  // Python, including nearest-even at negative half-integers.
  function display(x) {
    const n = Number(x);
    if (!Number.isSafeInteger(n)) throw new RangeError("unsafe display sample");
    return n;
  }
  function read(state) {
    return state.e.map(x => nearestEven(x << 92n, state.B));
  }
  function sample(state) {
    return read(state).map(x => display(nearestEven(x, 1n << 56n)));
  }
  function replay(s, source) {
    if (!Array.isArray(source) || source.length !== T) throw new RangeError("incomplete drive");
    let state = start(s);
    const raw = [sample(state)];
    for (const sheet of source) {
      state = step(state, sheet);
      raw.push(sample(state));
    }
    return raw;
  }

  // XB-5 estimates these quadratures in Python using all 128 driven
  // slices. Synthesize the drive component, not the switch-on transient.
  function response(c, t) {
    if (!Number.isInteger(t) || t < 0 || t > T) throw new RangeError("unknown tick");
    const [a,b] = c.channels, [x,y] = c.trig[t].map(BigInt);
    return sites.map(r => display(nearestEven(BigInt(a[r])*x + BigInt(b[r])*y, 1n << 136n)));
  }
  function isqrt(x) {
    if (x < 2n) return x;
    let p = 1n << BigInt((x.toString(2).length + 1) >> 1);
    for (;;) {
      const q = (p + x/p) >> 1n;
      if (q >= p) return p;
      p = q;
    }
  }
  function amplitude(c) {
    const [a,b] = c.channels;
    return sites.map(r => display(isqrt(BigInt(a[r])**2n + BigInt(b[r])**2n) >> 56n));
  }
  // Direction diagnostic only. The full XB-5 gate also fits both
  // travelling amplitudes and checks the residual and wavenumber.
  function forward(c) {
    const [a,b] = c.channels.map(row => row.map(BigInt));
    let flow = 0n;
    for (let r = 10; r < 18; r++) flow += a[r]*b[r+1] - b[r]*a[r+1];
    return flow > 0n;
  }

  const api = Object.freeze({W, T, start, step, read, sample, replay, response, amplitude, forward});
  if (common) module.exports = api;
  else root.WalkLightLab = api;
})(globalThis);
