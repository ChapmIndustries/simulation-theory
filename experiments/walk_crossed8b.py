"""Registered XB-8b. Integer state and gates, decimal launch design and display."""

from simtheory.walk_crossed8b import (
    PLAN as PLAN,
    PIN as PIN,
    freeze as _freeze,
    PI as PI,
    F as F,
    U as U,
    GUARD as GUARD,
    LIMIT as LIMIT,
    M as M,
    WIDTH as WIDTH,
    BOXES as BOXES,
    SERIES as SERIES,
    fmt as fmt,
    vec as vec,
    status as status,
    xb as xb,
    design as design,
    amplitude as amplitude,
    sites as sites,
    radius as radius,
    packet as packet,
    envelope as envelope,
    curve as curve,
    rate as rate,
    period as period,
    trajectory as trajectory,
    magnetic as magnetic,
    split as split,
    crossed as crossed,
    phase_distance as phase_distance,
    electric as electric,
    main,
)


def freeze():
    _freeze(PLAN)


if __name__ == "__main__":
    raise SystemExit(main())
