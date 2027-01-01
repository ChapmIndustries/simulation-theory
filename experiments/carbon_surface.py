"""Static calibration and HOCO reaction paths. No trajectory input."""
from __future__ import annotations

import csv
import hashlib
import math
import sys
from pathlib import Path

import numpy as np
from scipy.integrate import solve_ivp
from scipy.optimize import least_squares, minimize, root

from simtheory import qct
from simtheory.contracts import reactive_bend as b
from simtheory.contracts.reactive_md import carbon as c
from simtheory.contracts.reactive_md import hoco_path as hp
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


# RM-27c: Nguyen et al. SI, doi:10.1021/jz300443a. Geometries are
# starts, never substituted for relaxed structures in the site table.
STARTS = {
    "trans": (1.17630, 1.33928, .96068, 127.094, 107.827, 180.),
    "torsion": (1.17501, 1.35964, .96340, 129.447, 108.845, 86.747),
    "cis": (1.18149, 1.32641, .97021, 130.285, 108.100, 0.),
}
M = np.sqrt(np.repeat([c.MASS[j]/1024 for j in SP], 3))
BOUNDS = ((.90, 1.50), (1., 2.6), (.75, 2.), (1.4, math.pi), (.9, math.pi), (0., math.pi))


def _start(label: str) -> np.ndarray:
    x = np.array(STARTS[label])
    x[3:] = np.radians(x[3:])
    return x


def _cart(p: np.ndarray, cls: type[c.Frame]) -> tuple[int, np.ndarray]:
    """Absolute integer ledger potential and Cartesian gradient in eV/Å."""
    pos = tuple((round(x*c.Q)+10*c.Q, round(y*c.Q)+10*c.Q, round(z*c.Q)+10*c.Q)
                for x, y, z in p.reshape(4, 3))
    f = cls(20*c.Q, SP, pos, (b.ZERO,)*4).forces()
    return f.potential, -np.array(f.kick).reshape(12)/2**28


def _internals(p: np.ndarray) -> np.ndarray:
    """Signed dihedral. A collapsed plane has no dihedral."""
    o, a, d, f = p.reshape(4, 3)
    r, s, h = [np.linalg.norm(v) for v in (a-o, d-o, f-d)]
    u, v, w = (a-o)/r, (d-o)/s, (f-d)/h
    x, z = u-(u@v)*v, w-(w@v)*v
    alpha = math.atan2(np.linalg.norm(x), u@v)
    beta = math.atan2(np.linalg.norm(z), -w@v)
    phi = math.atan2(v@np.cross(x, z), x@z) if np.linalg.norm(x)*np.linalg.norm(z) > 1e-6 else np.nan
    return np.array([r, s, h, alpha, beta, phi])


def _geometry(p: np.ndarray) -> list[object]:
    x = _internals(p)
    return [*x[:3], *np.degrees(x[3:5]), abs(math.degrees(x[5])) if math.isfinite(x[5]) else None]


def _modes(p: np.ndarray, cls: type[c.Frame], step: float) -> tuple[np.ndarray, np.ndarray]:
    """Eliminate rigid translations and rotations before diagonalizing."""
    rotations = np.cross(np.eye(3)[:, None, :], p.reshape(1, 4, 3)).reshape(3, -1)
    rigid = np.vstack((np.tile(np.eye(3), (1, 4)), rotations))*M
    _, sig, vh = np.linalg.svd(rigid)
    proj = vh[sum(sig > 1e-7):]
    h = np.array([(_cart(p+d, cls)[1]-_cart(p-d, cls)[1])/(2*step) for d in np.eye(12)*step])
    e, v = np.linalg.eigh(proj @ ((h+h.T)/2/np.outer(M, M)) @ proj.T)
    freq = np.sign(e)*np.sqrt(abs(e)/qct.AMU)/(math.tau*2.99792458e-5)
    return freq, v.T @ proj


