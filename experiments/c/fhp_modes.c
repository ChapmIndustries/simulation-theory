/* Low-wavenumber mode sums of the bit-packed FHP-I kernel, with their time correlations. C99, libm only.
 *
 * Measurement tool for experiments/fhp_tail_fourpoint.py. NOT a ledger implementation and not a judge.
 * The dynamics (collide, stream, tie bits) are copied unchanged from experiments/c/fhp_kernel_bits.c;
 * tests/test_fhp_modes.py checks the final state bit for bit against that kernel and every mode amplitude
 * against the NumPy reference (experiments/fhp_tail_measured.py, `fields`).
 *
 * usage: fhp_modes W H KEY T MAXLAG STRIDE MODES MODE < cells > output     (W = H, a multiple of 64)
 *   cells : W*H bytes, row-major (row r, column q), channel bits 0..5.
 *   MODES : text file. First line: the number n of wave vectors. Then n lines "m2 m1": the indices of
 *           numpy.fft.rfft2 of the (r, q) array, i.e. amplitude = sum_{r,q} v(r, q) exp(-2 pi i (m2 r + m1 q) / W).
 *   MODE  : "corr" or "dump".
 *
 * Five fields per cell, v = sum_i w_i n_i times a sign:
 *   0: p_x, weights (1, 1/2, -1/2, -1, -1/2, 1/2)          1: p_y, weights sqrt(3)/2 * (0, 1, 1, 0, -1, -1)
 *   2: theta_0, weights (0, 1, 1, 0, -1, -1), sign (-1)^(r + t)
 *   3: theta_1, weights (1, 0, -1, -1, 0, 1), sign (-1)^(q + t)
 *   4: theta_2, weights (1, 1, 0, -1, -1, 0), sign (-1)^(q + r + t)          (t = tick)
 *
 * Seven real series per tick (ticks 0..T), from the state BEFORE the tick's update:
 *   0: S1 = c1 + c4 - c2 - c5     1: S2 = 2 (c0 + c3) - c1 - c2 - c4 - c5     (channel counts; the two stresses)
 *   2: sum over the n wave vectors of Re(p_x p_y*)            3: sum of (|p_x|^2 - |p_y|^2) / 2
 *   4..6: sum of |theta_a|^2 - 3 W H / 4                         (N chi_s at density 1/4, the exact mean)
 *
 * output, MODE dump: per tick, 10 n doubles (re, im of the five fields at every wave vector) then 7 doubles.
 * output, MODE corr (all doubles):
 *   49 (MAXLAG + 1): sums over t of s_i(t + lag) s_j(t), index [i][j][lag], all pairs within ticks 0..T;
 *   7: sums of the series;
 *   7 n (MAXLAG + 1) 2: sums of x_a(k, t) conj(x_b(k, t - lag)) (re, im), index [pair][k][lag], for the pairs
 *      (a, b) = xx, yy, xy, yx, theta_0, theta_1, theta_2, over the ticks t that are multiples of STRIDE;
 *   MAXLAG + 1: the number of terms in each of those sums;
 *   6: the channel counts of the final state.
 */
#include <math.h>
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

static void die(const char *msg) { fprintf(stderr, "fhp_modes: %s\n", msg); exit(2); }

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

static void *xcalloc(size_t n, size_t size) {
    void *p = calloc(n ? n : 1, size);
    if (!p) die("out of memory");
    return p;
}

/* ---------------------------------------------------------------- dynamics: as fhp_kernel_bits.c */

static size_t nw, H, NWORDS;
static uint64_t *cur[6], *nxt[6], *post[6], *cst;

static void shift_up(uint64_t *restrict out, const uint64_t *restrict x) {
    out[0] = x[0] << 1;
    for (size_t k = 1; k < NWORDS; k++) out[k] = (x[k] << 1) | (x[k - 1] >> 63);
    for (size_t r = 0; r < H; r++) out[r * nw] = (x[r * nw] << 1) | (x[r * nw + nw - 1] >> 63);
}

static void shift_down(uint64_t *restrict out, const uint64_t *restrict x) {
    for (size_t k = 0; k + 1 < NWORDS; k++) out[k] = (x[k] >> 1) | (x[k + 1] << 63);
    for (size_t r = 0; r < H; r++) out[r * nw + nw - 1] = (x[r * nw + nw - 1] >> 1) | (x[r * nw] << 63);
}

