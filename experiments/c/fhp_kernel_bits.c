/* Bit-packed FHP-I kernel for long equilibrium runs (periodic box, no obstacles). C99, no dependencies.
 *
 * NOT a ledger implementation and not a judge. Same collision and streaming rule as ruleset 1
 * (docs/SPEC_CORE_LEDGER.md) and as experiments/c/fhp_kernel.c, but 64 cells per machine word: six
 * bit planes, one per channel, collisions as Boolean algebra, streaming as shifts and row moves.
 *
 * Tie bits: a THIRD source (after BLAKE2b in the ledger and the per-cell SplitMix64 PRF of
 * fhp_kernel.c). One 64-bit word per (tick, row r, 64-cell block j):
 *     word = mix64(mix64(key ^ tick * G) ^ cst(r, j)),   cst(r, j) = mix64(mix64(j ^ M1) ^ r),
 * and the cell in column q uses bit q % 64 of the word of block q / 64. So its states are neither
 * ruleset 1 states nor fhp_kernel.c states. tests/test_fhp_kernel_bits.py checks it bit for bit
 * against simtheory.fast.step fed the same bits, and its statistics against fhp_kernel.c.
 *
 * usage: fhp_kernel_bits W H KEY T MODE [MAXLAG] < input > output     (W a multiple of 64)
 *   input : W*H bytes, row-major (row r, column q), channel bits 0..5; bits 6..7 must be 0.
 *   output: MODE state : W*H bytes, the state after T ticks.
 *           MODE stress: T+1 records (ticks 0..T) of two int64, S1 and S2 as in fhp_kernel.c.
 *           MODE acf   : int64 values, in this order:
 *                        MAXLAG+1 sums over t of S1(t) S1(t+lag), lag 0..MAXLAG, all pairs within ticks 0..T;
 *                        MAXLAG+1 sums of S2(t) S2(t+lag);
 *                        sum of S1, sum of S2 over ticks 0..T;
 *                        the six channel counts of the final state.
 *                        The number of pairs at a lag is T + 1 - lag (requires T >= MAXLAG).
 */
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

#if defined(__GNUC__) || defined(__clang__)
#define POPCOUNT64(x) ((int64_t)__builtin_popcountll(x))
#else
static int64_t POPCOUNT64(uint64_t x) {
    int64_t c = 0;
    for (; x; x &= x - 1) c++;
    return c;
}
#endif

static uint64_t mix64(uint64_t z) {
    z = (z ^ (z >> 30)) * UINT64_C(0xBF58476D1CE4E5B9);
    z = (z ^ (z >> 27)) * UINT64_C(0x94D049BB133111EB);
    return z ^ (z >> 31);
}

static void die(const char *msg) { fprintf(stderr, "fhp_kernel_bits: %s\n", msg); exit(2); }

/* Whole-string decimal parse; rejects empty strings, signs, trailing characters and overflow. */
static uint64_t parse_u64(const char *s, uint64_t max) {
    uint64_t v = 0;
    if (!*s) die("empty number");
    for (; *s; s++) {
        if (*s < '0' || *s > '9') die("not a decimal number");
        uint64_t digit = (uint64_t)(*s - '0');
        if (v > (UINT64_MAX - digit) / 10) die("number out of range");
        v = v * 10 + digit;
    }
    if (v > max) die("number out of range");
    return v;
}

static size_t nw, H, NWORDS;        /* words per row, rows, words per plane */
static uint64_t *cur[6], *nxt[6], *post[6], *cst;

/* out[k] = plane shifted one column up (bit q <- bit q - 1), periodic within each row of nw words */
static void shift_up(uint64_t *restrict out, const uint64_t *restrict x) {
    out[0] = x[0] << 1;
    for (size_t k = 1; k < NWORDS; k++) out[k] = (x[k] << 1) | (x[k - 1] >> 63);
    for (size_t r = 0; r < H; r++) out[r * nw] = (x[r * nw] << 1) | (x[r * nw + nw - 1] >> 63);
}

/* out[k] = plane shifted one column down (bit q <- bit q + 1), periodic within each row */
static void shift_down(uint64_t *restrict out, const uint64_t *restrict x) {
    for (size_t k = 0; k + 1 < NWORDS; k++) out[k] = (x[k] >> 1) | (x[k + 1] << 63);
    for (size_t r = 0; r < H; r++) out[r * nw + nw - 1] = (x[r * nw + nw - 1] >> 1) | (x[r * nw] << 63);
}

