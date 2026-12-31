"""WA-1. Run PYTHONPATH=src python experiments/walk_backreaction.py from the root."""

from simtheory.walk_backreaction import (
    REGISTRATION as REGISTRATION,
    DIGEST as DIGEST,
    REVERSE as REVERSE,
    STRIPS as STRIPS,
    PACKET as PACKET,
    Mismatch as Mismatch,
    require as require,
    Case as Case,
    strips as strips,
    packet as packet,
    transition as transition,
    audit_snapshot as audit_snapshot,
    main,
)


if __name__ == "__main__":
    raise SystemExit(main())
