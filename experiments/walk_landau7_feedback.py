"""XB-7B. A separate two-way quarter-flux experiment, no orbit inference."""

from dataclasses import dataclass
from hashlib import sha256
from pathlib import Path

from simtheory.contracts.lattice_em import EMState
from simtheory.contracts.rational_phase_walk import FEEDBACK_OFF, FULL, PHASE_OFF, Orbit, nearest_even, rotate
from simtheory.contracts.walk_light import dot
from simtheory.contracts.walk_waves import (
    D, Edges, Ints, Mesh, flux, integers, phase, require, transport,
)

RULE = 0x52500006
REG = Path(__file__).resolve().parents[1] / "runs/2026-12-26_walk_landau7_feedback_REGISTRATION.md"
SHA = "7719ff2ca7ed1ef95330d4270408c33806bba78cc23c9e7a8ab751ea0823a3f1"
M = Mesh(8, 8)
S, F = 4096, 2 * D**2
ZERO = ((0, 0),) * 64
MODES = FULL, FEEDBACK_OFF, PHASE_OFF
SITES = {0: 0, 1: 0, 54: 2, 53: 2}  # channel index for each unit launch


def freeze(path=REG):
    require(sha256(path.read_bytes()).hexdigest() == SHA, "feedback registration mismatch")


