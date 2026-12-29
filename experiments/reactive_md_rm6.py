"""RM-6. Measure the frozen integer water potential. NumPy is diagnostic only."""
from __future__ import annotations

import hashlib
import json
from dataclasses import replace
from fractions import Fraction
from itertools import product
from math import acos, degrees, pi, sqrt
from pathlib import Path
from random import Random

import numpy as np

from simtheory.contracts import reactive_bend as b
from simtheory.contracts import reactive_water5 as w
from simtheory.contracts.reactive_bend import H, O, Q, U, ZERO, Vector, nearest

REG = "9fb243e5c72b02e59c7f050a920ee548453d498d45151d4000ef22e68a6ce1cc"
LAW = "29c264f87fe60fd0d162a91c9fa879d8497f5953d61c9028f12b2fcf2ec960d9"
BASE = "b23040a9bcf770aa3cb5615c8a4e44bcded6469e858c1db6f375bbfc15544976"
ROOT = Path(__file__).resolve().parents[1]
SCALE = 1 / (2*pi*2.99792458e-5*sqrt(1.66053906660e-17/1.602176634e-19))
TARGET = np.array([1649., 3832., 3943.])
ORIGIN = (8*Q, 8*Q, 8*Q)
MASSES = np.repeat(np.array([b.MASS[i] / 1024 for i in (O, H, H)]), 3)


def verify() -> None:
    for path, expected in (
        (ROOT / "runs/2026-12-29_reactive_md_rm6_REGISTRATION.md", REG),
        (Path(w.__file__), LAW),
        (Path(b.__file__), BASE),
    ):
        digest = hashlib.sha256(path.read_bytes()).hexdigest()
        if digest != expected:
            raise RuntimeError(f"pin mismatch {path.name} {digest}")
        print(path.name, digest)


def water(x: int, y: int) -> w.State:
    h = 8 * Q
    return w.State(2*h, (O, H, H), (ORIGIN, (h+x, h+y, h), (h+x, h-y, h)), (ZERO,)*3)


def pe(s: w.State, old: bool = False) -> int:
    edges = b.neighbours(s.box, s.x)
    return int((b if old else w).potential(s.species, edges))


