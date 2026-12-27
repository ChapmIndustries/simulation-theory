"""Descriptive XB-8b audit in (direction, y, kx), gauge A. No XB-8c votes.

Run with one argument, the raw LF-terminated GD stdout. The amplitudes
here are complex128 throughout, independent of both the integer evolution
and the eight-tick spectral approximation.
"""

from __future__ import annotations

import re
import sys
from decimal import ROUND_HALF_EVEN, Decimal, localcontext
from hashlib import sha256
from math import cos, factorial, sin, tau
from pathlib import Path

import numpy as np

RUNS = Path(__file__).resolve().parents[1] / "runs"
GD_PLAN = "bc77b8d900ab18b6f66877c96f4c81a57ec3fb1cace8e3760280d815e7703b34"
HC_PLAN = "068806c9f82875c4de6887860afe4a9f23cb3746fdfeda73a257393d26b188b5"
GD_OUT = "069035a44153d88a6e63d5fd1ddd153301c8affdc891c6af01fb51581dc238a5"
PI = Decimal("3.14159265358979323846264338327950288419716939937510")
ANGLE = tau / 256
MATCHED = {64: 10, 32: 14, 24: 16, 16: 20, 8: 28}
PUBLISHED = "Vx Vy delta minusD S A D T B loss grad".split()


def check(ok, label):
    if not ok:
        raise ValueError(label)


def published(path):
    """Extract 11 decimal observables per window from the authenticated bytes."""
    for suffix, pin in (("b", GD_PLAN), ("c", HC_PLAN)):
        plan = RUNS / f"2026-12-27_walk_crossed8{suffix}_REGISTRATION.md"
        check(sha256(plan.read_bytes()).hexdigest() == pin, f"registration {suffix}")
    raw = Path(path).read_bytes()
    check(len(raw) == 9251 and sha256(raw).hexdigest() == GD_OUT, "GD stdout")
    lines = raw.decode("ascii").splitlines()
    rows = {}
    for i, line in enumerate(lines):
        if line.startswith("b="):
            b = int(line.split()[0][2:])
        elif line.startswith(" L="):
            n, scale = map(int, re.findall(r"\d+", line)[:2])
        elif line.startswith("  w="):
            w = int(line.split()[0][2:])
            values = re.findall(r"-?\d+\.\d+", line + "\n" + lines[i + 1])
            key = n, b, scale, w
            check(key not in rows and len(values) == len(PUBLISHED), f"bad row {key}")
            rows[key] = np.array(values, dtype=float)
    check(len(rows) == 25, "GD window count")
    return rows


def principal(k):
    """Integer phase counts in [-128,128). In particular +pi maps to -pi."""
    return (k + 128) % 256 - 128


def stream(out, counts, b):
    """Horizontal translation is a phase. A vertical link shifts k by +/-beta."""
    n = out.shape[-1]
    check(b * n % 256 == 0, "Fourier bin shift")
    shift = b * n // 256
    east = np.exp(-1j * ANGLE * counts)
    arrival = np.empty_like(out)
    arrival[2] = out[0] * east
    arrival[0] = out[2] * east.conj()
    arrival[3] = np.roll(out[1], (1, shift), axis=(0, 1))
    arrival[1] = np.roll(out[3], (-1, -shift), axis=(0, 1))
    return arrival


