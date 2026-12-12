/* FHP-I stress recorder with the LEDGER's own tie bits (BLAKE2b), for physics measurements. C99.
 *
 * Companion of fhp_kernel.c (which uses a PRF). The collision rule, the hash and the tie-bit message come from
 * the C ledger itself: this file includes impl/c/stledger.c and calls its collide() and H(), so there is no
 * second copy of either. Like tie_bits_lazy in simtheory/fast.py it hashes only the three head-on pair states,
 * where the bit can matter. tests/test_fhp_tie_source.py checks it bit for bit against simtheory.fast.step with
 * the full (non-lazy) tie bits.
 *
 * usage: fhp_kernel_ledger W H SEEDHEX T0 T MODE < cells > out
 *   SEEDHEX 64 hex digits (the 32-byte chain seed); T0 first tick index; T ticks to run.
 *   input : W*H bytes, row-major, channel bits 0..5 only (no obstacles).
 *   output: MODE state : W*H bytes after T ticks.
 *           MODE stress: T+1 records of two int64 (S1, S2), as fhp_kernel.c.
 */
#define main stledger_main
#include "../../impl/c/stledger.c"
#undef main

static void k_die(const char *msg) { fprintf(stderr, "fhp_kernel_ledger: %s\n", msg); exit(2); }

static unsigned k_tie(const uint8_t seed[32], uint64_t tick, int64_t q, int64_t r) {
    uint8_t msg[56], d[32];
    memcpy(msg, seed, 32);
    for (int i = 0; i < 8; i++) {
        msg[32 + i] = (uint8_t)(tick >> (8 * i));
        msg[40 + i] = (uint8_t)((uint64_t)q >> (8 * i));
        msg[48 + i] = (uint8_t)((uint64_t)r >> (8 * i));
    }
    H("st-rand", msg, 56, d);
    return d[0] & 1u;
}

int main(int argc, char **argv) {
    static const int w1[6] = {0, 1, -1, 0, 1, -1}, w2[6] = {2, -1, -1, 2, -1, -1};
    unsigned long long uw, uh, t0, T;
    uint8_t seed[32];
    if (argc != 7) k_die("usage: fhp_kernel_ledger W H SEEDHEX T0 T MODE");
    if (!parse_u64(argv[1], &uw) || !parse_u64(argv[2], &uh) || uw < 3 || uh < 3 || uw > 65536 || uh > 65536)
        k_die("bad size");
    if (strlen(argv[3]) != 64 || !parse_hex(argv[3], 64, seed, 32)) k_die("bad seed");
    if (!parse_u64(argv[4], &t0) || !parse_u64(argv[5], &T) || T > 2000000000ULL || t0 > (1ULL << 62))
        k_die("bad tick count");
    int m_state = !strcmp(argv[6], "state"), m_stress = !strcmp(argv[6], "stress");
    if (!m_state && !m_stress) k_die("bad mode");
    long W = (long)uw, Hh = (long)uh;
    size_t n = (size_t)W * (size_t)Hh;
    uint8_t *cells = malloc(n), *post = malloc(n), *next = malloc(n);
    if (!cells || !post || !next) k_die("out of memory");
    if (fread(cells, 1, n, stdin) != n) k_die("short input");
    if (getchar() != EOF) k_die("trailing input");
    uint8_t table[2][64], is_tie[64];
    int8_t s1tab[64], s2tab[64];
    for (unsigned s = 0; s < 64; s++) {
        table[0][s] = (uint8_t)collide(s, 0);
        table[1][s] = (uint8_t)collide(s, 1);
        is_tie[s] = (uint8_t)(table[0][s] != table[1][s]);
        int a = 0, b = 0;
        for (int i = 0; i < 6; i++)
            if ((s >> i) & 1) { a += w1[i]; b += w2[i]; }
        s1tab[s] = (int8_t)a;
        s2tab[s] = (int8_t)b;
    }
    {   /* the unrolled streaming below assumes the ledger's offsets */
        static const int eq[6] = {1, 0, -1, -1, 0, 1}, er[6] = {0, 1, 1, 0, -1, -1};
        for (int i = 0; i < 6; i++)
            if (DQ[i] != eq[i] || DR[i] != er[i]) k_die("ledger offsets changed");
    }
    for (size_t i = 0; i < n; i++)
        if (cells[i] > 63) k_die("cell byte above 63 (obstacles are not supported)");
    for (unsigned long long t = 0;; t++) {
        if (m_stress) {
            int64_t rec[2] = {0, 0};
            for (size_t i = 0; i < n; i++) { rec[0] += s1tab[cells[i]]; rec[1] += s2tab[cells[i]]; }
            fwrite(rec, sizeof(int64_t), 2, stdout);
        }
        if (t == T) break;
        for (long r = 0; r < Hh; r++)
            for (long q = 0; q < W; q++) {
                uint8_t s = cells[(size_t)r * (size_t)W + (size_t)q];
                post[(size_t)r * (size_t)W + (size_t)q] = is_tie[s] ? table[k_tie(seed, t0 + t, q, r)][s] : table[0][s];
            }
        /* streaming: channel i arrives from the neighbour at -(DQ[i], DR[i]); checked at start-up below */
        for (long r = 0; r < Hh; r++) {
            const uint8_t *same = post + (size_t)r * (size_t)W;
            const uint8_t *below = post + (size_t)((r + Hh - 1) % Hh) * (size_t)W;
            const uint8_t *above = post + (size_t)((r + 1) % Hh) * (size_t)W;
            uint8_t *o = next + (size_t)r * (size_t)W;
            for (long q = 0; q < W; q++) {
                long qm = q == 0 ? W - 1 : q - 1, qp = q == W - 1 ? 0 : q + 1;
                o[q] = (uint8_t)((same[qm] & 1) | (below[q] & 2) | (below[qp] & 4) | (same[qp] & 8)
                                 | (above[q] & 16) | (above[qm] & 32));
            }
        }
        uint8_t *tmp = cells; cells = next; next = tmp;
    }
    if (m_state) fwrite(cells, 1, n, stdout);
    if (fflush(stdout) != 0) k_die("write failed");
    free(cells); free(post); free(next);
    return 0;
}
