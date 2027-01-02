// RM-39. Optional integer mesh accelerator for a planar dipole.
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
using Sums = std::array<W, 17>;

// A conservative subset of the signed i64 codec. All field sums and
// differences used inside a product fit i64. Widen before multiplication.
constexpr I limit = I{1} << 54;
bool small(I a) { return -limit < a && a < limit; }
bool shape(int n) { return n >= 8 && n <= 3072 && n % 2 == 0; }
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

// Source strengths on horizontal links in the m by m block of subcells.
// All rows have trapezoid weights, including the two endpoints at m=1.
static I amplitude(int j, int first, int m, I v) {
    const int y = j-first;
    if (y < 0 || y > m) return 0;
    return (v/m) * ((y == 0 || y == m) ? 1 : 2);
}

// Accumulate the same plaquette circulations before rematerializing the
// two planes. Ex = Ex_init - L + L_down, Ey = L - L_left. The local curl
// is therefore the starting curl plus a five-point Laplacian of L.
// m=4 is selected by fine=3, preserving the older ABI for both old meshes.
extern "C" int prepare_pair(int n, I* g, I charge, I bias, int sweeps, int fine) {
    if (!shape(n) || !g || !small(charge) || !small(bias) || sweeps < 0
        || (fine != 0 && fine != 1 && fine != 3)) return 1;
    const int count = n*n, m = fine+1, first = n/2-m/2;
    if (charge % m || !small(charge + bias)) return 2;
    I *ex = g, *ey = g+count, *l = g+2*count;
    std::fill_n(ex, count, bias);
    std::fill_n(ey, 5*count, 0);
    for (int j = first; j <= first+m; ++j)
        for (int i = first; i < first+m; ++i)
            ex[j*n+i] += amplitude(j, first, m, charge);

    const U factor = n-4, denom = 2*n;
    const U narrow = std::numeric_limits<U>::max() / factor;
    // On the vertex-centred meshes the source curl is odd under
    // (i,j) -> (n-1-i,n-1-j), a colour-preserving half-turn. Nearest
    // even is odd too. Store only one of each pair during relaxation.
    const int rows = m == 1 ? n : n/2;
    int error = 0;
    // Each colour reads only neighbours of the opposite colour.
#ifdef _OPENMP
#pragma omp parallel if(n>=256) reduction(|:error)
#endif
    {
        for (int t = 0; t < sweeps; ++t) {
            for (int colour = 0; colour < 2; ++colour) {
#ifdef _OPENMP
#pragma omp for schedule(static)
#endif
                for (int j = 0; j < rows; ++j) {
                    const int up = (j+1 == n ? 0 : j+1)*n;
                    const int down = (j == 0 ? n-1 : j-1)*n;
                    const I base = amplitude(j, first, m, charge)-amplitude(j+1, first, m, charge);
                    for (int i = colour ^ (j & 1); i < n; i += 2) {
                        const int p = j*n+i, r = i+1 == n ? j*n : p+1, left = i ? p-1 : p+n-1;
                        const I above = m>1 && j==rows-1 ? -l[count-1-up-i] : l[up+i];
                        const I below = m>1 && j==0 ? -l[n-1-i] : l[down+i];
                        const I k = (i>=first && i<first+m ? base : 0)
                                  + l[left]+l[r]+above+below-4*l[p];
                        I d;
                        if (n == 3072) {
                            // (n-4)/(2n)=767/1536. Divide first to stay in i64.
                            const I a = k < 0 ? -k : k;
                            const I tail = (a%1536)*767;
                            I q = (a/1536)*767 + tail/1536;
                            const I rem = tail%1536;
                            q += rem > 768 || (rem == 768 && (q&1));
                            d = k < 0 ? -q : q;
                        } else {
                            d = relaxation(k, factor, denom, narrow);
                        }
                        const I v = l[p]+d;
                        if (v <= -(I{1}<<58) || v >= (I{1}<<58)) error = 2;
                        else l[p] = v;
                    }
                }
            }
        }
    }
    if (error) return error;
    if (m > 1)
        for (int p = 0; p < count/2; ++p) l[count-1-p] = -l[p];
    for (int j = 0; j < n; ++j) {
        const int down = (j == 0 ? n-1 : j-1)*n;
        for (int i = 0; i < n; ++i) {
            const int p = j*n+i, left = i ? p-1 : p+n-1;
            ex[p] += l[down+i]-l[p];
            ey[p] = l[p]-l[left];
            if (!small(ex[p]) || !small(ey[p])) return 2;
        }
    }
    std::fill_n(l, count, 0);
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
// On refined grids m columns span m+1 source rows.
// The extended receipt adds full flux, interior Hf change and exterior rounding.
static int advance_impl(int n, I* g, I charge, I delta, I bias, int radius,
                        char* out, int fine, std::size_t fields, int width = 0, bool centered = false) {
    if (!shape(n) || !g || !out || !small(charge) || !small(delta) || !small(bias)
        || !small(charge + delta) || radius < 1 || radius >= n/2) return 1;
    if (fine != 0 && fine != 1 && fine != 3) return 1;
    const int count = n*n, h = n/2, lo = h-radius, hi = h+radius;
    if (width < 0 || width > 128 || (width && (fine || width >= lo-1))) return 1;
    // RM-45 control only. Shift both cuts by one plaquette, centering
    // the physical square on (h,h). Use the same distance in the sink.
    const int shift = centered ? 1 : 0;
    const auto distance = [=](int i, int j) {
        return std::min({i-shift, j-shift, n-2+shift-i, n-2+shift-j});
    };
    const I den = width*width;
    const int m = fine+1, first = h-m/2, last = first+m-1;
    if (charge % m || delta % m || radius < m/2) return 1;
    const auto strength = [=](int j, I v) -> I { return amplitude(j, first, m, v); };
    const I *ex = g, *ey = g+count, *b = g+2*count;
    const I *x0 = g+3*count, *y0 = g+4*count;
    I *bn = g+5*count;
    static thread_local std::unique_ptr<I[]> tmp;
    static thread_local int capacity = 0;
    if (capacity < count) {
        tmp.reset(new (std::nothrow) I[2*count]);
        capacity = tmp ? count : 0;
    }
    std::unique_ptr<Sums[]> sums(new (std::nothrow) Sums[n]);
    if (!tmp || !sums) return 3;
    int error = 0;
    I *xn = tmp.get(), *yn = xn+count;
    // Check the input domain before any difference, including neighbours.
#ifdef _OPENMP
#pragma omp parallel for if(n>=256) schedule(static) reduction(max:error)
#endif
    for (int p = 0; p < 5*count; ++p)
        if (!small(g[p])) error = 2;
    if (error) return error;
#ifdef _OPENMP
#pragma omp parallel for if(n>=256) schedule(static) reduction(max:error)
#endif
    for (int j = 0; j < n; ++j) {
        const int up = (j+1 == n ? 0 : j+1)*n;
        for (int i = 0; i < n; ++i) {
            const int p = j*n+i, r = i+1 == n ? j*n : p+1;
            const I curl = ey[r] - ey[p] - ex[up+i] + ex[p];
            const int d = distance(i, j);
            if (!width || d >= width) {
                bn[p] = b[p] - quarter(curl);
            } else if (d < 0) {
                // The two cuts cannot transmit a wave. Their normal E is frozen.
                if (b[p]) error = 2;
                bn[p] = 0;
            } else {
                const I k = (width-d)*(width-d), div = 4*den+k;
                const W num = W(4*den-k)*b[p] - W(den)*curl;
                const W mag = num < 0 ? -num : num;
                const I q = I(mag/div), twice = I(2*(mag%div));
                const I rounded = q + (twice > div || (twice == div && (q&1)));
                bn[p] = num < 0 ? -rounded : rounded;
            }
            if (!small(bn[p])) error = 2;
        }
    }
    if (error) return error;
#ifdef _OPENMP
#pragma omp parallel for if(n>=256) schedule(static) reduction(max:error)
#endif
    for (int j = 0; j < n; ++j) {
        const int down = (j == 0 ? n-1 : j-1)*n;
        const I row_j = strength(j, -delta);
        for (int i = 0; i < n; ++i) {
            const int p = j*n+i, l = i ? p-1 : p+n-1;
            // The vacuum intermediate fits i64 by the domain bound.
            xn[p] = ex[p] + bn[p] - bn[down+i] - (i >= first && i <= last ? row_j : 0);
            yn[p] = ey[p] - bn[p] + bn[l];
            if (!small(xn[p]) || !small(yn[p])) error = 2;
        }
    }

    Sums total{};
    W mean_x = 0, mean_y = 0;
    if (error) return error;
#ifdef _OPENMP
#pragma omp parallel for if(n>=256) schedule(static) reduction(max:error) reduction(+:mean_x,mean_y)
#endif
    for (int j = 0; j < n; ++j) {
        const int up = (j+1 == n ? 0 : j+1)*n, down = (j == 0 ? n-1 : j-1)*n;
        const I c = strength(j, charge), dc = strength(j, delta);
        const I cu = strength(j+1, charge), du = strength(j+1, delta);
        // Every cell term is below 64*limit^2, so a row of <=3072
        // terms is below 2^127. Check each box addition separately.
        Sums row{};
        for (int i = 0; i < n; ++i) {
            const int p = j*n+i, l = i ? p-1 : p+n-1, r = i+1 == n ? j*n : p+1;
            const int u = up+i, d = down+i;
            const int s = (i == first) - (i == last+1);
            const I rho = s*c, next_rho = s*(c+dc);
            const bool active = i >= first && i <= last;
            const I jx = active ? -dc : 0;
            const I jleft = i > first && i <= last+1 ? -dc : 0;
            if (ex[p]-ex[l]+ey[p]-ey[d] != rho || xn[p]-xn[l]+yn[p]-yn[d] != next_rho)
                error = std::max(error, 4);
            if (next_rho-rho+jx-jleft) error = std::max(error, 5);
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
            if (hn-old_h + div != rounding-work) error = std::max(error, 6);
            row[0] += hn;
            row[1] += raw_n;
            row[2] += W(4)*bn[p]*(yn[p]+yn[r]);
            row[3] -= W(4)*bn[p]*(xn[p]+xn[u]);
            const I rho_r = ((i == first-1) - (i == last))*c;
            const I rho_u = s*cu;
            const I jx_u = active ? -du : 0;
            row[4] += W(ex[p])*(rho+rho_r) - W(defect)*(ey[p]+ey[r]);
            row[5] += W(ey[p])*(rho+rho_u) - W(4)*bn[p]*(jx+jx_u) + W(defect)*(ex[p]+ex[u]);
            row[6] += rounding;
            row[7] += work;
            // RM-42 sink numerator. The ordinary defect above already includes
            // the loss and the true rounding residual, with their actual signs.
            if (width) {
                const int edge = distance(i, j);
                if (edge >= 0 && edge < width) {
                    W loss;
                    if (__builtin_mul_overflow(sq(b[p]+bn[p]), (width-edge)*(width-edge), &loss)
                        || __builtin_add_overflow(row[16], loss, &row[16]))
                        error = std::max(error, 7);
                }
            }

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
        sums[j] = row;
    }
    if (error) return error;
    for (int j = 0; j < n; ++j) {
        const auto& row = sums[j];
        for (std::size_t k = 0; k < row.size(); ++k)
            if (__builtin_add_overflow(total[k], row[k], &total[k])) return 7;
    }
    if (mean_x != W(count)*bias + 2*m*(charge+delta) || mean_y) return 8;
    render(total, out, fields);
#ifdef _OPENMP
#pragma omp parallel for if(n>=256) schedule(static)
#endif
    for (int j = 0; j < n; ++j) {
        std::copy_n(xn+j*n, n, g+j*n);
        std::copy_n(yn+j*n, n, g+count+j*n);
        std::copy_n(bn+j*n, n, g+2*count+j*n);
    }
    return 0;
}

extern "C" int advance(int n, I* g, I charge, I delta, I bias, int radius, char* out) {
    return advance_impl(n, g, charge, delta, bias, radius, out, 0, 13);
}

extern "C" int advance_pair(int n, I* g, I charge, I delta, I bias, int radius, char* out, int fine) {
    return advance_impl(n, g, charge, delta, bias, radius, out, fine, 16);
}

extern "C" int advance_absorbing(int n, I* g, I charge, I delta, I bias, int radius, char* out, int width) {
    return advance_impl(n, g, charge, delta, bias, radius, out, 0, 17, width);
}

extern "C" int advance_centered(int n, I* g, I charge, I delta, I bias, int radius, char* out, int width) {
    return advance_impl(n, g, charge, delta, bias, radius, out, 0, 17, width, true);
}
