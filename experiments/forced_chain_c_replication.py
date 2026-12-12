"""Independent replication: the C ledger rebuilds the published forced channel chains from their parameters alone.

runs/2026-12-12_forced_channel_chain.json publishes the identity of four 5,136-block Poiseuille chains built by the
NumPy engines and replayed by the Python reference: genesis commitment, terminal height, tip hash. This script hands
only the public parameters (seed, box, density, walls, force direction and threshold) to impl/c/stledger.c, which
shares no code with Python (own BLAKE2b, collision rule, force PRF, Merkle tree, header layout), lets it compute
every block itself, and compares what it prints with the published identity:
  - the tip line must equal the published tip hash, cumulative firings, force impulse and obstacle impulse at the
    terminal height (the tip hash binds every earlier header, back to the genesis commitment);
  - then the C chain with one mid-chain field changed by one unit must be rejected by `--verify --forced` at that block.
A match means two independent programs agree on every one of 4 x 5,135 transitions (the hash chain binds them all).

Usage: python experiments/forced_chain_c_replication.py [--quick]     (needs a C compiler; --quick: one short chain
compared block by block with the Python reference instead of the published runs)
"""

from __future__ import annotations

import argparse
import json
import os
import shutil
import subprocess
import sys
import tempfile
import time

ROOT = os.path.join(os.path.dirname(__file__), "..")
sys.path.insert(0, os.path.join(ROOT, "src"))

from simtheory import forced_ledger as F  # noqa: E402

A, D, K = 1, 4, 0


def build() -> str:
    cc = shutil.which(os.environ.get("CC", "cc")) or shutil.which("gcc") or shutil.which("clang")
    if cc is None:
        sys.exit("no C compiler found")
    out = os.path.join(tempfile.mkdtemp(), "stledger")
    subprocess.run([cc, "-std=c99", "-O2", "-Wall", "-Wextra", "-Werror", "-pedantic", "-o", out,
                    os.path.join(ROOT, "impl", "c", "stledger.c")], check=True)
    return out


def c_chain(binary: str, seed: bytes, W: int, H: int, thr: int, ticks: int) -> tuple[list[str], str]:
    walls = ";".join(f"{q},{r}" for r in (0, H + 1) for q in range(W))
    out = subprocess.run([binary, "--forced", str(K), str(thr), seed.hex(), str(W), str(H + 2), str(A), str(D),
                          str(ticks), walls], check=True, capture_output=True, text=True).stdout
    return out.splitlines(), walls


def c_verify(binary: str, seed: bytes, W: int, H: int, thr: int, walls: str, lines: list[str]) -> str:
    p = subprocess.run([binary, "--verify", "--forced", str(K), str(thr), seed.hex(), str(W), str(H + 2), str(A),
                        str(D), walls], input="\n".join(lines) + "\n", capture_output=True, text=True)
    return p.stdout.strip()


def tamper(lines: list[str], n: int, field: int) -> list[str]:
    f = lines[n].split()
    f[field] = str(int(f[field]) + 1)
    return lines[:n] + [" ".join(f)] + lines[n + 1:]


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--quick", action="store_true")
    args = ap.parse_args()
    binary = build()
    ok = True
    if args.quick:
        seed, W, H, thr, ticks = bytes([7]) * 32, 32, 8, 1 << 28, 60
        lines, walls = c_chain(binary, seed, W, H, thr, ticks)
        c = F.ForcedChain.start(seed, W, H + 2, A, D, K, thr, frozenset((q, r) for q in range(W) for r in (0, H + 1)))
        for _ in range(ticks):
            c.advance_fast()
        same = [ln.split()[1] for ln in lines] == [b.hash().hex() for b in c.blocks]
        rej = c_verify(binary, seed, W, H, thr, walls, tamper(lines, 30, 8))
        print(f"quick: {ticks + 1} block hashes C == Python: {same}; firings {c.blocks[-1].force_firings}; "
              f"C verify of its own chain: {c_verify(binary, seed, W, H, thr, walls, lines)}; tampered firings: {rej}")
        ok = same and rej == "reject 30" and c.blocks[-1].force_firings > 0
    else:
        pub = json.load(open(os.path.join(ROOT, "runs", "2026-12-12_forced_channel_chain.json")))
        results = []
        for r in pub["runs"]:
            seed = bytes.fromhex(r["seed"][:2]) * 32
            t0 = time.time()
            lines, walls = c_chain(binary, seed, r["W"], r["H"], r["threshold"], r["terminal_height"])
            dt = time.time() - t0
            tip = lines[-1].split()
            match = (int(tip[0]) == r["terminal_height"] and tip[1] == r["tip_hash"] and int(tip[8]) == r["firings"]
                     and [int(tip[9]), int(tip[10])] == r["force_impulse"]
                     and [int(tip[6]), int(tip[7])] == r["obstacle_impulse"] and len(lines) == r["blocks"])
            mid = r["terminal_height"] // 2
            t0 = time.time()
            accept = c_verify(binary, seed, r["W"], r["H"], r["threshold"], walls, lines)
            vt = time.time() - t0
            rejections = {name: c_verify(binary, seed, r["W"], r["H"], r["threshold"], walls, tamper(lines, mid, f))
                          for name, f in (("firings +1", 8), ("force impulse +1", 9), ("momentum +1", 4), ("mass +1", 3))}
            good = match and accept == f"ok {r['terminal_height']}" and all(v == f"reject {mid}" for v in rejections.values())
            ok = ok and good
            results.append({"seed": r["seed"], "blocks": len(lines), "c_tip_hash": tip[1], "published_tip_hash": r["tip_hash"],
                            "tip_matches_published_identity": match, "c_build_s": round(dt, 1), "c_verify": accept,
                            "c_verify_s": round(vt, 1), "tampered_mid_block": rejections})
            print(json.dumps(results[-1]))
        with open(os.path.join(ROOT, "runs", "2026-12-12_forced_chain_c_replication.json"), "w") as fh:
            json.dump({"all_match": ok, "runs": results}, fh, indent=1)
    print("PASS" if ok else "FAIL")
    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main()
