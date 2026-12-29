"""Single-fault source mutants. A kill requires changed observable behaviour.

Each replacement must match exactly once. The same probe must pass on
the original and fail on the mutant. Unexpected exceptions fail the test.
No files are modified by these experiments.
"""

from pathlib import Path
from types import SimpleNamespace

import pytest

from experiments import availability_square as run
from simtheory import data_availability as mc
from simtheory import square_proofs as sq
from simtheory.contracts import availability_square as rs


def flip(data, pos):
    buf = bytearray(data)
    buf[pos] ^= 1
    return bytes(buf)


def rejected(fn, *args):
    try:
        fn(*args)
    except ValueError:
        return True
    return False


@pytest.fixture(scope="module")
def cases():
    _, child, image = run.fixture(16)
    slab = image[32:]
    prior = mc.Publication(child, slab).offer
    pub = sq.Publication(prior, slab)
    words = pub.views[0]
    bad = sq.Publication.commit(prior, (*words[:-1], flip(words[-1], 0)))
    wrong = sq.Publication(prior, flip(slab, 0))
    split = sq.Publication.commit(prior, words, wrong.views[0])
    high = sq.Publication.commit(prior, (b"\x00\x00\x01"*1280,)*16)
    req = sq.query(pub.offer, 2, bytes(32))
    light = pub.light(req)
    all_req = sq.query(high.offer, 16, bytes(32))
    evidence = bad.axis_proof(1, 3)
    clean = pub.axis_proof(0, 0)
    conflict = split.conflict(0, 0)
    return {
        "request key": lambda m: rejected(m.sample, pub.offer, flip(req, 9)),
        "request tag": lambda m: rejected(m.sample, pub.offer, flip(req, 0)),
        "boolean draw": lambda m: rejected(m.query, pub.offer, True, bytes(32)),
        "draw population": lambda m: any(
            m.sample(pub.offer, sq.query(pub.offer, 1, bytes([i])*32))[0] >= 4 for i in range(16)
        ),
        "row path": lambda m: not m.check(pub.offer, req, flip(light, rs.SHARE)),
        "column path": lambda m: not m.check(pub.offer, req, flip(light, -1)),
        "source domain": lambda m: not m.check(high.offer, all_req, high.light(all_req)),
        "proof tag": lambda m: not m.verify_axis(bad.offer, flip(evidence, 0)),
        "proof anchor": lambda m: not m.verify_axis(pub.offer, evidence),
        "honest axis": lambda m: not m.verify_axis(pub.offer, clean),
        "parity coordinates": lambda m: not m.verify_axis(pub.offer, clean),
        "bad source evidence": lambda m: m.verify_axis(high.offer, high.axis_proof(1, 0)),
        "same crossing": lambda m: not m.verify_conflict(pub.offer, pub.conflict(0, 0)),
        "crossing path": lambda m: not m.verify_conflict(split.offer, flip(conflict, -1)),
        "square pin": lambda m: rejected(m.pin, split.offer, words),
        "legacy pin": lambda m: rejected(m.pin, wrong.offer, wrong.views[0]),
        "extra parity": lambda m: rejected(m.recover, bad.views[0], 2),
        "field reduction": lambda m: m.parity((b"\x01\x00\x00"*1280, bytes(rs.SHARE)))[0]
                                     == b"\x00\x00\x01"*1280,
    }


FAULTS = {
    "request key": (sq, "or key != offer.key()", ""),
    "request tag": (sq, 'tag != b"ODQ3" or ', ""),
    "boolean draw": (sq, "type(q) is not int or ", ""),
    "draw population": (sq, "w & (d*d-1)", "w & (d-1)"),
    "row path": (sq, "if not _opens(offer, 0,", "if False and not _opens(offer, 0,"),
    "column path": (sq, "if not _opens(offer, 1,", "if False and not _opens(offer, 1,"),
    "source domain": (sq, "rs.valid(v, r < d//2 and c < d//2)", "rs.valid(v)"),
    "proof tag": (sq, 'tag != b"ODA3" or ', ""),
    "proof anchor": (sq, "if _fold(root, a*d+i,", "if False and _fold(root, a*d+i,"),
    "honest axis": (sq, "return expected != right", "return expected == right"),
    "parity coordinates": (sq, "rs.parity(values), k", "rs.parity(values), 0"),
    "bad source evidence": (sq, "rs.valid(v, i < k)", "rs.valid(v)"),
    "same crossing": (sq, "return words[0] != words[1]", "return True"),
    "crossing path": (sq, "if not _opens(offer, a,", "if False and not _opens(offer, a,"),
    "square pin": (sq, "if Publication.commit(offer.legacy,", "if False and Publication.commit(offer.legacy,"),
    "legacy pin": (sq, "return mc.pin(offer.legacy, slab)", "return bytes(32) + slab"),
    "extra parity": (rs, "if encode(slab, k) != full:", "if False:"),
    "field reduction": (rs, "P = 65_537", "P = 65_539"),
}


@pytest.mark.parametrize("name", list(FAULTS))
def test_kill(cases, name):
    real, match, fault = FAULTS[name]
    probe = cases[name]
    assert probe(real), "original failed"
    source = Path(real.__file__).read_text(encoding="utf-8")
    assert source.count(match) == 1, "mutation site changed"
    scope = {"__name__": real.__name__, "__package__": real.__package__}
    exec(compile(source.replace(match, fault), "<OD mutant>", "exec"), scope)
    assert not probe(SimpleNamespace(**scope)), f"survived: {name}"
