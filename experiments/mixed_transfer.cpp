// RM-36. Assemble RM-15 law 9 on a periodic graph of any component size.
// Compile as a separate translation unit. No calls to CPython at runtime.
#include "rm15_fit.h"
#include "air_forces.hpp"

namespace {
// Reuse the same probes for an edge's own well, both endpoint stars and
// every conditional O-O well it can affect. d always points from j to i.
struct Stencil9 {
    fit::Arc base, probe[6];

    Stencil9(const ca::Edge& e, int kind, I sq) {
        base.i = e.i;
        base.j = e.j;
        base.k = kind;
        base.d = e.d;
        base.update(sq);
        for (int k = 0; k < 3; ++k) {
            for (int t = 0; t < 2; ++t) {
                auto& p = probe[2*k+t];
                p = base;
                const int step = 2*t-1;
                p.d[k] += step;
                p.update(sq + 2*step*e.d[k] + 1);
            }
        }
    }
};

struct Incident9 {
    int count = 0;
    int ids[4];
    vector<int> extra;
    int operator[](int i) const { return i < 4 ? ids[i] : extra[i-4]; }
    void append(int id) {
        if (count < 4) ids[count] = id;
        else extra.push_back(id);
        ++count;
    }
};

using Pulses = vector<std::array<I, 3>>;

// Typical terms fit in a small model, even for a chain across the periodic
// seam. Preserve global identity when one hydrogen touches both oxygens.
struct Term9 {
    fit::Model m;
    int n = 0, global[5];
    const Stencil9* sources[5];

    Term9() {
        m.transfer = true;
        m.saddle = m.coupled = false;
    }

    int local(int site, const int* sp) {
        for (int i = 0; i < n; ++i)
            if (global[i] == site) return i;
        if (n == 5) return -1;
        global[n] = site;
        m.sp[n] = sp[site];
        return n++;
    }

    bool add(const Stencil9& s, const int* sp) {
        int i = local(s.base.i, sp), j = local(s.base.j, sp);
        if (i < 0 || j < 0 || m.size[i] == 4 || m.size[j] == 4 || m.count == 5) return false;
        int f = m.count++;
        sources[f] = &s;
        m.a[f] = s.base;
        m.a[f].i = i;
        m.a[f].j = j;
        m.adj[i][m.size[i]++] = m.adj[j][m.size[j]++] = f;
        return true;
    }

    // star(i,f) counts every pair and triple centred on i containing f.
    // Assign each such term to its last arm for energy, but to each of
    // its varied arms for the discrete gradient.
    I star_energy() {
        I sum = 0;
        const int degree = m.size[0];
        for (; m.size[0] >= 2; --m.size[0])
            sum += m.star(0, m.adj[0][m.size[0]-1]);
        m.size[0] = degree;
        return sum;
    }

