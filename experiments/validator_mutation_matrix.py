#!/usr/bin/env python3
"""Rule-by-rule mutation matrix for the file of tampered chains.

For every consensus rule a validator must enforce, break exactly that rule in a copy of the C verify
tool (one textual change), build it, and run the file of tampered chains against the broken tool.
A rule is covered only if at least one case of the file fails on the broken tool ("kills the mutant").
The table lists, per rule, how many cases kill it, how many of those are tampered cases (as opposed to
honest chains that the broken tool can no longer rebuild), and one case that isolates it.

    python experiments/validator_mutation_matrix.py            # print the table, exit 1 on a survivor
    python experiments/validator_mutation_matrix.py --write    # also rewrite the run note's table and JSON

A mutant that survives is a hole in the file, not a failure of the tool; it is reported, never hidden.
Known survivors are listed in KNOWN_SURVIVORS with the reason, so the exit status stays meaningful.
"""

import argparse
import json
import shutil
import subprocess
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "impl"))
import check_validator as checker  # noqa: E402

FILE = ROOT / "tests" / "golden" / "tampered_chains_v0_1.json"
SRC = ROOT / "impl" / "c" / "stledger.c"
NOTE_JSON = ROOT / "runs" / "2026-12-14_validator_mutation_matrix.json"

