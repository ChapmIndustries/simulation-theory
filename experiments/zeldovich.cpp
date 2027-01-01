// RM-23/30/31/34 accelerator for isolated atom + diatom launches.
// In a triad every edge shares an endpoint with every other,
// so all norms coincide. The Python law handles general environments.
#include <algorithm>
#include <array>
#include <cstdint>
#include <limits>

namespace {
using L = int64_t;
using I = __int128_t;
constexpr L Q = L(1)<<32, F = L(1)<<40;
constexpr int left[] = {0,0,1}, right[] = {1,2,2};
constexpr I cut = I(4)*Q*Q;
inline I sq(L d) { return I(d)*d; }
inline L nearest(I a, L m) {
    I u = a < 0 ? -a : a;
    L q = L(u/m), r = L(u-I(q)*m);
    q += (r*2>m || (r*2==m && (q&1)));
    return a<0 ? -q : q;
}
// Integer Newton iteration. An upper bound from the leading 15 or 16
// bits saves divisions in long cold runs without changing floor(sqrt).
constexpr auto root_bounds() {
    std::array<unsigned short,65536> bounds{};
    unsigned r=1;
    for(unsigned i=0;i<bounds.size();++i) {
        if(r*r<=i) ++r;
        bounds[i]=static_cast<unsigned short>(r);
    }
    return bounds;
}
inline L root(I a) {
    if (!a) return 0;
    auto h = uint64_t(a>>64);
    int bits = h ? 128-__builtin_clzll(h) : 64-__builtin_clzll(uint64_t(a));
    static constexpr auto bounds=root_bounds();
    int shift=std::max(0,(bits-15)/2);
    L x=L(bounds[unsigned(a>>(2*shift))])<<shift;
    for (;;) {
        L y = (x+L(a/x))/2;
        if (y>=x) return x;
        x=y;
    }
}
// Here p and 128*mass fit in signed words. Round to nearest even
// directly at that width. Do not take abs(INT64_MIN).
inline L drift(L p, L den) {
    L q=p/den, r=p%den;
    L twice=2*(r<0?-r:r);
    if(twice>den || (twice==den && (q&1))) q+=p<0?-1:1;
    return q;
}
inline L mul(L a, L t) {
    // floor, including negative products
    I p=I(a)*t;
    return L(p>=0 ? p/Q : -((-p+Q-1)/Q));
}
struct Value { L y, dy; };
inline Value cubic(const L* p, L t) {
    L x=p[0], u=p[1], y=p[4], v=p[5];
    L c=2*(x-y)+u+v, d=3*(y-x)-2*u-v;
    L val=x+mul(u+mul(d+mul(c,t),t),t);
    return {std::max<L>(val,0),200*(u+mul(2*d+mul(3*c,t),t))};
}
struct Pair {
    L d[3], r, a, dr, da;
    I dist;
    void read(const L* x, int e) {
        dist=0;
        for(int k=0;k<3;++k) {
            d[k]=x[3*left[e]+k]-x[3*right[e]+k];
            dist+=sq(d[k]);
        }
    }
    void radial(const L* tab) {
        if (dist>=cut) {r=a=dr=da=0;return;}
        r=root(dist);
        L k=(200*r)/Q, t=200*r%Q;
        auto rep=cubic(tab+4*k,t), att=cubic(tab+4*k+2,t);
        a=att.y; dr=rep.dy; da=att.dy;
    }
};
// Law 21. Keep each path's pair impulses separate through rounding.
inline L product40(L x,L y) { return nearest(I(x)*y,F); }
inline void impulse(const Pair& f,int e,L slope,L* j) {
    for(int k=0;k<3;k++) {
        L z=nearest(-I(slope)*f.d[k],f.r<<12);
        j[3*left[e]+k]+=z;
        j[3*right[e]+k]-=z;
    }
}
inline void barrier(const Pair* f,int like,L* j,L height) {
    if (f[like].dist>=cut) return;
    L s=f[like].r;
    for(int e=0;e<3;e++) {
        if(e==like || f[e].r<=3*Q/2) continue;
        L u=(4*f[e].r-7*Q)*256;
        L a=F-product40(u,u), a2=product40(a,a);
        L dr=product40(height,-24*product40(u,a2));
        if(s>3*Q/2) {
            L t=(2*s-3*Q)*256, x=std::min(t,F-t), x2=product40(x,x);
            L tail=product40(product40(x2,x),10*F-15*x+6*x2);
            L w=t<=F/2 ? F-tail : tail;
            L dw=-60*product40(x2,product40(F-x,F-x));
            L v=product40(height,product40(a2,a));
            impulse(f[like],like,product40(v,dw),j);
            dr=product40(dr,w);
        }
        impulse(f[e],e,dr,j);
    }
}
struct Observer {
    int since=-1, contact=-1, seen=0, started=0, pair=0, links=0;
    // 0 escaped, 1 retained, 2 unresolved, 3 no contact by guard,
    // 4 retained identity exchange (NO in the reverse ensemble).
    int update(int t, const Pair* f, int like, int inner, const L* mass,
               const L* x, const L* p, int limit, int wait) {
        for (int e=0;e<3;e++) {
            L on=e==like?inner:150;
            if (10000*f[e].dist<sq(on*Q)) links|=1<<e;
            else if (f[e].dist>=cut) links&=~(1<<e);
            if (e<2 && contact<0 && f[e].dist<=cut) contact=t;
        }
        if (contact>=0) {
            int current=links==1?1:links==2?2:0;
            if (current) seen=1;
            if (current!=pair || !current || f[2-current].dist<=cut || f[2].dist<=cut) since=-1;
            pair=current;
            if (current && since<0 && t-contact<=limit &&
                100*f[2-current].dist>sq(22*Q) && 100*f[2].dist>sq(22*Q)) {
                since=t; started=1;
            }
            if (since>=0 && t-since>=wait) return like==0 && pair==2 ? 4 : 1;
            if (since<0 && t-contact>=limit) return 2;
        }
        if (links==4) {
            I r2=0,dot=0;
            for(int k=0;k<3;++k) {
                L u=mass[1]*(x[k]-x[k+3])+mass[2]*(x[k]-x[k+6]);
                r2+=sq(u); dot+=I(u)*p[k];
            }
            if (r2>sq(3*Q*(mass[1]+mass[2])) && dot>0) return 0;
        }
        if (contact<0 && t>=10*limit) return 3;
        return -1;
    }
};
} // namespace

