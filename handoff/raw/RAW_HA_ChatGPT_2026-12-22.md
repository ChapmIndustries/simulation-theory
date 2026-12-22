# Brief HA — PASS

Completed against commit `f97517186bb5bba1248cecaab01e07dddd1b6869`.

All requested theory numbers reproduced exactly. All four smoke JSON files are byte-identical. The extended closure suite passed **40/40**, and the full repository suite passed with **1,755 passes and zero unexpected failures**.

The implementation contains 14 files, including two new files. I also updated `fhp_four.py` because it depended on the experiment imports being removed. Both native sources remain unchanged. No registration text was modified. No `--registered` execution occurred.

## Complete files

Hashes are SHA-256 over UTF-8 with LF line endings and exactly one trailing newline.

FILE: src/simtheory/fhp_closure.py
```python
"""Finite-box FHP-I shear closures and measurements. Requires NumPy and a source checkout.

Only native code is read from experiments. The bit kernel needs C99 and the
triplet step needs g++ with OpenMP. Neither is built at import time.
"""
from __future__ import annotations

import atexit
import ctypes as ct
import hashlib
import os
import subprocess
from collections.abc import Callable
from functools import cache
from itertools import combinations, permutations
from multiprocessing import Pool
from pathlib import Path
from tempfile import TemporaryDirectory

import numpy as np

from simtheory.contracts import lattice_gas as lg
from simtheory.fhp_obs import CVEC, rng_for, sample

_EXP = Path(__file__).resolve().parents[2] / "experiments"
I, J = np.triu_indices(6, 1)
G = np.array(list(combinations(range(6), 3))).T
E = np.array(lg.OFFSETS, dtype=np.int32)
Stream = Callable[[np.ndarray, np.ndarray, np.ndarray], None]
Row = tuple[int, int, np.ndarray]
SMOKE = (9000, 9001)
SMOKE_TICKS = 100_000


def _check_density(d: float) -> None:
    if not 0 < d < 1:
        raise ValueError("density must be strictly between 0 and 1")


def boltzmann(d: float, lags: int) -> np.ndarray:
    """Uncorrelated baseline for lags zero through lags, inclusive."""
    _check_density(d)
    return 0.25 * (1 - 3 * d * (1 - d) ** 3) ** np.arange(lags + 1)


def _states(d: float) -> tuple[np.ndarray, np.ndarray]:
    _check_density(d)
    bits = (np.arange(64)[:, None] >> np.arange(6)) & 1
    return (bits - d) / np.sqrt(d * (1 - d)), np.where(bits, d, 1 - d).prod(axis=1)


def vertex(d: float, k: int) -> np.ndarray:
    """Fair collision in centered Bernoulli products, ordered by degree then channels.

    Rows index output monomials and columns input monomials. Omit the constant.
    """
    if not 1 <= k <= 6:
        raise ValueError("degree must be 1..6")
    z, p = _states(d)
    groups = [g for j in range(1, k + 1) for g in combinations(range(6), j)]
    basis = np.stack([z[:, g].prod(axis=1) for g in groups], axis=1)
    post = basis[np.asarray(lg.COLLISION_TABLE)].mean(axis=1)
    return post.T @ (p[:, None] * basis)


def pair_prediction(L: int, lag: int, d: float) -> np.ndarray:
    """Propagate degree one and two, storing both orders of each separated pair."""
    v = vertex(d, 2)
    a = v[:6, :6]
    stress = np.prod(CVEC, axis=1)
    single = stress.copy()
    pair = np.zeros((L, L, 6, 6))
    shifts = E[None, :, :] - E[:, None, :]
    c = [0.25]
    for _ in range(lag):
        local = v @ np.r_[single, pair[0, 0, I, J]]
        single = local[:6]
        out = a @ pair @ a.T
        out[0, 0] = 0
        out[0, 0, I, J] = out[0, 0, J, I] = local[6:]
        for i in range(6):
            for j in range(6):
                pair[:, :, i, j] = np.roll(out[:, :, i, j], shifts[i, j], axis=(0, 1))
        c.append(stress @ single / 3)
    return np.array(c)


def engine(L: int) -> tuple[int, Stream]:
    """Plan the permutation and reflection orbits. Keep the index and CDLL alive in stream."""
    if not 4 <= L <= 64:
        raise ValueError("supported sides 4..64")
    with TemporaryDirectory() as tmp:
        so = str(Path(tmp) / "step.so")
        subprocess.run(["g++", "-O3", "-march=native", "-shared", "-fPIC", "-fopenmp",
                        str(_EXP / "fhp_triplet_step.cpp"), "-o", so], check=True)
        lib = ct.CDLL(so)
    ptr = ct.c_void_p
    lib.plan.argtypes = [ct.c_int, ptr, ptr]
    lib.step.argtypes = [ct.c_int, ct.c_int, ptr, ptr, ptr, ptr]
    lib.step.restype = None
    blocks = lib.plan(L, E.ctypes.data, None)
    idx = np.empty((blocks, 216), np.int32)
    lib.plan(L, E.ctypes.data, idx.ctypes.data)

    def stream(a: np.ndarray, x: np.ndarray, y: np.ndarray) -> None:
        lib.step(L * L, blocks, idx.ctypes.data, a.ctypes.data, x.ctypes.data, y.ctypes.data)

    return blocks, stream


def triplet_prediction(L: int, lag: int, d: float) -> np.ndarray:
    """Joint contact, two-site projection and symmetry-reduced three-site propagation."""
    v = vertex(d, 3)
    blocks, stream = engine(L)
    n = L * L
    a = v[:6, :6].copy()
    stress = np.prod(CVEC, axis=1)
    single = stress.copy()
    pair = np.zeros((n, 6, 6))
    x = np.zeros((blocks, 6, 6, 6))
    y = np.empty_like(x)
    r = np.indices((L, L)).reshape(2, n).T
    neg = (-r % L) @ [L, 1]
    src = ((r[:, None, None] + E[:, None] - E) % L) @ [L, 1]
    channels = np.arange(6)
    c = [0.25]
    for _ in range(lag):
        local = v @ np.r_[single, pair[0, I, J], x[0][tuple(G)]]
        single = local[:6]
        # Distinct two-site inputs: 1+1, 2+1 and 1+2. Keep these outputs only.
        q = np.zeros((n, 21, 21))
        q[:, :6, :6] = pair
        q[:, 6:, :6] = x[:n, I, J, :]
        q[:, :6, 6:] = q[neg, 6:, :6].transpose(0, 2, 1)
        out = (v[:21, :21] @ q) @ v[:21, :21].T
        pair = out[:, :6, :6]
        pair[0] = 0
        pair[0, I, J] = pair[0, J, I] = local[6:21]
        x[:n] = 0
        x[:n, I, J, :] = x[:n, J, I, :] = out[:, 6:, :6]
        x[0] = 0
        for perm in permutations(G):
            x[0][perm] = local[21:]
        pair = pair[src, channels[:, None], channels]
        stream(a, x, y)
        x, y = y, x
        c.append(stress @ single / 3)
    return np.array(c)


def returns(d: float) -> dict[int, float]:
    """All split degrees at tick three. Three or more legs must reverse."""
    z, prob = _states(d)
    stress = z @ np.prod(CVEC, axis=1)
    post = np.asarray(lg.COLLISION_TABLE)
    a = vertex(d, 2)[:6, :6]
    out = {}
    for degree in range(3, 7):
        groups = list(combinations(range(6), degree))
        basis = z[:, groups].prod(axis=2)
        launch = basis[post].mean(axis=1).T @ (prob * stress)
        close = (prob * stress[post].mean(axis=1)) @ basis
        total = 0.0
        for x, g in zip(launch, groups, strict=True):
            rev = (np.array(g) + 3) % 6
            total += x * a[rev, list(g)].prod() * close[groups.index(tuple(sorted(rev)))]
        out[degree] = float(total / 3)
    return out


def contrast(c: np.ndarray) -> np.ndarray | np.float64:
    """CD's two inclusive windows, with equal total weight."""
    if c.ndim == 0 or c.shape[-1] < 257:
        raise ValueError("contrast requires lags 0..256")
    return c[..., 65:97].sum(axis=-1) - c[..., 161:257].sum(axis=-1) / 3


def excess(c: np.ndarray, d: float) -> np.ndarray:
    """Cumulative departures at 16 and 64, starting with the first return at 3."""
    if c.ndim == 0 or c.shape[-1] < 65:
        raise ValueError("excess requires lags 0..64")
    return (c[..., :65] - boltzmann(d, 64))[..., 3:].cumsum(axis=-1)[..., [13, 61]]


def bernoulli(rng: np.random.Generator, shape: tuple[int, ...], d: float) -> np.ndarray:
    """Six independent fields, drawn in channel order."""
    _check_density(d)
    return sample(rng, [np.full(shape, d)] * 6)


def initial(seed: bytes, L: int, d: float) -> np.ndarray:
    return bernoulli(rng_for(seed, L, "-", "stress"), (L, L), d)


def run_key(seed: bytes) -> int:
    """Green-Kubo tie key with the fixed label 'run'."""
    digest = hashlib.blake2b(seed + b"run", digest_size=8, person=b"st-gk-tiekey").digest()
    return int.from_bytes(digest, "little")


@cache
def _kernel() -> Path:
    """Build from the checkout once per process, never trust an inherited binary path."""
    tmp = TemporaryDirectory(prefix="fhp_closure_")
    atexit.register(tmp.cleanup)
    exe = Path(tmp.name) / "fhp_kernel_bits"
    flags = ["-O3"]
    if os.environ.get("ST_SANITIZE"):
        flags = ["-O1", "-g", "-fsanitize=undefined,address", "-fno-sanitize-recover=all"]
    elif os.environ.get("ST_FHP_NATIVE"):
        flags += ["-march=native", "-mprefer-vector-width=512"]
    subprocess.run([os.environ.get("CC", "cc"), "-std=c99", "-Wall", "-Wextra", "-Werror", "-pedantic",
                    *flags, "-o", exe, _EXP / "c/fhp_kernel_bits.c"], check=True)
    return exe


def acf_sums(cells: np.ndarray, key: int, ticks: int, lag: int) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """Read the bit kernel's two product sums, stress sums and final channel counts."""
    if cells.ndim != 2 or cells.dtype != np.uint8 or cells.shape[1] % 64 or cells.max(initial=0) > 63:
        raise ValueError("expected six-bit cells with width a multiple of 64")
    if not 0 <= key < 2**64 or not 0 <= lag <= ticks:
        raise ValueError("expected a u64 key and 0 <= lag <= ticks")
    h, w = cells.shape
    args = [str(_kernel()), str(w), str(h), str(key), str(ticks), "acf", str(lag)]
    data = subprocess.run(args, input=cells.tobytes(), capture_output=True, check=True).stdout
    n = 2 * (lag + 1)
    if len(data) != 8 * (n + 8):
        raise RuntimeError("unexpected kernel output length")
    a = np.frombuffer(data, dtype=np.int64).copy()
    return a[:n].reshape(2, lag + 1), a[n:n+2], a[n+2:]


def kernels_from_sums(sums: np.ndarray, ticks: int, sites: int, d: float) -> np.ndarray:
    """Uncentered xy and normal shear. Keep CF's two divisions and final rescaling."""
    _check_density(d)
    pairs = ticks + 1 - np.arange(sums.shape[1])
    raw = np.stack([3 / 16 * sums[0] / pairs, 1 / 16 * sums[1] / pairs])
    chi = 3 * d * (1 - d)
    return raw / (sites * (9 / 16)) * ((9 / 16) / chi)


def direct(L: int, lag: int, d: float, seed: int) -> np.ndarray:
    """Independent short histories for the small-box checks. Last cell axis indexes replicas."""
    from simtheory.fast import step

    if not 0 <= lag <= 128:
        raise ValueError("direct histories cover lags 0..128")
    rng = np.random.default_rng(seed)
    bits = (np.arange(64)[:, None] >> np.arange(6)) & 1
    table = bits @ np.array([[0, 1, -1, 0, 1, -1], [2, -1, -1, 2, -1, -1]]).T
    batches = []
    for _ in range(64):
        shape = (L, L, 2048)
        cells = bernoulli(rng, shape, d)
        series = []
        for t in range(129):
            series.append(table[cells].sum(axis=(0, 1)))
            if t < 128:
                cells, _ = step(cells, rng.integers(2, size=shape, dtype=np.uint8))
        s = np.array(series)
        sums = np.array([(s[t:] * s[:129-t]).sum(axis=(0, 1)) for t in range(lag + 1)])
        batches.append(kernels_from_sums(sums.T, 128, L * L, d).mean(axis=0) / shape[-1])
    return np.array(batches)


def measure(seed: bytes, ticks: int, lag: int, d: float, L: int = 64) -> np.ndarray:
    cells = initial(seed, L, d)
    sums, _, counts = acf_sums(cells, run_key(seed), ticks, lag)
    before = np.array([((cells >> i) & 1).sum() for i in range(6)], dtype=np.int64)
    if counts.sum() != before.sum() or not np.array_equal(counts @ E, before @ E):
        raise RuntimeError("conservation failure")
    return kernels_from_sums(sums, ticks, L * L, d)


def run_jobs(ids: tuple[int, ...], smoke: bool, seed: Callable[[int], bytes],
             worker: Callable[[int], Row]) -> list[Row]:
    if len({run_key(seed(i)) for i in ids + SMOKE}) != len(ids + SMOKE):
        raise RuntimeError("duplicate run key")
    _kernel()
    jobs = SMOKE if smoke else ids
    with Pool(min(4, len(jobs))) as pool:
        return pool.map(worker, jobs, chunksize=1)


def kernels(rows: list[Row], ids: tuple[int, ...], ticks: int, lag: int, *, strict: bool = True) -> np.ndarray:
    if [(i, t) for i, t, _ in rows] != [(i, ticks) for i in ids]:
        raise ValueError("wrong job list")
    raw = np.stack([x for _, _, x in rows])
    if raw.shape != (len(ids), 2, lag + 1) or (strict and raw.dtype != np.float64) or not np.isfinite(raw).all():
        raise ValueError("invalid kernels")
    return raw


def joint_report(rows: list[Row], smoke: bool, ids: tuple[int, ...], ticks: int,
                 d: float, target: np.ndarray, margin: np.ndarray, domain: str) -> dict:
    """CE and CF use the same two-endpoint test, including both early-lag gates."""
    if smoke:
        ids, ticks = SMOKE, SMOKE_TICKS
    raw = kernels(rows, ids, ticks, 64)
    mean = raw.mean(axis=0)
    gate = bool(np.max(abs(mean[:, :3] - boltzmann(d, 2))) <= 0.001)
    errors = excess(raw.mean(axis=1), d) - target
    m = errors.mean(axis=0)
    h = 2.25 * errors.std(axis=0, ddof=1) / np.sqrt(len(ids))
    verdict = "SMOKE" if smoke else "INCONCLUSIVE"
    if gate and not smoke:
        if np.all(abs(m) + h <= margin):
            verdict = "CONFIRM"
        elif np.any(abs(m) - h > margin):
            verdict = "REFUTE"
    return dict(verdict=verdict, gate=None if smoke else gate, ticks=ticks, domain=domain,
                delta=m.tolist(), half=None if smoke else h.tolist(), target=target.tolist(),
                mean=mean.tolist(), records=[[i, x.tolist()] for i, _, x in rows])
```
SHA-256: 45a4ccef50923b3da24e091b5038cee2e74b302a501be15b90ea9cccb8b3b218