/* Collide n words: planes a -> planes q, tie bits from zt and the per-word constants cs. */
static void collide(size_t n, uint64_t zt, const uint64_t *restrict cs,
                    const uint64_t *restrict a0, const uint64_t *restrict a1, const uint64_t *restrict a2,
                    const uint64_t *restrict a3, const uint64_t *restrict a4, const uint64_t *restrict a5,
                    uint64_t *restrict q0, uint64_t *restrict q1, uint64_t *restrict q2,
                    uint64_t *restrict q3, uint64_t *restrict q4, uint64_t *restrict q5) {
    for (size_t k = 0; k < n; k++) {
        uint64_t x0 = a0[k], x1 = a1[k], x2 = a2[k], x3 = a3[k], x4 = a4[k], x5 = a5[k];
        uint64_t p0 = x0 & x3 & ~(x1 | x2 | x4 | x5);      /* head-on pairs, nothing else in the cell */
        uint64_t p1 = x1 & x4 & ~(x0 | x2 | x3 | x5);
        uint64_t p2 = x2 & x5 & ~(x0 | x1 | x3 | x4);
        uint64_t tr = (x0 & x2 & x4 & ~(x1 | x3 | x5)) | (x1 & x3 & x5 & ~(x0 | x2 | x4));
        uint64_t b = mix64(zt ^ cs[k]);
        /* tie bit 1 turns pair i into pair i + 1, tie bit 0 into pair i - 1 (mod 3) */
        uint64_t f0 = tr | p0 | (p2 & b) | (p1 & ~b);
        uint64_t f1 = tr | p1 | (p0 & b) | (p2 & ~b);
        uint64_t f2 = tr | p2 | (p1 & b) | (p0 & ~b);
        q0[k] = x0 ^ f0; q3[k] = x3 ^ f0;
        q1[k] = x1 ^ f1; q4[k] = x4 ^ f1;
        q2[k] = x2 ^ f2; q5[k] = x5 ^ f2;
    }
}

/* One tick: collide cur into post, stream into nxt, swap. If counts is not NULL it receives the six
 * channel counts of the state BEFORE the tick. Flat loops over all words so the compiler can vectorise. */
static void step(uint64_t key, uint64_t t, int64_t *counts) {
    uint64_t zt = mix64(key ^ (t * UINT64_C(0x9E3779B97F4A7C15)));
    if (counts)
        for (int i = 0; i < 6; i++) {
            const uint64_t *a = cur[i];
            int64_t n = 0;
            for (size_t k = 0; k < NWORDS; k++) n += POPCOUNT64(a[k]);
            counts[i] = n;
        }
    collide(NWORDS, zt, cst, cur[0], cur[1], cur[2], cur[3], cur[4], cur[5],
            post[0], post[1], post[2], post[3], post[4], post[5]);
    /* streaming: channel 0 moves to column q + 1; 1 to row r + 1; 2 to row r + 1, column q - 1;
     * 3 to column q - 1; 4 to row r - 1; 5 to row r - 1, column q + 1 (all periodic).
     * Channels 2 and 5 are shifted in place in post, then moved a row like 1 and 4. */
    size_t body = NWORDS - nw;
    shift_up(nxt[0], post[0]);
    shift_down(nxt[3], post[3]);
    memcpy(nxt[1] + nw, post[1], body * sizeof(uint64_t));
    memcpy(nxt[1], post[1] + body, nw * sizeof(uint64_t));
    memcpy(nxt[4], post[4] + nw, body * sizeof(uint64_t));
    memcpy(nxt[4] + body, post[4], nw * sizeof(uint64_t));
    shift_down(cur[2], post[2]);            /* cur[2] and cur[5] are free now: use them as scratch */
    memcpy(nxt[2] + nw, cur[2], body * sizeof(uint64_t));
    memcpy(nxt[2], cur[2] + body, nw * sizeof(uint64_t));
    shift_up(cur[5], post[5]);
    memcpy(nxt[5], cur[5] + nw, body * sizeof(uint64_t));
    memcpy(nxt[5] + body, cur[5], nw * sizeof(uint64_t));
    for (int i = 0; i < 6; i++) { uint64_t *tmp = cur[i]; cur[i] = nxt[i]; nxt[i] = tmp; }
}

static void count_only(int64_t *counts) {
    for (int i = 0; i < 6; i++) {
        int64_t n = 0;
        for (size_t k = 0; k < NWORDS; k++) n += POPCOUNT64(cur[i][k]);
        counts[i] = n;
    }
}