# (id, area, rule the validator must enforce, the one change that breaks it, old text, new text)
MUTANTS = [
    # ---- collision (spec 4.1) ----
    ("C1", "collision", "A head-on pair turns by the side its tie bit names", "the two turns swapped",
     "return bit ? rot6(pair, 1) : rot6(pair, -1);", "return bit ? rot6(pair, -1) : rot6(pair, 1);"),
    ("C2", "collision", "A head-on pair always turns", "head-on pairs pass through each other",
     "return bit ? rot6(pair, 1) : rot6(pair, -1);", "return pair;"),
    ("C3", "collision", "Three particles at 120 degrees {0,2,4} reverse", "that triple left unchanged",
     "    if (ch == 0x15u) return 0x2Au; /* {0,2,4} -> {1,3,5} */\n", ""),
    ("C4", "collision", "Three particles at 120 degrees {1,3,5} reverse", "that triple left unchanged",
     "    if (ch == 0x2Au) return 0x15u;\n", ""),
    ("C5", "collision", "An obstacle cell sends every particle back (i to i+3)", "obstacle cells let particles through",
     "return OBST | rot6(ch, 3);", "return OBST | ch;"),
    # ---- tie bits (spec 4.1) ----
    ("T1", "tie bit", "The tie bit of block n+1 is drawn at tick n (the parent height)", "tick n+1 used",
     "tie_bit(seed, (uint64_t)t, q, r)", "tie_bit(seed, (uint64_t)t + 1, q, r)"),
    ("T2", "tie bit", "The tie bit is the lowest bit of the digest's first byte", "the second-lowest bit used",
     "return d[0] & 1u;", "return (d[0] >> 1) & 1u;"),
    ("T3", "tie bit", "The tie bit hashes the cell as (q, r)", "hashed as (r, q)",
     "put(&b, seed, 32); put_u64(&b, tick); put_i64(&b, q); put_i64(&b, r);",
     "put(&b, seed, 32); put_u64(&b, tick); put_i64(&b, r); put_i64(&b, q);"),
    # ---- streaming (spec 4.2) ----
    ("S1", "streaming", "A particle in channel i moves one cell along direction i", "moved against its direction",
     "int64_t sq = wrap(q - DQ[i], W), sr = wrap(r - DR[i], Hh);",
     "int64_t sq = wrap(q + DQ[i], W), sr = wrap(r + DR[i], Hh);"),
    ("S2", "streaming", "The box is periodic in both directions", "particles stop at the box edge",
     "static int64_t wrap(int64_t x, int64_t m) { return ((x % m) + m) % m; }",
     "static int64_t wrap(int64_t x, int64_t m) { return x < 0 ? 0 : x >= m ? m - 1 : x; }"),
    ("S3", "streaming", "The obstacle flag stays on its cell", "the flag is lost after one tick",
     "unsigned s = cur[(size_t)r * W + q] & OBST;", "unsigned s = 0;"),
    # ---- obstacle impulse book (spec 5 and 11) ----
    ("I1", "obstacle impulse", "Momentum absorbed by obstacles is added to the impulse fields", "impulse never booked",
     "if (s & OBST) { di1 += b1 - a1; di2 += b2 - a2; }", "if (s & OBST) { di1 += 0; di2 += 0; }"),
    ("I2", "obstacle impulse", "The impulse fields are cumulative from genesis", "per-block impulse written",
     "!add_i64(h.i1, di1, &c.i1) || !add_i64(h.i2, di2, &c.i2)", "!add_i64(0, di1, &c.i1) || !add_i64(0, di2, &c.i2)"),
    # ---- body force (spec 11) ----
    ("F1", "force", "The force draw of block n+1 uses tick n", "tick n+1 used",
     "force_cell(cur[k], fkey, (uint64_t)t, q, r,", "force_cell(cur[k], fkey, (uint64_t)t + 1, q, r,"),
    ("F2", "force", "A cell fires only when draw < threshold (strict)", "fires when draw <= threshold",
     "if (force_draw(key, tick, q, r) >= threshold) return s;", "if (force_draw(key, tick, q, r) > threshold) return s;"),
    ("F3", "force", "Obstacle cells are never forced", "obstacle cells forced like fluid",
     "if ((s & OBST) || !((s >> src) & 1u) || ((s >> k) & 1u)) return s;",
     "if (!((s >> src) & 1u) || ((s >> k) & 1u)) return s;"),
    ("F4", "force", "The force draw hashes the cell as (q, r)", "hashed as (r, q)",
     "    z = mix64(z ^ ((uint64_t)q * 0xBF58476D1CE4E5B9ULL));\n    z = mix64(z ^ ((uint64_t)r * 0x94D049BB133111EBULL));",
     "    z = mix64(z ^ ((uint64_t)r * 0xBF58476D1CE4E5B9ULL));\n    z = mix64(z ^ ((uint64_t)q * 0x94D049BB133111EBULL));"),
    ("F5", "force", "The firing count is cumulative from genesis", "per-block count written",
     "    *out = parent + fired;\n    return 1;", "    *out = fired + 0 * parent;\n    return 1;"),
    ("F6", "force", "Force impulse is 2 x firings x direction", "1 x firings written",
     "if (c > 0) return (int64_t)(2 * firings);", "if (c > 0) return (int64_t)(firings);"),
    ("F7", "force", "The force key is derived from the chain's seed", "a fixed key used",
     "const uint64_t fkey = forced ? force_key(seed) : 0;", "const uint64_t fkey = forced ? 12345 : 0;"),
    # ---- state root (spec 3) ----
    ("R1", "state root", "Each leaf binds the cell's coordinates", "leaf is the cell byte alone",
     "put_i64(&b, q); put_i64(&b, r); put_u8(&b, cells[(size_t)r * W + q]);", "put_u8(&b, cells[(size_t)r * W + q]);"),
    ("R2", "state root", "An odd node is promoted, never duplicated", "odd node hashed with itself",
     "if (n % 2) memmove(lvl[m++], lvl[n - 1], 32);",
     "if (n % 2) { uint8_t cat[64]; memcpy(cat, lvl[n - 1], 32); memcpy(cat + 32, lvl[n - 1], 32); "
     "H(\"st-node\", cat, 64, lvl[m++]); }"),
    ("R3", "state root", "The root binds the box width and height", "box size left out of the root",
     "put_u32(&b, W); put_u32(&b, Hh); put(&b, lvl[0], 32);", "put(&b, lvl[0], 32);"),
    # ---- header and chaining (spec 5) ----
    ("H1", "header", "Each block's parent field is the hash of the previous header", "genesis commitment copied forward",
     "header_hash(&h, c.parent);", "memcpy(c.parent, h.parent, 32);"),
    ("H2", "header", "The block hash binds the producer field", "producer hashed as zero",
     "    put(b, h->producer, 32);\n", "    { static const uint8_t z[32] = {0}; put(b, z, 32); }\n"),
    ("H3", "header", "The whole claimed line equals the recomputed line", "line not compared",
     "if (bad || strcmp(mine, claim)) {", "if (bad) {"),
    ("H4", "header", "The whole claimed line equals the recomputed line", "only the first 70 characters compared",
     "if (bad || strcmp(mine, claim)) {", "if (bad || strncmp(mine, claim, 70)) {"),
    ("H5", "header", "Genesis has the zero producer", "genesis may name a producer",
     "else if (h->height == 0 && memcmp(h->producer, zero, 32)) bad = 1;", ""),
    ("H6", "header", "The producer is lower-case hex", "upper case accepted",
     "if (*c >= 'A' && *c <= 'F') bad = 1;", "if (*c >= 'A' && *c <= 'F') bad = 0;"),
    # ---- genesis (spec 6) ----
    ("G1", "genesis", "The commitment binds the density denominator", "denominator left out",
     "put_u32(&g, (uint32_t)A); put_u32(&g, (uint32_t)D); put(&g, obs_hash, 32);",
     "put_u32(&g, (uint32_t)A); put_u32(&g, (uint32_t)A); put(&g, obs_hash, 32);"),
    ("G2", "genesis", "The commitment binds the obstacle list", "obstacle hash left out",
     "put_u32(&g, (uint32_t)A); put_u32(&g, (uint32_t)D); put(&g, obs_hash, 32);",
     "put_u32(&g, (uint32_t)A); put_u32(&g, (uint32_t)D); put(&g, seed, 32);"),
    ("G3", "genesis", "The commitment binds width then height", "height then width",
     "put(&g, seed, 32); put_u32(&g, (uint32_t)W); put_u32(&g, (uint32_t)Hh);",
     "put(&g, seed, 32); put_u32(&g, (uint32_t)Hh); put_u32(&g, (uint32_t)W);"),
    ("G4", "genesis", "Obstacles are a set: duplicates do not change the chain", "duplicates kept",
     "if (u == 0 || cmp_qr(&obs[u - 1], &obs[k])) obs[u++] = obs[k];", "obs[u++] = obs[k];"),
    ("G5", "genesis", "Obstacles are a set: order does not change the chain", "list hashed in the order given",
     "        qsort(obs, nobs, sizeof *obs, cmp_qr);\n", ""),
    ("G6", "genesis", "A channel is filled when draw mod D < A (strict)", "filled when draw mod D <= A",
     "if (load64(d) % (uint64_t)D < (uint64_t)A) s |= 1u << i;", "if (load64(d) % (uint64_t)D <= (uint64_t)A) s |= 1u << i;"),
    ("G7", "genesis", "Obstacle cells start empty", "obstacle cells seeded like fluid",
     "            if (cur[(size_t)r * W + q] & OBST) continue;\n", ""),
    ("G8", "genesis", "Ruleset 3 commits the force threshold", "threshold left out of the commitment",
     "put(&f, gpar, 32); put_u8(&f, (unsigned)FK); put_u64(&f, (uint64_t)FT);",
     "put(&f, gpar, 32); put_u8(&f, (unsigned)FK); put_u64(&f, 0);"),
    ("G9", "genesis", "Ruleset 3 commits the force direction", "direction left out of the commitment",
     "put(&f, gpar, 32); put_u8(&f, (unsigned)FK); put_u64(&f, (uint64_t)FT);",
     "put(&f, gpar, 32); put_u8(&f, 0); put_u64(&f, (uint64_t)FT);"),
    ("G10", "genesis", "A forced chain has its own commitment (not ruleset 1's)", "ruleset-1 commitment used",
     "if (forced) { /* ruleset 3 commitment", "if (0) { /* ruleset 3 commitment"),
    # ---- text of the chain (spec 10) ----
    ("X1", "chain text", "An empty chain is rejected", "empty input accepted",
     'if (st == 0) { printf("reject 0 (empty chain)\\n"); rc = 4; goto done; }',
     'if (st == 0) { printf("ok 0\\n"); goto done; }'),
    ("X2", "chain text", "A zero byte in a line is rejected", "text after a zero byte ignored",
     "if (c == 0 || n + 1 >= cap) return -1;", "if (n + 1 >= cap) return -1;"),
    ("X3", "chain text", "An over-long line is rejected", "over-long line skipped, next line read",
     "if (c == 0 || n + 1 >= cap) return -1;",
     "if (c == 0) return -1;\n        if (n + 1 >= cap) { while ((c = fgetc(stdin)) != EOF && c != '\\n') {} n = 0; continue; }"),
    ("X4", "chain text", "Lines end with a newline only", "carriage return before the newline dropped",
     "    buf[n] = '\\0';\n    return 1;", "    if (n && buf[n - 1] == '\\r') n--;\n    buf[n] = '\\0';\n    return 1;"),
    # ---- command line (spec 10) ----
    ("U1", "command line", "--verify comes before --forced", "either order accepted",
     "&& !verify && !forced) verify = 1;", "&& !verify) verify = 1;"),
]

