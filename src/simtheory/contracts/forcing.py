"""Body-force contract (draft, FORCING v0.1): a local, mass-conserving, replayable momentum source.

Motivation: runs/2026-12-12_fhp_poiseuille.md drove a channel flow with a harness-side NumPy draw. The review
(docs/reviews/REVIEW_Poiseuille_PR26_ChatGPT.md, P1-07) asked for a versioned, deterministic contract whose every
flip any verifier can recompute from public inputs. This is it.

Rule, per fluid cell (obstacle flag clear) at tick t, for force direction k (0..5):
  eligible  = channel (k + 3) % 6 occupied and channel k empty
  draw      = top 32 bits of PRF(key, t, q, r)                (counter-based, any cell computable alone)
  fires     = eligible and draw < threshold                   (threshold: integer in 0..2^32)
  effect    = move the particle from channel (k + 3) % 6 to channel k
Each firing adds exactly 2 * OFFSETS[k] to the lattice momentum and changes no particle count, so the block's
books are: momentum(after) = momentum(before) + 2 * fired * OFFSETS[k]. The contract reads only the cell itself
(locality 0) and is applied after streaming, before the next collision.

PRF: key = first 8 bytes (little endian) of BLAKE2b(seed, person=b"st-forcekey"); z = mix64(key ^ t*G);
z = mix64(z ^ q*M1); z = mix64(z ^ r*M2) with SplitMix64's finaliser (q, r as unsigned 64-bit, two's complement
for negatives). Domain-separated from the tie bits. Not a cryptographic claim: a verifier only needs
determinism, and a cheater gains nothing from predicting draws that are fixed by the public seed.

The reference implementation is pure Python; simtheory.contracts.forcing.apply_np is the vectorised engine and
must agree bit for bit (tests/test_forcing.py).
"""

from __future__ import annotations

import hashlib

from simtheory.contracts import lattice_gas as lg

MASK64 = (1 << 64) - 1
M1 = 0xBF58476D1CE4E5B9
M2 = 0x94D049BB133111EB
G = 0x9E3779B97F4A7C15
VERSION = "forcing/0.1"


def key_from_seed(seed: bytes) -> int:
    return int.from_bytes(hashlib.blake2b(seed, digest_size=8, person=b"st-forcekey").digest(), "little")


def _mix64(z: int) -> int:
    z = ((z ^ (z >> 30)) * M1) & MASK64
    z = ((z ^ (z >> 27)) * M2) & MASK64
    return z ^ (z >> 31)


def draw(key: int, tick: int, q: int, r: int) -> int:
    """32-bit draw for cell (q, r) at tick t."""
    z = _mix64((key ^ (tick * G)) & MASK64)
    z = _mix64(z ^ (((q & MASK64) * M1) & MASK64))
    z = _mix64(z ^ (((r & MASK64) * M2) & MASK64))
    return z >> 32


def threshold_for(p: float) -> int:
    """Integer threshold for firing probability p (rounded to nearest; recorded in the block, not p)."""
    if not 0.0 <= p <= 1.0:
        raise ValueError("p must be in [0, 1]")
    return round(p * (1 << 32))


def apply_cell(state: int, key: int, tick: int, q: int, r: int, k: int, threshold: int) -> tuple[int, int]:
    """Reference rule for one cell. Returns (new byte, 1 if it fired else 0)."""
    if not 0 <= k < 6 or not 0 <= threshold <= 1 << 32:
        raise ValueError("bad direction or threshold")
    src = (k + 3) % 6
    if state & lg.OBSTACLE or not (state >> src) & 1 or (state >> k) & 1:
        return state, 0
    if draw(key, tick, q, r) >= threshold:
        return state, 0
    return state ^ ((1 << src) | (1 << k)), 1


def apply(cells: list[list[int]], key: int, tick: int, k: int, threshold: int) -> tuple[list[list[int]], int]:
    """Reference rule on a box given as rows cells[r][q]. Returns (new rows, number fired)."""
    out = []
    fired = 0
    for r, row in enumerate(cells):
        new_row = []
        for q, s in enumerate(row):
            ns, f = apply_cell(s, key, tick, q, r, k, threshold)
            new_row.append(ns)
            fired += f
        out.append(new_row)
    return out, fired


def impulse(fired: int, k: int) -> tuple[int, int]:
    """Exact momentum added by `fired` firings in direction k (lattice basis)."""
    a, b = lg.OFFSETS[k]
    return 2 * fired * a, 2 * fired * b


def apply_np(cells, key: int, tick: int, k: int, threshold: int, q0: int = 0, r0: int = 0):
    """Vectorised engine (NumPy), bit-exact with apply(). cells: uint8 array (rows, cols) whose element [i, j] is
    cell (q0 + j, r0 + i). Returns (new array, number fired, per-row fired counts)."""
    import numpy as np

    if not 0 <= k < 6 or not 0 <= threshold <= 1 << 32:
        raise ValueError("bad direction or threshold")
    src = (k + 3) % 6
    h, w = cells.shape
    elig = ((cells & lg.OBSTACLE) == 0) & (((cells >> src) & 1) == 1) & (((cells >> k) & 1) == 0)
    rs, qs = np.nonzero(elig)
    if len(rs) == 0:
        return cells.copy(), 0, np.zeros(h, dtype=np.int64)
    u = np.uint64
    q = (qs.astype(np.int64) + q0).astype(u)
    r = (rs.astype(np.int64) + r0).astype(u)

    def mix(z):
        z = (z ^ (z >> u(30))) * u(M1)
        z = (z ^ (z >> u(27))) * u(M2)
        return z ^ (z >> u(31))

    with np.errstate(over="ignore"):
        z = mix(np.full(len(rs), (key ^ (tick * G)) & MASK64, dtype=u))
        z = mix(z ^ (q * u(M1)))
        z = mix(z ^ (r * u(M2)))
    fire = (z >> u(32)) < u(threshold) if threshold < 1 << 32 else np.ones(len(rs), dtype=bool)
    out = cells.copy()
    fr, fq = rs[fire], qs[fire]
    out[fr, fq] ^= np.uint8((1 << src) | (1 << k))
    return out, int(fire.sum()), np.bincount(fr, minlength=h).astype(np.int64)
