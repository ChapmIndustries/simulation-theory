"""Lattice electromagnetism with charge tokens (draft CONTRACT_LatticeEM_v0.1, docs/contracts/).

Why this exists: the project's second law on the same ledger. Light and charge, in integers, with
the two laws a physicist checks first holding EXACTLY on every block:

* charge conservation: positive and negative tokens are never created or destroyed;
* Gauss's law: (divergence of E) - (net charge) is the same integer at every node on every tick
  (zero when the run starts from zero fields and neutral cells).

Layout on a periodic W x H square lattice (Yee layout, 2D, fields Ex, Ey, Bz):

* node (i, j) holds two token counts: ``pos`` and ``neg``; net charge q = pos - neg;
* ``ex[j][i]`` lives on the link from node (i, j) to (i+1, j); ``ey[j][i]`` on (i, j) -> (i, j+1);
* ``bz[j][i]`` lives on the plaquette whose lower-left corner is node (i, j).

One tick (block), in this order; every read is a neighbour read:

1. Faraday, rounded:  bz -= R(curlE / 4), curlE = ey[i+1,j] - ey[i,j] - ex[i,j+1] + ex[i,j].
   R is round-half-to-even. Rounding sits in the B update only, so it cannot disturb Gauss's law.
   The 1/4 makes the lattice speed of light 1/2 cell per tick (Courant 0.5; the 2D Yee limit is
   1/sqrt(2)). Round-half-to-even, not half-up: half-up drifted 14-46% per 10k ticks in 1D
   (experiments/integer_yee_rounding.py).
2. Charges decide, from the E they see now: each node with a positive token moves ONE of them along
   the outgoing link with the largest outward field, if that field is at least THRESHOLD; each node
   with a negative token moves ONE along the link with the largest inward field, same threshold.
   Ties go to the first of (+x, +y, -x, -y). Every crossing is recorded as current J on that link
   (+1 for a positive token moving in the link's direction, -1 for a negative one, signs flipped
   for the opposite direction).
3. Ampere, exact:  ex += (bz[i,j] - bz[i,j-1]) - jx,  ey += -(bz[i,j] - bz[i-1,j]) - jy.
4. Tokens arrive.

Why Gauss holds exactly: the divergence of the discrete curl of bz is identically zero, so step 3
changes div E by -div J; step 4 changes q by -div J; both are integer identities.

THRESHOLD is 2 because a lone token that has just hopped sees its own field of 1 on the link it
crossed; with threshold 1 it would hop straight back (a lattice self-force artifact, recorded here
so nobody "fixes" it silently).

What is NOT exact: field energy. Without rounding the leapfrog conserves the "shadow" energy
DEN * |B(n+1/2)|^2 + E(n) . E(n+1) exactly (``shadow_energy``); with rounding it drifts slowly and
the run note measures how much. The naive sum(E^2) + DEN * sum(B^2) also oscillates by a few
percent because E and B live half a tick apart. In vacuum the update is exactly reversible
(``unstep_vacuum``).
"""

from __future__ import annotations

import hashlib
from dataclasses import dataclass

DEN = 4  # Faraday coefficient 1/DEN; c = 1/sqrt(DEN) cells per tick along an axis (long waves)
THRESHOLD = 2
MAX_ABS = 1 << 59  # safe range: curl and Ampere sums of four such values stay inside int64
RULESET_LATTICE_EM_V0 = 2

Grid = list[list[int]]
DIRS = ((1, 0), (0, 1), (-1, 0), (0, -1))  # +x, +y, -x, -y (tie order)


def round_half_even_div(x: int, den: int) -> int:
    """x / den rounded to the nearest integer, ties to even. Exact integer arithmetic."""
    q, r = divmod(x, den)
    if 2 * r > den or (2 * r == den and q & 1):
        q += 1
    return q


def _zeros(w: int, h: int) -> Grid:
    return [[0] * w for _ in range(h)]