# Mutants the file cannot kill, with the reason. Empty means every listed rule is covered.
KNOWN_SURVIVORS = {
    "F2": "draw equal to threshold needs a cell whose 32-bit draw hits the threshold exactly; no committed chain has "
          "one (probability 2^-32 per eligible cell). Covered instead by the --force-draw golden vectors and the "
          "threshold 2^32 chain, where every eligible cell fires.",
}


def build(cc, old, new, out):
    src = SRC.read_text()
    assert src.count(old) == 1, f"mutation site not unique or missing: {old[:50]!r}"
    c = out.with_suffix(".c")
    c.write_text(src.replace(old, new))
    subprocess.run([cc, "-std=c99", "-O1", "-w", "-o", str(out), str(c)], check=True)


def run_one(cc, tmp, m, honest_ids):
    mid, area, rule, change, old, new = m
    exe = Path(tmp) / mid
    build(cc, old, new, exe)
    _, failures = checker.check(str(FILE), [str(exe)])
    ids = [f[0] for f in failures]
    tampered = [i for i in ids if i not in honest_ids]
    honest = [i for i in ids if i in honest_ids]
    # An honest chain the broken tool can no longer rebuild isolates a physics or hashing rule best;
    # a rule about what must be refused can only be isolated by a tampered case.
    pick = min(honest or tampered, key=lambda i: (len(i), i)) if ids else None
    return {"id": mid, "area": area, "rule": rule, "change": change, "killed_by": len(ids),
            "killed_by_tampered": len(tampered), "chains": sorted({i.split("/")[0] for i in ids}), "example": pick}