static void collide(size_t n, uint64_t zt, const uint64_t *restrict cs,
                    const uint64_t *restrict a0, const uint64_t *restrict a1, const uint64_t *restrict a2,
                    const uint64_t *restrict a3, const uint64_t *restrict a4, const uint64_t *restrict a5,
                    uint64_t *restrict q0, uint64_t *restrict q1, uint64_t *restrict q2,
                    uint64_t *restrict q3, uint64_t *restrict q4, uint64_t *restrict q5) {
    for (size_t k = 0; k < n; k++) {
        uint64_t x0 = a0[k], x1 = a1[k], x2 = a2[k], x3 = a3[k], x4 = a4[k], x5 = a5[k];
        uint64_t p0 = x0 & x3 & ~(x1 | x2 | x4 | x5);
        uint64_t p1 = x1 & x4 & ~(x0 | x2 | x3 | x5);
        uint64_t p2 = x2 & x5 & ~(x0 | x1 | x3 | x4);
        uint64_t tr = (x0 & x2 & x4 & ~(x1 | x3 | x5)) | (x1 & x3 & x5 & ~(x0 | x2 | x4));
        uint64_t b = mix64(zt ^ cs[k]);
        uint64_t f0 = tr | p0 | (p2 & b) | (p1 & ~b);
        uint64_t f1 = tr | p1 | (p0 & b) | (p2 & ~b);
        uint64_t f2 = tr | p2 | (p1 & b) | (p0 & ~b);
        q0[k] = x0 ^ f0; q3[k] = x3 ^ f0;
        q1[k] = x1 ^ f1; q4[k] = x4 ^ f1;
        q2[k] = x2 ^ f2; q5[k] = x5 ^ f2;
    }
}

static void step(uint64_t key, uint64_t t) {
    uint64_t zt = mix64(key ^ (t * UINT64_C(0x9E3779B97F4A7C15)));
    collide(NWORDS, zt, cst, cur[0], cur[1], cur[2], cur[3], cur[4], cur[5],
            post[0], post[1], post[2], post[3], post[4], post[5]);
    size_t body = NWORDS - nw;
    shift_up(nxt[0], post[0]);
    shift_down(nxt[3], post[3]);
    memcpy(nxt[1] + nw, post[1], body * sizeof(uint64_t));
    memcpy(nxt[1], post[1] + body, nw * sizeof(uint64_t));
    memcpy(nxt[4], post[4] + nw, body * sizeof(uint64_t));
    memcpy(nxt[4] + body, post[4], nw * sizeof(uint64_t));
    shift_down(cur[2], post[2]);
    memcpy(nxt[2] + nw, cur[2], body * sizeof(uint64_t));
    memcpy(nxt[2], cur[2] + body, nw * sizeof(uint64_t));
    shift_up(cur[5], post[5]);
    memcpy(nxt[5], cur[5] + nw, body * sizeof(uint64_t));
    memcpy(nxt[5] + body, cur[5], nw * sizeof(uint64_t));
    for (int i = 0; i < 6; i++) { uint64_t *tmp = cur[i]; cur[i] = nxt[i]; nxt[i] = tmp; }
}

static void counts_now(int64_t *counts) {
    for (int i = 0; i < 6; i++) {
        int64_t n = 0;
        for (size_t k = 0; k < NWORDS; k++) n += POPCOUNT64(cur[i][k]);
        counts[i] = n;
    }
}

/* ---------------------------------------------------------------- mode sums */

#define NF 5
static const double SQ3H = 0.86602540378443864676;
static const double WEIGHT[NF][6] = {{1, 0.5, -0.5, -1, -0.5, 0.5}, {0, 1, 1, 0, -1, -1},   /* p_y scaled below */
                                     {0, 1, 1, 0, -1, -1}, {1, 0, -1, -1, 0, 1}, {1, 1, 0, -1, -1, 0}};
static const int ALPHA[NF] = {0, 0, 0, 1, 1}, BETA[NF] = {0, 0, 1, 0, 1}, STAG[NF] = {0, 0, 1, 1, 1};
static const int PAIR_A[7] = {0, 1, 0, 1, 2, 3, 4}, PAIR_B[7] = {0, 1, 1, 0, 2, 3, 4};

static size_t W, nmodes, ncol, nfreq;   /* ncol distinct m1; nfreq = 2 ncol column frequencies (m1, m1 + W/2) */
static size_t *mode_col;                /* index of the mode's m1 among the distinct ones */
static float *tab_re, *tab_im;          /* [byte position][byte value][nfreq] */
static double *ph_re, *ph_im;           /* row phases, [field][r][mode] */
static float *row_re, *row_im;          /* [plane][nfreq], scratch for one row */