FILE: experiments/fhp_excess_viscosity.py
```python
"""CC-v1 finite-lag FHP-I test. Run from repo root with PYTHONPATH=src."""

import argparse
import json

import numpy as np

from simtheory import fhp_closure as fc
from simtheory.fhp_closure import SMOKE, SMOKE_TICKS
from simtheory.fhp_obs import D

L, MAX = 128, 64
TICKS = 2_000_000
OFFSETS = tuple(range(512))
DOMAIN = "CC-v1/"


def boltzmann():
    return fc.boltzmann(D, MAX)


def vertex():
    return fc.vertex(D, 2)


def prediction():
    return fc.pair_prediction(L, MAX, D)


def seed(i):
    return f"{DOMAIN}{i:04d}".encode("ascii")


def initial(i):
    return fc.initial(seed(i), L, D)


def measure(i):
    ticks = SMOKE_TICKS if i in SMOKE else TICKS
    return i, ticks, fc.measure(seed(i), ticks, MAX, D, L)


def decide(delta, half):
    margin = np.array([0.002, 0.003])
    if np.all(np.abs(delta) + half <= margin):
        return "CONFIRM"
    if np.any(np.abs(delta) - half > margin):
        return "REFUTE"
    return "INCONCLUSIVE"


def analyse(rows, theory, smoke):
    ids = SMOKE if smoke else OFFSETS
    ticks = SMOKE_TICKS if smoke else TICKS
    raw = fc.kernels(rows, ids, ticks, MAX, strict=False)
    b = boltzmann()
    c = raw.mean(axis=1)
    mean = c.mean(axis=0)
    err = np.stack([(c - theory)[:, 3:k+1].sum(axis=1) for k in (16, 64)], axis=1)
    delta = err.mean(axis=0)
    half = 2.26 * err.std(axis=0, ddof=1) / np.sqrt(len(ids))
    gate = bool(np.max(np.abs(raw.mean(axis=0)[:, :3] - b[:3])) <= 0.001)
    verdict = "SMOKE" if smoke else (decide(delta, half) if gate else "INCONCLUSIVE")
    return dict(verdict=verdict, gate=None if smoke else gate, L=L, ticks=ticks, domain=DOMAIN,
                delta=delta.tolist(), half=None if smoke else half.tolist(),
                nu64=float(mean.sum() - 0.125), measured=mean.tolist(),
                boltzmann=b.tolist(), residual=(mean - b).tolist(), pair=theory.tolist(),
                records=[[i, x.tolist()] for i, _, x in rows])


def main():
    parser = argparse.ArgumentParser(allow_abbrev=False)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--smoke", action="store_true")
    mode.add_argument("--registered", action="store_true")
    smoke = parser.parse_args().smoke
    theory = prediction()
    rows = fc.run_jobs(OFFSETS, smoke, seed, measure)
    print(json.dumps(analyse(rows, theory, smoke), allow_nan=False))


if __name__ == "__main__":
    main()
```
SHA-256: 0399c45a54f1fb852facbc1d90652bde065b60a830a01df18e66fed65562e047

