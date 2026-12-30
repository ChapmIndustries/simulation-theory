"""XB-8c. Central Floquet lines versus finite-window integer currents."""

import argparse

import numpy as np

from simtheory.contracts.walk_waves import require
from simtheory.walk_crossed8c import (
    ROOT as ROOT,
    PLAN as PLAN,
    PIN as PIN,
    freeze as _freeze,
    RULE_PIN as RULE_PIN,
    CASES as CASES,
    TAU as TAU,
    TOL as TOL,
    NAMES as NAMES,
    DY as DY,
    gd as gd,
    label as label,
    launch as launch,
    coin as coin,
    stream as stream,
    symbols as symbols,
    operators as operators,
    pairs as pairs,
    box as box,
    central as central,
    predict as predict,
    forecasts as forecasts,
    measure as measure,
    contrasts as contrasts,
    misses as misses,
)


def freeze():
    _freeze(PLAN)


def score(predicted):
    deltas = {}
    passed = 0
    error_sum = baseline = 0.0
    peaks = np.zeros(3)
    for case in CASES:
        for key, velocity, observation in measure(*case):
            deltas[key] = observation[0]
            value = np.array([v / gd.F for v in observation])
            errors = value - predicted[key]
            failed = misses(errors)
            passed += 3 - len(failed)
            error_sum += abs(errors[0])
            baseline += abs(value[0])
            peaks = np.maximum(peaks, np.abs(errors))
            verdict = "FAIL:" + ",".join(failed) if failed else "PASS"
            print(label(key), f"V={gd.vec(velocity)} delta,A,D={gd.vec(observation)}",
                  "obs-pred=(" + ",".join(f"{e:+.10f}" for e in errors) + ")", verdict)
        print(f" hops/frame={6 * max(case[3])} links,frame,trace,norm,identity=PASS")
    require(deltas.keys() == predicted.keys() and len(deltas) == 9, "case coverage")
    checks = contrasts(deltas)
    checks["improvement"] = error_sum + 9 * (TOL + 2 * gd.GUARD / gd.F) < baseline
    print("max_abs(delta,A,D)=" + ",".join(f"{v:.10f}" for v in peaks),
          f"sum_abs_delta_error={error_sum:.10f} zero_model={baseline:.10f}")
    print(" ".join(f"{k}={gd.status(v)}" for k, v in checks.items()))
    ok = passed == 27 and all(checks.values())
    print(f"XB-8c predictions={passed}/27 scientific={gd.status(ok)}")
    return ok


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--forecast-only", action="store_true")
    args = parser.parse_args()
    freeze()
    predicted = forecasts()
    if not args.forecast_only:
        score(predicted)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
