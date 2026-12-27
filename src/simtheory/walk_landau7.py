"""XB-7 spectrum and integer packet preparation shared by XB-7 and XB-9."""

import math

import numpy as np

from simtheory.contracts.lattice_em import DIRS
from simtheory.contracts.walk_magnetic import empty, grid
from simtheory.contracts.walk_waves import require as _require


def require(ok: bool | np.bool_, why: str) -> None:
    """Adapt NumPy scalar comparisons without editing the fingerprinted XB-7 bodies."""
    _require(bool(ok), why)


TAU = 2 * math.pi


def harper(p, q, tx=0., ty=0.):
    """4D in a cell with twists q*kx, q*ky, centre-index coordinates."""
    x = np.arange(q) - q // 2
    west = np.roll(np.eye(q, dtype=complex), 1, axis=0)
    west[0, -1] = np.exp(-1j * tx)
    return west + west.conj().T + np.diag(2 * np.cos((ty - TAU * p * x) / q))


def angles(p, q, tx=0., ty=0.):
    return np.arccos(np.linalg.eigvalsh(harper(p, q, tx, ty))[::-1] / 4)


def project(f, level):
    q = len(f)
    modes = np.fft.fft(f, axis=0)
    for m in range(q):
        v = np.linalg.eigh(harper(1, q, 0, TAU*m))[1][:, -1-level]
        modes[m] = v * np.vdot(v, modes[m])
    return np.fft.ifft(modes, axis=0)


def normalized(f):
    n = np.linalg.norm(f)
    require(n > 1e-10, "empty projection")
    return f / n


def packet(q, w):
    """Design only. Use an independent floating point stream for state preparation."""
    x, y = grid(q)
    f0 = normalized(project((x == 0) & (y == 0), 0))
    choices = [project((np.sin(TAU*x/q) + sign*1j*np.sin(TAU*y/q)) * f0, 1) for sign in (-1, 1)]
    f1 = normalized(max(choices, key=np.linalg.norm))
    state = np.zeros((4, q, q), complex)
    for j, f in enumerate((f0, f1)):
        sv = np.empty_like(state)
        for d, (dx, dy) in enumerate(DIRS):
            sv[(d + 2) % 4] = np.roll(f * np.exp(1j * dy * TAU*x/q), (dy, dx), (0, 1)) / 2
        state += normalized(f[None, ...] / 2 - np.exp(1j*w[j]) * sv)
    state *= 2**20 / math.sqrt(2)
    a = empty(q)
    for idx, values in ((0, state.real), (q//4, state.imag)):
        require(np.min(abs(values % 1 - .5)) > 1e-7, "ambiguous launch rounding")
        a[..., idx] = np.rint(values).astype(np.int64).astype(object)
    return a