def launch(n, b, scale, disk=True):
    """Algebraic GD launch. The only optional change is omission of the disk mask."""
    y, x = np.indices((n, n)) - n // 2
    rho = x * x + y * y
    size = 10**6
    with localcontext() as ctx:
        ctx.prec, ctx.rounding = 60, ROUND_HALF_EVEN
        beta = 2 * PI * b / 256
        rate = beta * 2500 / scale**2
        table = [int((1 << 20) * (-rate * r).exp()) for r in range(int(rho.max()) + 1)]
        levels, sines = [], []
        for odd in (1, 3):
            u = odd * beta / 2
            c = sum(((-u) ** k / factorial(2 * k) for k in range(11)), Decimal(0))
            s = (1 - c * c).sqrt()
            levels.append(complex(round(size * c), round(size * s)))
            sines.append(s)
        slope = round(size * (beta / 2).sqrt() * sines[0] / sines[1])
    a = np.asarray(table)[rho]
    if disk:
        a[b * b * rho >= 128**2] = 0
    seed = a * np.exp(1j * ANGLE * principal(b * x * y // 2))
    state = np.zeros((4, n, n), dtype=complex)
    k = principal(np.arange(n) * (256 // n))
    for h, phase in zip((size * seed, slope * (x - 1j * y) * seed), levels, strict=True):
        # FFT using the column index differs from centred X by (-1)^bin.
        # Vertical shifts by b*n/256 bins can flip this sign. Centre first.
        mode = np.fft.fft(np.fft.ifftshift(h, axes=-1), axis=-1, norm="ortho")
        copied = np.broadcast_to(mode, state.shape)
        state += size * copied - phase * stream(copied, k, b)
    return state / np.linalg.norm(state)


def history(n, b, scale, steps, disk=True):
    """Measure P from successive state marginals and W from postcoin departures."""
    psi = launch(n, b, scale, disk)
    k = np.arange(n) * (256 // n)
    e = b // 8
    beta, eps = ANGLE * b, ANGLE * e
    ratio = 8 * sin(eps) / sin(beta)
    dy = np.array([0, 1, 0, -1])[:, None]
    records = []
    for t in range(steps):
        p = principal(k + e * t)
        q = principal(k + e * (t + 1))
        out = psi.sum(axis=0) / 2 - psi
        prob = (abs(out) ** 2).sum(axis=1)
        old = prob.sum(axis=0)
        psi = stream(out, p, b)
        new = (abs(psi) ** 2).sum(axis=(0, 1))
        check(max(abs(old.sum() - 1), abs(new.sum() - 1)) < 1e-11, "norm")

        # nwrap is signed. A southbound crossing through -pi subtracts a turn.
        nwrap = (p + e + b * dy + 128) // 256
        winding = 256 * np.sum(prob * nwrap) / e
        endpoint = (new @ q - old @ p) / e
        g = 1 - np.cos(ANGLE * p)
        g0, g1 = old @ g, new @ (1 - np.cos(ANGLE * q))
        s0, s1 = old @ np.sin(ANGLE * p), new @ np.sin(ANGLE * q)
        vx, vy = (prob[:2] - prob[2:]).sum(axis=1)
        delta = 1 + 8 * vy
        offset = 1 - ratio
        loss = ratio * g1
        grad = 8 * (prob[1] - prob[3]) @ g
        boundary = 8 * (s1 - s0) / sin(beta)
        time = -8 * (1 - cos(eps)) * s1 / sin(beta)
        link = 8 * (1 - cos(beta)) * ((prob[1] + prob[3]) @ np.sin(ANGLE * p)) / sin(beta)
        check(abs(delta - winding - endpoint) < 1e-10, "branch balance")
        check(abs(delta - offset - loss - grad - boundary - time - link) < 1e-10, "sine balance")
        records.append(
            dict(
                Vx=vx,
                Vy=vy,
                delta=delta,
                minusD=delta - boundary,
                S=offset,
                A=loss + grad,
                D=boundary,
                T=time,
                B=link,
                loss=loss,
                grad=grad,
                W=winding,
                P=endpoint,
                g=g0,
                dg=g1 - g0,
                tail=old[abs(p) >= 64].sum(),
            )
        )
    return records


def filtered(records, w):
    """Average over departure times starting at zero. Covariance includes time."""
    weights = np.convolve(np.convolve(np.ones(w), np.ones(w)), np.ones(4 * w))
    weights /= weights.sum()
    rows = records[: len(weights)]
    avg = {k: weights @ [r[k] for r in rows] for k in rows[0]}
    avg["g0"], avg["tail0"] = rows[0]["g"], rows[0]["tail"]
    avg["cov8"] = avg["grad"] - 8 * avg["Vy"] * avg["g"]
    split = (avg["delta"] - avg["S"]) * avg["g"] + avg["cov8"] + (1 - avg["S"]) * avg["dg"]
    check(abs(split - avg["A"]) < 1e-10, "conditional defect")
    return avg


def main(path):
    refs = published(path)
    print(f"XB-8b descriptive Fourier A audit GD_sha256={GD_OUT}")
    print("g=1-cos(p) tail=Pr(|p|>=pi/2) 0=launch cov8=8*Cov(d,g) dg=mean(g'-g)")
    fields = "delta W P A D g0 g tail0 tail cov8 dg".split()
    print("L b s% w " + " ".join(fields))
    peak = 0.0
    for n, b, scale in dict.fromkeys(key[:3] for key in refs):
        windows = [key[3] for key in refs if key[:3] == (n, b, scale)]
        data = history(n, b, scale, 6 * max(windows))
        for w in windows:
            row = filtered(data, w)
            key = n, b, scale, w
            err = np.max(np.abs(refs[key] - [row[k] for k in PUBLISHED]))
            check(err < 6e-9, f"published values {key} error {err}")
            peak = max(peak, err)
            print(*key, *(f"{row[k]:.8f}" for k in fields))
    print(f"agreement PASS windows={len(refs)} values={len(refs) * len(PUBLISHED)} max_abs={peak:.4e}")
    print("No disk mask, same floor on centred torus L=32 s%=100")
    print("b w delta W P A D")
    for b, w in MATCHED.items():
        row = filtered(history(32, b, 100, 6 * w, disk=False), w)
        print(b, w, *(f"{row[k]:.8f}" for k in fields[:5]))


def bands(path):
    """Optional retrospective frequency attribution using the HC predictor.

    The separate Fourier A propagation above does not depend on this code.
    Frequencies are relative to the nominal launch gap, not level assignments.
    """
    from experiments import walk_crossed8c as hc

    refs = published(path)
    hc.freeze()
    print("Descriptive XB-8b diagonal, s%=100. Central |omega|<2pi/w only.")
    print("D bands in |omega|/gap: [0,.5), [.5,.85), [.85,infinity). Remainder uses printed D.")
    print("L b w delta_DC delta_central D_low D_mid D_high D_remainder")
    for b in (64, 32, 16, 8):
        n = 256 // b
        nominal = (np.sqrt(3) - 1) * np.sqrt(b * ANGLE / 2)
        windows = [k[3] for k in refs if k[:3] == (n, b, 100)]
        a = hc.launch(n, b, 100)
        sums = np.zeros((len(windows), 5), complex)
        for x in range(n):
            block, probes = hc.operators(n, b, tau * x / n)
            gap, mat = hc.pairs(block, probes, a[:, :, x].ravel())
            for alias in (-1, 0, 1):
                omega = (gap + tau * alias) / 8
                use = abs(omega) < tau / min(windows)
                om = omega[use]
                co = sum(v[:, use] * np.exp(-1j * j * om) for j, v in enumerate(mat)) / 8
                for i, w in enumerate(windows):
                    inside = abs(om) < tau / w
                    f = om[inside]
                    val = co[:, inside] * (hc.box(w, f) ** 2 * hc.box(4 * w, f))
                    sums[i, 0] += val[0, abs(f) < 1e-9].sum()
                    sums[i, 1] += val[0].sum()
                    bins = np.searchsorted([0.5, 0.85], abs(f) / nominal, side="right")
                    for j in range(3):
                        sums[i, 2 + j] += val[2, bins == j].sum()
        check(np.max(np.abs(sums.imag)) < 1e-8, "band leakage")
        for w, line in zip(windows, sums.real, strict=True):
            residual = refs[n, b, 100, w][PUBLISHED.index("D")] - line[2:].sum()
            print(n, b, w, *(f"{v:.8f}" for v in (*line, residual)))


if __name__ == "__main__":
    if sys.argv[1:] and sys.argv[1] == "--bands":
        bands(sys.argv[2])
    else:
        main(sys.argv[1])
