"""XB-9 registered diagnostics. These measurements never drive a transition."""

import math

import numpy as np

XB7 = {16: (19.7378021, 1.226071), 32: (27.6335999, 1.726918)}
LATE, FFT = 57, 8192


def _record(values, shape, dtype=float):
    a = np.asarray(values)
    if a.shape != (125, *shape) or (dtype is float and np.iscomplexobj(a)):
        raise ValueError("expected 125 matching samples")
    a = a.astype(dtype, copy=False)
    if not np.isfinite(a).all():
        raise ValueError("nonfinite observation")
    return a


def _orbit(c, seams, period, reference):
    design = np.column_stack((c[:-1], np.ones(124)))
    (u, v), _, rank, _ = np.linalg.lstsq(design, c[1:], rcond=None)
    valid = rank == 2 and u != 1
    rel = c - v / (1 - u) if valid else np.zeros_like(c)
    steps = np.angle(rel[1:] * rel[:-1].conj())
    f = float(abs(np.angle(u)) / math.tau)
    radius = float(np.mean(abs(rel)))
    turns = float(steps.sum() / math.tau)
    step = float(max(abs(steps)))
    seam = float(max(seams))
    ok = (
        valid
        and np.all(rel != 0)
        and abs(f * period - 1) <= 0.08
        and abs(radius / reference - 1) <= 0.25
        and abs(turns) >= 3
        and step < math.pi / 2
        and seam < 0.01
    )
    return dict(orbit_f=f, radius=radius, turns=turns, max_step=step, seam=seam, orbit=bool(ok))


def _arrival(b):
    """Return the first tick of the first sustained crossing, or -1 for none."""
    amplitude = np.sqrt(np.mean(b * b, axis=1))
    rms = float(np.sqrt(np.mean(b[LATE:] ** 2)))
    above = amplitude >= rms / 4
    hits = np.flatnonzero(above[:-1] & above[1:])
    return (int(hits[0]) if rms and hits.size else -1), rms


def _correlation(x, y):
    # Inputs already have zero mean. A constant record cannot pass.
    if np.ptp(x) == 0 or np.ptp(y) == 0:
        return 0.0
    den = np.linalg.norm(x) * np.linalg.norm(y)
    return float((x @ y) / den) if den else 0.0


def measure(q, centers, seams, inner, outer, electric, current):
    """Sample order is t=0..124, then E,N,W,S, then x,y for the two link records."""
    if type(q) is not int or q not in XB7:
        raise ValueError("unregistered flux")
    period, radius = XB7[q]
    c, seam = _record(centers, (), complex), _record(seams, ())
    a, b = _record(inner, (4,)), _record(outer, (4,))
    e, j = _record(electric, (4, 2)), _record(current, (4, 2))
    with np.errstate(over="raise", invalid="raise", divide="raise"):
        result = _orbit(c, seam, period, radius)
        t16, _ = _arrival(a)
        t24, rms_b = _arrival(b)
        delay = t24 - t16
        timing = 24 <= t16 <= 40 and 40 <= t24 <= 56 and 8 <= delay <= 24
        rms_j = float(np.sqrt(np.mean(np.sum(j[LATE:] ** 2, axis=2))))
        clean = rms_b > 1e-7 and rms_j < 0.01 * rms_b

        # b_t is half a tick earlier than E_t. Use raw products before demeaning.
        mid = (e[LATE:] + e[LATE - 1 : -1]) / 2
        products = np.mean(mid[:, range(4), (1, 0, 1, 0)] * b[LATE:], axis=0)
        east, north, west, south = map(float, products)
        outward = east > 0 and north < 0 and west < 0 and south > 0
        ac = b[LATE:] - b[LATE:].mean(axis=0)
        ew = _correlation(ac[:, 0], ac[:, 2])
        ns = _correlation(ac[:, 1], ac[:, 3])
        opposite = ew < -0.5 and ns < -0.5
        spectrum = np.fft.rfft(ac * np.hanning(len(ac))[:, None], n=FFT, axis=0)
        power = np.sum(abs(spectrum) ** 2, axis=1)
        peak = 1 + int(np.argmax(power[1:]))
        f = peak / FFT
        frequency = abs(f * period - 1) <= 0.08
        result.update(
            arrival16=t16,
            arrival24=t24,
            delay=delay,
            timing=timing,
            eyb_e=east,
            exb_n=north,
            eyb_w=west,
            exb_s=south,
            outward=outward,
            corr_ew=ew,
            corr_ns=ns,
            opposite=opposite,
            rms_b=rms_b,
            rms_j=rms_j,
            clean=clean,
            bin=peak,
            field_f=f,
            frequency=frequency,
            radiation=timing and outward and opposite and clean and frequency,
        )
    if not np.isfinite(power).all() or not all(map(math.isfinite, result.values())):
        raise ValueError("nonfinite diagnostic")
    return result
