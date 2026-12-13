/*
 * stledger.c: a second, independent implementation of the Phase 1 core ledger
 * (SPEC_CoreLedger v0.3, docs/SPEC_CORE_LEDGER.md), in C99 with no dependencies.
 *
 * It shares no code with the Python reference (src/simtheory/ledger.py): BLAKE2b is
 * implemented here from RFC 7693, the FHP-I collision rule is written from the spec text
 * (not copied as a table), and the Merkle tree, header encoding and genesis follow the
 * spec's byte layouts. If the two implementations ever disagree, one of them, or the spec,
 * is wrong; tests/test_c_impl.py checks golden vectors and a randomised differential run.
 *
 * Usage:
 *   stledger SEED_HEX W H A D TICKS [OBSTACLES]
 *     SEED_HEX   64 hex chars (32 bytes)
 *     OBSTACLES  "q,r;q,r;..." (optional)
 *   Prints one line per block, genesis first:
 *     height block_hash state_root mass p1 p2 impulse1 impulse2
 *   stledger --verify SEED_HEX W H A D [OBSTACLES] < chain
 *     reads a chain in the format above, recomputes every block (spec 7: recompute, don't trust)
 *     and prints "ok N" (exit 0) or "reject HEIGHT" at the first differing line (exit 4)
 *   stledger [--verify] --forced K THRESHOLD SEED_HEX W H A D ...
 *     ruleset 3 (SPEC_CoreLedger section 11): ruleset 1 physics plus the FORCING v0.1 body force after
 *     streaming, direction K in 0..5, integer THRESHOLD in 0..2^32. The genesis commitment and every
 *     header carry the force parameters; each line gains three fields:
 *       ... impulse1 impulse2 force_firings force_impulse1 force_impulse2   (all cumulative)
 *   stledger --force-draw SEED_HEX TICK Q R   prints "key draw" of the forcing PRF (decimal; TICK is u64)
 *   stledger --book K PARENT_FIRINGS FIRED PARENT_IMPULSE DELTA   one step of the cumulative books at any
 *     values, including the edges of u64 / i64: prints "firings f1 f2 impulse" or "invalid" (exit 3)
 *   stledger --headers [--forced K THRESHOLD] SEED_HEX ...   prints "height <header bytes in hex>" per block
 *   In --verify input a line may end with " producer=<64 hex>" (opaque metadata, bound by the hashes;
 *     absent = 32 zero bytes; genesis must be zero). Unreadable input, NUL bytes and over-long lines reject.
 *   stledger --collide-table            every (byte, tie bit) -> post-collision byte, 128 x 2 lines
 *   stledger --hash PERSON HEX          H(person, bytes) for any input length
 *   stledger --seed-from PERSON DATA   prints H(person, data) as hex (for test seeds)
 *   stledger --selftest                 RFC 7693 Appendix A vector ("abc", BLAKE2b-512)
 *
 * Integers only. Exit status 0 on success, 2 on bad input, 3 on a broken invariant, 4 on a rejected chain.
 */
#include <errno.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

/* ---------------- BLAKE2b (RFC 7693) ---------------- */

typedef struct {
    uint64_t h[8], t[2];
    uint8_t buf[128];
    size_t c, outlen;
} b2b_ctx;

static const uint64_t B2B_IV[8] = {
    0x6A09E667F3BCC908ULL, 0xBB67AE8584CAA73BULL, 0x3C6EF372FE94F82BULL, 0xA54FF53A5F1D36F1ULL,
    0x510E527FADE682D1ULL, 0x9B05688C2B3E6C1FULL, 0x1F83D9ABFB41BD6BULL, 0x5BE0CD19137E2179ULL};

static const uint8_t SIGMA[12][16] = {
    {0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15},
    {14, 10, 4, 8, 9, 15, 13, 6, 1, 12, 0, 2, 11, 7, 5, 3},
    {11, 8, 12, 0, 5, 2, 15, 13, 10, 14, 3, 6, 7, 1, 9, 4},
    {7, 9, 3, 1, 13, 12, 11, 14, 2, 6, 5, 10, 4, 0, 15, 8},
    {9, 0, 5, 7, 2, 4, 10, 15, 14, 1, 11, 12, 6, 8, 3, 13},
    {2, 12, 6, 10, 0, 11, 8, 3, 4, 13, 7, 5, 15, 14, 1, 9},
    {12, 5, 1, 15, 14, 13, 4, 10, 0, 7, 6, 3, 9, 2, 8, 11},
    {13, 11, 7, 14, 12, 1, 3, 9, 5, 0, 15, 4, 8, 6, 2, 10},
    {6, 15, 14, 9, 11, 3, 0, 8, 12, 2, 13, 7, 1, 4, 10, 5},
    {10, 2, 8, 4, 7, 6, 1, 5, 15, 11, 9, 14, 3, 12, 13, 0},
    {0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15},
    {14, 10, 4, 8, 9, 15, 13, 6, 1, 12, 0, 2, 11, 7, 5, 3}};

static uint64_t rotr64(uint64_t x, int n) { return (x >> n) | (x << (64 - n)); }

static uint64_t load64(const uint8_t *p) {
    uint64_t v = 0;
    for (int i = 7; i >= 0; i--) v = (v << 8) | p[i];
    return v;
}

