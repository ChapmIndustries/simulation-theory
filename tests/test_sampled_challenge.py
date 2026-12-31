"""Executable worked examples, negative controls and registered scoring checks."""

import hashlib
import json
import socket
import struct
from concurrent.futures import ThreadPoolExecutor
from dataclasses import replace
from fractions import Fraction
from math import comb
from typing import Any

import pytest

from experiments import replica_runner as rr
from simtheory import challenge_bench as bench
from simtheory import challenge_detection as trials
from simtheory import em_spot as spot
from simtheory import sampled_challenge as lc
from simtheory import watcher_crossover
from simtheory.contracts.lattice_em import EMState
from simtheory.em_cone import EMCone


def flip(wire, offset):
    return wire[:offset] + bytes([wire[offset] ^ 1]) + wire[offset + 1:]


def rejected(fn, *args):
    try:
        fn(*args)
    except ValueError:
        return True
    return False


def fixed(child, index=0, *, hit=False):
    return next(i.to_bytes(32, "little") for i in range(4096)
                if (index in spot.sample(child, 16, i.to_bytes(32, "little"))) == hit)


def fixture(index=0, field=2):
    state = rr.start("em", 16).world
    gate = lc.FullCheckpoint(state)
    old = spot.Tree(state)
    clean = state.step()
    bad = clean.copy()
    bad.grids()[field][index // 16][index % 16] ^= 1
    tree = spot.Tree(bad)
    tip = spot.successor(gate.tip, tree)
    proof = gate.dispute(tip.encode(), rr.snapshot(bad))
    assert proof is not None
    return gate, old, clean, bad, tree, tip, proof


def waiting(width=3):
    gate, old, clean, bad, tree, tip, proof = fixture()
    session = lc.Window(gate, width, 16, draw=lambda n: fixed(tip))
    assert trials.submit(session, old, tree, tip)
    return session, gate, old, clean, bad, tree, tip, proof


@pytest.mark.parametrize("field", range(5))
@pytest.mark.parametrize("index", [0, 15, 255])
def test_every_field_wrap_and_cone_only(index, field, monkeypatch):
    gate, old, clean, bad, tree, child, wire = fixture(index, field)
    tag, tick, digest, i, *wanted = lc.FRAUD.unpack_from(wire)
    assert (tag, tick, digest, i) == (b"LC01", 1, child.hash(), index)
    assert wanted == [g[i // 16][i % 16] for g in clean.grids()]
    assert wire[lc.FRAUD.size:] == spot.openings(old, tree, (i,))
    assert len(wire) <= lc.MAX_FRAUD
    calls = []
    render = EMCone.render

    def record(self, *args):
        answer = render(self, *args)
        calls.append(self.stats)
        return answer

    def forbidden(*args):
        pytest.fail("local verification called a whole-grid operation")

    monkeypatch.setattr(EMCone, "render", record)
    for fn in ("validate", "step", "state_root"):
        monkeypatch.setattr(EMState, fn, forbidden)
    monkeypatch.setattr(spot, "Tree", forbidden)
    assert lc.check_fraud(gate.tip, child, wire)
    assert len(calls) == 1
    work = calls[0]
    assert (work.checkpoint_cells, work.cells_computed, work.donor_cells, work.bz_cells) == (13, 1, 5, 3)


def test_honest_output_never_proves_fraud():
    gate, old, clean, *_ = fixture()
    tree = spot.Tree(clean)
    child = spot.successor(gate.tip, tree)
    assert gate.dispute(child.encode(), rr.snapshot(clean)) is None
    header = lc.FRAUD.pack(b"LC01", 1, child.hash(), 0, *spot.OWNER.unpack(tree.owners[0]))
    fake = header + spot.openings(old, tree, (0,))
    assert not lc.check_fraud(gate.tip, child, fake)
    session = lc.Window(gate, 2, 1)
    assert trials.submit(session, old, tree, child)
    assert session.post(fake) == 0 and session.head == child


def test_recomputed_output_required():
    gate, _, _, _, _, child, wire = fixture()
    for i in range(5):
        forged = flip(wire, lc.FRAUD.size - 40 + i * 8)
        assert not lc.check_fraud(gate.tip, child, forged)


def test_bind_envelope_and_header():
    gate, _, _, _, _, child, wire = fixture()
    for offset in (0, 4, 12, 43, 44, 47):
        assert not lc.check_fraud(gate.tip, child, flip(wire, offset))
    for foreign in (replace(child, root=bytes(32)), replace(child, height=2),
                    replace(child, parent=bytes(32))):
        assert not lc.check_fraud(gate.tip, foreign, wire)
    wrong_parent = replace(gate.tip, parent=b"!" * 32)
    assert not lc.check_fraud(wrong_parent, child, wire)


def test_paths_sizes_and_no_side_effects():
    session, gate, old, _, _, _, child, wire = waiting()
    start = lc.FRAUD.size
    cut = start + len(old.proof(spot.footprint(16, (0,))))
    pending = session.pending
    for at in (start, start + 520, cut - 1, cut, cut + 40, len(wire) - 1):
        assert not lc.check_fraud(gate.tip, child, flip(wire, at))
        assert session.post(flip(wire, at)) == 0
        assert session.pending == pending
    malformed: Any  # Intentionally include non-bytes in the rejection cases.
    for malformed in (None, b"", bytearray(wire), wire[:start], wire[:-1], wire + b"x",
                      wire + bytes(lc.MAX_FRAUD)):
        assert not lc.check_fraud(gate.tip, child, malformed)
        assert session.post(malformed) == 0 and session.pending == pending


def test_data_availability_and_wrong_snapshot():
    gate, _, good, bad, _, child, _ = fixture()
    raw = rr.snapshot(bad)
    for malformed in (b"", raw[:-1], raw + b"x", flip(raw, 24), rr.snapshot(good)):
        assert rejected(gate.dispute, child.encode(), malformed)
    assert rejected(gate.dispute, flip(child.encode(), 20), raw)
    assert gate.tip.height == 0


def test_sampling_is_mandatory_and_one_shot():
    gate, old, _, _, tree, child, _ = fixture()
    events = []

    def draw(size):
        events.append(size)
        return fixed(child, hit=True)

    session = lc.Window(gate, 2, 16, draw=draw)
    assert rejected(session.begin, flip(child.encode(), 4))
    assert events == []
    assert session.close() == "waiting"
    req = session.begin(child.encode())
    assert rejected(session.begin, child.encode()) and events == [32]
    proof = lc.serve(old, tree, child, req)
    assert not session.answer(proof)
    assert not session.pending and session.head == gate.tip
    assert rejected(session.begin, child.encode())
    assert session.close() == "waiting"
    assert not session.answer(proof)


def test_malformed_answer_burns_draw():
    gate, old, _, _, tree, child, _ = fixture()
    session = lc.Window(gate, 3, 16, draw=lambda n: fixed(child))
    req = session.begin(child.encode())
    proof = lc.serve(old, tree, child, req)
    assert not session.answer(proof + b"x")
    assert not session.answer(proof)
    assert not session.pending
    assert rejected(lc.serve, old, tree, child, req[:-1])
    assert rejected(lc.serve, old, tree, child, flip(req, 0))
    assert rejected(lc.serve, old, tree, child, flip(req, 7))
    assert session.close() == "waiting"
    session.begin(child.encode())
    assert session.close() == "waiting" and not session.answer(proof)


def test_pending_is_not_canonical_even_in_silence():
    session, gate, _, _, _, _, child, wire = waiting()
    assert session.canonical is gate and session.head == child
    assert session.pending == (lc.Pending(child, 3),)
    assert session.close() == "waiting"
    assert session.close() == "waiting"
    assert session.close() == "rejected"
    assert session.canonical is gate and session.head == gate.tip and not session.pending
    assert session.post(wire) == 0


def test_matching_requires_actual_replay(monkeypatch):
    state = rr.start("em", 16).world
    gate = lc.FullCheckpoint(state)
    after = state.step()
    child = spot.successor(gate.tip, spot.Tree(after))
    session = lc.Window(gate, 1, 1)
    assert trials.submit(session, spot.Tree(state), spot.Tree(after), child)

    def unavailable(self):
        raise OverflowError("local replay failed")

    monkeypatch.setattr(EMState, "step", unavailable)
    assert session.close() == "rejected"
    assert session.canonical is gate and not session.pending


def test_replay_rejects_wrong_link_even_if_root_matches():
    gate, _, good, _, _, bad, _ = fixture()
    child = spot.successor(gate.tip, spot.Tree(good))
    assert gate.adjudicate(bad) is None
    assert gate.adjudicate(replace(child, parent=bytes(32))) is None
    assert gate.adjudicate(replace(child, height=2)) is None
    assert gate.adjudicate(child).tip == child


def test_last_tick_then_stale():
    session, gate, old, good, _, _, child, wire = waiting()
    assert session.close() == "waiting" and session.close() == "waiting"
    assert session.post(wire) == 1
    assert not session.pending and session.head == gate.tip
    assert session.post(wire) == 0
    assert session.close() == "waiting"
    tree = spot.Tree(good)
    clean = spot.successor(gate.tip, tree)
    assert trials.submit(session, old, tree, clean)
    assert session.post(wire) == 0
    assert [session.close() for _ in range(3)] == ["waiting", "waiting", "finalized"]
    assert session.head == clean and session.canonical.flat.state_root == good.state_root()
    assert session.post(wire) == 0


def test_middle_rolls_back_exact_suffix():
    gate, t0, first, *_ = fixture()
    t1 = spot.Tree(first)
    a = spot.successor(gate.tip, t1)
    second = first.step()
    second.bz[0][0] ^= 1
    t2 = spot.Tree(second)
    b = spot.successor(a, t2)
    wire = gate.adjudicate(a).dispute(b.encode(), rr.snapshot(second))
    t3 = spot.Tree(second.step())
    c = spot.successor(b, t3)
    session = lc.Window(gate, 3, 16, draw=lambda n: fixed(b))
    assert trials.submit(session, t0, t1, a) and session.close() == "waiting"
    assert trials.submit(session, t1, t2, b) and session.close() == "waiting"
    assert trials.submit(session, t2, t3, c)
    assert session.post(wire) == 2
    assert session.pending == (lc.Pending(a, 3),)
    assert session.head == a and session.canonical is gate
    assert session.close() == "finalized" and session.canonical.tip == a
    assert not session.pending and session.post(wire) == 0


def test_invalid_parent_cannot_leave_descendants():
    session, gate, _, _, bad, tree, child, proof = waiting(2)
    next_tree = spot.Tree(bad.step())
    descendant = spot.successor(child, next_tree)
    assert session.close() == "waiting"
    assert trials.submit(session, tree, next_tree, descendant)
    assert session.close() == "rejected"
    assert session.head == gate.tip and not session.pending
    assert session.post(proof) == 0


def test_rollback_cancels_inflight():
    session, _, _, _, bad, tree, child, proof = waiting()
    next_tree = spot.Tree(bad.step())
    descendant = spot.successor(child, next_tree)
    assert session.close() == "waiting"
    req = session.begin(descendant.encode())
    evidence = lc.serve(tree, next_tree, descendant, req)
    assert session.post(proof) == 1
    assert session._active is None
    assert not session.answer(evidence) and not session.pending


def test_remote_watcher_sends_only_evidence():
    # Deliberately pass a socket and a side to the worker. Recreate the
    # original checkpoint there, receive a delta, return one framed proof.
    def watch(sock, side):
        initial = rr.start("em", side).world
        checkpoint = lc.FullCheckpoint(initial)
        image = rr.snapshot(initial)
        with sock.makefile("rb") as stream:
            frame = rr.receive(stream)
            state = rr.restore(image, frame[84:], len(image))
            proof = checkpoint.dispute(frame[:84], state)
            assert proof is not None
            sock.sendall(rr.frame(proof))

    gate, old, _, bad, tree, child, _ = fixture()
    # Make the sequencer independent even of the fixture's warmed watcher.
    initial = rr.start("em", 16).world
    session = lc.Window(lc.FullCheckpoint(initial), 1, 16, draw=lambda n: fixed(child))
    assert trials.submit(session, old, tree, child)
    a, b = socket.socketpair()
    with a, b, ThreadPoolExecutor(1) as pool:
        a.settimeout(5)
        b.settimeout(5)
        future = pool.submit(watch, b, 16)
        a.sendall(rr.frame(child.encode() + rr.delta(rr.snapshot(initial), rr.snapshot(bad))))
        with a.makefile("rb") as stream:
            evidence = rr.receive(stream)
        future.result()
    assert lc.check_fraud(gate.tip, child, evidence)
    assert session.post(evidence) == 1
    assert session.close() == "waiting" and session.head == gate.tip


def test_honest_window_can_verify_without_a_watcher():
    state = rr.start("em", 16).world
    gate = lc.FullCheckpoint(state)
    expected = state.step()
    tree = spot.Tree(expected)
    child = spot.successor(gate.tip, tree)
    session = lc.Window(gate, 1, 8)
    assert trials.submit(session, spot.Tree(state), tree, child)
    # Neither the original genesis nor the producer's arrays belong to the gate.
    root = expected.state_root()
    state.bz[0][0] ^= 1
    expected.ex[1][1] ^= 1
    assert session.close() == "finalized"
    assert session.canonical.flat.state_root == root


def test_consecutive_clean_one_per_tick():
    chain = rr.start("em", 16)
    gate = lc.FullCheckpoint(chain.world)
    session = lc.Window(gate, 2, 4)
    tree = spot.Tree(chain.world)
    for i in range(5):
        chain.advance()
        old, tree = tree, spot.Tree(chain.world)
        child = spot.successor(session.head, tree)
        assert trials.submit(session, old, tree, child)
        assert session.close() == ("waiting" if i == 0 else "finalized")
        assert session.canonical.flat == chain.blocks[i]
        assert len(session.pending) == 1
    assert session.close() == "finalized" and session.canonical.flat == chain.blocks[-1]
    assert not session.pending


def test_width_one_and_input_types():
    session, gate, *_, proof = waiting(1)
    assert session.post(proof) == 1 and session.close() == "waiting"
    for width, k in ((0, 1), (True, 1), (2, 0), (2, True), (2, 17)):
        assert rejected(lc.Window, gate, width, k)


@pytest.mark.parametrize("side", (512, 1024))
def test_wide_sampling_independent_codec(side):
    tip = spot.Tip(side, 0, bytes(32), b"*" * 32)
    child = spot.Tip(side, 1, tip.hash(), b"$" * 32)
    assert child.encode()[:4] == b"JC02" and spot.decode(tip, child.encode()) == child
    assert rejected(spot.decode, tip, b"JC01" + child.encode()[4:])
    for k in (8, 16, 32, 64):
        nonce = bytes(range(32))
        seed = hashlib.blake2b(child.encode(), digest_size=32, person=b"jc-em-block").digest()
        seed += struct.pack("<I", k) + nonce
        population = set()
        for count in range(100):
            data = hashlib.blake2b(seed + struct.pack("<Q", count), digest_size=32,
                                   person=b"lc-em-pick32").digest()
            for word, in struct.iter_unpack("<I", data):
                population.add(word % (side ** 2))
                if len(population) == k:
                    break
            if len(population) == k:
                break
        assert spot.sample(child, k, nonce) == tuple(sorted(population))
        assert max(population) > 65535
    assert rejected(spot.footprint, side, (side ** 2,))
    assert side ** 2 - 1 in spot.footprint(side, (0,))


def test_exact_survival_and_intervals():
    p = Fraction(1, 2)
    assert trials.survival(8, 1, 2, 0, p, 3) == Fraction(3, 4)
    assert trials.survival(8, 1, 2, 2, p, 3) == Fraction(3, 256)
    assert trials.survival(8, 1, 2, 1, Fraction(1), 3) == 0
    for prob in (Fraction(0), Fraction(1), Fraction(1, 720), Fraction(1, 8), Fraction(2, 3)):
        for n in (1, 8, 29):
            terms = [comb(n, i) * prob**i * (1 - prob)**(n-i) for i in range(n + 1)]
            want = tuple(next(i for i in range(n+1) if sum(terms[:i+1]) >= Fraction(q, 720))
                         for q in (1, 719))
            assert trials.interval(n, prob) == want


def test_scoring_plan_and_pairing(tmp_path, monkeypatch):
    bench.check_plan()
    for side in (256, 512, 1024):
        rows = [dict(full=1000000, draws={k: [[value, 1, 2, 3, side**2-1, ""]] * 5
                                            for k in bench.K}) for value in (100, 200, 300, 400, 100000)]
        scored = bench.score(side, rows)
        assert len(scored) == 4
        assert all(r["ratio"] == .0003 and r["reach"] and r["gain_ok"] for r in scored)
        assert [r["forecast"] for r in scored] == list(bench.FORECAST[side])
        assert rejected(bench.score, side, rows[:4])
    plan = tmp_path / "changed.md"
    plan.write_text("unregistered")
    monkeypatch.setattr(bench, "PLAN", plan)
    assert rejected(bench.check_plan)


def test_runner_only_by_flag(monkeypatch):
    invoked: list[str] = []
    monkeypatch.setattr(bench, "run", invoked.append)
    monkeypatch.setattr(rr.sys, "argv", ["rr", "--sampled-challenge", "detection"])
    rr.main()
    assert invoked == ["detection"]
    for args in (["--sample", "16"], ["--law", "radiate"], ["--size", "64"], ["--trial-key", "00"]):
        monkeypatch.setattr(rr.sys, "argv", ["rr", "--sampled-challenge", "cost", *args])
        with pytest.raises(SystemExit):
            rr.main()
    assert invoked == ["detection"]


def test_small_challenge_sweep(monkeypatch, capsys):
    """Use one small grid and a unit-step clock to check the score without timing noise."""
    monkeypatch.setattr(bench, "K", (8,))
    monkeypatch.setattr(bench, "FORECAST", {16: ("0.01",)})
    monkeypatch.setattr(bench, "cpu", iter(range(1000)).__next__)
    bench.run("cost")
    plan, *rows, summary, verdict = map(json.loads, capsys.readouterr().out.splitlines())
    assert plan["plan"] == bench.PIN and plan["mode"] == "cost"
    assert [row["observation"]["height"] for row in rows] == list(range(1, 6))
    assert all(len(row["observation"]["draws"]["8"]) == 5 for row in rows)
    # Sample verification has two timed segments. Full verification has one.
    assert summary["scores"][0]["ratio"] == 2
    assert verdict == {"mode": "cost", "verdict": "FAIL"}


def test_small_detection_trials(monkeypatch, capsys):
    """Check matched sample outcomes and last-tick delivery across the same three forks."""
    monkeypatch.setattr(trials, "SIDES", (16,))
    monkeypatch.setattr(trials, "COUNT", 12)
    bench.run("detection")
    plan, *rows, verdict = map(json.loads, capsys.readouterr().out.splitlines())
    assert plan["plan"] == bench.PIN and plan["mode"] == "detection"
    assert [r["owner"] for r in rows] == [0, 97, 194]
    for row in rows:
        hist = [a["hist"] for a in row["arms"]]
        sampled = hist[0][0]
        missed = 12 - sampled
        assert missed > 0
        assert all(sum(h) == 12 and h[0] == sampled for h in hist)
        assert hist[0] == [sampled, 0, 0, 0, missed]
        assert hist[-1] == [sampled, 0, 0, missed, 0]
    passed = all(a["ok"] for row in rows for a in row["arms"])
    assert verdict == {"mode": "detection", "verdict": "PASS" if passed else "FAIL"}


def test_watcher_crossover(monkeypatch, capsys):
    """Check nine real samples on a small grid and first-crossing selection on synthetic data."""
    fewer, faster = watcher_crossover.measure(16, 64)
    row = json.loads(capsys.readouterr().out)
    assert row["changed"] > 0
    assert len(row["sample_ns"]) == len(row["sample_B"]) == 9
    assert fewer == (sorted(row["sample_B"])[4] < row["full_B"])
    assert faster == (10 * sorted(row["sample_ns"])[4] <= row["full_ns"])

    monkeypatch.setattr(watcher_crossover, "measure", lambda s, a: (s >= 128, s >= 64 and a > 0))
    assert watcher_crossover.run()
    rows = list(map(json.loads, capsys.readouterr().out.splitlines()))
    assert [r["a"] for r in rows] == [0, 1, 4, 16, 64, 256, 1024]
    assert all(r["first_fewer_bytes"] == 128 for r in rows)
    assert [r["first_10x_cpu"] for r in rows] == [None] + [64] * 6


def test_size_bound_checked_before_any_replay(monkeypatch):
    """One byte over MAX_FRAUD is refused without opening anything (TV survivor 11)."""
    session, gate, _, _, _, _, child, wire = waiting()
    seen = []
    real = spot.replay_openings

    def spy(*args):
        seen.append(len(args[-1]))
        return real(*args)

    monkeypatch.setattr(spot, "replay_openings", spy)
    exact = wire + bytes(lc.MAX_FRAUD - len(wire))
    lc.check_fraud(gate.tip, child, exact)
    assert seen == [len(exact) - lc.FRAUD.size]
    seen.clear()
    assert not lc.check_fraud(gate.tip, child, exact + b"\0")
    assert seen == []
