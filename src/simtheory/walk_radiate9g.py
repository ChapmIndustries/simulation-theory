"""XB-9g retarded lock-in and comparison gates."""

import numpy as np

from simtheory import far_spectrum as sp
from simtheory.local_radiation import require


def lock(traces, m, r):
    """Apply the causal tone to fields, then lock in a matched retarded window.

    Contract the time weights into the tone matrix first. This is the same
    linear operator on each edge. All products of two fields come later.
    """
    ticks = sp.window(m, r)
    require(len(traces) >= ticks[-1], "partial window")
    h = np.array([float(sp.tone(m, lag)) for lag in range(ticks[-1])])
    weight = np.sin(np.pi*np.arange(len(ticks))/len(ticks))**8
    coeff = np.zeros(ticks[-1], dtype=complex)
    for t, w in zip(ticks, weight, strict=True):
        coeff[:t] += (2*w/weight.sum())*np.exp(1j*sp.omega(m)*t)*h[t-1::-1]
    x = traces[:len(coeff)].reshape(len(coeff), -1)
    return ((coeff.real @ x) + 1j*(coeff.imag @ x)).reshape(traces.shape[1:])


def good(actual, reference, limit=1e-3):
    return (np.isfinite(actual) and np.isfinite(reference) and actual > 0 and reference > 0
            and abs(actual-reference) <= limit*reference)


def small(value, limit):
    return np.isfinite(value) and 0 <= value <= limit
