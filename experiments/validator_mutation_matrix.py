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
    # ---- parsing, ranges and arguments (spec 2, 6, 10, 11): proposed and first run by Grok in its review of
    # pull request 63, rerun here. P2 and P15 to P18 are outside the verify command, so only COMMANDS can catch them.
    ("P1", "arguments", "The seed argument may be written in upper-case hex", "upper-case digits refused",
     "if (c >= 'A' && c <= 'F') return c - 'A' + 10;", "if (0) return c - 'A' + 10;"),
    ("P2", "selftest", "The self-test compares with the RFC 7693 digest", "last digit of the expected digest changed",
     "ba80a53f981c4d0d6a2797b69f12f6e94c212f14685ac4b74b12bb6fdbffa2d1",
     "ba80a53f981c4d0d6a2797b69f12f6e94c212f14685ac4b74b12bb6fdbffa2d0"),
    ("P3", "numbers", "A signed decimal has no leading zero and is never -0", "leading zeros and -0 accepted",
     "if (dig[0] == '0' && (dig[1] != '\\0' || dig != s)) return 0;", "if (0) return 0;"),
    ("P4", "chain text", "The verdict ok N names the last height", "ok N+1 printed",
     'printf("ok %lld\\n", t);', 'printf("ok %lld\\n", t + 1);'),
    ("P5", "numbers", "A cumulative impulse that leaves 64 bits is an error", "first component added unchecked",
     "if (!add_i64(h.i1, di1, &c.i1) || !add_i64(h.i2, di2, &c.i2) ||",
     "if (((c.i1 = (int64_t)((uint64_t)h.i1 + (uint64_t)di1)), 0) || !add_i64(h.i2, di2, &c.i2) ||"),
    ("P6", "arguments", "An obstacle with a negative coordinate is refused", "negative coordinates accepted",
     "q < 0 || r < 0 || q >= W || r >= Hh", "q >= W || r >= Hh"),
    ("P7", "arguments", "A box side is at most 65536", "sides up to 100000 accepted",
     "W > 65536 || Hh > 65536", "W > 100000 || Hh > 100000"),
    ("P8", "arguments", "d is at most 2^32 - 1", "d up to 2^33 - 1 accepted",
     "D > 0xFFFFFFFFLL", "D > 0x1FFFFFFFFLL"),
    ("P9", "arguments", "a is at most d", "a = d + 1 accepted",
     "A > D", "A > D + 1"),
    ("P10", "arguments", "The force threshold is at most 2^32", "thresholds up to 2^33 accepted",
     "FT > 0x100000000LL", "FT > 0x200000000LL"),
    ("P11", "arguments", "The force direction is 0 to 5", "direction 6 accepted",
     "FK > 5", "FK > 6"),
    ("P12", "numbers", "A hash is exactly 64 hex digits", "longer strings accepted",
     "if (len != 2 * n) return 0;", "if (len < 2 * n) return 0;"),
    ("P13", "numbers", "A character that is not a hex digit is refused", "such characters read as a digit",
     "if (hi < 0 || lo < 0) return 0;", "if (0) return 0;"),
    ("P14", "arguments", "Every obstacle entry is q,r", "the check for the comma removed",
     "if (!comma) { ok = 0; break; }", "if (0) { ok = 0; break; }"),
    ("P15", "numbers", "An unsigned decimal has no leading zero", "leading zeros accepted",
     "if (!(*s >= '0' && *s <= '9') || (s[0] == '0' && s[1] != '\\0')) return 0;",
     "if (!(*s >= '0' && *s <= '9')) return 0;"),
    ("P16", "numbers", "A signed decimal outside 64 bits is refused", "the value saturates instead",
     "return errno == 0 && end != s && *end == '\\0';", "return end != s && *end == '\\0';"),
    ("P17", "numbers", "An unsigned decimal outside 64 bits is refused", "the value saturates instead",
     "return errno == 0 && *end == '\\0';", "return *end == '\\0';"),
    ("P18", "arguments", "A negative number of ticks is refused", "negative tick counts accepted",
     "T < 0) {", "0) {"),
    ("P19", "arguments", "A box side is at least 4", "smaller boxes accepted",
     "W < 4 || Hh < 4 ||", ""),
    ("P20", "selftest", "The self-test fails when the digest differs", "the self-test always succeeds",
     'if (strcmp(got, want)) { printf("FAIL %s\\n", got); return 3; }',
     'if (0) { printf("FAIL %s\\n", got); return 3; }'),
    # ---- single-field faults (Grok, 11 AM run 2026-12-14; answers ChatGPT's note that R1, R3, H3 are composite) ----
    ("R4", "state root", "Each leaf binds the cell's q coordinate", "leaf ignores q",
     "put_i64(&b, q); put_i64(&b, r); put_u8(&b, cells[(size_t)r * W + q]);",
     "put_i64(&b, 0); put_i64(&b, r); put_u8(&b, cells[(size_t)r * W + q]);"),
    ("R5", "state root", "Each leaf binds the cell's r coordinate", "leaf ignores r",
     "put_i64(&b, q); put_i64(&b, r); put_u8(&b, cells[(size_t)r * W + q]);",
     "put_i64(&b, q); put_i64(&b, 0); put_u8(&b, cells[(size_t)r * W + q]);"),
    ("R6", "state root", "The root binds the box width", "width left out of the root",
     "put_u32(&b, W); put_u32(&b, Hh); put(&b, lvl[0], 32);",
     "put_u32(&b, 0); put_u32(&b, Hh); put(&b, lvl[0], 32);"),
    ("R7", "state root", "The root binds the box height", "height left out of the root",
     "put_u32(&b, W); put_u32(&b, Hh); put(&b, lvl[0], 32);",
     "put_u32(&b, W); put_u32(&b, 0); put(&b, lvl[0], 32);"),
    ("R8", "state root", "Left and right children are ordered in the tree", "left and right child swapped",
     "memcpy(cat, lvl[k], 32); memcpy(cat + 32, lvl[k + 1], 32);",
     "memcpy(cat, lvl[k + 1], 32); memcpy(cat + 32, lvl[k], 32);"),
    ("H7", "header", "The claimed mass equals the recomputed mass", "mass printed as 0 in the recomputed line",
     "(unsigned long long)h->mass,", "(unsigned long long)0,"),
    ("H8", "header", "The claimed momentum along e1 equals the recomputed one", "that momentum printed as 0",
     "(long long)h->p1,", "(long long)0,"),
    ("H9", "header", "The claimed momentum along e2 equals the recomputed one", "that momentum printed as 0",
     "(long long)h->p2,", "(long long)0,"),
    ("H10", "header", "The claimed obstacle impulse along e1 equals the recomputed one", "that impulse printed as 0",
     "(long long)h->i1,", "(long long)0,"),
    ("H11", "header", "The claimed obstacle impulse along e2 equals the recomputed one", "that impulse printed as 0",
     "(long long)h->i2)", "(long long)0)"),
    ("H12", "header", "The claimed height equals the recomputed height", "height printed as 0",
     "(unsigned long long)h->height, hx, rx,", "(unsigned long long)0, hx, rx,"),
    ("H13", "header", "The claimed state root equals the recomputed one", "state root printed as zeros",
     'sprintf(rx + 2 * i, "%02x", h->root[i]);', 'sprintf(rx + 2 * i, "%02x", 0);'),
    ("F8", "force", "A force needs the source channel occupied", "that check removed",
     "if ((s & OBST) || !((s >> src) & 1u) || ((s >> k) & 1u)) return s;",
     "if ((s & OBST) || ((s >> k) & 1u)) return s;"),
    ("F9", "force", "A force needs the target channel empty", "that check removed",
     "if ((s & OBST) || !((s >> src) & 1u) || ((s >> k) & 1u)) return s;",
     "if ((s & OBST) || !((s >> src) & 1u)) return s;"),
    ("F10", "force", "A firing count that leaves its wire range is an error", "the range check removed",
     "if (parent > fmax || fired > fmax - parent) return 0;", "if (0) return 0;"),
    ("F11", "force", "Force impulse along e1 is computed by the checked routine", "computed inline as 2 x firings x direction",
     "c.f1 = force_impulse(c.ffired, DQ[FK]);", "c.f1 = (int64_t)(2 * c.ffired) * DQ[FK];"),
    ("F12", "force", "Force impulse along e2 is computed by the checked routine", "computed inline as 2 x firings x direction",
     "c.f2 = force_impulse(c.ffired, DR[FK]);", "c.f2 = (int64_t)(2 * c.ffired) * DR[FK];"),
]

