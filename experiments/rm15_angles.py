"""Post-registration angular stress test, no new fit. Energies on frozen RM-13 tracks."""

from __future__ import annotations
from collections.abc import Callable
from hashlib import sha256
from math import ceil, cos, degrees, radians, sin
from pathlib import Path

from simtheory.rm11_paths_core import FAR, Energy, Patch, _bound, _lerp, _mesh, _species
from simtheory.contracts import reactive_bend as b
from simtheory.contracts import reactive_md as md
from simtheory.contracts.reactive_md import TRANSFER
from simtheory.rm10_minima import Graph, Point, _edges, _shift

OH, HH, O2, HOO, HOOH = 0.96966, 0.74144, 1.20752, 1.331, 1.4518


def xyz(x: float, y: float = 0.0, z: float = 0.0) -> b.Vector:
    m = 8 * b.Q
    return m + round(b.Q * x), m + round(b.Q * y), m + round(b.Q * z)


def patch(ch: int, tilt: int) -> Patch:
    a = radians(104.5)
    theta = radians(104.5 + tilt)
    phi = radians(tilt)

    def hydrogen(x: float, y: float) -> Graph:
        # Channel 1 turns the OH spectator, 2 and 5 bend the O-H-H axis.
        angle = 0.0 if ch == 1 else phi
        pts = [xyz(0), xyz(y), xyz(y + x * cos(angle), 0, x * sin(angle))]
        if ch == 1:
            pts.append(xyz(OH * cos(theta), OH * sin(theta)))
        if ch == 5:
            arm = _lerp(O2, HOO, _bound(y, OH))
            pts.append(xyz(arm * cos(a), arm * sin(a)))
        return b.neighbours(16 * b.Q, tuple(pts))

    def exchange(x: float, y: float) -> Graph:
        # Rotate the acceptor OH. Keep the donor's equilibrium HOO angle.
        arm = _lerp(O2, HOO, _bound(x, OH))
        pts = (
            xyz(arm * cos(a), arm * sin(a)),
            xyz(0),
            xyz(x),
            xyz(x + y),
            xyz(x + y - OH * cos(theta), 0, OH * sin(theta)),
        )
        return b.neighbours(16 * b.Q, pts)

    if ch in (3, 7):
        return Patch("HOO", (FAR, O2), (OH, HOO), lambda x, y: _edges((x, y, 104.5 + tilt), 1))
    if ch == 4:
        return Patch("HOOH", (FAR, HOO), (OH, HOOH), lambda x, y: _edges((OH, y, x, 104.5, 104.5 + tilt, 113.7), 1))
    if ch == 6:
        return Patch("OOHOH", (OH, FAR), (FAR, OH), exchange)
    if ch == 5:
        return Patch("OHHO", (FAR, OH), (HH, FAR), hydrogen)
    return Patch("OHHH" if ch == 1 else "OHH", (HH, FAR), (FAR, OH), hydrogen)


def main() -> None:
    force = TRANSFER.potential
    dest = Path("runs/2026-12-29_rm15_angles.tsv")
    with dest.open("w") as out:
        print("ch", "delta_deg", "start_shift", "crest", "min", "exit", "end", sep="\t", file=out)
        for ch in range(1, 8):
            p = patch(ch, 0)
            sp = _species(p.elements)
            route, _ = _mesh(p, force, 0.02)
            ref = route[0][1]
            pts = [q for q, _ in route[::6]] + [p.end]
            if ch in (3, 4):
                pts.extend((OH, _lerp(p.end[1], FAR, k / 200)) for k in range(1, 201))
            for tilt in (0, 20, 40, 60, 80, 90) if ch in (2, 5) else (-40, -20, 0, 20, 40, 60):
                graph = patch(ch, tilt).graph
                profile = [(force(sp, graph(x, y)) - ref) / b.U for x, y in pts]
                low = min(profile)
                metrics = [profile[0], max(profile), low, max(profile[profile.index(low) :]) - low, profile[-1]]
                if tilt == 0:
                    assert abs(metrics[1] - (0.244182, 0.590112, 0.706, 0.0, 0.15795, 0.0, 0.0)[ch - 1]) < 0.002
                print(ch, tilt, *(f"{v:.7f}" for v in metrics), sep="\t", file=out)
    print(dest, "42 fixed-path perturbations")


