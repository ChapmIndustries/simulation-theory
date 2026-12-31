// RM-27. Isolated C,O,O,H only. The package is the reference for the law.
// No minimum-image shortcut is used outside the central half of the box.
#include <algorithm>
#include <cstdint>
#include <limits>

namespace {
using L = int64_t;
using I = __int128_t;
constexpr L Q = L(1) << 32, F = L(1) << 40;
constexpr int left[] = {0,0,0,1,1,2}, right[] = {1,2,3,2,3,3};
constexpr L mass[] = {12288,16383,16383,1032};
constexpr L inner[] = {150,150,140,160,130,130};
constexpr L outer[] = {200,200,190,200,180,180};
constexpr int stride = 401*4;

constexpr I sq(L a) { return I(a)*a; }
constexpr I even(I a, I m) {
    I u = a < 0 ? -a : a;
    I q = u/m, r = u-q*m;
    q += 2*r > m || (2*r == m && (q&1));
    return a < 0 ? -q : q;
}
constexpr L n(I a, I m) { return L(even(a,m)); }
constexpr L mul(L x, L y) {
#if defined(CARBON_FAST_MUL) && !defined(CARBON_REFERENCE)
    // Floor quotient and nonnegative remainder, also for negative
    // products. Round up above half or at half with odd quotient.
    static_assert((I(-1)>>40)==-1);
    I product=I(x)*y;
    L q=L(product>>40);
    uint64_t r=uint64_t(product)&(F-1);
    return q+(r+(q&1)>F/2);
#else
    return n(I(x)*y,F);
#endif
}
constexpr L A0 = n(I(44192422881)*F,1000000000);
constexpr L B = n(I(12928893272)*F,1000000000);

L root(I a) {
    if (!a) return 0;
    uint64_t hi = uint64_t(a>>64);
    int bits = hi ? 128-__builtin_clzll(hi) : 64-__builtin_clzll(uint64_t(a));
    L x = L(1)<<((bits+1)/2);
    for (;;) {
        L y = (x+L(a/x))/2;
        if (y>=x) return x;
        x=y;
    }
}

// Validate the fixed caller-supplied tables before entering the hot loop.
// The envelope implies |value| < 2^56, |slope| < 2^58, norm < 2^58.
I magnitude(I x) { return x<0 ? -x : x; }
bool safe(const L* tables) {
    for (int e=0;e<6;e++) for (int k=0;k<400;k++) for (int j : {0,2}) {
        const L* p = tables+e*stride+4*k+j;
        I x=p[0], u=p[1], y=p[4], v=p[5];
        I c=2*(x-y)+u+v, d=3*(y-x)-2*u-v;
        if (magnitude(x)>=(I(1)<<55) || magnitude(y)>=(I(1)<<55) ||
            magnitude(u)+2*magnitude(d)+3*magnitude(c)>=(I(1)<<50)) return false;
    }
    return true;
}
L floor_product(L x, L t) {
    I a=I(x)*t;
#ifdef CARBON_REFERENCE
    return L(a>=0 ? a/Q : -((-a+Q-1)/Q));
#else
    // The table bounds give |a| < 2^90. Bias to use an unsigned floor.
    return L((a+(I(1)<<90))>>32)-(L(1)<<58);
#endif
}
void cubic(const L* p, L t, L& value, L& slope) {
    L x=p[0], u=p[1], y=p[4], v=p[5];
    L c=2*(x-y)+u+v, d=3*(y-x)-2*u-v;
    value=std::max<L>(0,x+floor_product(u+floor_product(d+floor_product(c,t),t),t));
    slope=200*(u+floor_product(2*d+floor_product(3*c,t),t));
}

struct Pair {
    I dist;
    L d[3], r, rep, dr, a, da, norm, share, share2;
    void read(const L* x, int e) {
        dist=0;
        for (int k=0;k<3;k++) {
            d[k]=x[3*left[e]+k]-x[3*right[e]+k];
            dist+=sq(d[k]);
        }
    }
    // Requires Q/8 <= distance < 2Q. Both callers enforce this.
    void length() {
#ifdef CARBON_REFERENCE
        r=root(dist);
#else
        // floor(dist/4) fits in 64 bits. Seed integer Newton with the
        // previous length. Its first iterate is at least the floor root
        // even if the seed was below it. The final comparison restores
        // the omitted bit of the length exactly.
        const uint64_t d=uint64_t(dist>>2);
        // A cached nonzero root comes from a distance >= Q/8, as
        // checked by the driver. Also guard the divisor independently.
        uint64_t u=r>1 ? r/2 : Q;
        u=(u+d/u)/2;
        for (;;) {
            uint64_t v=(u+d/u)/2;
            if (v>=u) break;
            u=v;
        }
        r=L(2*u);
        r+=sq(r+1)<=dist;
#endif
    }
    bool radial(const L* table) {
        a=0;
        if (dist>=sq(2*Q)) return false;
        length();
        L k=200*r/Q, t=200*r%Q;
        cubic(table+4*k,t,rep,dr);
        cubic(table+4*k+2,t,a,da);
        return rep || dr || a || da;
    }
};
#ifndef CARBON_REFERENCE

// A single active edge has share = 1 except for zero attraction.
template<int E>
L isolated(Pair& a, const L* tables, L* kick) {
    if (!a.radial(tables+stride*E)) return 0;
    L slope=a.dr-(a.a ? a.da : 0);
    for (int k=0;k<3;k++) {
        I value=-I(slope)*a.d[k], u=magnitude(value);
        L z;
        if (u<(I(1)<<76)) {
            uint64_t q=uint64_t(u>>12)/a.r, d=4096*a.r;
            uint64_t rem=uint64_t(u)-q*d;
            z=L(q+(rem+(q&1)>d/2));
            if (value<0) z=-z;
        } else z=n(value,a.r*4096);
        kick[3*left[E]+k]+=z;
        kick[3*right[E]+k]-=z;
    }
    return a.rep-a.a;
}
#endif

// Add the two angular gradients separately from the radial pair kicks.
L bend(const Pair* f, L* kick) {
    L w[2], dw[2], h[2][3];
    for (int i=0;i<2;i++) {
        L t=std::min(F,n(I(f[i].a)*F,A0));
        w[i]=mul(t,2*F-t);
        dw[i]=mul(2*(F-t),n(I(f[i].da)*F,A0));
        for (int k=0;k<3;k++) h[i][k]=n(I(f[i].d[k])*F,f[i].r);
    }
    I dot=0;
    for (int k=0;k<3;k++) dot+=I(f[0].d[k])*f[1].d[k];
    L c=std::clamp(n(dot*F,I(f[0].r)*f[1].r),-F,F);
    L ang=mul(B,mul(w[0],w[1]));
    for (int i=0;i<2;i++) {
        L coef=mul(mul(B,mul(dw[i],w[1-i])),c);
        for (int k=0;k<3;k++) {
            L g=mul(coef,h[i][k])+n(I(mul(ang,h[1-i][k]-mul(c,h[i][k])))*Q,f[i].r);
            L z=n(-I(g),4096);
            kick[k]+=z;
            kick[3*(1+i)+k]-=z;
        }
    }
    return mul(ang,c);
}

L evaluate(Pair* f, const L* tables, L* kick) {
    int active[6], count=0;
    for (int e=0;e<6;e++) if (f[e].radial(tables+stride*e)) active[count++]=e;
    // In this edge ordering only edge 5-e is disjoint from e.
    I sum=0;
    for (int i=0;i<count;i++) sum+=sq(f[active[i]].a);
    L potential=0;
    for (int i=0;i<count;i++) {
        int e=active[i];
        Pair& a=f[e];
        I power=sum-sq(f[5-e].a);
        a.norm=power==sq(a.a) ? a.a : root(power);
        a.share=!a.a ? 0 : a.norm==a.a ? F : n(I(a.a)*F,a.norm);
        a.share2=mul(a.share,a.share);
        potential+=a.rep-mul(a.a,a.share);
    }
    for (int i=0;i<count;i++) {
        int e=active[i];
        const Pair& a=f[e];
        L factor=0;
        if (a.a) {
            if (sum-sq(f[5-e].a)==sq(a.a)) factor=F;
            else {
                factor=2*a.share;
                for (int j=0;j<count;j++) {
                    int h=active[j];
                    if (h==5-e || !f[h].share2) continue;
                    L scale=a.norm==f[h].norm ? a.share : n(I(a.a)*F,f[h].norm);
                    factor-=mul(scale,f[h].share2);
                }
            }
        }
        L slope=a.dr-mul(a.da,factor);
        for (int k=0;k<3;k++) {
            L z=n(-I(slope)*a.d[k],a.r*4096);
            kick[3*left[e]+k]+=z;
            kick[3*right[e]+k]-=z;
        }
    }
    if (f[0].a && f[1].a) potential+=bend(f,kick);
    return potential;
}

// RM-27b. Each saddle contributes a compact polynomial in the three
// lengths and three cosines. Coefficients and all scalar operations are
// Q40. The integer Python law fixes the order of products and rounding.
constexpr L hundredths(int a) { return n(I(a)*F,100); }
constexpr int fields=17;
bool safe_saddles(const L* coeff) {
    for (int i=0;i<2*fields;i++) if (magnitude(coeff[i])>64*F) return false;
    for (int i : {16,33}) if (coeff[i]<F/4 || coeff[i]>F/2) return false;
    return true;
}

struct Patch {
    L value, grad[6];
    void scale(int j, L w, L dw) {
        for (L& g : grad) g=mul(g,w);
        grad[j]+=mul(value,dw);
        value=mul(value,w);
    }
    // All three distances are inside the support before this call.
    void taper(int j, L x, L lo, L hi) {
        bool rising=x<F/2;
        if (!rising && x<=lo) return;
        L a=rising ? F/4 : lo, span=rising ? F/4 : hi-lo;
        L t=n(I(x-a)*F,span);
        L w=mul(mul(t,t),3*F-2*t), dw=n(I(6)*t*(F-t),span);
        scale(j,rising ? w : F-w,rising ? dw : -dw);
    }
    void compute(int i, const L* a, const L* x) {
        const int j=1+i;
        L delta[6];
        value=a[6];
        for (int k=0;k<6;k++) {
            delta[k]=x[k]-a[k];
            grad[k]=a[7+k];
            value+=mul(grad[k],delta[k]);
        }
        int axes[]={3,4,j};
        for (int k=0;k<3;k++) {
            int axis=axes[k];
            L d=delta[axis], curvature=a[13+k];
            value+=n(mul(curvature,mul(d,d)),2);
            grad[axis]+=mul(curvature,d);
        }
        taper(0,x[0],hundredths(150),2*F);
        taper(1,x[1],i ? hundredths(150) : 3*F,hundredths(174));
        taper(2,x[2],i ? 3*F : hundredths(130),hundredths(180));
        L z=n(I(delta[j])*F,a[16]), y=F-mul(z,z);
        scale(j,mul(mul(y,y),y),n(-I(6)*mul(z,mul(y,y))*F,a[16]));
    }
};

L saddle(const Pair* f, int term, const L* coeff, L* kick) {
    // Pair rows C-O, C-O and O-H all point opposite the local vectors
    // u, v and w. Reject by squared distances before reading cached roots.
    const Pair* edge[]={f+term,f+1-term,f+5-term};
    if (edge[0]->dist>=sq(2*Q) || edge[1]->dist>=sq((252*Q+99)/100) ||
        edge[2]->dist>=sq((180*Q+99)/100)) return 0;
    L r[]={edge[0]->r,edge[1]->dist<sq(2*Q) ? edge[1]->r : root(edge[1]->dist),edge[2]->r};
    L x[6]={r[0]<<8,r[1]<<8,r[2]<<8};
    if (std::min({x[0],x[1],x[2]})<=F/4 ||
        x[1]>=hundredths(252) || x[2]>=hundredths(180)) return 0;
    bool active[]={magnitude(x[1]-coeff[1])<coeff[16],
                   x[1]<hundredths(174) && magnitude(x[2]-coeff[fields+2])<coeff[fields+16]};
    if (!active[0] && !active[1]) return 0;
    L unit[3][3];
    // Cosines c,d,g are u·v, v·w, w·u, respectively, after normalization.
    for (int j=0;j<3;j++) {
        int next=(j+1)%3;
        I dot=0;
        for (int k=0;k<3;k++) {
            unit[j][k]=n(-I(edge[j]->d[k])*F,r[j]);
            dot+=I(edge[j]->d[k])*edge[next]->d[k];
        }
        x[3+j]=std::clamp(n(dot*F,I(r[j])*r[next]),-F,F);
    }
    const int head[]={1+term,2-term,3}, tail[]={0,0,2-term};
    L energy=0;
    // With the coefficient envelope, |delta|<67, |delta_q|<=0.5,
    // |bare E|<300000 and |bare derivative|<=4224. Taper slopes are
    // <=6.25 and |dU|<13 (|z|(1-z²)^2 <= 1/2). With r>0.25, even
    // the Cartesian derivatives stay below 2^23 in physical units.
    for (int i=0;i<2;i++) if (active[i]) {
        Patch patch;
        patch.compute(i,coeff+i*fields,x);
        energy+=patch.value;
        for (int j=0;j<3;j++) for (int k=0;k<3;k++) {
            L g=mul(patch.grad[j],unit[j][k]);
            for (int a : {j,(j+2)%3}) {
                int other=a==j ? (j+1)%3 : a;
                L component=unit[other][k]-mul(x[3+a],unit[j][k]);
                g+=n(I(mul(patch.grad[3+a],component))*F,x[j]);
            }
            L z=n(-I(g),4096);
            kick[3*head[j]+k]+=z;
            kick[3*tail[j]+k]-=z;
        }
    }
    return energy;
}

// RM-27c, isolated tetramer. This port mirrors carbon._basin and
// carbon._motif. On the full plateau the old force cancels exactly.
constexpr L divide(L x,L y) { return n(I(x)*F,y); }

struct Switch {
    L w,d;
    Switch(L x,int lo,int hi) {
        L l=hundredths(lo), r=hundredths(hi);
        d=0;
        if (x<=l) w=0;
        else if (x>=r) w=F;
        else {
            L t=divide(x-l,r-l);
            w=mul(mul(t,t),3*F-2*t);
            d=n(I(6)*t*(F-t),r-l);
        }
    }
};

L basin(const L* x,const L* a,L* grad) {
    L c=x[3],d=x[4],g=x[5];
    L m=F-mul(c,c),q=F-mul(d,d),p=mul(m,q);
    L den,slope;
    if (p<hundredths(4)) {
        den=hundredths(10)+n(5*p,2);
        slope=5*F/2;
    } else {
        den=root(I(p)*F);
        slope=divide(F/2,den);
    }
    L z=std::clamp(divide(g-mul(c,d),den),-F,F);
    L v=a[24],dz=0;
    for (int k=23;k>=20;k--) {
        dz=v+mul(z,dz);
        v=a[k]+mul(z,v);
    }
    v+=a[35];
    Switch alpha(x[1],138,204), beta(x[2],99,132);
    L mix=n(F+z,2);
    for (int i=0;i<5;i++) {
        L rest=a[i]+mul(mix,a[i+10]-a[i]);
        L stiffness=a[i+5]+mul(mix,a[i+15]-a[i+5]);
        L rs=(i==0 || i>=3) ? a[i+25]-rest : 0;
        rest+=mul(alpha.w,rs);
        L rh=i!=2 ? a[i+30]-rest : 0;
        L y=x[i]-rest-mul(beta.w,rh);
        L half=n(mul(y,y),2),cost=mul(stiffness,half),weight=F;
        if (y>0 && (i==1 || i==2)) {
            L depth=(4+i)*F/4,scale=divide(depth,depth+cost);
            cost=mul(cost,scale);
            weight=mul(scale,scale);
        }
        v+=cost;
        L gy=mul(mul(stiffness,y),weight);
        grad[i]+=gy;
        grad[2]-=mul(gy,mul(beta.d,rh));
        L gr=i==2 ? gy : mul(gy,F-beta.w);
        grad[1]-=mul(gr,mul(alpha.d,rs));
        if (i==0 || i>=3) gr=mul(gr,F-alpha.w);
        dz+=n(mul(mul(half,weight),a[i+15]-a[i+5])-mul(gr,a[i+10]-a[i]),2);
    }
    grad[5]=divide(dz,den);
    L dp=mul(mul(grad[5],z),slope);
    grad[3]+=mul(dp,mul(2*c,q))-mul(grad[5],d);
    grad[4]+=mul(dp,mul(2*d,m))-mul(grad[5],c);
    return v;
}

// On the exact flat part of all windows the four-body replacement
// cancels all legacy potential and impulses. Test the integer input to
// Switch, not its rounded weight (the derivative could still be live).
constexpr int rises[][2]={{80,95},{85,100},{55,70},{128,161},{158,198},{133,165}};
constexpr int falls[][2]={{142,165},{165,204},{110,132}};
#ifndef CARBON_REFERENCE
bool plateau(Pair* f) {
    int t=f[5].dist<sq((132*Q+99)/100) ? 0 : 1;
    const int edges[]={t,1-t,5-t,2,3,4+t};
    for (int j=0;j<6;j++) {
        I d=f[edges[j]].dist;
        // floor(sqrt(d)) << 8 must lie within the closed Q40 bounds.
        if (d<sq((hundredths(rises[j][1])+255)>>8)) return false;
        if (j<3 && d>=sq((hundredths(falls[j][0])>>8)+1)) return false;
    }
    for (int j=0;j<3;j++) f[edges[j]].length();
    return true;
}
#endif

template<bool flat=false>
L path_change(const Pair* f, const L* a, L legacy, L* kick) {
    // The active H-O edge is shorter than 1.32 A, the other longer
    // than 1.33 A. Hence at most one active instance per four atoms.
    int t=f[5].dist<sq((132*Q+99)/100) ? 0 : 1;
    if (f[5-t].dist>=sq((132*Q+99)/100) || f[t].dist>=sq((165*Q+99)/100) ||
        f[1-t].dist>=sq((204*Q+99)/100)) return 0;
    const int edges[]={t,1-t,5-t,2,3,4+t};
    constexpr int count=flat ? 3 : 6;
    L r[6],w[6],dw[6];
    for (int i=0;i<count;i++) {
        auto& e=f[edges[i]];
        if constexpr (flat) {
            r[i]=e.r;
            continue;
        }
        r[i]=e.dist<sq(2*Q) ? e.r : root(e.dist);
        Switch rise(r[i]<<8,rises[i][0],rises[i][1]);
        w[i]=rise.w; dw[i]=rise.d;
        if (i<3 && w[i]==F) {
            Switch down(r[i]<<8,falls[i][0],falls[i][1]);
            w[i]=F-down.w; dw[i]=-down.d;
        }
        if (!w[i]) return 0;
    }
    L x[6]={r[0]<<8,r[1]<<8,r[2]<<8},unit[6][3];
    for (int j=0;j<count;j++) {
        I dot=0;
        int next=(j+1)%3;
        for (int k=0;k<3;k++) {
            L component=f[edges[j]].d[k];
            unit[j][k]=n(I(component)*(j==4 && t ? F : -F),r[j]);
            if (j<3) dot+=I(component)*f[edges[next]].d[k];
        }
        if (j<3) x[3+j]=std::clamp(n(dot*F,I(r[j])*r[next]),-F,F);
    }
    L grad[6]{}, value=basin(x,a,grad)-legacy;
    L radial[6]={grad[0],grad[1],grad[2]},weight=F;
    if constexpr (!flat) for (int j=0;j<6;j++) if (w[j]!=F || dw[j]) {
        for (L& u : radial) u=mul(u,w[j]);
        radial[j]+=mul(value,dw[j]);
        value=mul(value,w[j]);
        weight=mul(weight,w[j]);
    }
    if constexpr (!flat) for (int i=3;i<12;i++) {
        L drop=mul(kick[i],weight);
        kick[i]-=drop;
        kick[i%3]+=drop;
    }
    const int head[]={1+t,2-t,3,3,2-t,3},tail[]={0,0,2-t,0,1+t,1+t};
    for (int j=0;j<count;j++) for (int k=0;k<3;k++) {
        L g=mul(radial[j],unit[j][k]);
        if (j<3) for (int h : {j,(j+2)%3}) {
            int other=h==j ? (j+1)%3 : h;
            L dc=unit[other][k]-mul(x[3+h],unit[j][k]);
            g+=divide(mul(mul(grad[3+h],weight),dc),x[j]);
        }
        L impulse=n(-I(g),4096);
        kick[3*head[j]+k]+=impulse;
        kick[3*tail[j]+k]-=impulse;
    }
    return value;
}

struct Observer {
    int links=0, contact=-1, since=-1;
    int occupied=0, longest=0, spells=0, first=0, running=0;
    // With zero total momentum and no cross forces, either CO's total
    // staggered momentum is its synchronous momentum. Test d(R^2)/dt > 0.
    bool outgoing(const L* x, const L* p, int oxygen) const {
        I dot=0;
        for (int k=0;k<3;k++) {
            I co=mass[0]*x[k]+mass[1]*x[3*oxygen+k];
            I oh=mass[3]*x[9+k]+mass[1]*x[3*(3-oxygen)+k];
            dot+=(co*(mass[1]+mass[3])-oh*(mass[0]+mass[1]))*(p[k]+p[3*oxygen+k]);
        }
        return dot>0;
    }
    int update(int t, const Pair* f, const L* x, const L* p, int limit, int wait) {
        int near=0;
        for (int e=0;e<6;e++) {
            I d=f[e].dist;
            if (10000*d<sq(inner[e]*Q)) links|=1<<e;
            else if (10000*d>=sq(outer[e]*Q)) links&=~(1<<e);
            if (contact<0 && e>0 && e<5 && d<=sq(2*Q)) contact=t;
            if (100*d<=sq(41*Q)) near|=1<<e;
        }
        if (links==19 || links==35) {
            if (!running) ++spells;
            ++occupied;
            longest=std::max(longest,++running);
            if (spells==1) first=running;
        } else running=0;
        if (links==3 && 100*f[2].dist>sq(22*Q) &&
            100*f[4].dist>sq(22*Q) && 100*f[5].dist>sq(22*Q)) {
            if (since<0) since=t;
            if (t-since>=wait) return 1;
        } else since=-1;
        if ((links==33 || links==18) && !(near & ~links) && outgoing(x,p,links==33 ? 1 : 2))
            return 0;
        if (contact>=0 && t-contact>=limit) return 2;
        if (contact<0 && t>=3*limit) return 3;
        return -1;
    }
};

// Nearest-even p_(-)·p_(+) per Cartesian component, in Q40. The
// constant divisors let the compiler strength-reduce the common path.
template<L M>
I kinetic(const L* p, const L* kick) {
    I s=0;
    for (int k=0;k<3;k++) {
        I a=I(p[k])*(p[k]+2*kick[k]);
#ifdef CARBON_REFERENCE
        s+=even(a,M<<29);
#else
        // Divide floor(a / 2^29) by M. The remainder is below 2^43,
        // so the subtraction modulo 2^64 retains every remainder bit.
        if (a>=0 && a<(I(1)<<93)) {
            constexpr uint64_t d=M<<29;
            uint64_t q=uint64_t(a>>29)/M, r=uint64_t(a)-q*d;
            s+=q+(r+(q&1)>d/2);
        } else s+=even(a,M<<29);
#endif
    }
    return s;
}
#ifndef CARBON_REFERENCE

template<L M>
bool drift_ok(L* x, L* p, const L* kick) {
    I size=0;
    for (int k=0;k<3;k++) {
        p[k]+=2*kick[k];
        constexpr uint64_t d=128*M;
        uint64_t u=p[k]<0 ? -uint64_t(p[k]) : uint64_t(p[k]);
        uint64_t q=u/d, r=u%d;
        L delta=L(q+(r+(q&1)>d/2));
        size+=sq(delta);
        x[k]+=p[k]<0 ? -delta : delta;
    }
    return size<=sq(Q);
}
#endif
} // namespace