def _assign(p: np.ndarray, modes: np.ndarray) -> list[object]:
    """For each angle, frequency index of maximal normal-coordinate response.

    At linear OCO, use the two independent components of the vector bend.
    The COH bend persists there but the torsion is undefined.
    """
    def bend(y: np.ndarray) -> np.ndarray:
        o, a, d, _ = y.reshape(4, 3)
        return (a-o)/np.linalg.norm(a-o)+(d-o)/np.linalg.norm(d-o)

    delta = modes/M*1.e-5
    diff = np.array([_internals(p+d)-_internals(p-d) for d in delta])[:, 3:]
    diff[:, 2] = (diff[:, 2]+math.pi) % math.tau-math.pi
    coh = 1+np.argmax(abs(diff[:, 1]))
    if not math.isfinite(_internals(p)[5]):
        idx = np.argsort([np.linalg.norm(bend(p+d)-bend(p-d)) for d in delta])[-2:]
        return [*sorted(idx+1), coh, None]
    return [1+np.argmax(abs(diff[:, 0])), None, coh, 1+np.argmax(abs(diff[:, 2]))]


def _relax(x: np.ndarray, cls: type[c.Frame], fixed: int = -1) -> tuple[np.ndarray, float]:
    """Box-limited internal relaxation with one optional fixed coordinate."""
    keep = np.arange(6) != fixed
    bounds = np.array(BOUNDS)[keep]

    def objective(y: np.ndarray) -> tuple[float, np.ndarray]:
        z = x.copy()
        z[keep] = y
        e, g = value(z, cls)
        return e, g[keep]

    z = x.copy()
    for tol in (2.e-6, 2.e-5):
        opt = minimize(objective, z[keep], jac=True, method="L-BFGS-B", bounds=bounds,
                       options={"gtol": tol, "ftol": 1.e-14, "maxls": 50})
        z[keep] = opt.x
        projected = max(abs(opt.x-np.clip(opt.x-opt.jac, *bounds.T)))
        if projected < 3.e-5:
            break
    if projected > 1.e-4:
        # On the quantized energy surface a line search can stall before
        # the kick residual is small. Polish the projected KKT equations
        # directly with a finite difference step above the rounding scale.
        def residual(y: np.ndarray) -> np.ndarray:
            return y-np.clip(y-objective(y)[1], *bounds.T)

        y = root(residual, z[keep], options={"eps": 1.e-10}).x
        y = np.clip(y, *bounds.T)
        projected = max(abs(residual(y)))
        if projected > 1.e-4 or objective(y)[0] > opt.fun+1.e-7:
            raise ArithmeticError(f"poor relaxation {z} {projected}")
        z[keep] = y
    return z, float(projected)


def _descent(p: np.ndarray, cls: type[c.Frame], step: np.ndarray) -> np.ndarray:
    """Unnormalized mass-weighted gradient flow. Integration time is fictitious."""
    def fun(t: float, y: np.ndarray) -> np.ndarray:
        return -_cart(y/M, cls)[1]/M

    def jac(t: float, y: np.ndarray) -> np.ndarray:
        return np.array([(fun(t, y+d)-fun(t, y-d))/2e-4 for d in np.eye(12)*1.e-4]).T

    def done(t: float, y: np.ndarray) -> float:
        return float(np.linalg.norm(fun(t, y))-2.e-5)

    setattr(done, "terminal", True)  # noqa: B010
    sol = solve_ivp(fun, (0., 3000.), p*M+step, method="BDF", jac=jac, events=done, rtol=5e-7, atol=1e-7)
    if sol.status != 1:
        raise ArithmeticError(f"unresolved gradient descent {sol.message}")
    return np.vstack((p, sol.y.T/M))


