// RM-50 axial and RM-53 central-cell xyz sources. Both use the same receipts.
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
// In RM-53 the packet holds 8 signed densities and 3x8 outgoing currents,
// indexed by x+2y+4z relative to the lower corner. Unused links must be zero.
static inline int corner(int x, int y, int z, int h) {
    unsigned a=x-h, b=y-h, c=z-h;
    return (a|b|c)<2 ? int(a+2*b+4*c) : -1;
}

template<bool edge>
static int evolve(int n, I *f, const I *start, I charge, I current, int advance, W *out, const I *packet) {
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
                int u=corner(x,y,z,h);
                I rho=edge ? (u<0 ? 0 : packet[u]) :
                    (s.core ? charge : (x==h+1 && (y==h || y==h+1) && (z==h || z==h+1) ? -charge : 0));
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
                    I db=0;
                    if(advance) {
                        if constexpr(edge) {
                            db=quarter(e[t])-quarter(f[t*m+i+d[j]])+quarter(f[j*m+i+d[t]])-quarter(e[j]);
                        } else db=-quarter(k[l]);
                    }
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
    // No read of a neighbouring B until all writers have completed.
    // For RM-53 also scan the original B at the initial read-only probe.
    if(advance || edge) {
        #pragma omp parallel for reduction(|:bad) schedule(static)
        for(int z=0;z<n;z++) {
            Sums local;
            for(int y=0;y<n;y++) {
                Stats a{};
                for(int x=0;x<n;x++) {
                    Site s(n,x,y,z);
                    int i=s.i;
                    I* b=f+3*m+i;
                    if constexpr(edge) {
                        if (b[s.dx]-b[0]+b[m+s.dy]-b[m]+b[2*m+s.dz]-b[2*m]) bad|=16;
                        if (!advance) continue;
                    }
                    int u=corner(x,y,z,h);
                    I lower[3]={s.lx,s.ly,s.lz};
                    for(int j=0;j<3;j++) {
                        int t=(j+1)%3, l=(j+2)%3;
                        I jl=edge ? (u<0 ? 0 : packet[8+8*j+u]) : ((s.core && j==0) ? current : 0);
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

extern "C" int update(int n, I *f, const I *start, I charge, I current, int advance, W *out) {
    return evolve<false>(n,f,start,charge,current,advance,out,nullptr);
}

extern "C" int update_xyz(int n, I *f, const I *start, const I *packet, int advance, W *out) {
    for (int i=0;i<32;i++) if (packet[i]<-limit || packet[i]>limit) return 1;
    return evolve<true>(n,f,start,0,0,advance,out,packet);
}


// RM-53 streaming receipts. Direct field sums (update_xyz with advance=0)
// anchor the recurrence at both ends. For div+ B'=0 the integrated curl
// part of the Ampere impulse vanishes. The unrounded Faraday impulse
// reduces to -rho*(E_i+E_i,back). See the RM-53 run note.
static inline W surface(int n, const I *f, const I *start) {
    if(n<=52) return 0;
    int m=n*n*n,h=n/2;
    W flux=0;
    int d[]={1,n,n*n};
    for(int j=0;j<3;j++) {
        int k=(j+1)%3, i=(j+2)%3;
        for(int side : {-1,1}) {
            int plane=h+(side<0?-25:24);
            for(int a=h-24;a<=h+24;a++) for(int b=h-24;b<=h+24;b++) {
                int p=plane*d[j]+a*d[k]+b*d[i], r=p+d[j];
                flux-=W(side)*(W(f[i*m+r]-start[i*m+r])*f[(3+k)*m+p]
                              -W(f[k*m+r]-start[k*m+r])*f[(3+i)*m+p]);
            }
        }
    }
    return flux;
}

static inline int idx(int n,int u) {
    int h=n/2;
    return h+(u&1)+n*(h+((u>>1)&1)+n*(h+(u>>2)));
}

// Return L,W,delta(P/C),signed outward detector flux in exact integer units.
// n multiple of eight. All per-block reductions fit int64. With |r|<=8,
// |E| and |B| <= 2^54, the largest rounding sum is <=8*3*8*2^55.
// The field and packet range is checked at entry by the Python caller,
// then at each output here. No unvalidated candidate is published.
extern "C" int compact(int n,I* __restrict f,const I* start,const I* packet,W* out) {
    if(n<16 || n%8 || n>256) return 1;
    int m=n*n*n, h=n/2;
    int d[]={1,n,n*n};
    I* __restrict ex=f;
    I* __restrict ey=f+m;
    I* __restrict ez=f+2*m;
    I* __restrict bx=f+3*m;
    I* __restrict by=f+4*m;
    I* __restrict bz=f+5*m;
    std::fill(out,out+6,0);
    I bad=0;
    for(int u=0;u<8;u++) {
        int i=idx(n,u);
        I rho=ex[i]-ex[i-1]+ey[i]-ey[i-n]+ez[i]-ez[i-n*n];
        if (rho!=packet[u]) return 2;
        for(int a=0;a<3;a++) {
            out[2+a]-=W(rho)*(f[a*m+i]+f[a*m+i-d[a]]);
            out[1]+=W(packet[8+8*a+u])*f[a*m+i];
        }
    }
    for(int z=0;z<n;z++) for(int y=0;y<n;y++) {
        const int base=n*(y+n*z), yp=y==n-1 ? n-n*n:n, zp=z==n-1 ? n*n-m:n*n;
        const int ym=y ? -n:n*n-n, zm=z ? -n*n:m-n*n;
        const bool line=(y==h||y==h+1)&&(z==h||z==h+1);
        for(int block=0;block<n;block+=8) {
            I l=0,px=0,py=0,pz=0;
            #pragma omp simd reduction(+:l,px,py,pz) reduction(|:bad)
            for(int lane=0;lane<8;lane++) {
                int x=block+lane,i=base+x;
                int right=x==n-1 ? base : i+1;
                int left=x==0 ? base+n-1 : i-1;
                I a=ex[i],b=ey[i],c=ez[i];
                I div=a-ex[left]+b-ey[i+ym]+c-ez[i+zm];
                bad|=(line&&(x==h||x==h+1)) ? 0 : div;
                I ay=ex[i+yp],az=ex[i+zp],cx=ez[right],cy=ez[i+yp],bbx=ey[right],bbz=ey[i+zp];
                I dx=quarter(c)-quarter(cy)+quarter(bbz)-quarter(b);
                I dy=quarter(a)-quarter(az)+quarter(cx)-quarter(c);
                I dz=quarter(b)-quarter(bbx)+quarter(ay)-quarter(a);
                I rx=4*dx+cy-c-bbz+b,ry=4*dy+az-a-cx+c,rz=4*dz+bbx-b-ay+a;
                I u=bx[i],v=by[i],w=bz[i];
                l+=rx*(2*u+dx)+ry*(2*v+dy)+rz*(2*w+dz);
                px+=rz*(b+bbx)-ry*(c+cx);
                py+=rx*(c+cy)-rz*(a+ay);
                pz+=ry*(a+az)-rx*(b+bbz);
                bx[i]=u+dx; by[i]=v+dy; bz[i]=w+dz;
                bad|=I(std::abs(u+dx)>limit || std::abs(v+dy)>limit || std::abs(w+dz)>limit);
            }
            out[0]+=l; out[2]+=px; out[3]+=py; out[4]+=pz;
        }
    }
    if(bad) return 3;
    out[5]=surface(n,f,start);
    for(int z=0;z<n;z++) for(int y=0;y<n;y++) {
        const int base=n*(y+n*z), yp=y==n-1?n-n*n:n, zp=z==n-1?n*n-m:n*n;
        const int ym=y?-n:n*n-n, zm=z?-n*n:m-n*n;
        #pragma omp simd reduction(|:bad)
        for(int x=0;x<n;x++) {
            int i=base+x,right=x==n-1?base:i+1,left=x==0?base+n-1:i-1;
            I a=bx[i],b=by[i],c=bz[i];
            bad|=bx[right]-a+by[i+yp]-b+bz[i+zp]-c;
            I x1=ex[i]+c-bz[i+ym]-b+by[i+zm];
            I y1=ey[i]+a-bx[i+zm]-c+bz[left];
            I z1=ez[i]+b-by[left]-a+bx[i+ym];
            bad|=I(std::abs(x1)>limit || std::abs(y1)>limit || std::abs(z1)>limit);
            ex[i]=x1; ey[i]=y1; ez[i]=z1;
        }
    }
    if(bad) return 4;
    for(int u=0;u<8;u++) {
        int i=idx(n,u);
        for(int a=0;a<3;a++) {
            I j=packet[8+8*a+u];
            int b=(a+1)%3, c=(a+2)%3;
            I &e=f[i+a*m];
            e-=j;
            if(std::abs(e)>limit) return 8;
            out[1]+=W(j)*e;
            out[2+b]+=W(4*j)*(f[(3+c)*m+i]+f[(3+c)*m+i-d[b]]);
            out[2+c]-=W(4*j)*(f[(3+b)*m+i]+f[(3+b)*m+i-d[c]]);
        }
    }
    out[5]+=surface(n,f,start);
    return 0;
}
