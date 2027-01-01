// RM-27g isolated quartet. Reuse the pinned law-20 implementation and
// observer verbatim. Build this translation unit alone, never link both.
#include "carbon.cpp"

namespace {
constexpr L lift=n(I(19883395)*F,100000000), release=hundredths(15);
constexpr int down26[][2]={{142,165},{192,204},{100,124}};

L escape_term(const Pair* f,L* kick) {
    const int t=f[5].dist<sq((124*Q+99)/100) ? 0 : 1;
    if (f[5-t].dist>=sq((124*Q+99)/100) || f[t].dist>=sq((165*Q+99)/100) ||
        f[1-t].dist>=sq((204*Q+99)/100)) return 0;
    const int edges[]={t,1-t,5-t,2,3,4+t};
    const int head[]={1+t,2-t,3,3,2-t,3},tail[]={0,0,2-t,0,1+t,1+t};
    // All three short chain lengths were computed by plateau or evaluate.
    const auto& s=f[1-t];
    L length[]={f[t].r,s.dist<sq(2*Q) ? s.r : root(s.dist),f[5-t].r,0,0,0};
    Switch a(length[1]<<8,138,183);
    L v=lift-mul(lift+release,a.w),g[6]={0,-mul(lift+release,a.d)};
    for (int j=0;j<6;j++) {
        if (j>=3) {
            I d=f[edges[j]].dist;
            if (d>=sq((hundredths(rises[j][1])+255)>>8)) continue;
            length[j]=root(d);
        }
        L r=length[j]<<8;
        Switch rise(r,rises[j][0],rises[j][1]);
        L w=rise.w,dw=rise.d;
        if (j<3 && w==F) {
            Switch fall(r,down26[j][0],down26[j][1]);
            w=F-fall.w; dw=-fall.d;
        }
        if (!w) return 0;
        if (w!=F || dw) {
            for (L& d:g) d=mul(d,w);
            g[j]+=mul(v,dw);
            v=mul(v,w);
        }
    }
    for (int j=0;j<6;j++) if (g[j]) for (int k=0;k<3;k++) {
        L u=n(I(f[edges[j]].d[k])*(j==4 && t ? F : -F),length[j]);
        L pulse=n(-I(mul(g[j],u)),4096);
        kick[3*head[j]+k]+=pulse;
        kick[3*tail[j]+k]-=pulse;
    }
    return v;
}

bool params26(const L* tables,const L* coeff) {
    if (!tables || !coeff || !safe(tables) || !safe_saddles(coeff)) return false;
    for (int i=0;i<36;i++) {
        L k=coeff[34+i];
        if (i<20 && i%10>=5 ? (k<=0 || k>100*F) : magnitude(k)>(i==35 ? 20 : 3)*F)
            return false;
    }
    return true;
}

L potential26(Pair* f,const L* tables,const L* coeff,L* kick,bool escape) {
    L v;
#ifndef CARBON_REFERENCE
    if (f[1].dist>=sq((252*Q+99)/100) && f[2].dist>=sq(2*Q) &&
        f[3].dist>=sq(2*Q) && f[4].dist>=sq(2*Q))
        return isolated<0>(f[0],tables,kick)+isolated<5>(f[5],tables,kick);
    if (plateau(f)) v=path_change<true>(f,coeff+34,0,kick);
    else
#endif
    {
        v=evaluate(f,tables,kick);
        v+=saddle(f,0,coeff,kick);
        v+=saddle(f,1,coeff,kick);
        v+=path_change(f,coeff+34,v,kick);
    }
    return v+(escape ? escape_term(f,kick) : 0);
}
} // namespace

// Relative positions only for the off-ledger section quadrature.
extern "C" int sections26(int samples,const L* positions,const L* tables,const L* coeff,L* result,int law) {
    if (samples<0 || samples>1000000 || !positions || !result || !params26(tables,coeff)
        || (law!=20 && law!=26)) return -1;
    for (int i=0;i<samples;i++) {
        Pair f[6]{};
        bool overlap=false;
        for (int k=0;k<12;k++) if (magnitude(positions[12*i+k])>10*Q) return -2;
        for (int e=0;e<6;e++) {
            f[e].read(positions+12*i,e);
            if (f[e].dist<sq(Q/8)) overlap=true;
        }
        L kick[12]{};
        result[i]=overlap ? 0 : potential26(f,tables,coeff,kick,law==26);
    }
    return 0;
}

// No continuation. Same 13 counters as carbon_fa. Optional fixed step count.
extern "C" int carbon26(L* x,L* p,const L* tables,int mode,int limit,int wait,L* out,const L* coeff) {
    if (!x || !p || !out || mode<0 || mode>600000 || limit<1 || limit>2000000 ||
        wait<1 || wait>600000 || !params26(tables,coeff)) return -1;
    Observer judge;
    Pair f[6]{};
    I initial=0,drift=0;
    for (int t=0;;t++) {
        for (int k=0;k<12;k++)
            if (x[k]<1024*Q || x[k]>=3072*Q || magnitude(p[k])>=(I(1)<<52)) return -2;
        for (int e=0;e<6;e++) {
            f[e].read(x,e);
            if (f[e].dist<sq(Q/8)) return -3;
        }
        int status=judge.update(t,f,x,p,limit,wait);
        L kick[12]{};
        L v=potential26(f,tables,coeff,kick,true);
        I energy=v+kinetic<mass[0]>(p,kick)+kinetic<mass[1]>(p+3,kick+3)
                  +kinetic<mass[2]>(p+6,kick+6)+kinetic<mass[3]>(p+9,kick+9);
        if (!t) initial=energy;
        drift=std::max(drift,magnitude(energy-initial));
        if (drift>std::numeric_limits<L>::max() || magnitude(initial)>std::numeric_limits<L>::max()) return -4;
        if (mode ? t==mode : status>=0) {
            out[0]=t; out[1]=mode ? -1 : status; out[2]=judge.contact;
            out[3]=judge.occupied; out[4]=judge.longest; out[5]=judge.spells;
            out[6]=judge.first; out[7]=judge.running; out[8]=judge.links;
            out[9]=v; out[10]=L(drift); out[11]=judge.since; out[12]=L(initial);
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