def reaction_path(prefix: Path, cls: type[c.Frame]) -> None:
    """Map saddle connections, minima and alternative constrained valleys."""
    sites: list[list[object]] = []
    paths: list[list[object]] = []
    scans: list[list[object]] = []
    sep, _ = _relax(np.array([1.128323, 2.60, .96966, *TS[0][3:]]), cls, 1)
    zero, _ = _cart(points(sep), cls)
    print("law", cls.identity[2], "separated potential in ledger units", zero, flush=True)

    def describe(p: np.ndarray) -> list[object]:
        energy, grad = _cart(p, cls)
        return [energy, (energy-zero)*KCAL/b.U, max(abs(grad)), *_geometry(p)]

    def site(name: str, p: np.ndarray, index: int) -> np.ndarray:
        row = describe(p)
        omega, modes = _modes(p, cls, 1.e-4)
        check, _ = _modes(p, cls, 2.e-4)
        if max(abs(_cart(p, cls)[1])) > 1.e-4 or sum(omega < -5) != index:
            raise ArithmeticError(f"{name} stationarity or index {row} {omega}")
        print(name, row, omega, flush=True)
        sites.append([name, *row, *omega, max(abs(check-omega)), *_assign(p, modes)])
        return modes[0]

    relaxed: dict[str, np.ndarray] = {}
    endpoints: dict[str, np.ndarray] = {}
    for label in ("trans", "cis", "torsion"):
        z, _ = _relax(_start(label), cls)
        relaxed[label] = z
        site("relax_"+label, points(z).ravel(), 0)

    def trace(label: str, z: np.ndarray, axis: int) -> None:
        p = points(z).ravel()
        vec = site(label, p, 1)
        if _internals(p+1.e-4*vec/M)[axis] < z[axis]:
            vec = -vec
        for direction in (-1, 1):
            name = label+("_minus" if direction < 0 else "_plus")
            chain = _descent(p, cls, direction*.005*vec)
            dist = np.r_[0., np.cumsum(np.linalg.norm(np.diff(chain, axis=0)*M, axis=1))]
            energies = np.array([_cart(y, cls)[0] for y in chain], dtype=object)
            rise = max(np.diff(energies))*KCAL/b.U
            if rise > 1.e-4:
                raise ArithmeticError(f"uphill step {name} {rise}")
            endpoints[name] = _internals(chain[-1])
            print(name, len(chain), "largest uphill step", rise, describe(chain[-1]), flush=True)
            for i, y in enumerate(chain):
                paths.append([name, i, dist[i], *describe(y)])

    trace("TS1", np.array(TS[0]), 1)
    trace("TS2", np.array(TS[1]), 2)
    if cls.identity[2] in (20, 26):
        tor = root(lambda z: value(z, cls)[1], _start("torsion"), options={"eps": 1.e-10})
        trace("torTS", tor.x, 5)

    # Each row is a constrained extremum, not a claimed stationary point.
    # Propagate two distinct starts per axis. The branches may exchange
    # planes, hit bounds or jump wells and cannot be spliced into an IRC.
    branches = [
        ("outer", np.array(TS[0]), 1, 2.60),
        ("approach", np.array(TS[0]), 1, 1.20),
        ("return", relaxed["trans"].copy(), 1, 2.60),
        ("exit", relaxed["cis"].copy(), 2, 2.),
        ("capture", np.array(TS[1]), 2, .90),
        ("rotate", _start("cis"), 5, math.pi),
        ("reverse", _start("trans"), 5, 0.),
    ]
    if cls.identity[2] == 19:
        # Rotation about the linear OCO axis changes no distances. Also
        # relax the COH bend between the two limiting IRC orientations.
        linear = relaxed["trans"].copy()
        linear[4] = endpoints["TS1_minus"][4]
        branches.append(("flat_bend", linear, 4, endpoints["TS2_minus"][4]))
    for label, start, axis, end in branches:
        for i, target in enumerate(np.linspace(start[axis], end, 37)):
            start[axis] = target
            start, pg = _relax(start, cls, axis)
            active = [str(j) for j, (a, d) in enumerate(BOUNDS)
                      if j != axis and min(abs(start[j]-a), abs(start[j]-d)) < 1.e-6]
            scans.append([label, i, axis, target, pg, ",".join(active), *describe(points(start).ravel())])

    coords = "U_integer kcal_mol max_abs_force_eV_A r_A s_A h_A OCO_deg COH_deg abs_phi_deg"
    for name, columns, data in (
        ("sites", f"label {coords} w1 w2 w3 w4 w5 w6 max_step_shift_cm-1 OCO1 OCO2 COH phi", sites),
        ("irc", f"branch i arc_A_sqrt_amu {coords}", paths),
        ("scans", f"scan i axis target_A_or_rad projected_grad active_bounds {coords}", scans),
    ):
        path = Path(f"{prefix}_{cls.identity[2]}_{name}.tsv")
        with path.open("w", newline="", encoding="ascii") as stream:
            w = csv.writer(stream, delimiter="\t", lineterminator="\n")
            w.writerow(columns.split())
            w.writerows(data)