# RM-17. Independent targets and charts, no imports of fitted coefficients.
# Proposal geometry and linear algebra are off-ledger. Differences use integer
# potentials after rounding positions through the normal neighbour finder.
_TARGETS = {
    1: ("HOHH", (0.829, 1.329, 0.968, 97.1, 162.8, 0.0), 0.243706),
    2: ("OHH", (0.890076, 1.217637, 0.0, 0.0), 0.591),
    4: ("HOOH", (OH, HOOH, OH, 104.5, 104.5, 113.7), -3.736),
}
_Eval = Callable[[Point], int]


def _chart(ch: int, q: Point) -> Graph:
    """Å, degrees. For HOOH use chain order from rm10_minima."""
    if ch == 4:
        return _edges(q, 1)
    x, y, *rest = q
    if ch == 1:
        # x = H'H'', y = OH'. The two outer H are cis for torsion 0.
        r, hoh, ohh, twist = rest
        return _edges((r, y, x, hoh, ohh, twist), 1)
    # Linear O-H'-H'': retain both independent transverse bends at 0.
    a, t = map(radians, rest)
    far = xyz(y + x * cos(a) * cos(t), x * sin(a) * cos(t), x * sin(t))
    return b.neighbours(16 * b.Q, (xyz(0), xyz(y), far))


def _chart_energy(ch: int, force: Energy) -> tuple[_Eval, int]:
    sp = _species(_TARGETS[ch][0])

    def evaluate(q: Point) -> int:
        return force(sp, _chart(ch, q))

    def isolated(labels: str, q: Point) -> int:
        return force(_species(labels), _edges(q, 1))

    if ch == 4:
        return evaluate, isolated("HOO", (OH, HOO, 104.5))
    return evaluate, isolated("HH", (HH,)) + (isolated("OH", (OH,)) if ch == 1 else 0)


def _csv(v: Point) -> str:
    return ",".join(f"{x:.9g}" for x in v)


def _stationary(ch: int, law: int, force: Energy, h: float) -> str:
    """Full symmetric central Hessian in Å, radians, including all mixed entries.

    Its inertia is the local check. These eigenvalues are coordinate dependent,
    not mass-weighted frequencies. HOOH uses the symmetric curvature estimate
    at the one-sided Morse occupancy join. Check its two sides separately.
    """
    import numpy as np

    labels, q, target = _TARGETS[ch]
    n = len(labels) - 1
    e, ref = _chart_energy(ch, force)
    center = e(q)
    grad: list[float] = []
    matrix = np.zeros((len(q), len(q)))
    steps = [h if i < n else degrees(h) for i in range(len(q))]
    for i, u in enumerate(steps):
        lo, hi = _shift(q, i, -u), _shift(q, i, u)
        vm, vp = e(lo), e(hi)
        if ch == 4:
            assert min(vm, vp) > center
        grad.append((vp - vm) / (2 * h * b.U))
        matrix[i, i] = (vp + vm - 2 * center) / (h * h * b.U)
        for j, v in enumerate(steps[:i]):
            d = e(_shift(hi, j, v)) - e(_shift(hi, j, -v)) - e(_shift(lo, j, v)) + e(_shift(lo, j, -v))
            matrix[i, j] = matrix[j, i] = d / (4 * h * h * b.U)
    eigen = np.linalg.eigvalsh(matrix)
    index = int((eigen < -1e-6).sum())
    height = (center - ref) / b.U
    drift = "-"
    if law == 10:
        # One Newton displacement from the target as a local error diagnostic.
        assert index == int(ch != 4) and min(abs(eigen)) > 1e-6
        shift = -np.linalg.solve(matrix, grad)
        correction = tuple(float(v) if i < n else degrees(v) for i, v in enumerate(shift))
        drift = _csv(correction)
        assert abs(height - target) < 0.001
        assert all(abs(d) < (0.001 if i < n else 0.1) for i, d in enumerate(correction))
    return "\t".join((str(ch), str(law), _csv(q), str(h), f"{height:.9f}", _csv(tuple(grad)),
                      _csv(tuple(eigen)), str(index), drift))