# Commands other than --verify, which the file of tampered chains does not exercise: (name, arguments,
# exit status, first line of standard output or None). The unbroken tool must satisfy every one.
_S = "11" * 32
COMMANDS = [
    ("selftest", ["--selftest"], 0, "ok"),
    ("force-draw", ["--force-draw", _S, "0", "0", "0"], 0, None),
    ("force-draw tick 00", ["--force-draw", _S, "00", "0", "0"], 2, None),
    ("force-draw tick 2^64", ["--force-draw", _S, str(1 << 64), "0", "0"], 2, None),
    ("force-draw q 2^63", ["--force-draw", _S, "0", str(1 << 63), "0"], 2, None),
    ("build a chain of -1 ticks", [_S, "8", "8", "1", "2", "-1"], 2, None),
    ("book: firing count past the wire range", ["--book", "0", str(1 << 62), "1", "0", "0"], 3, "invalid"),
]

# Mutants the file cannot kill, with the reason. Empty means every listed rule is covered.
KNOWN_SURVIVORS = {
    "P5": "the cumulative obstacle impulse grows by at most 2 per cell per tick, so from genesis it cannot leave 64 "
          "bits in fewer than 2^62 / (W * H) ticks (2^30 for the largest box); no chain that fits in a file reaches "
          "the check. Reported so the gap is visible: the checked addition is unreachable by the verify command, "
          "not shown to be right by it.",
    "P20": "a self-test that cannot fail differs from the real one only on a machine whose BLAKE2b is wrong; no input "
           "to a correct build shows the difference. The digest itself is checked by P2 and by every chain.",
    "F11": "not a fault: the firing count is already bounded by the wire range (F10's check), so 2 x firings x "
           "direction stays in 64 bits and the inline form prints the same number for every input (at the single edge "
           "firings = 2^62 against a negative direction it gets there by wrap-around, which the checked routine "
           "avoids). No chain can tell the two apart; listed so that it is not mistaken for a gap.",
    "F12": "as F11, for the e2 direction.",
}


