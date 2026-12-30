"""Registered XB-8. Integer dynamics, integer root bounds and integer gates."""

from concurrent.futures import ProcessPoolExecutor

from simtheory.walk_crossed8 import (
    PLAN as PLAN,
    PIN as PIN,
    freeze as _freeze,
    CASES as CASES,
    U as U,
    F as F,
    GUARD as GUARD,
    LIMIT as LIMIT,
    RULE as RULE,
    bounds as bounds,
    root as root,
    add as add,
    launch as launch,
    check_links as check_links,
    trace as trace,
    overlap as overlap,
    observe as observe,
    correction as correction,
    current as current,
    centres as centres,
    velocity as velocity,
    gate as gate,
    orbit as orbit,
    decimal as decimal,
    vector as vector,
    verdict as verdict,
    measure as measure,
)


def freeze():
    _freeze(PLAN)


def main():
    freeze()
    print(f"XB-8 rule={RULE:#x} registration_sha256={PIN} gauges=2")
    with ProcessPoolExecutor(max_workers=4) as pool:
        results = list(pool.map(measure, CASES))
    for _, record in results:
        print(record)
    passed = all(ok for ok, _ in results)
    print(f"XB-8 {verdict(passed)} cases={sum(ok for ok, _ in results)}/{len(CASES)}")
    return 0 if passed else 1


if __name__ == "__main__":
    raise SystemExit(main())