def path_parameters() -> tuple[int, ...]:
    """Reconstruct RM-27c from geometry, frequency and energy inputs only.

    Q40 constants are pinned, so optimizer drift cannot change the contract.
    The labels for frequencies are not imposed on the in-plane eigenvectors.
    """
    geometries = (
        (1.17630346, 1.33927676, .96068227, 127.09441841, 107.82710893, 180.),
        (1.18149153, 1.32640570, .97020803, 130.28467334, 108.100365, 0.),
    )
    targets = ((534.88, 620.58, 1087.63, 1256.98, 1897.24, 3823.81),
               (575.80, 604.37, 1081.68, 1310.47, 1857.53, 3655.11))

    def coords(p: np.ndarray) -> np.ndarray:
        u, v, w = p[1]-p[0], p[2]-p[0], p[3]-p[2]
        r, s, h = map(np.linalg.norm, (u, v, w))
        u, v, w = u/r, v/s, w/h
        return np.array([r, s, h, u@v, v@w, np.arctan2(np.cross(v, u)@w, u@w-(u@v)*(v@w))])

    params: list[float] = []
    torsion: list[float] = []
    scale = qct.AMU*(math.tau*2.99792458e-5)**2
    for geom, nu in zip(geometries, targets, strict=True):
        p = points(np.array([*geom[:3], *np.deg2rad(geom[3:])]))
        jac = np.array([((coords(p+h)-coords(p-h)+np.pi) % (2*np.pi)-np.pi)/2.e-5
                        for h in np.eye(12).reshape(12, 4, 3)*1.e-5]).T
        metric = (jac/np.repeat([c.MASS[s]/1024 for s in SP], 3)) @ jac.T

        def residual(k: np.ndarray, g: np.ndarray = metric, ref: tuple[float, ...] = nu) -> np.ndarray:
            omega = np.sqrt(np.linalg.eigvalsh(np.sqrt(np.outer(k, k))*g[:5, :5]/scale))
            return np.log(omega/ref[1:])

        fit = least_squares(residual, [85, 35, 50, 6, 6], bounds=(.01, 200), gtol=1.e-14)
        if not fit.success:
            raise ArithmeticError("Wilson GF calibration")
        torsion.append(nu[0]**2*scale/metric[5, 5])
        params.extend([*coords(p)[:5], *fit.x])
    # z=cos(phi). d²E/dphi² is E'(-1) at trans and -E'(+1) at cis.
    design = np.array([[1, -1, 1, -1, 1], [1, 1, 1, 1, 1], [0, 1, -2, 3, -4],
                       [0, 1, 2, 3, 4], [1, 0, 0, 0, 0]])
    params.extend(np.linalg.solve(design, [-29.59/KCAL, -27.82/KCAL, torsion[0], -torsion[1], -20.29/KCAL]))
    for ts in TS:
        params.extend(coords(points(np.array(ts)))[:5])
    params.append(ASYM)
    return tuple(round(float(v)*1.e8) for v in params)


def _rovib(energy: float, modes: list[float], saddle: bool) -> float:
    """35 cm⁻¹ grain average. Quantum harmonic levels with a continuum nonlinear rotor."""
    size = math.ceil(energy + 17.5)
    if size <= 0:
        return 0.
    counts = [0] * size
    counts[0] = 1
    for mode in modes:
        step = round(mode)
        if step < 1:
            raise ValueError("nonpositive frequency bin")
        for i in range(step, size):
            counts[i] += counts[i-step]
    # A rotor contributes sqrt(x) to a well DOS, 2/3 x^(3/2)
    # to a saddle sum. Integrate both over the grain analytically.
    power = 2.5 if saddle else 1.5
    return math.fsum(n*((energy+17.5-i)**power-max(0., energy-17.5-i)**power)
                     for i, n in enumerate(counts) if n) / (35*power*(1.5 if saddle else 1.))


