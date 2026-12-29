"""Registered RM-2. PYTHONPATH=src python experiments/reactive_md_rm2.py [part]."""
from __future__ import annotations

import argparse
import json

from simtheory.rm2_core import check_registration, drift, equilibrium, hot, legacy_test, verdict, water_test


def main():
    check_registration()
    parts = {"water": water_test, "hot": lambda: drift(hot(), False),
             "legacy": legacy_test, "equilibrium": equilibrium}
    parser = argparse.ArgumentParser()
    parser.add_argument("part", choices=["all", *parts], nargs="?", default="all")
    part = parser.parse_args().part
    out = {k: f() for k, f in parts.items() if part in ("all", k)}
    if part == "all":
        out["gates"] = verdict(out["water"], out["hot"], out["equilibrium"])
        out["RM-2"] = "PASS" if all(out["gates"].values()) else "FAIL"
    print(json.dumps(out, sort_keys=True, allow_nan=False, indent=1))


if __name__ == "__main__":
    main()
