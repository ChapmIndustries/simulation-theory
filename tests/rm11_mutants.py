"""Execute one in-memory mutant against one behavioral regression in a fresh process."""

import sys
from importlib import import_module
from importlib.machinery import SourceFileLoader
from pathlib import Path
from types import CodeType
from unittest.mock import patch

import pytest

CASES = [
    ("4478, 200", "4578, 200", "atomizations"),
    ("4411, 230", "4421, 230", "atomizations"),
    ("5117, 255", "5130, 255", "atomizations"),
    ("2789, 255", "2799, 255", "atomizations"),
    ("2114, 255", "2164, 255", "atomizations"),
    ("- 691 * S", "- 601 * S", "atomizations"),
    ("angle += _twist(u, v, axis)", "angle += 0", "primary_and_torsion"),
    ("if h == k:", "if h == k == -1:", "shared_h_blocked_and_core"),
    ("core = base + nearest(5117 * occ, 1000)", "core = 0", "shared_h_blocked_and_core"),
    ("4800 if kinds == 1 else 5000", "4800 if kinds == 1 else 4000", "competing_arms"),
    ("6500 * w", "0 * w", "competing_arms"),
    ("penalty = 5800", "penalty = 5000", "competing_arms"),
    ("for other in dependent:", "for other in dependent[:0]:", "local_differences"),
    ("kick[j][k] -= diff", "kick[j][k] += diff", "local_differences"),
    ("for k in range(3):\n                diff = 0", "for k in range(2):\n                diff = 0", "local_differences"),
    ("sub.scale(j, N - 1)", "sub.scale(j, N)", "step_oracle"),
    ("counts = schedule(frame)", "counts = (N,) * len(frame.x)", "step_oracle"),
    ("\n    offset = sum(", "\n    offset = 0 * sum(", "step_oracle"),
    ("if any(b.dot(d, d) > SKIN * SKIN for d in moved):", "if False:", "contact"),
    ("for value in self.energies + self.bounds:", "for value in self.energies:", "posting_domain_and_authentication"),
    ("or receipt != self.audit_block(state)", "or receipt.state != self.audit_block(state).state", "posting_domain_and_authentication"),
    ("sub.scale(evaluate(prev).kick, 2)", "sub.scale(evaluate(prev).kick, 1)", "step_oracle"),
    ("if check_genesis and frame.tick == 0 and energies[0] != state.reference:", "if False:", "posting_domain_and_authentication"),
    ("for a in energies):", "for a in energies[-1:]):", "band"),
    ("-139, 1996", "-138, 1996", "corners"),
    ("1996, -406", "1900, -406", "stars"),
    ("1996, -406", "1996, 406", "stars"),
    ("z = S - y", "z = S - x", "stars"),
    ("U * x * y", "U * y * y", "stars"),
    ("1000 * S**4", "1001 * S**4", "stars"),
    ("for center in pair:", "for center in pair[:1]:", "stars"),
    ("oh.get(center, []):", "oh.get(center, [])[:1]:", "stars"),
    ("i if sp[i] == H else j", "j if sp[i] == H else i", "stars"),
    ("for pair in hh:", "for pair in hh[:1]:", "stars"),
    ("for axis in range(3):", "for axis in range(2):", "stars"),
    ("_term(lo, y) - _term(hi, y)", "_term(hi, y) - _term(lo, y)", "stars"),
    ("_term(x, lo) - _term(x, hi)", "_term(x, hi) - _term(x, lo)", "stars"),
    ("kick[j][axis] -= diff", "kick[j][axis] += diff", "stars"),
    ("value += _term(x, y)", "value += 0", "stars"),
    ("if kind < 2}", "if kind < 1}", "stars"),
    ("return sum(_term(", "return 2 * sum(_term(", "stars"),
    ("_occ(1, edges[c])) for", "_occ(0, edges[c])) for", "stars"),
    ("axis, -1))", "axis, -2))", "stars"),
    ("evaluated.bonds)", "())", "stars"),
]


def main(number: int) -> None:
    if not 1 <= number <= len(CASES):
        raise ValueError("invalid mutant")
    module = "coordination" if number <= 15 else ("blocks" if number <= 24 else "transfer")
    target = f"simtheory.contracts.reactive_md.{module}"
    src = Path("src/simtheory/contracts/reactive_md") / (module + ".py")
    before, after, case = CASES[number - 1]
    text = src.read_text(encoding="utf-8")
    start = text.index("# ReactiveMD v0.8.") if module == "coordination" else 0
    if target in sys.modules or text.count(before, start) != 1:
        raise ValueError("stale import or ambiguous edit")
    print(number, module, repr(before), "->", repr(after), case, flush=True)
    changed = text[:start] + text[start:].replace(before, after)
    original = SourceFileLoader.get_code
    loaded = False

    def get_code(loader: SourceFileLoader, fullname: str) -> CodeType | None:
        nonlocal loaded
        if fullname == target:
            loaded = True
            return compile(changed, str(src), "exec")
        return original(loader, fullname)

    # Install before importing the package so named laws bind the changed functions.
    with patch.object(SourceFileLoader, "get_code", get_code):
        import_module(target)
    if not loaded:
        raise RuntimeError("mutant not loaded")
    suite = "transfer" if module == "transfer" else "rm11"
    raise SystemExit(pytest.main(["-q", "--tb=short", f"tests/test_reactive_md_{suite}.py::test_" + case]))


if __name__ == "__main__":
    main(int(sys.argv[1]))
