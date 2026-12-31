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
constexpr L mul(L x, L y) { return n(I(x)*y,F); }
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
    return L(a>=0 ? a/Q : -((-a+Q-1)/Q));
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
    bool radial(const L* table) {
        a=0;
        if (dist>=sq(2*Q)) return false;
        r=root(dist);
        L k=200*r/Q, t=200*r%Q;
        cubic(table+4*k,t,rep,dr);
        cubic(table+4*k+2,t,a,da);
        return rep || dr || a || da;
    }
};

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
        s+=even(a,M<<29);
    }
    return s;
}
} // namespace

// x,p[12], tables[6][401][4] (zero padded), out[11]. Mode -1 returns J
// in p, 0 runs the stopping rule, positive values force a fixed tick count.
extern "C" int carbon(int64_t* x, int64_t* p, const int64_t* tables,
                      int mode, int limit, int wait, int64_t* out) {
    if (!x || !p || !tables || !out || mode < -1 || mode>600000 ||
        limit<1 || limit>600000 || wait<1 || wait>600000 || !safe(tables)) return -1;
    Observer judge;
    Pair f[6]{};
    I initial=0, drift=0;
    for (int t=0;;t++) {
        for (int k=0;k<12;k++) {
            if (x[k]<1024*Q || x[k]>=3072*Q || magnitude(p[k])>=(I(1)<<52)) return -2;
        }
        for (int e=0;e<6;e++) {
            f[e].read(x,e);
            if (f[e].dist<sq(Q/8)) return -3;
        }
        int result=judge.update(t,f,x,p,limit,wait);
        L kick[12]{};
        L v=evaluate(f,tables,kick);
        I energy=v+kinetic<mass[0]>(p,kick)+kinetic<mass[1]>(p+3,kick+3)
                  +kinetic<mass[2]>(p+6,kick+6)+kinetic<mass[3]>(p+9,kick+9);
        if (!t) initial=energy;
        drift=std::max(drift,magnitude(energy-initial));
        if (drift>std::numeric_limits<L>::max()) return -4;
        if (mode==-1 || (mode==0 ? result>=0 : t==mode)) {
            out[0]=t; out[1]=mode==0 ? result : -1; out[2]=judge.contact;
            out[3]=judge.occupied; out[4]=judge.longest; out[5]=judge.spells;
            out[6]=judge.first; out[7]=judge.running; out[8]=judge.links;
            out[9]=v; out[10]=L(drift);
            if (mode==-1) std::copy_n(kick,12,p);
            return 0;
        }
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
    }
}
