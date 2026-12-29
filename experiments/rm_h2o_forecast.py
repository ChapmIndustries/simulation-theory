"""Generate the prospective shell forecast. Never run dynamics here."""

import json
from concurrent.futures import ProcessPoolExecutor
from hashlib import sha256
from pathlib import Path

from simtheory.mixture_shell import chain, forecast

PLAN = Path("runs/2026-12-28_rm_h2o_REGISTRATION.md")
OUTPUT = Path("runs/2026-12-28_rm_h2o_forecast.json")


def main() -> None:
    if sha256(PLAN.read_bytes()).hexdigest() != "d78c3a22a77140e4781b43fa9fb820cf4655457f8ee39504eab74828a2f3bb6c":
        raise ValueError("registration changed")
    with ProcessPoolExecutor(max_workers=6) as pool:
        results = list(pool.map(chain, range(78100, 78106)))
    record = forecast([r[0] for r in results])
    body = json.dumps(record, indent=2, allow_nan=False) + "\n"
    with OUTPUT.open("x", encoding="utf8", newline="\n") as stream:
        stream.write(body)
    print("worker CPU seconds", [round(r[1], 3) for r in results])
    print("forecast", record["prediction"], record["winner"], "P", record["P"])
    print(sha256(OUTPUT.read_bytes()).hexdigest(), OUTPUT)


if __name__ == "__main__":
    main()
