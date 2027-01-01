"""Run one-source-fault experiments on fresh in-memory modules, leaving files unchanged."""

from __future__ import annotations

import importlib
import inspect
import sys
from pathlib import Path
from types import ModuleType

import pytest

from simtheory.contracts import chemistry_em as ce

MUTANTS = (
    ("charge weight", "2 * a * c", "a * c"),
    ("negative carrier sign", "q * IMPULSE * fx", "abs(q) * IMPULSE * fx"),
    ("wrong y gather", "em.ey[j][k] * w", "em.ey[j][i] * w"),
    ("x path lost", "(*_weights(y, n), *_weights(v, n))", "_weights(y, n)"),
    ("y current reversed", "q * dy * w", "-q * dy * w"),
    ("seam direction", "if d > 0 else (lo - stop)", "if d > 0 else (stop - lo)"),
    ("Ampere sign", "new.ex[j][i] -= jx", "new.ex[j][i] += jx"),
    ("no chemical force", "b.plus(self.chemical.kick, self.electric)", "self.electric"),
    ("shadow sign", "raw - Fraction(G * cross", "raw + Fraction(G * cross"),
    ("omit potential", "v = Fraction(f.potential, b.U)", "v = Fraction(0)"),
    ("field work halved", "Fraction(G * delivered, SCALE)", "Fraction(G * delivered, 2 * SCALE)"),
    ("no support rounding", "- defect * (y + old.ey[j][r])", "- 0 * (y + old.ey[j][r])"),
    ("ignore Gauss", "if any(any(row) for row in em.gauss_residuals()):", "if False:"),
    ("open energy gate", "abs(energy.total - reference) > band", "False"),
    ("identity omitted", "h.update(bytes(q + 1 for q in self.labels))", "h.update(b'')"),
    ("band omitted", "self.band.numerator, self.band.denominator", "0, 1"),
)


def probe(src: str) -> list[str]:
    # Compile and import outside the catch block. A syntax or import failure never counts.
    module = ModuleType("_rm37_probe")
    sys.modules[module.__name__] = module
    exec(compile(src, "<rm37_probe>", "exec"), vars(module))
    failures: list[str] = []
    for suite in ("test_chemistry_em", "test_chemistry_em_transport"):
        tests = importlib.import_module(suite)
        with pytest.MonkeyPatch.context() as mp:
            mp.setattr(tests, "ce", module)
            for key, fn in inspect.getmembers(tests, inspect.isfunction):
                if key.startswith("test_"):
                    try:
                        fn()
                    except (AssertionError, ValueError, TypeError, OverflowError, pytest.fail.Exception) as exc:
                        failures.append(f"{key}/{type(exc).__name__}")
    return failures


def main() -> None:
    if not __debug__:
        raise RuntimeError("assertions required")
    src = Path(ce.__file__).read_text()
    clean = probe(src)
    if clean:
        raise RuntimeError(clean)
    print("unmodified baseline clean")
    killed = 0
    for name, old, new in MUTANTS:
        if src.count(old) != 1:
            raise ValueError(name)
        failures = probe(src.replace(old, new))
        killed += bool(failures)
        print(name, len(failures), failures[0] if failures else "SURVIVED")
    print(f"killed {killed}/{len(MUTANTS)}")
    if killed != len(MUTANTS):
        raise SystemExit(1)


if __name__ == "__main__":
    main()
