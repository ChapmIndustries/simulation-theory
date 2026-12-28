"""XB-9. Prepare once per case, evolve both frames, measure the same mesh."""

from __future__ import annotations

import hashlib
import os
from pathlib import Path

import numpy as np

from simtheory.contracts.lattice_em import DIRS
from simtheory.contracts.walk_radiate import RULE, Radiator, curl, embedding, rot
from simtheory.contracts.walk_waves import require
from simtheory.experiment_workers import worker_pool
from simtheory.radiate_metrics import XB7, measure
from simtheory.walk_landau7 import angles, packet

PLAN = Path(__file__).resolve().parents[2] / "runs/2026-12-27_walk_radiate9_REGISTRATION.md"
PIN = "71bc666030de62f0afbf45a6c866a1917f9bd0aa47a9e4f65d7cdac8b17a381d"
SIZE, STOP = 96, 124


def freeze(path=PLAN):
    require(hashlib.sha256(path.read_bytes()).hexdigest() == PIN, "registration drift")


def launch(q):
    # Reuse only the pinned preparation. No trajectory, current or fitted period.
    raw = packet(q, angles(1, q))
    pad = (SIZE - q) // 2
    out = np.zeros((4, SIZE, SIZE, q // 2), dtype=object)
    out[:, pad : pad + q, pad : pad + q] = raw
    return out


def physical(v, den):
    """Round only copies for measurement, after exact integer cancellation."""
    co, _ = embedding(4 * v.shape[-1], 112)
    return np.asarray(v @ co, dtype=float) / float(den << 112)


def compare(q, law, left, right):
    require((left.t, left.d) == (right.t, right.d), "clock")
    require(np.array_equal(rot(left.psi, law.frame[None]), right.psi), "gauge spinor")
    grad = np.stack([np.roll(law.frame, -1, i) - law.frame for i in (1, 0)])
    require(np.array_equal((left.links + grad) % q, right.links), "gauge links")
    require(np.array_equal(curl(left.links) % q, curl(right.links) % q), "Wilson")
    for attr in ("rho", "beta", "e", "b", "a", "j", "k", "re", "field", "support", "total"):
        require(np.array_equal(getattr(left, attr), getattr(right, attr)), "gauge " + attr)


def probes(s, radius, first):
    n = s.b.shape[0] // 2
    faces, electric, current = [], [], []  # type: tuple[list, list, list]
    for i, (dx, dy) in enumerate(DIRS):
        y, x = n + dy * radius, n + dx * radius
        square = s.b[y - 1 : y + 1, x - 1 : x + 1]
        at = square.sum((0, 1))
        if s.t < max(2, radius - s.psi.shape[-1] + 1):
            require(not square.any(), "outside stencil cone")
        if first[i] < 0 and at.any():
            first[i] = s.t
        faces.append(at)
        for dest, edges in ((electric, s.e), (current, s.j)):
            dest.append((edges[0, y, x] + edges[0, y, x - 1], edges[1, y, x] + edges[1, y - 1, x]))
    return (
        physical(np.array(faces), 4 * s.d),
        physical(np.array(electric), 2 * s.d),
        physical(np.array(current), 2 * s.d),
    )


def account(s):
    return tuple(
        float(physical(a, den))
        for a, den in ((s.k, 4 * s.d), (s.re, 4 * s.d), (s.field, 4 * s.d * s.d), (s.support, 4 * s.d * s.d))
    )


def paired(case):
    freeze()
    q, on = case
    initial = launch(q)
    a, b = (Radiator(q, SIZE, g, on) for g in (0, 1))
    x, y = a.start(initial), b.start(initial)
    require(x.d == y.d, "launch norm")
    n0 = x.d
    k0 = x.k.copy()
    history, accounts = [], []
    yy, xx = np.indices((SIZE, SIZE)) - SIZE // 2
    cut = (xx == -SIZE // 2) | (yy == -SIZE // 2)
    first16, first24 = [-1] * 4, [-1] * 4
    first_link = -1
    seen = np.empty((STOP + 1, 3, SIZE, SIZE), float)
    digest = hashlib.sha256()
    for t in range(STOP + 1):
        if t:
            x, y = a.step(x), b.step(y)
        require(x.t == t and x.d == n0 * 4**t, "scale")
        compare(q, a, x, y)
        if not on:
            require(np.array_equal(x.k, k0 * 4**t) and np.array_equal(x.links, a.bias), "one-way")
        if first_link < 0 and not np.array_equal(x.links, a.bias):
            first_link = t
        seen[t, 0] = physical(x.rho, x.d)
        seen[t, 1:] = physical(x.e, x.d)
        rho = seen[t, 0] / 4
        inner = probes(x, 16, first16)[0]
        outer, ef, j = probes(x, 24, first24)
        history.append(((rho * (xx + 1j * yy)).sum(), rho[cut].sum(), inner, outer, ef, j))
        accounts.append(account(x))
        if folder := os.environ.get("XB9_PROGRESS"):
            (Path(folder) / f"q{q}-{int(on)}.tick").write_text(f"{t}\n", encoding="ascii")
        # Commit to the exact energy records, including genesis.
        for v in (x.k, x.re, x.field, x.support, x.total):
            digest.update((" ".join(map(str, v)) + "\n").encode("ascii"))
    require(bool(np.isfinite(seen).all() and np.isfinite(accounts).all()), "finite observations")
    result = measure(q, *map(np.asarray, zip(*history, strict=True)))
    result.update(
        first16=first16,
        first24=first24,
        first_link=first_link,
        ledger=digest.hexdigest(),
        norm=n0,
        accounts=np.array(accounts),
    )
    return result, seen


def status(flag):
    return "PASS" if flag else "FAIL"


def report(q, off, on):
    print(f"q={q} T_XB7={XB7[q][0]:.7f} target_f={1 / XB7[q][0]:.9f} N={off[0]['norm']}")
    for label, (row, _) in zip(("one-way", "ON"), (off, on), strict=True):
        print(f" {label} paired_slices=125 exact=PASS first_link={row['first_link']} ledger_sha256={row['ledger']}")
        print(
            "  orbit_f={orbit_f:.9f} radius={radius:.7f} turns={turns:.6f} max_step={max_step:.6f} seam={seam:.4e}".format(
                **row
            )
        )
        print(
            "  literal16={first16} literal24={first24} arrival16={arrival16} arrival24={arrival24} delay={delay}".format(
                **row
            )
        )
        print("  EyB_E={eyb_e:+.6e} ExB_N={exb_n:+.6e} EyB_W={eyb_w:+.6e} ExB_S={exb_s:+.6e}".format(**row))
        print("  corr_EW={corr_ew:.6f} corr_NS={corr_ns:.6f} rms_b={rms_b:.6e} rms_j={rms_j:.6e}".format(**row))
        print("  bin={bin} field_f={field_f:.9f}".format(**row) + f" rel={abs(row['field_f'] * XB7[q][0] - 1):.6f}")
        print(
            "  "
            + " ".join(
                key + "=" + status(row[key])
                for key in ("orbit", "timing", "outward", "opposite", "clean", "frequency", "radiation")
            )
        )
        for t in (0, 31, 62, 93, 124):
            k, r, h, s = row["accounts"][t]
            print(f"  t={t:3d} K={k:+.11f} 1-Re={1 - r:.11f} H_excess={h:+.11f} support={s:+.11f}")
    diff = abs(on[1] - off[1])
    first = on[0]["first_link"]
    returned = first > 0
    for label, series in (("rho", diff[:, 0]), ("E", diff[:, 1:])):
        peak = series.max(axis=(-2, -1)).reshape(STOP + 1, -1).max(1)
        which = np.flatnonzero(peak > 0)
        t = int(which[0]) if which.size else -1
        returned &= t > first and max(peak) > 1e-9
        print(f" first_{label}={t} max_delta_{label}={max(peak):.8e}")
    z, w = (r[0]["accounts"] for r in (off, on))
    delta = (w[-1] - w[0]) - (z[-1] - z[0])
    loss = delta[0] < -1e-9
    ok = returned and loss and all(r[0]["radiation"] and r[0]["orbit"] for r in (off, on))
    print(
        f" delta_K={delta[0]:+.11e} delta_excitation={-delta[1]:+.11e} return={status(returned)} damping={status(loss)} case={status(ok)}"
    )
    return ok


def run(*, pool_factory=worker_pool, trial=paired, summarize=report):
    """Run the four cases in registration order or replay a private cache."""
    freeze()
    print(
        f"XB-9 rule={RULE:#x} registration_sha256={PIN} L={SIZE} ticks={STOP} gauges=A,B bias_energy={2 * SIZE**2}",
        flush=True,
    )
    cases = [(q, on) for q in (32, 16) for on in (False, True)]
    with pool_factory(4) as pool:
        data = dict(zip(cases, pool.map(trial, cases), strict=True))
    rows = [summarize(q, data[q, False], data[q, True]) for q in (16, 32)]
    print(f"XB-9 conjunction={status(all(rows))} cases={sum(map(bool, rows))}/2 transitions={STOP * 8}")
