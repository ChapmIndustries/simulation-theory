#pragma once
// RM-20, case 4. Companion to contracts/reactive_md/ho2oh.py.
#include "rm15_fit.h"

namespace { namespace ho2oh {
using fit::P;
using fit::at;
using fit::mul;
using fit::round_div;
constexpr I rc = -146478677160299907L, ts = 92401049373543087L;
constexpr int windows[][4] = {
    {65,85,132,165}, {75,100,201,245}, {96,115,152,185}, {60,80,110,145}
};
I bump(I delta, I width) {
    if (delta <= -width || delta >= width) return 0;
    const I z = round_div(delta*P,width), w = P-mul(z,z);
    return mul(mul(w,w),w);
}
struct Arm {
    I radius, weight;
    V direction;
    void update(V d, int slot) {
        const auto& w = windows[slot];
        const I r = fit::root(square(d));
        radius = fit::units(r);
        weight = mul(P-fit::fall(r,w[0],w[1]),fit::fall(r,w[2],w[3]));
        // |d| < 2.46 Q. Intermediate product < 2.46 P^2.
        for (int k=0;k<3;k++) direction[k] = long(round_div(d[k]*(P*P/Q),std::max(radius,P/4)));
    }
};
I term(const Arm* arms, int law) {
    I weight = P;
    for (int j=0;j<4;j++) weight = mul(weight,arms[j].weight);
    if (!weight) return 0;
    const I q = arms[0].radius-arms[1].radius, total = arms[0].radius+arms[1].radius;
    const I a = mul(bump(q+at(830340),at(680000)),bump(total-at(2769660),at(600000)));
    const I b = law==13 ? 0 : mul(bump(q+at(130000),at(680000)),bump(total-at(2470000),at(600000)));
    if (!(a || b)) return 0;
    auto cosine = [&](int i,int j) {return round_div(dot9(arms[i].direction,arms[j].direction),P);};
    constexpr I bend = at(250380004,1000000000);
    for (I delta : {P+cosine(0,1),bend-cosine(0,2),bend-cosine(1,3)})
        weight = mul(weight,bump(delta,at(550000)));
    return round_div(rc*mul(weight,a)+ts*mul(weight,b),P);
}
// Case 4 order O,H,H,O,O. All 12 ordered assignments. False certifies
// no tuple within the one-position-unit halo at this phase.
bool add(int law, const V* x, V* kick) {
    need(law==12 || law==13);
    bool candidate = false;
    for (int t : {1,2}) for (int d : {0,3,4}) for (int a : {0,3,4}) if (d!=a) {
        const int src[] = {t,t,d,a}, dst[] = {d,a,7-d-a,3-t};
        V edges[4];
        bool inside = true;
        for (int j=0;j<4;j++) {
            for (int k=0;k<3;k++) edges[j][k] = x[dst[j]][k]-x[src[j]][k];
            const I cutoff = windows[j][3]*Q+100;
            if (10000*square(edges[j])>cutoff*cutoff) {inside=false;break;}
        }
        if (!inside) continue;
        candidate = true;
        Arm arms[4];
        for (int j=0;j<4;j++) arms[j].update(edges[j],j);
        for (int j=0;j<4;j++) {
            const Arm saved = arms[j];
            for (int k=0;k<3;k++) {
                V d0 = edges[j];
                d0[k]--;
                arms[j].update(d0,j);
                I diff = term(arms,law);
                d0[k]+=2;
                arms[j].update(d0,j);
                diff -= term(arms,law);
                I u = kick[src[j]][k]-diff, v = kick[dst[j]][k]+diff;
                need(u>=LONG_MIN && u<=LONG_MAX && v>=LONG_MIN && v<=LONG_MAX);
                kick[src[j]][k]=long(u);
                kick[dst[j]][k]=long(v);
            }
            arms[j] = saved;
        }
    }
    return candidate;
}
}} // namespace ho2oh
