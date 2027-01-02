// RM-50 research accelerator for the two centred, x-directed sources only.
// Scalar law and small-box differential checks in chemistry_em_3d.py and rm50.py.
#include <algorithm>
#include <array>
#include <cstdint>
#include <string>
#include <vector>

using I = int64_t;
using W = __int128_t;
constexpr I bound = I(1)<<56;

static inline I nearest(W a, I b) {
    W q = a/b, r = a%b;
    if (r < 0) { r += b; --q; }
    return I(q + (2*r > b || (2*r == b && (q&1))));
}

struct Site {
    int i, dx, dy, dz, lx, ly, lz;
    bool core, inside;
    Site(int n,int x,int y,int z) {
        int m=n*n, h=n/2;
        i=x+n*y+m*z;
        dx=x==n-1 ? 1-n : 1;
        dy=y==n-1 ? n-m : n;
        dz=z==n-1 ? m-m*n : m;
        lx=x==0 ? 1-n : 1;
        ly=y==0 ? n-m : n;
        lz=z==0 ? m-m*n : m;
        core=x==h && (y==h || y==h+1) && (z==h || z==h+1);
        inside=std::max({std::abs(x-h),std::abs(y-h),std::abs(z-h)})<=24;
    }
};

extern "C" int prepare(int n, I* f, I bias, I source) {
    if (n<6 || n>256 || n%2 || bias < -bound || bias > bound || source < 0 || source > bound) return 1;
    int m=n*n*n;
    std::vector<I> p(m), old(m);
    // All neighbours use the old level. Velocity damping leaves the
    // longitudinal projection unchanged. DC is annihilated by the curls.
    for (int t=0;t<6*n;t++) {
        int bad=0;
        #pragma omp parallel for reduction(|:bad) schedule(static)
        for(int z=0;z<n;z++) for(int y=0;y<n;y++) for(int x=0;x<n;x++) {
            Site s(n,x,y,z);
            int i=s.i;
            I lap=p[i+s.dx]+p[i-s.lx]+p[i+s.dy]+p[i-s.ly]+p[i+s.dz]+p[i-s.lz]-6*p[i];
            I v=nearest(W(4*(n-6))*(p[i]-old[i])+W(n)*(lap+(s.core?source:0)),4*n);
            old[i]=p[i]+v;
            if(old[i] < -bound || old[i] > bound) bad=1;
        }
        if (bad) return 2;
        p.swap(old);
    }
    std::fill(f,f+6*m,0);
    for(int z=0;z<n;z++) for(int y=0;y<n;y++) for(int x=0;x<n;x++) {
        Site s(n,x,y,z);
        int i=s.i;
        f[i]=bias+(s.core?source:0)+p[i+s.dy]+p[i-s.ly]+p[i+s.dz]+p[i-s.lz]-4*p[i];
        f[i+m]=p[i+s.dy-s.lx]-p[i-s.lx]-p[i+s.dy]+p[i];
        f[i+2*m]=p[i+s.dz-s.lx]-p[i-s.lx]-p[i+s.dz]+p[i];
    }
    return 0;
}

// Per x row |E|,|B| <= 2^54, n<=256. Largest term sum for a row is
// < 256*128*2^108. Fold each signed row into two wide base-2^64 sums.
constexpr I limit=I(1)<<54;
enum Stat {H, OUT, ROUNDING, EXT_ROUND, WORK, PX, PY, PZ, FX, FY, FZ, AX, AY, AZ, MEAN, COUNT};
using Stats=std::array<W,COUNT>;
struct Sums {
    Stats hi{},lo{};
    I peak=0;
    void add(const Stats& a) {
        for(int k=0;k<COUNT;k++) {
            hi[k]+=a[k]>>64;
            lo[k]+=uint64_t(a[k]);
        }
    }
};
static inline I quarter(I c) { return (c+1+((c>>2)&1))>>2; }

static inline std::array<I,3> curl(const I* e, int m, const Site& s) {
    int i=s.i;
    const I *a=e+i,*b=a+m,*c=b+m;
    return {c[s.dy]-*c-b[s.dz]+*b,a[s.dz]-*a-c[s.dx]+*c,b[s.dx]-*b-a[s.dy]+*a};
}
static inline W energy(const I *e, const I *b, const std::array<I,3>& k) {
    W t=0;
    for(int a=0;a<3;a++) t+=W(e[a])*e[a]+W(b[a])*(4*b[a]-k[a]);
    return t;
}

