"""Registered: where does the stress-tail shortfall arise? A direct test of the two steps of mode coupling.
Id fhp-tail-fourpoint-v1. This file was committed and pushed with the plan BEFORE any registered seed was run.

Background. The box dependence of the FHP-I stress tail is about two thirds of the leading-order mode-coupling
prediction, in three registered tests; the last one (runs/2026-12-13_fhp_tail_measured.md) replaced the model
propagators with measured ones and the shortfall stayed (128 minus 64 box: 0.643 +/- 0.267). The prediction for
the stress kernel c(t) = <J(t) J(0)> / (N chi) is a chain of three approximate equalities at long lags:

      <J(t) J(0)>   =(1)   <J(t) Q(0)>   =(2)   <Q(t) Q(0)>   =(3)   W(t)

  Q is the retained quadratic projection of the stress: the part of J that is a sum of products of two slow
    modes with |k| <= KCUT, with the exact static (product-measure) coefficients. Per stress c in {xy, n}:
      Q_c = a sum_k B_c(k) + sum_a b_ca sum_q (|theta_a(q)|^2 - N chi_s),      one k from each pair (k, -k), k != 0,
      B_xy = Re p_x(k) p_y(k)*,  B_n = (|p_x|^2 - |p_y|^2) / 2,
      a = kappa_3 w / (chi^2 N / 2),  b_ca = kappa_3 w_ca / (chi_s^2 N)   (w, w_ca: fm.expected_vertex / kappa_3).
    These are <J_c B> / <B^2> with Gaussian equal-time fourth moments, so <J Q> = <Q Q> = W at lag 0.
  W(t) is the product (Wick, Gaussian) value of <Q(t) Q(0)> / (N chi) built from the two-point propagators of the
    same modes: the measured-input template of fm.template_from_groups, restricted to |k| <= KCUT.
  Step (3) is the factorisation of the four-point function of the modes: Delta_4(t) = <Q(t) Q(0)> / (N chi) - W(t).
  Step (2) says the stress at time t is correlated with pairs of modes at time 0 only through the linear
    regression of each mode (a three-point function; "the vertex does not change with time").
  Step (1) says the part of the stress outside Q is uncorrelated with the stress at long lags.
The earlier tests measured the left end against the right end. This run measures the two middle terms, with the
propagators for W taken from the same runs. No fitted number anywhere.

Why this is affordable. J is nearly white noise with variance 0.25 N chi; Q has about 1 / 1000 of that at KCUT = 0.3
and a correlation at lags 64..256 that is several percent of its own variance. So <Q Q> needs about 10^6 times
fewer ticks than <J J> for the same relative error, and <J Q> about 10^3 times fewer.

KCUT = 0.3 (the registered theory has 0.7). Chosen before this run from the PUBLISHED measured propagators of
fhp-tail-measured-v1: on lags 64..256 the modes with |k| <= 0.3 carry 0.990 (L = 64) and 0.991 (L = 128) of the
0.7 template and 0.999 of the 128-minus-64 difference template. A lower cutoff makes Q smaller and <J Q> less noisy.
Q restricted to |k| <= 0.3 is still a projection of J, and steps (2) and (3) are predictions for it as they stand.

RUN. Density 1/4, start state tb.equilibrium_zero, burn-in 4,000 ticks (tb.evolve), then T = 250,000 ticks per seed
with experiments/c/fhp_modes.c (the dynamics and tie bits of the bit-packed kernel, copied; tests/test_fhp_modes.py
checks the state bit for bit and the amplitudes against fm.fields). Seeds never used before in this project:
      L = 128: 73000..73255        L = 64: 74000..74255        (6.4e7 ticks each)
16 groups of 16 consecutive seeds per box. No L = 192 box: the primary result of the earlier tests is 128 minus 64,
and the time goes into its precision. Per tick the kernel forms seven series (two stresses, the two ordinary and
three staggered bilinear sums) and accumulates all 49 correlations at lags 0..256, all time origins; and the
propagators of every retained mode with time origins every 4 ticks.

ESTIMATORS, per box, from sums over seeds (so they are ratios of sums, not means of ratios):
  corr(u, v)(lag) = sum over seeds and t of u(t + lag) v(t) / number of pairs - mean(u) mean(v), means pooled over
     all ticks of all seeds in the estimate (they are zero in theory up to 1 / N; the subtraction is harmless).
  C_QQ = mean over the two stresses of corr(Q_c, Q_c) / (N chi)
  C_JQ = mean over the two stresses of [corr(J_c, Q_c) + corr(Q_c, J_c)] / 2 / (N chi)     (both time orders)
  W    = fm.template_from_groups on the 16 group propagators (products over pairs of DIFFERENT groups: no noise bias)
  R(C; W) = least-squares amplitude of C on W over lags 64..256 (tb.amplitude; the window of the earlier tests).
  Errors: delete-one-group jackknife of the whole estimate (C and W together), 16 groups; 95% half-width =
     2.131 (Student t, 15 degrees of freedom) times the jackknife standard error. For a difference of boxes the
     jackknife is run over the groups of each box in turn and the two errors are added in quadrature.

REGISTERED QUANTITIES (each predicted to be 1 by leading-order mode coupling):
  D3 = R(C_QQ,128 - C_QQ,64; W_128 - W_64)     step (3) on the box difference        (like for like with MA)
  D2 = R(C_JQ,128 - C_JQ,64; W_128 - W_64)     steps (2) and (3) together on the box difference
  S3_L = R(C_QQ,L; W_L),  S2_L = R(C_JQ,L; W_L)  for L = 128 and L = 64               (single boxes)
READING of each: HOLDS if the whole 95% interval lies inside [0.90, 1.10]; FAILS LOW if it lies below 0.90;
  FAILS HIGH if above 1.10; otherwise UNDECIDED.
OVERALL (decided by D3 and D2; registered wording):
  F  D3 FAILS LOW: "the four-point function of the slow modes does not factorise: the connected part is negative
     on the window". If also |D3 - 0.643| <= hypot(half, 0.267): "and it is of the size of the stress-tail shortfall".
  P  D3 HOLDS and D2 FAILS LOW: "the slow modes are Gaussian enough (the four-point function factorises) but the
     stress does not follow the quadratic projection: the loss is in the three-point step". Same size clause for D2.
  N  D3 HOLDS and D2 HOLDS: "both retained steps hold to 10%; the shortfall is in step (1), the part of the
     stress outside the quadratic projection" (then <J(t) (J - Q)(0)> must be negative on the window; not measured
     here, the stress noise is too large for this run).
  Anything else (an UNDECIDED or a FAILS HIGH among D3, D2): "no conclusion on the box difference", and the
     single-box readings are reported as they fall, without an overall claim.
  If S3_128 or S2_128 reads differently from D3 or D2 (HOLDS against FAILS), the overall line carries the flag
     "single box and box difference disagree".
VALIDITY GATES (a failure means no overall conclusion):
  G1 conservation: the final channel counts of every seed give 6 d N particles and zero momentum.
  G2 equal-time susceptibilities: mean over modes of G_xx(0), G_yy(0), g_a(0) within 0.01 of 1, G_xy(0) within
     0.01 of 0, per box.
  G3 lag zero: C_QQ(0) / W(0) within 0.02 of 1 and C_JQ(0) / W(0) within 0.03 of 1, per box. (The second is the
     static vertex measured to a fraction of a percent; the first is Gaussian statics.)
  G4 cutoff: R(W_L; published measured template of fhp-tail-measured-v1, cutoff 0.7) in [0.96, 1.02] for both boxes.
REPORTED, NOT TESTS, fixed in advance: Delta_4 = C_QQ - W and C_JQ - W in the four bands 64..95, 96..127, 128..191,
  192..256 per box with jackknife errors; the same ratios on the earlier window 16..63; each stress separately;
  ordinary part alone (Q without the staggered sums, against the ordinary part of W) and staggered part alone;
  the two time orders of <J Q> separately; the cross correlation of Q_xy with Q_n (zero by symmetry); the
  existing long-run stress kernels (re-test, 5,800 / 9,400 seeds) against the new W: R_JJ for the difference.
SEEN BEFORE THIS COMMIT: everything published about the earlier tests, including the measured propagators used to
  choose KCUT. From the new kernel: timing runs and the checks of tests/test_fhp_modes.py on unregistered seeds
  (99164, 99165, 99228; at most 20,000 ticks), whose correlation output was compared with direct sums at a few
  lags for equality only, and one 3,000-tick smoke run of seed 99166 (L = 64) whose array shapes and conservation
  flag were printed; no ratio to W was formed from any real data. The analysis code was run on synthetic Gaussian
  series only (tests/test_fhp_tail_fourpoint.py).
PRIOR (Claude, stated so it can be held against the result): the modes are sums of thousands of cells, so I expect
  S3 and D3 to HOLD (within 5% of 1). For step (2) I have no strong expectation: N about 50%, P about 30%, F about
  20%. D2 may come out UNDECIDED: its half-width is expected near 0.1.
Team decisions (Chris may override): KCUT 0.3, the 10% band, 16 groups, 250,000 ticks per seed, no 192 box.

Usage: python experiments/fhp_tail_fourpoint.py measure [--workers N]
       python experiments/fhp_tail_fourpoint.py analyse
"""