def _site_data(sites: Path) -> tuple[list[float], list[list[float]], list[float]]:
    labels = ("relax_trans", "relax_cis", "TS1", "TS2")
    with sites.open(encoding="ascii") as stream:
        data = {r["label"]: r for r in csv.DictReader(stream, delimiter="\t")}
    masses = np.array([c.MASS[s] for s in SP])/1024
    inertia: list[float] = []
    modes: list[list[float]] = []
    energies: list[float] = []
    for i, label in enumerate(labels):
        row = data[label]
        xyz = points(np.array([float(row[k]) for k in ("r_A", "s_A", "h_A")] +
                              [math.radians(float(row[k])) for k in ("OCO_deg", "COH_deg", "abs_phi_deg")]))
        xyz -= np.average(xyz, axis=0, weights=masses)
        cov = (xyz.T*masses) @ xyz
        inertia.append(math.sqrt(float(np.linalg.det(np.eye(3)*np.trace(cov)-cov))))
        energies.append(float(row["kcal_mol"])*4.184)
        nu = [float(row[f"w{j}"]) for j in range(1, 7)]
        modes.append([v for v in nu if v > 0])
        if len(modes[-1]) != (6 if i < 2 else 5) or not all(math.isfinite(v) for v in nu):
            raise ValueError("stationary spectrum")
    return inertia, modes, energies


def rrkm(sites: Path, output: Path) -> None:
    """JE. Two equilibrated harmonic wells, one saddle per channel, no tunnelling."""
    inertia, modes, energies = _site_data(sites)
    # The state count at a dividing surface and the well DOS have the
    # same exponent. Their common Gamma factor cancels in N/(h rho).
    reference = [-104.62, -104.62+8.690405, 107.10-104.62, 110.04-104.62]
    cases = {"electronic": energies, "depth_only": [v+reference[0]-energies[0] for v in energies[:2]]+energies[2:],
             "H_only": energies[:3]+reference[3:], "ME_heights": reference}
    cm = .00012398419843320026*96.48533212331002
    fragments = float(c.PARAM[c.CO][2])+float(c.PARAM[1][2])
    zpe = [v+.5*cm*(math.fsum(modes[j])-fragments) for j, v in enumerate(energies)]
    rows: list[tuple[object, ...]] = []
    for g in (315, 370, 425):
        e = (35*g+17.5)*.00012398419843320026*96.48533212331002-104.62
        for tag, levels in cases.items():
            for rotate in (False, True):
                weights = [(inertia[j] if rotate else 1.)*max(0., e-v)**(6.5 if rotate else 5.)/math.prod(modes[j])
                           for j, v in enumerate(levels)]
                back, forward = (0.0299792458*x/math.fsum(weights[:2]) for x in weights[2:])
                rows.append((g, tag, int(rotate), back, forward, back+forward, forward/(back+forward)))
        # Additional diagnostic only. No change to the original continuum
        # calculation or to any simulation, fitted heights or target rates.
        for tag, levels in (("quantized_ZPE", zpe), ("quantized_ME_heights", reference)):
            weights = [inertia[j]*_rovib((e-v)/cm, modes[j], j >= 2) for j, v in enumerate(levels)]
            back, forward = (0.0299792458*x/math.fsum(weights[:2]) for x in weights[2:])
            rows.append((g, tag, 1, back, forward, back+forward, forward/(back+forward)))
    with output.open("w", encoding="ascii", newline="") as stream:
        writer = csv.writer(stream, delimiter="\t", lineterminator="\n")
        writer.writerow("grain heights rotation k_OH_ps-1 k_H_ps-1 k_total_ps-1 B_H".split())
        writer.writerows(rows)