def shifted(s: w.State, *moves: tuple[int, int]) -> w.State:
    rows = [list(v) for v in s.x]
    for i, d in moves:
        rows[i//3][i % 3] += d
    return replace(s, x=tuple((a, c, e) for a, c, e in rows))


def minimum(ax: int, ay: int, old: bool = False) -> w.State:
    x, y = nearest(ax*Q, 100), nearest(ay*Q, 100)
    stride = Q // 16
    u = pe(water(x, y), old)
    for _ in range(4096):
        best, a, c = min(
            (pe(water(x+i, y+j), old), x+i, y+j)
            for i, j in product((-stride, 0, stride), repeat=2) if i or j
        )
        if best < u:
            u, x, y = best, a, c
        else:
            stride //= 2
            if not stride:
                break
    else:
        raise RuntimeError("symmetric search exhausted")
    s = water(x, y)
    for _ in range(4096):
        candidates = (shifted(s, (i, d)) for i, d in product(range(9), (-1, 1)))
        best, positions = min((pe(t, old), t.x) for t in candidates)
        if best >= u:
            return s
        u, s = best, replace(s, x=positions)
    raise RuntimeError("Cartesian search exhausted")


def internals(s: w.State) -> tuple[float, float, float, np.ndarray]:
    """Return the geometry and the Wilson B matrix, rows r1, r2, theta."""
    q = np.asarray(s.x, dtype=float) / Q
    a, c = q[1] - q[0], q[2] - q[0]
    r, t = float(np.linalg.norm(a)), float(np.linalg.norm(c))
    p, v = a/r, c/t
    cosine = float(p @ v)
    sine = sqrt(1 - cosine**2)
    mat = np.zeros((3, 9))
    mat[0, 3:6], mat[1, 6:9] = p, v
    mat[2, 3:6] = (cosine*p - v) / (r*sine)
    mat[2, 6:9] = (cosine*v - p) / (t*sine)
    mat[:, :3] = -mat[:, 3:6] - mat[:, 6:9]
    return r, t, degrees(acos(cosine)), mat


def geometry(s: w.State) -> dict:
    r, t, angle, _ = internals(s)
    f = s.forces()
    linear = pe(water(0, nearest(95785*Q, 100000)))
    peak = max(abs(i) for v in f.kick for i in v)
    ok = (max(abs(r-.9578), abs(t-.9578)) <= .002 and abs(angle-104.4776) <= .2
          and f.bonds == ((0, 1), (0, 2)) and peak <= 100 and f.potential == pe(s) < linear)
    return dict(x=s.x, r=[r, t], deg=angle, F=f.potential, kick=f.kick, bonds=f.bonds,
                root=s.root().hex(), linear_eV=linear/U, gap_eV=(linear-f.potential)/U, G1=ok)


def modes(s: w.State, grid: int, old: bool = False) -> dict:
    h = Q // grid
    center = pe(s, old)
    hess = np.empty((9, 9))
    for i in range(9):
        diag = sum(pe(shifted(s, (i, d)), old) for d in (-h, h)) - 2*center
        hess[i, i] = diag * grid**2 / U
        for j in range(i):
            mix = sum(a*c*pe(shifted(s, (i, a*h), (j, c*h)), old)
                      for a, c in product((-1, 1), repeat=2))
            hess[i, j] = hess[j, i] = mix * grid**2 / (4*U)
    eig, vec = np.linalg.eigh(hess / np.sqrt(np.outer(MASSES, MASSES)))
    freq = np.sign(eig) * np.sqrt(abs(eig)) * SCALE
    _, _, _, mat = internals(s)
    dr, dt, da = mat @ (vec[:, -3:] / np.sqrt(MASSES[:, None]))
    proj = abs(np.column_stack((.95785*da, (dr+dt)/sqrt(2), (dr-dt)/sqrt(2))))
    rel = freq[-3:] / TARGET - 1
    split = float(freq[-1] - freq[-2])
    ok = (np.max(abs(freq[:6])) < 20 and np.min(freq[-3:]) > 0
          and np.argmax(proj, axis=1).tolist() == [0, 1, 2]
          and np.max(abs(rel)) <= .01 and abs(split-111) <= 10)
    return dict(grid=grid, cm=freq.tolist(), projections=proj.tolist(),
                percent=(100*rel).tolist(), split=split, meets_G2=bool(ok))


def wilson(s: w.State, cross: bool) -> list[float]:
    # Independent of the Hermite jet, scalar potential and finite differences.
    _, _, _, mat = internals(s)
    g = (mat / MASSES) @ mat.T
    k = -.103 if cross else 0.
    f = np.array([[8.460, k, .258], [k, 8.460, .258], [.258, .258, .703]]) / .1602176634
    l = np.linalg.cholesky(g)
    return (np.sqrt(np.linalg.eigvalsh(l.T @ f @ l)) * SCALE).tolist()


def atomization(s: w.State) -> dict:
    atoms = water(0, 4*Q).forces()
    de = Fraction(atoms.potential - pe(s), U)
    diff = de - Fraction(100872, 10000)
    return dict(F_atoms=atoms.potential, J_atoms=atoms.kick, de_eV=float(de), error_eV=float(diff),
                G3=atoms.potential == 0 and atoms.kick == (ZERO,)*3 and abs(diff) <= Fraction(1, 20))


def diatomics() -> dict:
    rng = Random(6629)
    counts: list[int] = []
    bad = 0
    example = None
    box = 16*Q
    digest = hashlib.sha256()
    for pair in ((H, H), (H, O), (O, H), (O, O)):
        offsets: list[Vector] = [(nearest(k*Q, 200)+j, 0, 0)
                                 for k in range(421) for j in (-1, 0, 1)]
        offsets.extend((rng.randint(-2*Q, 2*Q), rng.randint(-2*Q, 2*Q), rng.randint(-2*Q, 2*Q))
                       for _ in range(256))
        counts.append(len(offsets))
        for a, c, e in offsets:
            pos = (ZERO, ((-a) % box, (-c) % box, (-e) % box))
            ref = b.State(box, pair, pos, (ZERO, ZERO)).forces()
            trial = w.State(box, pair, pos, (ZERO, ZERO)).forces()
            digest.update(f"{pair} {pos} {trial}\n".encode())
            if ref != trial:
                bad += 1
                if example is None:
                    example = repr((pair, pos, ref, trial))
    return dict(counts=counts, mismatches=bad, first=example, sha256=digest.hexdigest(), G4=bad == 0)


def trajectory(s: w.State) -> dict:
    init = shifted(s, (3, nearest(4*Q, 1000)), (4, nearest(2*Q, 1000)))
    t, f = init, init.forces()
    first = last = init.energy(f)
    errors = 0
    peak = bound_peak = Fraction(0)
    band = Fraction(1, 100000)
    for _ in range(512):
        t = t._advance(f)
        after = t.forces()
        e = t.energy(after)
        bound = b.error_bound(t.species, t.p, f, after)
        peak = max(peak, abs(e-first))
        bound_peak = max(bound_peak, bound)
        if t.species != init.species or t.momentum() != init.momentum() or abs(e-last) > bound:
            errors += 1
        last, f = e, after
    try:
        accepted = w.apply_block(init, 512, first, band) == t
    except ValueError:
        accepted = False
    back = t
    for _ in range(512):
        back = back.unstep()
    inverse = back == init and back.root() == init.root()
    return dict(E0=float(first), max_departure_eV=float(peak), final_change_eV=float(last-first),
                max_bound_eV=float(bound_peak), violations=errors, root0=init.root().hex(),
                root512=t.root().hex(), inverse=inverse, accepted=accepted,
                G5=bool(peak <= band and errors == 0 and accepted and inverse))


def scan(s: w.State, both: bool) -> dict:
    # Retain the directions at the first minimum. Only input generation uses floats.
    q = np.asarray(s.x, dtype=float)
    dirs = q[1:] - q[0]
    dirs /= np.linalg.norm(dirs, axis=1)[:, None]
    energies: list[int] = []
    radii = [*range(95785, 200000, 100), 200000]
    for r in radii:
        lengths = np.array([r, r if both else 95785]) / 100000
        rows = np.rint(q[0] + dirs * (Q*lengths[:, None]))
        pos = (s.x[0], *((int(x), int(y), int(z)) for x, y, z in rows))
        energies.append(pe(replace(s, x=pos)))
    down = [(radii[i]/100000, radii[i+1]/100000, (a-c)/U)
            for i, (a, c) in enumerate(zip(energies, energies[1:])) if (a-c)*10**9 > U]
    return dict(both=both, n=len(radii), initial=energies[0]/U, final=energies[-1]/U,
                downward=down, max_eV=max(energies)/U)


def main() -> bool:
    verify()
    print("OH jet in S units", w.reference_jet())
    states = [minimum(70, 70), minimum(45, 90)]
    decisions = []
    for i, s in enumerate(states):
        g = geometry(s)
        m = [modes(s, k) for k in (2048, 4096, 8192)]
        a = atomization(s)
        gates = dict(G1=g["G1"], G2=all(row["meets_G2"] for row in m), G3=a["G3"])
        decisions.append(gates)
        print(json.dumps(dict(start=i+1, geometry=g, modes=m, atomization=a, decisions=gates)))
    d, t = diatomics(), trajectory(states[0])
    print(json.dumps(dict(diatomics=d, trajectory=t)))
    old = minimum(70, 70, True)
    print(json.dumps(dict(report_only=True, old_r_and_angle=internals(old)[:3],
                          old_de=-pe(old, True)/U, old_modes=modes(old, 4096, True),
                          wilson=wilson(states[0], True), no_cross=wilson(states[0], False),
                          scans=[scan(states[0], flag) for flag in (False, True)])))
    ok = all(all(row.values()) for row in decisions) and d["G4"] and t["G5"]
    print("RM-6", "PASS" if ok else "FAIL")
    return bool(ok)


if __name__ == "__main__":
    raise SystemExit(0 if main() else 1)