// x,p[12], tables[6][401][4] (zero padded), out[11]. Mode -1 returns J
// in p, 0 runs the stopping rule, positive values force a fixed tick count.
// coeff[2][17] selects law 19, null selects law 18. Law 20 appends
// 36 entries to those 34 and requires the carbon_ea entry. Optional last[25]
// records tick, coordinates and pre-kick staggered momenta at HOCO exit.
template<bool ea, bool fa=false>
static int run_carbon(int64_t* x, int64_t* p, const int64_t* tables,
                      int mode, int limit, int wait, int64_t* out,
                      const int64_t* coeff, int64_t* last, bool resume=false) {
    if (!x || !p || !tables || !out || mode < -1 || mode>600000 ||
        limit<1 || limit>(fa ? 510000000 : 600000) || wait<1 || wait>600000 || !safe(tables) ||
        (coeff && !safe_saddles(coeff))) return -1;
    if constexpr (ea) {
        if (!coeff) return -1;
        // Keep lengths/cosines/tilt bounded and stiffnesses positive.
        for (int i=0;i<36;i++) {
            L k=coeff[34+i];
            bool stiff=i<20 && i%10>=5;
            if (stiff ? (k<=0 || k>100*F) : magnitude(k)>(i==35 ? 20 : 3)*F) return -1;
        }
    }
    if (last) last[0]=-1;
    Observer judge;
    Pair f[6]{};
    I initial=0, drift=0;
    int begin=0;
    if constexpr (fa) {
        if (resume) {
            // Start at an already observed timeout. The guard ensures
            // contact+limit and all counters still fit in a signed int.
            if (out[1]!=2 || out[2]<0 || out[2]>1800000 || out[0]<out[2] ||
                out[0]>=out[2]+limit || out[8]<0 || out[8]>63 || out[10]<0 ||
                out[11]<-1 || out[11]>out[0]) return -6;
            for (int j=3;j<=7;j++) if (out[j]<0 || out[j]>out[0]+1) return -6;
            begin=int(out[0]);
            judge={int(out[8]),int(out[2]),int(out[11]),int(out[3]),int(out[4]),
                   int(out[5]),int(out[6]),int(out[7])};
            initial=out[12];
            drift=out[10];
        }
    }
    for (int t=begin;;t++) {
        for (int k=0;k<12;k++) {
            if (x[k]<1024*Q || x[k]>=3072*Q || magnitude(p[k])>=(I(1)<<52)) return -2;
        }
        for (int e=0;e<6;e++) {
            f[e].read(x,e);
            if (f[e].dist<sq(Q/8)) return -3;
        }
        int prior=judge.running;
        int result=(resume && t==begin) ? -1 : judge.update(t,f,x,p,limit,wait);
        if (last && prior && !judge.running) {
            last[0]=t;
            std::copy_n(x,12,last+1);
            std::copy_n(p,12,last+13);
        }
        L kick[12]{};
#ifdef CARBON_REFERENCE
        L v=evaluate(f,tables,kick);
        if (coeff) {
            v+=saddle(f,0,coeff,kick);
            v+=saddle(f,1,coeff,kick);
            if constexpr (ea) v+=path_change(f,coeff+34,v,kick);
#else
        L v;
        if (f[1].dist>=sq((252*Q+99)/100) && f[2].dist>=sq(2*Q) &&
            f[3].dist>=sq(2*Q) && f[4].dist>=sq(2*Q)) {
            v=isolated<0>(f[0],tables,kick)+isolated<5>(f[5],tables,kick);
        } else if (fa && plateau(f)) {
            v=path_change<true>(f,coeff+34,0,kick);
        } else {
            v=evaluate(f,tables,kick);
            if (coeff) {
                v+=saddle(f,0,coeff,kick);
                v+=saddle(f,1,coeff,kick);
                if constexpr (ea) v+=path_change(f,coeff+34,v,kick);
            }
#endif
        }
        I energy=v+kinetic<mass[0]>(p,kick)+kinetic<mass[1]>(p+3,kick+3)
                  +kinetic<mass[2]>(p+6,kick+6)+kinetic<mass[3]>(p+9,kick+9);
        if (!t && !resume) initial=energy;
        if (resume && t==begin && (v!=out[9] || magnitude(energy-initial)>drift)) return -7;
        drift=std::max(drift,magnitude(energy-initial));
        if (drift>std::numeric_limits<L>::max()) return -4;
        if (mode==-1 || (mode==0 ? result>=0 : t==mode)) {
            out[0]=t; out[1]=mode==0 ? result : -1; out[2]=judge.contact;
            out[3]=judge.occupied; out[4]=judge.longest; out[5]=judge.spells;
            out[6]=judge.first; out[7]=judge.running; out[8]=judge.links;
            out[9]=v; out[10]=L(drift);
            if constexpr (fa) {
                if (magnitude(initial)>std::numeric_limits<L>::max()) return -4;
                out[11]=judge.since;
                out[12]=L(initial);
            }
            if (mode==-1) std::copy_n(kick,12,p);
            return 0;
        }
#ifdef CARBON_REFERENCE
        for (int i=0;i<4;i++) {
            I size=0;
            for (int k=3*i;k<3*i+3;k++) {
                p[k]+=2*kick[k];
                L delta=n(p[k],128*mass[i]);
                size+=sq(delta);
                x[k]+=delta;
            }
            if (size>sq(Q)) return -5;
        }
#else
        if (!drift_ok<mass[0]>(x,p,kick) || !drift_ok<mass[1]>(x+3,p+3,kick+3) ||
            !drift_ok<mass[2]>(x+6,p+6,kick+6) || !drift_ok<mass[3]>(x+9,p+9,kick+9)) return -5;
#endif
    }
}

extern "C" int carbon_db(int64_t* x, int64_t* p, const int64_t* tables,
                         int mode, int limit, int wait, int64_t* out,
                         const int64_t* coeff, int64_t* last) {
    return run_carbon<false>(x,p,tables,mode,limit,wait,out,coeff,last);
}

extern "C" int carbon_ea(int64_t* x, int64_t* p, const int64_t* tables,
                         int mode, int limit, int wait, int64_t* out,
                         const int64_t* coeff, int64_t* last) {
    return run_carbon<true>(x,p,tables,mode,limit,wait,out,coeff,last);
}

// RM-27d. in/out[13] = EA's 11 counters plus retention start and
// launch energy Q40. x,p contain the exact staggered boundary state.
extern "C" int carbon_fa(int64_t* x, int64_t* p, const int64_t* tables,
                         int resume, int limit, int wait, int64_t* out,
                         const int64_t* coeff) {
    if (resume!=0 && resume!=1) return -1;
    return run_carbon<true,true>(x,p,tables,0,limit,wait,out,coeff,nullptr,resume);
}

extern "C" int carbon(int64_t* x, int64_t* p, const int64_t* tables,
                      int mode, int limit, int wait, int64_t* out) {
    return carbon_db(x,p,tables,mode,limit,wait,out,nullptr,nullptr);
}
