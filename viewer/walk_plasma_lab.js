/* Explorer 11. RationalPhaseWalk v0.1, XB-3 base preparation only.
 * The uniform 4×4 mode has one independent site. No trajectory or
 * fitted period enters the update. All numerical state is BigInt.
 */
(function (root) {
  "use strict";
  const Q = 1n << 30n;
  const modes = ["full", "feedback-off", "phase-off"];

  function start(s, mode = "full") {
    if (![1, 2, 3].includes(s) || !modes.includes(mode)) throw new RangeError("XB-3 setting");
    return { s: BigInt(s), mode, t: 0n, a: 0n, L: 1n, B: 1n << 17n,
      U: 1n, V: 0n, W: 0n, I: 0n, psi: [[1n, 0n], [0n, -1n], [1n, 0n], [0n, -1n]] };
  }

  function nearestEven(n, d) {
    if (d <= 0n) throw new RangeError("positive divisor required");
    if (n < 0n) return -nearestEven(-n, d);
    const q = n / d, r = n % d;
    return q + (2n*r > d || (2n*r === d && q % 2n === 1n) ? 1n : 0n);
  }

  function link(a) {
    if (a < -Q/256n || a > Q/256n) throw new RangeError("link outside pilot");
    const base = 4n*Q*Q;
    return [base - a*a, 4n*Q*a, base + a*a];
  }

  // Mix at the sender. Its carrier relative to the origin is turn*i.
  function hop([x, y], [u, v], sign, turn, b, c) {
    const r = -turn * (y + sign*v), j = turn * (x + sign*u);
    return [b*r - c*j, b*j + c*r];
  }

  const square = ([x, y]) => x*x + y*y;
  function velocity(w) {
    const [e, n, west, south] = w.psi.map(square);
    return [e - west, e + n + west + south];
  }

  function step(w) {
    if (w.t >= 1057n) throw new RangeError("tick budget");
    const h = w.mode === "phase-off" ? w.V : w.V - 355n*w.U;
    const a = nearestEven(Q*h, 904n*w.B);
    const [b, c, D] = link(a), f = 2n*D*D;
    const [e, n, west, south] = w.psi;
    // Only west, south, east and north neighbours, in arrival order.
    const psi = [
      hop(e, n, 1n, -1n, b, c),
      hop(e, n, -1n, 1n, b, -c),
      hop(west, south, 1n, 1n, b, -c),
      hop(west, south, -1n, -1n, b, c),
    ];
    const j = 512n*w.s*w.s * (square(psi[0]) - square(psi[2]));
    const applied = w.mode === "feedback-off" ? 0n : j;
    const before = f*w.U, U = before - applied;
    // I_old + j_old = 0 identically on every history from start().
    return { s: w.s, mode: w.mode, t: w.t + 1n, a, L: D*w.L, B: f*w.B,
      U, V: f*h, W: f*f*w.W + (before + U)*applied, I: -j, psi };
  }

  function crossing(old, next) {
    if (old.U <= 0n || next.U > 0n) return null;
    const before = old.U * (next.B / old.B);
    const d = before - next.U;
    return [BigInt(old.t)*d + before, d];
  }

  function meanInterval(times) {
    if (times.length < 2) return null;
    const [a, b] = times[0], [c, d] = times[times.length - 1];
    return [c*b - a*d, BigInt(times.length - 1)*b*d];
  }

  // These small signed integers are for display only. Match Python floor
  // division even just below zero, where BigInt division truncates to zero.
  function floor(n, d) {
    return Number(n / d - (n % d < 0n ? 1n : 0n));
  }

  function plotPoint(w) {
    const [dx, mass] = velocity(w);
    return [floor((w.U << 17n) * 1000000n, w.B), floor(dx * 1000000000n, mass)];
  }

  function tenths(period) {
    if (!period) return null;
    const [n, d] = period;
    return Number((20n*n + d) / (2n*d));
  }

  function trace(s, mode, ticks = 256) {
    if (!Number.isInteger(ticks) || ticks < 0 || ticks > 1057) throw new RangeError("tick budget");
    let w = start(s, mode);
    const plot = [plotPoint(w)], times = [];
    while (w.t < ticks) {
      const next = step(w), time = crossing(w, next);
      if (time) times.push(time);
      w = next;
      plot.push(plotPoint(w));
    }
    return { plot, count: times.length, periodTenths: tenths(meanInterval(times)) };
  }

  const api = Object.freeze({ start, step, nearestEven, link, velocity, crossing, meanInterval, plotPoint, tenths, trace });
  if (typeof module !== "undefined" && module.exports) module.exports = api;
  else root.WalkPlasmaLab = api;
})(globalThis);