from __future__ import annotations

import json
import math
import os
import shutil
import subprocess
import sys
import tempfile
from multiprocessing import Pool
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import fhp_green_kubo as gk  # noqa: E402
import fhp_tail_box as tb  # noqa: E402
import fhp_tail_box3 as t3  # noqa: E402
import fhp_tail_measured as fm  # noqa: E402

SEEDS = {128: tuple(range(73000, 73256)), 64: tuple(range(74000, 74256))}
GROUPS = 16
T_MEAS = 250_000
MAXLAG = 256
STRIDE = 4
KCUT = 0.3
WINDOW = t3.W
EARLY = (16, 63)
T15 = 2.131  # Student t, 97.5%, 15 degrees of freedom
BAND = (0.90, 1.10)
MA_JJ = (0.643, 0.267)  # the stress-tail result this is compared with (fhp-tail-measured-v1, MA)
SRC = gk.ROOT / "experiments" / "c" / "fhp_modes.c"
RAW = Path(os.environ.get("ST_TAIL_4PT_RAW", str(gk.ROOT / "runs" / "fhp_tail_fourpoint.raw")))
OUT = gk.ROOT / "runs" / "2026-12-13_fhp_tail_fourpoint.json"
OLD_TEMPLATES = fm.TEMPLATES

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


