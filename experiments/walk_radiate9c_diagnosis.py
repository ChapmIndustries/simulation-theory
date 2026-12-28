"""IB. Post-verdict diagnostics only. Nothing here re-scores XB-9c."""

from hashlib import sha256
from pathlib import Path

import numpy as np

from simtheory import radiation_readout as rr
from simtheory.contracts.walk_radiate import curl, div
from simtheory.radiate_metrics import XB7
from simtheory.walk_landau7 import angles, packet

ROOT = Path(__file__).resolve().parents[1]
PIN = "35232089fc8cce5123ffa1343c3bf81529e55c809ae85fd9cee9d4c4b31081ff"
N, START, STOP = 384, 102, 180


def currents():
    """Departing ports on the full torus, as in tests/walk_radiate9c_crosscheck.py."""
    p = packet(16, angles(1, 16))
    a = p[..., 0].astype(float) + 1j * p[..., 4].astype(float)
    psi = np.zeros((4, N, N), complex)
    psi[:, 184:200, 184:200] = a / np.linalg.norm(a)
    phase = np.exp(2j * np.pi * ((np.arange(N) - N // 2) % 16) / 16)
    for _ in range(STOP):
        right, up, left, down = psi.sum(0) / 2 - psi
        j = np.stack((abs(right) ** 2 - np.roll(abs(left) ** 2, -1, 1), abs(up) ** 2 - np.roll(abs(down) ** 2, -1, 0)))
        psi = np.stack(
            (np.roll(left, -1, 1), phase.conj() * np.roll(down, -1, 0), np.roll(right, 1, 1), phase * np.roll(up, 1, 0))
        )
        if not abs(np.sum(abs(psi) ** 2) - 1) < 1e-11:
            raise ValueError("walk norm")
        yield 4 * j


def beat_parts(u, v, ticks, period):
    """Resolve the signed dot product into DC, cycle, finite-window and residual parts."""
    theta = 2 * np.pi * ticks / period
    x = np.column_stack((np.ones_like(theta), np.cos(theta), np.sin(theta)))
    inv = np.linalg.pinv(x)
    a, b = inv @ u, inv @ v
    ideal = np.diag([len(ticks), len(ticks) / 2, len(ticks) / 2])
    dc, c, s = np.sum((ideal @ a) * b, axis=1)
    leakage = np.sum(((x.T @ x - ideal) @ a) * b)
    rest = np.sum((u - x @ a) * (v - x @ b))
    return np.array([dc, c + s, leakage, rest])


def storage(e, et, b, ann, weight):
    p = e - et
    return np.array(
        [
            np.sum(weight * et**2) / 2,
            2 * np.sum(ann * b**2),
            -np.sum(ann * b * curl(et)) / 2,
            np.sum(weight * p**2) / 2,
            np.sum(weight * p * et),
            np.sum(weight * e**2) / 2 + np.sum(ann * b * (2 * b - curl(e) / 2)),
        ]
    )


def show(label, numbers):
    print(label, " ".join(f"{z:+.13e}" for z in numbers))


def run():
    if sha256((ROOT / "runs/2026-12-27_walk_radiate9c_REGISTRATION.md").read_bytes()).hexdigest() != PIN:
        raise ValueError("XB-9c pin")
    print("DIAGNOSTIC ONLY  XB-9c q=4 L=384 t=102..180  full unprojected evolution")
    squares = [rr.Square(N, r) for r in (22, 30)]
    masks = [s.mask() for s in squares]
    ann = masks[1] - masks[0]
    weights = np.array([rr.edge_weights(mask) for mask in masks])
    w = weights[1] - weights[0]
    ix = w > 0
    root = np.sqrt(w[ix])
    e = np.zeros_like(w)
    previous = e
    b = np.zeros_like(ann)
    records, stores, products = [], [], []
    worst = 0.0
    for t, j in enumerate(currents(), 1):
        new, new_b = rr.advance(e, b, j)
        if t >= START - 1:
            trans, long, mean, _ = rr.project(new)
            worst = max(worst, rr.peak(new - trans - long - mean, div(trans), curl(long)))
            stores.append(storage(new, trans, new_b, ann, w))
        if t >= START:
            jt, jl, j0, phi = rr.project(j)
            m = (new + e) / 2
            mt = (trans + previous) / 2
            wm = w * mt
            a, sub, hum, total = (np.sum(wm * v) for v in (j, -jl, -j0, jt))
            direct, absolute = np.sum(w * m * j), np.sum(abs(wm * j))
            # Discrete summation by parts on each contour, dropping the
            # circulation-free interior only via the explicit support mask.
            bd = []
            for alpha in weights:
                boundary = (alpha[0] != np.roll(alpha[0], 1, 1)) | (alpha[1] != np.roll(alpha[1], 1, 0))
                bd.append(np.sum((phi * div(alpha * mt))[boundary]))

            def flux(field, mag):
                return np.array([s.sides(field, mag).sum() for s in squares])

            ft = flux(mt, new_b)
            fp = flux(m - mt, new_b)
            fraw = flux(m, new_b)
            # Wrong staggerings below are diagnostics, never alternative scores.
            fend, flate = flux(trans, new_b), flux(mt, b)
            diff = stores[-1] - stores[-2]
            worst = max(
                worst,
                rr.peak(
                    j - jt - jl - j0,
                    ft + fp - fraw,
                    sub - bd[1] + bd[0],
                    a + sub + hum - total,
                    diff[:5].sum() - diff[5],
                    ft[0] - ft[1] - diff[:3].sum() - total,
                    fraw[0] - fraw[1] - diff[5] - direct,
                ),
            )
            records.append([a, sub, hum, total, absolute, direct, *bd, *ft, *fp, *fraw, *fend, *flate])
            products.append([root * v[ix] for v in (mt, jt, -jl)])
        e, b = new, new_b
        if t >= START - 1:
            previous = trans

    data = np.array(records)
    h = np.array(stores)
    ht = h[:, :3].sum(axis=1)
    print("storage columns electric_T magnetic stagger P^2/2 T.P full")
    for label, row in zip(
        ["101", "180", "delta", "min", "max"], [h[0], h[-1], h[-1] - h[0], h.min(0), h.max(0)], strict=True
    ):
        show(label, row)
    show("HT101 HT180 HTmin HTmax max_abs_excursion", [ht[0], ht[-1], min(ht), max(ht), rr.peak(ht - ht[0])])
    # Trapezoidal time average across the observed interval.
    avg = ((h[1:] + h[:-1]) / 2).mean(0)
    show("mean(E_T, B, stagger), (B-E_T)/mean_HT", [*avg[:3], (avg[1] - avg[0]) / avg[:3].sum()])
    line = data.sum(0)
    show("MT.J -MT.JL -MT.J0 WT abs_edge_MT.J M.J", line[:6])
    show("phi_boundary22 phi_boundary30 outer-inner", [*line[6:8], line[7] - line[6]])
    for i, label in enumerate(["T", "P", "full", "wrong_end_E", "wrong_old_b"]):
        p, q = line[8 + 2 * i : 10 + 2 * i]
        res = p - q - (ht[-1] - ht[0]) - line[3]
        show(
            label + " I22 I30 gap" + (" T_residual" if i not in (1, 2) else ""),
            [p, q, p - q] + ([res] if i not in (1, 2) else []),
        )
    cap = line[8] / len(data)
    show(
        "cap abs_excess excess_percent D/cap |WT|/cap |JLterm|/cap",
        [
            cap,
            abs(line[3]) - cap,
            100 * (abs(line[3]) / cap - 1),
            (ht[-1] - ht[0]) / cap,
            abs(line[3]) / cap,
            abs(line[1]) / cap,
        ],
    )
    show(
        "M.J+delta(P^2/2+T.P) minus_G(P) reconstructed_WT",
        [
            line[5] + (h[-1, 3:5] - h[0, 3:5]).sum(),
            line[11] - line[10],
            line[5] + (h[-1, 3:5] - h[0, 3:5]).sum() - line[10] + line[11],
        ],
    )
    print("subwindows WT D gap I22/count |WT|/(I22/count)")
    for lo, hi in [(102, 121), (122, 140), (141, 160), (161, 180), (102, 180), (103, 180), (102, 179), (103, 179)]:
        block = data[lo - START : hi - START + 1].sum(0)
        tick = block[8] / (hi - lo + 1)
        show(
            f"{lo}..{hi}",
            [block[3], ht[hi - START + 1] - ht[lo - START], block[8] - block[9], tick, abs(block[3]) / tick],
        )
    print("LS on fixed XB-7 P=19.7378021  DC beat finite_phase residual sum")
    mt, jt, neg_jl = np.array(products).transpose(1, 0, 2)
    for label, v, target in [("J_T", jt, line[3]), ("-J_L", neg_jl, line[1])]:
        parts = beat_parts(mt, v, np.arange(START, STOP + 1), XB7[16][0])
        show(label, [*parts, parts.sum()])
        worst = max(worst, abs(parts.sum() - target))
    print(f"max_audit_error={worst:.3e}")
    if not (np.isfinite(data).all() and np.isfinite(h).all() and worst < 1e-10):
        raise ValueError("diagnostic audit")


if __name__ == "__main__":
    with np.errstate(invalid="raise", divide="raise", over="raise"):
        run()
