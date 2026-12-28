"""Measure the partner a second time. Use gauge B and validate against A hashes."""

from dataclasses import replace
import json
import sys

import numpy as np

from experiments import walk_radiate9 as old
from experiments.walk_radiate9b_capture import ROOT, freeze, parity, state_hash
from simtheory.contracts import walk_radiate as r


def measure(q):
    freeze()
    ROOT.mkdir(exist_ok=True)
    n = old.SIZE
    y, x = np.indices((n, n)) - n // 2
    cut = (x == -n // 2) | (y == -n // 2)
    a, b = (r.Radiator(q, n, g, True) for g in (0, 1))
    s = b.start(parity(old.launch(q), 0))
    first16, first24 = [-1] * 4, [-1] * 4
    history = []
    grad = np.stack([np.roll(a.frame, -1, i) - a.frame for i in (1, 0)])
    with (ROOT / f"{q}-detectors.jsonl").open("w", encoding="ascii") as stream:
        for t in range(old.STOP + 1):
            if t:
                s = b.step(s)
            # Bring this slice to A without changing the state being evolved.
            back = replace(s, psi=r.rot(s.psi, -b.frame[None]), links=(s.links - grad) % q)
            record = state_hash(back, True)
            rho = old.physical(s.rho, s.d) / 4
            inner = old.probes(s, 16, first16)[0]
            outer, e, j = old.probes(s, 24, first24)
            history.append(((rho * (x + 1j * y)).sum(), rho[cut].sum(), inner, outer, e, j))
            stream.write(
                json.dumps([t, record, *[list(map(int, v)) for v in (s.k, s.re, s.field, s.support, s.total)]]) + "\n"
            )
            stream.flush()
    row = old.measure(q, *map(np.asarray, zip(*history, strict=True)))
    row.update(first16=first16, first24=first24)
    payload = json.dumps(row, sort_keys=True, allow_nan=False)
    (ROOT / f"{q}-metrics.json").write_text(payload + "\n", encoding="ascii")
    print(f"partner gauge=B ON q={q} {payload}", flush=True)


if __name__ == "__main__":
    for flux in map(int, sys.argv[1:]):
        measure(flux)
