// RM-39. Optional integer mesh accelerator for a two-link source.
// See CONTRACT_ChemistryEM_v0.1.md. Caller owns six row-major n*n planes
// Ex, Ey, B, Ex0, Ey0, Btmp. Field and work sums omit g/(2R^2).
// On any error reject the trial and discard the working array.
#include <algorithm>
#include <array>
#include <cstdint>
#include <limits>
#include <memory>
#include <new>

namespace {
using I = std::int64_t;
using U = std::uint64_t;
using W = __int128;
using Sums = std::array<W, 16>;

// A conservative subset of the signed i64 codec. All field sums and
// differences used inside a product fit i64. Widen before multiplication.
constexpr I limit = I{1} << 55;
bool small(I a) { return -limit < a && a < limit; }
bool shape(int n) { return n >= 8 && n <= 1536 && n % 2 == 0; }
W sq(I a) { return W(a) * a; }

// Inputs never include INT64_MIN. Use a narrow unsigned division where
// possible, including the common case of a small remaining curl.
I relaxation(I k, U factor, U denom, U narrow) {
    const U a = k < 0 ? U(-k) : U(k);
    U q, rem;
    if (a <= narrow) {
        const U num = a * factor;
        q = num / denom;
        rem = num % denom;
    } else {
        const W num = W(a) * factor;
        q = U(num / denom);
        rem = U(num % denom);
    }
    q += 2 * rem > denom || (2 * rem == denom && (q & 1));
    return k < 0 ? -I(q) : I(q);
}

I quarter(I k) {
    const I a = k < 0 ? -k : k;
    const I q = a / 4 + ((a % 4 == 3) || (a % 8 == 6));
    return k < 0 ? -q : q;
}

// Decimal rendering, including the most negative signed wide integer.
void render(const Sums& sums, char* out, std::size_t size) {
    for (std::size_t k = 0; k < size; ++k) {
        if (k) *out++ = ' ';
        W v = sums[k];
        if (v < 0) *out++ = '-';
        char* start = out;
        do {
            int digit = int(v % 10);
            *out++ = char('0' + (digit < 0 ? -digit : digit));
            v /= 10;
        } while (v);
        std::reverse(start, out);
    }
    *out = 0;
}
}  // namespace

// Genesis only. Every colour consists of edge-disjoint plaquettes. The
// signed circulation subtracted here preserves divergence and mean exactly.
extern "C" int prepare_pair(int n, I* g, I charge, I bias, int sweeps, int fine) {
    if (!shape(n) || !g || !small(charge) || !small(bias) || sweeps < 0)
        return 1;
    const int count = n*n, h = n/2;
    I *ex = g, *ey = g+count;
    if (!small(charge + bias)) return 2;
    std::fill_n(ex, count, bias);
    std::fill_n(ey, 5*count, 0);
    if (fine) {
        if (charge % 2) return 1;
        for (int i = h-1; i <= h; ++i) {
            ex[(h-1)*n+i] += charge/2;
            ex[h*n+i] += charge;
            ex[(h+1)*n+i] += charge/2;
        }
    } else {
        ex[h*n+h] += charge;
        ex[(h+1)*n+h] += charge;
    }
    const U factor = n-4, denom = 2*n;
    const U narrow = std::numeric_limits<U>::max() / factor;
    for (int t = 0; t < sweeps; ++t) {
        for (int colour = 0; colour < 2; ++colour) {
            for (int j = 0; j < n; ++j) {
                const int up = (j+1 == n ? 0 : j+1)*n;
                for (int i = colour ^ (j & 1); i < n; i += 2) {
                    const int p = j*n+i, r = i+1 == n ? j*n : p+1, u = up+i;
                    const I k = ey[r] - ey[p] - ex[u] + ex[p];
                    const I d = relaxation(k, factor, denom, narrow);
                    ex[p] -= d;
                    ey[r] -= d;
                    ex[u] += d;
                    ey[p] += d;
                    if (!small(ex[p]) || !small(ey[r]) || !small(ex[u]) || !small(ey[p]))
                        return 2;
                }
            }
        }
    }
    std::copy_n(g, 2*count, g+3*count);
    return 0;
}