FILE: experiments/fhp_pair_closure_long_lag.py
```python
"""DB finite-box predictions and CD-v1 late shear contrast. PYTHONPATH=src."""

import argparse
import json

import numpy as np

from simtheory import fhp_closure as fc
from simtheory.fhp_closure import SMOKE, SMOKE_TICKS
from simtheory.fhp_obs import D

IDS = tuple(range(4096))
TICKS = 4_000_000
DOMAIN = "CD-v1/"
TARGET = 0.000502275507452
MARGIN = 0.000150


def prediction(L, lag=1024):
    return fc.pair_prediction(L, lag, D)


def returns():
    return fc.returns(D)


def contrast(c):
    return fc.contrast(c)


def seed(i):
    return f"{DOMAIN}{i:04d}".encode("ascii")


def measure(i):
    ticks = SMOKE_TICKS if i in SMOKE else TICKS
    return i, ticks, fc.measure(seed(i), ticks, 256, D)


def analyse(rows, smoke):
    ids, ticks = (SMOKE, SMOKE_TICKS) if smoke else (IDS, TICKS)
    raw = fc.kernels(rows, ids, ticks, 256)
    mean = raw.mean(axis=0)
    gate = bool(np.max(abs(mean[:, :3] - fc.boltzmann(D, 2))) <= 0.001)
    errors = contrast(raw.mean(axis=1)) - TARGET
    m = float(errors.mean())
    h = float(1.97 * errors.std(ddof=1) / np.sqrt(len(ids)))
    verdict = "SMOKE" if smoke else "INCONCLUSIVE"
    if gate and not smoke:
        if abs(m) + h <= MARGIN:
            verdict = "CONFIRM"
        elif abs(m) - h > MARGIN:
            verdict = "REFUTE"
    return dict(verdict=verdict, gate=None if smoke else gate, ticks=ticks, domain=DOMAIN,
                delta=m, half=None if smoke else h, target=TARGET, mean=mean.tolist(),
                records=[[i, x.tolist()] for i, _, x in rows])


def main():
    parser = argparse.ArgumentParser(allow_abbrev=False)
    mode = parser.add_mutually_exclusive_group(required=True)
    for name in ("theory", "smoke", "registered"):
        mode.add_argument("--" + name, action="store_true")
    args = parser.parse_args()
    if args.theory:
        report = {"returns": returns()}
        for L in (64, 128, 256):
            c = prediction(L)
            d = c - fc.boltzmann(D, len(c) - 1)
            report[str(L)] = dict(residual=d.tolist(), excess=d.cumsum().tolist(),
                                  nu=(c.cumsum() - 0.125).tolist(), contrast=float(contrast(c)))
    else:
        rows = fc.run_jobs(IDS, args.smoke, seed, measure)
        report = analyse(rows, args.smoke)
    print(json.dumps(report, allow_nan=False))


if __name__ == "__main__":
    main()
```
SHA-256: 26a197ec0b57550ee9675e0b1ad4399b931d8613cd21fac633bf4d8b2c27d850

FILE: experiments/fhp_triplet_closure.py
```python
"""FA degree <= 3 projection and CE-v1. Run with PYTHONPATH=src."""

import argparse
import json

import numpy as np

from simtheory import fhp_closure as fc
from simtheory.fhp_closure import SMOKE, SMOKE_TICKS
from simtheory.fhp_obs import D

IDS = tuple(range(4096))
TICKS = 4_000_000
DOMAIN = "CE-v1/"
TARGET = np.array([0.020450990442736, 0.033830702601149])
MARGIN = np.array([0.00017, 0.00038])


def vertex():
    return fc.vertex(D, 3)


def prediction(L=64, lag=64):
    return fc.triplet_prediction(L, lag, D)


def excess(c):
    return fc.excess(c, D)


def check():
    b = fc.direct(4, 16, D, 20261221)
    return dict(mean=b.mean(axis=0).tolist(), se=(b.std(axis=0, ddof=1) / 8).tolist(),
                pair=fc.pair_prediction(4, 16, D).tolist(), triplet=prediction(4, 16).tolist())


def seed(i):
    return f"{DOMAIN}{i:04d}".encode("ascii")


def measure(i):
    ticks = SMOKE_TICKS if i in SMOKE else TICKS
    return i, ticks, fc.measure(seed(i), ticks, 64, D)


def analyse(rows, smoke):
    return fc.joint_report(rows, smoke, IDS, TICKS, D, TARGET, MARGIN, DOMAIN)


def main():
    parser = argparse.ArgumentParser(allow_abbrev=False)
    mode = parser.add_mutually_exclusive_group(required=True)
    for name in ("theory", "check", "smoke", "registered"):
        mode.add_argument("--" + name, action="store_true")
    args = parser.parse_args()
    if args.theory:
        c = prediction()
        p = fc.pair_prediction(64, 64, D)
        report = dict(pair=p.tolist(), triplet=c.tolist(), correction=(c-p).tolist(),
                      excess=excess(c).tolist(), nu=(c.cumsum() - 0.125).tolist())
    elif args.check:
        report = check()
    else:
        rows = fc.run_jobs(IDS, args.smoke, seed, measure)
        report = analyse(rows, args.smoke)
    print(json.dumps(report, allow_nan=False))


if __name__ == "__main__":
    main()
```
SHA-256: d2cd73ceee10338ff52fec9b7a300fa6ad776272da179d74f5174378bc569cc7

FILE: experiments/fhp_density.py
```python
"""GB theory and CF-v1 second-density test. Run with PYTHONPATH=src."""

import argparse
import json
import time
from dataclasses import dataclass
from typing import Final

import numpy as np

from simtheory import fhp_closure as fc
from simtheory.fhp_closure import SMOKE, SMOKE_TICKS

IDS = tuple(range(4096))
TICKS = 4_000_000
DOMAIN = "CF-v1/"
D: Final = 0.125
TARGET = np.array([0.062646073829441, 0.205567180148864])
MARGIN = np.array([0.0025, 0.0075])


@dataclass(frozen=True)
class Model:
    d: float

    def pair(self, L, lag):
        return fc.pair_prediction(L, lag, self.d)

    def prediction(self, L=64, lag=64):
        return fc.triplet_prediction(L, lag, self.d)

    def vertex(self):
        return fc.vertex(self.d, 3)

    def boltzmann(self):
        return fc.boltzmann(self.d, 64)


def model(d=0.25):
    if d not in (0.125, 0.25, 0.375):
        raise ValueError("density")
    return Model(d)


def theory(d):
    m = model(d)
    b = m.boltzmann()
    print(d, b[1] * 4, 0.25 / (1 - 4*b[1]) - 0.125)
    for f in (m.pair, m.prediction):
        start = time.perf_counter()
        c = f(64, 64)
        print(f.__name__, fc.excess(c, d).tolist(), time.perf_counter()-start)


def seed(i):
    return f"{DOMAIN}{i:04d}".encode("ascii")


def measure(i):
    ticks = SMOKE_TICKS if i in SMOKE else TICKS
    return i, ticks, fc.measure(seed(i), ticks, 64, D)


def analyse(rows, smoke):
    report = fc.joint_report(rows, smoke, IDS, TICKS, D, TARGET, MARGIN, DOMAIN)
    return dict(report, density=D)


def main():
    parser = argparse.ArgumentParser(allow_abbrev=False)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--theory", type=float, choices=(.125, .25, .375))
    mode.add_argument("--smoke", action="store_true")
    mode.add_argument("--registered", action="store_true")
    args = parser.parse_args()
    if args.theory is not None:
        return theory(args.theory)
    rows = fc.run_jobs(IDS, args.smoke, seed, measure)
    report = analyse(rows, args.smoke)
    print(json.dumps(report, allow_nan=False))


if __name__ == "__main__":
    main()
```
SHA-256: cb8f125610a1b07161d317dfc037bd967f0ba10e86cbc33e52413d3302a049e1

