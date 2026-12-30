#pragma once
// Use the existing RM-8 table decoder, RM-9 cubic interpolation and exact
// inner pair / water angle. No heat bath, receipts or full-tick integrator.
#include "../src/simtheory/_rm9.cpp"

namespace {
struct Old {
    static constexpr I one = I(1) << 96;
    using Cubic = CoreTable::Cubic;
    CoreTable core;
    explicit Old(const Tables& t) : core(t) {
        for (int k=0; k<3; ++k) {
            auto& rows = core.table[k];
            for (size_t i=rows.size(); i<t[k].size(); ++i)
                rows.push_back({Cubic(t[k][i].v), Cubic(t[k][i].a)});
        }
    }
    // y in [0,one]. Includes the endpoint outside scaled's 96-bit range.
    static I mul(I x, I y) {
        return y==one ? x : CoreTable::scaled(x, Limb(y), unsigned(y>>64));
    }
    static I weight(I r, int a, int b) {
        if (r<=a*one) return one;
        if (r>=b*one) return 0;
        const I t=(r-a*one)/(b-a), u=15*t;
        // The quintic has just ONE final floor, after a 480-bit product.
        Limb x[]={Limb(t),Limb(t>>64)}, x2[4], x3[5], p[]={0,0,0,10}, z[9];
        Limb sub[]={0,Limb(u)<<32,Limb(u>>32),Limb(u>>96)};
        mpn_sqr(x2,x,2);
        mpn_mul(x3,x2,3,x,2);
        p[3]+=mpn_addmul_1(p,x2,3,6);
        mpn_sub_n(p,p,sub,4);
        mpn_mul(z,x3,5,p,4);
        return one-((I(z[7])<<64)+z[6]);
    }
    static I factor(I x) {
        if (x<=0) return one;
        // <= 4 incident edges each carrying at most 2*one.
        const I ramp = x<one/4 ? mul(2*x,x) : x-one/8;
        const I m = one+((22859298*ramp)>>24);
        if (m==one) return one;
        Limb a[]={0,0,0,0,1UL<<32}, b[]={Limb(m),Limb(m>>64)};
        Limb q[4], rem[2], root[2];
        mpn_tdiv_qr(q,rem,0,a,5,b,2);
        // 2^184 < floor(2^288/m) < 2^192, so the root uses two words.
        mpn_sqrtrem(root,nullptr,q,3);
        return (I(root[1])<<64)+root[0];
    }
    struct Rad { I v,a,w,onset; };
    Rad row(int k, I sq, bool screened) const {
        I r=0;
        if (sq) {
            Limb arg[]={0,0,Limb(sq),Limb(sq>>64)}, out[2];
            mpn_sqrtrem(out,nullptr,arg,arg[3]?4:3);
            r=((I(out[1])<<64)+out[0])*100;
        }
        I w=weight(r,lo[k],hi[k]);
        if (!w) return {};
        const auto& p=core.table[k][size_t(r>>95)];
        const Limb l=Limb(2*r);
        const unsigned h=unsigned(r>>63);
        return {mul(p.v.at(l,h),w),mul(p.a.at(l,h),w),w,
                screened && !k ? one-weight(r,100,135) : 0};
    }
    static I pair(const Rad& r, I order) {
        I v=r.v-mul(r.a,order);
        return (v+((I(1)<<36)-1)+((v>>37)&1))>>37;
    }
    static I bend(I dp, I aa, I bb, I wa, I wb) {
        if (wa==one && wb==one) return bend9(dp,aa,bb);
        if (!wa || !wb) return 0;
        Z c, n=4*R2*signed_z(dp)*S, d=(wide(aa)+R2)*(wide(bb)+R2);
        mpz_fdiv_q(c.get_mpz_t(),n.get_mpz_t(),d.get_mpz_t());
        c+=angle_bias;
        return Cubic::unpack(nearest(437*wide(wa)*wide(wb)*c*c*U,angle_den));
    }
    struct Arm { int left,right,hh,sign; };
    // All sites lie in one isolated small system. Only one-coordinate
    // halo edges participate. The coordinates below are unwrapped.
    void eval(int n, const int *sp, const V *x, V *kick) const {
        need(n>=1 && n<=5);
        int count=0, na=0, degree[5]{}, id[5][5];
        Contact9 edges[10];
        Arm arms[10];  // at most six O-centred H pairs for <=5 atoms
        std::fill_n(kick,n,V{});
        for (int i=0;i<n;i++) for (int j=i+1;j<n;j++) {
            V d;
            for (int h=0;h<3;h++) d[h]=x[i][h]-x[j][h];
            int k=sp[i]+sp[j];
            I sq=square(d), cut=hi[k]*Q+100;
            id[i][j]=id[j][i]=-1;
            if (sq>cut*cut/10000) continue;
            id[i][j]=id[j][i]=count;
            edges[count++]={{i,j},d,k,sq};
            ++degree[i]; ++degree[j];
        }
        // Oxygen order matters for the rounded screening products.
        for (int o=0;o<n;o++) if (sp[o] && degree[o]>=2)
            for (int i=0;i<n;i++) if (!sp[i] && id[o][i]>=0)
                for (int j=i+1;j<n;j++) if (!sp[j] && id[o][j]>=0)
                    arms[na++]={id[o][i],id[o][j],id[i][j],(i<o)==(j<o)?1:-1};

        Rad raw[10];
        for (int m=0;m<count;m++) {
            auto& e=edges[m];
            if (degree[e.i]==1 && degree[e.j]==1 && e.inner()) {
                for (int h=0;h<3;h++) if (e.delta[h]) {
                    I s=e.sq+1, d=2*e.delta[h];
                    I f=core.eval(e.kind,s-d)-core.eval(e.kind,s+d);
                    need(f>=-I(LONG_MAX) && f<=LONG_MAX);
                    kick[e.i][h]=long(f); kick[e.j][h]=long(-f);
                }
                e.kind=-1;  // disconnected, cancels from all later differences
            } else raw[m]=row(e.kind,e.sq,na!=0);
        }
        // Perturb the independent edge, not the atom. Recompute all
        // effective weights including HH screening by either changed OH.
        auto value = [&](int m, int axis, int sign) {
            auto& changed=edges[m];
            I sq=changed.sq+1+2*sign*changed.delta[axis];
            raw[m]=row(changed.kind,sq,na!=0);
            I masks[10], z[5], sum=0;
            Rad active[10];
            if (na) std::fill_n(masks,count,one);
            for (int u=0;u<na;u++) {
                auto [a,b,h,s]=arms[u];
                if (h>=0) masks[h]=mul(masks[h],one-mul(raw[a].w,raw[b].w));
                if (m!=a && m!=b) continue;
                int j=m==a?b:a;
                auto& other=edges[j];
                I dp=dot9(changed.delta,other.delta)+sign*other.delta[axis];
                sum+=bend(s*dp,sq,other.sq,raw[m].w,raw[j].w);
            }
            for (int i=0;i<n;i++) z[i]=-sp[i]*one;
            for (int u=0;u<count;u++) {
                auto& e=edges[u];
                if (e.kind<0) continue;
                auto& r=active[u];
                r=raw[u];
                if (r.onset) {
                    I f=one-mul(r.onset,one-masks[u]);
                    r.v=mul(r.v,f); r.a=mul(r.a,f); r.w=mul(r.w,f);
                }
                if (e.kind==2) r.w*=2;
                z[e.i]+=r.w; z[e.j]+=r.w;
            }
            for (int u=0;u<count;u++) {
                auto& e=edges[u];
                if (e.kind<0) continue;
                I w=active[u].w;
                sum+=pair(active[u],mul(factor(z[e.i]-w),factor(z[e.j]-w)));
            }
            return sum;
        };
        for (int m=0;m<count;m++) {
            auto& e=edges[m];
            if (e.kind<0) continue;
            auto save=raw[m];
            for (int h=0;h<3;h++) if (e.delta[h] || e.kind==1) {
                I f=value(m,h,-1);
                f-=value(m,h,1);
                I a=kick[e.i][h]+f,b=kick[e.j][h]-f;
                need(a>=LONG_MIN && a<=LONG_MAX && b>=LONG_MIN && b<=LONG_MAX);
                kick[e.i][h]=long(a); kick[e.j][h]=long(b);
            }
            raw[m]=save;
        }
    }
};
} // namespace
