"""XB-14 passive analysis. No model step takes any input from this module."""

import math
from hashlib import sha256
from pathlib import Path

import numpy as np

from .far_spectrum import elliptic, resolvent
from .reaction_forecast import shell

PLAN = Path(__file__).resolve().parents[2] / "runs/2026-12-28_near_far_REGISTRATION.md"
PIN = "458cbdc7930453972e2d658cb72925f61c55c320bf68fcfd9060fda5dcaee331"
LEGACY = {
    16: "9180e0ae7c07bd54291963ca0ac284538b55d6e92626c1a8bd27d3b6ae2b8f90",
    32: "659629c7fdbe6c0eb59b691090434f146b89b7b5b9e7bd20f27904a1350ef0c8",
}
RADII = (2, 4, 8, 12, 16, 24)
STEPS = 216


def require(ok, reason):
    if not ok:
        raise ValueError(reason)


def unit(Q):
    return 1 / (256*Q)**2


def window():
    box = np.ones(35, dtype=np.int64)
    pair = np.convolve(box, box)
    return np.convolve(pair, pair) / 35**4


def square(e, b, r):
    """Mean shadow. Inputs are DC values or peak phasors (apply 1/2 separately)."""
    h = len(b)//2
    lo, hi = slice(h-r, h+r), slice(h-r+1, h+r+1)
    edges = e[0, lo, lo], e[0, hi, lo], e[1, lo, lo], e[1, lo, hi]
    f = b[lo, lo]
    curl = edges[0]-edges[1]+edges[3]-edges[2]
    return float(sum(np.vdot(v, v).real for v in edges)/4 + np.vdot(f, 2*f-curl/2).real)


def static_e(size, h):
    charge = np.zeros((size, size))
    charge[0, :2] = (-.25, .25)
    v = 4*np.sin(math.pi*np.arange(size)/size)**2
    symbol = v[:, None] + v[None, :]
    symbol[0, 0] = 1  # zero numerator
    potential = np.fft.ifft2(np.fft.fft2(charge)/symbol).real
    t = np.arange(-h, h+1)
    grid = potential[np.ix_(t, t)]
    return np.stack((grid[:-1, :-1]-grid[:-1, 1:], grid[:-1, :-1]-grid[1:, :-1]))


def harmonic(w, panels, h):
    """XB-9g lattice Green function, evaluated also inside the source support."""
    u = np.arange(-h, h+1)
    kernel = np.zeros((len(u), len(u)), complex)
    for k, lam, weight in resolvent(w, panels):
        kernel += (np.exp(1j*np.outer(u, k))*weight) @ (lam[:, None]**abs(u))
    z = np.exp(1j*w)
    jx, jy = (1-z)*np.array([-.25, -.25j])
    # C J has three nonzero faces, namely (0,0), (-1,0) and (0,-1).
    b = (jx-jy)*kernel[:-1, :-1] + jy*kernel[:-1, 1:] - jx*kernel[1:, :-1]
    e = np.stack((b-np.roll(b, 1, 0), np.roll(b, 1, 1)-b))
    e[:, h, h] -= (jx, jy)
    e /= 1-z
    # Ignore all wrapped positions. Check both the outgoing work and the curl.
    x, y = e
    ce = y[:-1, 1:]-y[:-1, :-1]+x[:-1, :-1]-x[1:, :-1]
    err = ((1-z)*b[:-1, :-1] + z*ce/4)[1:, 1:]
    require(np.max(abs(err)) < 1e-10, "harmonic stencil")
    power = -float(np.vdot([jx, jy], (1+z)*e[:, h, h]).real)/4
    return e, b, power


def forecast():
    require(sha256(PLAN.read_bytes()).hexdigest() == PIN, "registration")
    w = 2*math.atan(1/11)
    amp = math.sin(w/2)/2
    p = 2*amp**2*elliptic(w)
    independent = shell([[[amp]], [[1j*amp]]], w, 256)
    require(abs(independent/p-1) <= 1e-10, "shell")
    d = 4*math.sin(w/2)**2
    flight = [2*math.sin(w)/math.sqrt(d*(1-d)), 4*math.sin(w)/math.sqrt(d*(2-d))]
    require(max(flight) <= 3, "retardation")
    levels = []
    h = max(RADII)+2
    for panels in (32, 64):
        dc = static_e(panels*16, h)
        e, b, work = harmonic(w, panels, h)
        require(abs(work/p-1) <= 1e-9, "Green work")
        levels.append([square(dc, np.zeros_like(b), r) + square(e, b, r)/2 for r in RADII])
    delta = max(abs(a/b-1) for a, b in zip(*levels, strict=True))
    require(delta <= .001, "resolution")
    c = (math.pi+2)/(256*math.pi**2)
    return dict(w=w, near_scale=.5/w, flight=flight, power=p, shell=independent, green=work,
                radii=list(RADII), mean_H=levels[-1], resolution=delta, fluence=137*p,
                physical_power=[p*unit(q) for q in (4, 8)],
                mean_L=1/32, dc_rings=[3*c/(4*r*r) for r in (4, 8)])