def build(cc, old, new, out):
    src = SRC.read_text()
    assert src.count(old) == 1, f"mutation site not unique or missing: {old[:50]!r}"
    c = out.with_suffix(".c")
    c.write_text(src.replace(old, new))
    subprocess.run([cc, "-std=c99", "-O1", "-w", "-o", str(out), str(c)], check=True)


def failed_commands(exe):
    """Names of the COMMANDS whose exit status or first output line the tool gets wrong."""
    bad = []
    for name, args, status, line in COMMANDS:
        p = subprocess.run([str(exe)] + args, input=b"", capture_output=True, timeout=60)
        first = p.stdout.decode("utf-8", "replace").split("\n")[0]
        if p.returncode != status or (line is not None and first != line):
            bad.append(name)
    return bad


def run_one(cc, tmp, m, honest_ids):
    mid, area, rule, change, old, new = m
    exe = Path(tmp) / mid
    build(cc, old, new, exe)
    _, failures = checker.check(str(FILE), [str(exe)])
    ids = [f[0] for f in failures]
    commands = failed_commands(exe)
    tampered = [i for i in ids if i not in honest_ids]
    honest = [i for i in ids if i in honest_ids]
    # An honest chain the broken tool can no longer rebuild isolates a physics or hashing rule best;
    # a rule about what must be refused can only be isolated by a tampered case.
    pick = min(honest or tampered, key=lambda i: (len(i), i)) if ids else None
    if pick is None and commands:
        pick = "command: " + commands[0]
    return {"id": mid, "area": area, "rule": rule, "change": change, "killed_by": len(ids),
            "killed_by_tampered": len(tampered), "killed_by_commands": len(commands), "chains": sorted({i.split("/")[0] for i in ids}), "example": pick}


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
        assert not failed_commands(base), "the unbroken tool must satisfy every command check"
        with ThreadPoolExecutor(4) as pool:
            rows = list(pool.map(lambda m: run_one(cc, tmp, m, honest_ids), MUTANTS))
    return {"file": FILE.name, "cases": total, "tool": "impl/c/stledger.c", "commands": [c[0] for c in COMMANDS],
            "mutants": rows,
            "known_survivors": KNOWN_SURVIVORS}


def table(result):
    out = ["| Id | Area | Rule the validator must enforce | Broken tool | Cases that catch it | of which tampered | Other commands that catch it | Chains | One case that catches it |",
           "|---|---|---|---|---:|---:|---:|---:|---|"]
    for r in result["mutants"]:
        ex = f"`{r['example']}`" if r["example"] else "none (survives)"
        out.append(f"| {r['id']} | {r['area']} | {r['rule']} | {r['change']} | {r['killed_by']} | "
                   f"{r['killed_by_tampered']} | {r['killed_by_commands']} | {len(r['chains'])} | {ex} |")
    return "\n".join(out)


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--write", action="store_true", help="write the JSON next to the run note")
    opts = ap.parse_args()
    result = run()
    print(table(result))
    survivors = [r["id"] for r in result["mutants"] if r["killed_by"] == 0 and r["killed_by_commands"] == 0]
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
