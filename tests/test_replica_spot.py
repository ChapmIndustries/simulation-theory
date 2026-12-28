"""Real TCP round trips, non-advancement, trial controls and count checks."""

import socket
import sys
from concurrent.futures import ThreadPoolExecutor
from dataclasses import replace
from fractions import Fraction
from itertools import combinations

import pytest

from experiments import replica_runner as rr
from simtheory import replica_core as core
from simtheory import em_spot as spot
from simtheory import spot_trials as trials


def test_clean_chain_keeps_full_producer_trajectory():
    live = rr.run_spot(trials.Session(16, 3, 16))
    full, data = rr.run(rr.Job("em", 16, 3))
    assert live["producer_pid"] != live["replica_pid"]
    assert live["wall_ns"] > live["verify_ns"] > 0
    assert live["wall_ns"] > live["produce_ns"] > 0
    assert live["received"] == 3 * 74
    assert live["root"] != live["flat"] == full.root == rr.replay(data)[1]
    assert "trial_key" not in live


def test_one_bad_cell_on_loopback_and_repeat():
    world = rr.start("em", 16).world
    good = world.step()
    changed, errors = trials.corrupt(good, 0, 1)
    assert errors == {0}
    assert changed.bz[0][0] == good.bz[0][0] ^ 1
    assert sum(x != y for a, b in zip(good.grids(), changed.grids())
               for left, right in zip(a, b) for x, y in zip(left, right)) == 1
    candidate = spot.successor(spot.genesis(spot.Tree(world)), spot.Tree(changed))

    # Force a hit in an explicitly deterministic test of the first disposable fork.
    # The registered live experiment never selects its private key this way.
    key = next(i.to_bytes(32, "big") for i in range(10000)
               if spot.sample(candidate, 1, trials.trial_nonce(i.to_bytes(32, "big"), 0)) == (0,))
    result = rr.run_spot(trials.Session(16, 2, None, key))
    assert result["repeat"] and result["proposals"] == 14
    assert result["rows"][0]["hits"] >= 1
    assert result["flat"] == good.step().state_root().hex()
    first = rr.run_spot(trials.Session(16, 2, None))
    replay = rr.run_spot(trials.Session(16, 2, None, bytes.fromhex(first["trial_key"])))
    assert not first["repeat"]
    for field in ("transcript_sha256", "root", "flat", "rows", "proposals"):
        assert first[field] == replay[field]


@pytest.mark.parametrize("bad_link", [False, True])
def test_bad_opening_or_link_ends_live_session_without_advancing(bad_link):
    world = rr.start("em", 16).world
    old, new = spot.Tree(world), spot.Tree(world.step())
    tip = spot.genesis(old)
    child = spot.successor(tip, new)
    with rr.connection(["--size", "16", "--sample", "8", "--blocks", "2"]) as (_, sock, stream):
        assert rr.receive(stream) == b"G" + tip.encode()
        if bad_link:
            sock.sendall(rr.frame(replace(child, parent=bytes(32)).encode()))
        else:
            sock.sendall(rr.frame(child.encode()))
            challenge = rr.receive(stream)
            assert len(challenge) == 33 and challenge.startswith(b"C")
            proof = spot.openings(old, new, spot.sample(child, 8, challenge[1:]))
            sock.sendall(rr.frame(proof + b"extra"))
        assert rr.receive(stream) == b"R" + tip.hash()
        assert stream.read(1) == b""


def test_distribution_against_enumeration_and_quantile_edges():
    for m in range(9):
        for k in range(1, 9):
            choices = list(combinations(range(8), k))
            assert trials.probability(8, m, k) == Fraction(sum(min(c) < m for c in choices), len(choices))
    assert trials.band(500, Fraction(0)) == (0, 0)
    assert trials.band(500, Fraction(1)) == (500, 500)
    assert trials.band(1, Fraction(1, 200)) == (0, 0)
    assert trials.band(1, Fraction(199, 200)) == (0, 1)
    assert trials.band(10, Fraction(1, 2)) == (1, 9)


def test_live_mismatch_has_no_second_draw(monkeypatch):
    """A fixed test entropy source forces a sampled hit after the real header."""
    state = rr.start("em", 16).world
    fork, _ = trials.corrupt(state.step(), 0, 1)
    old, new = spot.Tree(state), spot.Tree(fork)
    parent = spot.genesis(old)
    child = spot.successor(parent, new)
    nonce = next(bytes([b]) * 32 for b in range(256) if 0 in spot.sample(child, 16, bytes([b]) * 32))
    events = []
    decode = spot.decode

    def inspect_header(tip, raw):
        result = decode(tip, raw)
        events.append(result)
        return result

    def draw(length):
        assert length == 32 and events == [child]
        events.append("draw")
        return nonce

    producer, worker = socket.socketpair()
    monkeypatch.setattr(rr.socket, "create_connection", lambda *args, **kw: worker)
    monkeypatch.setattr(rr.secrets, "token_bytes", draw)
    monkeypatch.setattr(spot, "decode", inspect_header)
    producer.settimeout(5)
    with ThreadPoolExecutor(1) as pool, producer, producer.makefile("rb") as stream:
        task = pool.submit(rr.spot_worker, 0, trials.Session(16, 2, 16))
        assert rr.receive(stream) == b"G" + parent.encode()
        producer.sendall(rr.frame(child.encode()))
        assert rr.receive(stream) == b"C" + nonce
        producer.sendall(rr.frame(spot.openings(old, new, spot.sample(child, 16, nonce))))
        assert rr.receive(stream) == b"M" + parent.hash()
        assert stream.read(1) == b""
        task.result(timeout=5)
    assert events.count("draw") == 1


def test_plan_pin_and_mode_guards(tmp_path, monkeypatch):
    for args in [(16, 2, 1, bytes(32)), (16, 2, None, b"x"), (32, 0, 1), (17, 2, 1), (64, 2, False)]:
        with pytest.raises(ValueError):
            trials.Session(*args)
    for flags in (["--law", "radiate"], ["--trial-key", "00" * 32], ["--fault", "reorder"]):
        monkeypatch.setattr(sys, "argv", ["runner", "--sample", "1", *flags])
        with pytest.raises(SystemExit) as exc:
            rr.main()
        assert exc.value.code == 2
    plan = tmp_path / "plan"
    plan.write_bytes(rr.SPOT_PLAN.read_bytes() + b" ")
    monkeypatch.setattr(core, "SPOT_PLAN", plan)
    with pytest.raises(ValueError, match="registration"):
        rr.run_spot(trials.Session(16, 1, 1))