#define G(a, b, c, d, x, y)              \
    do {                                 \
        v[a] = v[a] + v[b] + (x);        \
        v[d] = rotr64(v[d] ^ v[a], 32);  \
        v[c] = v[c] + v[d];              \
        v[b] = rotr64(v[b] ^ v[c], 24);  \
        v[a] = v[a] + v[b] + (y);        \
        v[d] = rotr64(v[d] ^ v[a], 16);  \
        v[c] = v[c] + v[d];              \
        v[b] = rotr64(v[b] ^ v[c], 63);  \
    } while (0)

static void b2b_compress(b2b_ctx *ctx, int last) {
    uint64_t v[16], m[16];
    for (int i = 0; i < 8; i++) { v[i] = ctx->h[i]; v[i + 8] = B2B_IV[i]; }
    v[12] ^= ctx->t[0];
    v[13] ^= ctx->t[1];
    if (last) v[14] = ~v[14];
    for (int i = 0; i < 16; i++) m[i] = load64(&ctx->buf[8 * i]);
    for (int i = 0; i < 12; i++) {
        const uint8_t *s = SIGMA[i];
        G(0, 4, 8, 12, m[s[0]], m[s[1]]);
        G(1, 5, 9, 13, m[s[2]], m[s[3]]);
        G(2, 6, 10, 14, m[s[4]], m[s[5]]);
        G(3, 7, 11, 15, m[s[6]], m[s[7]]);
        G(0, 5, 10, 15, m[s[8]], m[s[9]]);
        G(1, 6, 11, 12, m[s[10]], m[s[11]]);
        G(2, 7, 8, 13, m[s[12]], m[s[13]]);
        G(3, 4, 9, 14, m[s[14]], m[s[15]]);
    }
    for (int i = 0; i < 8; i++) ctx->h[i] ^= v[i] ^ v[i + 8];
}

/* Unkeyed BLAKE2b with an outlen-byte digest and a personalisation string (zero-padded to 16). */
static void b2b_init(b2b_ctx *ctx, size_t outlen, const char *person) {
    uint8_t P[64] = {0};
    P[0] = (uint8_t)outlen; /* digest length */
    P[1] = 0;               /* key length */
    P[2] = 1;               /* fanout */
    P[3] = 1;               /* depth */
    if (person) {
        size_t n = strlen(person); /* person strings are ASCII literals: no embedded NUL */
        if (n > 16) { fprintf(stderr, "personalisation longer than 16 bytes\n"); exit(2); }
        for (size_t i = 0; i < n; i++)
            if ((unsigned char)person[i] >= 0x80) { fprintf(stderr, "personalisation must be ASCII\n"); exit(2); }
        memcpy(&P[48], person, n);
    }
    for (int i = 0; i < 8; i++) ctx->h[i] = B2B_IV[i] ^ load64(&P[8 * i]);
    ctx->t[0] = ctx->t[1] = 0;
    ctx->c = 0;
    ctx->outlen = outlen;
}

static void b2b_update(b2b_ctx *ctx, const uint8_t *in, size_t n) {
    for (size_t i = 0; i < n; i++) {
        if (ctx->c == 128) {
            ctx->t[0] += 128;
            if (ctx->t[0] < 128) ctx->t[1]++;
            b2b_compress(ctx, 0);
            ctx->c = 0;
        }
        ctx->buf[ctx->c++] = in[i];
    }
}

static void b2b_final(b2b_ctx *ctx, uint8_t *out) {
    ctx->t[0] += ctx->c;
    if (ctx->t[0] < ctx->c) ctx->t[1]++;
    while (ctx->c < 128) ctx->buf[ctx->c++] = 0;
    b2b_compress(ctx, 1);
    for (size_t i = 0; i < ctx->outlen; i++) out[i] = (uint8_t)(ctx->h[i >> 3] >> (8 * (i & 7)));
}

/* H(person, data): 32-byte digest, as in spec section 1. */
static void H(const char *person, const uint8_t *data, size_t n, uint8_t out[32]) {
    b2b_ctx c;
    b2b_init(&c, 32, person);
    b2b_update(&c, data, n);
    b2b_final(&c, out);
}

/* ---------------- byte builder ---------------- */

typedef struct { uint8_t *p; size_t n, cap; } bytes_t;

static void put(bytes_t *b, const void *src, size_t n) {
    if (b->n + n > b->cap) {
        b->cap = (b->n + n) * 2 + 64;
        b->p = realloc(b->p, b->cap);
        if (!b->p) { perror("realloc"); exit(2); }
    }
    memcpy(b->p + b->n, src, n);
    b->n += n;
}
static void put_le(bytes_t *b, uint64_t v, int width) {
    uint8_t t[8];
    for (int i = 0; i < width; i++) t[i] = (uint8_t)(v >> (8 * i));
    put(b, t, (size_t)width);
}
static void put_u8(bytes_t *b, unsigned v) { put_le(b, v, 1); }
static void put_u32(bytes_t *b, uint32_t v) { put_le(b, v, 4); }
static void put_u64(bytes_t *b, uint64_t v) { put_le(b, v, 8); }
static void put_i64(bytes_t *b, int64_t v) { put_le(b, (uint64_t)v, 8); } /* two's complement */

