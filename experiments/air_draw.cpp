// Optional bulk RA02 tape builder for RM-26, little-endian Linux.
// Original address-based draws use the installed libsodium personalization API.
// RM-38 uses the same RA02 integer law with a separate, seeded batch stream.
// The Python draw_row path has no dependency on this accelerator.
#include <array>
#include <cstdint>
#include <cstring>
#include <gmpxx.h>
#include <random>
#include <vector>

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

namespace {
// RM-38. Cover the RA02 acceptance region by equal-area integer rectangles.
// A rectangle has 2^32 consecutive axis indices and 2^122 ordinate words.
// At the closest index to zero, an upper grid endpoint bounds the WHOLE
// column by monotonicity. The final acceptance still uses the exact law.
struct BathBatch : Sampler {
    struct Tile { unsigned column; unsigned char row; bool interior; };
    std::vector<Tile> tiles;
    L limit;
    explicit BathBatch(L mass,L temp) : Sampler(mass,temp) {
        constexpr int64_t span=int64_t(1)<<32;
        for(unsigned col=0;L(col)*span<=2*radius;++col) {
            int64_t lo=col*span-int64_t(radius),hi=lo+span-1;
            int64_t near=lo>0?lo:(hi<0?hi:0);
            U num=U(__int128_t(near)*near)*4*kb;
            unsigned k=unsigned(num/(den>>9));
            U top=k?grid[k]-1:~U(0);
            // Even the far endpoint clears any tile marked interior.
            // The next grid threshold bounds the exact one from below.
            int64_t far=std::max(-lo,std::min(hi,int64_t(radius)));
            U edge=U(__int128_t(far)*far)*4*kb;
            unsigned full=unsigned(grid[unsigned(edge/(den>>9))+1]>>122);
            for(unsigned row=0;row<=unsigned(top>>122);++row)
                tiles.push_back({col,static_cast<unsigned char>(row),row<full});
        }
        limit=(L(1)<<32)-((L(1)<<32)%tiles.size());
    }
    int64_t sample(std::mt19937_64& gen) const {
        for(unsigned a=0;a<4096;++a) {
            L bits=gen();
            unsigned r=unsigned(bits>>32);
            if(r>=limit) continue;
            auto tile=tiles[r%unsigned(tiles.size())];
            int64_t x=(int64_t(tile.column)<<32)+uint32_t(bits)-int64_t(radius);
            if(x>int64_t(radius)) continue;
            U u=(U(tile.row)<<122) | (U(gen()&((L(1)<<58)-1))<<64);
            u|=gen();
            if(tile.interior || accept(2*x,u)) return 16*x;
        }
        return INT64_MIN;
    }
};
template<L T>
int bath_batch(L seed,unsigned mask,L n,int64_t* out) {
    static const BathBatch nitrogen(14339,T),oxygen(16383,T);
    std::mt19937_64 gen(seed);
    for(L i=0;i<n;++i) for(unsigned j=0;j<3;++j) {
        const auto& sampler=(mask&(1U<<j))?nitrogen:oxygen;
        for(unsigned k=0;k<3;++k) {
            *out=sampler.sample(gen);
            if(*out++==INT64_MIN) return -2;
        }
    }
    return 0;
}
}

// Caller owns 9*n int64_t words. Mask bit j selects nitrogen at position j.
extern "C" int air_ia_batch(L temp,L seed,unsigned mask,L n,int64_t* out) {
    if(!out || !n || n>65536 || mask>7) return -1;
    switch(temp) {
        case 2500: return bath_batch<2500>(seed,mask,n,out);
        case 3000: return bath_batch<3000>(seed,mask,n,out);
        case 3500: return bath_batch<3500>(seed,mask,n,out);
        case 4500: return bath_batch<4500>(seed,mask,n,out);
        default: return -1;
    }
}

