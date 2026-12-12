"""Independent replication: the C ledger rebuilds the published forced channel chains from their parameters alone.

runs/2026-12-12_forced_channel_chain.json publishes the identity of four 5,136-block Poiseuille chains built by the
NumPy engines and replayed by the Python reference: genesis commitment, terminal height, tip hash. This script hands
only the public parameters (seed, box, density, walls, force direction and threshold) to impl/c/stledger.c, which
shares no code with Python (own BLAKE2b, collision rule, force PRF, Merkle tree, header layout), lets it compute
every block itself, and compares what it prints with the published identity:
  - the tip line must equal the published tip hash, cumulative firings, force impulse and obstacle impulse at the
    terminal height (the tip hash binds every earlier header, back to the genesis commitment);
  - then the C chain with one mid-chain field changed by one unit must be rejected by `--verify --forced` at that block.
Under the collision resistance of the header and state commitments, equal tip hashes mean the two separately written
programs agree on all 4 x 5,135 committed state transitions. That is cross-implementation reproducibility for these
workloads; it is not universal equivalence, independent authorship, or new evidence about the physics.

Usage: python experiments/forced_chain_c_replication.py [--quick | --tips]     (needs a C compiler)
  --quick  one short chain compared block by block with the Python engine instead of the published runs
  --tips   all four published chains rebuilt at full size, identities compared; no replay or tampering (CI, ~2 min)
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import platform
import shutil
import subprocess
import sys
import tempfile
import time

ROOT = os.path.join(os.path.dirname(__file__), "..")
sys.path.insert(0, os.path.join(ROOT, "src"))

from simtheory import forced_ledger as F  # noqa: E402


# The identities published in runs/2026-12-12_forced_channel_chain.md (merged in PR #28, commit 064dba8), pinned here
# so that an emptied, shortened or edited manifest cannot make this script pass (ChatGPT review of PR #29, round 2).
PUBLISHED = {
    "61" * 32: "a1bf0b9a272391dde8a9e5820dba1c1300c767129f0ef37f0628f1189aab00d5",
    "62" * 32: "0aceed09d22baa1b491528b3c0b84f3da5a88cadc3613505616478f7d217ce68",
    "63" * 32: "0b37979fbdb028fdef12732b225879de0761ad1cd04557719068fa773fd59aba",
    "64" * 32: "b727760c4839de4f0f1850ebf2bdc3c2716f340a6de9b57b319bf669f183798d",
}
TERMINAL_HEIGHT = 5135

FLAGS = ["-std=c99", "-O2", "-Wall", "-Wextra", "-Werror", "-pedantic"]
ENV: dict[str, str] = {}


def build() -> str:
    cc = shutil.which(os.environ.get("CC", "cc")) or shutil.which("gcc") or shutil.which("clang")
    if cc is None:
        sys.exit("no C compiler found")
    out = os.path.join(tempfile.mkdtemp(), "stledger")
    src = os.path.join(ROOT, "impl", "c", "stledger.c")
    subprocess.run([cc, *FLAGS, "-o", out, src], check=True)
    # What exactly ran: compiler, flags, the source file's own hash, the commit and the machine.
    version = subprocess.run([cc, "--version"], capture_output=True, text=True).stdout.splitlines()[0]
    commit = subprocess.run(["git", "-C", ROOT, "rev-parse", "HEAD"], capture_output=True, text=True).stdout.strip()
    with open(src, "rb") as fh:
        digest = hashlib.sha256(fh.read()).hexdigest()
    ENV.update({"compiler": version, "flags": " ".join(FLAGS), "stledger_c_sha256": digest,
                "git_commit_at_run": commit or "unknown", "machine": f"{platform.system()} {platform.machine()}",
                "python": platform.python_version()})
    return out


def c_chain(binary: str, seed: bytes, W: int, H: int, a: int, d: int, k: int, thr: int, ticks: int) -> tuple[list[str], str]:
    walls = ";".join(f"{q},{r}" for r in (0, H + 1) for q in range(W))
    out = subprocess.run([binary, "--forced", str(k), str(thr), seed.hex(), str(W), str(H + 2), str(a), str(d),
                          str(ticks), walls], check=True, capture_output=True, text=True).stdout
    return out.splitlines(), walls


def c_verify(binary: str, seed: bytes, W: int, H: int, a: int, d: int, k: int, thr: int, walls: str,
             lines: list[str]) -> str:
    """Verdict of the C validator. Exit status must agree with the verdict: 0 with "ok N", 4 with "reject N";
    anything else (bad input, broken invariant, crash) aborts the script instead of counting as a rejection."""
    p = subprocess.run([binary, "--verify", "--forced", str(k), str(thr), seed.hex(), str(W), str(H + 2), str(a),
                        str(d), walls], input="\n".join(lines) + "\n", capture_output=True, text=True)
    verdict = p.stdout.strip()
    if (p.returncode, verdict.split(" ")[0]) not in ((0, "ok"), (4, "reject")):
        sys.exit(f"C validator failed: exit {p.returncode}, stdout {verdict!r}, stderr {p.stderr.strip()!r}")
    return verdict


def tamper(lines: list[str], n: int, field: int) -> list[str]:
    f = lines[n].split()
    f[field] = str(int(f[field]) + 1)
    return lines[:n] + [" ".join(f)] + lines[n + 1:]


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--quick", action="store_true")
    ap.add_argument("--tips", action="store_true",
                    help="rebuild all four published chains in C and compare the identities only (CI; no replay, no JSON)")
    args = ap.parse_args()
    binary = build()
    ok = True
    if args.quick:
        seed, W, H, a, d, k, thr, ticks = bytes([7]) * 32, 32, 8, 1, 4, 0, 1 << 28, 60
        lines, walls = c_chain(binary, seed, W, H, a, d, k, thr, ticks)
        c = F.ForcedChain.start(seed, W, H + 2, a, d, k, thr, frozenset((q, r) for q in range(W) for r in (0, H + 1)))
        for _ in range(ticks):
            c.advance_fast()
        same = [ln.split()[1] for ln in lines] == [b.hash().hex() for b in c.blocks]
        accept = c_verify(binary, seed, W, H, a, d, k, thr, walls, lines)
        rej = c_verify(binary, seed, W, H, a, d, k, thr, walls, tamper(lines, 30, 8))
        print(f"quick: {ticks + 1} block hashes C == Python: {same}; firings {c.blocks[-1].force_firings}; "
              f"C verify of its own chain: {accept}; tampered firings: {rej}")
        ok = same and accept == f"ok {ticks}" and rej == "reject 30" and c.blocks[-1].force_firings > 0
    else:
        pub = json.load(open(os.path.join(ROOT, "runs", "2026-12-12_forced_channel_chain.json")))
        got = {r.get("seed_hex"): r.get("tip_hash") for r in pub["runs"]}
        if got != PUBLISHED or len(pub["runs"]) != len(PUBLISHED) or any(
                r["terminal_height"] != TERMINAL_HEIGHT or r["blocks"] != TERMINAL_HEIGHT + 1 for r in pub["runs"]):
            sys.exit("the manifest does not hold exactly the four published chain identities")
        results = []
        for r in pub["runs"]:
            # Only the declared inputs of the published record are used: full seed, box, density, direction, threshold.
            seed = bytes.fromhex(r["seed_hex"])
            if len(seed) != 32:
                sys.exit("published seed is not 32 bytes")
            a, d, k = r["a"], r["d"], r["k"]
            t0 = time.time()
            lines, walls = c_chain(binary, seed, r["W"], r["H"], a, d, k, r["threshold"], r["terminal_height"])
            dt = time.time() - t0
            tip = lines[-1].split()
            match = (int(tip[0]) == r["terminal_height"] and tip[1] == r["tip_hash"] and int(tip[8]) == r["firings"]
                     and [int(tip[9]), int(tip[10])] == r["force_impulse"]
                     and [int(tip[6]), int(tip[7])] == r["obstacle_impulse"] and len(lines) == r["blocks"])
            if args.tips:
                print(f"seed {r['seed']}: {len(lines)} blocks in {dt:.1f} s, tip {tip[1][:16]}... "
                      f"{'equals' if match else 'DIFFERS FROM'} the published identity")
                ok = ok and match
                continue
            mid = r["terminal_height"] // 2
            t0 = time.time()
            accept = c_verify(binary, seed, r["W"], r["H"], a, d, k, r["threshold"], walls, lines)
            vt = time.time() - t0
            rejections = {name: c_verify(binary, seed, r["W"], r["H"], a, d, k, r["threshold"], walls, tamper(lines, mid, f))
                          for name, f in (("firings +1", 8), ("force impulse +1", 9), ("momentum +1", 4), ("mass +1", 3))}
            good = match and accept == f"ok {r['terminal_height']}" and all(v == f"reject {mid}" for v in rejections.values())
            ok = ok and good
            results.append({"seed": r["seed"], "blocks": len(lines), "c_tip_hash": tip[1], "published_tip_hash": r["tip_hash"],
                            "tip_matches_published_identity": match, "c_build_s": round(dt, 1), "c_verify": accept,
                            "c_verify_s": round(vt, 1), "tampered_mid_block": rejections})
            print(json.dumps(results[-1]))
        if not args.tips:
            with open(os.path.join(ROOT, "runs", "2026-12-12_forced_chain_c_replication.json"), "w") as fh:
                json.dump({"all_match": ok, "environment": ENV, "runs": results}, fh, indent=1)
    print("PASS" if ok else "FAIL")
    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main()