FILE: experiments/fhp_four.py
```python
"""Small periodic boxes. Run with OPENBLAS_NUM_THREADS=4 PYTHONPATH=src."""
from itertools import combinations, product

import numpy as np

from simtheory import fhp_closure as fc
from simtheory.fhp_obs import CVEC, D


def direct(L):
    return fc.direct(L, 32, D, 20261221 + L)


def projected(L, order=4, lag=64):
    if order not in (2, 3, 4) or L not in (4, 6, 8):
        raise ValueError("unsupported projection")
    n = L*L
    coords = np.indices((L, L)).reshape(2, n).T
    sub = ((coords[:, None]-coords) % L) @ [L, 1]
    back = ((coords[:, None]-fc.E) % L) @ [L, 1]
    groups = [g for k in range(1, order+1) for g in combinations(range(6), k)]
    v = fc.vertex(D, order)
    a = v[:6, :6]
    plans = []
    keys, pulls = [], []
    # Pack sorted channel IDs, +1 with zero padding. Min over occupied origins.
    def key(x):
        site, direction = divmod(x, 6)
        result = np.full(len(x), 2**40, np.int64)
        for origin in site.T:
            ids = np.sort(6*sub[site, origin[:, None]] + direction + 1, axis=1)
            result = np.minimum(result, ids @ (512**np.arange(x.shape[1])))
        return result

    for k in range(1, order+1):
        sites = np.array([(0,)+r for r in combinations(range(1, n), k-1)])
        for j in range(1, k):
            other = np.sort(sub[sites, sites[:, j, None]], axis=1)
            sites = sites[sites @ (n**np.arange(k)[::-1]) <= other @ (n**np.arange(k)[::-1])]
        allowed = range(sum(len(g) <= order-k+1 for g in groups))
        rows = sorted((r for r in product(allowed, repeat=k)
                       if sum(len(groups[i]) for i in r) <= order),
                      key=lambda r: sum(len(groups[i]) for i in r))
        if k == 4:
            matrix = None
        else:
            matrix = np.ones((len(rows), len(rows)))
            for col in np.array(rows).T:
                matrix *= v[np.ix_(col, col)]
        plans.append((len(sites), len(rows), matrix))
        labels = [[6*j+i for j, h in enumerate(r) for i in groups[h]] for r in rows]
        codes = np.empty((2, len(sites), len(rows)), np.int64)
        for size in range(k, order+1):
            ix = [i for i, r in enumerate(labels) if len(r) == size]
            pos, d = divmod(np.array([labels[i] for i in ix]), 6)
            for lo in range(0, len(sites), 128):
                block = sites[lo:lo+128]
                s = block[:, pos]
                for j, x in enumerate((6*s+d, 6*back[s, d]+d)):
                    codes[j, lo:lo+128][:, ix] = key(x.reshape(-1, size)).reshape(len(block), -1)
        keys.append(codes[0].ravel())
        pulls.append(codes[1].ravel())
    keys, pulls = map(np.concatenate, (keys, pulls))
    idx = keys.argsort()
    src = idx[np.searchsorted(keys[idx], pulls)]
    assert np.array_equal(keys[src], pulls)
    x = np.zeros(len(keys))
    del keys, pulls, idx, codes
    stress = np.prod(CVEC, axis=1)
    x[:6] = stress
    c = [.25]
    for _ in range(lag):
        offset = 0
        for count, width, matrix in plans:
            block = x[offset:offset+count*width].reshape(count, width)
            if matrix is None:
                y = block.reshape(-1, 6)
                for _j in range(4):
                    y = y @ a.T
                    y = y.reshape(count, 6, 6, 6, 6).transpose(0, 4, 1, 2, 3).reshape(-1, 6)
                block[:] = y.reshape(block.shape)
            else:
                block[:] = block @ matrix.T
            offset += count*width
        x = x[src]
        c.append(stress @ x[:6]/3)
    return np.array(c)


def report(L, q, batches):
    p = fc.pair_prediction(L, 64, D)
    t = fc.triplet_prediction(L, 64, D)
    for j, c in enumerate((p, t), 2):
        print("max", L, j, abs(projected(L, j)-c).max())
    mean = batches.mean(0)
    se = batches.std(0, ddof=1)/8
    for i in range(33):
        print(i, *(f"{x[i]:.7f}" for x in (p, t, q, mean, se)))
    for k in (16, 32, 64):
        window = slice(3, k+1)
        a, b = [(x[window]).sum() for x in (t-p, q-t)]
        print(k, a, b, b/a)
        if k <= 32:
            r = batches[:, window].sum(1)
            print("residual", [float(r.mean()-x[window].sum()) for x in (p, t, q)],
                  r.std(ddof=1)/8)


if __name__ == "__main__":
    for side in (4, 6, 8):
        report(side, projected(side), direct(side))
```
SHA-256: 2a78a395aeb1b3d2c92e631e74559d561771729160f0c3cb8a80894b38588c4e

FILE: tests/test_fhp_closure.py
```python
"""Independent checks against the pre-closure stress and sampling helpers."""
import sys
from pathlib import Path

import pytest

np = pytest.importorskip("numpy")
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "experiments"))
import fhp_density as cf
import fhp_green_kubo as gk
import fhp_tail_box as box
import fhp_triplet_closure as ce
from simtheory import fhp_closure as fc
from simtheory.fhp_obs import rng_for, sample


@pytest.mark.parametrize("d", [0.125, 0.25, 0.375])
def test_measurement(d):
    seed = cf.seed(9000) if d == 0.125 else ce.seed(9000)
    rng = rng_for(seed, 64, "-", "stress")
    cells = sample(rng, [np.full((64, 64), d)] * 6)
    key = gk.key_for(seed, "run")
    assert key == fc.run_key(seed)
    np.testing.assert_array_equal(fc.initial(seed, 64, d), cells)
    ref = box.acf_sums(cells, key, 113, 64)
    for a, b in zip(fc.acf_sums(cells, key, 113, 64), ref, strict=True):
        np.testing.assert_array_equal(a, b)
    expected = box.kernels_from_sums(ref[0], 113, 4096) * (gk.CHI / (3*d*(1-d)))
    np.testing.assert_array_equal(fc.measure(seed, 113, 64, d), expected)


@pytest.mark.parametrize("change", [[1, 0, 0, 1, 0, 0], [1, 0, 0, -1, 0, 0], [0, 1, 0, 0, -1, 0]])
def test_conservation(monkeypatch, change):
    def altered(cells, key, ticks, lag):
        counts = np.array([int(((cells >> i) & 1).sum()) for i in range(6)])
        return np.zeros((2, lag + 1)), None, counts + change

    monkeypatch.setattr(fc, "acf_sums", altered)
    with pytest.raises(RuntimeError, match="conservation"):
        fc.measure(cf.seed(9001), 64, 64, cf.D)


def test_density_isolation():
    a, b = cf.model(0.125), cf.model(0.375)
    original = a.vertex()
    assert not np.array_equal(original, b.vertex())
    np.testing.assert_array_equal(a.vertex(), original)
    for k, size in enumerate((6, 21, 41, 56, 62, 63), 1):
        v = fc.vertex(a.d, k)
        assert v.shape == (size, size)
        np.testing.assert_allclose(v, v.T, atol=1e-14, rtol=0)
    with pytest.raises(ValueError):
        fc.vertex(0.25, 7)
    with pytest.raises(ValueError):
        fc.boltzmann(1.0, 64)


def test_preflight_and_rows():
    with pytest.raises(RuntimeError, match="duplicate"):
        fc.run_jobs((0, 1), True, lambda i: b"same", ce.measure)
    rows = [(i, fc.SMOKE_TICKS, np.zeros((2, 65), np.float32)) for i in fc.SMOKE]
    with pytest.raises(ValueError, match="kernels"):
        cf.analyse(rows, True)


def test_windows():
    curves = np.tile(fc.boltzmann(0.125, 256), (2, 1))
    curves[:, 3] += [1, 2]
    curves[:, 64] += 3
    curves[:, 65] += 100
    np.testing.assert_allclose(fc.excess(curves, 0.125), [[1, 4], [2, 5]])
    with pytest.raises(ValueError):
        fc.excess(curves[:, :64], 0.125)
    with pytest.raises(ValueError):
        fc.contrast(curves[:, :256])
```
SHA-256: e6be91d15d7421b71d2ce013e41bd7464ab5128d8552df60ce57eee5948d9f42

FILE: tests/test_fhp_density.py
```python
import sys
import unittest
from pathlib import Path
from unittest.mock import patch

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "experiments"))
import fhp_density as g
import fhp_four as four
import fhp_pair_closure_long_lag as db
import fhp_triplet_closure as fa


class Closure(unittest.TestCase):
    def test_density(self):
        for d, p, t in [
            (.125, [.553358645644673, 1.873647923882649], [.611095656320414, 2.189101294570349]),
            (.375, [.062702373999371, .126409939957035], [.076348939305905, .155997228505211]),
        ]:
            m = g.model(d)
            b = m.boltzmann()
            for f, expected in [(m.pair, p), (m.prediction, t)]:
                c = f(8, 64)
                np.testing.assert_allclose(c[:3], b[:3], atol=1e-14, rtol=0)
                np.testing.assert_allclose((c-b)[3:].cumsum()[[13, 61]], expected,
                                           atol=2e-13, rtol=0)

    def test_default(self):
        np.testing.assert_array_equal(g.model().prediction(6, 64), fa.prediction(6, 64))
        np.testing.assert_array_equal(g.model().pair(6, 64), db.prediction(6, 64))

    def test_four(self):
        for j, f in [(2, db.prediction), (3, fa.prediction)]:
            np.testing.assert_allclose(four.projected(6, j), f(6, 64), atol=1e-14, rtol=0)
        c = four.projected(4, 4, 16)
        self.assertAlmostEqual(c[16], .0493267, places=7)

    def test_cf(self):
        x = np.tile(g.model(.125).boltzmann(), (2, 2, 1))
        x[:, :, 3] += g.TARGET[0]
        x[:, :, 64] += g.TARGET[1] - g.TARGET[0]
        rows = [(i, g.TICKS, a) for i, a in enumerate(x)]
        with patch.object(g, "IDS", (0, 1)):
            self.assertEqual(g.analyse(rows, False)["verdict"], "CONFIRM")
            x[:, :, 16] -= .003
            self.assertEqual(g.analyse(rows, False)["verdict"], "REFUTE")
            x[:, :, 0] += .002
            self.assertEqual(g.analyse(rows, False)["verdict"], "INCONCLUSIVE")
```
SHA-256: da23f84cd392478e6723191d94af54e8d7c0d96437adb81cc7b50645d1baae62

