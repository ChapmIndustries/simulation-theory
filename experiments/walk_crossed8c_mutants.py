"""Isolated behavioural changes to the HC predictor and decisions."""

from pathlib import Path
from types import ModuleType

import numpy as np

SOURCE = Path(__file__).resolve().parents[1] / "src/simtheory/walk_crossed8c.py"
# The spectral reference is from the premeasurement forecast receipt, not
# the integer observations. Each mutation must change a numerical result.
REFERENCE = np.array([
    [0.4462481283, 0.4456391133, -0.0086932923],
    [0.6978768259, 0.7397540751, -0.0067312288],
])
EDITS = (
    ("wrong-phase", "forecast", "-0.5j * beta * x * y", "0.5j * beta * x * y"),
    ("opposite-vortex", "forecast", "x - 1j * y", "x + 1j * y"),
    ("wrong-width", "forecast", "gd.amplitude(b, scale,", "gd.amplitude(b, 100,"),
    ("negative-band", "forecast", "complex(cr, ci)", "complex(cr, -ci)"),
    ("clock-late", "forecast", "n // 2 + j / 8", "n // 2 + (j + 1) / 8"),
    ("wrong-horizontal", "forecast", "np.exp(1j * p)[:, None]", "np.exp(-1j * p)[:, None]"),
    ("moving-frame", "forecast", "np.roll(state, 1, axis=1)", "np.roll(state, -1, axis=1)"),
    ("vertical-sign", "forecast", "1 + 8 * DY", "1 - 8 * DY"),
    ("no-gradient", "forecast", "8 * DY * (1 - np.cos(p))", "0 * DY"),
    ("linear-denominator", "forecast", "np.sin(p)) / np.sin(beta)", "np.sin(p)) / beta"),
    ("endpoint-sign", "forecast", "8 * (np.sin(after)", "-8 * (np.sin(after)"),
    ("reverse-gap", "forecast", "values.conj()[:, None] * values[None, :]",
     "values[:, None] * values.conj()[None, :]"),
    ("skip-aliases", "forecast", "(-1, 0, 1)", "(0,)"),
    ("reverse-micromotion", "forecast", "np.exp(-1j * j * freq)", "np.exp(1j * j * freq)"),
    ("one-box", "forecast", "box(w, om) ** 2", "box(w, om)"),
    ("half-baseline", "forecast", "box(4 * w, om)", "box(2 * w, om)"),
    ("no-box-phase", "forecast", "np.exp(0.5j * (w - 1) * omega)", "1"),
    ("narrow-band", "forecast", "np.abs(freq) < TAU / w", "np.abs(freq) < TAU / (2 * w)"),
    ("no-inward", "gate", "abs(v) + TOL", "abs(v)"),
    ("ignore-negative", "gate", "abs(v) + TOL", "v + TOL"),
    ("accept-rounding", "gate", "<= 0.005", "<= 0.006"),
    ("allow-south", "contrast", "d8 > f + g", "d8 > g"),
    ("absolute-change", "contrast", "d16 - rows[16, 16, 90, 16]", "abs(d16 - rows[16, 16, 90, 16])"),
    ("one-guard", "contrast", "16] - 2 * g", "16] - g"),
)


def probe(body, mode):
    trial = ModuleType("experiments.hc_trial")
    trial.__package__ = "experiments"
    trial.__file__ = str(SOURCE.resolve())
    exec(compile(body, str(SOURCE), "exec"), trial.__dict__)
    trial.freeze()
    if mode == "forecast":
        result = trial.predict(8, 32, 90, (14, 28))
        if not np.isfinite(result).all():
            raise ValueError("nonfinite probe")
        return np.max(np.abs(result - REFERENCE))
    if mode == "gate":
        return trial.misses((0.005 - 5e-9, -0.0052, 0.003)) != ["delta", "A"]
    f, g = trial.gd.F, trial.gd.GUARD
    rows = {
        (4, 64, 90, 10): 3 * f // 4,
        (8, 64, 90, 10): f // 2,
        (8, 32, 90, 14): f // 2,
        (8, 32, 90, 28): f // 2,
        (16, 16, 90, 20): 0,
        (32, 8, 90, 28): 0,
    }
    for other in (f // 10, -(3 * f // 200 + g + 1)):
        rows[16, 16, 90, 16] = other
        failed = {k for k, ok in trial.contrasts(rows).items() if not ok}
        if failed != {"L8_reversal", "window"}:
            return True
    return False


def main():
    source = SOURCE.read_text(encoding="utf-8")
    kills = 0
    for name, mode, old, new in EDITS:
        if source.count(old) != 1 or probe(source, mode) > 1e-8:
            raise ValueError(f"ambiguous edit or clean mismatch {name}")
        err = probe(source.replace(old, new), mode)
        killed = err > 1e-8
        kills += int(killed)
        msg = f"max_abs={err:.8g}" if mode == "forecast" else f"changed={int(err)}"
        print(name, "clean=PASS", msg, "KILL" if killed else "SURVIVED")
    print(f"XB-8c mutants {kills}/{len(EDITS)}")
    return int(kills != len(EDITS))


if __name__ == "__main__":
    raise SystemExit(main())