@dataclass
class EMState:
    """Box-mode state. All grids are indexed [j][i] (row j, column i), periodic."""

    width: int
    height: int
    tick: int
    ex: Grid
    ey: Grid
    bz: Grid
    pos: Grid
    neg: Grid
    heat: int = 0  # cumulative work done by currents on the field (exact integer, see A4)

    @classmethod
    def vacuum(cls, width: int, height: int) -> EMState:
        if width < 3 or height < 3:
            raise ValueError("lattice must be at least 3 x 3")
        z = lambda: _zeros(width, height)  # noqa: E731
        return cls(width, height, 0, z(), z(), z(), z(), z())

    def copy(self) -> EMState:
        c = lambda g: [row[:] for row in g]  # noqa: E731
        return EMState(self.width, self.height, self.tick, c(self.ex), c(self.ey), c(self.bz),
                       c(self.pos), c(self.neg), self.heat)

    # --- exact audits -------------------------------------------------------------------------
    def divergence(self, i: int, j: int) -> int:
        w, h = self.width, self.height
        return (self.ex[j][i] - self.ex[j][(i - 1) % w]
                + self.ey[j][i] - self.ey[(j - 1) % h][i])

    def gauss_residuals(self) -> Grid:
        """div E - q at every node. Invariant under step() exactly."""
        return [[self.divergence(i, j) - (self.pos[j][i] - self.neg[j][i])
                 for i in range(self.width)] for j in range(self.height)]

    def token_totals(self) -> tuple[int, int]:
        return sum(map(sum, self.pos)), sum(map(sum, self.neg))

    def energy2(self) -> int:
        """sum(E^2) + DEN * sum(B^2): the leapfrog's field energy (times 2), approximately conserved."""
        sq = lambda g: sum(v * v for row in g for v in row)  # noqa: E731
        return sq(self.ex) + sq(self.ey) + DEN * sq(self.bz)

    def state_root(self) -> bytes:
        """BLAKE2b-256 over the canonical encoding (ruleset, size, tick, then each grid row-major)."""
        h = hashlib.blake2b(digest_size=32, person=b"st-em-root")
        for v in (RULESET_LATTICE_EM_V0, self.width, self.height, self.tick):
            h.update(v.to_bytes(8, "little", signed=False))
        h.update(self.heat.to_bytes(16, "little", signed=True))
        for g in (self.ex, self.ey, self.bz, self.pos, self.neg):
            for row in g:
                for v in row:
                    h.update(v.to_bytes(8, "little", signed=True))
        return h.digest()

    # --- the contract ------------------------------------------------------------------------
    def curl_e(self, i: int, j: int) -> int:
        w, h = self.width, self.height
        return (self.ey[j][(i + 1) % w] - self.ey[j][i]
                - self.ex[(j + 1) % h][i] + self.ex[j][i])

    def outward(self, i: int, j: int) -> tuple[int, int, int, int]:
        """Field along each outgoing link of node (i, j), in DIRS order."""
        w, h = self.width, self.height
        return (self.ex[j][i], self.ey[j][i], -self.ex[j][(i - 1) % w], -self.ey[(j - 1) % h][i])

    def moves(self) -> list[tuple[int, int, int, int]]:
        """Token moves for this tick: (i, j, direction index, sign of the token)."""
        out = []
        for j in range(self.height):
            for i in range(self.width):
                f = self.outward(i, j)
                if self.pos[j][i]:
                    d = max(range(4), key=lambda k: (f[k], -k))
                    if f[d] >= THRESHOLD:
                        out.append((i, j, d, 1))
                if self.neg[j][i]:
                    d = max(range(4), key=lambda k: (-f[k], -k))
                    if -f[d] >= THRESHOLD:
                        out.append((i, j, d, -1))
        return out

    def check_range(self) -> None:
        """Refuse states whose values could overflow int64 inside a tick (|value| must be < MAX_ABS)."""
        for g in (self.ex, self.ey, self.bz, self.pos, self.neg):
            for row in g:
                for v in row:
                    if not -MAX_ABS < v < MAX_ABS:
                        raise ValueError("field or token count outside the safe range")

    def step(self) -> EMState:
        self.check_range()
        w, h = self.width, self.height
        s = self.copy()
        for j in range(h):  # 1. Faraday, rounded
            for i in range(w):
                s.bz[j][i] = self.bz[j][i] - round_half_even_div(self.curl_e(i, j), DEN)
        mv = self.moves()  # 2. charges decide from the E they see now
        jx, jy = _zeros(w, h), _zeros(w, h)
        for i, j, d, sign in mv:
            if d == 0:
                jx[j][i] += sign
            elif d == 1:
                jy[j][i] += sign
            elif d == 2:
                jx[j][(i - 1) % w] -= sign
            else:
                jy[(j - 1) % h][i] -= sign
        for j in range(h):  # 3. Ampere, exact
            for i in range(w):
                s.ex[j][i] = self.ex[j][i] + (s.bz[j][i] - s.bz[(j - 1) % h][i]) - jx[j][i]
                s.ey[j][i] = self.ey[j][i] - (s.bz[j][i] - s.bz[j][(i - 1) % w]) - jy[j][i]
        s.heat = self.heat + sum((self.ex[j][i] + s.ex[j][i]) * jx[j][i] + (self.ey[j][i] + s.ey[j][i]) * jy[j][i]
                                 for j in range(h) for i in range(w))
        for i, j, d, sign in mv:  # 4. tokens arrive
            di, dj = DIRS[d]
            ti, tj = (i + di) % w, (j + dj) % h
            grid = s.pos if sign > 0 else s.neg
            grid[j][i] -= 1
            grid[tj][ti] += 1
        s.tick = self.tick + 1
        return s

    def unstep_vacuum(self) -> EMState:
        """Exact inverse of step() when no token moves (each half-step is an integer shear)."""
        w, h = self.width, self.height
        s = self.copy()
        for j in range(h):
            for i in range(w):
                s.ex[j][i] = self.ex[j][i] - (self.bz[j][i] - self.bz[(j - 1) % h][i])
                s.ey[j][i] = self.ey[j][i] + (self.bz[j][i] - self.bz[j][(i - 1) % w])
        for j in range(h):
            for i in range(w):
                s.bz[j][i] = self.bz[j][i] + round_half_even_div(s.curl_e(i, j), DEN)
        s.tick = self.tick - 1
        return s


