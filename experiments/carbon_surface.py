"""Static calibration on CARBON, then audit HOCO_SADDLE. No trajectory input."""
from __future__ import annotations

import csv
import math
import sys
from pathlib import Path

import numpy as np
from scipy.optimize import minimize, root

from simtheory import qct
from simtheory.contracts import reactive_bend as b
from simtheory.contracts.reactive_md import carbon as c
from simtheory.contracts.reactive_md import hoco_saddle as hs

SP = (3, 1, 1, 0)
KCAL = 96.48533212331 / 4.184
ASYM = -11.24502142 - 4.621
# r, s, h, OCO and COH angles (radians), dihedral
TS = ((1.12942951, 2.12971580, 0.96742378, math.radians(123.378632), math.radians(92.963726), math.pi),
      (1.16518619, 1.20788115, 1.33120463, math.radians(156.956951), math.radians(115.078945), 0.))
TARGET = (-0.58, 2.41)
IMAG = (221.3407, 2067.7178)
WIDTH = (3 * (TS[0][1] - 2), TS[1][2] - TS[0][2])


def points(x: np.ndarray) -> np.ndarray:
    r, s, h, a, d, phi = x
    return np.array([[0., 0., 0.], [r*math.cos(a), r*math.sin(a), 0.], [s, 0., 0.],
                     [s-h*math.cos(d), h*math.sin(d)*math.cos(phi), h*math.sin(d)*math.sin(phi)]])


def frame(x: np.ndarray, cls: type[c.Frame] = c.Frame) -> c.Frame:
    pos = tuple((round(a*c.Q)+10*c.Q, round(d*c.Q)+10*c.Q, round(z*c.Q)+10*c.Q) for a, d, z in points(x))
    return cls(20*c.Q, SP, pos, (b.ZERO,)*4)


def value(x: np.ndarray, cls: type[c.Frame] = c.Frame) -> tuple[float, np.ndarray]:
    f = frame(x, cls).forces()
    jac = np.array([(points(x+t)-points(x-t))/(2e-5) for t in np.eye(6)*1e-5])
    grad = np.einsum('ijk,jk->i', jac, np.array(f.kick)/2**28)
    return f.potential/b.U - ASYM, -grad


def hessian(x: np.ndarray, cls: type[c.Frame] = c.Frame) -> np.ndarray:
    cols = np.array([(value(x+t, cls)[1]-value(x-t, cls)[1])/2e-4 for t in np.eye(6)*1e-4])
    return (cols + cols.T)/2


def calibrate(i: int) -> tuple[int, ...]:
    """Taylor data at the two literature saddles. Only law 18 evaluated here."""
    x = np.array(TS[i])
    r, s, h, a, d, phi = x
    # u,v,w point from C to O, C to O(H), and O(H) to H.
    # c0 = u.v, d0 = v.w, g0 = u.w (unit vectors).
    c0, d0 = math.cos(a), -math.cos(d)
    cp = math.cos(phi)
    g0 = c0*d0 + math.sin(a)*math.sin(d)*cp
    e, grad = value(x)
    offset = TARGET[i]/KCAL - e
    # The planes have opposite preferred orientations. Take the ab initio
    # opposite-minus-preferred splitting as a torsional energy scale.
    tilt = -cp * (3.70, 6.37)[i]/(2*KCAL*math.sin(a)*math.sin(d))
    dc = d0 - cp * math.cos(a)*math.sin(d)/math.sin(a)
    dd = c0 + cp * math.cos(d)*math.sin(a)/math.sin(d)
    bc = grad[3]/math.sin(a) - tilt*dc
    bd = -grad[4]/math.sin(d) - tilt*dd
    # Stable bend stiffness scales inherited from the law-18 linear bend.
    # TS1 has no bend force beyond cutoff. Use the saddle splitting scale.
    angular = (3.70/KCAL, grad[3]/-math.sin(a))[i]
    kc = angular / math.sin(a)**2
    kd = (3.70, 6.37)[i]/KCAL / math.sin(d)**2
    # Project the imaginary frequency onto one radial coordinate.
    m = [c.MASS[j]/1024 for j in SP]
    partner = m[3] if i else m[0]
    mu = partner*m[2]/(partner+m[2])
    curv = -mu*qct.AMU*(math.tau*2.99792458e-5*IMAG[i])**2
    kq = curv - hessian(x)[1+i, 1+i] + 6*offset/WIDTH[i]**2
    vals = (r,s,h,c0,d0,g0,offset,*(-grad[:3]),bc,bd,tilt,kc,kd,kq,WIDTH[i])
    return tuple(round(float(z)*10**8) for z in vals)


