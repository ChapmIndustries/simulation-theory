"""XB-9g. Integer time-domain receiver. Only detector outputs are rounded."""

import ctypes
import math
import sys
from fractions import Fraction as Q
from hashlib import sha256

import numpy as np

from simtheory import far_field as ff
from simtheory import far_spectrum as sp
from simtheory import local_radiation as lr
from simtheory.contracts.walk_radiate import curl, div, dual
from simtheory.local_radiation import core, require


def controls():
    static, peak, longitudinal = ff.controls()
    require(min(static, peak, longitudinal) > 0, "vacuous control")
    b = np.zeros((16, 16), dtype=object)
    e = np.zeros((2, 16, 16), dtype=object)
    x, y = ff.fixed_step(e, b)
    require(not x.any() and not y.any() and not any(lr.sides(x, y, 4)), "cold control")
    print("static H, peak, longitudinal H, cold H", static, peak, longitudinal, 0)


def drive(rows, d, cuts):
    """Keep all sites during source work. End with b_n and b_(n+1)."""
    n = len(rows)
    h = rows[0].shape[-1] // 2
    width = max(h + n + 4, max(cuts)+3)
    require(0 < n and type(d) is int and d > 0 and width < sp.HALF, "drive shape")
    u = np.zeros_like(rows[0])
    rho = np.zeros_like(u[0])
    b = np.zeros((2*width, 2*width), dtype=object)
    e = np.zeros((2, *b.shape), dtype=object)
    a = b.copy()
    before = 0
    # For the registered sources each K_t lies within t+8 of the centre.
    # This also bounds support after every intervening unit-speed step.
    for t, j in enumerate(rows, 1):
        ff.local_current(j, h, min(cuts))
        require(sp.fs.inside(j, min(t+8, h-3)), "source cone")
        u += j
        charge = -div(u)
        require(not (charge-rho+div(j)).any(), "continuity")
        rho = charge
        current = ff.place(4**t * j, width)
        ne, nb = lr.update(e, b, current)
        a = 4*a + nb
        lr.collar(ne, nb)
        require(np.array_equal(ne, dual(a)-ff.place(4**t*u, width)), "E reconstruction")
        require(np.array_equal(div(ne), ff.place(4**t*charge, width)) and nb.sum() == 0, "Gauss and B")
        after = lr.total(ne, nb)
        step = 2 * (core(4*e+ne, h).ravel() @ core(current, h).ravel())
        require(after - 16*before == -step, "drive work")
        e, b, before = ne, nb, after
    newer = 4*b - curl(e)
    require(sp.fs.inside(b, n+9) and sp.fs.inside(newer, n+10), "drive support")
    require(n+11 < min(cuts), "early detectors")
    # The detector lines are exactly cold through n+1. The next b step
    # is homogeneous because J_(n+1)=0, even when U_n is nonzero.
    return b, newer, Q(before, 4*(d*4**n)**2)


def kernel(path):
    require(sys.byteorder == "little", "little-endian limbs needed")
    f = ctypes.CDLL(str(path.resolve())).ld_step
    f.argtypes = [ctypes.c_void_p, ctypes.c_void_p] + [ctypes.c_int]*6
    f.restype = ctypes.c_int
    return f


def put(grid, values, active):
    n = len(values)//2
    center = len(grid)//2
    require(center > n, "initial halo")
    buf = b"".join(int(v).to_bytes(active*8, "little", signed=True) for v in values.flat)
    grid[center-n:center+n, center-n:center+n, :active] = np.frombuffer(
        buf, dtype=np.uint64).reshape(2*n, 2*n, active)


def extend(grid, half, active):
    center = len(grid)//2
    v = grid[center-half:center+half, center-half:center+half]
    v[:, :, active] = -(v[:, :, active-1] >> 63)


