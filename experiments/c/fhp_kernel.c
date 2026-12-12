/* Fast FHP-I kernel for physics measurements (periodic box, no obstacles). C99, no dependencies.
 *
 * NOT a ledger implementation and not a judge. It applies the ruleset 1 collision and streaming
 * rule (docs/SPEC_CORE_LEDGER.md) one byte per cell, but takes its tie bits from the counter-based
 * SplitMix64 PRF proposed in docs/PROPOSAL_TieBitPRF_v0.1.md instead of BLAKE2b, so its states are
 * not ruleset 1 states. tests/test_fhp_kernel.py checks it bit for bit against simtheory.fast.step
 * fed the same PRF bits.
 *
 * usage: fhp_kernel W H KEY T MODE < input > output      (KEY decimal u64; little-endian host)
 *   input : W*H bytes, row-major (row r, column q), channel bits 0..5; bits 6..7 must be 0.
 *           MODE mode: then W*H doubles (weight, real part), W*H doubles (imaginary part),
 *           64 doubles (per-state projection table).
 *   output: MODE state : W*H bytes, the state after T ticks.
 *           MODE stress: T+1 records (ticks 0..T) of two int64:
 *                        S1 = N1 + N4 - N2 - N5            (J_xy = sqrt(3)/4 * S1)
 *                        S2 = 2 (N0 + N3) - N1 - N2 - N4 - N5   ((J_xx - J_yy) / 2 = S2 / 4)
 *                        where Ni is the number of particles in channel i.
 *           MODE mode  : T+1 records of two doubles: sum over cells of proj[state] * weight.
 */
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

static uint64_t mix64(uint64_t z) {
    z = (z ^ (z >> 30)) * UINT64_C(0xBF58476D1CE4E5B9);
    z = (z ^ (z >> 27)) * UINT64_C(0x94D049BB133111EB);
    return z ^ (z >> 31);
}

static int rot6(int s, int k) { return ((s << k) | (s >> (6 - k))) & 63; }

static uint8_t table[2][64];
static uint8_t is_tie[64];
static int8_t s1tab[64], s2tab[64];

static void build_tables(void) {
    static const int w1[6] = {0, 1, -1, 0, 1, -1};
    static const int w2[6] = {2, -1, -1, 2, -1, -1};
    for (int s = 0; s < 64; s++) {
        int out0 = s, out1 = s;
        for (int i = 0; i < 3; i++) {
            int pair = (1 << i) | (1 << (i + 3));
            if (s == pair) { out1 = rot6(pair, 1); out0 = rot6(pair, 5); }
        }
        if (s == 21) out0 = out1 = 42;
        else if (s == 42) out0 = out1 = 21;
        table[0][s] = (uint8_t)out0;
        table[1][s] = (uint8_t)out1;
        is_tie[s] = (uint8_t)(out0 != out1);
        int a = 0, b = 0;
        for (int i = 0; i < 6; i++)
            if ((s >> i) & 1) { a += w1[i]; b += w2[i]; }
        s1tab[s] = (int8_t)a;
        s2tab[s] = (int8_t)b;
    }
}

static void die(const char *msg) { fprintf(stderr, "fhp_kernel: %s\n", msg); exit(2); }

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

static void read_all(void *buf, size_t size, size_t n) {
    if (fread(buf, size, n, stdin) != n) die("short input");
}

