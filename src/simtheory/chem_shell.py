"""RM-2 analysis only. Fixed-energy configurational MH for hydrogen."""
from __future__ import annotations

from functools import cache
from itertools import product
from math import isqrt, log, log1p, sqrt
from random import Random

import numpy as np

from simtheory import chem_equilibrium as ce
from simtheory.contracts import reactive_bend as model
from simtheory.contracts import reactive_md as old

ARMS = ("legacy", "full", "noV", "noW", "neither", "double", "dilute")
N = 128
A = 1.5*(N-1)*ce.KB_EV
ENERGY = 40
METRICS = ("n", "T", "dimer", "short", "shell", "larger", "inner_edges")
OFFSETS = tuple(product((-1, 0, 1), repeat=3))


@cache
def legacy_rows():
    t = old.pair_tables(0)
    return tuple(tuple(map(int, t[k])) for k in ("VR", "VA", "W"))


def legacy_order(x):
    if x <= 0:
        return old.ONE
    xe = x*x // (2*old.SMOOTH) if x < old.SMOOTH else x-old.SMOOTH//2
    y = (old.ONE**2) // (old.ONE + ((xe*old.BOND_STRENGTH) >> 24))
    return isqrt(y << 24)


def row(s, arm):
    if arm == "legacy":
        sigma = s >> 20
        if sigma >= old.SIGMA_CUT[0]:
            return None
        i, f = divmod(sigma, 1024)
        v, a, w = (t[i] + ((t[i+1]-t[i])*f >> 10) for t in legacy_rows())
        return v, a, w, sigma < (121 * old.ONE // 1600)
    if 100*s >= (17*model.Q)**2:
        return None
    v, a, w, _ = model.radial(0, s)
    inside = 100*s < (11*model.Q)**2
    if not inside:
        if arm in ("noV", "neither"):
            v = a = 0
        if arm in ("noW", "neither"):
            w = 0
    return v, a, w, inside


def energy_order(r, zi, zj, arm):
    v, a, w, inside = r
    if arm == "legacy":
        b = legacy_order(zi-w)*legacy_order(zj-w) >> 24
        return v - ((a*b) >> 24), inside and b > old.ONE//2
    strength = model.STRENGTH * (2 if arm == "double" else 1)
    b = model.order(zi-w, strength)*model.order(zj-w, strength) >> 96
    return model.pair_energy(v, a, b), inside and b > model.S//2


class Gas:
    """Adjacency cache. One relocation changes the star and its incident energies."""

    def __init__(self, arm, paired):
        self.arm = arm
        self.q, self.u = (2**20, old.ONE) if arm == "legacy" else (model.Q, model.U)
        self.box = (256 if arm == "dilute" else 30)*self.q
        self.w = 17*self.q//10
        self.nc = self.box//(self.w+1)
        self.factor = self.box**3 / ((N-1)*(2*self.w+1)**3)
        self.x, self.cells = [], {}
        self.adj = [{} for _ in range(N)]
        self.z = [0]*N
        self.edges = {}
        self.pe = 0
        for a, b, c in product(range(6), repeat=3):
            for shift in ((0, model.nearest(74144*self.q, 100000)) if paired else (0,)):
                p = ((2+5*a)*self.q+shift, (2+5*b)*self.q, (2+5*c)*self.q)
                i = len(self.x)
                self.x.append(p)
                self.cells.setdefault(self.key(p), set()).add(i)
                near, _ = self.query(i, p)
                self.install(i, near)
                if len(self.x) == N:
                    return

    def key(self, p):
        return tuple(x*self.nc//self.box for x in p)

    def query(self, i, p):
        """Count covering proposal cubes, even in the corners outside the ball."""
        n, box, w = self.nc, self.box, self.w
        x, y, z = p
        a, b, c = self.key(p)
        near, m = {}, 0
        for da, db, dc in OFFSETS:
            for j in self.cells.get(((a+da) % n, (b+db) % n, (c+dc) % n), ()):
                if j == i:
                    continue
                u, v, t = self.x[j]
                dx, dy, dz = abs(x-u), abs(y-v), abs(z-t)
                dx, dy, dz = min(dx, box-dx), min(dy, box-dy), min(dz, box-dz)
                if max(dx, dy, dz) <= w:
                    m += 1
                    r = row(dx*dx+dy*dy+dz*dz, self.arm)
                    if r is not None:
                        near[j] = r
        return near, m

    def install(self, i, new):
        """Install or restore a star. No accumulation of floating-point deltas."""
        old_star = self.adj[i]
        touched = old_star.keys() | new.keys()
        for j, r in old_star.items():
            self.z[j] -= r[2]
            del self.adj[j][i]
            self.pe -= self.edges.pop((min(i, j), max(i, j)))[0]
        self.adj[i] = new
        self.z[i] = sum(r[2] for r in new.values())
        for j, r in new.items():
            self.z[j] += r[2]
            self.adj[j][i] = r
        for j in touched:
            for k, r in self.adj[j].items():
                if k in touched and k < j:
                    continue
                key = (min(j, k), max(j, k))
                e, bond = energy_order(r, self.z[j], self.z[k], self.arm)
                self.pe += e - self.edges.get(key, (0,))[0]
                self.edges[key] = e, bond, r[3]

    def attempt(self, rng):
        i = rng.randrange(N)
        if rng.randrange(2):
            j = rng.randrange(N-1)
            centre = self.x[j + (j >= i)]
            p = tuple((x+rng.randint(-self.w, self.w)) % self.box for x in centre)
        else:
            p = tuple(rng.randrange(self.box) for _ in range(3))
        prev, m = self.query(i, self.x[i])
        proposed, n = self.query(i, p)
        if prev != self.adj[i]:
            raise ArithmeticError("stale neighbourhood")
        kinetic = ENERGY*self.u - self.pe
        self.install(i, proposed)
        after = ENERGY*self.u - self.pe
        if after > 0:
            log_ratio = ((1.5*(N-1)-1)*log(after/kinetic)
                         + log1p(self.factor*m) - log1p(self.factor*n))
            if log_ratio >= 0 or log(1-rng.random()) < log_ratio:
                self.cells[self.key(self.x[i])].remove(i)
                self.cells.setdefault(self.key(p), set()).add(i)
                self.x[i] = p
                return True
        self.install(i, prev)
        return False

    def sample(self):
        degree = [0]*N
        for (i, j), (_, bond, _) in self.edges.items():
            if bond:
                degree[i] += 1
                degree[j] += 1
        pairs = dimer = short = shell = inner = 0
        for (i, j), (e, bond, inside) in self.edges.items():
            inner += inside
            if bond and degree[i] == degree[j] == 1:
                pairs += 1
                dimer += e
            elif inside:
                short += e
            else:
                shell += e
        if dimer+short+shell != self.pe:
            raise ArithmeticError("energy bookkeeping")
        larger = sum(d > 0 for d in degree)-2*pairs
        return (pairs, (ENERGY-self.pe/self.u)/A, dimer/self.u, short/self.u,
                shell/self.u, larger, inner)


def chain(task):
    a, j = task
    seed = 8100 + 100*a + j
    gas, rng = Gas(ARMS[a], j % 2), Random(seed)
    samples, accepted = [], 0
    for t in range(1, 240001):
        accepted += gas.attempt(rng)
        if t > 48000 and t % 64 == 0:
            samples.append(gas.sample())
    x = np.array(samples)
    return dict(arm=gas.arm, seed=seed, acceptance=accepted/240000,
                first=float(x[:1500, 0].mean()), last=float(x[1500:, 0].mean()),
                **dict(zip(METRICS, x.mean(axis=0).tolist())))


@cache
def predict(box):
    r = (np.arange(11000)+0.5)/10000
    def isolated(x):
        v, a, _, _ = model.radial(0, int(round(x*model.Q))**2)
        return model.pair_energy(v, a, model.S)/model.U
    v = np.array([isolated(x) for x in r])
    lo, hi = 300., 100000.
    for _ in range(80):
        t = (lo+hi)/2
        w = 4*np.pi*r*r*np.exp(-v/(ce.KB_EV*t))/10000
        integral = w.sum()
        u = (w*v).sum()/integral
        free = 2*N/(1+sqrt(1+4*N*integral/box**3))
        n = (N-free)/2
        if A*t+n*u > ENERGY:
            hi = t
        else:
            lo = t
    return dict(T=t, n=n, u=float(u), I=float(integral))


def summarize(rows):
    if sorted((r["arm"], r["seed"]) for r in rows) != sorted(
            (arm, 8100+100*a+j) for a, arm in enumerate(ARMS) for j in range(6)):
        raise ValueError("incomplete chain grid")
    summary = {}
    for arm in ARMS:
        sub = sorted((r for r in rows if r["arm"] == arm), key=lambda r: r["seed"])
        x = np.array([[r[k] for k in METRICS] for r in sub])
        if not np.isfinite(x).all():
            raise ArithmeticError("invalid statistic")
        m = dict(zip(METRICS, x.mean(axis=0).tolist()))
        se = dict(zip(METRICS, (x.std(axis=0, ddof=1)/sqrt(6)).tolist()))
        start = [float(x[i::2, 0].mean()) for i in (0, 1)]
        p = predict(256 if arm == "dilute" else 30)
        u = p["u"]
        budget = [-A*(m["T"]-p["T"])/u, -(m["dimer"]-m["n"]*u)/u,
                  -m["short"]/u, -m["shell"]/u]
        if abs(sum(budget)-(m["n"]-p["n"])) > 1e-8:
            raise ArithmeticError("budget did not close")
        summary[arm] = dict(mean=m, se=se, starts=start, ideal=p, budget=budget)
    d = summary["dilute"]
    m, p = d["mean"], d["ideal"]
    ok = (abs(m["n"]/p["n"]-1) <= .05 and abs(m["T"]/p["T"]-1) <= .03
          and d["se"]["n"] <= .015*p["n"] and abs(d["starts"][0]-d["starts"][1]) <= .04*p["n"])
    return dict(arms=summary, RM1=ce.predict(40, N, 30**3), G5=bool(ok))
