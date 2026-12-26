"""Post-run AC packet checks. Standalone mode also evolves an independent two-channel oracle."""

from hashlib import blake2b, sha256
from pathlib import Path
from struct import pack

PACKET = Path(__file__).resolve().parents[1] / "runs/2026-12-26_rphase_ledger"
DIGESTS = {
    "base.hex": "543d7f68d6c61fed06e9121b56f96613c3c26f6e2b568d90f16ef01896a0fe4a",
    "base.chain": "98c6b65ec013a421150ee9c00f93c86e66690b9ab69f99358d145bfa3b092468",
    "rows.hex": "16792e5968650626b432deaf2c7f3725afff8199bd4aac19d26134adcc5e395f",
}
GENESIS = "235687e6bed0f021c2d088e817e609aa5c3f8a317f3923c39a625cb1c1df829a"
TIP = "7db8d9b48f9e596be931ce719db9ebfa61b9a3e41bec00a0a8084eccbe1b7ef4"
PUBLICATION = "b6ee1ec62f7543c9c64742156f7a2066fd0073bc8eae6db39c55b6d60aed0c91"
LAW, Q = 0x52500001, 2**30


def digest(tag, data):
    return blake2b(data, digest_size=32, person=tag).digest()


def test_packet():
    for name, wanted in DIGESTS.items():
        assert sha256((PACKET / name).read_bytes()).hexdigest() == wanted
    raw = bytes.fromhex((PACKET / "base.hex").read_text(encoding="ascii"))
    assert raw == pack("<5I", LAW, 1, Q, 17, 0)
    link = digest(b"st-rp-genesis", raw)
    lines = (PACKET / "base.chain").read_bytes().splitlines(keepends=True)
    assert len(lines) == 1001 and lines[0].split()[2].decode() == GENESIS
    for t, line in enumerate(lines):
        root = bytes.fromhex(line.split()[2].decode())
        link = digest(b"st-block", pack("<32sQI32s72x", link, t, LAW, root))
        assert line == f"{t} {link.hex()} {root.hex()} 0 0 0 0 0\n".encode()
    assert link.hex() == TIP
    rows = bytes.fromhex((PACKET / "rows.hex").read_text(encoding="ascii"))
    assert len(rows) == 32000
    assert digest(b"st-rp-pub", link + pack("<Q", 1000) + rows).hex() == PUBLICATION


def integers(numbers):
    buf = bytearray()
    for x in numbers:
        n = (abs(x).bit_length() + 7) // 8
        buf.extend(pack("<BI", int(x < 0), n))
        buf.extend(abs(x).to_bytes(n, "little"))
    return bytes(buf)


def oracle():
    """No project imports. E,N alone evolve. Infer W,S by the parity reflection."""
    x, y, u, v = 1, 0, 0, -1
    den, pulse, field, angle, current = 1, 1, 1, 0, 0
    meta = (LAW, 4, 4, 355, 904, 256, 65544, 1, Q, 17, 0, 1, 256, -1, 64, 4, 64)
    for t in range(1001):
        if t:
            h = angle - 355 * field
            divisor = 904 * (pulse << 17)
            lower, rem = divmod(Q * abs(h), divisor)
            a = lower + int(2*rem > divisor or (2*rem == divisor and lower % 2 == 1))
            a = -a if h < 0 else a
            b, c, d = (2*Q-a)*(2*Q+a), 4*Q*a, 4*Q*Q+a*a
            # Remove the fixed carriers from the EN pair. No lattice scatter.
            x, y, u, v = (c*(x+u) + b*(y+v), c*(y+v) - b*(x+u),
                          c*(x-u) - b*(y-v), b*(x-u) + c*(y-v))
            f = 2*d*d
            pulse *= f
            den *= d
            # E and N share 2*pulse of weight. W has N's weight.
            current = (x*x + y*y - pulse) << 10
            field, angle = f*field - current, f*h
        parity = 1 - 2*(t % 2)
        z = ((x, y), (u, v), (-parity*v, parity*u), (parity*y, -parity*x))
        work = (pulse-field)*(pulse+field)
        raw = integers((*meta, t, t, den, field, angle, work, -current))
        yield digest(b"st-rphase-v01", raw + integers(n for pair in z for n in pair)), z


def crosscheck():
    rows = (PACKET / "rows.hex").read_bytes().splitlines()
    lines = (PACKET / "base.chain").read_bytes().splitlines()
    for t, (line, (root, z)) in enumerate(zip(lines, oracle(), strict=True)):
        assert line.split()[2] == root.hex().encode(), t
        if t:
            phases = []
            for _ in range(4):
                phases.append(integers(n for pair in z for n in pair))
                z = tuple((-y, x) for x, y in z)
            cells = b"".join(digest(b"st-rp-cell", pack("<QB", t, i) + phases[(i%4 - i//4) % 4])
                             for i in range(16))
            row = digest(b"st-rp-row", bytes.fromhex(line.split()[1].decode()) + cells)
            assert rows[t-1] == row.hex().encode(), t
    print("PASS independent EN recurrence: 1001 roots, 1000 links after genesis, 16000 cell commitments")


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("requires assertions enabled")
    test_packet()
    crosscheck()
