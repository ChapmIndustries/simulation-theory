"""Post-registration angular stress test, no new fit. Energies on frozen RM-13 tracks."""

from __future__ import annotations
from math import cos, radians, sin
from pathlib import Path

from simtheory.rm11_paths_core import FAR, Patch, _bound, _lerp, _mesh, _species
from simtheory.contracts import reactive_bend as b
from simtheory.contracts.reactive_md import TRANSFER
from simtheory.rm10_minima import Graph, _edges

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


if __name__ == "__main__":
    main()