FILE: tests/test_fhp_excess_viscosity.py
```python
import sys
from pathlib import Path

import pytest

np = pytest.importorskip("numpy")
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "experiments"))
import fhp_excess_viscosity as cc
import fhp_green_kubo as gk
import fhp_tail_box as box
from simtheory import fhp_closure as fc
from simtheory.contracts import lattice_gas as lg


@pytest.fixture(scope="module")
def curve():
    return cc.prediction()


def test_first_return(curve):
    # Enumerate outgoing pair i<j and the two turns k,l that meet again.
    v = cc.vertex()
    np.testing.assert_allclose(v, v.T, atol=1e-14)
    e = np.array(lg.OFFSETS)
    w = np.array([0, 1, -1, 0, 1, -1]) * np.sqrt(3) / 4
    a = v[:6, :6]
    np.testing.assert_allclose(a @ w, w * 175 / 256, atol=1e-14)
    launch = v[6:, :6] @ w
    close = np.zeros((6, 6))
    close[fc.I, fc.J] = close[fc.J, fc.I] = w @ v[:6, 6:]
    extra = sum(x * a[k, i] * a[l, j] * close[k, l] / 3
                for x, i, j in zip(launch, fc.I, fc.J)
                for k in range(6) for l in range(6)
                if np.array_equal(e[i] + e[k], e[j] + e[l]))
    assert extra == pytest.approx(0.00023200453142637, abs=1e-14)
    np.testing.assert_allclose(curve[:3], cc.boltzmann()[:3], atol=1e-14, rtol=0)
    assert curve[3] - cc.boltzmann()[3] == pytest.approx(extra, abs=1e-14)


def test_registered_numbers(curve):
    excess = (curve - cc.boltzmann())[3:].cumsum()
    assert excess[13] == pytest.approx(0.020102148033645, abs=1e-12)
    assert excess[-1] == pytest.approx(0.032737627517163, abs=1e-12)
    assert curve.sum() - 1/8 == pytest.approx(0.697861084292846, abs=1e-12)


def test_seed_and_kernel():
    ids = cc.OFFSETS + cc.SMOKE
    assert cc.seed(0) == b"CC-v1/0000"
    assert len(set(ids)) == len({gk.key_for(cc.seed(i), "run") for i in ids}) == 514
    cells = cc.initial(9000)
    key = gk.key_for(cc.seed(9000), "run")
    series = box.stress_series(cells, key, 113)
    sums, _, _ = box.acf_sums(cells, key, 113, 64)
    np.testing.assert_allclose(box.kernels_from_sums(sums, 113, cc.L**2),
                               gk.kernels_from_series(series, cc.L**2, 64), atol=1e-14)


def test_rules(curve):
    def rows(ids, t):
        return [(i, t, np.stack([curve, curve])) for i in ids]

    data = rows(cc.OFFSETS, cc.TICKS)
    assert cc.analyse(data, curve, False)["verdict"] == "CONFIRM"
    for _, _, x in data:
        x[:, 3] += 0.0025
        x[:, 17] -= 0.0025
    assert cc.analyse(data, curve, False)["verdict"] == "REFUTE"
    for _, _, x in data:
        x[:, 1] += 0.003
    assert cc.analyse(data, curve, False)["verdict"] == "INCONCLUSIVE"
    assert cc.decide(np.array([0, 0.003]), np.full(2, 0.001)) == "INCONCLUSIVE"
    assert cc.analyse(rows(cc.SMOKE, 100_000), curve, True)["verdict"] == "SMOKE"
    for bad in (data[:-1], data[1:] + data[-1:]):
        with pytest.raises(ValueError):
            cc.analyse(bad, curve, False)
    data[0][2][0, 3] = np.nan
    with pytest.raises(ValueError):
        cc.analyse(data, curve, False)


def test_remove_pair_to_pair(monkeypatch):
    v = cc.vertex()
    v[6:, 6:] = 0
    monkeypatch.setattr(fc, "vertex", lambda d, k: v)
    excess = cc.prediction() - cc.boltzmann()
    assert excess[3:].sum() == pytest.approx(0.029946139192039, abs=1e-12)
```
SHA-256: 95746b533845c9ec9e71c15321454fb9426118ae188f5cb33547c76ee4d722d1

FILE: tests/test_fhp_excess_viscosity_grok.py
```python
"""Grok CC mutants (CH). Mutate private copies of the shared pair recursion."""
import importlib.util
from pathlib import Path

import pytest

pytest.importorskip("numpy")
from simtheory import fhp_closure as fc


def _copy(tmp_path, old, new, label):
    source = Path(fc.__file__).read_text(encoding="utf-8")
    assert old in source
    edited = source.replace(old, new, 1)
    assert (edited == source) == (old == new)
    path = tmp_path / f"{label}.py"
    path.write_text(edited, encoding="utf-8")
    spec = importlib.util.spec_from_file_location(label, path)
    assert spec and spec.loader
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod.pair_prediction(128, 64, 0.25), mod.boltzmann(0.25, 64)


def _first_return(c, b):
    return abs(c[3] - b[3] - 0.000232004531426) < 1e-12


def _c1(c, b):
    return abs(c[1] - 0.1708984375) < 1e-12


def _e64(c, b):
    return abs((c - b)[3:].sum() - 0.032737627517163) < 1e-12


def _nu64(c, b):
    return abs(c.sum() - 0.125 - 0.697861084292846) < 1e-12


MUTANTS = [
    ("zero_contact", "out[0, 0, I, J] = out[0, 0, J, I] = local[6:]",
     "out[0, 0, I, J] = out[0, 0, J, I] = 0", _first_return),
    ("drop_chi", "c.append(stress @ single / 3)", "c.append(stress @ single)", _c1),
    ("singles_only", "out = a @ pair @ a.T", "out = np.zeros_like(pair)", _e64),
    ("ignore_pairs", "local = v @ np.r_[single, pair[0, 0, I, J]]",
     "local = v @ np.r_[single, np.zeros(15)]", _e64),
    ("double_stress", "stress = np.prod(CVEC, axis=1)",
     "stress = 2 * np.prod(CVEC, axis=1)", _nu64),
]


@pytest.mark.parametrize("label,old,new,killer", MUTANTS, ids=[m[0] for m in MUTANTS])
def test_mutant_killed_and_control_passes(tmp_path, label, old, new, killer):
    assert old != new
    assert not killer(*_copy(tmp_path, old, new, label)), "mutant was not killed"
    assert killer(*_copy(tmp_path, old, old, label + "_control")), "killer failed on unchanged copy"
```
SHA-256: 1b719fd779c7b0628bcce2de238a9f0c57fc773d59291e255000174d91b1538a