    template<bool oxygen>
    void gradient(Pulses& delta) {
        for (int f = 0; f < m.count; ++f) {
            auto& a = m.a[f];
            const auto& s = *sources[f];
            const fit::Arc original = a;
            auto value = [&](int probe) {
                a = s.probe[probe];
                a.i = original.i;
                a.j = original.j;
                if constexpr (oxygen) return m.oxygen(m.a[0]);
                else return m.star(0, f);
            };
            for (int k = 0; k < 3; ++k) {
                I j = value(2*k);
                j -= value(2*k+1);
                delta[s.base.i][k] += j;
                delta[s.base.j][k] -= j;
            }
            a = original;
        }
    }
};

// A hydrogen center has only pairwise star terms. Direct evaluation
// avoids constructing a five-site model for every pair in a dense star.
// Equal-kind arms give round_even(5*x*y/2^133), x,y in [0,2^96].
// Split 5*x and y at 64 bits. The middle sum is <2^101, high <2^68.
inline I equal_h(I x,I y) {
    using D = unsigned __int128;
    using U64 = uint64_t;
    D a = D(x)*5, b = D(y);
    D lo = D(U64(a))*U64(b);
    D mid = (a>>64)*U64(b) + U64(a)*(b>>64) + (lo>>64);
    D hi = (a>>64)*(b>>64) + (mid>>64);
    I q = I(hi>>5);
    auto r = U64(hi)&31;
    return q + (r>16 || (r==16 && (U64(lo) || U64(mid) || (q&1))));
}

void hydrogen_star(const Incident9& adj,const vector<Stencil9>& graph,I& total,Pulses& delta) {
    for(int u=0;u<adj.count;++u) for(int v=0;v<u;++v) {
        const auto& a=graph[adj[u]];
        const auto& b=graph[adj[v]];
        bool mixed=a.base.k!=b.base.k;
        auto term=[&](I x,I y) {
            if(!mixed) return equal_h(x,y);
            return fit::quick_star(x,y,4800*fit::F) +
                   (a.base.k ? fit::quick_mixed(y,x) : fit::quick_mixed(x,y));
        };
        I x=a.base.row.w, y=b.base.row.w;
        total+=term(x,y);
        for(int k=0;k<3;++k) {
            I p=term(a.probe[2*k].row.w,y)-term(a.probe[2*k+1].row.w,y);
            I q=term(x,b.probe[2*k].row.w)-term(x,b.probe[2*k+1].row.w);
            delta[a.base.i][k]+=p;
            delta[a.base.j][k]-=p;
            delta[b.base.i][k]+=q;
            delta[b.base.j][k]-=q;
        }
    }
}

// Larger stars are sums of the same individually rounded two- and
// three-arm terms. Feed each two-arm star to the unmodified fast model.
void crowded_star(int i, const int* sp, const Incident9& a,
                  const vector<Stencil9>& graph, I& total, Pulses& delta) {
    static const Z den = 1000*cube/U;
    for (int p = 0; p < a.count; ++p) for (int q = 0; q < p; ++q) {
        const auto& x = graph[a[p]];
        const auto& y = graph[a[q]];
        if (sp[i] && x.base.k != y.base.k) continue;
        Term9 pair;
        pair.local(i, sp);
        need(pair.add(x, sp) && pair.add(y, sp));
        total += pair.star_energy();
        pair.gradient<false>(delta);
        if (!sp[i] || x.base.k != 1) continue;
        for (int r = 0; r < q; ++r) {
            const auto& z = graph[a[r]];
            if (z.base.k != 1) continue;
            const Stencil9* arms[] = {&x, &y, &z};
            const Z xy = 6500*wide(x.base.row.w)*wide(y.base.row.w);
            total += fit::round_z(xy*wide(z.base.row.w), den);
            for (int f = 0; f < 3; ++f) {
                const auto& varied = *arms[f];
                const Z fixed = 6500*wide(arms[(f+1)%3]->base.row.w)*wide(arms[(f+2)%3]->base.row.w);
                for (int k = 0; k < 3; ++k) {
                    I pulse = fit::round_z(fixed*wide(varied.probe[2*k].row.w), den)
                            - fit::round_z(fixed*wide(varied.probe[2*k+1].row.w), den);
                    delta[varied.base.i][k] += pulse;
                    delta[varied.base.j][k] -= pulse;
                }
            }
        }
    }
}

// Rare O-O terms with more arms than fit::Model supports. Follow
// _Stencil8.choices: multiply all occupancy factors before rounding once,
// preserving a zero-contact arm when it enters the finite-difference halo.
struct Option9 { int h; Z weight; V arm; I angle; };
using Side9 = vector<const Stencil9*>;

I oxygen9(const Stencil9& oo, const Side9 (&sides)[2], const Stencil9* varied, int probe) {
    auto read = [&](const Stencil9& s) -> const fit::Arc& {
        return &s == varied ? s.probe[probe] : s.base;
    };
    const auto& e = read(oo);
    if (!e.row.w) return fit::units(e.row.val);
    auto choices = [&](int side) {
        vector<const fit::Arc*> arms;
        for (auto s : sides[side]) if (read(*s).row.w) arms.push_back(&read(*s));
        vector<Option9> options;
        const int o = side ? e.j : e.i;
        if (arms.empty()) {
            options.push_back({-1, S, {}, 0});
            return options;
        }
        const Z den = Z(1) << (96*(arms.size()-1));
        arms.push_back(nullptr);
        for (auto chosen : arms) {
            Z prod = 1;
            for (auto v : arms) if (v) prod *= wide(chosen == v ? v->row.w : fit::F-v->row.w);
            if (prod == 0) continue;
            Z weight = nearest(prod, den);
            if (!chosen) options.push_back({-1, weight, {}, 0});
            else {
                V arm = chosen->arm(o);
                int h = chosen->i == o ? chosen->j : chosen->i;
                options.push_back({h, weight, arm, fit::bend(arm, e.arm(o))});
            }
        }
        return options;
    };
    auto left = choices(0), right = choices(1);
    const I core = e.row.val + fit::round_div(5117*e.row.w, 1000);
    Z sum = signed_z(core)*S*S;
    for (const auto& u : left) for (const auto& v : right) {
        if (u.h == v.h) {
            if (u.h < 0) sum += u.weight*v.weight*signed_z(e.row.val-core);
            continue;
        }
        bool both = u.h >= 0 && v.h >= 0;
        auto w = fit::well(both ? 4 : 3, e.r, e.t);
        I angle = u.angle + v.angle;
        if (both) angle += fit::twist(u.arm, v.arm, e.arm(e.i));
        sum += u.weight*v.weight*signed_z(w.val-core+fit::fused(w.w, angle));
    }
    return fit::round_z(sum, cube/U);
}

void crowded_oxygen(const Stencil9& oo, const vector<Incident9>& adj,
                    const vector<Stencil9>& graph, I& total, Pulses& delta) {
    Side9 sides[2];
    for (int side = 0; side < 2; ++side) {
        const auto& a = adj[side ? oo.base.j : oo.base.i];
        for (int h = 0; h < a.count; ++h) {
            const auto& arm = graph[a[h]];
            if (arm.base.k == 1) sides[side].push_back(&arm);
        }
    }
    total += oxygen9(oo, sides, nullptr, 0);
    auto vary = [&](const Stencil9* s) {
        for (int k = 0; k < 3; ++k) {
            I pulse = oxygen9(oo, sides, s, 2*k) - oxygen9(oo, sides, s, 2*k+1);
            delta[s->base.i][k] += pulse;
            delta[s->base.j][k] -= pulse;
        }
    };
    vary(&oo);
    for (const auto& side : sides) for (auto s : side) vary(s);
}
} // namespace