/* ---------------- lattice and FHP-I contract (spec sections 2 and 4) ---------------- */

/* Channel i moves by (DQ[i], DR[i]) in axial coordinates; i+3 mod 6 is the opposite channel. */
static const int DQ[6] = {1, 0, -1, -1, 0, 1};
static const int DR[6] = {0, 1, 1, 0, -1, -1};
#define OBST 0x40u
#define CHAN 0x3Fu

static unsigned popcount6(unsigned s) {
    unsigned n = 0;
    for (int i = 0; i < 6; i++) n += (s >> i) & 1u;
    return n;
}
static void momentum(unsigned s, int64_t *p1, int64_t *p2) {
    *p1 = *p2 = 0;
    for (int i = 0; i < 6; i++)
        if ((s >> i) & 1u) { *p1 += DQ[i]; *p2 += DR[i]; }
}
/* Rotate a channel set by k sixths of a turn: channel i -> channel i+k. */
static unsigned rot6(unsigned s, int k) {
    unsigned out = 0;
    for (int i = 0; i < 6; i++)
        if ((s >> i) & 1u) out |= 1u << (((i + k) % 6 + 6) % 6);
    return out;
}

/* Collide one cell (spec 4.1), written from the rule text rather than a table. */
static unsigned collide(unsigned s, unsigned bit) {
    unsigned ch = s & CHAN;
    if (s & OBST) return OBST | rot6(ch, 3); /* bounce-back: i -> i+3 */
    for (int i = 0; i < 3; i++) {
        unsigned pair = (1u << i) | (1u << (i + 3));
        if (ch == pair) return bit ? rot6(pair, 1) : rot6(pair, -1); /* {i+1,i+4} or {i-1,i+2} */
    }
    if (ch == 0x15u) return 0x2Au; /* {0,2,4} -> {1,3,5} */
    if (ch == 0x2Au) return 0x15u;
    return ch;
}

static int64_t wrap(int64_t x, int64_t m) { return ((x % m) + m) % m; }

/* Tie bit: lowest bit of the first byte of H("st-rand", seed || u64 tick || i64 q || i64 r). */
static unsigned tie_bit(const uint8_t seed[32], uint64_t tick, int64_t q, int64_t r) {
    bytes_t b = {0};
    uint8_t d[32];
    put(&b, seed, 32); put_u64(&b, tick); put_i64(&b, q); put_i64(&b, r);
    H("st-rand", b.p, b.n, d);
    free(b.p);
    return d[0] & 1u;
}

/* ---------------- body force (FORCING v0.1, spec section 11) ---------------- */

/* key = the 8-byte BLAKE2b digest (digest length 8, NOT a truncated longer digest) of the seed with
 * personalisation "st-forcekey", read little endian. */
static uint64_t force_key(const uint8_t seed[32]) {
    b2b_ctx c;
    uint8_t d[8];
    b2b_init(&c, 8, "st-forcekey");
    b2b_update(&c, seed, 32);
    b2b_final(&c, d);
    return load64(d);
}
/* SplitMix64 finaliser; unsigned 64-bit arithmetic wraps by definition in C. */
static uint64_t mix64(uint64_t z) {
    z = (z ^ (z >> 30)) * 0xBF58476D1CE4E5B9ULL;
    z = (z ^ (z >> 27)) * 0x94D049BB133111EBULL;
    return z ^ (z >> 31);
}
/* 32-bit draw for cell (q, r) at tick t; q, r enter as two's-complement u64. */
static uint64_t force_draw(uint64_t key, uint64_t tick, int64_t q, int64_t r) {
    uint64_t z = mix64(key ^ (tick * 0x9E3779B97F4A7C15ULL));
    z = mix64(z ^ ((uint64_t)q * 0xBF58476D1CE4E5B9ULL));
    z = mix64(z ^ ((uint64_t)r * 0x94D049BB133111EBULL));
    return z >> 32;
}
/* One cell: a fluid cell with channel k+3 occupied and channel k empty moves that particle to
 * channel k when draw < threshold. Returns the new byte; *fired is incremented on a firing. */
static unsigned force_cell(unsigned s, uint64_t key, uint64_t tick, int64_t q, int64_t r, unsigned k,
                           uint64_t threshold, uint64_t *fired) {
    unsigned src = (k + 3) % 6;
    if ((s & OBST) || !((s >> src) & 1u) || ((s >> k) & 1u)) return s;
    if (force_draw(key, tick, q, r) >= threshold) return s;
    (*fired)++;
    return s ^ ((1u << src) | (1u << k));
}

/* a + b in i64, or 0 if the sum leaves i64 (no signed overflow is ever evaluated). */
static int add_i64(int64_t a, int64_t b, int64_t *out) {
    if ((b > 0 && a > INT64_MAX - b) || (b < 0 && a < INT64_MIN - b)) return 0;
    *out = a + b;
    return 1;
}
/* Cumulative firings after `fired` more in direction k, or 0 if the cumulative impulse 2 * firings * c_k would
 * leave i64: firings <= 2^62 - 1 when a component of c_k is +1, <= 2^62 otherwise (exactly the reference's rule:
 * a header that cannot be encoded is invalid, never wrapped). */
