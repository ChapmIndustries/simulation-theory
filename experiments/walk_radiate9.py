"""XB-9 entry point. Keep the original experiment names available to callers."""

from simtheory.experiment_workers import worker_pool
from simtheory.walk_landau7 import angles as angles, packet as packet
from simtheory.walk_radiate9 import paired, report, run as _run
from simtheory.walk_radiate9 import (
    PLAN as PLAN,
    PIN as PIN,
    SIZE as SIZE,
    STOP as STOP,
    RULE as RULE,
    XB7 as XB7,
    freeze as freeze,
    launch as launch,
    physical as physical,
    compare as compare,
    probes as probes,
    account as account,
    measure as measure,
    status as status,
)


def run():
    # Keep the entry point's worker and reporting hooks replaceable by callers.
    _run(pool_factory=worker_pool, trial=paired, summarize=report)


if __name__ == "__main__":
    run()
