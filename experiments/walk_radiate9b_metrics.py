"""Measure the gauge B partner for comparison with the gauge A hashes."""

import sys

from simtheory.walk_radiate9b import measure


if __name__ == "__main__":
    for flux in map(int, sys.argv[1:]):
        measure(flux)
