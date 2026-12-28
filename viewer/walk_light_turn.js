/* Explorer 14. Two XB-6 orientations only. E, b and v are constant
 * on 2x + sign*y = r mod 16. After removing i^(x-y), so are the four
 * channels. Each shift below is one physical edge on the 8 × 16 mesh.
 */
(function (root) {
  "use strict";
  const common = typeof module !== "undefined" && module.exports;
  const {D, link, nearestEven} = common ? require("./walk_waves_lab.js") : root.WalkWavesLab;
  const modes = ["full", "feedback-off", "phase-off"];
  const T = 64, B0 = 1n << 44n, f = 2n*D*D, unit = 1n << 38n;
  const sites = Array.from({length:16}, (_,r) => r);
  const add = (r, d) => (r + d + 16) % 16;
  const mul = ([x,y],[a,b]) => [x*a-y*b, x*b+y*a];
  const norm = ([x,y]) => x*x + y*y;
  const bar = ([x,y]) => [x,-y];
  const plusI = ([x,y]) => [-y,x];
  const minusI = ([x,y]) => [y,-x];
  const mix = ([x,y],[a,b],s) => [x+s*a, y+s*b];

  // First quadrant of cos(2πr/16), nearest even at Q32 for the launch
  // and Q48 for the independent measurement. No libm in the replay.
  const launch = [4294967296n,3968032378n,3037000500n,1643612827n,0n];
  const readout = [281474976710656n,260048969897066n,199032864766430n,107715810212518n,0n];
  function pattern(q, sign) {
    const p = sites.map(r => {
      const i = Math.min(r,16-r);
      return i <= 4 ? q[i] : -q[8-i];
    });
    return sites.map(r => [p[r]-p[add(r,-sign)], p[add(r,-2)]-p[r]]);
  }
  function dot(w, e) {
    return sites.reduce((sum,r) => sum + w[r][0]*e[r][0] + w[r][1]*e[r][1], 0n);
  }
  function start(tag, mode) {
    if ((tag !== "NE" && tag !== "SE") || !modes.includes(mode)) throw new RangeError("XB-6 setting");
    const sign = tag === "NE" ? 1 : -1;
    const e = pattern(launch,sign), w = pattern(readout,sign);
    const near = sites.map(r => [add(r,2),add(r,sign),add(r,-2),add(r,-sign)]);
    const psi = sites.map(() => [[1n,0n],[0n,-1n],[1n,0n],[0n,-1n]]);
    const zero = () => sites.map(() => [0n,0n]);
    return {tag,mode,near,w,initial:dot(w,e),t:0n,B:B0,e,v:zero(),j:zero(),b:sites.map(() => 0n),psi};
  }
  function step(old) {
    if (old.t >= 64n) throw new RangeError("XB-6 window");
    const {near,mode} = old, gain = mode === "phase-off" ? 0n : 355n;
    const h = sites.map(r => mix(old.v[r],old.e[r],-gain));
    const links = h.map(pair => pair.map(x => link(nearestEven(3n**17n*x,1808n*old.B))));
    const b = near.map(([right,up],r) => {
      const curl = old.e[right][1] - old.e[r][1] - old.e[up][0] + old.e[r][0];
      return f*old.b[r] - (f/4n)*curl;
    });
    const psi = near.map(([right,up,left,down],r) => {
      const a = old.psi[left], c = old.psi[down], z = old.psi[right], d = old.psi[up];
      // The sender's carrier divided by the receiver's carrier is
      // -i,+i,+i,-i for east,north,west,south respectively.
      return [
        minusI(mul(mix(a[0],a[1],1n),links[left][0])),
        plusI(mul(mix(c[0],c[1],-1n),links[down][1])),
        plusI(mul(mix(z[2],z[3],1n),bar(links[r][0]))),
        minusI(mul(mix(d[2],d[3],-1n),bar(links[r][1])))
      ];
    });
    const j = near.map(([right,up],r) => [
      unit*(norm(psi[right][0]) - norm(psi[r][2])),
      unit*(norm(psi[up][1]) - norm(psi[r][3]))
    ]);
    const e = near.map(([,,left,down],r) => {
      const [x,y] = mode === "feedback-off" ? [0n,0n] : j[r];
      return [f*old.e[r][0] + b[r] - b[down] - x,
              f*old.e[r][1] + b[left] - b[r] - y];
    });
    const v = h.map(([x,y]) => [f*x,f*y]);
    return {...old,t:old.t+1n,B:f*old.B,psi,b,e,v,j};
  }
  function sample(state) {
    const value = nearestEven((dot(state.w,state.e)*B0) << 24n, state.B*state.initial);
    const n = Number(value);
    if (!Number.isSafeInteger(n)) throw new RangeError("unsafe projection");
    return n;
  }

  // These clocks illustrate a fitted line, never the input to a tick.
  function select(data, tag, mode) {
    const row = data.cases.find(c => c.tag === tag && c.mode === mode);
    if (!row) throw new RangeError("unknown trace");
    return row;
  }
  function winner(data, mode) {
    const ne = select(data,"NE",mode).rate, se = select(data,"SE",mode).rate;
    // Rates are canonical nine-place strings in [0,1).
    return ne === se ? "tie" : ne > se ? "NE" : "SE";
  }
  function clock(rate, t) {
    if (typeof rate !== "string" || !/^0\.[0-9]{9}$/.test(rate) || !Number.isInteger(t) || t < 0 || t > T)
      throw new RangeError("clock input");
    const cycles = Number(rate)*t/(2*Math.PI);
    return {cycles, angle:360*cycles};
  }
  function split(data, mode) {
    if (!modes.includes(mode)) throw new RangeError("unknown connection");
    // XB-6 differences the unrounded fits. Preserve that independently printed result.
    return mode === "full" ? data.measured : "0.000000000";
  }
  const api = Object.freeze({T,start,step,sample,select,winner,clock,split});
  if (common) module.exports = api;
  else root.WalkLightTurn = api;
})(globalThis);