// The caller supplies checked Q40 tables, x,p[9] and out[6].
// modes: -1 returns J in p, 0 runs the observer, positive = exact steps.
static int run(int c,L* x,L* p,const L* no,const L* di,int mode,int limit,int wait,L* out,L height) {
    if ((c!=6 && c!=7 && c!=-6 && c!=-7) || mode < -1 || limit<=0 || limit>500000 || wait<=0 ||
        wait>500000 || mode>500000) return -1;
    // Positive: ONN or NOO, like pair 1-2. Negative: NNO or OON, like pair 0-1.
    const bool n2 = c==6 || c==-6;
    const int like = c>0 ? 2 : 0, inner = n2 ? 145 : 160;
    const L same = n2 ? 14339 : 16383, other = n2 ? 16383 : 14339;
    const L mass[] = {c>0 ? other : same, same, c>0 ? same : other};
    Observer judge;
    Pair f[3]{};
    constexpr L bound=L(1)<<52;
    for (int t=0;;++t) {
        for(int k=0;k<9;++k) {
            // Refuse trajectories that could see a periodic image.
            if (x[k]<1024*Q || x[k]>=3072*Q || p[k]<=-bound || p[k]>=bound) return -2;
        }
        for (int e=0;e<3;e++) f[e].read(x,e);
        int result=mode==0?judge.update(t,f,like,inner,mass,x,p,limit,wait):-1;
        if (result>=0 || (t==mode && mode>0)) {
            out[0]=t; out[1]=result; out[2]=judge.contact;
            out[3]=judge.seen; out[4]=judge.started; out[5]=judge.pair;
            return 0;
        }
        I sum=0;
        L largest=0;
        for(int e=0;e<3;e++) {
            f[e].radial(e==like?di:no);
            sum+=sq(f[e].a);
            largest=std::max(largest,f[e].a);
        }
        // Most ticks have a single bond: the norm is then exact.
        L s=sum==sq(largest)?largest:root(sum), j[9]{};
        for(int e=0;e<3;e++) if(f[e].r) {
            L response=!f[e].a?0:f[e].a==s?F:nearest(I(f[e].a)*F,s);
            L slope=f[e].dr-nearest(I(f[e].da)*response,F);
            impulse(f[e],e,slope,j);
        }
        if(height && !n2) barrier(f,like,j,height);
        if(mode==-1) {std::copy_n(j,9,p); return 0;}
        for(int i=0;i<3;i++) {
            I dr2=0;
            for(int k=3*i;k<3*i+3;k++) {
                p[k]+=2*j[k];
                L move=drift(p[k],128*mass[i]);
                dr2+=sq(move); x[k]+=move;
            }
            if (dr2>I(Q)*Q) return -3;
        }
    }
}

