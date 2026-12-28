"""XB-11 oblique diagnostics. Complex numbers here never enter the ledger.

Project by sum_x exp(-i theta x) at fixed l=x+y. The time transform is
sum_n z**(-n) f[n]. J[n] denotes the crossing during n -> n+1. In each
record (E, p, b, J) the first three arrays include the initial slice.
"""

from __future__ import annotations

import numpy as np


def _ports(z, theta):
    """Vacuum multipliers for increasing l, ordered by outgoing side (+,-)."""
    # 4 sin^2(w/2) = 1 - cos(theta/2) cos(ky+theta/2).
    m = (1 + (z - 1) ** 2 / z) / np.cos(theta / 2)
    center = np.exp(-0.5j * theta)
    if abs(abs(z) - 1) < 1e-13:
        # Positive frequencies in the registered propagating band.
        phase = np.exp(1j * np.arccos(m.real))
        return center * phase, center / phase
    disc = np.sqrt(m * m - 1 + 0j)
    large = max((m + disc, m - disc), key=abs)
    return center / large, center * large


def _operator(z, theta, slab):
    """Eliminate cold momentum and both E components to get M b = curl H J."""
    h = z - 1
    eye = np.eye(2)
    c = np.array([1, -1])
    d = np.array([-1, np.exp(1j * theta)])
    # curl E[l] = c E[l] + d E[l+1]. Pair activation is by tail layer.
    response = np.tile(eye.astype(complex) / h, (128, 1, 1))
    if slab:
        turn = np.array([[0, -1], [1, 0]])
        mobility = np.linalg.inv(h * eye - (z + 1) * turn / 4)
        response[:2] = np.linalg.inv(h * eye + z * mobility / 4)
    here = c @ response
    ahead = np.roll(d @ response, -1, axis=0)
    lower = z * (here @ d.conj())
    diagonal = 4 * h + z * (here @ c + ahead @ d.conj())
    upper = z * (ahead @ c)
    return lower, diagonal, upper, here, ahead


def reflect(z, theta):
    """Source-free B reflection amplitude referred to layer -1."""
    forward, backward = _ports(z, theta)
    lower, diagonal, upper, _, _ = _operator(z, theta, True)
    # Rows -1,0,1 are the only changed rows. Eliminate exterior b[-2], b[2].
    mat = np.diag(diagonal[[-1, 0, 1]]) + np.diag(lower[:2], -1) + np.diag(upper[[-1, 0]], 1)
    mat[0, 0] += lower[-1] / backward
    mat[2, 2] += upper[1] * forward
    rhs = [-lower[-1] * (1 / forward - 1 / backward), 0, 0]
    return complex(np.linalg.solve(mat, rhs)[0] - 1)


def _taper():
    return np.sin(np.pi * np.arange(48) / 47) ** 2


def synthesize(records, z, theta):
    """Measure r from actual transitions using only the vacuum port relation.

    Each tapered transition is one column. Match the harmonic state, cancel
    all eight currents, impose two exterior conditions, then read out b[-1].
    No fitted material parameter or interior model enters this measurement.
    """
    forward, backward = _ports(z, theta)
    blocks, probes = [], []
    layers = [-1, 0, 1, 2]
    for e, p, b, j in records:
        v = np.column_stack((e[:, layers].reshape(49, 8), p[:, :2].reshape(49, 4), b[:, [-1, 0, 1]]))
        left = b[1:, -2] / z - b[:-1, -1] / backward
        right = b[1:, 2] / z - forward * b[:-1, 1]
        columns = np.column_stack((v[1:] - z * v[:-1], j[:, layers].reshape(48, 8), left, right)).T
        blocks.append(columns * _taper())
        probes.append(b[:-1, -1] * _taper())
    matrix = np.hstack(blocks)
    rhs = np.zeros(25, dtype=complex)
    rhs[-2] = 1 / forward - 1 / backward
    scale = np.linalg.norm(matrix, axis=1)
    scale[scale == 0] = 1
    weights, _, rank, singular = np.linalg.lstsq(matrix / scale[:, None], rhs / scale, rcond=None)
    residual = np.linalg.norm(matrix @ weights - rhs)
    condition = singular[0] / singular[-1] if rank == 25 else np.inf
    measured = np.concatenate(probes) @ weights - 1
    return complex(measured), float(residual), float(condition), int(rank)


def _forced(z, theta, current, slab):
    """Periodic solution with zero initial fields, retaining both current axes."""
    lower, diagonal, upper, here, ahead = _operator(z, theta, slab)
    force = (here * current + ahead * np.roll(current, -1, axis=0)).sum(axis=1)
    mat = np.diag(diagonal)
    rows = np.arange(128)
    mat[rows, rows - 1] = lower
    mat[rows, (rows + 1) % 128] = upper
    return np.linalg.solve(mat, force)[-1]


def echo(record, theta):
    """Score the finite-source reflected waveform, including direct tails."""
    _, _, b, j = record
    radius = np.exp(32 / 256)
    undo = radius ** np.arange(48)
    currents = np.fft.fft(j / undo[:, None, None], n=256, axis=0)
    left = ((np.arange(128) + 64) % 128 - 64 <= -2)[:, None]
    spectra = np.empty((256, 3), dtype=complex)
    for k, current in enumerate(currents):
        z = radius * np.exp(2j * np.pi * k / 256)
        incident = _forced(z, theta, current * left, False)
        other = _forced(z, theta, current * ~left, True)
        spectra[k] = incident, other, incident * reflect(z, theta)
    incident, other, predicted = np.fft.ifft(spectra, axis=0)[:48].T * undo
    observed = b[:48, -1] - incident - other
    norm = np.linalg.norm(_taper() * predicted)
    error = np.linalg.norm(_taper() * (observed - predicted))
    return float(norm), float(error / norm) if norm else np.inf
