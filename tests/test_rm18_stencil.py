"""Bit comparisons on the optional RM-18 accelerator and complete accepted blocks."""

from fractions import Fraction
from random import Random

import pytest

from experiments.reactive_md_rm14 import native_forces, observe
from simtheory import ignited
from simtheory.contracts import reactive_bend as b
from simtheory.contracts.reactive_md import PEROXIDE as law

pytest.importorskip("experiments._rm18")


def test_native_images_thresholds_and_motifs() -> None:
    rng = Random(301899)
    q, box = b.Q, b.Q * 24
    for i in range(120):
        # Vary HOO/HOOH, crowded water and shared H, including periodic seams.
        species = (1, 1, 0, 0, 0, 1)[:3 + i % 4]
        positions = [
            (0, 0, 0), (rng.randrange(120, 205), 0, 0),
            (rng.randrange(-80, 80), rng.randrange(60, 185), 0),
            (rng.randrange(30, 210), -75, 45),
            (-35, -90, 0), (80, 10, -115),
        ]
        pairs = list(zip(species, positions))
        rng.shuffle(pairs)
        frame = b.State(box, tuple(e for e, _ in pairs), tuple(
            (x*q//100 % box, y*q//100 % box, z*q//100 % box) for _, (x, y, z) in pairs),
            (b.ZERO,) * len(pairs))
        assert native_forces(frame) == law.forces(frame)
    for pair in ((0, 0), (0, 1), (1, 1)):
        for radius in b.PARAM[sum(pair)][3:]:
            for j in range(-2, 3):
                frame = b.State(box, pair, (b.ZERO, (radius*q//100+j, 0, 0)), (b.ZERO, b.ZERO))
                assert native_forces(frame) == law.forces(frame)
    with pytest.raises(ValueError):
        native_forces(b.State(12*q, (), (), ()))


def test_identical_full_receipts_and_frames() -> None:
    gas = ignited.source()
    parent = law.start(gas, Fraction(1, 10))
    for _ in range(2):
        receipt, frames = observe(parent, native_forces)
        assert (receipt, frames) == observe(parent)
        assert receipt == law.audit_block(parent)
        parent = receipt.state