FILE: tests/test_fhp_pair_closure_long_lag.py
```python
import sys
from pathlib import Path

import pytest

np = pytest.importorskip("numpy")
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "experiments"))
import fhp_excess_viscosity as cc
import fhp_pair_closure_long_lag as db


@pytest.mark.parametrize("L,nu,last", [
    (64, [0.698153324969, 0.699633365977, 0.701489648094, 0.704620931957, 0.710708618744],
     1.186952812614e-5),
    (128, [0.697861084293, 0.698842982644, 0.699852297749, 0.701065815566, 0.702788508509],
     3.125131395945e-6),
    (256, [0.697861084293, 0.698790848704, 0.699602700262, 0.700462162368, 0.701421657930],
     1.074007879582e-6),
])
def test_boxes(L, nu, last):
    # Keep CI short. DB_FULL=1 also exercises the expensive large-box tail.
    import os
    k = 128 if L == 256 and os.getenv("DB_FULL") != "1" else 1024
    c = db.prediction(L, k)
    assert (cc.L, cc.MAX) == (128, 64)
    assert c.shape == (k + 1,)
    idx = [t for t in (64, 128, 256, 512, 1024) if t <= k]
    np.testing.assert_allclose(c.cumsum()[idx] - 0.125, nu[:len(idx)], rtol=0, atol=1e-12)
    d = c - 0.25 * (175 / 256) ** np.arange(k + 1)
    assert np.all(d[3:] > 1e-6)
    if k == 1024:
        assert d[-1] == pytest.approx(last, abs=1e-15)
    if L == 64:
        assert db.contrast(c) == pytest.approx(db.TARGET, abs=1e-15)
        assert db.contrast(c + 0.01) == pytest.approx(db.TARGET, abs=1e-15)


def test_first_omissions():
    terms = db.returns()
    assert terms[3] == pytest.approx(-1.353359766654e-5, abs=1e-15)
    assert sum(terms.values()) == pytest.approx(-1.308524296217e-5, abs=1e-15)


def test_decision(monkeypatch):
    monkeypatch.setattr(db, "IDS", (0, 1))
    x = np.zeros((2, 2, 257))
    x[:, :, :3] = cc.boltzmann()[:3]
    rows = [(i, db.TICKS, a) for i, a in enumerate(x)]
    assert db.analyse(rows, False)["verdict"] == "REFUTE"
    x[:, :, 65] = db.TARGET
    assert db.analyse(rows, False)["verdict"] == "CONFIRM"
    x[0, :, 96] = db.MARGIN * 2
    assert db.analyse(rows, False)["verdict"] == "INCONCLUSIVE"
    x[:, :, 96] = 0
    x[:, 0, 1] += 0.002
    assert db.analyse(rows, False)["verdict"] == "INCONCLUSIVE"
    with pytest.raises(ValueError):
        db.analyse(rows[::-1], False)
    x[0, 0, 256] = np.nan
    with pytest.raises(ValueError):
        db.analyse(rows, False)


def test_smoke():
    assert db.seed(0) == b"CD-v1/0000"
    assert db.seed(4095) == b"CD-v1/4095"
    rows = list(map(db.measure, db.SMOKE))
    assert db.analyse(rows, True)["verdict"] == "SMOKE"
```
SHA-256: 77f39fa3c497f05a5ec544824454e1210e37e4d829ded81ea9619d572598b0e4

FILE: tests/test_fhp_pair_closure_long_lag_grok.py
```python
"""Killers for three CD-v1 analysis mutants (Grok, briefs EA and FB, 2026-12-21).

Window and sign are in the library. The sample SD remains in the CD wrapper.
"""

import importlib.util
from pathlib import Path

import pytest

np = pytest.importorskip("numpy")
ROOT = Path(__file__).resolve().parents[1]
EXP = ROOT / "experiments/fhp_pair_closure_long_lag.py"
LIB = ROOT / "src/simtheory/fhp_closure.py"


def _load(tmp_path, name, old=None, new=None, src=LIB):
    source = src.read_text(encoding="utf-8")
    if old is not None:
        assert source.count(old) == 1 and old != new
        source = source.replace(old, new, 1)
    path = tmp_path / (name + ".py")
    path.write_text(source, encoding="utf-8")
    spec = importlib.util.spec_from_file_location(name, path)
    assert spec and spec.loader
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def test_killer_wrong_window(tmp_path):
    c = np.zeros(257)
    c[65] = 1.0
    orig = _load(tmp_path, "cd_orig")
    mut = _load(tmp_path, "cd_window", "c[..., 65:97]", "c[..., 66:98]")
    assert orig.contrast(c) == pytest.approx(1.0)
    assert mut.contrast(c) != pytest.approx(1.0)


def test_killer_sign_flip(tmp_path):
    c = np.zeros(257)
    c[65:97] = 0.01
    c[161:257] = 0.03
    expected = 0.01 * 32 - 0.03 * 96 / 3
    orig = _load(tmp_path, "cd_orig")
    mut = _load(tmp_path, "cd_sign", "- c[..., 161:257]", "+ c[..., 161:257]")
    assert orig.contrast(c) == pytest.approx(expected)
    assert mut.contrast(c) != pytest.approx(expected)


def test_killer_ddof(tmp_path):
    n = 8
    raw = np.full((n, 2, 257), 0.25)
    raw[:, :, 70] += 0.0001 * (np.arange(n) - n / 2)[:, None]
    rows = [(i, 4_000_000, raw[i]) for i in range(n)]
    reports = []
    for name, old, new in (("cd_orig", None, None), ("cd_ddof", "std(ddof=1)", "std(ddof=0)")):
        module = _load(tmp_path, name, old, new, src=EXP)
        module.IDS = tuple(range(n))
        reports.append(module.analyse(rows, smoke=False))
    errors = module.contrast(raw.mean(axis=1)) - module.TARGET
    assert reports[0]["half"] == pytest.approx(1.97 * np.std(errors, ddof=1) / np.sqrt(n))
    assert reports[1]["half"] != pytest.approx(reports[0]["half"])
```
SHA-256: b143ecb11197f27b3a02ee4fbbc8e4e50f76059d2b1d92fc1849a15b0f245509

FILE: tests/test_fhp_triplet_closure.py
```python
import os
import sys
from pathlib import Path

import pytest

np = pytest.importorskip("numpy")
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "experiments"))
import fhp_excess_viscosity as cc
import fhp_pair_closure_long_lag as db
import fhp_triplet_closure as fa
from simtheory import fhp_closure as fc


def dense(L):
    """No distinct-site symmetry reduction. Explicit ordered streaming."""
    n = L**2
    r, s = np.where(~np.eye(n, dtype=bool)[1:, 1:])
    r, s = r + 1, s + 1
    coords = np.indices((L, L)).reshape(2, n).T
    neg = (-coords % L) @ [L, 1]

    def stream(a, x, y):
        full = np.empty((n, n, 6, 6, 6))
        full[r, s] = x[n:]
        full[:, 0] = x[:n].swapaxes(2, 3)
        full[np.arange(n), np.arange(n)] = x[neg].transpose(0, 3, 1, 2)
        full[0] = x[:n]
        z = full.reshape(L, L, L, L, 6, 6, 6)
        for i, j, k in np.ndindex(6, 6, 6):
            shift = np.r_[fc.E[j]-fc.E[i], fc.E[k]-fc.E[i]]
            z[..., i, j, k] = np.roll(z[..., i, j, k], shift, axis=(0, 1, 2, 3))
        y[:n] = full[0]
        y[n:] = np.einsum("ia,jb,kc,nabc->nijk", a, a, a, full[r, s], optimize=True)

    return n + len(r), stream


def test_dense(monkeypatch):
    c = fa.prediction(4, 64)
    np.testing.assert_allclose(c[[5, 16, 64]], [0.079589835974828, 0.039348718634017,
                                                0.006740074889016], atol=1e-14, rtol=0)
    monkeypatch.setattr(fc, "engine", dense)
    np.testing.assert_allclose(fa.prediction(4, 16), c[:17], atol=1e-14, rtol=0)


def test_contact():
    v = fa.vertex()
    np.testing.assert_allclose(v[:21, :21], cc.vertex(), atol=1e-14)
    np.testing.assert_allclose(v, v.T, atol=1e-14)
    c = fa.prediction(8, 64)
    np.testing.assert_allclose(fa.excess(c), [0.160797418271771, 0.297587933588316],
                               rtol=0, atol=1e-14)
    assert c[3] - db.prediction(8, 3)[3] == pytest.approx(db.returns()[3], abs=1e-15)


def test_joint(monkeypatch):
    monkeypatch.setattr(fa, "IDS", (0, 1))
    x = np.tile(cc.boltzmann(), (2, 2, 1))
    rows = [(i, fa.TICKS, a) for i, a in enumerate(x)]

    def verdict():
        return fa.analyse(rows, False)["verdict"]

    x[:, :, 3] += fa.TARGET[0]
    x[:, :, 64] += fa.TARGET[1] - fa.TARGET[0]
    assert verdict() == "CONFIRM"
    x[:, :, 64] -= 0.0008
    assert verdict() == "REFUTE"
    x[0, :, 64] += 0.0016
    assert verdict() == "INCONCLUSIVE"
    x[:, :, 16] -= 0.0002
    assert verdict() == "REFUTE"
    x[:, 0, 1] += 0.002
    assert verdict() == "INCONCLUSIVE"
    with pytest.raises(ValueError):
        fa.analyse(rows[::-1], False)
    x[0, 1, 2] = np.nan
    with pytest.raises(ValueError):
        verdict()


def test_prediction():
    # Frozen full-run increments. FA_FULL=1 recomputes every lag at L=64.
    delta = np.array([
        0.0000000000000e+00, 0.0000000000000e+00, 0.0000000000000e+00, -1.3533597666537e-05,
        -1.5000860602923e-05, -1.3006329711587e-05, -3.1030065142379e-06, 8.5367294509302e-06,
        2.0898337642836e-05, 3.1042363126739e-05, 3.9671419365839e-05, 4.5605745340634e-05,
        4.9377775636131e-05, 5.0880393921554e-05, 5.0861177579516e-05, 4.9435545894904e-05,
        4.7176715627385e-05, 4.4256764753136e-05, 4.1064431227034e-05, 3.7725657446931e-05,
        3.4430351583912e-05, 3.1219492915648e-05, 2.8203451364438e-05, 2.5390870898232e-05,
        2.2817674721337e-05, 2.0465538955162e-05, 1.8342849470506e-05, 1.6424779250112e-05,
        1.4704696015232e-05, 1.3157497547745e-05, 1.1773317058033e-05, 1.0530697753420e-05,
        9.4190165670929e-06, 8.4206552455801e-06, 7.5193084184381e-06, 6.7114960887347e-06,
        5.9978384367659e-06, 5.3778699481097e-06, 4.8507366332383e-06, 4.4081266237109e-06,
        4.0347772686949e-06, 3.7109636964127e-06, 3.4173081530498e-06, 3.1353926520672e-06,
        2.8525894795571e-06, 2.5616025081826e-06, 2.2622217508495e-06, 1.9582622110227e-06,
        1.6571928334929e-06, 1.3667463105407e-06, 1.0948901706687e-06, 8.4712925099817e-07,
        6.2722697642810e-07, 4.3635391303690e-07, 2.7429233703449e-07, 1.3920655737392e-07,
        2.8845501892824e-08, -5.9651069087241e-08, -1.2886433007257e-07, -1.8144689936823e-07,
        -2.1954893003434e-07, -2.4528784829170e-07, -2.6031579260874e-07, -2.6632831511122e-07,
        -2.6467815263848e-07,
    ])
    p = db.prediction(64, 64)
    np.testing.assert_allclose(fa.excess(p + delta), fa.TARGET, atol=1e-14, rtol=0)
    L, k = (64, 64) if os.getenv("FA_FULL") == "1" else (32, 16)
    np.testing.assert_allclose(fa.prediction(L, k), (p + delta)[:k+1], rtol=0, atol=1e-14)
```
SHA-256: d2dfd4455c897420f857cf1de13fb14fc713bded80b313d25c139368ce794efc