extern "C" int integrate(int c,L* x,L* p,const L* no,const L* di,int mode,int limit,int wait,L* out) {
    return run(c,x,p,no,di,mode,limit,wait,out,0);
}
extern "C" int integrate_saddle(int c,L* x,L* p,const L* no,const L* di,int mode,int limit,int wait,L* out) {
    return run(c,x,p,no,di,mode,limit,wait,out,nearest(11*F,20));
}

// RM-34 connected sheets only. One constant Q40 amplitude per entire path.
// Closed encounters have no exchange contribution and use Python for dynamics.
extern "C" int integrate_surface(int c,L* x,L* p,const L* no,const L* di,int mode,int limit,int wait,L* out,L h) {
    if((c==6 || c==-6) ? h!=0 : (h<=0 || h>=F)) return -4;
    return run(c,x,p,no,di,mode,limit,wait,out,h);
}

// RM-38. Off-ledger inner bond preparation for a batch of flux admissions.
// No changes to the integrator. Each output triple is the accepted Q32
// arm, replaced by zero only for the RM-35 energetically excluded stratum.
#include <cmath>
#include <random>

extern "C" int air_ia_arms(int c, double kt, uint64_t seed, const L* draws,
                           L n, const L* table, int inner, double depth,
                           int product_uev, int keep_all, L* out) {
    if ((c!=6 && c!=-6 && c!=7 && c!=-7) || !(kt>0 && kt<1) ||
        !draws || !table || !out || n<0 || n>65536 || inner<1 || inner>160 ||
        !(depth>0 && depth<11) || product_uev<0 || product_uev>11000000) return -1;
    const bool n2=c==6 || c==-6;
    const L same=n2?14339:16383, other=n2?16383:14339;
    const L m[]={c>0?other:same, same, c>0?same:other};
    // Cancel the common factor h.BASE / (m_N*m_O) on both sides.
    constexpr L base=14339*16383;
    const L a[]={base/m[0],base/m[1],base/m[2]};
    const I floor=-((I(product_uev+100000)*base*(I(1)<<69))/1000000);
    std::mt19937_64 rng(seed);
    auto unit=[&rng]() { return (rng()>>11)*0x1p-53; };
    for (L i=0;i<n;++i,draws+=9,out+=3) {
        L length, potential, slope;
        for (;;) {
            double r=(inner/100.0)*std::pow(unit(),1.0/3.0);
            double z=2*unit()-1;
            double phi=0x1.921fb54442d18p+2*unit();
            double rho=r*std::sqrt(1-z*z);
            out[0]=std::llrint(rho*std::cos(phi)*Q);
            out[1]=std::llrint(rho*std::sin(phi)*Q);
            out[2]=std::llrint(r*z*Q);
            I d=sq(out[0])+sq(out[1])+sq(out[2]);
            if (!d || 10000*d>=sq(inner*Q)) continue;
            length=root(d);
            L k=200*length/Q, t=200*length%Q;
            auto rep=cubic(table+4*k,t), att=cubic(table+4*k+2,t);
            potential=rep.y-att.y;
            slope=rep.dy-att.dy;
            double gap=double(potential)/F+depth+1e-6;
            if (gap < -1e-10) return -2;
            if (unit()<std::exp(-gap/kt)) break;
        }
        // Bounds: |v_i| < 2^51, a_i < 2^14, |potential| < 2^57 for the
        // checked knots. Reject unexpected kicks to keep all sums in i128.
        I e=I(potential)*(L(1)<<29)*base;
        for (int k=0;k<9;k++) if (draws[k]<=-(L(1)<<48) || draws[k]>=(L(1)<<48)) return -3;
        for (int k=0;k<3;k++) {
            L total=draws[k]+draws[3+k]+draws[6+k];
            L v0=draws[k]-nearest(I(total)*m[0],m[0]+m[1]+m[2]);
            L v1=draws[3+k]-nearest(I(total)*m[1],m[0]+m[1]+m[2]);
            L j=nearest(-I(slope)*out[k],length<<12);
            if (j<=-(L(1)<<51) || j>=(L(1)<<51)) return -4;
            e+=sq(v0)*a[0]+sq(v1)*a[1]+sq(-v0-v1)*a[2]-sq(j)*(a[1]+a[2]);
        }
        if (!keep_all && e<floor) std::fill_n(out,3,0);
    }
    return 0;
}
