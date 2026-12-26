"""YC header membership and trusted fixture inputs for local replay."""

from dataclasses import replace

import pytest

from simtheory import coupled_ledger as CL
from simtheory import coupled_publication as pub
from simtheory import ledger as L


@pytest.mark.parametrize("name,n", [("packet", 1000), ("charged", 6), ("sheet", 1000), ("random", 200)])
def test_pinned_headers_without_stepping(name, n, monkeypatch):
    def forbidden(*args):
        pytest.fail("header authentication advanced the state")

    monkeypatch.setattr(CL, "_transition", forbidden)
    initial, headers = pub.load(name)
    assert len(headers) == n + 1
    assert headers[0] == CL.genesis(initial)
    assert pub.bind(headers[-3:], headers[-1].hash()) == headers[-3:]


def test_reference_snapshots():
    states, headers = pub.prepare("charged")
    assert len(states) == len(headers) == 7
    assert [s.state_root() for s in states] == [h.state_root for h in headers]
    assert states[-1].em.ex[11][4] == -1


def test_binding_and_detachment():
    _, headers = pub.load("charged")
    tip = headers[-1].hash()
    for bad in ((), headers[:-1], headers[1::2], headers + headers[-1:]):
        with pytest.raises(L.InvalidBlock):
            pub.bind(bad, tip)
    for pin in (L.ZERO32, headers[-1].state_root):
        with pytest.raises(L.InvalidBlock):
            pub.bind(headers, pin)
    with pytest.raises(L.InvalidBlock):
        pub.bind(headers, bytearray(tip))  # type: ignore[arg-type]
    detached = pub.bind(headers, tip)
    object.__setattr__(headers[0], "state_root", L.ZERO32)
    assert detached[0].hash() == detached[1].parent_hash


@pytest.mark.parametrize("edit", [
    {"parent_hash": L.ZERO32}, {"ruleset": CL.V03}, {"height": 2}, {"producer": bytes([1]) * 32},
])
def test_rehashed_bad_pair(edit):
    _, headers = pub.load("charged")
    child = replace(headers[1], **edit)
    with pytest.raises(L.InvalidBlock):
        pub.bind([headers[0], child], child.hash())


def test_rehashed_bad_genesis_link():
    _, headers = pub.load("charged")
    bad = replace(headers[0], parent_hash=L.ZERO32)
    with pytest.raises(L.InvalidBlock):
        pub.bind([bad], bad.hash())


@pytest.mark.parametrize("file", ["stdout.txt", "charged.hex", "charged.chain"])
def test_pinned_fixture_damage(file, tmp_path, monkeypatch):
    for name in ("stdout.txt", "charged.hex", "charged.chain"):
        raw = (pub._DATA / name).read_bytes()
        (tmp_path / name).write_bytes(raw + (b"00" if name == file else b""))
    monkeypatch.setattr(pub, "_DATA", tmp_path)
    with pytest.raises(L.InvalidBlock):
        pub.load("charged")
