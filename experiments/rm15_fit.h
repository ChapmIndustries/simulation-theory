#pragma once
// Integer graph-coordinate derivatives for the fitted surfaces.
// QCT has <=2 H for the five-site case and <=3 H in total.
#include "rm15_adaptive.h"
#include "rm15_terms.h"

namespace {
namespace fit {
constexpr I F=I(1)<<96;
constexpr long cutoff[]={140,168,200};
constexpr int radius[]={74144,96966,120752,133100,145180};
constexpr int depth[]={4478,4411,5117,2789,2114};
constexpr int alpha[]={200,230,255,255,255};
constexpr int onset[]={105,125,160};
constexpr I round_div(I x,I d) {
    I q=x/d, r=(x%d)*2;
    return q+(r>d || (r==d && (q&1)))-(r< -d || (r== -d && (q&1)));
}
I round_z(const Z& x,const Z& d) {
    return CoreTable::Cubic::unpack(nearest(x,d));
}
I units(I x) {
    return (x+((I(1)<<36)-1)+((x>>37)&1))>>37;
}
I root(I s) {
    if (!s) return 0;
    Limb a[]={0,0,Limb(s),Limb(s>>64)}, b[2];
    mpn_sqrtrem(b,nullptr,a,a[3]?4:3);
    return (I(b[1])<<64)+b[0];
}
// Floor g^2/F or nearest-even. g < 32F even at r=0 for the bare
// OO well. Conditional peroxide may reach 41F. No 128-bit square.
I sq96(I g,bool even=false) {
    using D=unsigned __int128;
    D l=Limb(g), h=D(g)>>64, a=l*l, m=2*h*l+(a>>64);
    I v=I(h*h*(D(1)<<32)+(m>>32));
    if (even && (m&(D(1)<<31)) && (Limb(a) || (m&0x7fffffff) || (v&1))) ++v;
    return v;
}
struct Well { I val,w; };
Well well(int k,I r,I t) {
    if (!t) return {};
    I dr=r-round_div(radius[k]*F,100000);
    I g=F-round_div(alpha[k]*dr,102400);
    for(int i=0;i<10;i++) g=sq96(g);
    I diff=g<F?F-g:g-F;
    I loss;
    if(t==F) loss=sq96(diff,true);
    else {
        Limb a[4],h[]={Limb(t),Limb(t>>64)},p[6];
        quick_xy(diff,diff,a);
        mpn_mul(p,a,4,h,2);
        loss=(I(p[4])<<64)+p[3];
        constexpr Limb half=Limb(1)<<63;
        loss+=p[2]>half || (p[2]==half && (p[0] || p[1] || (loss&1)));
    }
    return {round_div(depth[k]*(loss-t),1000),dr<=0?t:t-loss};
}
V neg(V d) {return {-d[0],-d[1],-d[2]};}
// Round (x*y/F + base)/2^shift once, never round the product first.
I fused(I x,I y,I base=0,int shift=0) {
    bool neg=y<0;
    if(neg) y=-y;
    Limb u[]={Limb(x),Limb(x>>64)}, v[]={Limb(y),Limb(y>>64)}, p[4];
    mpn_mul_n(p,u,v,2);
    I hi=I(p[3])*(I(1)<<96)+(I(p[2])<<32)+(p[1]>>32);
    I low=(I(Limb(p[1])&0xffffffff)<<64)+p[0];
    if(neg) { hi=-hi-(low!=0); if(low) low=F-low; }
    hi+=base;
    if(!shift) return hi+(low>F/2 || (low==F/2 && (hi&1)));
    I q=hi>>shift, r=hi-q*(I(1)<<shift), half=I(1)<<(shift-1);
    return q+(r>half || (r==half && (low || (q&1))));
}
I bend(V a,V c) {
    I aa=std::max(I(1)<<60,square(a)), bb=std::max(I(1)<<60,square(c));
    Limb x[]={Limb(aa),Limb(aa>>64)},y[]={Limb(bb),Limb(bb>>64)},p[4],l[2]{};
    mpn_mul_n(p,x,y,2);
    mpn_sqrtrem(l,nullptr,p,p[3]?4:p[2]?3:2);
    I d=dot9(a,c), h=d<0?-d:d;
    Limb n[]={0,Limb(h)<<32,Limb(h>>32)}, q[3]{}, r[2]{};
    mpn_tdiv_qr(q,r,0,n,3,l,l[1]?2:1);
    I m=(I(q[1])<<64)+q[0], twice=2*((I(r[1])<<64)+r[0]), den=(I(l[1])<<64)+l[0];
    m+=twice>den || (twice==den && (m&1));
    I e=(d<0?-m:m)-round_div(-250380004*F,1000000000);
    if(e<0) e=-e;
    return fused(2*e,e);
}
// Exact projected dot products without per-probe mpz allocation. All
// vectors are halo edges (<2.01 Q), so each dot has magnitude <2^67.
using D128=unsigned __int128;
struct Gram {
    D128 lo;
    I hi;
    static Gram product(I x,I y) {
        I a=x>>64,b=y>>64;
        D128 p=D128(Limb(x))*Limb(y);
        I m=I(p>>64)+a*Limb(y)+b*Limb(x);
        return {Limb(p)+(D128(m)<<64),a*b+(m>>64)};
    }
    Gram operator-(Gram b) const {
        return {lo-b.lo,hi-b.hi-(lo<b.lo)};
    }
    void norm(Limb* dst) const {
        D128 low=hi?lo:std::max(lo,D128(1)<<120);
        dst[0]=Limb(low); dst[1]=Limb(low>>64); dst[2]=Limb(hi);
    }
};
I twist(V a,V c,V u) {
    I d=square(u), l=dot9(a,u), r=dot9(c,u);
    Limb x[3],y[3],p[6],m[3]{};
    (Gram::product(square(a),d)-Gram::product(l,l)).norm(x);
    (Gram::product(square(c),d)-Gram::product(r,r)).norm(y);
    mpn_mul_n(p,x,y,3);
    // Floor each Gram norm at 2^120. Product in [2^240,2^268).
    mpn_sqrtrem(m,nullptr,p,p[4]?5:4);
    Gram g=Gram::product(dot9(a,c),d)-Gram::product(l,r);
    bool neg=g.hi<0;
    if(neg) g={-g.lo,-g.hi-(g.lo!=0)};
    Limb n[]={0,Limb(g.lo)<<32,Limb(g.lo>>32),Limb(g.lo>>96)+(Limb(g.hi)<<32)};
    Limb q[3]{},rem[3]{};
    mpn_tdiv_qr(q,rem,0,n,4,m,m[2]?3:2);
    mpn_lshift(rem,rem,3,1);
    int cmp=mpn_cmp(rem,m,3);
    I t=(I(q[1])<<64)+q[0];
    t+=cmp>0 || (cmp==0 && (t&1));
    I e=(neg?-t:t)-round_div(-401947777*F,1000000000);
    if(e<0) e=-e;
    quick_xy(e,e,p);
    I upper=(I(p[3])<<96)+(I(p[2])<<32)+(p[1]>>32);
    I w=upper/10,z=upper%10;
    return w+(z>5 || (z==5 && (p[0] || (p[1]&0xffffffff) || (w&1))));
}

// Accumulate signed x*y*v exactly before the single nearest-even
// conversion from S^3 to U. The two occupancies are <=2^96 and
// |v| < 2^114 even on the repulsive core. < 25 terms fit in 319 bits.
struct OxygenSum {
    Limb total[5]{};
    void add(I x,I y,I v) {
        bool neg=v<0;
        if(neg) v=-v;
        Limb ab[4],c[]={Limb(v),Limb(v>>64)},p[6];
        quick_xy(x,y,ab);
        mpn_mul(p,ab,4,c,2);
        if(neg) mpn_sub_n(total,total,p,5);
        else mpn_add_n(total,total,p,5);
    }
    I rounded() const {
        // Discard 192 low bits, preserving a sticky bit to resolve
        // exact halves at the remaining 37-bit rounding boundary.
        bool sticky=total[0] || total[1] || total[2];
        return units(I((D128(total[4])<<64)|total[3]|Limb(sticky)));
    }
};
struct Arc {
    int i,j,k;
    V d;
    Well row;
    I r,t;
    V arm(int h) const {return i==h?neg(d):d;}
    void update(I s) {
        r=root(s);
        t=Old::weight(100*r,onset[k],cutoff[k]);
        row=well(k,r,t);
    }
};
// RM-17 scalar patch coordinates. P is the energy quantum denominator.
// Components in [-P,P], radii < 2.01 P. All gated lengths are away
// from the repulsive cores. A product of two P-scaled values fits I
// whenever their real product has magnitude below 512.
constexpr I P=I(1)<<59;
constexpr I at(I n,I scale=1000000) { return round_div(n*P,scale); }
constexpr I mul(I x,I y) { return round_div(x*y,P); }
I fall(I r,int l,int h) { return units(Old::weight(100*r,l,h)); }
V unit(const Arc& e,int i) {
    V d=e.arm(i);
    for(long& x:d) x=long(round_z(signed_z(x) << 123,wide(std::max(e.r,F/4))));
    return d;
}
I strain(V d) {
    I r=100*root(square(d));
    return Old::weight(r,74,96)+round_div(35*(F-Old::weight(r,101,130)),100);
}
I pressure(I r,V u,V v) {
    I x=strain(u), y=strain(v), active=x+y-fused(x,y);
    return round_z(5*wide(active)*wide(Old::weight(100*r,115,165)),2*S);
}

// RM-19. S=F for each well. Only nonnegative operands enter the
// variable divisor. Their products need four limbs, never a double.
I ratio_product(I a,I b,I d) {
    Limb n[4],den[]={Limb(d),Limb(d>>64)},q[3]{},r[2]{};
    quick_xy(a,b,n);
    need(den[1]!=0);
    mpn_tdiv_qr(q,r,0,n,4,den,2);
    need(!q[2] && !(q[1]>>63));
    I v=(I(q[1])<<64)+q[0], twice=2*((I(r[1])<<64)+r[0]);
    return v+(twice>d || (twice==d && (v&1)));
}
I coupled_well(I r,I w,I left,I right) {
    I excess=left+right+round_div(8822*F,1000);
    if(excess<=0 || !w) return 0;
    constexpr I k=round_div(3736*F,1000);
    I d=ratio_product(excess,excess,excess+round_div(10*F,1000));
    I p=ratio_product(k,d,k+d);
    return fused(w,fused(p,2*Old::weight(100*r,120,170)-F));
}
struct Model {
    Arc a[10];
    int count=0, size[5]{}, adj[5][4], sp[5];
    bool transfer, saddle, coupled;
    int spin=0;
    // RM-21. Only prepared H | HOO launches have a nonzero tag.
    // Read updated Arc rows on every probe, including taper-only arcs.
    I spin_energy() const {
        I gate=0, hh=0, oh=0;
        for(int i=0;i<count;i++) {
            const Arc& e=a[i];
            if(e.k==2) gate=units(e.t);
            else if(e.k==0) hh=units(e.row.w);
            else if(e.i==(spin==1?1:0)) oh+=units(e.row.w);
        }
        return spin==1 ? mul(mul(at(265,1000),gate),mul(hh,oh))
                       : mul(mul(at(5105,1000),gate),oh);
    }
    I surface(int hh,int oh,int h,int o,int spectator) const {
        const Arc& x=a[hh]; const Arc& y=a[oh];
        const V u=unit(x,h),v=unit(y,o);
        const I p=x.row.w,q=y.row.w;
        I old=units(x.row.val)+units(y.row.val)+at(4478,1000)
              +quick_mixed(p,q)+quick_star(p,q,4800*F);
        I target,err=0;
        if(spectator<0) {
            I dx=units(x.r)-at(890076), dy=units(y.r)-at(1217637);
            I axial=dx+round_div(60*dy,100);
            target=at(591000)+8*mul(axial,axial)-6*mul(dy,dy);
            for(int k=0;k<3;k++) {I d=u[k]-v[k]; err+=d*d;}
        } else {
            const Arc& z=a[spectator]; const V w=unit(z,o);
            old+=units(z.row.val)+at(4411,1000)
                 +quick_star(q,z.row.w,1000*bend(z.arm(o),y.arm(o))-691*F);
            I dx=units(x.r)-at(829000),dy=units(y.r)-at(1329000);
            I axial=dx+round_div(48*dy,100);
            target=at(243706)+8*mul(axial,axial)-4*mul(dy,dy);
            I dz=units(z.r)-at(968000),dc=round_div(dot9(v,w),P)+at(123601477,1000000000);
            target+=22*mul(dz,dz)+2*mul(dc,dc);
            for(int k=0;k<3;k++) {
                I d=u[k]-round_div(I(992110747)*v[k]+I(297993079)*w[k],1000000000);
                err+=d*d;
            }
        }
        return target+round_div(err,5*P)-old;
    }
    I patch(int hh,int oh,int h,int o) const {
        I x=a[hh].r,y=a[oh].r;
        I wt=mul(P-fall(x,50,68),fall(x,101,131));
        wt=mul(wt,mul(P-fall(y,101,119),fall(y,141,167)));
        if(!wt) return 0;
        I block=0,arms[4]; int ids[4],n=0;
        for(int l=0;l<size[h];l++) {
            int id=adj[h][l];
            if(id!=hh && id!=oh) block=std::max(block,units(a[id].row.w));
        }
        for(int l=0;l<size[o];l++) {
            int id=adj[o][l];
            if(id==oh) continue;
            const Arc& e=a[id];
            if(e.k==2) block=std::max(block,fall(e.r,160,200));
            else if(e.i+e.j-o==a[hh].i+a[hh].j-h)
                block=std::max(block,fall(e.r,109,155));
            else {
                ids[n]=id;
                arms[n++]=mul(P-fall(e.r,60,80),fall(e.r,109,155));
            }
        }
        wt=mul(wt,P-block);
        if(!wt) return 0;
        I total=0;
        for(int t=-1;t<n;t++) {
            I other=0;
            for(int j=0;j<n;j++) if(j!=t) other=std::max(other,arms[j]);
            I gate=mul(wt,P-other);
            if(t>=0) gate=mul(gate,arms[t]);
            if(gate) total+=mul(gate,surface(hh,oh,h,o,t<0?-1:ids[t]));
        }
        return total;
    }
    // Cache topology only. The varied arm can be a blocker or spectator.
    struct Mixed {int hh,oh,h,o;};
    Mixed mixed[12];
    int nm=0;
    void collect() {
        for(int l=0;l<count;l++) if(a[l].k==0) {
            for(int h:{a[l].i,a[l].j}) for(int j=0;j<size[h];j++) {
                int oh=adj[h][j];
                if(a[oh].k==1) {
                    need(nm<12);
                    mixed[nm++]={l,oh,h,a[oh].i+a[oh].j-h};
                }
            }
        }
    }
    I star(int i,int varied) const {
        I sum=0;
        const Arc& e=a[varied];
        I x=e.row.w;
        if(!x) return 0;
        for(int h=0;h<size[i];h++) {
            int g=adj[i][h];
            if(g==varied) continue;
            const Arc& b=a[g];
            I y=b.row.w;
            if(!y) continue;
            if(!sp[i]) {
                bool mix=e.k+b.k==1;
                sum+=quick_star(x,y,(mix?4800:5000)*F);
                if(mix && transfer) sum+=e.k?quick_mixed(y,x):quick_mixed(x,y);
            } else if(e.k==2 && b.k==2) sum+=quick_star(x,y,5800*F);
            else if(e.k==1 && b.k==1) {
                static const Z den=1000*cube/U;
                sum+=quick_star(x,y,1000*bend(e.arm(i),b.arm(i))-691*F);
                for(int l=h+1;l<size[i];l++) {
                    int q=adj[i][l];
                    if(q!=varied && a[q].k==1)
                        sum+=round_z(6500*wide(x)*wide(y)*wide(a[q].row.w),den);
                }
            }
        }
        return sum;
    }
    struct Choice {int h; I w; V v; I ang, bare;};
    int choices(int o, Choice* out,V axis) const {
        int ids[4], m=0, nc=0;
        for(int l=0;l<size[o];l++) {
            int id=adj[o][l];
            if(a[id].k==1 && a[id].row.w) ids[m++]=id;
        }
        // Only cases with <=2 H can contain an OO edge.
        need(m<=2);
        for(int l=-1;l<m;l++) {
            auto weight=[&](int q) {
                I x=a[ids[q]].row.w;
                return l==q?x:F-x;
            };
            I w=!m ? F : m==1 ? weight(0) : fused(weight(0),weight(1));
            if(!w) continue;
            if(l<0) out[nc++]={-1,w,{},0,0};
            else {
                const Arc& e=a[ids[l]];
                V arm=e.arm(o);
                out[nc++]={e.i+e.j-o,w,arm,bend(arm,axis),e.row.val};
            }
        }
        return nc;
    }
    I oxygen(const Arc& e) const {
        I raw=e.row.val;
        if(!e.row.w) return units(raw);
        int h=-1, m=0;
        for(int o:{e.i,e.j}) for(int g=0;g<size[o];g++) {
            int f=adj[o][g];
            if(a[f].k==1 && a[f].row.w) {h=f; ++m;}
        }
        if(!m) return units(raw);
        V axis=neg(e.d);
        Well w=well(3,e.r,e.t);
        if(m==1) {
            const Arc& arm=a[h];
            int o=sp[arm.i]?arm.i:arm.j;
            I ang=bend(arm.arm(o),e.arm(o));
            return fused(arm.row.w,w.val-raw+fused(w.w,ang),raw,37);
        }
        I core=raw+round_div(5117*e.row.w,1000);
        OxygenSum total;
        total.add(F,F,core);
        Choice left[5],right[5];
        int nl=choices(e.i,left,axis),nr=choices(e.j,right,e.d);
        for(int l=0;l<nl;l++) for(int r=0;r<nr;r++) {
            auto& u=left[l]; auto& v=right[r];
            if(u.h==v.h) {
                if(u.h<0) total.add(u.w,v.w,raw-core);
                continue;
            }
            bool both=u.h>=0 && v.h>=0;
            Well q=both?well(4,e.r,e.t):w;
            I ang=u.ang+v.ang;
            if(both) {
                ang+=twist(u.v,v.v,axis);
                if(saddle) {
                    ang=round_div(ang,2);
                    q.val+=pressure(e.r,u.v,v.v);
                } else if(coupled) q.val+=coupled_well(e.r,q.w,u.bare,v.bare);
            }
            total.add(u.w,v.w,q.val-core+fused(q.w,ang));
        }
        return total.rounded();
    }
    I value(int id) const {
        const Arc& e=a[id];
        I sum=e.k==2?oxygen(e):units(e.row.val);
        if(spin) sum+=spin_energy();
        for(int l=0;l<nm;l++) {
            auto [hh,oh,h,o]=mixed[l];
            if(e.i==h || e.j==h || e.i==o || e.j==o) sum+=patch(hh,oh,h,o);
        }
        for(int i:{e.i,e.j}) if(size[i]>1) {
            sum+=star(i,id);
            if(e.k==1 && sp[i]) for(int l=0;l<size[i];l++) {
                auto& b=a[adj[i][l]];
                if(b.k==2) sum+=oxygen(b);
            }
        }
        return sum;
    }
    void eval(int n,const int* species,const V* x,V* kick,int law,int multiplicity=0) {
        spin=multiplicity;
        transfer=law>=9; saddle=law==10; coupled=law==11;
        for(int i=0;i<n;i++) {
            sp[i]=species[i]; kick[i]={};
            for(int j=i+1;j<n;j++) {
                int k=sp[i]+species[j];
                V d;
                for(int l=0;l<3;l++) d[l]=x[i][l]-x[j][l];
                I s=square(d), c=cutoff[k]*Q+100;
                if(10000*s>c*c) continue;
                adj[i][size[i]++]=adj[j][size[j]++]=count;
                auto& e=a[count++];
                e.i=i; e.j=j; e.k=k; e.d=d;
                e.update(s);
            }
        }
        if(saddle) collect();
        for(int f=0;f<count;f++) {
            auto& e=a[f]; Arc save=e;
            I s=square(e.d);
            for(int k=0;k<3;k++) {
                long v=save.d[k];
                e.d[k]=v-1; e.update(s-2*v+1);
                I j=value(f);
                e.d[k]=v+1; e.update(s+2*v+1);
                j-=value(f);
                I l=kick[e.i][k]+j, r=kick[e.j][k]-j;
                need(l>=LONG_MIN && l<=LONG_MAX && r>=LONG_MIN && r<=LONG_MAX);
                kick[e.i][k]=long(l); kick[e.j][k]=long(r);
                e.d[k]=v;
            }
            e=save;
        }
    }
};
} // namespace fit
} // namespace
