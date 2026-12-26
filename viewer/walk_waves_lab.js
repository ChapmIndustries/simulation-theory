/* Explorer 12. Full XB-4 diagonal histories on the periodic 32-site quotient.
 * Each site stores the outgoing x link. The y link is minus the previous
 * x link and curl is zero in this sector. No fitted curves or float state.
 */
(function (root) {
  "use strict";
  const W = 32, T = 136, sites = Array.from({length: W}, (_, i) => i);
  const quadrant = [
    1073741824n, 1068571464n, 1053110176n, 1027506862n, 992008094n, 946955747n,
    892783698n, 830013654n, 759250125n, 681174602n, 596538995n, 506158392n,
    410903207n, 311690799n, 209476638n, 105245103n, 0n
  ];
  const radii = Array.from({length: 12}, (_, i) => 3n ** BigInt(17-i));
  const D = radii.reduce((d, r) => d * (r*r + 1n), 1n);
  const f = 2n*D*D, g = 9n << 36n;
  const left = r => (r + W - 1) % W, right = r => (r + 1) % W;
  const conj = ([x,y]) => [x,-y];
  const mul = ([x,y], [a,b]) => [a*x - b*y, a*y + b*x];
  const norm = ([x,y]) => x*x + y*y;
  const mix = ([x,y], [a,b], sign) => [x + sign*a, y + sign*b];

  function mode(m) {
    if (!Number.isInteger(m) || m < 0 || m > 3) throw new RangeError("wave number");
    return m;
  }
  function pattern(m) {
    mode(m);
    return sites.map(r => {
      const k = (2*r + 1)*m % 64;
      const j = Math.min(k, 64-k);
      return j <= 16 ? quadrant[j] : -quadrant[32-j];
    });
  }

  function nearestEven(n, d) {
    if (d <= 0n) throw new RangeError("positive denominator required");
    if (n < 0n) return -nearestEven(-n, d);
    const q = n / d, rem = 2n*(n % d);
    return q + (rem > d || (rem === d && q % 2n === 1n) ? 1n : 0n);
  }
  function link(a) {
    if (a < -265720n || a > 265720n) throw new RangeError("phase overflow");
    let z = [1n, 0n];
    for (const R of radii) {
      // Balanced digit in {-1,0,1}, including for negative a.
      const d = ((a + 1n) % 3n + 3n) % 3n - 1n;
      a = (a - d) / 3n;
      z = mul(z, [R*R + 1n - 2n*d*d, 2n*R*d]);
    }
    return z;
  }

  function start(m) {
    const e = pattern(m), B = 1n << 44n;
    const turns = [[1n,0n], [0n,1n], [-1n,0n], [0n,-1n]];
    const psi = sites.map(r => [0,3,0,3].map(k => turns[(r+k)%4].slice()));
    return {m, t: 0n, B, e, v: sites.map(() => 0n), j: sites.map(() => 0n),
      rho: sites.map(() => 9n*(B >> 6n)), psi};
  }
  function step(s) {
    if (s.t >= 136n) throw new RangeError("tick budget");
    const h = sites.map(r => s.v[r] - 355n*s.e[r]);
    const links = h.map(x => link(nearestEven(radii[0]*x, 1808n*s.B)));
    const psi = sites.map(r => {
      const l = left(r), p = right(r);
      const a = s.psi[l], b = s.psi[p];
      // N arrives from r+1 over y(r+1) = -x(r). S reverses y(r).
      return [
        mul(mix(a[0], a[1], 1n), links[l]),
        mul(mix(b[0], b[1], -1n), conj(links[r])),
        mul(mix(b[2], b[3], 1n), conj(links[r])),
        mul(mix(a[2], a[3], -1n), links[l])
      ];
    });
    const weights = psi.map(site => site.map(norm));
    const j = sites.map(r => g * (weights[right(r)][0] - weights[r][2]));
    const rho = weights.map(([a,b,c,d]) => g * (a+b+c+d));
    const e = sites.map(r => f*s.e[r] - j[r]);
    return {m: s.m, t: s.t + 1n, B: f*s.B, e, v: h.map(x => f*x), j, rho, psi};
  }

  // Floor as in Python, even just below zero. Never feed samples back.
  function scaled(x, B) {
    const n = x << 62n;
    const q = n < 0n ? -1n - ((-n - 1n) / B) : n / B;
    const value = Number(q);
    if (!Number.isSafeInteger(value)) throw new RangeError("sample outside exact display range");
    return value;
  }
  function sample(s) {
    const mobile = 9n*(s.B >> 6n);
    return {field: s.e.map(x => scaled(x, s.B)),
      density: s.rho.map(x => scaled(x - mobile, s.B)),
      current: s.j.map(x => scaled(x, s.B))};
  }

  function reduced(n, d) {
    let a = n, b = d;
    while (b) [a, b] = [b, a % b];
    return [n/a, d/a];
  }
  function timing(m, field) {
    const w = pattern(m);
    if (field.length !== T+1) throw new RangeError("incomplete history");
    const z = field.map(row => {
      if (row.length !== W || !row.every(Number.isSafeInteger)) throw new RangeError("bad field");
      return w.reduce((sum, weight, r) => sum + weight*BigInt(row[r]), 0n);
    });
    // Locate maxima without requiring the offset field to cross zero.
    const bin = [1n], peaks = [];
    for (let j = 1n; j <= 16n; j++) bin.push(bin[bin.length-1]*(17n-j)/j);
    let prev = 0n;
    for (let t = 9; t <= T-9; t++) {
      const y = bin.reduce((sum, c, j) => sum + c*(z[t+j-7] - z[t+j-9]), 0n);
      if (prev > 0n && y <= 0n) {
        const d = prev - y;
        peaks.push([BigInt(t-1)*d + prev, d]);
      }
      prev = y;
    }
    const count = peaks.length;
    if (count < 2) return {count, period: null};
    const [a,b] = peaks[0], [c,d] = peaks[count-1];
    return {count, period: reduced(c*b - a*d, b*d*BigInt(count-1))};
  }
  function hundredths(period) {
    if (period === null) return null;
    const [n,d] = period;
    return Number((200n*n + d)/(2n*d));
  }
  function baseline(m) { return mode(m) === 0 ? 1 : 0; }
  function verdict([a,b], [c,d], choice) {
    if (choice === "Longer") return a*d > c*b;
    if (choice === "Shorter") return a*d < c*b;
    throw new RangeError("choose Longer or Shorter");
  }

  const api = Object.freeze({W, T, D, pattern, nearestEven, link, start, step, sample,
    timing, hundredths, baseline, verdict});
  if (typeof module !== "undefined" && module.exports) module.exports = api;
  else root.WalkWavesLab = api;
})(globalThis);
