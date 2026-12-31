"""XB-9c. One exact turning source, three independent one-way field loads."""

import argparse

import numpy as np

from simtheory.walk_radiate9c import (
    ROOT as ROOT,
    PLAN as PLAN,
    PIN as PIN,
    M as M,
    SIZE as SIZE,
    FIRST as FIRST,
    STOP as STOP,
    WEIGHT as WEIGHT,
    LOADS as LOADS,
    RADII as RADII,
    COUNT as COUNT,
    TOL as TOL,
    freeze as freeze,
    embed as embed,
    pad as pad,
    guard as guard,
    grow as grow,
    ledger as ledger,
    trajectory as trajectory,
    step as step,
    split as split,
    peak as peak,
    split_error as split_error,
    four_edges as four_edges,
    density as density,
    work as work,
    inside as inside,
    rim as rim,
    contour as contour,
    wave_gate as wave_gate,
    radius_gate as radius_gate,
    scales as scales,
    status as status,
    labels as labels,
    Load as Load,
    run,
    metrics as metrics,
    angles as angles,
    packet as packet,
)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--sequential", action="store_true", help="explicitly select the default one-core run")
    parser.parse_args()
    with np.errstate(invalid="raise", divide="raise", over="raise"):
        run()
