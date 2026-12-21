"""Shared quantum-record format, deterministic draws and ordered verification."""

from __future__ import annotations

import bisect
import hashlib
import json
from collections.abc import Callable, Iterator
from dataclasses import dataclass
from typing import Any, Literal, TypeVar

Data = dict[str, Any]
Key = TypeVar("Key", int, tuple[int, int])
_MASK = (1 << 64) - 1


def canonical(obj: Any) -> bytes:
    return json.dumps(obj, sort_keys=True, separators=(",", ":"), ensure_ascii=True).encode()


def blake(data: bytes) -> str:
    return hashlib.blake2b(data, digest_size=32).hexdigest()


def record_hash(record: dict[str, Any]) -> str:
    return blake(canonical({k: v for k, v in record.items() if k != "record_hash"}))


def splitmix64(seed: int, i: int) -> int:
    z = (seed + (i + 1) * 0x9E3779B97F4A7C15) & _MASK
    z = ((z ^ (z >> 30)) * 0xBF58476D1CE4E5B9) & _MASK
    z = ((z ^ (z >> 27)) * 0x94D049BB133111EB) & _MASK
    return z ^ (z >> 31)


def resamples(counts: dict[Key, int], n_boot: int, seed: int) -> Iterator[dict[Key, int]]:
    """Multinomial draws in sorted outcome order, one counter per raw shot."""
    keys = sorted(counts)
    cum, run = [], 0
    for key in keys:
        run += counts[key]
        cum.append(run)
    n = run
    for b in range(n_boot):
        tally = [0] * len(keys)
        base = b * n
        for k in range(n):
            tally[bisect.bisect_right(cum, (splitmix64(seed, base + k) * n) >> 64)] += 1
        yield {keys[i]: tally[i] for i in range(len(keys)) if tally[i]}


def _bits_ok(raw: Any, width: int) -> bool:
    return isinstance(raw, dict) and all(
        isinstance(k, str) and len(k) == width and set(k) <= {"0", "1"} and isinstance(v, int) and v > 0
        for k, v in raw.items())


def circuit_errors(circ: Data) -> Iterator[str]:
    for kind in ("logical", "transpiled"):
        text = circ.get(f"{kind}_qasm3")
        if not isinstance(text, str) or blake(text.encode()) != circ.get(f"{kind}_qasm3_blake2b"):
            yield f"{kind} circuit text missing or does not match its hash"


def measurement_errors(r: Data, width: int, prereg: Data) -> Iterator[str]:
    raw = r.get("raw_counts")
    if not _bits_ok(raw, width):
        yield f"raw counts are not {width}-bit strings with positive integer counts"
    elif r.get("shots") != sum(r["raw_counts"].values()) or r.get("shots") != prereg["shots"]:
        yield "shot count wrong"
    circ = r.get("circuit", {})
    yield from circuit_errors(circ)
    ro = r.get("readout", {})
    nq = len(circ.get("physical_qubits", []))
    if ro.get("physical_qubits") != circ.get("physical_qubits") or not (
            _bits_ok(ro.get("all0"), nq) and _bits_ok(ro.get("all1"), nq)
            and sum(ro["all0"].values()) == sum(ro["all1"].values()) == r.get("shots")):
        yield "readout calibration is not for this circuit's physical qubits"


