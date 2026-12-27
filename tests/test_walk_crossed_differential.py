"""FB harness tests. Detect missing work and exact changes invisible to probabilities."""

from pathlib import Path

import numpy as np
import pytest

from experiments import walk_crossed_differential as fb
from experiments import walk_crossed_ref_mutants as mut
from impl import walk_crossed_ref as ref


def blank():
    # Small synthetic comparator fixture. No physical initialization.
    state = {(x, y): (ref.ZERO,) * 4 for x in (-1, 0) for y in (-1, 0)}
    return state, np.zeros((4, 2, 2, 128), dtype=object)


def test_corner_entries_exact_and_multiple():
    s, a = blank()
    big = 2**300 + 7
    s[0, 0] = (ref.ZERO,) * 3 + (ref.ZERO[:-1] + (big,),)
    a[3, 1, 1, 127] = big
    assert fb.compare(2, s, a) == fb.Delta(2048, 0)
    a[3, 1, 1, 127] += 1
    assert fb.compare(2, s, a).first == f"X=0 Y=0 slot=S k=127 ref={big} prod={big + 1}"
    a[0, 0, 0, :2] = [7, -7]
    a[2, 1, 0, 81] = big
    assert fb.compare(2, s, a) == fb.Delta(2048, 4, "X=-1 Y=-1 slot=E k=0 ref=0 prod=7")


def test_no_equivalence_by_phase_or_shift():
    s, a = blank()
    s[0, -1] = (ref.ZERO, (6,) + ref.ZERO[1:], ref.ZERO, ref.ZERO)
    a[1, 0, 1, 0] = -6
    assert fb.compare(2, s, a).unequal == 1
    a[1, 0, 1, 0] = 0
    a[1, 1, 0, 0] = 6
    assert fb.compare(2, s, a).unequal == 2


def test_malformed_is_not_a_kill():
    s, a = blank()
    with pytest.raises(ValueError):
        fb.compare(2, s, a[..., :127])
    with pytest.raises(ValueError):
        fb.compare(2, s, a.astype("int64"))
    a[0, 0, 0, 0] = False
    with pytest.raises(TypeError):
        fb.compare(2, s, a)
    a[0, 0, 0, 0] = 0
    s[0, 0] = (ref.ZERO,) * 3 + ((False,) + ref.ZERO[1:],)
    with pytest.raises(TypeError):
        fb.compare(2, s, a)
    s[0, 0] = (ref.ZERO,) * 3 + (ref.ZERO[:-1],)
    with pytest.raises(ValueError):
        fb.compare(2, s, a)
    s.pop((0, 0))
    with pytest.raises(ValueError):
        fb.compare(2, s, a)


def test_counts_and_no_skipped_ticks():
    c = fb.Counts()
    c.record(0, fb.Delta(8, 3, "launch"))
    c.record(1, fb.Delta(8, 0))
    c.record(2, fb.Delta(8, 5, "later"))
    assert c == fb.Counts(1, 2, 24, 1, 1, 8, "t=0 launch")
    for t in (2, 4):
        with pytest.raises(ValueError, match="nonconsecutive"):
            c.record(t, fb.Delta(8, 0))


def synthetic_rows():
    result = []
    for case in ref.CASES:
        n = 6 * case.w
        gauges = {g: fb.Counts(1, n, (n + 1) * case.L**2 * 512) for g in "AB"}
        result.append((case, gauges, n + 1, 0, None))
    return result


def test_enforce_coverage_and_verdict():
    rows = synthetic_rows()
    assert fb.report(rows) == 0
    with pytest.raises(ValueError):
        fb.report(rows[:-1])
    with pytest.raises(ValueError):
        fb.report(rows[::-1])
    rows[-1][1]["B"].compared -= 1
    with pytest.raises(ValueError):
        fb.report(rows)
    rows = synthetic_rows()
    del rows[-1][1]["A"]
    with pytest.raises(ValueError):
        fb.report(rows)
    rows = synthetic_rows()
    rows[-1] = (*rows[-1][:3], 1, 120)
    assert fb.report(rows) == 1
    rows = synthetic_rows()
    rows[-1][1]["B"].unequal = 1
    assert fb.report(rows) == 1


def test_freeze_and_single_edits(monkeypatch):
    fb.verify()
    source = Path(ref.__file__).read_text(encoding="utf-8")
    assert len(mut.EDITS) >= 12
    assert all(source.count(old) == 1 and old != new for *_, old, new in mut.EDITS)
    with pytest.raises(ValueError):
        mut.variant(source, "ambiguous", "return", "pass")
    monkeypatch.setitem(fb.PINS, "impl/walk_crossed_ref.py", "0" * 64)
    with pytest.raises(ValueError, match="pin mismatch"):
        fb.verify()


@pytest.mark.parametrize("gauge", ["A", "B"])
def test_real_short_prefix(gauge):
    assert mut.probe(ref, 1, gauge, 2) is None


def test_mutation_errors_propagate(monkeypatch):
    def broken(*args):
        raise ArithmeticError("fault")

    monkeypatch.setattr(ref, "step", broken)
    with pytest.raises(ArithmeticError, match="fault"):
        mut.probe(ref, 8, "A", 1)