def _job(job: tuple[int, int]) -> tuple[int, int]:
    L, s = job
    path = RAW / f"q_{L}_{s}_{T_MEAS}.npz"
    if not path.exists():
        r = measure_seed(L, s)
        tmp = path.with_suffix(".tmp.npz")
        np.savez(tmp, **r)
        tmp.replace(path)
    return L, s


# ---------------------------------------------------------------- analysis

def conserved(final: np.ndarray, L: int) -> bool:
    """G1 from the six final channel counts: particle number 6 d N and zero momentum."""
    c = [int(round(float(x))) for x in final]
    return sum(c) == round(6 * fm.D * L * L) and c[0] - c[3] == c[2] - c[5] == c[4] - c[1]


def load_groups(L: int, seeds: tuple[int, ...] | None = None, ticks: int = T_MEAS, raw: Path | None = None) -> dict:
    """Group sums: acc (G, 7, 7, lags), ssum (G, 7), ticks per group, group propagators normalised (G, 7, modes,
    lags), and the conservation flag."""
    seeds = SEEDS[L] if seeds is None else seeds
    raw = RAW if raw is None else raw
    per = len(seeds) // GROUPS
    norm = np.array([fm.CHI] * 4 + [fm.CHI_S] * 3)[:, None, None] * (L * L)
    acc, ssum, g, ok = [], [], [], True
    for gi in range(GROUPS):
        a = s = gs = gc = None
        for sd in seeds[gi * per:(gi + 1) * per]:
            z = np.load(raw / f"q_{L}_{sd}_{ticks}.npz")
            ok = ok and conserved(z["final"], L)
            if a is None:
                a, s, gs, gc = z["acc"].copy(), z["ssum"].copy(), z["g"].astype(np.complex128), z["gcount"].copy()
            else:
                a += z["acc"]
                s += z["ssum"]
                gs += z["g"]
                gc += z["gcount"]
        acc.append(a)
        ssum.append(s)
        g.append(gs / gc / norm)
    lags = np.arange(acc[0].shape[-1])
    return {"L": L, "acc": np.array(acc), "ssum": np.array(ssum), "g": np.array(g),
            "pairs": float(per) * (ticks + 1 - lags), "n_ticks": float(per) * (ticks + 1), "conserved": ok}