/* amplitudes x[f][k] (re, im) of the current state at tick t */
static void mode_sums(uint64_t t, double *restrict xr, double *restrict xi) {
    size_t nbytes = W / 8;
    double fr[NF][64], fi[NF][64];      /* field row sums per distinct column; ncol <= 64 checked in main */
    memset(xr, 0, NF * nmodes * sizeof(double));
    memset(xi, 0, NF * nmodes * sizeof(double));
    for (size_t r = 0; r < H; r++) {
        for (int i = 0; i < 6; i++) {
            float *restrict ar = row_re + (size_t)i * nfreq, *restrict ai = row_im + (size_t)i * nfreq;
            for (size_t a = 0; a < nfreq; a++) ar[a] = ai[a] = 0.0f;
            const uint8_t *bytes = (const uint8_t *)(cur[i] + r * nw);   /* little-endian words: byte b holds columns 8b..8b+7 */
            for (size_t b = 0; b < nbytes; b++) {
                uint8_t v = bytes[b];
                if (!v) continue;
                const float *restrict tr = tab_re + (b * 256 + v) * nfreq, *restrict ti = tab_im + (b * 256 + v) * nfreq;
                for (size_t a = 0; a < nfreq; a++) { ar[a] += tr[a]; ai[a] += ti[a]; }
            }
        }
        for (int f = 0; f < NF; f++)
            for (size_t c = 0; c < ncol; c++) {
                size_t a = c + (ALPHA[f] ? ncol : 0);
                double sr = 0, si = 0;
                for (int i = 0; i < 6; i++) {
                    sr += WEIGHT[f][i] * (double)row_re[(size_t)i * nfreq + a];
                    si += WEIGHT[f][i] * (double)row_im[(size_t)i * nfreq + a];
                }
                fr[f][c] = sr; fi[f][c] = si;
            }
        for (int f = 0; f < NF; f++) {
            const double *restrict pr = ph_re + ((size_t)f * H + r) * nmodes, *restrict pi = ph_im + ((size_t)f * H + r) * nmodes;
            for (size_t k = 0; k < nmodes; k++) {
                double a = fr[f][mode_col[k]], b = fi[f][mode_col[k]], c = pr[k], d = pi[k];
                xr[(size_t)f * nmodes + k] += a * c - b * d;
                xi[(size_t)f * nmodes + k] += a * d + b * c;
            }
        }
    }
    for (size_t k = 0; k < nmodes; k++) { xr[nmodes + k] *= SQ3H; xi[nmodes + k] *= SQ3H; }
    if (t & 1)
        for (int f = 0; f < NF; f++)
            if (STAG[f])
                for (size_t k = 0; k < nmodes; k++) { xr[(size_t)f * nmodes + k] = -xr[(size_t)f * nmodes + k]; xi[(size_t)f * nmodes + k] = -xi[(size_t)f * nmodes + k]; }
}