def audit(prefix: Path) -> None:
    stat: list[tuple[object, ...]] = []
    profile: list[tuple[object, ...]] = []

    def record(x: np.ndarray, label: str, cls: type[c.Frame], radial: bool = False) -> None:
        energy, grad = value(x, cls)
        n = 3 if radial else 6
        modes = np.linalg.eigvalsh(hessian(x, cls)[:n, :n])
        stat.append((cls.identity[2], label, *x, energy*KCAL, max(abs(grad)), n, *modes, *([None]*(6-n))))

    for i, ts in enumerate(TS):
        if calibrate(i) != hs.SADDLES[i]:
            raise ArithmeticError("calibration mismatch")
        x = np.array(ts)
        for cls in (c.Frame, hs.HocoFrame):
            record(x, f"TS{i+1}", cls)
            # Local constrained relaxation from the literature geometry.
            # Independent starts at each offset. No claim of a global MEP.
            for shift in (-.15, -.10, -.05, -.02, 0., .02, .05, .10, .15):
                coords = x.copy()
                coords[i+1] += shift
                keep = np.arange(6) != i+1

                def objective(y: np.ndarray, base: np.ndarray = coords, mask: np.ndarray = keep,
                              model: type[c.Frame] = cls) -> tuple[float, np.ndarray]:
                    z = base.copy()
                    z[mask] = y
                    e, g = value(z, model)
                    return e, g[mask]

                bounds = [(.9, 1.6), (.95, 2.55), (.8, 1.9), (1.4, math.pi), (.9, math.pi), (0., math.pi)]
                fit = minimize(objective, coords[keep], jac=True, method="L-BFGS-B",
                               bounds=[p for k, p in enumerate(bounds) if keep[k]],
                               options={"ftol": 1e-12, "gtol": 5e-5})
                if not fit.success or max(abs(fit.jac)) > 1e-4:
                    raise ArithmeticError("constrained point did not relax")
                fixed = value(coords, cls)[0]
                coords[keep] = fit.x
                profile.append((cls.identity[2], i+1, shift, fixed*KCAL, fit.fun*KCAL,
                                int(fit.success), max(abs(fit.jac)), *coords))

    def line(y: np.ndarray) -> np.ndarray:
        return np.array([*y, math.pi, math.pi, 0.])

    for label, point in (("linear_min", (1.11, 1.63, .94)), ("linear_pass", (1.116, 1.35, 1.08))):
        sol = root(lambda y: value(line(y))[1][:3], point, options={"eps": 1.e-10})
        if not sol.success:
            raise ArithmeticError("radial root")
        record(line(sol.x), label, c.Frame, True)

    # Exhibit a low path, regardless of whether the radial stationary points
    # are saddles of the full surface. All three lengths change continuously.
    knots = [(1.128323, 2.60, .96966), (1.128323, 2., .96966),
             (1.10650205, 1.62817646, .94196726), (1.11519664, 1.35389778, 1.07696557),
             (1.14, 1.21, 1.24), (1.16, 1.16, 1.8), (1.16, 1.16, 2.6)]
    path: list[tuple[object, ...]] = []
    for j, (a, d) in enumerate(zip(knots, knots[1:])):
        for k in range(101 if j == len(knots)-2 else 100):
            y = np.array(a) + k/100*(np.array(d)-np.array(a))
            path.append((100*j+k, *y, *(value(line(y), cls)[0]*KCAL for cls in (c.Frame, hs.HocoFrame))))
    for name, header, rows in (
        ("stationary", "law label r s h OCO_rad COH_rad torsion_rad kcal_mol max_abs_grad n eig1 eig2 eig3 eig4 eig5 eig6", stat),
        ("profiles", "law TS offset_A fixed_kcal_mol relaxed_kcal_mol solver_ok max_abs_grad r s h OCO_rad COH_rad torsion_rad", profile),
        ("linear", "point r s h law18_kcal_mol law19_kcal_mol", path),
    ):
        with Path(f"{prefix}_{name}.tsv").open("w", newline="", encoding="ascii") as stream:
            writer = csv.writer(stream, delimiter="\t", lineterminator="\n")
            writer.writerow(header.split())
            writer.writerows(rows)


if __name__ == "__main__":
    audit(Path(sys.argv[1]))