def frame(i, gauge):
    return -gauge * (i % 8) * (i // 8)


@dataclass(frozen=True, slots=True)
class Slice:
    t: int
    B: int
    psi: tuple[Orbit, ...]
    e: Edges
    b: Ints
    v: Edges
    work: int

    @property
    def rho(self):
        return tuple(sum(o.weights) for o in self.psi)


def launch(gauge):
    integers(gauge)
    require(gauge in (0, 1), "gauge")
    em = EMState.vacuum(8, 8)
    em.bz = [[1] * 8 for _ in range(8)]
    require(em.step().grids() == em.grids(), "moving bias")
    bias = tuple(z for row in em.bz for z in row)
    a = tuple((-z * (i // 8), 0) if gauge else (0, z * (i % 8)) for i, z in enumerate(bias))
    psi = []
    for i, z in enumerate(bias):
        require(M.curl(a, i) % 4 == z == 1, "bias flux")
        row = tuple(rotate((int(SITES.get(i) == d), 0), frame(i, gauge)) for d in range(4))
        psi.append(Orbit(row))
    return a, Slice(0, S, tuple(psi), ZERO, tuple(S * z for z in bias), ZERO, 0)


def advance(old, a, mode):
    integers(mode)
    require(mode in MODES and 0 <= old.t < 6, "mode or horizon")
    scale = F * old.B
    gain = 0 if mode == PHASE_OFF else 355
    v, links, b = [], [], []
    for i in range(64):
        h = tuple(old.v[i][k] - gain * old.e[i][k] for k in range(2))
        v.append((F * h[0], F * h[1]))
        links.append(tuple(rotate(phase(0, h[k], old.B)[0], a[i][k]) for k in range(2)))
        drop, rem = divmod(F * M.curl(old.e, i), 4)
        require(rem == 0, "Faraday division")
        b.append(F * old.b[i] - drop)
    hops, mag = tuple(links), tuple(b)
    psi = tuple(transport(old.psi, hops, adj, i) for i, adj in enumerate(M.near))
    j = flux(psi, M, 1)
    applied = ZERO if mode == FEEDBACK_OFF else j
    e = []
    for i, (x, y) in enumerate(old.e):
        cx, cy = M.dual(mag, i)
        e.append((F * x + cx - applied[i][0], F * y + cy - applied[i][1]))
    electric = tuple(e)
    work = F**2 * old.work + dot(electric, applied) + F * dot(old.e, applied)
    new = Slice(old.t + 1, scale, psi, electric, mag, tuple(v), work)
    audit(old, new, j, mode)
    return new


def audit(old, new, j, mode):
    rho0, rho = old.rho, new.rho
    B = new.B
    require(B == S * F**new.t and sum(rho) == 4 * (B // S), "norm")
    require(sum(new.b) == 64 * B, "bias conservation")
    energy = dot(new.e, new.e)
    for i, (_, _, left, down) in enumerate(M.near):
        require(rho[i] + M.div(j, i) == F * rho0[i], "continuity")
        net = 0 if mode == FEEDBACK_OFF else rho[i] - (B // S) * int(i in SITES)
        require(M.div(new.e, i) == net, "Gauss")
        z = new.b[i]
        require(4 * (z - F * old.b[i]) == -F * M.curl(old.e, i), "Faraday")
        require(M.curl(new.v, i) == (0 if mode == PHASE_OFF else 1420 * (z - B)), "residual flux")
        for k, diff in enumerate((z - new.b[down], new.b[left] - z)):
            current = 0 if mode == FEEDBACK_OFF else j[i][k]
            require(new.e[i][k] - F * old.e[i][k] + current == diff, "Ampere")
            h = 0 if mode == PHASE_OFF else old.v[i][k] - 355 * old.e[i][k]
            require(new.v[i][k] == F * h, "potential")
            phase(0, new.v[i][k], B)
        energy += z * (4 * z - M.curl(new.e, i))
    require(energy + new.work == 256 * B**2, "field work")
    for k in range(2):
        momentum = sum(o.weights[k] - o.weights[k + 2] for o in new.psi)
        require(sum(pair[k] for pair in j) == momentum, "streaming")


def history(mode):
    """Evolve both gauges independently and compare every slice."""
    a, x = launch(0)
    b, y = launch(1)
    rows = []
    for t in range(7):
        if t:
            x, y = advance(x, a, mode), advance(y, b, mode)
        require((x.e, x.b, x.v, x.work) == (y.e, y.b, y.v, y.work), "gauge fields")
        for i, (p, r) in enumerate(zip(x.psi, y.psi, strict=True)):
            require(tuple(rotate(z, frame(i, 1)) for z in p.psi) == r.psi, "gauge transport")
        require(x.rho == y.rho and flux(x.psi, M, 1) == flux(y.psi, M, 1), "gauge observables")
        rows.append(x)
    return rows


def score(full, static, blind):
    require(all([s.t for s in seq] == list(range(7)) for seq in (full, static, blind)), "missing slices")
    for x, y, z in zip(full, static, blind, strict=True):
        require(x.B == y.B == z.B and y.psi == z.psi, "disconnected paths")
        require(y.work == 0 and y.e == y.v == ZERO and y.b == (y.B,) * 64, "static control")
    for seq in (full, blind):
        m, n = seq[1:3]
        require(m.e[0] == (-(m.B // 8192),) * 2 and m.work < 0, "first current")
        require(32768 * (n.b[0] - n.B) == n.B, "first magnetic response")
    touched = [x.t for x, y in zip(full, static, strict=True) if x.rho != y.rho]
    returned = [x.t for x, z in zip(full, blind, strict=True) if x.e != z.e]
    require(touched and touched[0] == 3 and returned and returned[0] > 2, "feedback timing")
    x, y = full[3], static[3]
    site = M.index(2, 1)
    weight = 4 * (x.B // S)
    require(32 * y.rho[site] == 3 * weight, "control prediction")
    loss = y.rho[site] - x.rho[site]
    (_, sine), den = phase(0, 355, 8192)
    require(16 * den * loss == weight * sine and 2 * weight < 10**6 * loss < 4 * weight, "return prediction")
    return touched[0], returned[0], nearest_even(10**12 * loss, weight)


def run():
    freeze()
    print(f"XB-7B rule={RULE:#x} registration_sha256={SHA}")
    t, u, ppt = score(*(history(mode) for mode in MODES))
    print(f"XB-7B PASS flux=1/4 gauges=2 modes=3 ticks=36 first_density={t} first_E_split={u} loss_ppt={ppt}")


if __name__ == "__main__":
    run()
