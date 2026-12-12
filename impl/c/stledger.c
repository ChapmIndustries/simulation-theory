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
 *   stledger --seed-from PERSON DATA   prints H(person, data) as hex (for test seeds)
 *   stledger --selftest                 RFC 7693 Appendix A vector ("abc", BLAKE2b-512)
 *
 * Integers only. Exit status 0 on success, 2 on bad input, 3 on a broken invariant.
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
        size_t n = strlen(person);
        if (n > 16) { fprintf(stderr, "personalisation longer than 16 bytes\n"); exit(2); }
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
} header_t;

static void header_hash(const header_t *h, uint8_t out[32]) {
    bytes_t b = {0};
    put(&b, h->parent, 32); put_u64(&b, h->height); put_u32(&b, h->ruleset); put(&b, h->root, 32);
    put_u64(&b, h->mass); put_i64(&b, h->p1); put_i64(&b, h->p2); put_i64(&b, h->i1); put_i64(&b, h->i2);
    put(&b, h->producer, 32);
    if (b.n != 32 + 8 + 4 + 32 + 8 + 8 * 4 + 32) { fprintf(stderr, "header length\n"); exit(3); }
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

static void print_block(const header_t *h) {
    uint8_t bh[32];
    header_hash(h, bh);
    printf("%llu ", (unsigned long long)h->height);
    hexout(bh, 32); printf(" "); hexout(h->root, 32);
    printf(" %llu %lld %lld %lld %lld\n", (unsigned long long)h->mass, (long long)h->p1, (long long)h->p2,
           (long long)h->i1, (long long)h->i2);
}

/* ---------------- input parsing ---------------- */

static int parse_hex(const char *s, uint8_t *out, size_t n) {
    if (strlen(s) != 2 * n) return 0;
    for (size_t i = 0; i < n; i++) {
        unsigned v;
        if (sscanf(s + 2 * i, "%2x", &v) != 1) return 0;
        out[i] = (uint8_t)v;
    }
    return 1;
}

/* Parse a whole decimal string as a signed 64-bit integer; 0 on any junk or overflow. */
static int parse_int(const char *s, long long *out) {
    char *end;
    errno = 0;
    *out = strtoll(s, &end, 10);
    return errno == 0 && end != s && *end == '\0';
}

typedef struct { int64_t q, r; } qr_t;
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
    if (argc < 7 || argc > 8) {
        fprintf(stderr, "usage: %s SEED_HEX W H A D TICKS [q,r;q,r;...]\n", argv[0]);
        return 2;
    }
    uint8_t seed[32];
    if (!parse_hex(argv[1], seed, 32)) { fprintf(stderr, "seed must be 64 hex chars\n"); return 2; }
    long long W, Hh, A, D, T;
    /* Every integer must parse completely; a and d are u32 in the genesis commitment (spec 6),
     * so a value above 2^32 - 1 is rejected rather than truncated (Codex review, PR #23). */
    if (!parse_int(argv[2], &W) || !parse_int(argv[3], &Hh) || !parse_int(argv[4], &A) ||
        !parse_int(argv[5], &D) || !parse_int(argv[6], &T) ||
        W < 4 || Hh < 4 || W > 100000 || Hh > 100000 || D <= 0 || D > 0xFFFFFFFFLL || A < 0 || A > D || T < 0) {
        fprintf(stderr, "bad parameters\n");
        return 2;
    }
    size_t n = (size_t)W * (size_t)Hh;

    /* Obstacles: parse, reduce modulo the box, sort by (q, r), drop duplicates. */
    qr_t *obs = NULL;
    size_t nobs = 0;
    if (argc == 8 && argv[7][0]) {
        char *s = malloc(strlen(argv[7]) + 1);
        if (!s) { perror("malloc"); return 2; }
        strcpy(s, argv[7]);
        for (char *tok = strtok(s, ";"); tok; tok = strtok(NULL, ";")) {
            long long q, r;
            if (sscanf(tok, "%lld,%lld", &q, &r) != 2 || q < 0 || r < 0 || q >= W || r >= Hh) {
                fprintf(stderr, "bad obstacle '%s' (must lie inside the box)\n", tok);
                return 2;
            }
            obs = realloc(obs, (nobs + 1) * sizeof *obs);
            obs[nobs++] = (qr_t){q, r};
        }
        free(s);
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
        H("st-obstacles", b.p, b.n, obs_hash);
        free(b.p);
        bytes_t g = {0};
        put(&g, seed, 32); put_u32(&g, (uint32_t)W); put_u32(&g, (uint32_t)Hh);
        put_u32(&g, (uint32_t)A); put_u32(&g, (uint32_t)D); put(&g, obs_hash, 32);
        H("st-genesis-par", g.p, g.n, gpar);
        free(g.p);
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
    h.ruleset = 1;
    state_root(cur, (uint32_t)W, (uint32_t)Hh, h.root);
    totals(cur, n, &h.mass, &h.p1, &h.p2);
    print_block(&h);

    for (long long t = 0; t < T; t++) {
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
                    return 3;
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

        header_t c = {0};
        header_hash(&h, c.parent);
        c.height = h.height + 1;
        c.ruleset = h.ruleset;
        state_root(cur, (uint32_t)W, (uint32_t)Hh, c.root);
        totals(cur, n, &c.mass, &c.p1, &c.p2);
        c.i1 = h.i1 + di1;
        c.i2 = h.i2 + di2;
        if (c.mass != h.mass || c.p1 + c.i1 != h.p1 + h.i1 || c.p2 + c.i2 != h.p2 + h.i2) {
            fprintf(stderr, "conservation broken at block %llu\n", (unsigned long long)c.height);
            return 3;
        }
        print_block(&c);
        h = c;
    }
    free(cur); free(post); free(nxt); free(obs);
    return 0;
}
