"""VC and WC in-memory mutation tests. Run from repo root with PYTHONPATH=src:."""

from __future__ import annotations

import sys
from pathlib import Path
from types import ModuleType
from unittest.mock import patch

from simtheory.quantum import h2_curve, heh_draft

TEST = Path("tests/test_heh.py")
CHANGES = (
    ("He attraction", h2_curve, "_h(a, (0, 0))", "_h(a, (0,))", "atomic"),
    ("nuclear charge", h2_curve, "None], ij], 2 / r", "None], ij], 1 / r", "atomic"),
    ("molecular charge", h2_curve, "(a, (0, 0, r))", "(a, (0, r))", "atomic"),
    ("He exponent", h2_curve, "6.36242139", "6.26242139", "atomic"),
    ("Coulomb index", h2_curve, "rj,sl->ijkl", "rj,sl->ikjl", "atomic"),
    ("half concurrence", h2_curve, "2 * abs(a*d", "1 * abs(a*d", "spectrum"),
    ("pair phase", h2_curve, "2 * atan2(d[1-i]", "-2 * atan2(d[1-i]", "spectrum"),
    ("open shell", h2_curve, "atan2(v[1], v[0])", "0.0", "spectrum"),
    ("XX omission", heh_draft, "p[3, 1] = tc.PARITY", "p[3, 1] = 0", "weights"),
    ("crossed X", heh_draft, "p[4, 2], p[5, 2] = tc.IZ", "p[4, 2], p[5, 2] = tc.ZI", "weights"),
    ("mixed parity", heh_draft, "p[7, 3] = tc.ZI, tc.PARITY", "p[7, 3] = tc.ZI, -tc.PARITY", "weights"),
    ("identity", heh_draft, "law.coeff[0] + est[0]", "est[0]", "weights"),
    ("witness sign", heh_draft, "p[2]-p[3]", "p[2]+p[3]", "weights"),
    ("inverse transpose", heh_draft, "inv(cal.T)", "inv(cal)", "delta"),
    ("calibration ignored", heh_draft, "+ var(cal, d, calibration)", "+ 0", "delta"),
    ("shot denominator", heh_draft, "(np.array(shots)-1)", "np.array(shots)", "delta"),
    ("shared response", heh_draft, '"gj,kgo->kjo", p, q', '"gj,kgo->kjo", f, q', "delta"),
    ("one-sided energy", heh_draft, "abs(self.error)", "self.error", "thresholds"),
    ("SEM relaxed", heh_draft, "self.sem > 0.0005", "self.sem > 0.005", "thresholds"),
    ("Pauli omitted", heh_draft, "abs(x) > 1 + 3*s", "x > 1 + 3*s", "thresholds"),
    ("witness equality", heh_draft, "self.witness - 3*self.witness_sem <= 1", "self.witness - 3*self.witness_sem < 1", "thresholds"),
    ("stretched ignored", heh_draft, "enumerate(self.points)", "enumerate(self.points[:1])", "thresholds"),
    ("cap equality", heh_draft, "bound >= 20", "bound > 20", "shots"),
    ("WC calibration", heh_draft, "(4096, 512, 512, 512)", "(4096, 256, 512, 768)", "wc_plan"),
    ("WC allocation", heh_draft, "10240, 1536, 5120", "10240, 5120, 1536", "wc_plan"),
    ("WC cap", heh_draft, "seconds >= 20", "seconds > 20", "wc_plan"),
    ("WC split cost", heh_draft, "seconds = subjobs *", "seconds = 1 *", "wc_plan"),
    ("WC energy label", heh_draft, '"E1", "E3", "E5"', '"E1", "E5", "E3"', "wc_plan"),
    ("WC eigenbasis", heh_draft, "np.arange(4)])).T", "np.arange(4)]))", "wc_spectral"),
    ("WC sign", heh_draft, "v * np.sign", "-v * np.sign", "wc_spectral"),
    ("WC SX inverse", heh_draft, "out.rz(-pi,", "out.rz(0.,", "wc_folding"),
    ("WC CZ unfolded", heh_draft, 'not in ("cz", "sx", "x")', 'not in ("sx", "x")', "wc_folding"),
    ("WC linear", heh_draft, "19., 2., -5.", "19., 2., 5.", "wc_delta"),
    ("WC quadratic", heh_draft, "15., -10., 3.", "15., -10., -3.", "wc_delta"),
    ("WC ignore shared gradients", heh_draft, "np.outer(LINEAR,", "np.outer(abs(LINEAR),", "wc_delta"),
    ("WC biased scale", heh_draft, "errors = x[:3]", "errors = f[:3]", "wc_delta"),
    ("WC witness covariance", heh_draft, "w[3] = w[1] - w[2]", "w[3] = w[1] + w[2]", "wc_delta"),
    ("WC XX orientation", heh_draft, "float(x[4] @ tc.PARITY)", "float(x[4] @ tc.ZI)", "wc_delta"),
    ("WC loose SEM", heh_draft, "self.sem > 0.0016", "self.sem > 0.002", "wc_rule"),
    ("WC witness equality", heh_draft, "self.xx - 3*self.witness_sem <= 1", "self.xx - 3*self.witness_sem < 1", "wc_rule"),
    ("WC absolute XX", heh_draft, "abs(self.xx) >", "self.xx >", "wc_rule"),
    ("WC omit stretch", heh_draft, "enumerate(points) for reason", "enumerate(points[:1]) for reason", "wc_rule"),
)


def run() -> None:
    if not __debug__:
        raise RuntimeError("assertions required")
    checks = ModuleType("vc_checks")
    exec(compile(TEST.read_bytes(), str(TEST), "exec"), checks.__dict__)
    for case in sorted({item[-1] for item in CHANGES}):
        getattr(checks, "test_" + case)()
        print("control passed", case)
    kills = 0
    for label, module, before, after, case in CHANGES:
        if module.__file__ is None:
            raise RuntimeError("source unavailable")
        path = Path(module.__file__)
        code = path.read_text(encoding="utf-8")
        if code.count(before) != (2 if label == "one-sided energy" else 1):
            raise ValueError(label)
        mutant = ModuleType("vc_mutant")
        attr = "m" if module is h2_curve else "vc"
        with patch.dict(sys.modules, {mutant.__name__: mutant}), patch.object(checks, attr, mutant):
            exec(compile(code.replace(before, after, 1), str(path), "exec"), mutant.__dict__)
            try:
                getattr(checks, "test_" + case)()
            except AssertionError as exc:
                tb = exc.__traceback__
                while tb is not None and tb.tb_next is not None:
                    tb = tb.tb_next
                if tb is None or tb.tb_frame.f_code.co_filename != str(TEST):
                    raise
                kills += 1
                print("KILLED", label, before, "=>", after, "by", case, tb.tb_lineno)
            else:
                print("SURVIVED", label)
    print("behavioral assertion kills", kills, "of", len(CHANGES))
    if kills != len(CHANGES):
        raise SystemExit(1)


if __name__ == "__main__":
    run()
