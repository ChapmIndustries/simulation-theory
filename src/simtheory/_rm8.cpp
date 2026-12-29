// Optional CPython accelerator for the certified path in ReactiveMD v0.6.
// No floating point. GMP shifts of negative values round toward minus infinity.
// The Python caller supplies the v0.2 knots, local edge list and schedule.
#define PY_SSIZE_T_CLEAN
#include <Python.h>
#include <gmpxx.h>
#include <algorithm>
#include <array>
#include <climits>
#include <numeric>
#include <stdexcept>
#include <vector>

namespace {
using Z = mpz_class;
using I = __int128;
using V = std::array<long, 3>;
using W = std::array<Z, 3>;
using std::vector;
static_assert(sizeof(long) == 8, "LP64 required");
constexpr long Q = 1L << 32, M[] = {1032, 16383};
constexpr long B = std::lcm(M[0], M[1]), C = 1024 * B;
constexpr long lo[] = {110, 130, 160}, hi[] = {170, 180, 200};
const Z S = Z(1) << 96, U = Z(1) << 59, cube = S*S*S;
const Z R2 = (Z(96966)*Q)*(Z(96966)*Q) / 100000 / 100000;
const Z angle_den = 200 * cube * S;
const Z angle_bias = 25038 * S / 100000;

void need(bool ok) {
    if (!ok) throw std::invalid_argument("RM8 native invariant or input");
}
Py_ssize_t length(PyObject* a) {
    need(PyTuple_CheckExact(a));
    return PyTuple_GET_SIZE(a);
}
PyObject* item(PyObject* a, Py_ssize_t i) {
    need(i >= 0 && i < length(a));
    return PyTuple_GET_ITEM(a, i);
}
long number(PyObject* a) {
    need(PyLong_CheckExact(a));
    long n = PyLong_AsLong(a);
    need(!PyErr_Occurred());
    return n;
}
V triple(PyObject* a) {
    need(length(a) == 3);
    return {number(item(a,0)), number(item(a,1)), number(item(a,2))};
}
Z big(PyObject* a) {
    need(PyLong_CheckExact(a));
    PyObject* s = PyObject_Str(a);
    if (!s) throw std::bad_alloc();
    Z z;
    const char* p = PyUnicode_AsUTF8(s);
    bool ok = p && mpz_set_str(z.get_mpz_t(), p, 10) == 0;
    Py_DECREF(s);
    need(ok);
    return z;
}
Z wide(I n) {
    need(n >= 0);
    Z z = static_cast<unsigned long>(n >> 64);
    z <<= 64;
    z += static_cast<unsigned long>(n);
    return z;
}
I square(const V& v) {
    return I(v[0])*v[0] + I(v[1])*v[1] + I(v[2])*v[2];
}
long checked(const Z& v) {
    need(v.fits_slong_p());
    return v.get_si();
}
long drift(long r, long denom) {
    long q = r/denom, d = 2*(r%denom);
    if (std::abs(d) > denom || (std::abs(d) == denom && q%2))
        q += (r > 0 ? 1 : -1);
    return q;
}
Z nearest(const Z& x, const Z& m) {
    Z q, r;
    mpz_fdiv_qr(q.get_mpz_t(), r.get_mpz_t(), x.get_mpz_t(), m.get_mpz_t());
    r <<= 1;
    if (r > m || (r == m && mpz_odd_p(q.get_mpz_t()))) ++q;
    return q;
}
const Z pair_den = S/U;
Z pair_round(const Z& v) {
    Z q = v >> 37;
    // S/U = 2^37. Its positive remainder uses only the low 37 bits.
    unsigned long r = mpz_fdiv_ui(v.get_mpz_t(), pair_den.get_ui());
    if (r > (1UL<<36) || (r == (1UL<<36) && mpz_odd_p(q.get_mpz_t()))) ++q;
    return q;
}

struct Poly {
    Z y, dy, a, b;
    Poly(const Z& v, const Z& d, const Z& w, const Z& e)
        : y(v), dy(d), a(2*(v-w)+d+e), b(3*(w-v)-2*d-e) {}
    Z at(const Z& t) const {
        return y + (((dy + (((b + ((a*t)>>96))*t)>>96))*t)>>96);
    }
};
struct Knot { Poly v, a; };
using Tables = std::array<vector<Knot>,3>;
const Tables& knots(PyObject* obj) {
    // GIL held. Keep a strong reference to the immutable tuple used as key.
    static PyObject* key = nullptr;
    static Tables data;
    if (key == obj) return data;
    Tables fresh;
    need(length(obj) == 3);
    for (int k=0; k<3; ++k) {
        auto rows = item(obj,k);
        need(length(rows) == 2*hi[k]+1);
        std::array<Z,4> last;
        for (int i=0; i<=2*hi[k]; ++i) {
            auto row = item(rows,i);
            std::array<Z,4> r;
            for (int a=0; a<4; ++a) r[a] = big(item(row,a));
            if (i) fresh[k].push_back({
                Poly(last[0],last[1],r[0],r[1]), Poly(last[2],last[3],r[2],r[3])});
            last = std::move(r);
        }
    }
    data = std::move(fresh);
    Py_INCREF(obj);
    Py_XDECREF(key);
    key = obj;
    return data;
}
Z taper(const Z& r, long a, long b) {
    if (r <= a*S) return S;
    if (r >= b*S) return 0;
    Z t = (r-a*S)/(b-a);
    return S - ((t*t*t*((Z(10)<<192)-((15*t)<<96)+6*t*t))>>384);
}
struct Row { Z v, a, w, onset; };
Row radial(const Tables& t, int k, I sq) {
    Z r = wide(sq) << 128;
    mpz_sqrt(r.get_mpz_t(), r.get_mpz_t());
    r *= 100;
    if (r >= hi[k]*S) return {};
    Z w = taper(r,lo[k],hi[k]);
    Z idx = r >> 95;
    Z x = (r<<1) - (idx<<96);
    const auto& knot = t[k][idx.get_ui()];
    Row out{knot.v.at(x), knot.a.at(x), w, 0};
    if (w != S) {
        out.v = (out.v*w)>>96;
        out.a = (out.a*w)>>96;
    }
    if (k == 0 && r > 100*S) out.onset = S - taper(r,100,135);
    return out;
}
Z order(const Z& x) {
    if (x <= 0) return S;
    Z ramp;
    if (x < (S>>2)) ramp = (2*x*x)>>96;
    else ramp = x - (S>>3);
    Z z = cube / (S + ((22859298*ramp)>>24));
    mpz_sqrt(z.get_mpz_t(),z.get_mpz_t());
    return z;
}

struct Atom {
    int el;
    V x, r, sum{}, d{};
    W j{};
    bool fine;
    vector<int> inc;
};
struct Link {
    int i,j;
    int other(int u) const { return u == i ? j : i; }
};
struct Edge : Link {
    int kind;
    V d;
    I sq;
    Row row;
    // (oxygen id, left OH edge, right OH edge) and reverse dependencies
    vector<std::array<int,3>> triangle;
    vector<int> screened;
    Z v,a,w;
};
struct Force {
    vector<Atom>& atoms;
    const Tables& table;
    vector<Edge> edges;
    Z energy;
    Force(vector<Atom>& atoms_, const Tables& tbl, const vector<Link>& candidates, long box)
        : atoms(atoms_), table(tbl) {
        for (auto& u: atoms) if (u.fine) {
            u.j = {};
            u.inc.clear();
        }
        edges.reserve(candidates.size());
        for (auto [i,j]: candidates) {
            V d;
            for (int a=0; a<3; ++a) {
                long z = atoms[i].x[a] - atoms[j].x[a];
                if (z >= box/2) z -= box;
                else if (z < -box/2) z += box;
                d[a] = z;
            }
            int k = atoms[i].el + atoms[j].el;
            I sq = square(d), reach = hi[k]*Q+100;
            if (sq > reach*reach/10000) continue;
            int id = int(edges.size());
            edges.push_back({{i,j},k,d,sq,radial(table,k,sq),{},{},{},{},{}});
            atoms[i].inc.push_back(id);
            atoms[j].inc.push_back(id);
        }
        for (int m=0; m<int(edges.size()); ++m) {
            Edge& e = edges[m];
            if (e.kind != 0) continue;
            for (int l: atoms[e.i].inc) if (edges[l].kind == 1) {
                int o = edges[l].other(e.i);
                for (int r: atoms[e.j].inc) if (edges[r].other(e.j) == o) {
                    e.triangle.push_back({o,l,r});
                    edges[l].screened.push_back(m);
                    edges[r].screened.push_back(m);
                }
            }
            std::sort(e.triangle.begin(),e.triangle.end());
        }
        for (auto& e: edges) effective(e);
        for (int m=0; m<int(edges.size()); ++m) {
            auto& e = edges[m];
            energy += pair(e);
            if (e.kind == 1) energy += angles(m,true);
        }
        for (int m=0; m<int(edges.size()); ++m) kick(m);
    }
    void effective(Edge& e) {
        auto& t = e.row;
        e.v = t.v; e.a = t.a; e.w = t.w;
        if (e.kind == 2) e.w <<= 1;
        if (!e.triangle.empty() && t.onset != 0) {
            Z mask = S;
            for (auto [o,l,r]: e.triangle)
                mask = (mask * (S - ((edges[l].row.w*edges[r].row.w)>>96)))>>96;
            Z f = S - ((t.onset*(S-mask))>>96);
            e.v = (e.v*f)>>96;
            e.a = (e.a*f)>>96;
            e.w = (e.w*f)>>96;
        }
    }
    Z coord(int i, const Edge& self) const {
        Z c = -atoms[i].el*S;
        for (int k: atoms[i].inc) if (&edges[k] != &self) c += edges[k].w;
        return c;
    }
    Z pair(const Edge& e) const {
        if (atoms[e.i].inc.size()==1 && atoms[e.j].inc.size()==1)
            return pair_round(e.v - e.a);
        Z b = (order(coord(e.i,e))*order(coord(e.j,e)))>>96;
        return pair_round(e.v - ((e.a*b)>>96));
    }
    Z angles(int m, bool once) const {
        const Edge& e = edges[m];
        int o = atoms[e.i].el ? e.i : e.j;
        Z total;
        for (int k: atoms[o].inc) {
            const Edge& f = edges[k];
            if (k==m || (once && k<m) || f.kind!=1) continue;
            Z dot = 0;
            for (int a=0; a<3; ++a) dot += Z(e.d[a])*f.d[a];
            if ((e.i==o) != (f.i==o)) dot = -dot;
            Z c, n = 4*R2*dot*S, d = (wide(e.sq)+R2)*(wide(f.sq)+R2);
            mpz_fdiv_q(c.get_mpz_t(),n.get_mpz_t(),d.get_mpz_t());
            c += angle_bias;
            total += nearest(437*e.row.w*f.row.w*c*c*U,angle_den);
        }
        return total;
    }
    void kick(int m) {
        Edge& e = edges[m];
        auto touch = [&](int id, vector<int>& ids) {
            for (int i: {edges[id].i,edges[id].j})
                ids.insert(ids.end(),atoms[i].inc.begin(),atoms[i].inc.end());
        };
        vector<int> ids;
        touch(m,ids);
        for (int id: e.screened) touch(id,ids);
        std::sort(ids.begin(),ids.end());
        ids.erase(std::unique(ids.begin(),ids.end()),ids.end());
        // All terms not incident to a changed effective weight cancel.
        const V d = e.d;
        const I sq = e.sq;
        Row old = std::move(e.row);
        auto sample = [&](int a, int sign) -> Z {
            e.d = d;
            e.d[a] += sign;
            e.sq = sq + 2*sign*d[a] + 1;
            e.row = radial(table,e.kind,e.sq);
            effective(e);
            for (int id: e.screened) effective(edges[id]);
            Z value;
            for (int id: ids) value += pair(edges[id]);
            if (e.kind == 1) value += angles(m,false);
            return value;
        };
        for (int a=0; a<3; ++a) if (d[a] || e.kind==1) {
            Z diff = sample(a,-1);
            diff -= sample(a,1);
            atoms[e.i].j[a] += diff;
            atoms[e.j].j[a] -= diff;
        }
        e.d = d; e.sq = sq;
        e.row = std::move(old);
        effective(e);
        for (int id: e.screened) effective(edges[id]);
    }
};

PyObject* pyz(const Z& v) {
    return PyLong_FromString(v.get_str().data(), nullptr, 10);
}
template<typename F> PyObject* pack(size_t n, F fn) {
    auto t = PyTuple_New(n);
    if (!t) return nullptr;
    for (size_t i=0; i<n; ++i) {
        auto v = fn(i);
        if (!v) { Py_DECREF(t); return nullptr; }
        PyTuple_SET_ITEM(t,i,v);
    }
    return t;
}
PyObject* evolve(PyObject*, PyObject* args) try {
    PyObject *sp,*x,*r,*counts,*pairs,*tbl;
    long box;
    if (!PyArg_ParseTuple(args,"lOOOOOO",&box,&sp,&x,&r,&counts,&pairs,&tbl)) return nullptr;
    need(box >= 7*Q && !(box%2));
    const Tables& t = knots(tbl);
    auto n = length(sp);
    need(n<=INT_MAX && length(pairs)<=INT_MAX && length(x)==n && length(r)==n && length(counts)==n);
    vector<Atom> atoms(n);
    vector<int> active;
    Z constant;
    W momentum{};
    for (int i=0; i<n; ++i) {
        auto& u = atoms[i];
        long e = number(item(sp,i)), c = number(item(counts,i));
        need((e==0 || e==1) && (c==1 || c==8));
        u.el = int(e);
        u.x = triple(item(x,i));
        u.r = triple(item(r,i));
        u.fine = c==8;
        for (auto p: u.x) need(p>=0 && p<box);
        if (u.fine) {
            active.push_back(i);
            for (int a=0; a<3; ++a) momentum[a] += u.r[a];
        } else {
            for (int a=0; a<3; ++a) {
                u.sum[a] = 8*drift(u.r[a],128*M[e]);
                u.x[a] = long((I(u.x[a])+u.sum[a]+box)%box);
                constant += (B/M[e])*Z(u.r[a])*u.r[a];
            }
            need(square(u.sum)<=I(Q/8)*(Q/8));
        }
    }
    vector<Link> links;
    for (int m=0; m<length(pairs); ++m) {
        auto pair = item(pairs,m);
        long i = number(item(pair,0)), j = number(item(pair,1));
        need(i>=0 && i<j && j<n && atoms[i].fine && atoms[j].fine);
        links.push_back({int(i),int(j)});
    }
    std::array<Z,9> energies;
    std::array<Z,8> bounds;
    vector<W> old(n);
    Z previous;
    for (int k=0; k<=8; ++k) {
        Force f(atoms,t,links,box);
        Z a = constant + C*f.energy;
        Z delta = f.energy - previous, work, norm, resid = 4*delta;
        W now{};
        for (int i: active) {
            auto& u = atoms[i];
            long weight = B/M[u.el];
            for (int h=0; h<3; ++h) {
                long p = u.r[h];
                now[h] += p;
                a += weight*Z(p)*(Z(p)+2*u.j[h]);
                if (k) {
                    Z both = old[i][h] + u.j[h];
                    work += weight*Z(p)*both;
                    resid += u.d[h]*both;
                    norm += abs(both);
                }
            }
        }
        need(now == momentum);
        energies[k] = a;
        if (k) {
            Z change = a-energies[k-1];
            bounds[k-1] = 2*abs(resid)+norm;
            need(change==C*delta+2*work && 8*abs(change)<=C*bounds[k-1]);
        }
        if (k==8) break;
        previous = f.energy;
        for (int i: active) {
            auto& u = atoms[i];
            for (int h=0; h<3; ++h) {
                u.r[h] = checked(u.r[h]+2*u.j[h]);
                u.d[h] = drift(u.r[h],128*M[u.el]);
                u.sum[h] += u.d[h];
                u.x[h] = long((I(u.x[h])+u.d[h]+box)%box);
            }
            need(square(u.d) <= I(Q)*Q);
            // Do not evaluate the cached list outside its proof radius.
            if (square(u.sum)>I(Q/8)*(Q/8)) Py_RETURN_NONE;
            old[i].swap(u.j);
        }
    }
    return pack(4,[&](size_t k) {
        if (k==2) return pack(9,[&](size_t i){return pyz(energies[i]);});
        if (k==3) return pack(8,[&](size_t i){return pyz(bounds[i]);});
        return pack(n,[&](size_t i) {
            auto& v = k==0 ? atoms[i].x : atoms[i].r;
            return Py_BuildValue("(lll)",v[0],v[1],v[2]);
        });
    });
} catch (const std::bad_alloc&) {
    return PyErr_NoMemory();
} catch (const std::exception& e) {
    if (!PyErr_Occurred()) PyErr_SetString(PyExc_ValueError,e.what());
    return nullptr;
}
PyMethodDef methods[] = {
    {"evolve",evolve,METH_VARARGS,"Internal RM8 certificate path, or None for a neighborhood rebuild."},
    {nullptr,nullptr,0,nullptr}
};
PyModuleDef mod = {PyModuleDef_HEAD_INIT,"_rm8",nullptr,-1,methods,nullptr,nullptr,nullptr,nullptr};
} // namespace
PyMODINIT_FUNC PyInit__rm8() { return PyModule_Create(&mod); }