def estimate(d: dict, keep: np.ndarray | None = None, part: str = "all") -> dict:
    """C_QQ, C_JQ (and pieces) and W from the groups in `keep` (default all). Lags 0..MAXLAG."""
    L = d["L"]
    keep = np.arange(len(d["acc"])) if keep is None else keep
    acc = d["acc"][keep].sum(axis=0) / (len(keep) * d["pairs"])
    mean = d["ssum"][keep].sum(axis=0) / (len(keep) * d["n_ticks"])
    cov = acc - (mean[:, None] * mean[None, :])[:, :, None]          # [i][j][lag]: i later, j earlier
    cj, cq = coefficients(L, part)
    norm = L * L * fm.CHI
    qq = np.array([np.einsum("i,j,ijl->l", cq[c], cq[c], cov) for c in range(2)]) / norm
    jq = np.array([np.einsum("i,j,ijl->l", cj[c], cq[c], cov) for c in range(2)]) / norm    # J later
    qj = np.array([np.einsum("i,j,ijl->l", cq[c], cj[c], cov) for c in range(2)]) / norm    # Q later
    cross = np.einsum("i,j,ijl->l", cq[0], cq[1], cov) / norm
    g = d["g"][keep]
    which = {"all": "all", "ord": "ord", "stag": "stag"}[part]
    w = fm.template_from_groups(g, L, which)     # already the mean of the two stresses (see its last line)
    return {"qq": qq.mean(axis=0), "jq": (jq.mean(axis=0) + qj.mean(axis=0)) / 2, "jq_fwd": jq.mean(axis=0),
            "jq_bwd": qj.mean(axis=0), "qq_c": qq, "jq_c": (jq + qj) / 2, "cross": cross, "w": w,
            "w_c": per_stress_w(g, L), "g0": g.mean(axis=0)[:, :, 0].real}


def per_stress_w(g: np.ndarray, L: int) -> np.ndarray:
    """W for each stress separately (2, lags); their mean is fm.template_from_groups(g, L)."""
    xx, yy, xy, yx = g[:, 0], g[:, 1], g[:, 2], g[:, 3]
    o = [fm._pair(xx, yy) + fm._pair(xy, yx),
         0.5 * (fm._pair(xx, xx) + fm._pair(yy, yy) - fm._pair(xy, xy) - fm._pair(yx, yx))]
    stag = [fm._pair(g[:, 4 + a], g[:, 4 + a]) for a in range(3)]
    n = L * L
    pre_o, pre_s = fm.G_VERTEX ** 2 * fm.CHI / fm.RHO ** 2 / n, fm.V_VERTEX ** 2 * fm.CHI_S ** 2 / (2 * fm.CHI) / n
    return np.array([2 * pre_o * o[c] + 2 * pre_s * sum(tb.J_AXIS[a][c] ** 2 * stag[a] for a in range(3)) for c in range(2)])


def jack(fn, d: dict) -> tuple[float, float]:
    """Value of fn(estimate) on all groups and its delete-one-group jackknife standard error."""
    n = len(d["acc"])
    full = fn(estimate(d))
    reps = np.array([fn(estimate(d, np.delete(np.arange(n), i))) for i in range(n)])
    return full, fm.jack_se(full, reps)


