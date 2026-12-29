"""XB-17. Freeze all forecasts before stepping the unmodified XB-15 law."""

from pathlib import Path

from simtheory import momentum_ledger as ml
from simtheory.contracts import free_recoil as law
from simtheory.first_impulse import (
    CASES,
    ORIGINAL,
    PIN,
    RADII,
    STOP,
    balanced,
    check_plan,
    predict,
    pulse,
    score,
    source_ok,
)

PLAN = Path(__file__).resolve().parents[1] / "runs/2026-12-29_xb17_first_impulse_REGISTRATION.md"


def vector(v: law.Vec) -> str:
    return f"({v[0]},{v[1]})"


def verdict(ok: bool) -> str:
    return "HIT" if ok else "MISS"


def main() -> int:
    check_plan(PLAN)
    print("XB-17 registration", PIN)
    forecasts = {key: predict(*key) for key in CASES}
    hits = old_hits = common = old_common = neutral = audits = cuts = sources = 0
    print("R expected_t first_t expected_scaled observed_scaled timing vector split band common row")
    for (mode, q), p in forecasts.items():
        charged = mode != "neutral"
        targets = {r: ml.add(pulse(r), p.offset) if charged else None for r in RADII}
        history: dict[int, list[ml.Balance]] = {r: [] for r in RADII}
        s = law.start(q, mode)
        previous = ml.crop(s, 12)
        print(f"{mode}{q}  grid3={p.grid} h3={p.bin3} offset={vector(p.offset)}")
        for t in range(1, STOP+1):
            s = law.step(s)
            law.audit(s)
            audits += 1
            if s.t == t and source_ok(s, p):
                sources += 1
            else:
                print("SOURCE MISS", mode, q, t)
            current = ml.crop(s, 12)
            for r, row in zip(RADII, ml.observe(previous, current, RADII), strict=True):
                if row.radius == r and balanced(row):
                    cuts += 1
                else:
                    print("AUDIT MISS", mode, q, t, r)
                history[r].append(row)
            previous = current
        for r, target in targets.items():
            res = score(history[r], target)
            if charged:
                hits += res.hit
                common += res.common
                if r in ORIGINAL:
                    old_hits += res.hit
                    old_common += res.common
            else:
                neutral += res.hit
            print(r, r+2 if charged else "-", res.first or "-", vector(target or law.ZERO),
                  vector(res.value), verdict(res.timing), verdict(res.exact), verdict(res.split),
                  verdict(res.band) if charged else "-", verdict(res.common) if charged else "-", verdict(res.hit))
    print(f"original {old_hits}/24  extension {hits-old_hits}/24  neutral {neutral}/16")
    print(f"common original {old_common}/24  common all {common}/48")
    print(f"field audits {audits}/104  source checks {sources}/104  cut checks {cuts}/832")
    ok = (hits, old_hits, neutral, common, old_common, audits, sources, cuts) == (48, 24, 16, 16, 8, 104, 104, 832)
    print("XB-17", "PASS" if ok else "FAIL")
    return int(not ok)


if __name__ == "__main__":
    raise SystemExit(main())
