"""Finite-volume readouts for externally driven, excess Yee fields.

Only advance() evolves a field. The two global solves are observers.
Edge arrays are ordered (x, y) with trailing axes (row, column).
"""

from dataclasses import dataclass

import numpy as np

from simtheory.contracts.walk_radiate import curl, div, dual


def advance(e, b, j):
    """Physical, unprojected response using only nearest neighbours."""
    new_b = b - curl(e) / 4
    return e + dual(new_b) - j, new_b


def poisson(rhs):
    """Pseudoinverse of the positive graph Laplacian, with no k=0 mode."""
    n = len(rhs)
    lam = 4 * np.sin(np.pi * np.fft.fftfreq(n)) ** 2
    symbol = lam[:, None] + lam[: n // 2 + 1]
    symbol[0, 0] = np.inf
    return np.fft.irfft2(np.fft.rfft2(rhs) / symbol, s=rhs.shape, axes=(0, 1))


def project(v):
    """Independent curl and divergence inversions. Return T, L, harmonic, L potential."""
    phi = poisson(-div(v))
    long = np.stack([np.roll(phi, -1, a) - phi for a in (1, 0)])
    return dual(poisson(curl(v))), long, v.mean(axis=(1, 2), keepdims=True), phi


def peak(*args):
    return float(np.max([np.max(np.abs(v)) for v in args]))


@dataclass(frozen=True)
class Square:
    n: int
    r: int

    def __post_init__(self):
        if self.n % 2 or not 0 < self.r < self.n // 2:
            raise ValueError("even box and interior contour required")

    def mask(self):
        d = np.arange(self.n) - self.n // 2
        axis = (d >= -self.r) & (d < self.r)
        return (axis[:, None] & axis).astype(float)

    def sides(self, m, b):
        """Signed integrated flux for east, north, west, south (no edge normalization)."""
        l = self.n // 2 - self.r
        h = self.n // 2 + self.r
        s = slice(l, h)
        x, y = m
        return (
            np.array(
                [
                    y[s, h] @ (b[s, h - 1] + b[s, h]),
                    -x[h, s] @ (b[h - 1, s] + b[h, s]),
                    -y[s, l] @ (b[s, l - 1] + b[s, l]),
                    x[l, s] @ (b[l - 1, s] + b[l, s]),
                ]
            )
            / 2
        )

    def energy(self, e, b):
        """Tightly cropped sum of face energies with split shared edges."""
        l = self.n // 2 - self.r
        h = self.n // 2 + self.r
        s, p = slice(l, h), slice(l + 1, h + 1)
        x, y = e
        z = b[s, s]
        square = x[s, s] ** 2 + x[p, s] ** 2 + y[s, s] ** 2 + y[s, p] ** 2
        rot = y[s, p] - y[s, s] - x[p, s] + x[s, s]
        return float(np.sum(square / 4 + 2 * z**2 - z * rot / 2))


def edge_weights(faces):
    """Each edge gets half the sum of the adjacent face weights."""
    return np.stack([faces + np.roll(faces, 1, a) for a in (0, 1)]) / 2


def global_energy(e, b):
    return float(np.sum(e * e) / 2 + np.sum(b * (2 * b - curl(e) / 2)))