def single(d: dict, key: str, window: tuple[int, int] = WINDOW, part: str = "all") -> tuple[float, float]:
    """R(C; W) for one box and its 95% half-width."""
    n = len(d["acc"])

    def fn(keep):
        e = estimate(d, keep, part)
        return tb.amplitude(e[key], e["w"], window)
    full = fn(None)
    reps = np.array([fn(np.delete(np.arange(n), i)) for i in range(n)])
    return full, T15 * fm.jack_se(full, reps)


def difference(big: dict, small: dict, key: str, window: tuple[int, int] = WINDOW) -> tuple[float, float]:
    """R(C_big - C_small; W_big - W_small) and its 95% half-width (jackknife over each box, in quadrature)."""
    eb, es = estimate(big), estimate(small)

    def r(x, y):
        return tb.amplitude(x[key] - y[key], x["w"] - y["w"], window)
    full = r(eb, es)
    nb, ns = len(big["acc"]), len(small["acc"])
    rb = np.array([r(estimate(big, np.delete(np.arange(nb), i)), es) for i in range(nb)])
    rs = np.array([r(eb, estimate(small, np.delete(np.arange(ns), i))) for i in range(ns)])
    return full, T15 * math.hypot(fm.jack_se(full, rb), fm.jack_se(full, rs))


def reading(r: float, half: float) -> str:
    lo, hi = r - half, r + half
    if BAND[0] <= lo and hi <= BAND[1]:
        return "HOLDS"
    if hi < BAND[0]:
        return "FAILS LOW"
    if lo > BAND[1]:
        return "FAILS HIGH"
    return "UNDECIDED"


def overall(d3: tuple[float, float], d2: tuple[float, float], s3: tuple[float, float], s2: tuple[float, float],
            gates_ok: bool) -> str:
    if not gates_ok:
        return "no conclusion (a validity gate failed)"
    r3, r2 = reading(*d3), reading(*d2)

    def size(x: tuple[float, float]) -> str:
        return (" and it is of the size of the stress-tail shortfall"
                if abs(x[0] - MA_JJ[0]) <= math.hypot(x[1], MA_JJ[1]) else " but it is not of the size of the stress-tail shortfall")
    if r3 == "FAILS LOW":
        line = ("F: the four-point function of the slow modes does not factorise: the connected part is negative on "
                "the window" + size(d3))
    elif r3 == "HOLDS" and r2 == "FAILS LOW":
        line = ("P: the slow modes are Gaussian enough (the four-point function factorises) but the stress does not "
                "follow the quadratic projection: the loss is in the three-point step" + size(d2))
    elif r3 == "HOLDS" and r2 == "HOLDS":
        line = ("N: both retained steps hold to 10%; the shortfall is in step (1), the part of the stress outside "
                "the quadratic projection")
    else:
        return "no conclusion on the box difference"
    pairs = ((r3, reading(*s3)), (r2, reading(*s2)))
    if any({a, b} in ({"HOLDS", "FAILS LOW"}, {"HOLDS", "FAILS HIGH"}) for a, b in pairs):
        line += " [single box and box difference disagree]"
    return line


def old_template(L: int) -> np.ndarray:
    import gzip
    with gzip.open(OLD_TEMPLATES, "rt") as f:
        z = json.load(f)
    return np.array(z["templates"][str(L)]["full"])


def band_table(d: dict, key: str) -> list[tuple[float, float]]:
    out = []
    for lo, hi in t3.BANDS:
        out.append(jack(lambda e, lo=lo, hi=hi: float((e[key] - e["w"])[lo:hi + 1].mean()), d))
    return out


