"""Differential test via plaquette boundaries and a sorted transfer queue."""

from fractions import Fraction
from random import Random

import pytest

from simtheory.contracts.lattice_em_two_species import TwoSpeciesState

M = 1 << 32
PLANES = "equilibrium pos neg ex ey bz px py ix iy".split()


def _advance(a, w, h, ion_mass, pressure):
    """Flat planes. Scatter each plaquette's contribution around its boundary."""
    b = {name: values[:] for name, values in a.items()}
    requests = []
    d = [x - y for x, y in zip(a["neg"], a["equilibrium"])]
    for k in range(w * h):
        right = k + 1 if (k + 1) % w else k + 1 - w
        up = (k + w) % (w * h)
        loop = (("ex", k, 1), ("ey", right, 1), ("ex", up, -1), ("ey", k, -1))
        b["bz"][k] -= round(Fraction(sum(a[e][p] * t for e, p, t in loop), 4))
        for e, p, t in loop:
            b[e][p] += t * b["bz"][k]

        for axis, head in enumerate((right, up)):
            n = min(a["equilibrium"][k], a["equilibrium"][head])
            if not n:
                continue
            e = ("ex", "ey")[axis]
            for charge, species, mass, prefix in ((-1, "neg", M, "p"), (1, "pos", ion_mass, "i")):
                if not mass:
                    continue
                mom = prefix + e[1]
                b[mom][k] += charge * a[e][k]
                if charge < 0:
                    b[mom][k] -= pressure * (d[head] - d[k])
                r = round(Fraction(n * b[mom][k], mass))
                if r:
                    src, dst, sign = (k, head, 1) if r > 0 else (head, k, -1)
                    rank = axis if sign > 0 else axis + 2
                    requests.append((rank, species, src, dst, abs(r), e, k, sign * charge))

    budget = {s: a[s][:] for s in ("pos", "neg")}
    clipped = set()
    for _, species, src, dst, amount, e, k, current in sorted(requests):
        sent = min(amount, budget[species][src])
        if sent < amount:
            clipped.add(species)
        budget[species][src] -= sent
        b[species][src] -= sent
        b[species][dst] += sent
        b[e][k] -= sent * current
    return b, clipped


@pytest.mark.parametrize("mass,pressure", [(0, 0), (16 * M, 0), (16 * M, 1), (3 * M + 17, 1)])
def test_two_species_boundary_oracle(mass, pressure):
    caps = set()
    for seed, (w, h) in enumerate(((3, 7), (6, 4), (5, 5)), 20261225):
        rng = Random(seed)
        s = TwoSpeciesState.vacuum(w, h, ion_mass=mass, pressure=pressure)
        for k in range(w * h):
            j, i = divmod(k, w)
            n = 0 if k == 1 else rng.randint(M // 32, M // 8)
            s.equilibrium[j][i] = n
            s.pos[j][i] = rng.randrange(9) if mass and k % 3 == 0 else n
            s.neg[j][i] = rng.randrange(9) if k % 4 == 0 else n + rng.randrange(32)
            for plane in (s.ex, s.ey, s.bz):
                plane[j][i] = rng.randint(-400, 400)
        for j, row in enumerate(s.equilibrium):
            for i, n in enumerate(row):
                for di, dj, pe, pi in ((1, 0, s.px, s.ix), (0, 1, s.py, s.iy)):
                    if n and s.equilibrium[(j + dj) % h][(i + di) % w]:
                        pe[j][i] = rng.randint(-10000, 10000)
                        if mass:
                            pi[j][i] = rng.randint(-10000, 10000)
        a = {p: [x for row in getattr(s, p) for x in row] for p in PLANES}
        for tick in range(1, 13):
            a, clipped = _advance(a, w, h, mass, pressure)
            caps.update(clipped)
            s = s.step()
            assert (s.tick, s.ion_mass, s.pressure) == (tick, mass, pressure)
            for p in PLANES:
                assert [x for row in getattr(s, p) for x in row] == a[p], (seed, tick, p)
    assert caps == ({"pos", "neg"} if mass else {"neg"})


if __name__ == "__main__":
    # PYTHONPATH=src:. python tests/test_two_species_oracle.py
    # Share genesis only. Rebuild the trajectory and root bytes here.
    import hashlib
    import struct
    from pathlib import Path

    from experiments.lattice_em_two_species import launch

    plan = Path(__file__).resolve().parents[1] / "runs/2026-12-25_two_species_REGISTRATION.md"
    if (
        hashlib.sha256(plan.read_bytes()).hexdigest()
        != "db27e3e80229b78e8c5a1307042aec1121c412af1597bce07b5f677de9ee1ec5"
    ):
        raise RuntimeError("registration changed")
    trace = hashlib.sha256()
    for name in "C0 C16 C64 A1 A2 A3 A4 Z D L".split():
        start = launch(name)
        width, height, mass, pressure = start.width, start.height, start.ion_mass, start.pressure
        flat = {p: [x for row in getattr(start, p) for x in row] for p in PLANES}
        steps = {"Z": 64, "D": 24, "L": 1}.get(name, 1024)
        for tick in range(steps + 1):
            if tick:
                flat, _ = _advance(flat, width, height, mass, pressure)
            root = hashlib.blake2b(digest_size=32, person=b"st-em-root")
            root.update(struct.pack("<6Q", 0x454D0005, width, height, tick, mass, pressure))
            for plane in "ex ey bz pos neg px py ix iy equilibrium".split():
                root.update(struct.pack(f"<{width * height}q", *flat[plane]))
            trace.update(root.digest())
    print(trace.hexdigest())