def run():
    cc = shutil.which("cc") or shutil.which("gcc")
    if cc is None:
        raise SystemExit("no C compiler")
    doc = json.loads(FILE.read_text())
    honest_ids = {c["id"] for c in doc["cases"] if c["exit"] == 0}
    with tempfile.TemporaryDirectory() as tmp:
        base = Path(tmp) / "base"
        subprocess.run([cc, "-std=c99", "-O1", "-o", str(base), str(SRC)], check=True)
        total, failures = checker.check(str(FILE), [str(base)])
        assert not failures, "the unbroken tool must pass every case"
        with ThreadPoolExecutor(4) as pool:
            rows = list(pool.map(lambda m: run_one(cc, tmp, m, honest_ids), MUTANTS))
    return {"file": FILE.name, "cases": total, "tool": "impl/c/stledger.c", "mutants": rows,
            "known_survivors": KNOWN_SURVIVORS}


def table(result):
    out = ["| Id | Area | Rule the validator must enforce | Broken tool | Cases that catch it | of which tampered | Chains | One case that catches it |",
           "|---|---|---|---|---:|---:|---:|---|"]
    for r in result["mutants"]:
        ex = f"`{r['example']}`" if r["example"] else "none (survives)"
        out.append(f"| {r['id']} | {r['area']} | {r['rule']} | {r['change']} | {r['killed_by']} | "
                   f"{r['killed_by_tampered']} | {len(r['chains'])} | {ex} |")
    return "\n".join(out)


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--write", action="store_true", help="write the JSON next to the run note")
    opts = ap.parse_args()
    result = run()
    print(table(result))
    survivors = [r["id"] for r in result["mutants"] if r["killed_by"] == 0]
    unexpected = sorted(set(survivors) - set(KNOWN_SURVIVORS))
    stale = sorted(set(KNOWN_SURVIVORS) - set(survivors))
    print(f"\n{len(result['mutants'])} broken tools, {len(result['mutants']) - len(survivors)} caught, "
          f"{len(survivors)} survive: {survivors}")
    if opts.write:
        NOTE_JSON.write_text(json.dumps(result, indent=1) + "\n")
    if unexpected or stale:
        print(f"unexpected survivors {unexpected}; listed as survivors but caught {stale}")
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