int main(int argc, char **argv) {
    if (argc != 6) die("usage: fhp_kernel W H KEY T MODE");
    long W = (long)parse_u64(argv[1], 65536), H = (long)parse_u64(argv[2], 65536);
    uint64_t key = parse_u64(argv[3], UINT64_MAX);
    long T = (long)parse_u64(argv[4], 2000000000);
    const char *mode = argv[5];
    int m_state = !strcmp(mode, "state"), m_stress = !strcmp(mode, "stress"), m_mode = !strcmp(mode, "mode");
    if (W < 3 || H < 3) die("bad size");
    if (!m_state && !m_stress && !m_mode) die("bad mode");
    build_tables();
    size_t n = (size_t)W * (size_t)H;
    uint8_t *cells = malloc(n), *post = malloc(n), *next = malloc(n);
    double *wr = NULL, *wi = NULL, proj[64];
    if (!cells || !post || !next) die("out of memory");
    read_all(cells, 1, n);
    if (m_state || m_stress) { if (getchar() != EOF) die("trailing input"); }
    for (size_t i = 0; i < n; i++)
        if (cells[i] > 63) die("cell byte above 63 (obstacles are not supported)");
    if (m_mode) {
        wr = malloc(n * sizeof(double));
        wi = malloc(n * sizeof(double));
        if (!wr || !wi) die("out of memory");
        read_all(wr, sizeof(double), n);
        read_all(wi, sizeof(double), n);
        read_all(proj, sizeof(double), 64);
        if (getchar() != EOF) die("trailing input");
    }
    for (long t = 0;; t++) {
        if (m_stress) {
            int64_t rec[2] = {0, 0};
            for (size_t i = 0; i < n; i++) { rec[0] += s1tab[cells[i]]; rec[1] += s2tab[cells[i]]; }
            fwrite(rec, sizeof(int64_t), 2, stdout);
        } else if (m_mode) {
            double rec[2] = {0.0, 0.0};
            for (size_t i = 0; i < n; i++) {
                double p = proj[cells[i]];
                rec[0] += p * wr[i];
                rec[1] += p * wi[i];
            }
            fwrite(rec, sizeof(double), 2, stdout);
        }
        if (t == T) break;
        /* collision: the tie bit is the top bit of a three-round mix of (key, tick, q, r) */
        uint64_t zt = mix64(key ^ ((uint64_t)t * UINT64_C(0x9E3779B97F4A7C15)));
        for (long r = 0; r < H; r++) {
            const uint8_t *c = cells + (size_t)r * (size_t)W;
            uint8_t *p = post + (size_t)r * (size_t)W;
            for (long q = 0; q < W; q++) {
                uint8_t s = c[q];
                if (is_tie[s]) {
                    uint64_t z = mix64(zt ^ ((uint64_t)q * UINT64_C(0xBF58476D1CE4E5B9)));
                    z = mix64(z ^ ((uint64_t)r * UINT64_C(0x94D049BB133111EB)));
                    p[q] = table[z >> 63][s];
                } else {
                    p[q] = table[0][s];
                }
            }
        }
        /* streaming: channel i arrives from the neighbour at -OFFSETS[i] */
        for (long r = 0; r < H; r++) {
            const uint8_t *same = post + (size_t)r * (size_t)W;
            const uint8_t *below = post + (size_t)((r + H - 1) % H) * (size_t)W;
            const uint8_t *above = post + (size_t)((r + 1) % H) * (size_t)W;
            uint8_t *o = next + (size_t)r * (size_t)W;
            for (long q = 1; q < W - 1; q++)
                o[q] = (uint8_t)((same[q - 1] & 1) | (below[q] & 2) | (below[q + 1] & 4) | (same[q + 1] & 8)
                                 | (above[q] & 16) | (above[q - 1] & 32));
            for (int e = 0; e < 2; e++) {
                long q = e ? W - 1 : 0, qm = (q + W - 1) % W, qp = (q + 1) % W;
                o[q] = (uint8_t)((same[qm] & 1) | (below[q] & 2) | (below[qp] & 4) | (same[qp] & 8)
                                 | (above[q] & 16) | (above[qm] & 32));
            }
        }
        uint8_t *tmp = cells; cells = next; next = tmp;
    }
    if (m_state) fwrite(cells, 1, n, stdout);
    if (fflush(stdout) != 0) die("write failed");
    free(cells); free(post); free(next); free(wr); free(wi);
    return 0;
}
