// Optional RM-18 experiment accelerator. Exact PEROXIDE stencil only.
// The Python driver still schedules, advances, admits and commits the blocks.
#include "../src/simtheory/_rm8.cpp"
#include "rm18_extra.h"

namespace {
constexpr long box18 = 24 * Q;

PyObject* eval18(PyObject*, PyObject* args) try {
    need(length(args) == 5 && number(item(args, 0)) == box18);
    PyObject *sp = item(args, 1), *x = item(args, 2);
    const auto n = length(sp);
    need(n <= 384 && n == length(x));
    vector<Atom> atoms(n);
    vector<Link> nearby;
    // 11 periodic bins per dimension. Width 24/11 A exceeds 2 A plus
    // the integer stencil margin. Each i<j pair is visited exactly once.
    int heads[1331], back[384];
    std::fill_n(heads, 1331, -1);
    for (int j = 0; j < n; ++j) {
        const long el = number(item(sp, j));
        need(el == 0 || el == 1);
        auto& a = atoms[j];
        a.el = int(el);
        a.fine = true;
        a.x = triple(item(x, j));
        for (long z : a.x) need(0 <= z && z < box18);
        int u = int(11*a.x[0]/box18), v = int(11*a.x[1]/box18), w = int(11*a.x[2]/box18);
        for (int l = 10; l <= 12; ++l)
            for (int m = 10; m <= 12; ++m)
                for (int h = 10; h <= 12; ++h) {
                    int c = ((u+l)%11)*121 + ((v+m)%11)*11 + (w+h)%11;
                    for (int i = heads[c]; i >= 0; i = back[i]) nearby.push_back({i,j});
                }
        int key = u*121 + v*11 + w;
        back[j] = heads[key];
        heads[key] = j;
    }
    Force f(atoms, knots(item(args, 3)), nearby, box18);
    extra18(f, item(args, 4));
    vector<std::pair<int, int>> bonds;
    for (const Edge& e : f.edges) {
        I cut = lo[e.kind]*Q;
        if (10000*e.sq < cut*cut) {
            Z strength = (order(f.coord(e.i,e))*order(f.coord(e.j,e))) >> 96;
            if (strength > (S >> 1)) bonds.emplace_back(e.i,e.j);
        }
    }
    std::sort(bonds.begin(), bonds.end());
    W total{};
    for (const auto& a : atoms) for (int h = 0; h < 3; ++h) total[h] += a.j[h];
    need(total == W{});
    return pack(3, [&](size_t field) {
        if (!field) return pyz(f.energy);
        if (field == 1) return pack(atoms.size(), [&](size_t i) {
            const auto& j = atoms[i].j;
            if (j[0].fits_slong_p() && j[1].fits_slong_p() && j[2].fits_slong_p())
                return Py_BuildValue("(lll)", j[0].get_si(), j[1].get_si(), j[2].get_si());
            return pack(3, [&](size_t h){ return pyz(j[h]); });
        });
        return pack(bonds.size(), [&](size_t i) {
            return Py_BuildValue("(ii)", bonds[i].first, bonds[i].second);
        });
    });
} catch (const std::exception& e) {
    if (!PyErr_Occurred()) PyErr_SetString(PyExc_ValueError, e.what());
    return nullptr;
}

PyMethodDef methods18[] = {
    {"evaluate", eval18, METH_VARARGS, "Integer evaluation for the RM-18 box."},
    {nullptr, nullptr, 0, nullptr}
};
PyModuleDef module18 = {
    PyModuleDef_HEAD_INIT, "_rm18", nullptr, -1, methods18, nullptr, nullptr, nullptr, nullptr
};
}
PyMODINIT_FUNC PyInit__rm18() { return PyModule_Create(&module18); }