// False requests a Python evaluation with the original inputs unchanged.
// All caller-supplied edges have distinct canonical indices and minimum
// image displacements. Output units are 2^-59 eV and the usual half-kick.
bool transfer9(int n, const int* sp, const std::vector<ca::Edge>& edges,
               ca::Vec* kicks, __int128_t& energy) {
    if (n < 0 || (n && (!sp || !kicks)) || edges.size() > INT_MAX) return false;
    vector<Incident9> adj(n);
    vector<Stencil9> graph;
    graph.reserve(edges.size());
    for (const auto& e : edges) {
        if (e.i < 0 || e.i >= e.j || e.j >= n) return false;
        if (sp[e.i] > 1 || sp[e.j] > 1) continue;
        if (sp[e.i] < 0 || sp[e.j] < 0) return false;
        for (auto x : e.d) if (x < -3*Q || x > 3*Q) return false;
        int kind = sp[e.i] + sp[e.j];
        I sq = square(e.d), c = fit::cutoff[kind]*Q + 100;
        if (10000*sq > c*c) continue;
        for (int i : {e.i, e.j}) {
            auto& a = adj[i];
            // Arithmetic guard only. At most 2^32 incidences times 2^24
            // triples/incident edge, each below 2^63 in magnitude.
            if (a.count == 4096) return false;
            a.append(int(graph.size()));
        }
        graph.emplace_back(e, kind, sq);
    }

    Pulses delta(n);
    I total = 0;
    for (const auto& s : graph) {
        const auto& e = s.base;
        if (e.k == 2 && (adj[e.i].count > 1 || adj[e.j].count > 1)) {
            Term9 term;
            if (!term.add(s, sp)) return false;
            bool crowded = false;
            for (int o : {e.i, e.j}) {
                const auto& a = adj[o];
                int arms = 0;
                for (int h = 0; h < a.count; ++h) {
                    const auto& arm = graph[a[h]];
                    if (arm.base.k == 1 && (++arms > 2 || !term.add(arm, sp))) {
                        crowded = true;
                        break;
                    }
                }
                if (crowded) break;
            }
            if (crowded) {
                crowded_oxygen(s, adj, graph, total, delta);
                continue;
            }
            if (term.m.count > 1) {
                total += term.m.oxygen(term.m.a[0]);
                term.gradient<true>(delta);
                continue;
            }
        }
        total += fit::units(e.row.val);
        for (int k = 0; k < 3; ++k) {
            I j = fit::units(s.probe[2*k].row.val) - fit::units(s.probe[2*k+1].row.val);
            delta[e.i][k] += j;
            delta[e.j][k] -= j;
        }
    }
    for (int i = 0; i < n; ++i) {
        const auto& a = adj[i];
        if (a.count < 2) continue;
        if (!sp[i]) {
            hydrogen_star(a, graph, total, delta);
            continue;
        }
        if (a.count > 4) {
            crowded_star(i, sp, a, graph, total, delta);
            continue;
        }
        if (sp[i] && a.count == 2 && graph[a.ids[0]].base.k != graph[a.ids[1]].base.k) continue;
        Term9 term;
        term.local(i, sp);
        for (int h = 0; h < a.count; ++h)
            if (!term.add(graph[a.ids[h]], sp)) return false;
        total += term.star_energy();
        term.gradient<false>(delta);
    }
    // Pair terms <2^80, star terms <2^63, with bounded degree as above.
    // Guard the final addition to the caller's independent ledger.
    I result;
    if (__builtin_add_overflow(energy, total, &result)) return false;
    for (int i = 0; i < n; ++i) for (int k = 0; k < 3; ++k) {
        delta[i][k] += kicks[i][k];
        if (delta[i][k] < LONG_MIN || delta[i][k] > LONG_MAX) return false;
    }
    energy = result;
    for (int i = 0; i < n; ++i) for (int k = 0; k < 3; ++k)
        kicks[i][k] = long(delta[i][k]);
    return true;
}