def legacy(q):
    """Original XB-9 supported sector, using frame A throughout."""
    from .contracts.walk_radiate import Radiator
    from .walk_radiate9 import freeze, launch

    freeze()
    law = Radiator(q, 96, 0, True)
    state = law.start(launch(q))
    digest = sha256()
    for t in range(125):
        if t:
            state = law.step(state)
        require(t == state.t, "legacy clock")
        for v in (state.k, state.re, state.field, state.support, state.total):
            digest.update((" ".join(map(str, v))+"\n").encode("ascii"))
    require(digest.hexdigest() == LEGACY[q], "legacy transcript")
    return digest.hexdigest()


def angle(a, b):
    from .contracts.massive_walker import heads

    x, y = (a.D-4*v for v in heads(a.psi))
    u, v = (b.D-4*v for v in heads(b.psi))
    require(x*x+y*y == a.D**2 and u*u+v*v == b.D**2, "Born orbit")
    w = math.atan2((x*v-y*u)/(a.D*b.D), (x*u+y*v)/(a.D*b.D))
    require(0 < w <= math.pi/16, "turn")
    return w


def unloaded(s):
    A, B = 1, 0
    for _ in range(s.t):
        A, B = 11*A-B, A+11*B
    for v, r in zip(s.psi, (2*A, 2*B, A+B, B-A), strict=True):
        require(v*v*8*122**s.t == r*r*s.D and v*r >= 0, "unloaded ray")


def longitudinal(s):
    i = len(s.b)//2

    def rho(y, x):
        ex, ey = s.e
        return (ex[y, x]-ex[y, x-1]+ey[y, x]-ey[y-1, x])/s.D

    x, y = rho(i, i+1), rho(i+1, i)
    return (x*x+y*y)/4 + (.5-1/math.pi)*x*y


def mean(values):
    require(len(values) == 137, "window length")
    return math.fsum(x*b for x, b in zip(values, window(), strict=True))


def measure(flux, inside, avg_e, series_l):
    """Retard only flux. Take all storage observations on the same late slice."""
    rows = []
    for r in RADII:
        samples = flux[r][7+3*r:144+3*r]
        rows.append((137*mean(samples), math.fsum(samples), mean(inside[r][79:])))
    dc = [square(avg_e, np.zeros_like(avg_e[0]), r) for r in (4, 8, 16)]
    return dict(fluence=[x[0] for x in rows], rectangular=[x[1] for x in rows],
                mean_H=[x[2] for x in rows], mean_L=mean(series_l[79:]),
                dc_rings=[dc[1]-dc[0], dc[2]-dc[1]])