int main(int argc, char **argv) {
    if (argc != 6 && argc != 7) die("usage: fhp_kernel_bits W H KEY T MODE [MAXLAG]");
    size_t W = (size_t)parse_u64(argv[1], 65536);
    H = (size_t)parse_u64(argv[2], 65536);
    uint64_t key = parse_u64(argv[3], UINT64_MAX);
    uint64_t T = parse_u64(argv[4], UINT64_C(4000000000));
    const char *mode = argv[5];
    int m_state = !strcmp(mode, "state"), m_stress = !strcmp(mode, "stress"), m_acf = !strcmp(mode, "acf");
    if (W < 64 || W % 64 || H < 3) die("bad size (W must be a multiple of 64, H at least 3)");
    if (!m_state && !m_stress && !m_acf) die("bad mode");
    if (m_acf != (argc == 7)) die("MAXLAG is required for acf and not allowed otherwise");
    size_t maxlag = m_acf ? (size_t)parse_u64(argv[6], 1 << 20) : 0;
    size_t n = W * H;
    if (m_acf) {
        if (T < maxlag) die("acf needs T >= MAXLAG");
        /* |S| <= 4 W H, so a sum of T + 1 products is below 16 (W H)^2 (T + 1): must fit in int64 */
        if ((double)n * (double)n * 16.0 * ((double)T + 1.0) >= 9.0e18) die("acf sums could overflow");
    }
    nw = W / 64;
    uint8_t *cells = malloc(n);
    if (!cells) die("out of memory");
    if (fread(cells, 1, n, stdin) != n) die("short input");
    if (getchar() != EOF) die("trailing input");
    NWORDS = H * nw;
    cst = calloc(NWORDS, sizeof(uint64_t));
    if (!cst) die("out of memory");
    for (size_t r = 0; r < H; r++)
        for (size_t j = 0; j < nw; j++)
            cst[r * nw + j] = mix64(mix64((uint64_t)j ^ UINT64_C(0xBF58476D1CE4E5B9)) ^ (uint64_t)r);
    for (int i = 0; i < 6; i++) {
        cur[i] = calloc(NWORDS, sizeof(uint64_t));
        nxt[i] = calloc(NWORDS, sizeof(uint64_t));
        post[i] = calloc(NWORDS, sizeof(uint64_t));
        if (!cur[i] || !nxt[i] || !post[i]) die("out of memory");
    }
    for (size_t r = 0; r < H; r++)
        for (size_t q = 0; q < W; q++) {
            uint8_t s = cells[r * W + q];
            if (s > 63) die("cell byte above 63 (obstacles are not supported)");
            for (int i = 0; i < 6; i++)
                if ((s >> i) & 1) cur[i][r * nw + q / 64] |= UINT64_C(1) << (q % 64);
        }
    int64_t c[6];
    if (m_state) {
        for (uint64_t t = 0; t < T; t++) step(key, t, NULL);
        memset(cells, 0, n);
        for (size_t r = 0; r < H; r++)
            for (size_t q = 0; q < W; q++)
                for (int i = 0; i < 6; i++)
                    cells[r * W + q] |= (uint8_t)(((cur[i][r * nw + q / 64] >> (q % 64)) & 1) << i);
        fwrite(cells, 1, n, stdout);
    } else {
        size_t M = maxlag + 1;
        int32_t *h1 = NULL, *h2 = NULL;     /* doubled ring buffers: h[p + l] is the value l ticks ago */
        int64_t *acc1 = NULL, *acc2 = NULL, sum1 = 0, sum2 = 0;
        size_t p = 0;
        if (m_acf) {
            h1 = calloc(2 * M, sizeof(int32_t)); h2 = calloc(2 * M, sizeof(int32_t));
            acc1 = calloc(M, sizeof(int64_t)); acc2 = calloc(M, sizeof(int64_t));
            if (!h1 || !h2 || !acc1 || !acc2) die("out of memory");
        }
        for (uint64_t t = 0;; t++) {
            if (t < T) step(key, t, c); else count_only(c);
            int64_t s1 = c[1] + c[4] - c[2] - c[5];
            int64_t s2 = 2 * (c[0] + c[3]) - c[1] - c[2] - c[4] - c[5];
            if (m_stress) {
                int64_t rec[2];
                rec[0] = s1; rec[1] = s2;
                fwrite(rec, sizeof(int64_t), 2, stdout);
            } else {
                p = p ? p - 1 : M - 1;
                h1[p] = h1[p + M] = (int32_t)s1;
                h2[p] = h2[p + M] = (int32_t)s2;
                size_t lags = t < maxlag ? (size_t)t + 1 : M;
                const int32_t *w1 = h1 + p, *w2 = h2 + p;
                for (size_t l = 0; l < lags; l++) {
                    acc1[l] += s1 * (int64_t)w1[l];
                    acc2[l] += s2 * (int64_t)w2[l];
                }
                sum1 += s1; sum2 += s2;
            }
            if (t == T) break;
        }
        if (m_acf) {
            fwrite(acc1, sizeof(int64_t), M, stdout);
            fwrite(acc2, sizeof(int64_t), M, stdout);
            fwrite(&sum1, sizeof(int64_t), 1, stdout);
            fwrite(&sum2, sizeof(int64_t), 1, stdout);
            fwrite(c, sizeof(int64_t), 6, stdout);
            free(h1); free(h2); free(acc1); free(acc2);
        }
    }
    if (fflush(stdout) != 0) die("write failed");
    for (int i = 0; i < 6; i++) { free(cur[i]); free(nxt[i]); free(post[i]); }
    free(cst);
    free(cells);
    return 0;
}
