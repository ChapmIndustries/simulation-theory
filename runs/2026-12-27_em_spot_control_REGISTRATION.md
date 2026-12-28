# JC | Supplementary matched verifier timings, 2026-12-27

The first loopback sweep has finished. Retain its FAIL. At side 32 the
k=13 and 14 elapsed verifier means exceeded full. Producer means rose at
the same time. Attribution is unresolved. Freeze this separate control
before executing its code. No change to the primary verdict, code or data.

For sides 32 then 64, compare all methods on each of the same 32 clean
transitions. Prepare the actual full proposal and sampled trees once per
height. Shuffle the order of the full check and k=1..16 with one local
Random(20261227) used across both sides. Use fresh verifier nonces.
One process, no sockets, same full decision function, and sampled checks
including header, entropy, selection, challenge framing, opening verification,
render and reply framing. Exclude proof creation and production. Time both
windows with perf_counter_ns and process_time_ns. No drops or reruns.

Prediction for this control only: mean sampled verifier process CPU time
is strictly below the full mean in all 32 comparisons. Also report elapsed
means, both medians and per-height paired win counts as diagnostics.
Compare both final roots with the first sweep. This cannot establish the
cause of an earlier slowdown, reproduce scheduling or retest network cost.

From the repository root, execute the indented program below with
PYTHONPATH=src:. after checking this file's SHA-256. In the output k=0
is full. For each clock the four values are mean ms, median ms, number of
strict wins over full at matched heights and ratio of totals.

    from collections import defaultdict
    from random import Random
    from statistics import mean, median
    from time import perf_counter_ns, process_time_ns
    import json
    import secrets

    from experiments import replica_runner as rr
    from simtheory import em_spot as spot


    def now():
        return perf_counter_ns(), process_time_ns()


    def elapsed(t):
        return tuple(a - b for a, b in zip(now(), t))


    rr.check_plan()
    rr.check_spot_plan()
    rng = Random(20261227)
    passed = True
    for s in (32, 64):
        chain = rr.start("em", s)
        full = rr.Replica("em", s)
        old = spot.Tree(chain.world)
        parent = spot.genesis(old)
        measurements = defaultdict(list)
        for height in range(1, 33):
            image = rr.snapshot(chain.world)
            block = chain.advance()
            proposal = b"B" + block.encode() + rr.delta(image, rr.snapshot(chain.world))
            new = spot.Tree(chain.world)
            child = spot.successor(parent, new)
            raw = child.encode()
            for k in rng.sample(range(17), 17):
                if k == 0:
                    begin = now()
                    reply = full.decide(proposal)
                    duration = elapsed(begin)
                    assert reply == rr.receipt(block)
                else:
                    begin = now()
                    received = spot.decode(parent, raw)
                    nonce = secrets.token_bytes(32)
                    indices = spot.sample(received, k, nonce)
                    challenge = rr.frame(b"C" + nonce)
                    first = elapsed(begin)
                    proof = spot.openings(old, new, indices)
                    begin = now()
                    valid = spot.verify(parent, received, indices, proof)
                    result = rr.frame((b"A" if valid else b"M") + (received if valid else parent).hash())
                    second = elapsed(begin)
                    assert valid and challenge[4:] == b"C" + nonce and result == rr.frame(b"A" + child.hash())
                    duration = tuple(a+b for a,b in zip(first,second))
                measurements[k].append(duration)
            old, parent = new, child
        assert full.tip.state_root == block.state_root and full.tip.height == 32
        print(json.dumps(dict(side=s, flat=block.state_root.hex(), root=parent.root.hex())))
        for k in range(17):
            row = {"side": s, "k": k}
            for j, clock in enumerate(("wall", "cpu")):
                values = [v[j] for v in measurements[k]]
                baseline = [v[j] for v in measurements[0]]
                assert len(values) == 32 and min(values) > 0
                row[clock] = [round(mean(values)/1e6, 6), round(median(values)/1e6, 6),
                              sum(a < b for a,b in zip(values,baseline)), round(sum(values)/sum(baseline), 6)]
                if k and clock == "cpu":
                    passed &= sum(values) < sum(baseline)
            print(json.dumps(row))
    print(json.dumps({"control_cpu_pass": passed}))