namespace {
// Same distribution as air_ia_batch. Keep the grids shared across calls.
using S = int64_t;
using I = __int128_t;
inline U ia_sq(I x) {return U(x*x);}
inline bool ia_flux(const S* v, unsigned mask, L cut, int& error) {
    L a=(mask&1)?14339:16383;
    L d=((mask&2)?14339:16383)+((mask&4)?14339:16383);
    U r=0;
    for(int k=0;k<3;++k)
        r+=ia_sq(I(d)*v[k]-I(a)*(v[k+3]+v[k+6]));
    if(r>=ia_sq(I(a)*d*((L(1)<<30)+1))) error=-4;
    // floor(isqrt(r)/(a*d)) > cut
    return r>=ia_sq(I(a)*d*(cut+1));
}
struct Ratio {
    U n,d,skip;
    bool pass(std::mt19937_64& g) const {
        for (;;) {
            U x=U(g())<<64;
            x|=g();
            if(x>=skip) return x%d<n;
        }
    }
};
// meta[20][4] rows are (index in HA_CASES or -1, atom, first, second).
// Exactly one forward and one reverse reaction are possible per radical.
// In any batch, stop using draws after the first product and recompute
// that prefix with the same seed. Never use suffix data on the next state.
template<L T>
int ia_prepare(L seed,L n,const S* meta,const L* probs,S* u,L* report,
               S* forward,S* reverse,S* ft,S* rt) {
    static const BathBatch nit(14339,T),oxy(16383,T);
    std::mt19937_64 g(seed);
    constexpr unsigned masks[]={6,1,3,4}; // ONN, NOO, NNO, OON
    constexpr unsigned labels[]={2,3,4,4}; // N, O, N2, O2, NO
    Ratio ps[4]{};
    for(int j=0;j<4;++j) {
        U a=(U(probs[4*j])<<64)|probs[4*j+1], d=(U(probs[4*j+2])<<64)|probs[4*j+3];
        if(!d || a>d) return -2;
        ps[j]={a,d,(U(0)-d)%d};
    }
    int plus=-1,minus=-1;
    for(int j=0;j<20;++j) {
        const S* m=meta+4*j;
        if(m[0]<-1 || m[0]>3) return -2;
        for(int k=1;k<4;++k) if(m[k]<0 || m[k]>=41) return -2;
        if(m[0]>=0) {
            int& seen=m[0]>=2?minus:plus;
            if(seen>=0 && seen!=m[0]) return -2;
            seen=int(m[0]);
        }
    }
    std::fill_n(report,27,0);
    U p2[5]{};
    for(L tick=0;tick<n;++tick) {
        L r;
        do {r=g();} while (r<(L(0)-20)%20);
        unsigned slot=r%20;
        const S* m=meta+4*slot;
        if(m[0]<0) continue;
        unsigned j=unsigned(m[0]),mask=masks[j];
        ++report[j];
        if(!ps[j].pass(g)) continue;
        ++report[4+j];
        S v[9];
        unsigned atom=(mask&1)?0:1, dimer=labels[j];
        for(int z=0;z<(atom?1:8);++z) {
            for(unsigned i=0;i<3;++i) {
                const auto& grid=(mask&(1U<<i))?nit:oxy;
                for(int k=0;k<3;++k) {
                    v[3*i+k]=grid.sample(g);
                    if(v[3*i+k]==INT64_MIN) return -3;
                }
            }
            ++report[12+atom]; ++report[12+dimer];
            for(int k=0;k<3;++k) {
                p2[atom]+=ia_sq(v[k]);
                p2[dimer]+=ia_sq(v[k+3]+v[k+6]);
            }
        }
        for(int i=0;i<3;++i) std::copy_n(v+3*i,3,u+3*m[i+1]);
        int error=0;
        if(ia_flux(v,mask,g()>>34,error)) {
            L idx=report[8+j]++;
            std::copy_n(v,9,(j>=2?reverse:forward)+9*idx);
            (j>=2?rt:ft)[idx]=S(20*tick+slot);
        }
        if(error) return error;
    }
    for(int k=0;k<5;++k) {
        report[17+2*k]=L(p2[k]>>64);
        report[18+2*k]=L(p2[k]);
    }
    return 0;
}
}
// Buffers: 80 signed metadata, 16 unsigned probability limbs, 123 signed
// momenta, 27 unsigned counters/limbs, two 9*n and two n signed outputs.
extern "C" int air_ia_prepare(L temp,L seed,L n,const S* meta,const L* probs,
                             S* u,L* report,S* f,S* r,S* ft,S* rt) {
    if(n==0 || n>65536 || !meta || !probs || !u || !report || !f || !r || !ft || !rt) return -1;
    switch(temp) {
        case 2500: return ia_prepare<2500>(seed,n,meta,probs,u,report,f,r,ft,rt);
        case 3000: return ia_prepare<3000>(seed,n,meta,probs,u,report,f,r,ft,rt);
        case 3500: return ia_prepare<3500>(seed,n,meta,probs,u,report,f,r,ft,rt);
        case 4500: return ia_prepare<4500>(seed,n,meta,probs,u,report,f,r,ft,rt);
        default: return -1;
    }
}
