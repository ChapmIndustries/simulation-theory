// Included inside Box in mixed_box.cpp. Only CH4 + H, O, OH inventories.
// At most one promoted edge (C-O). No pi rationing is then needed:
// its demand never exceeds either offer. All derivatives use Q40.
bool ordered=false, shared=false;
L ah=0,ao=0,water=0,depthCO=0,sigma=0,piCO=0;
int units(int t) const { return ordered && t==7 ? 1 : nu[t]; }
int type(int i) const { return kind[sp[rows[i].a]][sp[rows[i].b]]; }

struct Weight {
    L x=0;
    L g[21]{};
    Weight scale(L c) const {
        Weight w{mul(c,x)};
        for(int i=0;i<21;i++) if(g[i]) w.g[i]=mul(c,g[i]);
        return w;
    }
    Weight operator+(const Weight& v) const {
        Weight w{x+v.x};
        for(int i=0;i<21;i++) w.g[i]=g[i]+v.g[i];
        return w;
    }
    Weight operator-(const Weight& v) const {return *this+v.scale(-F);}
    Weight operator*(const Weight& v) const {
        Weight w=scale(v.x)+v.scale(x);
        w.x=mul(x,v.x);
        return w;
    }
};
static Weight smooth(const Weight& a){
    if(a.x<=0) return {};
    if(a.x>=F) return {F};
    auto w=a.scale(6*mul(a.x,F-a.x));
    w.x=mul(mul(a.x,a.x),3*F-2*a.x);
    return w;
}
Weight contact(int e) const {
    int t=type(e);
    L width=off[t]-inner[t], dd=off[t]*Q-100*rows[e].p.r;
    if(dd<=0) return {};
    if(dd>=width*Q) return {F};
    Weight a{nearest(I(dd)*F,width*Q)};
    a.g[e]=nearest(-100*F,width);
    return smooth(a);
}
L extra[21]{};
// Derivatives through local slots. The HO norm ignores CO, not vice versa.
L promoted(int e,L baseShare){
    auto& a=rows[e];
    Weight freeC{4*F},freeO{2*F},lig;
    each(0,[&](int f){if(f!=e){auto u=contact(f); freeC=freeC-u; lig=lig+u;}});
    each(5,[&](int f){if(f!=e){auto u=contact(f); freeO=freeO-u; lig=lig+u;}});
    Weight one{F}, mix=smooth(lig);
    Weight support=smooth(freeC)*smooth(freeO);
    Weight want=smooth(freeC-one)*smooth(freeO-one);
    Weight depth=Weight{sigma}+want.scale(piCO);
    L t=root(I(depth.x)*F*F/depthCO);
    Weight amp=depth.scale(rm27::n(I(F)*F*F,2*I(depthCO)*t));
    amp.x=t;
    Weight target=support*amp;
    L gain=F-mix.x;
    if(a.p.norm){
        factor[e]+=mul(gain,2*baseShare)+mul(mix.x,target.x);
        auto subtract=[&](int f){
            L ratio=nearest(I(rows[f].p.a)*F,a.p.norm);
            factor[f]-=mul(gain,mul(ratio,mul(baseShare,baseShare)));
        };
        each(0,subtract);
        each(5,[&](int f){if(f!=e) subtract(f);});
    }
    for(int f=0;f<int(rows.size());f++){
        extra[f]-=mul(a.p.a,mul(target.x-baseShare,mix.g[f]));
        extra[f]-=mul(a.p.a,mul(mix.x,target.g[f]));
    }
    return baseShare+mul(mix.x,target.x-baseShare);
}

I abstraction(){
    Weight one{F},total;
    int cx[7]={-1,-1,-1,-1,-1,-1,-1};
    each(0,[&](int e){cx[rows[e].b]=e;});
    bool any=false;
    each(0,[&](int e){
        int h=rows[e].b;
        if(sp[h]!=0) return;
        each(h,[&](int f){
            if(f==e) return;
            int x=rows[f].a+rows[f].b-h;
            if(cx[x]>=0 && 100*rows[cx[x]].p.r<=inner[type(cx[x])]*Q) return;
            Weight vacant=cx[x]<0?one:one-contact(cx[x]);
            Weight y=contact(f);
            Weight peak=(y*y)*(y*(one-y));
            Weight term=peak.scale(nearest(256*(sp[x]?ao:ah),27));
            if(sp[x]){
                Weight other;
                each(x,[&](int k){if(k!=f && type(k)==1) other=other+contact(k);});
                term=term+smooth(other)*(y.scale(water)-term);
            }
            total=total+(contact(e)*vacant)*term;
            any=true;
        });
    });
    if(any) for(int e=0;e<int(rows.size());e++) if(total.g[e]){
        auto& a=rows[e];
        radial(a.a,a.b,a.p.d,a.p.r,total.g[e]);
    }
    return total.x;
}
