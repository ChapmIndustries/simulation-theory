"""FHP-I lattice gas contract (2D hexagonal lattice, six moving channels, no rest channel).

Spec: CONTRACT_LatticeGas_v0.1 (docs/contracts/) and SPEC_CoreLedger_v0.2 section 4. Phase 1 density d = 1/4.

Cell state is one byte: bits 0..5 are channel occupancies, bit 6 is the obstacle flag.
Channel i points along axial offset OFFSETS[i]; channel (i + 3) % 6 is its opposite.
All arithmetic is integer; the contract is pure and deterministic.
"""

from __future__ import annotations

import hashlib

OFFSETS = ((1, 0), (0, 1), (-1, 1), (-1, 0), (0, -1), (1, -1))
CHANNEL_MASK = 0x3F
OBSTACLE = 0x40


def _h(person: bytes, data: bytes) -> bytes:
    return hashlib.blake2b(data, digest_size=32, person=person).digest()


def _i64(x: int) -> bytes:
    return x.to_bytes(8, "little", signed=True)


def _u64(x: int) -> bytes:
    return x.to_bytes(8, "little", signed=False)


def tie_bit(seed: bytes, tick: int, q: int, r: int) -> int:
    """Seeded, reproducible tie-breaking bit for cell (q, r) at tick t."""
    return _h(b"st-rand", seed + _u64(tick) + _i64(q) + _i64(r))[0] & 1


def mass(state: int) -> int:
    return bin(state & CHANNEL_MASK).count("1")


def momentum(state: int) -> tuple[int, int]:
    """Integer momentum in the lattice basis (e1, e2)."""
    p1 = p2 = 0
    for i, (a, b) in enumerate(OFFSETS):
        if state >> i & 1:
            p1 += a
            p2 += b
    return p1, p2


def _rot(channels: int, k: int) -> int:
    """Rotate a 6-bit channel set by k steps of 60 degrees."""
    k %= 6
    return ((channels << k) | (channels >> (6 - k))) & CHANNEL_MASK


def _build_table() -> tuple[tuple[int, int], ...]:
    """Collision outcomes for each 6-bit fluid state: (result if bit=0, result if bit=1)."""
    table = []
    for s in range(64):
        out0 = out1 = s
        for i in range(3):
            pair = (1 << i) | (1 << (i + 3))
            if s == pair:
                out1 = _rot(pair, 1)   # {i+1, i+4}
                out0 = _rot(pair, -1)  # {i-1, i+2}
        if s == 0b010101:
            out0 = out1 = 0b101010
        elif s == 0b101010:
            out0 = out1 = 0b010101
        table.append((out0, out1))
    return tuple(table)


COLLISION_TABLE = _build_table()


def collide(state: int, bit: int) -> int:
    """Post-collision byte of one cell. Obstacle cells bounce every particle back."""
    channels = state & CHANNEL_MASK
    if state & OBSTACLE:
        return OBSTACLE | _rot(channels, 3)
    return COLLISION_TABLE[channels][bit]


def stream_into(post_collision_neighbours: list[int], own_obstacle_flag: int) -> int:
    """New byte of a cell from its neighbours' post-collision bytes.

    post_collision_neighbours[i] is the neighbour at -OFFSETS[i]; its channel i
    arrives here.
    """
    out = own_obstacle_flag & OBSTACLE
    for i, nb in enumerate(post_collision_neighbours):
        if nb >> i & 1:
            out |= 1 << i
    return out