def rrkm26(prefix: Path) -> None:
    """KB. Distinguish a well DOS shift from changing the whole energy scale."""
    sites = Path("runs/2027-01-01_rm27g_26_sites.tsv")
    if hashlib.sha256(sites.read_bytes()).hexdigest() != "1f8931b490fbef3257fe3ca7b8fd6e3e65647e763aaaafa6c3ba89ef7df76092":
        raise ValueError("law 26 sites")
    inertia, modes, v = _site_data(sites)
    cm = .00012398419843320026 * 96.48533212331002
    fragment = .5 * (float(c.PARAM[c.CO][2])+float(c.PARAM[1][2])) * cm
    half = [.5 * math.fsum(nu) * cm for nu in modes]
    e0 = [x + h - fragment for x, h in zip(v, half, strict=True)]
    # Remove the empirical lift first if interpreting the original sites electronically.
    bare = [x - (.19883395 * 96.48533212331002 if j < 2 else 0.) for j, x in enumerate(v)]
    corrected = [x + h - fragment for x, h in zip(bare, half, strict=True)]
    cases = {
        "law26": v,
        "reserve_well": [v[i]+half[i] for i in range(2)]+v[2:],
        "release_well": [v[i]-half[i] for i in range(2)]+v[2:],
        "reserve_relative": e0[:2]+v[2:],
        "release_relative": [2*v[i]-e0[i] for i in range(2)]+v[2:],
        "shift_all_relative": e0,
        "remove_lift": bare,
        "replace_lift_ZPE": corrected,
    }
    for name, series in (("V", v), ("Z", half), ("Z_frag", [fragment]), ("ZPE_replacing_lift", corrected)):
        print(name, series)
    with Path(f"{prefix}_comparison.tsv").open() as stream:
        table = {int(r["grain"]): r for r in csv.DictReader(stream, delimiter="\t") if r["model"] == "off"}
    with Path(f"{prefix}_rrkm.tsv").open("w", encoding="ascii", newline="") as stream:
        writer = csv.writer(stream, delimiter="\t", lineterminator="\n")
        writer.writerow("grain origins states k5 k6 k H_frac k_over_classical26 k_over_ME k_over_off k26_over_k".split())
        for g in (315, 370, 425):
            e = (35*g+17.5)*cm-104.62
            data = table[g]
            baseline = 0.
            for label, levels in cases.items():
                for stats in ("Jsum", "J0", "discrete"):
                    weights: list[float] = []
                    for j, x in enumerate(levels):
                        available = (e-x)/cm
                        if stats == "discrete":
                            weight = _rovib(available, modes[j], j >= 2)
                        else:
                            weight = max(0., available)**(5. if stats == "J0" else 6.5)/math.prod(modes[j])
                        weights.append(weight if stats == "J0" else weight*inertia[j])
                    k5, k6 = (.0299792458*w/math.fsum(weights[:2]) for w in weights[2:])
                    k = k5+k6
                    if label == "law26" and stats == "Jsum":
                        baseline = k
                    writer.writerow((g, label, stats, k5, k6, k, k6/k, k/baseline,
                                     k/float(data["ME"]), k/float(data["total"]), float(data["k26"])/k))


if __name__ == "__main__":
    if len(sys.argv) == 2:
        audit(Path(sys.argv[1]))
    elif len(sys.argv) == 3 and sys.argv[2] == "rrkm26":
        rrkm26(Path(sys.argv[1]))
    elif len(sys.argv) == 3 and sys.argv[2] == "26":
        from simtheory.contracts.reactive_md.hoco_escape import EscapeFrame
        reaction_path(Path(sys.argv[1]), EscapeFrame)
    elif len(sys.argv) == 3 and sys.argv[2] == "rrkm":
        rrkm(Path("runs/2026-12-31_rm27c_20_sites.tsv"), Path(sys.argv[1]+"_rrkm.tsv"))
    elif len(sys.argv) == 3 and sys.argv[2] in ("19", "20"):
        if sys.argv[2] == "20":
            delta = max(abs(x-y) for x, y in zip(path_parameters(), hp.PATH_PARAMS, strict=True))
            print("maximum parameter difference from registration in native units", delta*1.e-8)
        reaction_path(Path(sys.argv[1]), hs.HocoFrame if sys.argv[2] == "19" else hp.PathFrame)
    else:
        raise SystemExit("usage: python -m experiments.carbon_surface PREFIX [19|20|26|rrkm|rrkm26]")
