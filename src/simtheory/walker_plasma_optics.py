"""XB-11 spectral diagnostics. Floating-point arrays never enter a ledger step."""

from __future__ import annotations

import numpy as np


def poles(u, t):
    """Return cyclotron, lower cutoff, upper hybrid and upper cutoff in rad/tick."""
    u, t = float(u), float(t)
    split = abs(t) * np.sqrt(u * (4 - u) + 4 * t**2)
    center = u + 2 * t**2
    w2 = np.array([center - split, u + 4 * t**2, center + split]) / (1 + t**2)
    return np.r_[2 * np.arctan(abs(t)), 2 * np.arcsin(np.sqrt(w2) / 2)]


def forecast(launch, u, t):
    """Launch-only prediction with fixed links and a Fourier-space cold response.

    The Gaussian-integer representative row is repeated over the square.
    Return pre-step E, p and the crossing during that step, indexed [n, axis, x].
    """
    u, t = float(u), float(t)
    size = launch.shape[2]
    psi = launch[:, 0, :, 0].astype(float) + 1j * launch[:, 0, :, 4].astype(float)
    psi /= np.sqrt(size) * np.linalg.norm(psi)
    coin = np.full((4, 4), 0.5) - np.eye(4)
    phase = np.exp(2j * np.pi * ((np.arange(size) - size // 2) % 16) / 16)
    curl = np.expm1(2j * np.pi * np.fft.fftfreq(size))
    turn = t * np.array([[0, -1], [1, 0]])
    solve = np.linalg.inv(np.eye(2) - turn)
    rotate = solve @ (np.eye(2) + turn)
    e = np.zeros((2, size), complex)
    p = np.zeros_like(e)
    b = np.zeros(size, complex)
    fields = np.empty((192, 2, size))
    momenta = np.empty_like(fields)
    currents = np.empty_like(fields)
    for n in range(len(fields)):
        fields[n] = np.fft.ifft(e).real
        momenta[n] = np.fft.ifft(p).real
        east, north, west, south = coin @ psi
        # Count both directions on the same oriented link before port reversal.
        currents[n, 0] = 4 * (abs(east) ** 2 - np.roll(abs(west) ** 2, -1))
        currents[n, 1] = 4 * (abs(north) ** 2 - abs(south) ** 2)
        psi = np.stack((np.roll(west, -1), phase.conj() * south, np.roll(east, 1), phase * north))
        b -= curl * e[1] / 4
        p = rotate @ p - solve @ e
        e += u * p - np.fft.fft(currents[n])
        e[1] += curl.conj() * b
    return fields, momenta, currents


def _taper(count):
    return np.sin(np.pi * np.arange(count) / (count - 1)) ** 3


def lock(data, w):
    """Complex amplitude at w with weighted DC removal and sin^6 taper."""
    weights = _taper(len(data)) ** 2
    weights /= weights.sum()
    mean = np.einsum("n,nij->ij", weights, data)
    kernel = 2 * weights * np.exp(1j * float(w) * np.arange(len(data)))
    return np.einsum("n,nij->ij", kernel, data - mean)


def _fit(x, y):
    coefficients, _, rank, singular = np.linalg.lstsq(x, y, rcond=None)
    condition = singular[0] / singular[-1] if singular[-1] else np.inf
    return coefficients, float(condition), int(rank)


def measure(e, p, j):
    """Recover four frequencies from driven trajectories without known u or t."""
    taper = _taper(len(e))[:, None]
    # Summation removes the dual curl. Add back the drive to isolate the free map.
    states = np.concatenate((e.sum(axis=2), p.sum(axis=2)), axis=1)
    target = states[1:].copy()
    target[:, :2] += j[:-1].sum(axis=2)
    matrix, cond0, rank0 = _fit(taper[:-1] * states[:-1], taper[:-1] * target)
    modes = np.linalg.eigvals(matrix)
    angles = np.angle(modes)
    cuts = np.sort(angles[angles > 0])
    if len(cuts) != 2:
        cuts = np.full(2, np.nan)
    modulus_error = float(np.max(abs(abs(modes) - 1)))

    # The x equation has no curl. Eliminate the y momentum at three successive times.
    px, ey = p[:, 0], e[:, 1]
    weight = taper[1:-1]
    columns = (px[1:-1], j[:-2, 0], ey[1:-1] + ey[:-2])
    x = np.column_stack([(weight * c).ravel() for c in columns])
    y = (weight * (px[2:] + px[:-2])).ravel()
    (a, b, c), cond1, rank1 = _fit(x, y)
    frequencies = np.array([2 * np.arctan(c / b), cuts[0], np.arccos(a / 2), cuts[1]])
    return frequencies, (cond0, cond1), (rank0, rank1), modulus_error
