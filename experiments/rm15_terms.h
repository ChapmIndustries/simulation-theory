#pragma once
// Include after rm15_adaptive.h. Inputs x,y in [0,2^96], |p| < 2^111.
namespace { namespace fit {
inline void quick_xy(I x,I y,Limb *w) {
    Limb a[]={Limb(x),Limb(x>>64)}, b[]={Limb(y),Limb(y>>64)};
    mpn_mul_n(w,a,b,2);
}

// Divide the magnitude by 1000 * 2^(64*k+s). Lower words can only
// change rounding when the retained remainder is exactly half.
template<int k,int s> inline I quick_round(const Limb *a,bool neg) {
    constexpr I d=I(1000)<<s;
    I hi=(I(a[k+1])<<64)+a[k], q=hi/d, r=hi%d;
    if (2*r==d) {
        Limb up=Limb(q&1);
        for (int i=0;i<k;i++) up|=a[i];
        q+=(up!=0);
    } else q+=(2*r>d);
    return neg ? -q : q;
}

inline I quick_star(I x,I y,I p) {
    I m=p<0 ? -p : p;
    Limb xy[4], b[]={Limb(m),Limb(m>>64)}, a[6];
    quick_xy(x,y,xy);
    mpn_mul(a,xy,4,b,2);  // magnitude < 2^303
    return quick_round<3,37>(a,p<0);  // 3*96 - 59 = 229
}

inline I quick_mixed(I x,I y) {
    const I z=(I(1)<<96)-y, u=1996*z;
    Limb pos[]={0,Limb(u)<<32,Limb(u>>32),Limb(u>>96)};
    Limb sub[]={0,0,0,139}, z2[4], poly[4], xy[4], a[8];
    quick_xy(z,z,z2);
    mpn_addmul_1(sub,z2,4,406);
    bool neg=mpn_cmp(pos,sub,4)<0;
    mpn_sub_n(poly,neg?sub:pos,neg?pos:sub,4);
    quick_xy(x,y,xy);
    mpn_mul_n(a,xy,poly,4);  // magnitude < 2^395
    return quick_round<5,5>(a,neg);  // 4*96 - 59 = 325
}
}} // namespace fit