def observe(case, progress=None):
    from fractions import Fraction

    from .contracts import near_far as law

    s = law.start(case)
    law.mw.audit_full(s)
    full = s.width == 128
    require(not full or (2*s.width-max(s.cuts)-4 > STEPS and s.cuts == RADII), "return")
    digest = sha256()
    early = sha256()
    flux, inside = ({r: [] for r in s.cuts} for _ in range(2))
    series_l, turns, debit = [], [], []
    first = None
    peak = adiabatic = 0.
    avg_e = np.zeros((2, 34, 34))
    weights = window()
    for t in range(1, STEPS+1):
        old = s
        h = law.coin(old)
        if h != 256 and first is None:
            first = t
        s = law.step(old)
        require(s.t == t, "clock")
        den = 4*s.D**2
        m2 = (s.D//old.D)**2
        turn = angle(old, s)
        turns.append(turn)
        debit.append((m2*old.k-s.k)/den)
        require(old.k > 0, "empty launch")
        adiabatic = max(adiabatic, (abs(s.k-m2*old.k)/(m2*old.k))/turn)
        peak = max(peak, 2*unit(s.Q)*(s.field/den))
        if s.mode != "live":
            unloaded(s)
            require(s.k == den*s.Q**2, "constant K")
        if s.mode == "neutral":
            require(not (s.field or s.heat or s.work or any(s.current) or s.e.any() or s.b.any()), "neutral")
        elif s.mode == "powered":
            require(old.supply*m2+s.work == s.supply, "support work")
        else:
            require(s.supply == 0 and m2*old.k+s.work == s.k, "live work")
        for r, v, before in zip(s.cuts, s.outside, old.outside, strict=True):
            diff = v-m2*before
            flux[r].append(diff/den)
            inside[r].append((s.field+s.heat-v)/den)
            if r == 12 and t <= 16:
                early.update((str(Fraction(diff, den))+"\n").encode())
        if full:
            series_l.append(longitudinal(s))
            if t >= 80:
                i = len(s.b)//2
                patch = s.e[:, i-17:i+17, i-17:i+17]
                avg_e += weights[t-80]*np.asarray(patch/s.D, dtype=float)
        for v in (t, s.D, h, *s.psi, *s.current, s.k, s.supply, s.work, s.field, s.heat,
                  s.magnet, *s.outside, *s.matter, *s.field_p, *s.layer_p, *s.mount):
            digest.update((hex(v)+"\n").encode())
        if progress is not None and t % 36 == 0:
            progress(case, t, s.k/den, s.field/den, s.heat/den, s.outside[-1]/den)
    if case == "powered":
        require(s.supply < den*s.Q**2 and s.supply+s.field == den*s.Q**2, "funding")
    if case != "taper":
        require(s.heat == 0, "unwanted heat")
    ans = dict(case=case, steps=s.t, ledger=digest.hexdigest(), early=early.hexdigest(),
               late12=flux[12][144:], first_loaded=first, peak_2H=peak, epsilon=adiabatic,
               turn_range=[min(turns), max(turns)], K=s.k/den, S=s.supply/den,
               debit=(den*s.Q**2-s.k)/den, field=s.field/den, heat=s.heat/den,
               cold=[x/den for x in s.outside], ending_H=[inside[r][-1] for r in s.cuts],
               mean_debit=mean(debit[7:144]))
    if full:
        ans.update(measure(flux, inside, avg_e, series_l))
    return ans


def errors(xs, refs):
    return [abs(a/b-1) for a, b in zip(xs, refs, strict=True)]


def within(actual, predicted, tolerance):
    return (1-tolerance)*predicted <= actual <= (1+tolerance)*predicted


def primary(row, pred):
    f = row["fluence"]
    require(row["steps"] == STEPS and len(f) == len(RADII), "incomplete primary")
    err = errors(f, [pred["fluence"]]*len(RADII))
    h_errors = errors(row["mean_H"], pred["mean_H"])
    l_error = abs(row["mean_L"]/pred["mean_L"]-1)
    dc = row["dc_rings"]
    dc_errors = errors(dc, pred["dc_rings"])
    ratio = dc[0]/dc[1] if dc[1] > 0 else 0.
    spread = max(f)/min(f)-1 if min(f) > 0 else None
    weak = row["epsilon"] <= .01
    feedback = row["first_loaded"] is not None
    paid = row["S"] == 0 and row["debit"] > 0
    radius = spread is not None and max(f) <= 1.03*min(f)
    forecast_ok = all(within(x, pred["fluence"], .05) for x in f) and min(f) > 0
    transport = weak and feedback and paid and radius and forecast_ok
    storage = (all(within(x, y, .06) for x, y in zip(row["mean_H"], pred["mean_H"], strict=True))
               and within(row["mean_L"], pred["mean_L"], .04)
               and all(within(x, y, .20) for x, y in zip(dc, pred["dc_rings"], strict=True))
               and within(ratio, 4, .15))
    return dict(power_error=err, spread=spread, H_error=h_errors, L_error=l_error,
                ring_errors=dc_errors, ring_ratio=ratio, weak=weak, changed_bin=feedback,
                paid=paid, radius=radius, prediction=forecast_ok, transport=transport,
                storage=storage, debit_over_power=row["mean_debit"]/pred["power"])


def boundary_control(rows, power):
    large = rows["live4"]
    rms = []
    first = True
    for name in ("mirror", "taper"):
        small = rows[name]
        first &= small["early"] == large["early"]
        pairs = zip(small["late12"], large["late12"], strict=True)
        require(len(large["late12"]) == 72, "late window")
        rms.append(math.sqrt(math.fsum((a-b)**2 for a, b in pairs)/72))
    heat = rows["mirror"]["heat"] == 0 and rows["taper"]["heat"] > 0
    ok = first and heat and rms[0] > .05*power and rms[1] < .5*rms[0]
    return dict(early_match=first, heat=heat, rms=rms, ok=ok)


def score(rows, pred, legacy_hashes):
    require(set(rows) == {"live4", "live8", "neutral", "powered", "mirror", "taper"}, "case set")
    for name, row in rows.items():
        require(row["case"] == name and row["steps"] == STEPS, "incomplete")
    n, p = rows["neutral"], rows["powered"]
    neutral = (n["K"] == 16 and n["field"] == n["heat"] == n["S"] == 0 and
               n["first_loaded"] is None and not any(n["cold"]))
    powered = p["K"] == 16 and p["S"] < 16 and p["field"] > 0 and p["first_loaded"] is None
    edge = boundary_control(rows, pred["power"])
    controls = neutral and powered and edge["ok"] and legacy_hashes == LEGACY
    live = [rows[k] for k in ("live4", "live8")]
    results = [primary(x, pred) for x in live]
    ratios = {}
    for key in ("fluence", "mean_H"):
        ratios[key] = [(x*unit(4))/(y*unit(8)) if y > 0 else 0.
                       for x, y in zip(live[0][key], live[1][key], strict=True)]
    scaling = all(within(x, 4, .05) for values in ratios.values() for x in values)
    ok = controls and scaling and all(r["transport"] and r["storage"] for r in results)
    return dict(neutral=neutral, powered=powered, legacy=legacy_hashes == LEGACY, boundary=edge,
                controls=controls, live4=results[0], live8=results[1], ratios=ratios,
                scaling=scaling, physics="INVALID" if not controls else ("PASS" if ok else "FAIL"))
