// Optional bulk RA02 tape builder for RM-26, little-endian Linux.
// Uses the installed libsodium personalization API. No new PRF or distribution.
// The Python draw_row path has no dependency on this accelerator.
#include <array>
#include <cstdint>
#include <cstring>
#include <gmpxx.h>

extern "C" int crypto_generichash_blake2b_salt_personal(
    unsigned char*, size_t, const unsigned char*, unsigned long long,
    const unsigned char*, size_t, const unsigned char*, const unsigned char*);

namespace {
using U = __uint128_t;
using L = uint64_t;
constexpr L kb = 100000000000000ULL;
mpz_class wide(U x) {
    mpz_class v;
    mpz_import(v.get_mpz_t(),1,1,sizeof x,0,0,&x);
    return v;
}
U threshold(U num,U den) {
    mpz_class w=(mpz_class(1)<<224)-((wide(num)<<144)/wide(den));
    for(int j=0;j<80;j++) w=(w*w)>>224;
    w >>= 96;
    U out=0;
    mpz_export(&out,nullptr,1,sizeof out,0,0,w.get_mpz_t());
    return out;
}
struct Sampler {
    U den;
    L radius;
    std::array<U,25602> grid{};
    explicit Sampler(L mass,L t) {
        den=U(16)*mass*(U(1)<<59)*8617333262ULL*t;
        mpz_class r=wide(den)*200/(16*kb);
        mpz_sqrt(r.get_mpz_t(),r.get_mpz_t());
        radius=r.get_ui();
        // Grid zero is handled explicitly (its true threshold is 2^128).
        for(unsigned i=1;i<grid.size();i++) grid[i]=threshold(i,512);
    }
    bool accept(int64_t d,U u) const {
        // In the registered range d^2 * 1e14 <= 50*den < 2^128.
        U num=U(__int128_t(d)*d)*kb;
        unsigned k=unsigned(num/(den>>9)); // den divisible by 512
        if(k && u>=grid[k]) return false;
        if(u<grid[k+1] || num==0) return true;
        return u<threshold(num,den);
    }
    int64_t draw(L seed,L tick,L i,unsigned axis) const {
        unsigned char input[32],salt[16]={},person[16]="RA02-normal";
        std::memcpy(input,&seed,8); std::memcpy(input+8,&tick,8);
        std::memcpy(input+16,&i,8); std::memcpy(input+24,&axis,4);
        L n=2*radius+1;
        U last=~U(0)-(U(0)-n)%n;
        for(unsigned attempt=0;attempt<4096;attempt++) {
            std::memcpy(input+28,&attempt,4);
            U out[2];
            if(crypto_generichash_blake2b_salt_personal(reinterpret_cast<unsigned char*>(out),32,
                   input,32,nullptr,0,salt,person)) return INT64_MIN;
            if(out[0]>last) continue;
            int64_t d=2*(int64_t(out[0]%n)-int64_t(radius));
            if(accept(d,out[1])) return 8*d;
        }
        return INT64_MIN;
    }
};
}
// Permanent nitrogen IDs precede oxygen. Capacity is in int64 components.
extern "C" int air_draw_batch(L temp,L seed,L phases,L atoms,L n_nitrogen,
                              L capacity,int64_t* out){
    if((temp!=2500 && temp!=3000) || !out || !atoms || atoms>4096 ||
       n_nitrogen>atoms || !phases || phases%16 || phases>65536 ||
       capacity<3*atoms*(phases/16)) return -1;
    Sampler nitrogen(14339,temp),oxygen(16383,temp);
    for(L t=0;t<phases;t+=16) for(L i=0;i<atoms;i++) for(unsigned a=0;a<3;a++){
        *out=(i<n_nitrogen?nitrogen:oxygen).draw(seed,t/8,i,a);
        if(*out++==INT64_MIN) return -2;
    }
    return 0;
}
extern "C" int air_draw(L temp,int64_t* out){
    return air_draw_batch(temp,30260000+temp,8192,2240,1580,3*2240*512,out);
}

// RM-35. Sparse ordered triads, fixed T=4500 K. Even for O,
// 50 * den < 2^128 here. Do not widen T without widening the numerator.
extern "C" int air_draw_triad(L seed,L tick,L i,L j,L k,unsigned mask,int64_t* out){
    if(!out || tick%16 || mask>7 || i==j || i==k || j==k) return -1;
    static const Sampler nitrogen(14339,4500), oxygen(16383,4500);
    const L ids[] = {i,j,k};
    for(unsigned id=0;id<3;id++) for(unsigned a=0;a<3;a++){
        *out=(mask&(1U<<id)?nitrogen:oxygen).draw(seed,tick/8,ids[id],a);
        if(*out++==INT64_MIN) return -2;
    }
    return 0;
}