FILE: tests/test_fhp_triplet_closure_grok.py
```python
"""Killer tests for fhp_triplet_closure.analyse (Grok, brief GA). Uses tmp_path."""
import sys
from pathlib import Path

import pytest

np = pytest.importorskip("numpy")
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "experiments"))
import fhp_excess_viscosity as cc
import fhp_triplet_closure as fa


@pytest.fixture
def small_ids(monkeypatch):
    monkeypatch.setattr(fa, "IDS", (0, 1, 2, 3))
    return (0, 1, 2, 3)


def test_unchanged_confirm(tmp_path, small_ids, monkeypatch):
    """On unchanged code, exact TARGET match with zero noise gives CONFIRM."""
    rows = []
    bol = cc.boltzmann()
    for i in small_ids:
        raw = np.tile(bol, (2, 1)).copy()
        raw[:, 16] += fa.TARGET[0]
        raw[:, 64] += fa.TARGET[1] - fa.TARGET[0]
        rows.append((i, fa.TICKS, raw))
    result = fa.analyse(rows, False)
    assert result["verdict"] == "CONFIRM"
    assert np.allclose(np.array(result["delta"]), 0, atol=1e-12)
    (tmp_path / "confirm.txt").write_text("pass")


def test_bonferroni_factor_killer(tmp_path, small_ids):
    """Killer: verifies the code uses factor 2.25. A mutant with 1.0 would produce smaller half."""
    rows = []
    bol = cc.boltzmann()
    n = len(small_ids)
    for i in small_ids:
        raw = np.tile(bol, (2, 1)).copy()
        noise = (i - 1.5) * 2e-5
        raw[:, 16] += fa.TARGET[0] + noise
        raw[:, 64] += fa.TARGET[1] - fa.TARGET[0] + noise * 0.5
        rows.append((i, fa.TICKS, raw))
    result = fa.analyse(rows, False)
    stacked = np.stack([x for _, _, x in rows])
    errors = fa.excess(stacked.mean(axis=1)) - fa.TARGET
    h_expected = 2.25 * errors.std(axis=0, ddof=1) / np.sqrt(n)
    assert np.allclose(result["half"], h_expected, atol=1e-15)
    (tmp_path / "bonf.txt").write_text(str(result["half"]))


def test_wrong_target_killer(tmp_path, small_ids):
    """Killer for wrong target: code uses the frozen triplet TARGET, not the pair values."""
    rows = []
    bol = cc.boltzmann()
    for i in small_ids:
        raw = np.tile(bol, (2, 1)).copy()
        raw[:, 16] += fa.TARGET[0]
        raw[:, 64] += fa.TARGET[1] - fa.TARGET[0]
        rows.append((i, fa.TICKS, raw))
    result = fa.analyse(rows, False)
    assert result["verdict"] == "CONFIRM"
    pair = np.array([0.020102148033645, 0.033029868192901])
    assert not np.allclose(fa.TARGET, pair)
    (tmp_path / "target.txt").write_text("ok")


def test_k_window_killer(tmp_path, small_ids):
    """Killer for K window: excess indexes [13,61] corresponding to lags 16 and 64."""
    rows = []
    bol = cc.boltzmann()
    for i in small_ids:
        raw = np.tile(bol, (2, 1)).copy()
        raw[:, 16] += 0.000348842
        raw[:, 64] += 0.000800834
        rows.append((i, fa.TICKS, raw))
    stacked = np.stack([x for _, _, x in rows])
    ex = fa.excess(stacked.mean(axis=1))
    manual = (stacked.mean(axis=1) - bol)[..., 3:].cumsum(axis=-1)[..., [13, 61]]
    assert np.allclose(ex, manual)
    (tmp_path / "window.txt").write_text("correct window")
```
SHA-256: c46658f4942cc985347566bb483fc0245888fb1e2281ccef62fa7aacf52760de

## Deleted files

None.

The native sources `experiments/fhp_triplet_step.cpp` and `experiments/c/fhp_kernel_bits.c` remain at their original paths, byte-for-byte unchanged.

## Acceptance output

### 1. Environment and base revision

Executed with the repository's hash-checked CI dependencies.

```text
f97517186bb5bba1248cecaab01e07dddd1b6869
Python 3.12.16
2.4.6
ruff 0.16.9
mypy 2.4.1 (compiled: yes)
```

The version `2.4.6` is NumPy.

Environment variables for the primary acceptance run were `PYTHONPATH=src`, `OPENBLAS_NUM_THREADS=1`, `MKL_NUM_THREADS=1`, `OMP_NUM_THREADS=1` and `ST_FHP_NATIVE=1`.

### 2. Theory reproduction — PASS

Executed directly against the new library with exact equality assertions on the Python float lists.

```python
from simtheory import fhp_closure as f

p = f.excess(f.pair_prediction(64,64,.25),.25).tolist()
print('d=1/4 pair',repr(p))
assert p == [0.020102148033644848, 0.033029868192901116]

v = float(f.contrast(f.pair_prediction(64,256,.25)))
print('CD-v1',repr(v),'target',repr(round(v,15)))
assert round(v,15) == 0.000502275507452

for label,d,want in [('1/4',.25,[0.020450990442736027,0.03383070260114895]),
                      ('1/8',.125,[0.06264607382944057,0.2055671801488642]),
                      ('3/8',.375,[0.019245871907964035,0.03682162124995781])]:
    a=f.excess(f.triplet_prediction(64,64,d),d).tolist()
    print('d='+label,'triplet',repr(a))
    assert a == want,(a,want)
```

Actual output:

```text
d=1/4 pair [0.020102148033644848, 0.033029868192901116]
CD-v1 0.0005022755074520077 target 0.000502275507452
d=1/4 triplet [0.020450990442736027, 0.03383070260114895]
d=1/8 triplet [0.06264607382944057, 0.2055671801488642]
d=3/8 triplet [0.019245871907964035, 0.03682162124995781]
All theory assertions passed
```

The CD contrast retains its full computed precision. Its 15-decimal-place representation agrees with the frozen CD-v1 target. The original implementation also returned `0.0005022755074520077`.

### 3. Smoke JSON byte comparisons — PASS

I ran the original four scripts from a separate, untouched worktree at the pinned commit. I then ran the replacement scripts under the same CI environment.

Actual output from `diff -rs ../before_ci ../after`:

```text
Files ../before_ci/fhp_density.json and ../after/fhp_density.json are identical
Files ../before_ci/fhp_excess_viscosity.json and ../after/fhp_excess_viscosity.json are identical
Files ../before_ci/fhp_pair_closure_long_lag.json and ../after/fhp_pair_closure_long_lag.json are identical
Files ../before_ci/fhp_triplet_closure.json and ../after/fhp_triplet_closure.json are identical
```

Original SHA-256 output:

```text
f7264c8a706f74fd0a115255806d163aa965a558b100a7c48436f1169d42d47f  ../before_ci/fhp_excess_viscosity.json
2477cb80aed29994120352cd912b2e246732ae13e42b724eb2f2ad4bfd4513dc  ../before_ci/fhp_pair_closure_long_lag.json
3e7db7c1d29fe3cf1d1b101f887a0914e8e7b72731ab467190282cc3a0d09622  ../before_ci/fhp_triplet_closure.json
7eb9d6a120a95e74ed06fa85b316bb5da427a2a1f51055c1eaf51e7c3b5ac380  ../before_ci/fhp_density.json
```

Replacement SHA-256 output:

```text
f7264c8a706f74fd0a115255806d163aa965a558b100a7c48436f1169d42d47f  ../after/fhp_excess_viscosity.json
2477cb80aed29994120352cd912b2e246732ae13e42b724eb2f2ad4bfd4513dc  ../after/fhp_pair_closure_long_lag.json
3e7db7c1d29fe3cf1d1b101f887a0914e8e7b72731ab467190282cc3a0d09622  ../after/fhp_triplet_closure.json
7eb9d6a120a95e74ed06fa85b316bb5da427a2a1f51055c1eaf51e7c3b5ac380  ../after/fhp_density.json
```

I repeated the comparisons with `ST_FHP_NATIVE` unset. The portable and native builds also produced identical files.

```text
Files ../smoke-base/fhp_density.json and ../smoke-repo/fhp_density.json are identical
Files ../smoke-base/fhp_excess_viscosity.json and ../smoke-repo/fhp_excess_viscosity.json are identical
Files ../smoke-base/fhp_pair_closure_long_lag.json and ../smoke-repo/fhp_pair_closure_long_lag.json are identical
Files ../smoke-base/fhp_triplet_closure.json and ../smoke-repo/fhp_triplet_closure.json are identical
Files ../smoke-repo/fhp_density.json and ../after/fhp_density.json are identical
Files ../smoke-repo/fhp_excess_viscosity.json and ../after/fhp_excess_viscosity.json are identical
Files ../smoke-repo/fhp_pair_closure_long_lag.json and ../after/fhp_pair_closure_long_lag.json are identical
Files ../smoke-repo/fhp_triplet_closure.json and ../after/fhp_triplet_closure.json are identical
```

### 4. Ruff, mypy, prohibited rebinding and file integrity — PASS

```text
$ ruff check .
All checks passed!

$ mypy src
Success: no issues found in 43 source files

$ grep -rn "FunctionType" experiments src
$ echo $?
1
```

The grep emitted no matches. Exit code 1 is the expected result.

Additional integrity checks produced:

```text
Registration files and native sources unchanged
14 files verified, UTF-8, LF, one terminal newline
All original closure test names retained
No experiment-to-experiment or library-to-experiment Python imports in changed code
```

`git diff --check` exited successfully with no output.

### 5. Extended closure pytest — PASS

I enabled both expensive theory tests, including the complete 256×256 long-lag pair calculation and the 64×64 triplet calculation.

```bash
DB_FULL=1 FA_FULL=1 python -m pytest -q tests/test_fhp_{closure,density,excess_viscosity*,pair_closure_long_lag*,triplet_closure*}.py
```

Actual output:

```text
........................................                                 [100%]
40 passed in 149.77s (0:02:29)
```

All existing mutation tests remain active. The CC mutation tests now edit the shared pair implementation, and the CD mutation tests edit the shared contrast or the wrapper's statistical calculation as appropriate.

### 6. Full repository pytest — PASS

I applied the 14 file blocks to another clean worktree of the pinned commit, checking each hash during reconstruction.

```text
Files applied and SHA-256 verified: 14
f97517186bb5bba1248cecaab01e07dddd1b6869
go version go1.24.11 linux/amd64
All checks passed!
Success: no issues found in 43 source files
```

The workspace initially lacked a working Chromium executable and Go compiler. I installed both outside the repository and reran the suite with four pytest workers.

```bash
python -m pytest -n 4 --dist=loadfile -q -rs
```

Actual final output:

```text
bringing up nodes...
bringing up nodes...

........................................................................ [  4%]
........................................................................ [  8%]
........................................................................ [ 12%]
........................................................................ [ 16%]
........................................................................ [ 20%]
........................................................................ [ 24%]
........................................................................ [ 28%]
........................................................................ [ 32%]
........................................................................ [ 36%]
........................................................................ [ 40%]
........................................................................ [ 45%]
........................................................................ [ 49%]
.................................................x...................... [ 53%]
........................................................................ [ 57%]
........................................................................ [ 61%]
........................................................................ [ 65%]
........................................................................ [ 69%]
........................................................................ [ 73%]
.................................................................x...... [ 77%]
........................................................................ [ 81%]
........................................................................ [ 86%]
.......s................................................................ [ 90%]
........................................................................ [ 94%]
........................................................................ [ 98%]
..............................                                           [100%]
=============================== warnings summary ===============================
tests/test_fhp_residual_vr_main.py::test_run_main_resume_and_score
tests/test_fhp_residual_vr_main.py::test_run_main_resume_and_score
tests/test_fhp_residual_vr_main.py::test_run_main_resume_and_score
tests/test_fhp_residual_vr_main.py::test_run_main_resume_and_score
tests/test_fhp_residual_vr_main.py::test_run_main_terminates_stalled_workers_at_wall
tests/test_fhp_residual_vr_main.py::test_run_main_terminates_stalled_workers_at_wall
  /opt/codex/runtimes/codex-primary-runtime/dependencies/python/lib/python3.12/multiprocessing/popen_fork.py:66: DeprecationWarning: This process (pid=109) is multi-threaded, use of fork() may lead to deadlocks in the child.
    self.pid = os.fork()

-- Docs: https://docs.pytest.org/en/stable/how-to/capture-warnings.html
=========================== short test summary info ============================
SKIPPED [1] tests/test_go_impl.py:155: full-size replication runs with ST_GO_FULL=1 (about a minute per chain)
1755 passed, 1 skipped, 2 xfailed, 6 warnings in 599.77s (0:09:59)
```

The single skip is the separate opt-in Go replication. The two expected failures belong to existing tests. All six warnings come from the existing residual variance-reduction multiprocessing tests.

Post-test verification:

```text
All checks passed!
Success: no issues found in 43 source files
grep exit 1
14/14 file hashes verified after pytest
```

### 7. Additional differential checks — PASS

I compared the complete CD theory JSON and the CE independent simulation check against their original outputs.

```text
Files ../compare/origcheck and ../compare/newcheck are identical
Files ../compare/origdb and ../compare/newdb are identical
```

I also compared the original and replacement analyses using deterministic synthetic records covering confirmation, refutation, gate failure and excessive uncertainty. The analysis comparisons included all report fields except the unchanged raw records.

```text
Files ../compare/base-analyses and ../compare/repo-analyses are identical
f67402dd935362a95560c4317a909847dd0279e0c1f39b0eaa9c325d7d8565b0  ../compare/base-small
f67402dd935362a95560c4317a909847dd0279e0c1f39b0eaa9c325d7d8565b0  ../compare/repo-small
CC-v1/ ['CONFIRM', 'REFUTE', 'INCONCLUSIVE', 'INCONCLUSIVE']
CD-v1/ ['CONFIRM', 'REFUTE', 'INCONCLUSIVE', 'INCONCLUSIVE']
CE-v1/ ['CONFIRM', 'REFUTE', 'INCONCLUSIVE', 'INCONCLUSIVE']
CF-v1/ ['CONFIRM', 'REFUTE', 'INCONCLUSIVE', 'INCONCLUSIVE']
```

The matching small-box hashes cover degree-two, degree-three and degree-four projections at sides 4 and 6, plus the direct side-4 histories.

## Three riskiest places in the refactor

### 1. Density-dependent normalization and floating-point evaluation order

The mathematically equivalent expression

\[
\frac{\mathrm{raw}}{N\,3d(1-d)}
\]

can differ in its last floating-point bits from CF's original calculation.

I preserved the historical arithmetic order explicitly.

```python
chi = 3 * d * (1 - d)
return raw / (sites * (9 / 16)) * ((9 / 16) / chi)
```

At \(d=1/8\), the final multiplier is exactly the required \(12/7\) mathematical ratio. The three-density differential tests and all four smoke comparisons protect this choice.

### 2. Vertex ordering and triplet contact propagation

The C++ stream assumes precise channel ordering, contact-block placement, displacement signs and reflection parity. An indexing change can produce plausible numerical curves while corrupting the closure.

I retained the original C++ source and propagation order. The shared vertex enumerates monomials by degree and lexicographic channel combination, producing dimensions 6, 21, 41, 56, 62 and 63.

The dense side-4 comparison, independent degree-four projection, contact tests, mutation tests and all three full-size triplet targets passed.

The library still requires a source checkout containing the native helpers. A standalone installed wheel would need a separate packaging change.

### 3. Shared CE/CF inference and measurement provenance

CE and CF now share `joint_report`. Their targets, margins, domains, density and ID lists remain explicit inputs. This creates a common point where a future statistical change could affect both registrations.

The tests protect the 2.25 factor, `ddof=1`, inclusive endpoint windows, individual stress gates, joint decision inequalities, job ordering, finite float64 requirements and conservation of mass and both momentum components.

One detail deserves attention during the freeze review. The draft registrations name the historical `fhp_tail_box.acf_sums` helper. The new library independently exposes the equivalent adapter to the same unchanged bit-packed C kernel. Its integer outputs agree exactly with the historical helper, and the measurement tests enforce that agreement. I left the registration wording untouched as instructed.

**Recommendation to Claude — ACCEPT HA for integration.** The shared-helper blocker has been resolved, and the requested numerical and behavioral equivalence checks pass. CE-v1 and CF-v1 remain unexecuted and available for their separate freeze decisions.
