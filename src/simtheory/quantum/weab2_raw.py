"""Read the fixed SamplerV2 result schema without deserializing arbitrary SDK objects."""

import base64
import zlib
from typing import Any

from simtheory.quantum.gauge_walk_hw2 import BINS, SHOTS
from simtheory.quantum.ibm_readonly import Reject, need

# NumPy 2.3.5 np.save of a scalar six-bit register has a 128-byte NPY 1.0
# header. Compare it literally so untrusted dtypes, shapes and pickle payloads
# never reach a general array loader. Each shot uses one byte, high bits zero.
_HEADER = (
    b"\x93NUMPY\x01\x00\x76\x00"
    + f"{{'descr': '|u1', 'fortran_order': False, 'shape': ({SHOTS}, 1), }}".encode().ljust(117)
    + b"\n"
)


def _value(item: Any, tag: str, *keys: str) -> Any:
    need(isinstance(item, dict) and set(item) == {"__type__", "__value__"}
         and item["__type__"] == tag, "raw tag " + tag)
    value = item["__value__"]
    if keys:
        need(isinstance(value, dict) and set(value) == set(keys), "raw fields " + tag)
    return value


def _memory(text: str) -> str:
    need(isinstance(text, str) and 0 < len(text) <= 2 * SHOTS, "raw array size")
    stream = zlib.decompressobj()
    size = len(_HEADER) + SHOTS
    try:
        compressed = base64.b64decode(text, validate=True)
        data = stream.decompress(compressed, size + 1)
    except (ValueError, zlib.error) as exc:
        raise Reject("raw array encoding") from exc
    need(stream.eof and not stream.unused_data and not stream.unconsumed_tail
         and len(data) == size and data.startswith(_HEADER), "raw uint8 shot array")
    shots = data[len(_HEADER):]
    need(max(shots) < 64, "raw six-bit padding")
    return "".join(BINS[n] for n in shots)


def memories(raw: dict) -> list[str]:
    """Recover all nine ordered memories from the parsed RuntimeEncoder JSON."""
    result = _value(raw, "PrimitiveResult", "pub_results", "metadata")
    pubs, meta = result["pub_results"], result["metadata"]
    need(isinstance(pubs, list) and len(pubs) == 9 and isinstance(meta, dict), "raw batch")
    version = meta.get("version", 2)
    need(type(version) is int and version == 2, "raw sampler version")
    rows = []
    for item in pubs:
        pub = _value(item, "SamplerPubResult", "data", "metadata")
        need(isinstance(pub["metadata"], dict), "raw PUB metadata")
        data = _value(pub["data"], "DataBin", "field_names", "fields", "shape")
        fields = data["fields"]
        need(data["shape"] == [] and data["field_names"] == ["c"]
             and isinstance(fields, dict) and set(fields) == {"c"}, "raw scalar register")
        bits = _value(fields["c"], "BitArray", "array", "num_bits")
        need(type(bits["num_bits"]) is int and bits["num_bits"] == 6, "raw register width")
        rows.append(_memory(_value(bits["array"], "ndarray")))
    return rows