def analyse(data: dict[int, dict], old: dict[int, np.ndarray] | None = None) -> tuple[list[str], dict]:
    lines, res = [], {}
    gates = True
    est = {L: estimate(data[L]) for L in data}
    for L in sorted(data):
        ok = data[L]["conserved"]
        gates = gates and ok
        lines.append(f"G1 conservation, L = {L}: {'PASS' if ok else 'FAIL'}")
        g0 = est[L]["g0"]
        vals = [float(g0[i].mean()) for i in range(7)]
        ok = all(abs(vals[i] - 1) <= 0.01 for i in (0, 1, 4, 5, 6)) and all(abs(vals[i]) <= 0.01 for i in (2, 3))
        gates = gates and ok
        lines.append(f"G2 equal-time susceptibilities, L = {L}: G_xx {vals[0]:.4f}, G_yy {vals[1]:.4f}, G_xy {vals[2]:+.4f}, "
                     f"staggered {vals[4]:.4f} {vals[5]:.4f} {vals[6]:.4f}  ->  {'PASS' if ok else 'FAIL'}")
        q0, sq = jack(lambda e: float(e["qq"][0] / e["w"][0]), data[L])
        j0, sj = jack(lambda e: float(e["jq"][0] / e["w"][0]), data[L])
        ok = abs(q0 - 1) <= 0.02 and abs(j0 - 1) <= 0.03
        gates = gates and ok
        lines.append(f"G3 lag zero, L = {L}: C_QQ(0) / W(0) = {q0:.4f} ± {T15 * sq:.4f}, C_JQ(0) / W(0) = {j0:.4f} ± "
                     f"{T15 * sj:.4f}  ->  {'PASS' if ok else 'FAIL'}")
        res[f"gates_{L}"] = {"chi": vals, "qq0": [q0, T15 * sq], "jq0": [j0, T15 * sj]}
        if old is not None:
            r = tb.amplitude(est[L]["w"], old[L], WINDOW)
            ok = 0.96 <= r <= 1.02
            gates = gates and ok
            lines.append(f"G4 cutoff, L = {L}: new W (|k| <= {KCUT}) / published measured template (0.7) = {r:.4f}  ->  "
                         f"{'PASS' if ok else 'FAIL'}")
            res[f"gates_{L}"]["cutoff"] = r
    big, small = data[128], data[64]
    d3, d2 = difference(big, small, "qq"), difference(big, small, "jq")
    s3 = {L: single(data[L], "qq") for L in data}
    s2 = {L: single(data[L], "jq") for L in data}
    lines.append(f"D3 (box difference, <QQ> against W): {d3[0]:.3f} ± {d3[1]:.3f}  ->  {reading(*d3)}")
    lines.append(f"D2 (box difference, <JQ> against W): {d2[0]:.3f} ± {d2[1]:.3f}  ->  {reading(*d2)}")
    for L in sorted(data, reverse=True):
        lines.append(f"S3, L = {L} (<QQ> against W): {s3[L][0]:.4f} ± {s3[L][1]:.4f}  ->  {reading(*s3[L])}")
        lines.append(f"S2, L = {L} (<JQ> against W): {s2[L][0]:.3f} ± {s2[L][1]:.3f}  ->  {reading(*s2[L])}")
    line = overall(d3, d2, s3[128], s2[128], gates)
    lines.append(f"Overall: {line}")
    res.update({"D3": list(d3), "D2": list(d2), "S3": {str(L): list(v) for L, v in s3.items()},
                "S2": {str(L): list(v) for L, v in s2.items()}, "overall": line, "gates_pass": gates})
    lines.append("Reported, not tests:")
    for L in sorted(data, reverse=True):
        for key, name in (("qq", "Delta_4 = C_QQ - W"), ("jq", "C_JQ - W")):
            tab = band_table(data[L], key)
            wb = [float(est[L]["w"][lo:hi + 1].mean()) for lo, hi in t3.BANDS]
            lines.append(f"- L = {L}, {name}, bands 64..95, 96..127, 128..191, 192..256 (units 1e-6; W in brackets): " + ", ".join(
                f"{v * 1e6:+.3f} ± {T15 * s * 1e6:.3f} [{w * 1e6:.2f}]" for (v, s), w in zip(tab, wb)))
            res[f"bands_{key}_{L}"] = [[v, T15 * s, w] for (v, s), w in zip(tab, wb)]
        for key in ("qq", "jq"):
            r = single(data[L], key, EARLY)
            lines.append(f"- L = {L}, {'<QQ>' if key == 'qq' else '<JQ>'} against W on lags {EARLY[0]}..{EARLY[1]}: {r[0]:.4f} ± {r[1]:.4f}")
            res[f"early_{key}_{L}"] = list(r)
        for part in ("ord", "stag"):
            for key in ("qq", "jq"):
                r = single(data[L], key, WINDOW, part)
                lines.append(f"- L = {L}, {part} part alone, {'<QQ>' if key == 'qq' else '<JQ>'} against its W: {r[0]:.4f} ± {r[1]:.4f}")
                res[f"{part}_{key}_{L}"] = list(r)
        for c, name in enumerate(("xy", "n")):
            for key in ("qq_c", "jq_c"):
                v, s = jack(lambda e, c=c, key=key: tb.amplitude(e[key][c], e["w_c"][c], WINDOW), data[L])
                lines.append(f"- L = {L}, stress {name}, {'<QQ>' if key == 'qq_c' else '<JQ>'} against its W: {v:.4f} ± {T15 * s:.4f}")
                res[f"{key}_{name}_{L}"] = [v, T15 * s]
        for key, name in (("jq_fwd", "stress later"), ("jq_bwd", "Q later")):
            v, s = jack(lambda e, key=key: tb.amplitude(e[key], e["w"], WINDOW), data[L])
            lines.append(f"- L = {L}, <JQ> with the {name}: {v:.3f} ± {T15 * s:.3f}")
            res[f"{key}_{L}"] = [v, T15 * s]
        v, s = jack(lambda e: tb.amplitude(e["cross"], e["w"], WINDOW), data[L])
        lines.append(f"- L = {L}, cross correlation of Q_xy with Q_n in units of W (zero by symmetry): {v:+.4f} ± {T15 * s:.4f}")
        res[f"cross_{L}"] = [v, T15 * s]
    return lines, res