def _guided(ch: int) -> list[Point]:
    """Piecewise-linear path through the target in the stated chart.

    Approach from separated reactants at x = HH. Follow the local quadratic
    valley u = -g*v through the saddle to y = OH. Continue at y = OH until
    separated, relaxing the OH spectator and turning to the water angle.
    """
    x, y, *rest = _TARGETS[ch][1]
    g = 0.48 if ch == 1 else 0.60
    start = (OH, 97.1, 162.8, 0.0) if ch == 1 else (0.0, 0.0)
    end = (OH, 104.5, 180.0, 0.0) if ch == 1 else (0.0, 0.0)
    return [(HH, FAR, *start), (HH, y + (x - HH) / g, *rest), (x, y, *rest),
            (x + g * (y - OH), OH, *rest), (1.4, OH, *end), (FAR, OH, *end)]


def _sample(knots: list[Point]) -> list[Point]:
    points = [knots[0]]
    for a, c in zip(knots, knots[1:]):
        count = ceil(2000 * max(abs(x - y) for x, y in zip(a[:3], c[:3])))
        points.extend(tuple(_lerp(x, y, k / count) for x, y in zip(a, c)) for k in range(1, count + 1))
    return points


def _through(ch: int, law: int, force: Energy, old_peak: Point) -> str:
    energy, ref = _chart_energy(ch, force)
    knots = _guided(ch)
    points = _sample(knots)
    values = [energy(p) for p in points]
    at = values.index(max(values))
    peak = points[at]
    if ch == 1:
        final = force(_species("HOH"), _edges((OH, OH, 104.5), 1))
    else:
        final = force(_species("OH"), _edges((OH,), 1))
    assert max(abs(values[0] - ref), abs(values[-1] - final)) * 10**6 < b.U
    if law == 10:
        assert peak == _TARGETS[ch][1]
    dx = (energy(_shift(old_peak, 0, 0.0001)) - energy(_shift(old_peak, 0, -0.0001))) / (0.0002 * b.U)
    digest = sha256()
    for q, v in zip(points, values):
        digest.update((" ".join(x.hex() for x in q) + f" {v}\n").encode())
    return "\t".join((str(ch), str(law), str(len(points)), ";".join(map(_csv, knots)), _csv(peak),
                      f"{(values[at]-ref)/b.U:.9f}", f"{(values[-1]-ref)/b.U:.9f}", _csv(old_peak),
                      f"{(energy(old_peak)-ref)/b.U:.9f}", f"{dx:.9f}", digest.hexdigest()))


def _peroxide(law: int, force: Energy, frozen: list[tuple[float, float]]) -> list[str]:
    """Same angular perturbations as RM-15. Frozen OH lengths during fission.

    Repeat the frozen minimum-crest route and sample a direct interpolation,
    which starts stretching OO before the incoming H interacts. Two extra
    direct cuts with non-equilibrium OH lengths probe the coupling.
    dE/dOO is evaluated at 1.4518 Å. Negative means outward force.
    """
    e, ref = _chart_energy(4, force)
    rows: list[str] = []
    for tilt, r in [(k, OH) for k in (-40, -20, 0, 20, 40, 60)] + [(0, 0.84), (0, 1.15)]:
        def point(x: float, oo: float, angle: float = 104.5 + tilt) -> Point:
            return OH, oo, x, 104.5, angle, 113.7

        start, middle, end = point(FAR, HOO), point(r, HOOH), point(r, FAR)
        entry = [e(q) for q in _sample([start, middle])]
        leave = [e(q) for q in _sample([middle, end])]
        slope = (e(point(r, HOOH + 0.0001)) - e(point(r, HOOH - 0.0001))) / (0.0002 * b.U)
        assert abs(entry[0] - ref) * 10**6 < b.U and entry[-1] == leave[0]
        pair = sum(force(_species("OH"), _edges((u,), 1)) for u in (OH, r))
        assert abs(leave[-1] - pair) * 10**6 < b.U
        fixed = "-"
        if r == OH:
            fixed_peak = max(e(point(x, y)) for x, y in frozen) - ref
            fixed = f"{fixed_peak / b.U:.9f}"
            if law == 9:
                assert abs(fixed_peak) * 10**6 < b.U
        metrics = [max(entry) - ref, entry[-1] - ref, max(leave) - leave[0], leave[-1] - ref]
        rows.append("\t".join((str(law), str(tilt), f"{r:.5f}", fixed, *(f"{v/b.U:.9f}" for v in metrics), f"{slope:.9f}")))
    return rows