def read_lines(grid, r, active):
    k = len(grid)//2
    lo, hi = k-r, k+r
    require(0 < lo < hi < len(grid), "read halo")
    lines = np.stack([grid[lo:hi, i, :active] if axis == 0 else grid[i, lo:hi, :active]
                      for axis, pair in ((0, (hi-1, hi)), (1, (hi-1, hi)),
                                         (0, (lo, lo-1)), (1, (lo, lo-1)))
                      for i in pair])
    raw = memoryview(lines.tobytes()).cast("B")
    size = active*8
    return np.fromiter((int.from_bytes(raw[i:i+size], "little", signed=True)
                        for i in range(0, len(raw), size)), dtype=object).reshape(4, 2, 2*r)


def edge_fields(previous, lines):
    """9f boundary before the edge dot product. Returns A, M, B at D_t."""
    current = 4*previous + lines
    m = current[:, 0] - current[:, 1] + 4*(previous[:, 0] - previous[:, 1])
    b = lines[:, 0] + lines[:, 1]
    return current, m, b


def run(rows, d, cuts, end, lib, progress=False):
    n = len(rows)
    old, now, energy = drive(rows, d, cuts)
    final = max(cuts)+2
    require(0 < energy and end > n+1, "coast input")
    # b^2 <= 2H. A time-independent bound in numerator units at t=0.
    bound = 1+math.isqrt(math.ceil(2*energy*d*d))

    def width(t):
        return max(2, (bound.bit_length()+2*t+1+63)//64)

    def limits(t):
        # Forward support at n+1 is bounded in L1 by 2(n+10).
        # The L1 backward cone contains all square edges and one halo.
        outer = min(t+11, final+end-t)
        inner = min(n+20+t, 2*final+end-t)
        return outer, inner

    center = max(max(limits(t)[0] for t in range(n+1, end+1)), n+12) + 2
    limbs = width(end)
    shape = (2*center, 2*center, limbs)
    older, latest = np.zeros(shape, dtype=np.uint64), np.zeros(shape, dtype=np.uint64)
    active = width(n+1)
    put(older, core(old, n+11), active)
    put(latest, core(now, n+11), active)
    del old, now
    accum = {r: np.zeros((4, 2, 2*r), dtype=object) for r in cuts}
    traces = {r: np.zeros((end, 2, 4, 2*r)) for r in cuts}
    totals = {r: 0 for r in cuts}
    stop = min(768, end)
    function = kernel(lib)
    if progress:
        print("coast", n+1, shape, "release", float(energy), "bound_bits", bound.bit_length())
    for t in range(n+2, end+1):
        outer, inner = limits(t)
        if active < width(t):
            for grid in (older, latest):
                extend(grid, outer+1, active)
            active += 1
        rc = function(older.ctypes.data, latest.ctypes.data, len(older), limbs, center, outer, inner, active)
        require(rc == 0, f"integer kernel t={t} code={rc}")
        older, latest = latest, older
        scale = d << (2*t)
        for r in cuts:
            if t+11 < r:
                continue
            lines = read_lines(latest, r, active)
            accum[r], m, b = edge_fields(accum[r], lines)
            traces[r][t-1] = np.stack((m, b)) / scale
            if t <= stop:
                totals[r] = 16*totals[r] + m.ravel() @ b.ravel()
        if progress and (t % 256 == 0 or t == end):
            print("t", t, "active", active, "outer", outer, "inner", inner, flush=True)
    fluence = np.array([float(Q(totals[r], 4*(d << (2*stop))**2)) for r in cuts])
    return traces, fluence


def measure(key, source, lib, prediction, digest, output):
    sp.freeze()
    require(sha256(prediction.read_bytes()).hexdigest() == digest, "forecast changed")
    print("source", key, "registration", sp.PIN, "prediction", digest, flush=True)
    if key == "P":
        controls()
    rows, d = sp.basis(key, source)
    traces, fluence = run(rows, d, sp.CUTS, sp.END, lib, progress=True)
    print("fluence to 768", sp.vec(fluence))
    with output.open("xb") as f:
        np.savez(f, key=np.array(key), pin=np.array(sp.PIN), digest=np.array(digest),
                 fluence=fluence, **{str(k): v for k, v in traces.items()})
    print("observation sha256", sha256(output.read_bytes()).hexdigest())