def kernels_against_new_w(data: dict[int, dict]) -> list[str]:
    """Reported: the long-run stress kernels of the re-test against the new W (data error only)."""
    path = fm.KERNEL_FILES["box3"]
    if not path.exists():
        return ["- long-run stress kernels not available here: R_JJ not computed"]
    k = fm.load_kernels("box3")
    w = {L: estimate(data[L])["w"] for L in data}
    m = np.zeros(k[128].shape[1])
    m[:MAXLAG + 1] = w[128] - w[64]
    r, h = t3.difference(k[128], k[64], m, WINDOW)
    return [f"- long-run stress kernels (re-test) against the new W, box difference: R_JJ = {r:.3f} ± {h:.3f} (data error only)"]


def main() -> None:
    cmd = sys.argv[1] if len(sys.argv) > 1 else ""
    if cmd == "measure":
        workers = int(sys.argv[sys.argv.index("--workers") + 1]) if "--workers" in sys.argv else os.cpu_count() or 1
        RAW.mkdir(parents=True, exist_ok=True)
        binary()
        jobs = [(L, s) for L in (64, 128) for s in SEEDS[L]]
        with Pool(workers) as pool:
            for i, (L, s) in enumerate(pool.imap_unordered(_job, jobs), 1):
                if i % 16 == 0:
                    print(f"{i}/{len(jobs)} done (last: L = {L}, seed {s})", flush=True)
    elif cmd == "analyse":
        data = {L: load_groups(L) for L in SEEDS}
        lines, res = analyse(data, {L: old_template(L) for L in SEEDS})
        lines += kernels_against_new_w(data)
        print("\n".join(lines))
        res["lines"] = lines
        res["registration"] = "fhp-tail-fourpoint-v1"
        res["estimates"] = {str(L): {k: np.asarray(v).tolist() for k, v in estimate(data[L]).items()
                                     if k in ("qq", "jq", "jq_fwd", "jq_bwd", "w")} for L in data}
        OUT.write_text(json.dumps(res, indent=1) + "\n")
    else:
        print(__doc__)
        sys.exit(2)


if __name__ == "__main__":
    main()