static int force_accumulate(int k, uint64_t parent, uint64_t fired, uint64_t *out) {
    uint64_t fmax = (DQ[k] > 0 || DR[k] > 0) ? (uint64_t)INT64_MAX / 2 : (uint64_t)1 << 62;
    if (parent > fmax || fired > fmax - parent) return 0;
    *out = parent + fired;
    return 1;
}
/* Cumulative impulse component 2 * firings * c for c in {-1, 0, 1}, without signed overflow at -2^63. */
static int64_t force_impulse(uint64_t firings, int c) {
    if (c == 0) return 0;
    if (c > 0) return (int64_t)(2 * firings);
    return firings == (uint64_t)1 << 62 ? INT64_MIN : -(int64_t)(2 * firings);
}

/* ---------------- state root (spec section 3) ---------------- */

static void state_root(const uint8_t *cells, uint32_t W, uint32_t Hh, uint8_t out[32]) {
    size_t n = (size_t)W * Hh;
    uint8_t (*lvl)[32] = malloc(n * 32);
    if (!lvl) { perror("malloc"); exit(2); }
    for (uint32_t r = 0; r < Hh; r++)
        for (uint32_t q = 0; q < W; q++) {
            bytes_t b = {0};
            put_i64(&b, q); put_i64(&b, r); put_u8(&b, cells[(size_t)r * W + q]);
            H("st-leaf", b.p, b.n, lvl[(size_t)r * W + q]);
            free(b.p);
        }
    while (n > 1) {
        size_t m = 0;
        for (size_t k = 0; k + 1 < n; k += 2) {
            uint8_t cat[64];
            memcpy(cat, lvl[k], 32); memcpy(cat + 32, lvl[k + 1], 32);
            H("st-node", cat, 64, lvl[m++]);
        }
        if (n % 2) memmove(lvl[m++], lvl[n - 1], 32); /* promote the odd node, never duplicate */
        n = m;
    }
    bytes_t b = {0};
    put_u32(&b, W); put_u32(&b, Hh); put(&b, lvl[0], 32);
    H("st-root", b.p, b.n, out);
    free(b.p);
    free(lvl);
}

/* ---------------- header (spec section 5) ---------------- */

typedef struct {
    uint8_t parent[32], root[32], producer[32];
    uint64_t height, mass;
    uint32_t ruleset;
    int64_t p1, p2, i1, i2;
    /* ruleset 3 only (spec section 11): force direction, threshold, cumulative firings and impulse */
    unsigned fdir;
    uint64_t fthr, ffired;
    int64_t f1, f2;
} header_t;

static void header_encode(const header_t *h, bytes_t *b) {
    put(b, h->parent, 32); put_u64(b, h->height); put_u32(b, h->ruleset); put(b, h->root, 32);
    put_u64(b, h->mass); put_i64(b, h->p1); put_i64(b, h->p2); put_i64(b, h->i1); put_i64(b, h->i2);
    put(b, h->producer, 32);
    if (h->ruleset == 3) {
        put_u8(b, h->fdir); put_u64(b, h->fthr); put_u64(b, h->ffired); put_i64(b, h->f1); put_i64(b, h->f2);
    }
    /* 148 bytes for ruleset 1, 181 for ruleset 3 */
    if (b->n != 32 + 8 + 4 + 32 + 8 + 8 * 4 + 32 + (h->ruleset == 3 ? 1 + 8 * 4 : 0)) { fprintf(stderr, "header length\n"); exit(3); }
}
static void header_hash(const header_t *h, uint8_t out[32]) {
    bytes_t b = {0};
    header_encode(h, &b);
    H("st-block", b.p, b.n, out);
    free(b.p);
}

static void totals(const uint8_t *cells, size_t n, uint64_t *mass, int64_t *p1, int64_t *p2) {
    *mass = 0; *p1 = *p2 = 0;
    for (size_t k = 0; k < n; k++) {
        int64_t a, b;
        momentum(cells[k], &a, &b);
        *mass += popcount6(cells[k]);
        *p1 += a; *p2 += b;
    }
}

static void hexout(const uint8_t *d, size_t n) { for (size_t i = 0; i < n; i++) printf("%02x", d[i]); }

static void format_block(const header_t *h, char *out, size_t cap) {
    uint8_t bh[32];
    char hx[65], rx[65];
    header_hash(h, bh);
    for (int i = 0; i < 32; i++) { sprintf(hx + 2 * i, "%02x", bh[i]); sprintf(rx + 2 * i, "%02x", h->root[i]); }
    int n = snprintf(out, cap, "%llu %s %s %llu %lld %lld %lld %lld", (unsigned long long)h->height, hx, rx,
             (unsigned long long)h->mass, (long long)h->p1, (long long)h->p2, (long long)h->i1, (long long)h->i2);
    if (h->ruleset == 3 && n > 0 && (size_t)n < cap)
        snprintf(out + n, cap - (size_t)n, " %llu %lld %lld", (unsigned long long)h->ffired, (long long)h->f1, (long long)h->f2);
}

static int hexval(char c);
static int parse_hex(const char *s, size_t len, uint8_t *out, size_t n);

