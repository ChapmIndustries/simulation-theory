"""Four-point stress projection and C mode kernel bridge."""

from __future__ import annotations

import math
import os
import shutil
import subprocess
import tempfile
from pathlib import Path

import numpy as np

from simtheory import fhp_green_kubo as gk
from simtheory import fhp_tail_box as tb
from simtheory import fhp_tail_measured as fm

T_MEAS = 250_000
SEEDS = {128: tuple(range(73000, 73256)), 64: tuple(range(74000, 74256))}
MAXLAG = 256
STRIDE = 4
KCUT = 0.3
SRC = gk.ROOT / "experiments" / "c" / "fhp_modes.c"
N_SERIES = 7
_EV = fm.expected_vertex()
J_SCALE = (math.sqrt(3) / 4, 0.25)      # J_xy = sqrt(3)/4 S1, J_n = S2 / 4


def coefficients(L: int, part: str = "all") -> tuple[np.ndarray, np.ndarray]:
    """(2, 7) each: J_c and Q_c as combinations of the seven series of fhp_modes.c."""
    n = L * L
    j, q = np.zeros((2, N_SERIES)), np.zeros((2, N_SERIES))
    for c in range(2):
        j[c, c] = J_SCALE[c]
        if part in ("all", "ord"):
            q[c, 2 + c] = _EV[c] / (fm.CHI ** 2 * n / 2)
        if part in ("all", "stag"):
            for a in range(3):
                q[c, 4 + a] = _EV[2 + 3 * c + a] / (fm.CHI_S ** 2 * n)
    return j, q

_BIN: Path | None = None


def binary() -> Path:
    """Compile fhp_modes.c once per process tree (flags as tb.kernel; ST_FHP_NATIVE=1 adds -march=native)."""
    global _BIN
    if _BIN is None:
        env = os.environ.get("ST_FHP_MODES")
        if env and Path(env).exists():
            _BIN = Path(env)
        else:
            cc = shutil.which(os.environ.get("CC", "cc")) or shutil.which("gcc") or shutil.which("clang")
            if cc is None:
                raise RuntimeError("no C compiler found")
            out = Path(tempfile.mkdtemp(prefix="fhp_modes_")) / "fhp_modes"
            flags = ["-std=c99", "-Wall", "-Wextra", "-Werror", "-pedantic"]
            if os.environ.get("ST_SANITIZE"):
                flags += ["-O1", "-g", "-fsanitize=undefined,address", "-fno-sanitize-recover=all"]
            else:
                flags += ["-O3"] + (["-march=native"] if os.environ.get("ST_FHP_NATIVE") else [])
            subprocess.run([cc, *flags, "-o", str(out), str(SRC), "-lm"], check=True)
            os.environ["ST_FHP_MODES"] = str(out)
            _BIN = out
    return _BIN


def modes_file(L: int, kcut: float = KCUT) -> tuple[Path, int]:
    rows, cols, _ = fm.half_plane(L, kcut)
    path = Path(tempfile.gettempdir()) / f"fhp_modes_{L}_{kcut}_{os.getpid()}.txt"
    path.write_text(f"{len(rows)}\n" + "".join(f"{a} {b}\n" for a, b in zip(rows, cols)))
    return path, len(rows)


def run_kernel(cells: np.ndarray, key: int, ticks: int, mode: str, maxlag: int = MAXLAG, stride: int = STRIDE,
               kcut: float = KCUT) -> tuple[np.ndarray, int]:
    L = cells.shape[0]
    path, n = modes_file(L, kcut)
    try:
        res = subprocess.run([str(binary()), str(L), str(L), str(key), str(ticks), str(maxlag), str(stride), str(path),
                              mode], input=np.ascontiguousarray(cells).tobytes(), capture_output=True, check=True)
    finally:
        path.unlink(missing_ok=True)
    return np.frombuffer(res.stdout, dtype=np.float64), n


def unpack(o: np.ndarray, n: int, maxlag: int = MAXLAG) -> dict:
    m = maxlag + 1
    if len(o) != 49 * m + 7 + 14 * n * m + m + 6:
        raise RuntimeError("unexpected kernel output length")
    g = o[49 * m + 7:49 * m + 7 + 14 * n * m].reshape(7, n, m, 2)
    return {"acc": o[:49 * m].reshape(7, 7, m).copy(), "ssum": o[49 * m:49 * m + 7].copy(),
            "g": (g[..., 0] + 1j * g[..., 1]), "gcount": o[-6 - m:-6].copy(), "final": o[-6:].copy()}


def measure_seed(L: int, seed_i: int, ticks: int = T_MEAS, burn: int = tb.BURN) -> dict:
    seed = seed_i.to_bytes(32, "little")
    cells = tb.evolve(tb.equilibrium_zero(seed, L), gk.key_for(seed, "burn"), burn)
    o, n = run_kernel(cells, gk.key_for(seed, "meas4"), ticks, "corr")
    r = unpack(o, n)
    r["ticks"] = np.array(ticks)
    return r


def conserved(final: np.ndarray, L: int) -> bool:
    """G1 from the six final channel counts: particle number 6 d N and zero momentum."""
    c = [int(round(float(x))) for x in final]
    return sum(c) == round(6 * fm.D * L * L) and c[0] - c[3] == c[2] - c[5] == c[4] - c[1]
