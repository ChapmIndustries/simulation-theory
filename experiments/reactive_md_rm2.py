"""Registered RM-2. PYTHONPATH=src python experiments/reactive_md_rm2.py [part]."""
from __future__ import annotations

import argparse
import hashlib
import json
from concurrent.futures import ProcessPoolExecutor
from fractions import Fraction
from itertools import product
from math import atan2, degrees, hypot
from pathlib import Path
from random import Random

import numpy as np

from simtheory import chem_shell as shell
from simtheory.contracts import reactive_bend as m
from simtheory.contracts import reactive_md as old

REGISTRATION = "e62c4ca058fd8c0602cc29bdcdad09d1d40acb76df756f7f2738b8f4b1ab439e"
LIGHT = 2.99792458e-5  # cm/fs
NSTEP = 65536


def check_registration():
    p = Path(__file__).resolve().parents[1] / "runs/2026-12-28_reactive_md_rm2_REGISTRATION.md"
    if hashlib.sha256(p.read_bytes()).hexdigest() != REGISTRATION:
        raise ValueError("registration mismatch")


def equilibrium():
    with ProcessPoolExecutor(max_workers=6) as pool:
        rows = list(pool.map(shell.chain, product(range(7), range(6))))
    return dict(chains=rows, **shell.summarize(rows))


def water(x, y):
    h = 8*m.Q
    return m.State(2*h, (1, 0, 0), ((h, h, h), (h+x, h+y, h), (h+x, h-y, h)), (m.ZERO,)*3)


def pe(s):
    return m.potential(s.species, m.neighbours(s.box, s.x))


def minimum(a, b):
    x, y = round(a*m.Q), round(b*m.Q)
    u = pe(water(x, y))
    step = m.Q//16
    while step:
        e, i, j = min((pe(water(x+dx, y+dy)), x+dx, y+dy)
                      for dx, dy in product((-step, 0, step), repeat=2) if dx or dy)
        if e < u:
            x, y, u = i, j, e
        else:
            step //= 2
    return water(x, y), dict(x=x, y=y, U=u/m.U, angle=2*degrees(atan2(y, x)), r=hypot(x, y)/m.Q)


def internals(q):
    a, b = q[1]-q[0], q[2]-q[0]
    r, t = np.linalg.norm(a), np.linalg.norm(b)
    return np.array([np.arccos(np.clip((a@b)/(r*t), -1, 1)),
                     (r+t)/np.sqrt(2), (r-t)/np.sqrt(2)])