/* Read one text line strictly. 1 = a line, 0 = clean end of input, -1 = unusable input: a read error
 * (not the same thing as end of input), an embedded NUL byte, or a line longer than the buffer. */
static int read_line(char *buf, size_t cap) {
    size_t n = 0;
    int c;
    while ((c = fgetc(stdin)) != EOF && c != '\n') {
        if (c == 0 || n + 1 >= cap) return -1;
        buf[n++] = (char)c;
    }
    if (c == EOF) {
        if (ferror(stdin)) return -1;
        if (n == 0) return 0;
    }
    buf[n] = '\0';
    return 1;
}

static int g_dump_headers = 0; /* --headers: print "height <encoded header bytes in hex>" instead of the fields */

/* Print mode: write the line. Verify mode: read the next claimed line and compare. Returns
 * 1 to continue, 0 at end of input (verify), -1 on a mismatch or unusable input (verify).
 * The producer field is opaque metadata the physics does not determine (spec section 5): a claimed line may
 * end with " producer=<64 hex digits>"; it is then taken into the recomputed header, so it is bound by the
 * block hash and by every later parent hash. Without the token the producer is 32 zero bytes. Genesis must
 * have the zero producer, as in the reference. */
static int emit_block(header_t *h, int verify) {
    char mine[384], claim[768];
    if (!verify) {
        if (g_dump_headers) {
            bytes_t b = {0};
            header_encode(h, &b);
            printf("%llu ", (unsigned long long)h->height);
            hexout(b.p, b.n);
            printf("\n");
            free(b.p);
            return 1;
        }
        format_block(h, mine, sizeof mine);
        printf("%s\n", mine);
        return 1;
    }
    int got = read_line(claim, sizeof claim);
    if (got == 0) return 0;
    int bad = got < 0;
    if (!bad) {
        char *sp = strrchr(claim, ' ');
        if (sp && !strncmp(sp + 1, "producer=", 9)) {
            static const uint8_t zero[32] = {0};
            /* Lower-case hex only, like the hashes on the line (found by the file of tampered chains:
             * parse_hex also takes upper case, which is right for a seed argument, not for chain text). */
            for (const char *c = sp + 10; *c; c++) if (*c >= 'A' && *c <= 'F') bad = 1;
            if (!parse_hex(sp + 10, strlen(sp + 10), h->producer, 32)) bad = 1;
            else if (h->height == 0 && memcmp(h->producer, zero, 32)) bad = 1;
            *sp = '\0';
        }
    }
    if (!bad) format_block(h, mine, sizeof mine);
    if (bad || strcmp(mine, claim)) {
        printf("reject %llu\n", (unsigned long long)h->height);
        return -1;
    }
    return 1;
}

/* ---------------- input parsing ---------------- */

static int hexval(char c) {
    if (c >= '0' && c <= '9') return c - '0';
    if (c >= 'a' && c <= 'f') return c - 'a' + 10;
    if (c >= 'A' && c <= 'F') return c - 'A' + 10;
    return -1;
}

/* Exactly 2n hex digits, nothing else (no sign, no whitespace; Gemini review). */
static int parse_hex(const char *s, size_t len, uint8_t *out, size_t n) {
    if (len != 2 * n) return 0;
    for (size_t i = 0; i < n; i++) {
        int hi = hexval(s[2 * i]), lo = hexval(s[2 * i + 1]);
        if (hi < 0 || lo < 0) return 0;
        out[i] = (uint8_t)(hi * 16 + lo);
    }
    return 1;
}

typedef struct { int64_t q, r; } qr_t;

/* Parse a whole decimal string as a signed 64-bit integer; 0 on any junk or overflow. */
static int parse_int(const char *s, long long *out) {
    char *end;
    /* Canonical decimal only: no space, '+', leading zero or "-0" (Gemini re-check). */
    const char *dig = *s == '-' ? s + 1 : s;
    if (!(*dig >= '0' && *dig <= '9')) return 0;
    if (dig[0] == '0' && (dig[1] != '\0' || dig != s)) return 0;
    errno = 0;
    *out = strtoll(s, &end, 10);
    return errno == 0 && end != s && *end == '\0';
}

/* Canonical unsigned decimal in 0..2^64 - 1 (ticks are u64 in FORCING v0.1). */
static int parse_u64(const char *s, unsigned long long *out) {
    char *end;
    if (!(*s >= '0' && *s <= '9') || (s[0] == '0' && s[1] != '\0')) return 0;
    errno = 0;
    *out = strtoull(s, &end, 10);
    return errno == 0 && *end == '\0';
}

/* Parse "q,r;q,r;..." strictly: every entry is two decimal integers, no empty entries. */
static int parse_obstacles(const char *spec, long long W, long long Hh, qr_t **obs, size_t *nobs) {
    size_t len = strlen(spec);
    char *s = malloc(len + 1);
    if (!s) return 0;
    memcpy(s, spec, len + 1);
    int ok = 1;
    char *tok = s;
    for (;;) {
        char *semi = strchr(tok, ';');
        if (semi) *semi = '\0';
        char *comma = strchr(tok, ',');
        long long q, r;
        if (!comma) { ok = 0; break; }
        *comma = '\0';
        if (!parse_int(tok, &q) || !parse_int(comma + 1, &r) || q < 0 || r < 0 || q >= W || r >= Hh) {
            ok = 0;
            break;
        }
        qr_t *grown = realloc(*obs, (*nobs + 1) * sizeof **obs);
        if (!grown) { ok = 0; break; }
        *obs = grown;
        (*obs)[(*nobs)++] = (qr_t){q, r};
        if (!semi) break;
        tok = semi + 1;
    }
    free(s);
    return ok;
}
static int cmp_qr(const void *a, const void *b) {
    const qr_t *x = a, *y = b;
    if (x->q != y->q) return x->q < y->q ? -1 : 1;
    if (x->r != y->r) return x->r < y->r ? -1 : 1;
    return 0;
}

