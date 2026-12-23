"""CH-v1 draft. Run from the checkout with PYTHONPATH=src."""

import argparse
import json
import os
import time

import numpy as np

from simtheory import fhp_closure as fc

D = 3 / 8
L = 64
TARGETS = {
    "pair": (0.019288272939657, 0.036231247504303),
    "three": (0.019245871907964, 0.036821621249958),
    "four": (0.019253608852939,),
}
IDS = tuple(range(9000))
TICKS = 4_000_000
DOMAIN = "CH-v1/d0375/"
OLD = ("CE-v1/", "CF-v1/", "CG-v1/d0125/")
BITS = 6 * L * L
BETA = (2.0, 2.2)
MARGIN = (0.000100, 0.000290)
CARRY = 0.020443374913970
STUDENT = 2.25


def predictions(side: int) -> dict:
    """Compute only available windows. The fourth-degree curve ends at 16."""
    out = {}
    for name, fn, lag in (("pair", fc.pair_prediction, 64),
                          ("three", fc.triplet_prediction, 64),
                          ("four", fc.quad_prediction, 16)):
        start = time.perf_counter()
        c = fn(side, lag, D)
        if lag == 64:
            values = fc.excess(c, D).tolist()
        else:
            values = [float((c - fc.boltzmann(D, lag))[3:].sum())]
        out[name] = dict(excess=values, seconds=time.perf_counter() - start)
    return out


def theory() -> None:
    result = predictions(L)
    for name, target in TARGETS.items():
        np.testing.assert_allclose(result[name]["excess"], target, atol=1e-14, rtol=0)
    print(json.dumps(dict(L=L, density=D, windows=[16, 64], results=result), allow_nan=False))


def seed(i: int) -> bytes:
    if not 0 <= i < 10000:
        raise ValueError("four-digit ID required")
    return f"{DOMAIN}{i:04d}".encode("ascii")


def check_keys() -> None:
    ids = IDS + fc.SMOKE
    keys = {fc.run_key(seed(i)) for i in ids}
    if len(keys) != len(ids):
        raise RuntimeError("duplicate CH key")
    for prefix in OLD:
        if any(fc.run_key(f"{prefix}{i:04d}".encode("ascii")) in keys for i in range(10000)):
            raise RuntimeError(f"key collision with {prefix}")


def require_freeze() -> None:
    if os.environ.get("CH_V1_FROZEN") != "1":
        raise SystemExit("CH-v1 requires CH_V1_FROZEN=1 after the freeze commit")


def measure(i: int) -> fc.Row:
    if i in fc.SMOKE:
        ticks = fc.SMOKE_TICKS
    else:
        require_freeze()
        if i not in IDS:
            raise ValueError("unknown production ID")
        ticks = TICKS
    return i, ticks, fc.measure(seed(i), ticks, 64, D, L)


def mass(i: int) -> int:
    """Replay the initial draw only. Each byte packs six occupied-channel flags."""
    cells = fc.initial(seed(i), L, D)
    return int(np.unpackbits(cells).sum())


def decide(delta: float, half: float, margin: float, gate: bool) -> str:
    if gate:
        if abs(delta) + half <= margin:
            return "CONFIRM"
        if abs(delta) - half > margin:
            return "REFUTE"
    return "INCONCLUSIVE"


def analyse(rows: list[fc.Row], smoke: bool) -> dict:
    ids, ticks = (fc.SMOKE, fc.SMOKE_TICKS) if smoke else (IDS, TICKS)
    if any(x.dtype != np.float64 for _, _, x in rows):
        raise ValueError("expected float64 for every seed")
    curves = fc.kernels(rows, ids, ticks, 64)
    info = dict(domain=DOMAIN, density=D, L=L, ticks=ticks)
    if smoke:
        return dict(info, verdict="SMOKE", gate=None, half=None,
                    records=[dict(id=i, shape=list(x.shape)) for i, _, x in rows])

    mean = curves.mean(axis=0)
    early = float(np.max(abs(mean[:, :3] - fc.boltzmann(D, 2))))
    gate = early <= 0.001
    raw = fc.excess(curves.mean(axis=1), D)
    counts = np.array([mass(i) for i in ids])
    adjusted = raw - (counts[:, None] / BITS - D) * BETA
    estimate = adjusted.mean(axis=0)
    sd = adjusted.std(axis=0, ddof=1)
    half = STUDENT * sd / np.sqrt(len(ids))

    def test(j: int, target: float) -> dict:
        delta = float(estimate[j] - target)
        return dict(target=target, delta=delta, margin=MARGIN[j],
                    verdict=decide(delta, half[j], MARGIN[j], gate))

    e16 = test(0, TARGETS["four"][0])
    e64 = test(1, TARGETS["three"][1])
    primary = (e16["verdict"], e64["verdict"])
    verdict = "INCONCLUSIVE"
    if primary == ("CONFIRM", "CONFIRM"):
        verdict = "CONFIRM"
    elif "REFUTE" in primary:
        verdict = "REFUTE"
    return dict(info, verdict=verdict, gate=gate, max_early_error=early, windows=[16, 64],
                four16=e16, three64=e64, carry16=test(0, CARRY), pair64=test(1, TARGETS["pair"][1]),
                pair16=test(0, TARGETS["pair"][0]), three16=test(0, TARGETS["three"][0]),
                mean=mean.tolist(), raw=raw.mean(axis=0).tolist(), beta=BETA,
                estimate=estimate.tolist(), sd=sd.tolist(), half=half.tolist(),
                records=[[i, int(n), x.tolist()] for (i, _, x), n in zip(rows, counts, strict=True)])


def main() -> None:
    parser = argparse.ArgumentParser(allow_abbrev=False)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--theory", action="store_true")
    mode.add_argument("--smoke", action="store_true")
    mode.add_argument("--registered", action="store_true")
    args = parser.parse_args()
    if args.theory:
        return theory()
    if args.registered:
        require_freeze()
    check_keys()
    rows = fc.run_jobs(IDS, args.smoke, seed, measure)
    print(json.dumps(analyse(rows, args.smoke), allow_nan=False))


if __name__ == "__main__":
    main()
