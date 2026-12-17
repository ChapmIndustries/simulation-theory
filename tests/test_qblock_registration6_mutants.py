"""Each mutation has one exact observable result. Exceptions outside Reject propagate."""

import importlib.util
import inspect
import sys

import pytest
from test_qblock_registration6 import D, demo, fail, fixture, outcome, pulse, q, r

A = "accepted"
S = "C6-REG-SCHEDULE"
O = "C6-REG-PROSPECTIVE"
CASES = [
    ("r.to_bytes() == raw", "True", "magic", r.FORMAT, A),
    ("type(raw) is bytes", "True", "mutable", r.FORMAT, A),
    ("type(n) is int and 0 <= n <= c.U64_MAX for n in nums", "0 <= n <= c.U64_MAX for n in nums", "bool", r.FORMAT, A),
    ("any(r.experiment_id)", "True", "zero", "C6-REG-ID", A),
    ("g.hash() == r.genesis_hash", "True", "order", "C6-REG-GENESIS", S),
    ("0 < r.horizon", "0 <= r.horizon", "empty", S, A),
    ("r.stride > 0", "r.stride > 1", "normal", A, S),
    ("r.horizon <= (c.U64_MAX", "1 <= (c.U64_MAX", "overflow", S, A),
    ("r.horizon <= (c.U64_MAX", "r.horizon < (c.U64_MAX", "edge", A, S),
    ('H(b"st-qb-c6-beacon", descriptor) == r.beacon_id', "True", "beacon", r.BEACON, A),
    ('H(b"st-qb-c6-policy", policy) == r.policy_digest', "True", "policy", r.POLICY, A),
    ("descriptor == self._descriptor", "True", "trust", r.BEACON, A),
    ("policy == ExperimentPolicy(r.experiment_id, r.horizon).to_bytes()", "True", "unsupported", r.POLICY, A),
    ("r.anchor_index < r.start_pulse", "r.anchor_index <= r.start_pulse", "anchor", r.ANCHOR, A),
    ("value == r.anchor_value", "True", "value", r.ANCHOR, A),
    ("proof in trusted", "True", "untrusted", r.PUB, A),
    ("b <= d", "b < d", "normal", A, O),
    ("e < f", "e <= f", "equal", O, A),
    ("e < f", "e and f", "late", O, A),
    ("b <= d", "b and d", "early", O, A),
    ("m.shots == q.SHOTS", "True", "shots", r.POLICY, A),
    ("== list(q.NEUTRAL)", "!= []", "short", r.POLICY, A),
    ("self._ids.setdefault", "self._ids.__setitem__", "duplicate", "C6-REG-DUPLICATE", r.PUB),
    ("h <= self.registration.horizon", "True", "wire", "C6-HORIZON", A),
    ("h <= self.registration.horizon", "True", "typed", "C6-HORIZON", "C5-RECORD"),
    ("outer.height == self.chain.quantum_height + 1", "True", "height", "C5-HEIGHT", "C6-HORIZON"),
    ("len(record) == c.RECORD_LEN", "True", "builder", "C5-FORMAT", "C6-HORIZON"),
    (
        "reason_code == 0, c.R_REASON)\n        return self._build",
        "reason_code >= 0, c.R_REASON)\n        return self._build",
        "reason",
        "C5-REASON",
        A,
    ),
    ("self._log.setdefault((r.hash(), height), data) == data", "True", "fork", "C6-ATTEMPT", A),
    ("self._blocked.add(r.hash())", "pass", "retry", "C5-BEACON-CONFLICT", A),
    ("rec.job_id == str(h)", "True", "job", "C6-ATTEMPT", A),
]


def probe(m, name):
    from dataclasses import replace

    from simtheory.quantum import qblock_chain5 as c

    _, man = demo.setup()
    kwargs = dict(
        zero=dict(experiment_id=bytes(32)),
        order=dict(genesis_hash=bytes(32), stride=0),
        empty=dict(horizon=0),
        overflow=dict(start_pulse=c.U64_MAX - 1),
        edge=dict(start_pulse=c.U64_MAX - 2),
        beacon=dict(beacon_id=bytes(32)),
        policy=dict(policy_digest=bytes(32)),
        trust=dict(desc=D[:32] + b"x" + D[33:]),
        unsupported=dict(policy_digest=q.H(b"st-qb-c6-policy", b"x")),
        anchor=dict(anchor_index=1001, anchor_value=pulse(1001)),
        value=dict(anchor_value=bytes(64)),
        equal=dict(bounds=(1, 2, 2, 4, 4, 5)),
        late=dict(bounds=(1, 2, 2, 5, 4, 6)),
        early=dict(bounds=(1, 3, 2, 3, 4, 5)),
        shots=dict(manifest=q.Manifest(man.circuits, 1)),
        short=dict(manifest=q.Manifest(man.circuits[:-1])),
    )
    calls = []

    def lookup(i):
        calls.append(i)
        if name == "retry" and len(calls) == 2:
            raise c.BeaconConflict()
        return pulse(i)

    book, a = fixture(m, lookup, **kwargs.get(name, {}))
    if name == "magic":
        a[0] = b"QRG5" + a[0][4:]
    if name == "mutable":
        a[0] = bytearray(a[0])
    if name == "bool":
        return replace(m.Registration.from_bytes(a[0]), stride=True).to_bytes()
    if name == "unsupported":
        a[4] = b"x"
    if name == "untrusted":
        book = m.MemoryRegistry(D, pulse)
    s = book.open(*a)
    if name == "duplicate":
        return book.open(*fixture(m, horizon=3)[1])
    if name == "retry":
        assert outcome(s.append_fail) == c.R_BEACON_CONFLICT
        return s.append_fail()
    if name == "reason":
        return s.append_fail(7)
    if name in ("job", "fork"):
        row = demo.reveal(s, pulse(1001))
        rec = q.Record.from_bytes(c.RevealRec.from_bytes(row[0]).record)
        if name == "job":
            rec = replace(rec, job_id="2")
        else:
            s.append_fail()
        return s.append_reveal(rec.to_bytes(), q.Sidecars(*row[1:]))
    if name in ("wire", "height", "typed", "builder"):
        t = s.append_fail().append_fail()
        if name in ("wire", "height"):
            return t.append(fail(t if name == "wire" else s))
        return t.append_reveal(b"" if name == "builder" else bytes(543), q.Sidecars(b"", b"", b""))


def load_copy(path, source):
    path.write_text(source)
    spec = importlib.util.spec_from_file_location(path.stem, path)
    module = importlib.util.module_from_spec(spec)
    sys.modules[path.stem] = module
    try:
        spec.loader.exec_module(module)
    finally:
        del sys.modules[path.stem]
    return module


@pytest.mark.parametrize("before,after,name,good,bad", CASES)
def test_mutation(tmp_path, before, after, name, good, bad):
    src = inspect.getsource(r)
    assert src.count(before) == 1 and good != bad
    assert outcome(lambda: probe(r, name)) == good
    control = load_copy(tmp_path / "control.py", src)
    assert outcome(lambda: probe(control, name)) == good
    mutant = load_copy(tmp_path / "mutant.py", src.replace(before, after))
    assert outcome(lambda: probe(mutant, name)) == bad