static int selftest(void) {
    /* RFC 7693 Appendix A: BLAKE2b-512("abc"). */
    static const char *want =
        "ba80a53f981c4d0d6a2797b69f12f6e94c212f14685ac4b74b12bb6fdbffa2d1"
        "7d87c5392aab792dc252d5de4533cc9518d38aa8dbf1925ab92386edd4009923";
    b2b_ctx c;
    uint8_t d[64];
    char got[129];
    b2b_init(&c, 64, NULL);
    b2b_update(&c, (const uint8_t *)"abc", 3);
    b2b_final(&c, d);
    for (int i = 0; i < 64; i++) sprintf(got + 2 * i, "%02x", d[i]);
    if (strcmp(got, want)) { printf("FAIL %s\n", got); return 3; }
    printf("ok\n");
    return 0;
}

int main(int argc, char **argv) {
    if (argc == 2 && !strcmp(argv[1], "--selftest")) return selftest();
    if (argc == 4 && !strcmp(argv[1], "--seed-from")) {
        uint8_t d[32];
        H(argv[2], (const uint8_t *)argv[3], strlen(argv[3]), d);
        hexout(d, 32); printf("\n");
        return 0;
    }
    if (argc == 4 && !strcmp(argv[1], "--hash")) { /* H(person, bytes) for arbitrary-length inputs */
        size_t len = strlen(argv[3]);
        uint8_t *buf = malloc(len / 2 + 1), d[32];
        if (!buf || len % 2 || !parse_hex(argv[3], len, buf, len / 2)) { fprintf(stderr, "bad hex\n"); return 2; }
        H(argv[2], buf, len / 2, d);
        hexout(d, 32); printf("\n");
        free(buf);
        return 0;
    }
    if (argc == 2 && !strcmp(argv[1], "--collide-table")) {
        /* One line per (byte, tie bit) for all 64 fluid and 64 obstacle bytes: "in bit out". */
        for (unsigned st = 0; st < 128; st++)
            for (unsigned b = 0; b < 2; b++) printf("%u %u %u\n", st, b, collide(st, b));
        return 0;
    }
    if (argc == 6 && !strcmp(argv[1], "--force-draw")) {
        uint8_t sd[32];
        unsigned long long t;
        long long q, r;
        if (!parse_hex(argv[2], strlen(argv[2]), sd, 32) || !parse_u64(argv[3], &t) ||
            !parse_int(argv[4], &q) || !parse_int(argv[5], &r)) { fprintf(stderr, "bad parameters\n"); return 2; }
        uint64_t key = force_key(sd);
        printf("%llu %llu\n", (unsigned long long)key, (unsigned long long)force_draw(key, (uint64_t)t, q, r));
        return 0;
    }
    if (argc == 7 && !strcmp(argv[1], "--book")) {
        /* Consensus arithmetic at the wire boundaries, directly testable (the simulator never gets there):
         * --book K PARENT_FIRINGS FIRED PARENT_IMPULSE DELTA prints "firings f1 f2 impulse" after one
         * transition, or "invalid" (exit 3) when a cumulative field would leave its wire range. */
        long long k, pi, di;
        unsigned long long pf, fd, nf;
        int64_t ni;
        if (!parse_int(argv[2], &k) || k < 0 || k > 5 || !parse_u64(argv[3], &pf) || !parse_u64(argv[4], &fd) ||
            !parse_int(argv[5], &pi) || !parse_int(argv[6], &di)) { fprintf(stderr, "bad parameters\n"); return 2; }
        uint64_t f64;
        if (!force_accumulate((int)k, pf, fd, &f64) || !add_i64(pi, di, &ni)) { printf("invalid\n"); return 3; }
        nf = f64;
        printf("%llu %lld %lld %lld\n", nf, (long long)force_impulse(f64, DQ[k]), (long long)force_impulse(f64, DR[k]),
               (long long)ni);
        return 0;
    }
    /* Leading options, in any order, each at most once:
     *   --verify                 read a chain (one line per block, genesis first, in the format this program
     *                            prints) from stdin, recompute every block, reject at the first difference;
     *   --forced K THRESHOLD     ruleset 3; canonical decimals in range (K 0..5, THRESHOLD 0..2^32);
     *   --headers                generate mode only: print every encoded header in hex.
     * argv[0] stays the program name throughout; an unknown or repeated option is a usage error. */
    int verify = 0, forced = 0, bad_opts = 0;
    long long FK = 0, FT = 0;
    const char *prog = argv[0];
    while (argc >= 2 && argv[1][0] == '-' && argv[1][1] == '-') {
        int used = 1;
        /* --verify comes before --forced (spec section 10; the other order is a usage error in every tool). */
        if (!strcmp(argv[1], "--verify") && !verify && !forced) verify = 1;
        else if (!strcmp(argv[1], "--headers") && !g_dump_headers) g_dump_headers = 1;
        else if (!strcmp(argv[1], "--forced") && !forced) {
            if (argc < 4 || !parse_int(argv[2], &FK) || !parse_int(argv[3], &FT) || FK < 0 || FK > 5 || FT < 0 ||
                FT > 0x100000000LL) { fprintf(stderr, "bad force parameters (K 0..5, THRESHOLD 0..2^32)\n"); return 2; }
            forced = 1;
            used = 3;
        } else { bad_opts = 1; break; }
        argv += used; argc -= used;
    }
    if (verify && g_dump_headers) { fprintf(stderr, "--headers is for generate mode\n"); return 2; }
    if (bad_opts || (!verify && (argc < 7 || argc > 8)) || (verify && (argc < 6 || argc > 7))) {
        fprintf(stderr, "usage: %s [--headers] [--forced K THRESHOLD] SEED_HEX W H A D TICKS [q,r;q,r;...]\n"
                        "       %s --verify [--forced K THRESHOLD] SEED_HEX W H A D [q,r;...] < chain\n", prog, prog);
        return 2;
    }
    const char *obs_arg = verify ? (argc == 7 ? argv[6] : "") : (argc == 8 ? argv[7] : "");
    uint8_t seed[32];
    if (!parse_hex(argv[1], strlen(argv[1]), seed, 32)) { fprintf(stderr, "seed must be 64 hex chars\n"); return 2; }
    long long W, Hh, A, D, T = 0;
    /* Every integer must parse completely; a and d are u32 in the genesis commitment (spec 6),
     * so a value above 2^32 - 1 is rejected rather than truncated (Codex review, PR #23).
     * Box sides are capped at 65536 (spec v0.3 section 2), so W*Hgt <= 2^32 and totals fit. */
    if (!parse_int(argv[2], &W) || !parse_int(argv[3], &Hh) || !parse_int(argv[4], &A) ||
        !parse_int(argv[5], &D) || (!verify && !parse_int(argv[6], &T)) ||
        W < 4 || Hh < 4 || W > 65536 || Hh > 65536 || D <= 0 || D > 0xFFFFFFFFLL || A < 0 || A > D || T < 0) {
        fprintf(stderr, "bad parameters\n");
        return 2;
    }
    if ((unsigned long long)W * (unsigned long long)Hh > SIZE_MAX / 32) { /* 32-bit hosts */
        fprintf(stderr, "box too large for this machine\n");
        return 2;
    }
    size_t n = (size_t)W * (size_t)Hh;

    /* Obstacles: parse strictly, reject any outside the box, sort by (q, r), drop duplicates. */
    qr_t *obs = NULL;
    size_t nobs = 0;
    if (obs_arg[0]) {
        if (!parse_obstacles(obs_arg, W, Hh, &obs, &nobs)) {
            fprintf(stderr, "bad obstacle list (entries q,r inside the box, separated by ';')\n");
            free(obs);
            return 2;
        }
        qsort(obs, nobs, sizeof *obs, cmp_qr);
        size_t u = 0;
        for (size_t k = 0; k < nobs; k++)
            if (u == 0 || cmp_qr(&obs[u - 1], &obs[k])) obs[u++] = obs[k];
        nobs = u;
    }

    /* Genesis-parameter commitment (spec section 6). */
    uint8_t obs_hash[32], gpar[32];
    {
        bytes_t b = {0};
        for (size_t k = 0; k < nobs; k++) { put_i64(&b, obs[k].q); put_i64(&b, obs[k].r); }
        H("st-obstacles", b.p ? b.p : (const uint8_t *)"", b.n, obs_hash);
        free(b.p);
        bytes_t g = {0};
        put(&g, seed, 32); put_u32(&g, (uint32_t)W); put_u32(&g, (uint32_t)Hh);
        put_u32(&g, (uint32_t)A); put_u32(&g, (uint32_t)D); put(&g, obs_hash, 32);
        H("st-genesis-par", g.p, g.n, gpar);
        free(g.p);
        if (forced) { /* ruleset 3 commitment: H("st-genesis-frc", ruleset-1 commitment || u8 k || u64 threshold) */
            bytes_t f = {0};
            put(&f, gpar, 32); put_u8(&f, (unsigned)FK); put_u64(&f, (uint64_t)FT);
            H("st-genesis-frc", f.p, f.n, gpar);
            free(f.p);
        }
    }

    /* Seeded airdrop. Obstacle cells hold only the obstacle flag. */
    uint8_t *cur = calloc(n, 1), *post = calloc(n, 1), *nxt = calloc(n, 1);
    if (!cur || !post || !nxt) { perror("calloc"); return 2; }
    for (size_t k = 0; k < nobs; k++) cur[(size_t)obs[k].r * W + obs[k].q] = OBST;
    for (long long r = 0; r < Hh; r++)
        for (long long q = 0; q < W; q++) {
            if (cur[(size_t)r * W + q] & OBST) continue;
            unsigned s = 0;
            for (unsigned i = 0; i < 6; i++) {
                bytes_t b = {0};
                uint8_t d[32];
                put(&b, seed, 32); put_i64(&b, q); put_i64(&b, r); put_u8(&b, i);
                H("st-genesis", b.p, b.n, d);
                free(b.p);
                if (load64(d) % (uint64_t)D < (uint64_t)A) s |= 1u << i;
            }
            cur[(size_t)r * W + q] = (uint8_t)s;
        }

    header_t h = {0};
    memcpy(h.parent, gpar, 32);
    h.height = 0;
    h.ruleset = forced ? 3 : 1;
    h.fdir = (unsigned)FK;
    h.fthr = (uint64_t)FT;
    const uint64_t fkey = forced ? force_key(seed) : 0;
    state_root(cur, (uint32_t)W, (uint32_t)Hh, h.root);
    totals(cur, n, &h.mass, &h.p1, &h.p2);
    int rc = 0, st = emit_block(&h, verify);
    if (st < 0) { rc = 4; goto done; }
    if (st == 0) { printf("reject 0 (empty chain)\n"); rc = 4; goto done; }

    for (long long t = 0; verify || t < T; t++) {
        /* The block at height t+1 is produced by the tick whose index is t = parent height. */
        int64_t di1 = 0, di2 = 0;
        for (long long r = 0; r < Hh; r++)
            for (long long q = 0; q < W; q++) {
                size_t k = (size_t)r * W + q;
                unsigned s = cur[k], o = collide(s, tie_bit(seed, (uint64_t)t, q, r));
                int64_t b1, b2, a1, a2;
                momentum(s, &b1, &b2);
                momentum(o, &a1, &a2);
                if (s & OBST) { di1 += b1 - a1; di2 += b2 - a2; }
                else if (popcount6(s) != popcount6(o) || b1 != a1 || b2 != a2) {
                    fprintf(stderr, "collision broke a cell invariant at (%lld,%lld)\n", q, r);
                    rc = 3;
                    goto done;
                }
                post[k] = (uint8_t)o;
            }
        for (long long r = 0; r < Hh; r++)
            for (long long q = 0; q < W; q++) {
                unsigned s = cur[(size_t)r * W + q] & OBST;
                for (int i = 0; i < 6; i++) {
                    int64_t sq = wrap(q - DQ[i], W), sr = wrap(r - DR[i], Hh);
                    if ((post[(size_t)sr * W + sq] >> i) & 1u) s |= 1u << i;
                }
                nxt[(size_t)r * W + q] = (uint8_t)s;
            }
        uint8_t *tmp = cur; cur = nxt; nxt = tmp;

        /* Ruleset 3: the body force acts after streaming, before the next collision, at tick index t. */
        uint64_t fired = 0;
        if (forced)
            for (long long r = 0; r < Hh; r++)
                for (long long q = 0; q < W; q++) {
                    size_t k = (size_t)r * W + q;
                    cur[k] = (uint8_t)force_cell(cur[k], fkey, (uint64_t)t, q, r, (unsigned)FK, (uint64_t)FT, &fired);
                }

        header_t c = {0};
        header_hash(&h, c.parent);
        c.height = h.height + 1;
        c.ruleset = h.ruleset;
        state_root(cur, (uint32_t)W, (uint32_t)Hh, c.root);
        totals(cur, n, &c.mass, &c.p1, &c.p2);
        c.fdir = h.fdir;
        c.fthr = h.fthr;
        /* Cumulative books are accumulated with checked arithmetic: a transition whose obstacle impulse,
         * firing count or force impulse would leave its wire range is invalid, never wrapped (section 11). */
        if (!add_i64(h.i1, di1, &c.i1) || !add_i64(h.i2, di2, &c.i2) ||
            !force_accumulate((int)FK, h.ffired, fired, &c.ffired)) {
            fprintf(stderr, "a cumulative book leaves the wire range at block %llu\n", (unsigned long long)c.height);
            rc = 3;
            goto done;
        }
        c.f1 = force_impulse(c.ffired, DQ[FK]);
        c.f2 = force_impulse(c.ffired, DR[FK]);
        /* Book (section 11): mass constant; momentum + obstacle impulse - force impulse constant. Evaluated per
         * transition, dP + dI_obstacle - 2 * fired * c_k == 0, where every term is bounded by 12 * 2^32 (at most
         * 2^32 cells, six unit channels each), so no intermediate can overflow even when the cumulative fields
         * sit at the edge of i64 (ChatGPT review of PR #29, P1-01). */
        int64_t df1 = 2 * (int64_t)fired * DQ[FK], df2 = 2 * (int64_t)fired * DR[FK];
        if (c.mass != h.mass || (c.p1 - h.p1) + di1 - df1 != 0 || (c.p2 - h.p2) + di2 - df2 != 0) {
            fprintf(stderr, "conservation broken at block %llu\n", (unsigned long long)c.height);
            rc = 3;
            goto done;
        }
        st = emit_block(&c, verify);
        if (st < 0) { rc = 4; goto done; }
        if (st == 0) { printf("ok %lld\n", t); break; } /* t blocks after genesis all matched */
        h = c;
    }
done:
    free(cur); free(post); free(nxt); free(obs);
    return rc;
}