def modes(s):
    h = m.Q//4096
    def u(*increments):
        x = [list(v) for v in s.x]
        for i, sign in increments:
            x[i//3][i % 3] += sign*h
        return pe(m.State(s.box, s.species, tuple(map(tuple, x)), s.p))
    mass = np.repeat([m.MASS[i]/1024 for i in s.species], 3)
    matrix = np.empty((9, 9))
    for i in range(9):
        matrix[i, i] = (u((i, 1))+u((i, -1))-2*u()) * 4096**2/m.U
        for j in range(i):
            cross = sum(a*b*u((i, a), (j, b)) for a, b in product((-1, 1), repeat=2))
            matrix[i, j] = matrix[j, i] = cross*4096**2/(4*m.U)
    lam, vec = np.linalg.eigh(matrix/np.sqrt(np.outer(mass, mass)))
    nu = np.sign(lam)*np.sqrt(abs(lam)/float(old.AMU_A2_FS2_IN_EV))/(2*np.pi*LIGHT)
    q = np.array(s.x)/m.Q
    projections = []
    for v in vec.T[-3:]:
        dx = 1e-5*(v/np.sqrt(mass)).reshape(3, 3)
        z = (internals(q+dx)-internals(q-dx))/2e-5
        z[0] *= np.linalg.norm(q[1]-q[0])
        projections.append(abs(z).tolist())
    ok = (max(abs(nu[:6])) < 20 and max(abs(nu[-3:]/[1595, 3657, 3756]-1)) <= .03
          and np.argmax(projections, axis=1).tolist() == [0, 1, 2])
    return dict(cm=nu.tolist(), projections=projections, G2=bool(ok))


def hot():
    x = []
    for k, centre in enumerate(list(product((2, 7, 12), repeat=3))[:12]):
        a, b, c = (v*m.Q for v in centre)
        x.append((a, b, c))
        if k < 4:
            x.append((a+round(.74144*m.Q), b, c))
    rng = Random(581)
    p = [[rng.randint(-70000000, 70000000) for _ in range(3)] for _ in x]
    for k in range(3):
        mu = sum(r[k] for r in p)//len(p)
        for r in p:
            r[k] -= mu
        p[0][k] -= sum(r[k] for r in p)
    return m.State(15*m.Q, (0,)*16, tuple(x), tuple(tuple(a*4096 for a in v) for v in p))


def drift(s, is_water):
    start = s
    ok = True
    energies, signal = [], []
    prev = last = None
    maximum = Fraction(0)
    bound_sum = 0.
    counts = []
    for t in range(NSTEP):
        f = s.forces()
        e = s.energy(f)
        if t:
            bound = m.error_bound(s.species, s.p, prev, f)
            ok &= abs(e-last) <= bound
            maximum = max(maximum, bound)
            bound_sum += float(bound)
        prev, last = f, e
        energies.append(e)
        if is_water:
            signal.append(internals(np.asarray(s.x)/m.Q))
        else:
            counts.append(len(f.bonds))
        s = s._advance(f)
        ok &= s.momentum() == start.momentum() and s.species == start.species
        if t == 255:
            back = s
            for _ in range(256):
                back = back.unstep()
            ok &= back == start
    span = max(energies)-min(energies)
    shift = (sum(energies[-8192:])-sum(energies[:8192]))/8192
    scale = 1000000 if is_water else 100
    result = dict(E0=float(energies[0]), E_last=float(energies[-1]), span=float(span),
                  shift=float(shift), max_bound=float(maximum), sum_bounds=bound_sum,
                  root0=start.root().hex(), root_end=s.root().hex(),
                  G3=bool(scale*span <= 10 and scale*abs(shift) <= 1), G4=bool(ok))
    if is_water:
        freq = np.fft.rfftfreq(NSTEP, d=old.DT_FS*LIGHT)
        peaks = []
        for z, (lo, hi) in zip(np.array(signal).T, [(800, 2400), (3000, 4500), (3000, 4500)]):
            power = abs(np.fft.rfft((z-z.mean())*np.hanning(NSTEP)))
            band = (freq >= lo) & (freq <= hi)
            peaks.append(float(freq[band][power[band].argmax()]))
        result["fft_cm"] = peaks
    else:
        result["edge_range"] = [min(counts), max(counts)]
    return result


def water_test():
    s, one = minimum(.7, .7)
    _, two = minimum(.45, .90)
    linear = pe(water(0, round(.96966*m.Q)))/m.U
    ok = all(abs(q["angle"]-104.5) <= 1 and abs(q["r"]-.958) <= .03 and q["U"] < linear
             for q in (one, two))
    d = (round(.004*m.Q), round(.002*m.Q), 0)
    x = m.plus(s.x, (m.ZERO, d, m.ZERO))
    return dict(G1=ok, minima=[one, two], linear=linear, modes=modes(s),
                drift=drift(m.State(s.box, s.species, x, s.p), True))


def legacy_test(init=None):
    init = hot() if init is None else init
    x = [[m.nearest(a, 4096) for a in v] for v in init.x]
    p = [[a//4096 for a in v] for v in init.p]
    s = old.ChemState(init.box//4096, init.species, x, p)
    energies = []
    for _ in range(NSTEP):
        prev = s.P
        f = s.step()
        energies.append(s.kinetic_ev(prev, s.P)+old.potential_ev(f))
    return dict(E0=energies[0], E_last=energies[-1], span=max(energies)-min(energies),
                shift=(sum(energies[-8192:])-sum(energies[:8192]))/8192, root_end=s.state_root().hex())


def verdict(water_part, hot_part, eq):
    return dict(G1=water_part["G1"], G2=water_part["modes"]["G2"],
                G3=water_part["drift"]["G3"] and hot_part["G3"],
                G4=water_part["drift"]["G4"] and hot_part["G4"], G5=eq["G5"])


def main():
    check_registration()
    parts = {"water": water_test, "hot": lambda: drift(hot(), False),
             "legacy": legacy_test, "equilibrium": equilibrium}
    parser = argparse.ArgumentParser()
    parser.add_argument("part", choices=["all", *parts], nargs="?", default="all")
    part = parser.parse_args().part
    out = {k: f() for k, f in parts.items() if part in ("all", k)}
    if part == "all":
        out["gates"] = verdict(out["water"], out["hot"], out["equilibrium"])
        out["RM-2"] = "PASS" if all(out["gates"].values()) else "FAIL"
    print(json.dumps(out, sort_keys=True, allow_nan=False, indent=1))


if __name__ == "__main__":
    main()
