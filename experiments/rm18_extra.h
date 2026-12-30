// Include after _rm8.cpp. Exact integer corrections for PEROXIDE only.
// Mirrors reactive_water5.star_energy and reactive_md.coordination._extra.
// Work on independent outward edges. A perturbation changes only that
// edge's geometry and unscreened radial row, including at zero occupancy.
#pragma once

namespace {
namespace detail18 {
struct Arm {
    int id, el;
    V v;
    Row row;
};
using Side = vector<Arm>;

Z dot(const V& a, const V& b) {
    I d = I(a[0])*b[0] + I(a[1])*b[1] + I(a[2])*b[2];
    if (d < 0) return -wide(-d);
    return wide(d);
}
Z root(const Z& x) {
    Z y;
    mpz_sqrt(y.get_mpz_t(), x.get_mpz_t());
    return y;
}
Z cosine(const V& a, const V& b, const Z& radius_sq) {
    Z num = 4*radius_sq*dot(a,b)*S;
    Z den = (wide(square(a))+radius_sq)*(wide(square(b))+radius_sq);
    Z out;
    mpz_fdiv_q(out.get_mpz_t(), num.get_mpz_t(), den.get_mpz_t());
    return out;
}
Z stretch(const V& a) {
    static const Z r = nearest(95785*S,100000);
    Z dr = root(wide(square(a)) << 128) - r;
    return nearest(dr*36*S*S,36*S*S+625*dr*dr);
}

struct Water {
    Z r, c, sine, constant, slope, stiffness, k12, ktt, krt;
    explicit Water(PyObject* values) {
        need(length(values)==11);
        auto get = [&](int i) { return big(item(values,i)); };
        r = get(0);
        c = get(1);
        sine = get(2);
        need(r>0 && sine>0);
        constant = (-get(3)-2*get(8))*2*S*S;
        slope = 2*get(9)*S;
        stiffness = get(4)-get(10);
        k12 = get(5);
        ktt = get(6);
        krt = get(7);
    }
    Z pair(const Arm& a, const Arm& b, const Z& rest) const {
        Z x = stretch(a.v), y = stretch(b.v);
        Z z = nearest((c-cosine(a.v,b.v,r))*S,sine);
        Z g = constant - slope*(x+y) + stiffness*(x*x+y*y) + 2*k12*x*y
            + ktt*z*z + 2*krt*(x+y)*z;
        Z weight = a.row.w*b.row.w*U;
        Z e = cosine(a.v,b.v,R2)+angle_bias;
        Z old = nearest(437*weight*e*e,angle_den);
        return nearest(g*weight*rest,2*cube*cube) - nearest(old*rest,S);
    }
    Z energy(const Side& star) const {
        Z total;
        for (const Arm& a: star) if (!a.el && a.row.w!=0) {
            for (const Arm& b: star) if (a.id<b.id && !b.el && b.row.w!=0) {
                Z rest = S;
                for (const Arm& other: star)
                    if (other.id!=a.id && other.id!=b.id)
                        rest = (rest*(S-other.row.w)) >> 96;
                if (rest!=0) total += pair(a,b,rest);
            }
        }
        return total;
    }
};

Z morse(const V& u, long radius, long depth, long alpha) {
    Z dr = root(wide(square(u))<<128)-nearest(radius*S,10000);
    Z g = S-nearest(alpha*dr,102400);
    for (int n=0; n<10; ++n) g = (g*g)>>96;
    return nearest(depth*g*(g-2*S),1000*S);
}
Z bare(const Row& r, const Z& q) {
    return nearest((r.v-((r.a*q)>>96))*S,r.w);
}
Z bend(const V& u, const V& axis, long target) {
    static const Z floor2 = Z(Q/4)*(Q/4);
    Z d = root(std::max(wide(square(u)),floor2)*std::max(wide(square(axis)),floor2));
    Z error = nearest(dot(u,axis)*S,d)-nearest(target*S,1000000000);
    return nearest(2*error*error,S);
}
Z twist(const V& u, const V& v, const V& axis) {
    static const Z floor4 = Z(Q/4)*(Q/4)*(Q/4)*(Q/4);
    Z d = wide(square(axis)), a = dot(u,axis), b = dot(v,axis);
    Z x = wide(square(u))*d-a*a, y = wide(square(v))*d-b*b;
    Z length = root(std::max(x,floor4)*std::max(y,floor4));
    Z err = nearest((dot(u,v)*d-a*b)*S,length)-nearest(-401947777*S,1000000000);
    return nearest(err*err,10*S);
}

struct Choice { const Arm* arm; Z weight; };
vector<Choice> choices(const Side& side) {
    vector<Choice> result;
    auto add = [&](const Arm* selected) {
        Z w = S;
        for (const Arm& a: side) {
            if (&a==selected) w = (w*a.row.w)>>96;
            else w = (w*(S-a.row.w))>>96;
            if (w==0) return;
        }
        result.push_back({selected,w});
    };
    add(nullptr);
    for (const Arm& a: side) if (!a.el && a.row.w!=0) add(&a);
    return result;
}
Z bond(const Arm& axis, const Side& left, const Side& right) {
    if (axis.row.w==0) return 0;
    const V& d = axis.v;
    V rev{-d[0],-d[1],-d[2]};
    Z q = order(2*axis.row.w-S), total;
    auto lhs = choices(left), rhs = choices(right);
    for (const auto& x: lhs) for (const auto& y: rhs) {
        const Arm *u = x.arm, *v = y.arm;
        if ((!u && !v) || (u && v && u->id==v->id)) continue;
        bool both = u && v;
        Z corr = morse(d,both?14518:13310,both?2403:2959,255)-bare(axis.row,S);
        auto add = [&](const Arm& arm, const V& along) {
            corr += morse(arm.v,both?9620:9710,4621,230)-bare(arm.row,q)
                + bend(arm.v,along,both?-173648178:-246829884);
        };
        if (u) add(*u,d);
        if (v) add(*v,rev);
        if (both) corr += twist(u->v,v->v,d);
        total += nearest(corr*axis.row.w*x.weight*y.weight*U,cube*S);
    }
    return total;
}

template<class Energy>
void difference(Force& f, int centre, Arm& arm, const Energy& evaluate) {
    Row saved = std::move(arm.row);
    for (int a=0; a<3; ++a) {
        long old = arm.v[a];
        auto sample = [&](int sign) -> Z {
            arm.v[a] = old+sign;
            arm.row = radial(f.table,1+arm.el,square(arm.v));
            return evaluate();
        };
        Z delta = sample(-1);
        delta -= sample(1);
        arm.v[a] = old;
        f.atoms[arm.id].j[a] += delta;
        f.atoms[centre].j[a] -= delta;
    }
    arm.row = std::move(saved);
}

void evaluate(Force& f, const Water& water) {
    vector<Side> stars(f.atoms.size());
    for (const auto& e: f.edges) {
        if (f.atoms[e.i].el)
            stars[e.i].push_back({e.j,f.atoms[e.j].el,{-e.d[0],-e.d[1],-e.d[2]},e.row});
        if (f.atoms[e.j].el)
            stars[e.j].push_back({e.i,f.atoms[e.i].el,e.d,e.row});
    }
    // Successive fixed-point products must follow ascending permanent ID.
    for (int o=0; o<int(stars.size()); ++o) {
        auto& star = stars[o];
        std::sort(star.begin(),star.end(),[](const Arm& a,const Arm& b){ return a.id<b.id; });
        if (std::count_if(star.begin(),star.end(),[](const Arm& a){return !a.el;})<2) continue;
        auto energy = [&]() { return water.energy(star); };
        f.energy += energy();
        for (Arm& a: star) difference(f,o,a,energy);
    }
    for (int i=0; i<int(stars.size()); ++i) for (Arm& axis: stars[i]) {
        int j = axis.id;
        if (!axis.el || j<=i) continue;
        Side left, right;
        bool hydrogen = false;
        for (const Arm& a: stars[i]) if (a.id!=j) {
            left.push_back(a);
            hydrogen |= !a.el;
        }
        for (const Arm& a: stars[j]) if (a.id!=i) {
            right.push_back(a);
            hydrogen |= !a.el;
        }
        if (!hydrogen) continue;
        auto energy = [&]() { return bond(axis,left,right); };
        f.energy += energy();
        difference(f,i,axis,energy);
        for (Arm& a: left) difference(f,i,a,energy);
        for (Arm& a: right) difference(f,j,a,energy);
    }
}
} // namespace detail18

void extra18(Force& f, PyObject* water_constants) {
    detail18::evaluate(f,detail18::Water(water_constants));
}
} // anonymous namespace
