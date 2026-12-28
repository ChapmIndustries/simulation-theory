"""Record XB-9 cases separately. Only replay this run's private, trusted cache."""

import sys
from hashlib import sha256

from simtheory import walk_radiate9 as old
from simtheory.contracts.walk_waves import require
from simtheory.walk_radiate9b import freeze
from simtheory.walk_radiate9b_replay import CACHE, Completed, record, suffix


if __name__ == "__main__":
    freeze()
    if sys.argv[1:] == ["report"]:
        old.run(pool_factory=Completed)
    else:
        import fcntl

        n, mode = sys.argv[1:]
        require(n in ("16", "32") and mode in ("off", "on"), "case")
        case = int(n), mode == "on"
        CACHE.mkdir(parents=True, exist_ok=True)
        entry = CACHE / suffix(case)
        # A scheduler may request the same case twice. Never start a second
        # paired run while its first writer is active.
        with entry.with_suffix(".lock").open("a") as lock:
            fcntl.flock(lock, fcntl.LOCK_EX)
            if entry.with_suffix(".sha256").exists():
                require(
                    sha256(entry.read_bytes()).hexdigest() == entry.with_suffix(".sha256").read_text().strip(),
                    "cache changed",
                )
                print(f"{suffix(case)} already complete")
            else:
                record(case)
