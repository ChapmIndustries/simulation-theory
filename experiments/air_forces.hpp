// RM-26. All-owner nitrogen._evaluate for a supplied periodic N/O edge list.
// Keep the one-unit halo even when its radial row is zero. Such an edge
// can change the equal-norm test for another edge in its endpoint stars.
#pragma once

#include <algorithm>
#include <array>
#include <cstdint>
#include <limits>
#include <stdexcept>
#include <utility>
#include <vector>
#include <gmpxx.h>

namespace ca {
using L = int64_t;
using I = __int128_t;
using Vec = std::array<L, 3>;
constexpr L Q = L(1) << 32;
struct Edge { int i, j; Vec d; };

namespace air_detail {
constexpr L F = L(1) << 40;
constexpr I limit = I(1) << 126;  // square root must fit a positive signed L

inline L narrow(I x) {
    if (x < std::numeric_limits<L>::min() || x > std::numeric_limits<L>::max())
        throw std::runtime_error("air force overflow");
    return L(x);
}
}  // namespace air_detail

inline L nearest(I x, L m) {
    if (m <= 0) throw std::runtime_error("air divisor");
    I q = x / m;
    L r = L(x % m);
    if (r < 0) r = -r;
    if (r > m - r || (r == m - r && q % 2)) q += x < 0 ? -1 : 1;
    return air_detail::narrow(q);
}

namespace air_detail {
inline I sq(L x) { return I(x) * x; }

inline L root(I x) {
    if (x < 0 || x >= limit) throw std::runtime_error("air norm overflow");
    if (!x) return 0;
    const auto hi = uint64_t(x >> 64);
    int bits = hi ? 128 - __builtin_clzll(hi) : 64 - __builtin_clzll(uint64_t(x));
    I s = I(1) << ((bits + 1) / 2);
    for (;;) {
        I t = (s + x / s) / 2;
        if (t >= s) return narrow(s);
        s = t;
    }
}

// Inputs are int64 knots, 0 <= t < Q. All Horner intermediates before
// division have magnitude below 2^104, including signed slopes.
inline std::pair<L, L> cubic(const L* p, L t) {
    const I x = p[0], u = p[1], y = p[4], v = p[5];
    const I c = 2 * (x - y) + u + v, d = 3 * (y - x) - 2 * u - v;
    auto mul = [t](I a) {
        const I z = a * t;
        return z < 0 ? -((-z + Q - 1) / Q) : z / Q;
    };
    const I value = x + mul(u + mul(d + mul(c)));
    const I slope = u + mul(2 * d + mul(3 * c));
    return {narrow(std::max<I>(value, 0)), narrow(200 * slope)};
}

struct Star {
    I sum = 0;
    int head = -1;
};
struct Row {
    I norm2 = 0;
    L r = 0, rep = 0, a = 0, dr = 0, da = 0, s = 0;
    int next[2]{};
    bool inner = false;
};

inline mpz_class positive(I x) {
    mpz_class z;
    mpz_import(z.get_mpz_t(), 1, 1, sizeof(x), 0, 0, &x);
    return z;
}

// One independently rounded term in the derivative. Both A_e and A_h
// belong to h's norm, so A_e <= s_h and the quotient is at most F.
inline L share(L a, const Row& h) {
    if (!h.a) return 0;
    const mpz_class num = positive(I(F) * a) * positive(sq(h.a));
    const mpz_class den = positive(h.s) * positive(h.norm2);
    mpz_class q, r;
    mpz_tdiv_qr(q.get_mpz_t(), r.get_mpz_t(), num.get_mpz_t(), den.get_mpz_t());
    r *= 2;
    if (r > den || (r == den && mpz_odd_p(q.get_mpz_t()))) ++q;
    if (!q.fits_slong_p()) throw std::runtime_error("air share overflow");
    return L(q.get_si());
}

// Law 21, one O-centred N-O-O path. The caller has checked the two
// supports. Round each path's impulses before adding to the base forces.
inline L saddle_path(const Edge& no, L r, const Edge& oo, L s, Vec* kicks) {
    auto mul = [](L x, L y) { return nearest(I(x) * y, F); };
    auto impulse = [kicks](const Edge& e, L radius, L slope) {
        if (!slope) return;
        for (int k = 0; k < 3; ++k) {
            const L z = nearest(-I(slope) * e.d[k], radius << 12);
            kicks[e.i][k] = narrow(I(kicks[e.i][k]) + z);
            kicks[e.j][k] = narrow(I(kicks[e.j][k]) - z);
        }
    };
    const L height = nearest(11 * F, 20);
    const L u = (4 * r - 7 * Q) * 256;
    const L a = F - mul(u, u), a2 = mul(a, a);
    const L v = mul(height, mul(a2, a));
    const L dr = mul(height, -24 * mul(u, a2));
    if (s <= 3 * Q / 2) {
        impulse(no, r, dr);
        return v;
    }
    const L t = (2 * s - 3 * Q) * 256;
    const L x = std::min(t, F - t), x2 = mul(x, x);
    const L tail = mul(mul(x2, x), 10 * F - 15 * x + 6 * x2);
    const L w = t <= F / 2 ? F - tail : tail;
    const L dw = -60 * mul(x2, mul(F - x, F - x));
    impulse(no, r, mul(dr, w));
    impulse(oo, s, mul(v, dw));
    return mul(v, w);
}
}  // namespace air_detail

// Caller provides distinct canonical i<j edges with d=x_i-x_j (minimum
// image), species and kick buffers of length n, and tables[kind] pointing
// to 401 rows of four signed Q40 integers for kinds 2, 4 and 5.
// Returns Q40 potential. Multiply by 2^19 to recover evaluation units.
inline I forces(const std::vector<Edge>& edges, const int* species, int n,
                const L* const* tables, Vec* kicks, std::vector<std::pair<int, int>>& bonds,
                bool saddle = false) {
    using namespace air_detail;
    if (n < 0 || (n && (!species || !kicks)) || !tables ||
        edges.size() > std::size_t(std::numeric_limits<int>::max()))
        throw std::runtime_error("air force arguments");
    bonds.clear();
    for (int i = 0; i < n; ++i) {
        if (species[i] != 1 && species[i] != 2) throw std::runtime_error("air species");
        kicks[i] = {};
    }
    std::vector<Star> stars(n);
    std::vector<Row> rows(edges.size());
    const int count = int(edges.size());
    auto next = [&](int h, int v) { return rows[h].next[edges[h].j == v]; };
    for (int e = 0; e < count; ++e) {
        const auto& [i, j, d] = edges[e];
        if (i < 0 || i >= j || j >= n) throw std::runtime_error("air edge indices");
        for (int h = stars[i].head; h >= 0; h = next(h, i))
            if (edges[h].j == j) throw std::runtime_error("air duplicate edge");
        I dist = 0;
        for (L x : d) {
            if (x < -2 * Q - 1 || x > 2 * Q + 1) throw std::runtime_error("air displacement");
            dist += sq(x);
        }
        if (dist > sq(2 * Q + 1)) throw std::runtime_error("air stencil");
        Row& row = rows[e];
        if (dist < sq(2 * Q)) {
            const int kind = species[i] == species[j] ? (species[i] == 1 ? 2 : 5) : 4;
            if (!tables[kind]) throw std::runtime_error("air table");
            const L lo = kind == 2 ? 160 : (kind == 4 ? 150 : 145);
            row.inner = 10000 * dist < sq(lo * Q);
            row.r = root(dist);
            const L t = (200 * row.r) % Q;
            const L* p = tables[kind] + 4 * ((200 * row.r) / Q);
            auto rep = cubic(p, t), att = cubic(p + 2, t);
            row.rep = rep.first;
            row.dr = rep.second;
            row.a = att.first;
            row.da = att.second;
        }
        row.next[0] = stars[i].head;
        row.next[1] = stars[j].head;
        for (int v : {i, j}) {
            stars[v].head = e;
            // Both addends < 2^126 before addition.
            stars[v].sum += sq(row.a);
            if (stars[v].sum >= limit) throw std::runtime_error("air star overflow");
        }
    }
    for (int e = 0; e < count; ++e) {
        Row& row = rows[e];
        const I own = sq(row.a);
        row.norm2 = stars[edges[e].i].sum + stars[edges[e].j].sum - own;
        row.s = row.norm2 == own ? row.a : root(row.norm2);
    }
    I energy = 0;  // at most INT_MAX differences of nonnegative signed L values
    for (int e = 0; e < count; ++e) {
        const auto& [i, j, d] = edges[e];
        const Row& row = rows[e];
        const L a = row.a, s = row.s;
        energy += row.rep - (s == a ? a : nearest(sq(a), s));
        if (row.inner && 2 * I(a) > s) bonds.emplace_back(i, j);
        if (!row.r) continue;
        L slope = row.dr;
        if (a) {
            L factor = a == s ? F : nearest(I(a) * F, s);
            bool unequal = false;
            for (int v : {i, j})
                for (int h = stars[v].head; h >= 0; h = next(h, v))
                    if (rows[h].norm2 != row.norm2) { unequal = true; break; }
            if (unequal) {
                I correction = share(a, row);
                for (int v : {i, j})
                    for (int h = stars[v].head; h >= 0; h = next(h, v))
                        if (h != e) correction += share(a, rows[h]);
                factor = narrow(2 * I(factor) - correction);
            }
            slope = narrow(I(row.dr) - (factor == F ? row.da : nearest(I(row.da) * factor, F)));
        }
        for (int k = 0; k < 3; ++k) {
            const L z = nearest(-I(slope) * d[k], row.r << 12);
            kicks[i][k] = narrow(I(kicks[i][k]) + z);
            kicks[j][k] = narrow(I(kicks[j][k]) - z);
        }
    }
    if (saddle) {
        // Each unlike arm has exactly one central O. Enumerate all of
        // its O-O neighbours, independently of the passive bond graph.
        for (int e = 0; e < count; ++e) {
            const Edge& no = edges[e];
            const L r = rows[e].r;
            if (r <= 3 * Q / 2 || r >= 2 * Q || species[no.i] == species[no.j]) continue;
            const int center = species[no.i] == 1 ? no.i : no.j;
            for (int h = stars[center].head; h >= 0; h = next(h, center)) {
                const Edge& oo = edges[h];
                if (species[oo.i] != species[oo.j]) continue;
                // Outside the support rows[h].r defaults to zero, also
                // a possible physical radius. Test the displacement.
                if (sq(oo.d[0]) + sq(oo.d[1]) + sq(oo.d[2]) >= sq(2 * Q)) continue;
                energy += saddle_path(no, r, oo, rows[h].r, kicks);
            }
        }
    }
    std::sort(bonds.begin(), bonds.end());
    return energy;
}
}  // namespace ca