int main(int argc, char **argv) {
    if (argc != 9) die("usage: fhp_modes W H KEY T MAXLAG STRIDE MODES MODE");
    W = (size_t)parse_u64(argv[1], 4096);
    H = (size_t)parse_u64(argv[2], 4096);
    uint64_t key = parse_u64(argv[3], UINT64_MAX);
    uint64_t T = parse_u64(argv[4], UINT64_C(4000000000));
    size_t maxlag = (size_t)parse_u64(argv[5], 1 << 16);
    uint64_t stride = parse_u64(argv[6], 1 << 16);
    int dump = !strcmp(argv[8], "dump");
    if (!dump && strcmp(argv[8], "corr")) die("bad mode");
    if (W < 64 || W % 64 || H != W) die("bad size (W = H, a multiple of 64)");
    if (!stride) die("STRIDE must be positive");
    if (!dump && T < maxlag) die("corr needs T >= MAXLAG");
    { uint16_t one = 1; if (*(uint8_t *)&one != 1) die("little-endian machine required"); }

    FILE *mf = fopen(argv[7], "r");
    if (!mf) die("cannot open the modes file");
    unsigned long nm;
    if (fscanf(mf, "%lu", &nm) != 1 || nm < 1 || nm > 100000) die("bad modes file");
    nmodes = (size_t)nm;
    size_t *m2 = xcalloc(nmodes, sizeof(size_t)), *m1 = xcalloc(nmodes, sizeof(size_t));
    mode_col = xcalloc(nmodes, sizeof(size_t));
    size_t cols[64];
    ncol = 0;
    for (size_t k = 0; k < nmodes; k++) {
        unsigned long a, b;
        if (fscanf(mf, "%lu %lu", &a, &b) != 2 || a >= H || b >= W) die("bad modes file");
        m2[k] = (size_t)a; m1[k] = (size_t)b;
        size_t c = 0;
        while (c < ncol && cols[c] != m1[k]) c++;
        if (c == ncol) {
            if (ncol == 64) die("too many distinct column indices (at most 64)");
            cols[ncol++] = m1[k];
        }
        mode_col[k] = c;
    }
    fclose(mf);
    nfreq = 2 * ncol;

    size_t n = W * H;
    nw = W / 64;
    NWORDS = H * nw;
    uint8_t *cells = xcalloc(n, 1);
    if (fread(cells, 1, n, stdin) != n) die("short input");
    if (getchar() != EOF) die("trailing input");
    cst = xcalloc(NWORDS, sizeof(uint64_t));
    for (size_t r = 0; r < H; r++)
        for (size_t j = 0; j < nw; j++)
            cst[r * nw + j] = mix64(mix64((uint64_t)j ^ UINT64_C(0xBF58476D1CE4E5B9)) ^ (uint64_t)r);
    for (int i = 0; i < 6; i++) {
        cur[i] = xcalloc(NWORDS, sizeof(uint64_t));
        nxt[i] = xcalloc(NWORDS, sizeof(uint64_t));
        post[i] = xcalloc(NWORDS, sizeof(uint64_t));
    }
    for (size_t r = 0; r < H; r++)
        for (size_t q = 0; q < W; q++) {
            uint8_t s = cells[r * W + q];
            if (s > 63) die("cell byte above 63 (obstacles are not supported)");
            for (int i = 0; i < 6; i++)
                if ((s >> i) & 1) cur[i][r * nw + q / 64] |= UINT64_C(1) << (q % 64);
        }
    free(cells);

    /* tables */
    const double TWO_PI = 6.28318530717958647692;
    size_t nbytes = W / 8;
    tab_re = xcalloc(nbytes * 256 * nfreq, sizeof(float));
    tab_im = xcalloc(nbytes * 256 * nfreq, sizeof(float));
    for (size_t b = 0; b < nbytes; b++)
        for (size_t v = 0; v < 256; v++)
            for (size_t a = 0; a < nfreq; a++) {
                size_t freq = (cols[a % ncol] + (a >= ncol ? W / 2 : 0)) % W;
                double sr = 0, si = 0;
                for (size_t bit = 0; bit < 8; bit++)
                    if ((v >> bit) & 1) {
                        size_t prod = (freq * (8 * b + bit)) % W;
                        sr += cos(TWO_PI * (double)prod / (double)W);
                        si -= sin(TWO_PI * (double)prod / (double)W);
                    }
                tab_re[(b * 256 + v) * nfreq + a] = (float)sr;
                tab_im[(b * 256 + v) * nfreq + a] = (float)si;
            }
    ph_re = xcalloc(NF * nmodes * H, sizeof(double));
    ph_im = xcalloc(NF * nmodes * H, sizeof(double));
    for (int f = 0; f < NF; f++)
        for (size_t k = 0; k < nmodes; k++)
            for (size_t r = 0; r < H; r++) {
                size_t prod = (((m2[k] + (BETA[f] ? H / 2 : 0)) % H) * r) % H;
                ph_re[((size_t)f * H + r) * nmodes + k] = cos(TWO_PI * (double)prod / (double)H);
                ph_im[((size_t)f * H + r) * nmodes + k] = -sin(TWO_PI * (double)prod / (double)H);
            }
    row_re = xcalloc(6 * nfreq, sizeof(float));
    row_im = xcalloc(6 * nfreq, sizeof(float));

    size_t M = maxlag + 1, NX = NF * nmodes;
    double *xr = xcalloc(NX, sizeof(double)), *xi = xcalloc(NX, sizeof(double));
    double *hs = NULL, *acc = NULL, *gacc = NULL, *gcount = NULL, ssum[7] = {0};
    float *hxr = NULL, *hxi = NULL;
    size_t p = 0;
    if (!dump) {
        hs = xcalloc(7 * 2 * M, sizeof(double));            /* doubled ring buffers: hs[i][p + l] is the value l ticks ago */
        acc = xcalloc(49 * M, sizeof(double));
        hxr = xcalloc(NX * 2 * M, sizeof(float));
        hxi = xcalloc(NX * 2 * M, sizeof(float));
        gacc = xcalloc(7 * nmodes * M * 2, sizeof(double));
        gcount = xcalloc(M, sizeof(double));
    }
    int64_t c[6];
    double mean_theta = 0.75 * (double)W * (double)H;   /* N chi_s, chi_s = 4 d (1 - d), d = 1/4 */
    for (uint64_t t = 0;; t++) {
        counts_now(c);
        mode_sums(t, xr, xi);
        double s[7] = {0};
        s[0] = (double)(c[1] + c[4] - c[2] - c[5]);
        s[1] = (double)(2 * (c[0] + c[3]) - c[1] - c[2] - c[4] - c[5]);
        for (size_t k = 0; k < nmodes; k++) {
            double ax = xr[k], bx = xi[k], ay = xr[nmodes + k], by = xi[nmodes + k];
            s[2] += ax * ay + bx * by;
            s[3] += 0.5 * (ax * ax + bx * bx - ay * ay - by * by);
            for (int a = 0; a < 3; a++) {
                double u = xr[(size_t)(2 + a) * nmodes + k], v = xi[(size_t)(2 + a) * nmodes + k];
                s[4 + a] += u * u + v * v - mean_theta;
            }
        }
        if (dump) {
            for (int f = 0; f < NF; f++)
                for (size_t k = 0; k < nmodes; k++) {
                    double z[2];
                    z[0] = xr[(size_t)f * nmodes + k]; z[1] = xi[(size_t)f * nmodes + k];
                    fwrite(z, sizeof(double), 2, stdout);
                }
            fwrite(s, sizeof(double), 7, stdout);
        } else {
            p = p ? p - 1 : M - 1;
            size_t lags = t < maxlag ? (size_t)t + 1 : M;
            for (int i = 0; i < 7; i++) { hs[(size_t)i * 2 * M + p] = hs[(size_t)i * 2 * M + p + M] = s[i]; ssum[i] += s[i]; }
            for (int i = 0; i < 7; i++)
                for (int j = 0; j < 7; j++) {
                    double *restrict a = acc + ((size_t)i * 7 + (size_t)j) * M;
                    const double *restrict w = hs + (size_t)j * 2 * M + p;
                    double si = s[i];
                    for (size_t l = 0; l < lags; l++) a[l] += si * w[l];
                }
            for (size_t x = 0; x < NX; x++) {
                hxr[x * 2 * M + p] = hxr[x * 2 * M + p + M] = (float)xr[x];
                hxi[x * 2 * M + p] = hxi[x * 2 * M + p + M] = (float)xi[x];
            }
            if (t % stride == 0) {
                for (int pr = 0; pr < 7; pr++)
                    for (size_t k = 0; k < nmodes; k++) {
                        size_t ia = (size_t)PAIR_A[pr] * nmodes + k, ib = (size_t)PAIR_B[pr] * nmodes + k;
                        double ar = xr[ia], ai = xi[ia];
                        const float *restrict br = hxr + ib * 2 * M + p, *restrict bi = hxi + ib * 2 * M + p;
                        double *restrict g = gacc + (((size_t)pr * nmodes + k) * M) * 2;
                        for (size_t l = 0; l < lags; l++) {
                            g[2 * l] += ar * (double)br[l] + ai * (double)bi[l];
                            g[2 * l + 1] += ai * (double)br[l] - ar * (double)bi[l];
                        }
                    }
                for (size_t l = 0; l < lags; l++) gcount[l] += 1.0;
            }
        }
        if (t == T) break;
        step(key, t);
    }
    if (!dump) {
        double fin[6];
        for (int i = 0; i < 6; i++) fin[i] = (double)c[i];
        fwrite(acc, sizeof(double), 49 * M, stdout);
        fwrite(ssum, sizeof(double), 7, stdout);
        fwrite(gacc, sizeof(double), 7 * nmodes * M * 2, stdout);
        fwrite(gcount, sizeof(double), M, stdout);
        fwrite(fin, sizeof(double), 6, stdout);
    }
    if (fflush(stdout) != 0) die("write failed");
    for (int i = 0; i < 6; i++) { free(cur[i]); free(nxt[i]); free(post[i]); }
    free(cst); free(m1); free(m2); free(mode_col); free(tab_re); free(tab_im); free(ph_re); free(ph_im);
    free(row_re); free(row_im); free(xr); free(xi); free(hs); free(acc); free(hxr); free(hxi); free(gacc); free(gcount);
    return 0;
}