extern "C" int prepare(int n, I* g, I charge, I bias, int sweeps) {
    return prepare_pair(n, g, charge, bias, sweeps, 0);
}

// OLD charge at (h,h), (h,h+1) and its opposite one column right.
// delta = new charge minus old, hence Jx = -delta, Jy = 0.
// out points to at least 4096 bytes. The 13 signed integer outputs are
// Hf', raw', Px', Py', Lx, Ly, rounding, delivered, flux out, exterior
// perturbation energy, exterior perturbation rounding, full perturbation
// energy and exterior B'^2. Momentum includes 4, without the outer C.
// On the refined grid each of two columns has three source rows.
// The extended receipt adds full flux, interior Hf change and exterior rounding.
static int advance_impl(int n, I* g, I charge, I delta, I bias, int radius,
                        char* out, int fine, std::size_t fields) {
    if (!shape(n) || !g || !out || !small(charge) || !small(delta) || !small(bias)
        || !small(charge + delta) || radius < 1 || radius >= n/2) return 1;
    if (fine && (charge % 2 || delta % 2)) return 1;
    const int count = n*n, h = n/2, lo = h-radius, hi = h+radius;
    const int first = fine ? h-1 : h;
    const auto amplitude = [=](int j, I v) -> I {
        if (j == h) return v;
        if (fine) return (j == h-1 || j == h+1) ? v/2 : 0;
        return j == h+1 ? v : 0;
    };
    const I *ex = g, *ey = g+count, *b = g+2*count;
    const I *x0 = g+3*count, *y0 = g+4*count;
    I *bn = g+5*count;
    std::unique_ptr<I[]> tmp(new (std::nothrow) I[2*count]);
    if (!tmp) return 3;
    I *xn = tmp.get(), *yn = xn+count;
    // Check the input domain before any difference, including neighbours.
    for (int p = 0; p < 5*count; ++p)
        if (!small(g[p])) return 2;
    for (int j = 0; j < n; ++j) {
        const int up = (j+1 == n ? 0 : j+1)*n;
        for (int i = 0; i < n; ++i) {
            const int p = j*n+i, r = i+1 == n ? j*n : p+1;
            bn[p] = b[p] - quarter(ey[r] - ey[p] - ex[up+i] + ex[p]);
            if (!small(bn[p])) return 2;
        }
    }
    for (int j = 0; j < n; ++j) {
        const int down = (j == 0 ? n-1 : j-1)*n;
        const I row_j = amplitude(j, -delta);
        for (int i = 0; i < n; ++i) {
            const int p = j*n+i, l = i ? p-1 : p+n-1;
            // The vacuum intermediate fits i64 by the domain bound.
            xn[p] = ex[p] + bn[p] - bn[down+i] - (i >= first && i <= h ? row_j : 0);
            yn[p] = ey[p] - bn[p] + bn[l];
            if (!small(xn[p]) || !small(yn[p])) return 2;
        }
    }

    Sums total{};
    W mean_x = 0, mean_y = 0;
    for (int j = 0; j < n; ++j) {
        const int up = (j+1 == n ? 0 : j+1)*n, down = (j == 0 ? n-1 : j-1)*n;
        const I c = amplitude(j, charge), dc = amplitude(j, delta);
        const I cu = amplitude(j+1, charge), du = amplitude(j+1, delta);
        // Every cell term is below 64*limit^2, so a row of <=1536
        // terms is below 2^127. Check each box addition separately.
        Sums row{};
        for (int i = 0; i < n; ++i) {
            const int p = j*n+i, l = i ? p-1 : p+n-1, r = i+1 == n ? j*n : p+1;
            const int u = up+i, d = down+i;
            const int s = (i == first) - (i == h+1);
            const I rho = s*c, next_rho = s*(c+dc);
            const bool active = i >= first && i <= h;
            const I jx = active ? -dc : 0;
            const I jleft = i > first && i <= h+1 ? -dc : 0;
            if (ex[p]-ex[l]+ey[p]-ey[d] != rho || xn[p]-xn[l]+yn[p]-yn[d] != next_rho)
                return 4;
            if (next_rho-rho+jx-jleft) return 5;
            mean_x += xn[p];
            mean_y += yn[p];
            const I curl = ey[r]-ey[p]-ex[u]+ex[p];
            const I curl_n = yn[r]-yn[p]-xn[u]+xn[p];
            const I curl_0 = y0[r]-y0[p]-x0[u]+x0[p];
            const I defect = 4*(bn[p]-b[p]) + curl;
            const I fx = ex[p]+xn[p], fy = ey[p]+yn[p];
            const I fy_r = ey[r]+yn[r], fx_u = ex[u]+xn[u];
            const W magnetic = sq(bn[p]);
            const W raw_n = sq(xn[p])+sq(yn[p])+4*magnetic;
            const W hn = raw_n - W(bn[p])*curl_n;
            const W old_h = sq(ex[p])+sq(ey[p])+4*sq(b[p])-W(b[p])*curl;
            const W rounding = W(defect)*(b[p]+bn[p]);
            const W work = W(jx)*fx;
            // Right and top outward fluxes are B' Fy_right, -B' Fx_up.
            const W div = W(bn[p])*(fy_r-fx_u) - W(bn[l])*fy + W(bn[d])*fx;
            if (hn-old_h + div != rounding-work) return 6;
            row[0] += hn;
            row[1] += raw_n;
            row[2] += W(4)*bn[p]*(yn[p]+yn[r]);
            row[3] -= W(4)*bn[p]*(xn[p]+xn[u]);
            const I rho_r = ((i == first-1) - (i == h))*c;
            const I rho_u = s*cu;
            const I jx_u = active ? -du : 0;
            row[4] += W(ex[p])*(rho+rho_r) - W(defect)*(ey[p]+ey[r]);
            row[5] += W(ey[p])*(rho+rho_u) - W(4)*bn[p]*(jx+jx_u) + W(defect)*(ex[p]+ex[u]);
            row[6] += rounding;
            row[7] += work;

            // Perturbation about the frozen static initial E. The old
            // field may still have integer curl, included in the defect.
            const W dhn = sq(xn[p]-x0[p])+sq(yn[p]-y0[p])+4*magnetic
                          - W(bn[p])*(curl_n-curl_0);
            if (i >= lo && i <= hi && j >= lo && j <= hi) {
                if (i == hi) row[13] += W(bn[p])*fy_r;
                if (i == lo) row[13] -= W(bn[l])*fy;
                if (j == hi) row[13] -= W(bn[p])*fx_u;
                if (j == lo) row[13] += W(bn[d])*fx;
                row[14] += hn-old_h;
                if (i == hi) row[8] += W(bn[p])*(fy_r-2*y0[r]);
                if (i == lo) row[8] -= W(bn[l])*(fy-2*y0[p]);
                if (j == hi) row[8] -= W(bn[p])*(fx_u-2*x0[u]);
                if (j == lo) row[8] += W(bn[d])*(fx-2*x0[p]);
            } else {
                row[9] += dhn;
                row[10] += W(defect-curl_0)*(b[p]+bn[p]);
                row[12] += magnetic;
                row[15] += rounding;
            }
            row[11] += dhn;
        }
        for (std::size_t k = 0; k < row.size(); ++k)
            if (__builtin_add_overflow(total[k], row[k], &total[k])) return 7;
    }
    if (mean_x != W(count)*bias + (fine ? 4 : 2)*(charge+delta) || mean_y) return 8;
    render(total, out, fields);
    std::copy_n(xn, 2*count, g);
    std::copy_n(bn, count, g+2*count);
    return 0;
}

extern "C" int advance(int n, I* g, I charge, I delta, I bias, int radius, char* out) {
    return advance_impl(n, g, charge, delta, bias, radius, out, 0, 13);
}

extern "C" int advance_pair(int n, I* g, I charge, I delta, I bias, int radius, char* out, int fine) {
    return advance_impl(n, g, charge, delta, bias, radius, out, fine, 16);
}
