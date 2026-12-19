"""Pure IBM retrieval rehearsal, independent of Qiskit and the chain."""
import json
import re
from collections import Counter
from dataclasses import dataclass
from datetime import datetime
from hashlib import sha256
from typing import Any

Body = dict[str, Any]
Bundle = dict[str, bytes]


class Reject(Exception):
    def __init__(self, code: str):
        self.code = code
        super().__init__(code)


def need(ok: bool, code: str) -> None:
    if not ok:
        raise Reject(code)


@dataclass(frozen=True)
class Keys:
    # Unconfirmed wire profile, including optional job CRN echo.
    pubs: str = "results"
    data: str = "data"
    bits: str = "num_bits"
    hex: str = "samples"
    packed: str = "array"
    crn: str = "service_crn"
    single: str = "single_read"
    sampler: str = "sampler"


@dataclass(frozen=True)
class Plan:
    job: str
    backend: str
    shots: int
    register: str
    width: int
    start: str
    end: str
    crn_sha256: str
    keys: Keys = Keys()


@dataclass(frozen=True)
class Verdict:
    status: str
    counts: dict[str, int]
    histogram_sha256: str
    canonical_sha256: str
    raw_equal: bool


def digest(raw: bytes) -> str:
    return sha256(raw).hexdigest()


def encode(obj: object) -> bytes:
    return json.dumps(obj, sort_keys=True, separators=(",", ":"), allow_nan=False).encode("ascii")


def obj(x: object, code: str = "JSON") -> Body:
    if not isinstance(x, dict):
        raise Reject(code)
    return x


def parse(raw: bytes) -> Body:
    def unique(pairs: list[tuple[str, object]]) -> Body:
        result = dict(pairs)
        need(len(result) == len(pairs), "JSON")
        return result

    try:
        value = obj(json.loads(raw.decode("utf8"), object_pairs_hook=unique))
        encode(value)
        return value
    except (ValueError, RecursionError, OverflowError) as exc:
        raise Reject("JSON") from exc


def canonical_hash(raw: bytes) -> str:
    return digest(encode(parse(raw)))


def instant(x: object) -> tuple[datetime, int]:
    m = re.fullmatch(r"([0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9]{2}:[0-9]{2}:[0-9]{2})(?:\.([0-9]{1,9}))?(?:Z|\+00:00)",
                     x if isinstance(x, str) else "")
    if not m:
        raise Reject("WINDOW")
    try:
        return datetime.fromisoformat(m[1]), int((m[2] or "").ljust(9, "0"))
    except ValueError as exc:
        raise Reject("WINDOW") from exc


def validate(p: Plan) -> None:
    for s in (p.job, p.backend, p.register, *vars(p.keys).values()):
        need(isinstance(s, str) and bool(re.fullmatch("[A-Za-z0-9_-]+", s)), "PLAN")
    need(len({p.keys.bits, p.keys.hex, p.keys.packed}) == 3, "PLAN")
    need(type(p.width) is int and 1 <= p.width <= 4096, "PLAN")
    need(type(p.shots) is int and p.shots > 0, "PLAN")
    need(bool(re.fullmatch("[0-9a-f]{64}", p.crn_sha256)), "CRN")
    need(instant(p.start) <= instant(p.end), "WINDOW")


def check_job(raw: bytes, p: Plan) -> None:
    validate(p)
    j = parse(raw)
    need(j.get("private") is False and j.get(p.keys.single, False) is False, "PRIVATE")
    need(j.get("id") == p.job and obj(j.get("program"), "JOB").get("id") == p.keys.sampler, "JOB")
    need(j.get("backend") == p.backend, "BACKEND")
    statuses = [j["status"]] if "status" in j else []
    if "state" in j:
        statuses.append(obj(j["state"], "STATUS").get("status"))
    need(bool(statuses) and all(s in ("Completed", "DONE") for s in statuses), "STATUS")
    if p.keys.crn in j:
        crn = j[p.keys.crn]
        need(isinstance(crn, str) and crn.isascii() and digest(crn.encode()) == p.crn_sha256, "CRN")


def preflight(b: Bundle, p: Plan) -> None:
    check_job(b["job"], p)
    need(b["crn"] == p.crn_sha256.encode(), "CRN")
    t = obj(parse(b["metrics"]).get("timestamps"), "WINDOW")
    a, r, f = (instant(t.get(k)) for k in ("created", "running", "finished"))
    need(instant(p.start) <= a <= r <= f <= instant(p.end), "WINDOW")
    j = parse(b["job"])
    if "created" in j:
        need(instant(j["created"]) == a, "WINDOW")
    props = parse(b["properties"])
    need(props.get("backend_name", p.backend) == p.backend, "BACKEND")


def derive_counts(raw: bytes, p: Plan) -> dict[str, int]:
    validate(p)
    k = p.keys
    pubs = parse(raw).get(k.pubs)
    if not isinstance(pubs, list) or len(pubs) != 1:
        raise Reject("REGISTER")
    data = obj(obj(pubs[0], "REGISTER").get(k.data), "REGISTER")
    need(set(data) == {p.register}, "REGISTER")
    reg = obj(data[p.register], "REGISTER")
    need(type(reg.get(k.bits)) is int and reg[k.bits] == p.width, "BITS")
    packed = k.packed in reg
    key = k.packed if packed else k.hex
    need(set(reg) == {k.bits, key}, "SAMPLE")
    rows = reg[key]
    need(isinstance(rows, list), "SAMPLE")
    need(len(rows) == p.shots, "SHOTS")
    size = (p.width + 7) // 8
    counts: Counter[str] = Counter()
    for row in rows:
        if packed:
            need(isinstance(row, list) and len(row) == size
                 and all(type(v) is int and 0 <= v <= 255 for v in row), "SAMPLE")
            n = int.from_bytes(bytes(row), "big")
        else:
            need(isinstance(row, str) and len(row) == 2 + 2 * size
                 and bool(re.fullmatch("0x[0-9a-f]+", row)), "SAMPLE")
            n = int(row, 16)
        need(n.bit_length() <= p.width, "SAMPLE")
        counts[f"{n:0{p.width}b}"] += 1
    return dict(sorted(counts.items()))


def compare(a: Bundle, b: Bundle, p: Plan) -> Verdict:
    for side in (a, b):
        need({"job", "metrics", "properties", "results", "crn"} <= side.keys(), "MISSING")
        preflight(side, p)
    x, y = a["results"], b["results"]
    counts = derive_counts(x, p)
    need(counts == derive_counts(y, p), "HISTOGRAM")
    h = canonical_hash(x)
    need(h == canonical_hash(y), "CANONICAL")
    return Verdict("PASS", counts, digest(encode(counts)), h, x == y)
