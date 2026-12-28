"""Capture XB-9 or a checkerboard partner using the shared observer."""

import sys

from simtheory import walk_radiate9 as old
from simtheory.walk_radiate9b import ROOT, freeze, run_partner, trace
from simtheory.walk_radiate9b import (
    PLAN as PLAN,
    PIN as PIN,
    longitudinal as longitudinal,
    observe as observe,
    parity as parity,
    state_hash as state_hash,
)


if __name__ == "__main__":
    freeze()
    ROOT.mkdir(exist_ok=True)
    if sys.argv[1:] == ["reference"]:
        # Linux fork workers inherit the observer. stdout is old.run's own.
        import multiprocessing as mp

        mp.set_start_method("fork", force=True)
        prior = sys.getprofile()
        trace(False)
        try:
            old.run()
        finally:
            sys.setprofile(prior)
    elif sys.argv[1:] in (["16"], ["32"]):
        run_partner(int(sys.argv[1]))
    else:
        raise SystemExit("use reference, 16 or 32")
