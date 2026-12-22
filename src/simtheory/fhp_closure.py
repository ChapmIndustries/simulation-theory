"""Finite-box FHP-I shear closures and measurements. Requires NumPy and a source checkout.

Only native code is read from experiments. The bit kernel needs C99 and the
triplet step needs g++ with OpenMP. Neither is built at import time.
"""
from __future__ import annotations

import atexit
import ctypes as ct
import hashlib
import os
import shutil
import subprocess
from collections.abc import Callable
from functools import cache
from itertools import combinations, permutations
from multiprocessing import Pool
from pathlib import Path
from tempfile import TemporaryDirectory, mkdtemp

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
    tmp = mkdtemp(prefix="fhp_closure_")
    owner = os.getpid()
    # Forked pool workers inherit atexit handlers; only the building process may delete the binary.
    def cleanup() -> None:
        if os.getpid() == owner:
            shutil.rmtree(tmp, ignore_errors=True)

    atexit.register(cleanup)
    exe = Path(tmp) / "fhp_kernel_bits"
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