# --- vectorised engine (NumPy, int64); must match EMState.step bit for bit ---------------------

def to_arrays(s: EMState):  # type: ignore[no-untyped-def]
    import numpy as np

    s.check_range()
    return tuple(np.array(g, dtype=np.int64) for g in (s.ex, s.ey, s.bz, s.pos, s.neg)) + (s.heat,)


def from_arrays(arrs, tick: int) -> EMState:  # type: ignore[no-untyped-def]
    ex, ey, bz, pos, neg = (a.tolist() for a in arrs[:5])
    heat = int(arrs[5]) if len(arrs) > 5 else 0
    return EMState(len(ex[0]), len(ex), tick, ex, ey, bz, pos, neg, heat)


def work_adjusted_energy(before: EMState, after: EMState) -> int:
    """A5 audit quantity: shadow energy + heat before the tick + E(before) . J(this tick).

    Conserved exactly by the update without rounding (the derivation is in the contract, section 4);
    with rounding it drifts like the vacuum shadow energy. J is recovered from Ampere's law.
    """
    a, b = to_arrays(before), to_arrays(after)
    r = __import__("numpy").roll
    jx = a[0] + (b[2] - r(b[2], 1, axis=0)) - b[0]
    jy = a[1] - (b[2] - r(b[2], 1, axis=1)) - b[1]
    return shadow_energy(a, b) + before.heat + int((a[0] * jx).sum() + (a[1] * jy).sum())


def shadow_energy(before, after) -> int:  # type: ignore[no-untyped-def]
    """DEN * |bz(after)|^2 + E(before) . E(after): the leapfrog invariant (exact without rounding)."""
    return int(DEN * (after[2] * after[2]).sum() + (before[0] * after[0]).sum()
               + (before[1] * after[1]).sum())


def step_arrays(arrs):  # type: ignore[no-untyped-def]
    """One tick on (ex, ey, bz, pos, neg) int64 arrays indexed [j, i]. Same order as EMState.step."""
    import numpy as np

    ex, ey, bz, pos, neg = arrs[:5]
    heat = int(arrs[5]) if len(arrs) > 5 else 0
    if max(int(np.abs(a).max()) for a in (ex, ey, bz, pos, neg)) >= MAX_ABS:
        raise ValueError("field or token count outside the safe range")
    r = np.roll
    curl = r(ey, -1, axis=1) - ey - r(ex, -1, axis=0) + ex
    q = curl >> 2  # floor division by DEN = 4
    rem = curl & 3
    q = q + ((rem > 2) | ((rem == 2) & ((q & 1) == 1)))
    bz2 = bz - q
    f = np.stack([ex, ey, -r(ex, 1, axis=1), -r(ey, 1, axis=0)])  # outward field, DIRS order
    dpos = np.argmax(f, axis=0)  # argmax returns the first maximum: the tie order
    mpos = (pos > 0) & (np.take_along_axis(f, dpos[None], 0)[0] >= THRESHOLD)
    dneg = np.argmax(-f, axis=0)
    mneg = (neg > 0) & (np.take_along_axis(-f, dneg[None], 0)[0] >= THRESHOLD)
    jx = np.zeros_like(ex)
    jy = np.zeros_like(ey)
    pos2 = pos - mpos
    neg2 = neg - mneg
    for d, (di, dj) in enumerate(DIRS):
        for mask, dirs, sign, out in ((mpos, dpos, 1, pos2), (mneg, dneg, -1, neg2)):
            m = (mask & (dirs == d)).astype(np.int64)
            if d == 0:
                jx += sign * m
            elif d == 1:
                jy += sign * m
            elif d == 2:
                jx -= sign * r(m, -1, axis=1)
            else:
                jy -= sign * r(m, -1, axis=0)
            out += r(r(m, di, axis=1), dj, axis=0)
    ex2 = ex + (bz2 - r(bz2, 1, axis=0)) - jx
    ey2 = ey - (bz2 - r(bz2, 1, axis=1)) - jy
    heat += int(((ex + ex2) * jx).sum() + ((ey + ey2) * jy).sum())
    return ex2, ey2, bz2, pos2, neg2, heat
