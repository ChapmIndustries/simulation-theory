"""Frozen XB-9f walker, precise rational readout and portable source checkpoint."""

from __future__ import annotations

import argparse
from hashlib import sha256
from pathlib import Path

import numpy as np

from simtheory.contracts import walk_radiate as law
from simtheory.local_radiation import core, require
from simtheory.walk_landau7 import angles, packet

ROOT = Path(__file__).resolve().parents[2]
PLAN = ROOT / "runs/2026-12-28_walk_radiate9f_REGISTRATION.md"
PIN = "6ef4febfe9856c41f9b86eef15f6e3702e697ae9d223edb7be2e4c8e4686b0fc"
PREFIX = "92626572702825e558f9971a028339fc55b9a7045491e8d3a43d595d248feff6"
DEPS = {
    "contracts/walk_radiate": "32b9c7c2db69114eabc5b305f7307f8d954127cb435875df908c4ab9155ce6e9",
    "walk_landau7": "82ff13488482c977348ce064582cf82f21f813cc5bec0f1980656d8d9ba3fff2",
    "local_radiation": "eba74e73727e9b0a0a4794d0d35158e6160ff16e7d03f41364ad76e25c19d671",
    "contracts/walk_magnetic": "71c1e6bbc5c1d83861f02b62994ff5efe7390f7350c73f1c895ba835d63f7dd5",
    "contracts/lattice_em": "84973ba0e2a19199d92a32298be51e80d733c3f477e6c70c51930be283ccb047",
    "contracts/walk_waves": "fbd2dcc403f0439632b7a2d155826f0445d0e1ac36bc85461b52d3bad133bf03",
}
N, BOX, RADIUS, WIDTH, BITS = 79, 192, 90, 40, 112
D0 = 1099510193681
UNIT = 4 * D0 * 4**N * 2**BITS
SHAPE = (2, 2 * RADIUS, 2 * RADIUS)
P = tuple((t * (80 - t)) ** 2 for t in range(1, N + 1))
PEAK = 1600**2


def freeze(plan=PLAN):
    require(sha256(plan.read_bytes()).hexdigest() == PIN, "registration drift")
    for name, pin in DEPS.items():
        path = ROOT / f"src/simtheory/{name}.py"
        require(sha256(path.read_bytes()).hexdigest() == pin, f"drift {name}")
    require(law.RULE == 0x52500008 and 8 + N + 2 < BOX // 2, "native domain")


def inside(a, limit):
    """Centred by lower-left index, including both signs of the limit."""
    n = a.shape[-1] // 2
    k = n - limit
    return k >= 1 and not any(
        part.any() for part in (a[..., :k, :], a[..., 2*n-k+1:, :], a[..., :, :k], a[..., :, 2*n-k+1:])
    )


def encode(row):
    return b"".join(v.to_bytes(WIDTH, "little", signed=True) for v in row.flat)


def decode(block):
    view = memoryview(block)
    return np.fromiter(
        (int.from_bytes(view[i:i+WIDTH], "little", signed=True) for i in range(0, len(view), WIDTH)),
        dtype=object,
    ).reshape(SHAPE)


def load(path, digest):
    freeze()
    size = WIDTH * 2 * (2 * RADIUS) ** 2
    require(path.stat().st_size == N * size, "checkpoint size")
    result, check = [], sha256()
    with path.open("rb") as f:
        for _ in range(N):
            data = f.read(size)
            check.update(data)
            row = decode(data)
            require(inside(row, 87), "readout support")
            row.flags.writeable = False
            result.append(row)
    require(check.hexdigest() == digest, "source digest")
    return result


def source(path):
    freeze()
    print(f"XB-9f plan={PIN} native box={BOX} taps={N}", flush=True)
    model = law.Radiator(16, BOX, 0, False)
    psi = np.zeros((4, BOX, BOX, 8), dtype=object)
    lo = BOX // 2 - 8
    psi[:, lo:lo+16, lo:lo+16] = packet(16, angles(1, 16))
    s = model.start(psi)
    require(s.d == D0 and np.array_equal(s.beta, -s.rho), "launch")
    initial = s.k
    mid, err = law.embedding(16, BITS)
    ledger, stream = sha256(), sha256()
    with path.open("xb") as f:
        for t in range(N + 1):
            if t:
                old = s
                s = model.step(old)
                require(np.array_equal(s.links, old.links), "one-way links")
                require(np.array_equal(s.beta, 4 * old.beta), "background")
                require(np.array_equal(s.total, 16 * old.total), "joint account")
                j = np.moveaxis(core(np.moveaxis(s.j, -1, 0), RADIUS), 0, -1)
                require((abs(j) @ err).max() * 2**96 <= 4 * s.d * 2**BITS, "embedding")
                data = encode((j @ mid) * 4**(N - t))
                f.write(data)
                stream.update(data)
            for v in (s.psi, s.j, s.rho, s.beta, s.a, s.e, s.b):
                require(inside(np.moveaxis(v, -1, 0), 8 + t), "native guard")
            require(t == s.t and s.d == D0 * 4**t and np.array_equal(s.k, initial * 4**t), "clock/K")
            for v in (s.k, s.re, s.field, s.support, s.total):
                ledger.update((" ".join(map(str, v)) + "\n").encode("ascii"))
            if t == 39:
                require(ledger.hexdigest() == PREFIX, "XB-9d prefix")
            if t in (0, 20, 39, 60, N):
                print(f"t={t} native audits OK ledger_sha256={ledger.hexdigest()}", flush=True)
    print(f"unit={UNIT} bytes={path.stat().st_size} checkpoint_sha256={stream.hexdigest()}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    source(parser.parse_args().output)