// Return OLD boundary statistics and this step's independent receipts.
// At the terminal boundary advance=0 measures only, without another step.
extern "C" int update(int n, I *f, const I *start, I charge, I current, int advance, W *out) {
    if (n<6 || n>256 || n%2 || std::abs(charge)>limit || std::abs(current)>limit) return 1;
    int m=n*n*n, h=n/2, bad=0;
    std::vector<Sums> sums(n);
    #pragma omp parallel for reduction(|:bad) schedule(static)
    for (int z=0;z<n;z++) {
        Sums local;
        for (int y=0;y<n;y++) {
            Stats a{};
            for (int x=0;x<n;x++) {
                Site s(n,x,y,z);
                int i=s.i;
                I e[3]={f[i],f[i+m],f[i+2*m]};
                I b[3]={f[i+3*m],f[i+4*m],f[i+5*m]};
                I rho=s.core ? charge : (x==h+1 && (y==h || y==h+1) && (z==h || z==h+1) ? -charge : 0);
                if (e[0]-f[i-s.lx]+e[1]-f[m+i-s.ly]+e[2]-f[2*m+i-s.lz]!=rho) bad|=2;
                a[MEAN]+=e[0];
                auto k=curl(f,m,s);
                a[H]+=energy(e,b,k);
                std::array<I,3> k0{};
                if (!s.inside) {
                    I de[3]={e[0]-start[i],e[1]-start[i+m],e[2]-start[i+2*m]};
                    k0=curl(start,m,s);
                    std::array<I,3> dk={k[0]-k0[0],k[1]-k0[1],k[2]-k0[2]};
                    a[OUT]+=energy(de,b,dk);
                }
                int d[3]={s.dx,s.dy,s.dz};
                for(int l=0;l<3;l++) {
                    local.peak=std::max<I>(local.peak,std::abs(k[l]));
                    int j=(l+1)%3, t=(l+2)%3;
                    I db=advance ? -quarter(k[l]) : 0;
                    I next=b[l]+db;
                    if(std::abs(next)>limit) bad|=4;
                    if(advance) {
                        f[i+(3+l)*m]=next;
                        I r=4*db+k[l];
                        a[ROUNDING]+=W(r)*(next+b[l]);
                        if (!s.inside) a[EXT_ROUND]+=W(r-k0[l])*(next+b[l]);
                    }
                    // B_l couples to E_t summed over a j-link pair and vice versa.
                    I pos=4*(e[t]+f[t*m+i+d[j]]), neg=4*(e[j]+f[j*m+i+d[t]]);
                    a[PX+j]+=W(b[l])*pos;
                    a[PX+t]-=W(b[l])*neg;
                    a[FX+j]+=W(db)*pos;
                    a[FX+t]-=W(db)*neg;
                }
            }
            local.add(a);
        }
        sums[z]=local;
    }
    if(bad) return bad;
    if(advance) {
        #pragma omp parallel for reduction(|:bad) schedule(static)
        for(int z=0;z<n;z++) {
            Sums local;
            for(int y=0;y<n;y++) {
                Stats a{};
                for(int x=0;x<n;x++) {
                    Site s(n,x,y,z);
                    int i=s.i;
                    I* b=f+3*m+i;
                    I lower[3]={s.lx,s.ly,s.lz};
                    for(int j=0;j<3;j++) {
                        int t=(j+1)%3, l=(j+2)%3;
                        I jl=(s.core && j==0) ? current : 0;
                        I de=b[l*m]-b[l*m-lower[t]]-b[t*m]+b[t*m-lower[l]]-jl;
                        I& v=f[j*m+i];
                        a[WORK]+=W(jl)*(2*v+de);
                        v+=de;
                        if(std::abs(v)>limit) bad|=8;
                        a[AX+t]-=W(4*de)*(b[l*m]+b[l*m-lower[t]]);
                        a[AX+l]+=W(4*de)*(b[t*m]+b[t*m-lower[l]]);
                    }
                }
                local.add(a);
            }
            for(int k=0;k<COUNT;k++) {
                sums[z].hi[k]+=local.hi[k];
                sums[z].lo[k]+=local.lo[k];
            }
        }
    }
    std::fill(out,out+2*COUNT+1,0);
    for(const auto& a:sums) {
        for(int k=0;k<COUNT;k++) {
            out[k]+=a.hi[k];
            out[k+COUNT]+=a.lo[k];
        }
        out[2*COUNT]=std::max(out[2*COUNT],W(a.peak));
    }
    return bad;
}
