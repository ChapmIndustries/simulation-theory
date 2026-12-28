"""Run XB-9b's small witnesses and single-fault controls."""

from simtheory.walk_radiate9b_controls import run
from simtheory.walk_radiate9b_controls import (
    EDITS as EDITS,
    prepare as prepare,
    step as step,
    loop as loop,
    seam as seam,
    interference as interference,
    mutated as mutated,
)


if __name__ == "__main__":
    run()
