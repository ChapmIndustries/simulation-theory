"""Post-registration diagnostic only. Independent outgoing-shell quadrature."""

import argparse
import math
from pathlib import Path

import numpy as np

from simtheory import far_spectrum as sp


def shell(j, w, panels):
    """Infinite-radius powers. No Green function, field samples or fitted scale."""
    d = 4*math.sin(w/2)**2
    span = min(d, 2-d)
    lo, hi = 0., math.pi/4
    # On the lower half, 4|vx|^2=|vy|^2 separates the middle from
    # the corner on a horizontal side in reflected coordinates.
    for _ in range(60):
        t = (lo+hi)/2
        x = span*math.sin(t)**2
        y = span-x
        if 4*x*(1-x) < y*(1-y):
            lo = t
        else:
            hi = t
    split = [0, hi, math.pi/4, math.pi/2-hi, math.pi/2]
    nodes, weights = np.polynomial.legendre.leggauss(panels)
    grid = np.arange(len(j[0])) - len(j[0])//2
    out = np.zeros(9)
    for start, stop in zip(split[:-1], split[1:], strict=True):
        q = (start+stop)/2 + (stop-start)/2*nodes
        x = span*np.sin(q)**2
        y = span-x
        u, v = (x, y) if d < 1 else (1-x, 1-y)
        measure = math.sin(w)/(4*math.pi)*(stop-start)/2*weights/np.sqrt((1-x)*(1-y))
        for quadrant, (i, k) in enumerate(((1, 1), (-1, 1), (-1, -1), (1, -1))):
            a = 2*i*np.arcsin(np.sqrt(u))
            b = 2*k*np.arcsin(np.sqrt(v))
            ax = np.exp(-1j*np.outer(a, grid))
            ay = np.exp(-1j*np.outer(b, grid))
            jx, jy = ((ay @ plane*ax).sum(axis=1) for plane in j)
            amp = (1-np.exp(1j*b))*jx + (np.exp(1j*a)-1)*jy
            power = measure*abs(amp)**2/(4*d)
            vx, vy = abs(np.sin(a)), abs(np.sin(b))
            vertical = vx > vy
            corner = 2*np.minimum(vx, vy) >= np.maximum(vx, vy)
            out[0] += power.sum()
            out[1 if i > 0 else 3] += power[vertical].sum()
            out[2 if k > 0 else 4] += power[~vertical].sum()
            out[quadrant+5] += power[corner].sum()
    return out


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("source", type=Path)
    p.add_argument("prediction", type=Path)
    a = p.parse_args()
    sp.freeze()
    print("Descriptive shell only. Finite reference R=208. Angular errors in fractions of total.")
    print(*sp.LABELS)
    with np.load(a.prediction, allow_pickle=False) as data:
        for key in "PW":
            rows, d = sp.basis(key, a.source)
            current = np.array(rows, dtype=float)/float(d)
            del rows
            for m in sp.MODES:
                w = sp.omega(m)
                ph = np.exp(1j*w*np.arange(1, len(current)+1))
                j = np.einsum("t,tijk->ijk", ph, current)
                p1, p2 = (shell(j, w, n) for n in (96, 192))
                ref = sp.powers(data[f"{key}{m}_208"])
                print(key+str(m), sp.vec(p2), "convergence", max(abs(p1/p2-1)),
                      "total_rel", abs(p2[0]/ref[0]-1),
                      "max_angular", max(abs(p2[1:]/p2[0]-ref[1:]/ref[0])))


if __name__ == "__main__":
    main()