@dataclass(frozen=True)
class Engine:
    schema: str
    contract: str
    rule: Literal["walk", "all", "subset"]
    score: Callable[[dict[str, int], int, Data], Data]
    width: Callable[[Any, Data], int]
    extra: Callable[[Data, int, Data], list[str]] | None = None

    def build(self, ticks: int, raw_counts: dict[str, int], backend: Data, circuit: Data,
              readout: Data, parent: str | None, prereg: Data, software: dict[str, str] | None,
              phase_check: Data | None = None) -> Data:
        rec: Data = {
            "schema": self.schema, "contract": self.contract, "prereg": prereg,
            "prereg_hash": blake(canonical(prereg)), "ticks": ticks,
        }
        if self.rule == "walk":
            rec.update(start=prereg["start"], encoding=prereg["encoding"])
        rec.update(shots=sum(raw_counts.values()), backend=backend, circuit=circuit,
                   raw_counts=dict(sorted(raw_counts.items())), readout=readout, software=software or {},
                   result=self.score(raw_counts, ticks, prereg), parent=parent)
        if phase_check is not None:
            rec["phase_check"] = phase_check
        rec["record_hash"] = record_hash(rec)
        return rec

    def run_verdict(self, records: list[Data]) -> bool:
        if not records:
            return False
        passed = {r["ticks"]: r["result"]["pass"] for r in records}
        pre = records[0]["prereg"]
        ticks = pre["verdict_ticks" if self.rule == "subset" else "ticks"]
        if self.rule == "walk":
            need = pre.get("min_others", 2)
            return bool(passed.get(ticks[0])) and sum(bool(passed.get(t)) for t in ticks[1:]) >= need
        return all(passed.get(t) is True for t in ticks)

    def _errors(self, r: Data, first: Data, parent: str | None, pre: Data) -> Iterator[str]:
        if r.get("schema") != self.schema:
            yield "unknown schema"
        if r.get("record_hash") != record_hash(r):
            yield "record hash mismatch"
        if r.get("parent") != parent:
            yield "parent link broken"
        if r.get("prereg_hash") != blake(canonical(r.get("prereg"))):
            yield "prereg hash mismatch"
        if self.rule == "walk":
            if r.get("prereg") != pre:
                yield "not the frozen pre-registration"
            if (r.get("contract"), r.get("start"), r.get("encoding")) != (self.contract, pre["start"], pre["encoding"]):
                yield "contract, start or encoding differs from the pre-registration"
        elif r.get("prereg") != pre or r.get("contract") != self.contract:
            yield "not the expected pre-registration or contract"
        if r.get("backend") != first.get("backend") or r.get("software") != first.get("software"):
            yield "backend, job or software differs within the run"
        if self.rule != "walk" and "DRAFT" in str(pre.get("status", "")) and r.get("backend", {}).get("kind") == "hardware":
            yield "hardware data recorded under a draft pre-registration"
        t = r.get("ticks")
        if self.rule == "subset":
            bk = r.get("backend")
            if isinstance(bk, dict) and bk.get("kind") == "hardware" and not all(
                    isinstance(bk.get(f), str) and bk.get(f) for f in ("name", "job", "calibration_blake2b")):
                yield "hardware record without device name, job id or calibration hash"
            if not isinstance(t, int) or t not in pre["ticks"]:
                yield "tick is not registered"
                return
        yield from measurement_errors(r, self.width(t, pre), pre)
        if self.rule == "all" and t not in pre["ticks"]:
            yield "tick is not registered"
        if self.extra is not None:
            yield from self.extra(r, r["ticks"], pre)

    def verify(self, records: list[Data], pre: Data, recompute: bool, calibration: bytes | None) -> list[str]:
        problems: list[str] = []
        parent = None
        first = records[0] if records else {}
        for i, r in enumerate(records):
            tag = f"record {i} (t={r.get('ticks')})"
            errors = list(self._errors(r, first, parent, pre))
            if recompute and not errors and self.score(r["raw_counts"], r["ticks"], pre) != r.get("result"):
                errors.append("result does not follow from the counts")
            problems.extend(f"{tag}: {error}" for error in errors)
            parent = r.get("record_hash")
        if calibration is not None and blake(calibration) != first.get("backend", {}).get("calibration_blake2b"):
            problems.append("calibration file does not match the hash in the records")
        if self.rule == "walk":
            ticks = sorted(int(r.get("ticks", -1)) for r in records)
            if ticks != pre["ticks"]:
                problems.append(f"run covers ticks {ticks}, pre-registered {pre['ticks']}")
        else:
            ordered = [r.get("ticks") for r in records]
            if ordered != pre["ticks"]:
                problems.append(f"run holds ticks {ordered}, pre-registered {pre['ticks']} in that order")
        return problems