def rm17() -> None:
    """Generate off-ledger RM-17 geometry diagnostics. No dynamical runs."""
    stat = ["ch\tlaw\ttarget_A_deg\th_A_rad\tdE_eV\tgrad_eV_A_rad\teig_eV_A_rad\tindex\tnewton_A_deg"]
    path = ["ch\tlaw\tn\tknots_A_deg\tpeak_A_deg\tcrest_eV\tend_eV\told_boundary_A_deg\tboundary_eV\tdEdx_eV_A\tsha256"]
    cuts = ["law\ttilt_deg\tOH_A\tRM15_entry_eV\tstraight_entry_eV\tat_1.4518_eV\tfission_rise_eV\tend_eV\tdEdOO_eV_A"]
    peroxide = patch(4, 0)
    route, _ = _mesh(peroxide, TRANSFER.potential, 0.02)
    frozen = [q for q, _ in route[::6]] + [peroxide.end]
    for ch in (1, 2, 4):
        for law, force in ((9, TRANSFER.potential), (10, md.TRANSFER_SADDLE.potential)):
            stat.extend(_stationary(ch, law, force, h) for h in (0.0002, 0.0001))
            if ch == 4:
                cuts.extend(_peroxide(law, force, frozen))
            else:
                old, _ = _chart_energy(ch, TRANSFER.potential)
                rest = (OH, 104.5, 180.0, 0.0) if ch == 1 else (0.0, 0.0)
                boundary = _sample([(HH, FAR, *rest), (HH, OH, *rest)])
                path.append(_through(ch, law, force, max(boundary, key=old)))
    for suffix, rows in (("", stat), ("_paths", path), ("_peroxide", cuts)):
        dest = Path(f"runs/2026-12-30_rm17_geometry{suffix}.tsv")
        dest.write_text("\n".join(rows) + "\n", encoding="ascii")
        print(dest, len(rows) - 1, "rows")


def flow() -> None:
    """Off-ledger local force cuts and exact endpoints for v0.11."""
    header = "law\ttilt_deg\tOH_A\tRM15_entry_eV\tstraight_entry_eV\tat_1.4518_eV\tfission_rise_eV\tend_eV\tdEdOO_eV_A"
    table = [header]
    route, _ = _mesh(patch(4, 0), TRANSFER.potential, 0.02)
    frozen = [xy for xy, _ in route[::6]] + [patch(4, 0).end]
    for law, force in ((9, TRANSFER.potential), (11, md.COUPLED.potential)):
        table.extend(_peroxide(law, force, frozen))
    dest = Path("runs/2026-12-30_rm19_cuts.tsv")
    dest.write_text("\n".join(table) + "\n", encoding="ascii")
    print(dest, len(table) - 1, "rows")
    # Exact integer energies on one common grid, with a separation
    # much larger than any interaction cutoff. No relaxation.
    cases: dict[str, tuple[str, Graph]] = {
        "HO2": ("HOO", _edges((OH, HOO, 104.5), 1)),
        "H2O2": ("HOOH", _edges(_TARGETS[4][1], 1)),
        "2OH": ("HOOH", _edges((OH, 5.0, OH, 104.5, 104.5, 113.7), 1)),
        "H2+O2": ("HHOO", b.neighbours(16 * b.Q, (xyz(0), xyz(HH), xyz(5), xyz(5 + O2)))),
        "H2O+O": ("HOHO", b.neighbours(16 * b.Q, (xyz(OH), xyz(0),
                      xyz(OH * cos(radians(104.5)), OH * sin(radians(104.5))), xyz(5)))),
    }
    print("motif U9 U11 delta_U")
    for name, (formula, graph) in cases.items():
        sp = _species(formula)
        base = TRANSFER.potential(sp, graph)
        new = md.COUPLED.potential(sp, graph)
        print(name, base, new, new - base)
        assert new == base


if __name__ == "__main__":
    import sys

    if sys.argv[1:] == ["--rm17"]:
        rm17()
    elif sys.argv[1:] == ["--rm19"]:
        flow()
    else:
        main()
