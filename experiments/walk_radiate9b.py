"""XB-9b verdict and retrospective ledger tables. Run capture, metrics and controls first."""

import sys

from simtheory import walk_radiate9b_audit as audit
from simtheory.walk_radiate9b_audit import (
    EXPECTED as EXPECTED,
    VECTORS as VECTORS,
    records as records,
    value as value,
    signed as signed,
    digest as digest,
    check as check,
    compare_metrics as compare_metrics,
    pair as pair,
    diagnostics as diagnostics,
    emit as emit,
)


def main():
    audit.main(sys.argv[1:])


if __name__ == "__main__":
    main()
