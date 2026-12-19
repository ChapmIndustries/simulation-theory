"""Two-reader IBM rehearsal."""
import argparse
import os
import re
from dataclasses import asdict
from http.client import HTTPException, HTTPSConnection
from pathlib import Path

from simtheory.quantum import ibm_readonly as ib


def save(path: Path, raw: bytes) -> None:
    with path.open("xb") as f:
        ib.need(f.write(raw) == len(raw), "IO")
        f.flush()
        os.fsync(f.fileno())


def fetch(host: str, path: str, token: str, crn: str) -> bytes:
    conn = HTTPSConnection(host, timeout=30)
    try:
        method = "GET"
        assert method == "GET"
        conn.request(method, "/api/v1/" + path, headers={
            "Authorization": "Bearer " + token, "Service-CRN": crn,
            "IBM-API-Version": "2026-04-15", "Accept": "application/json",
            "Accept-Encoding": "identity"})
        res = conn.getresponse()
        ib.need(res.status == 200 and res.getheader("Content-Encoding", "identity") == "identity", "HTTP")
        return res.read()
    finally:
        conn.close()


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser()
    mode = ap.add_mutually_exclusive_group(required=True)
    mode.add_argument("--offline", type=Path)
    mode.add_argument("--live", action="store_true")
    ap.add_argument("--eu", action="store_true")
    ap.add_argument("--out", type=Path, required=True)
    ap.add_argument("--keys", type=Path)
    for name in ("job", "backend", "register", "start", "end", "crn-sha256"):
        ap.add_argument("--" + name, required=True)
    for name in ("shots", "width"):
        ap.add_argument("--" + name, required=True, type=int)
    a = ap.parse_args(argv)
    try:
        a.out.mkdir(mode=0o700, parents=True, exist_ok=False)
    except OSError:
        return 2
    hashes: ib.Body = {}
    report: ib.Body = {"status": "REFUSE", "mode": "live" if a.live else "offline", "files": hashes}
    try:
        keys = ib.Keys(**ib.parse(a.keys.read_bytes())) if a.keys else ib.Keys()
        p = ib.Plan(a.job, a.backend, a.shots, a.register, a.width, a.start, a.end, a.crn_sha256, keys)
        ib.validate(p)
        report["plan"] = asdict(p)
        host = ("eu-de." if a.eu else "") + "quantum.cloud.ibm.com"
        tokens = {}
        crn = ""
        if a.live:
            report["host"] = host
            tokens = {s: os.getenv("IBM_TOKEN_" + s, "") for s in "AB"}
            ib.need(len(set(tokens.values())) == 2 and all(re.fullmatch(r"[!-~]+", t)
                    for t in tokens.values()), "TOKEN")
            crn = os.getenv("IBM_CRN", "")
            ib.need(bool(re.fullmatch(r"crn:[!-~]+", crn)) and ib.digest(crn.encode()) == p.crn_sha256, "CRN")
        base = "jobs/" + p.job
        paths = {"job": base, "metrics": base + "/metrics",
                 "properties": "backends/" + p.backend + "/properties", "results": base + "/results"}
        sides: dict[str, ib.Bundle] = {"A": {}, "B": {}}
        for kind in ("crn", *paths):
            for label, side in sides.items():
                name = f"crn_{label}.sha256" if kind == "crn" else f"{kind}_{label}.raw.json"
                if a.offline:
                    raw = (a.offline / name).read_bytes()
                elif kind == "crn":
                    raw = ib.digest(crn.encode()).encode()
                else:
                    raw = fetch(host, paths[kind], tokens[label], crn)
                side[kind] = raw
                save(a.out / name, raw)
                hashes[name] = {"raw": ib.digest(raw)}
                if kind == "crn":
                    ib.need(raw == p.crn_sha256.encode(), "CRN")
                else:
                    hashes[name]["canonical"] = ib.canonical_hash(raw)
                if kind == "job":
                    ib.check_job(raw, p)
                if kind == "properties":
                    ib.preflight(side, p)
        for label, side in sides.items():
            counts = ib.derive_counts(side["results"], p)
            hashes[f"results_{label}.raw.json"]["histogram"] = ib.digest(ib.encode(counts))
        report.update(asdict(ib.compare(sides["A"], sides["B"], p)))
    except ib.Reject as exc:
        report["code"] = exc.code
    except (OSError, HTTPException, ValueError, TypeError):
        report["code"] = "IO"
    try:
        save(a.out / "verdict.json", ib.encode(report))
    except OSError:
        return 2
    return 0 if report["status"] == "PASS" else 1


if __name__ == "__main__":
    raise SystemExit(main())
