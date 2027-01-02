// RM-36/36b/36c. Optional little-endian LP64 accelerator for mixed.Frame.
// Reuse RM-27's actual integer pair, angle and four-site kernels.
#include "air_forces.hpp"
#include <cstring>
#include <string>
namespace rm27 {
#define CARBON_FAST_MUL
#include "carbon.cpp"
#undef CARBON_FAST_MUL
}
bool transfer9(int, const int*, const std::vector<ca::Edge>&, ca::Vec*, __int128_t&);

namespace {
using namespace ca;
using rm27::Pair;
using rm27::sq;
using rm27::mul;
using rm27::F;
using air_detail::narrow;
using air_detail::root;
constexpr L mass[] = {1032,16383,14339,12288};
constexpr L base = 962215268352;
constexpr L halo = (252*Q+50)/100+1;
constexpr int kind[4][4]={{0,1,3,6},{1,2,4,7},{3,4,5,8},{6,7,8,9}};
constexpr int off[]={170,180,200,185,200,200,190,200,200,200};
constexpr int inner[]={110,130,160,135,150,145,140,150,150,160};
// Observations are read-only. Store the initial graph and each changed
// graph in a segment, encoded as [phase, edge count, 256*i+j, ...].
thread_local std::vector<int> trace;
// RM-36d optional postprocessing. Never enabled in production or QCT.
thread_local bool observe_positions = false;
thread_local std::vector<L> positions;
using EvalHO = int (*)(const L*, L*, void*);
thread_local std::string err;
void check(bool ok, const char* msg) { if (!ok) throw std::runtime_error(msg); }
I norm(const Vec& d) { return sq(d[0])+sq(d[1])+sq(d[2]); }
Vec reverse(Vec d) { return {-d[0],-d[1],-d[2]}; }

struct Row {
    int a,b;
    Pair p;
    int next[2];
    bool ho;
};
struct Arm {int site; Vec d;};
// The displacement in every Arm runs from anchor to arm->site.
struct Factor {
    const Arm* arm;
    int anchor;
    L r,w,dw,slope;
};
struct Box {
    int n;
    L side;
    const int *sp,*mark;
    const L *tables,*coeff,*heights;
    EvalHO py;
    std::vector<Vec> x,p,j,prev;
    std::vector<std::pair<int,int>> pairs;
    std::vector<Edge> edges;
    std::vector<Row> rows;
    std::vector<I> sums;
    std::vector<int> first;
    std::vector<std::vector<Arm>> oxy,hyd,molecular;
    std::vector<Factor> donors,factors;
    bool screened=false,activated=false,competition=false;
    std::vector<Edge> approach,target;
    std::vector<int> carbons;
    L counters[6]{};
    // Law 27 (valence.py), oxidation selector 4 (5, 6: RM-47 laws 28, 29).
    bool valence=false;
    L alpha[10]{},beta[4]{},kappa=0;
    std::vector<I> factor;
    std::vector<L> used,fw,fd,tau;
    std::vector<int> stamp,links;
    int phase=0, previous=-1;
    void observe(){
        links.clear();
        bool changed=false;
        for(const auto& a:rows){
            const Pair& y=a.p;
            if(2*I(y.a)<=y.norm || 10000*y.dist>=sq(inner[kind[sp[a.a]][sp[a.b]]]*Q)) continue;
            int code=256*a.a+a.b;
            changed |= stamp[code]!=phase-1;
            stamp[code]=phase;
            links.push_back(code);
        }
        if(changed || int(links.size())!=previous){
            previous=int(links.size());
            trace.push_back(phase); trace.push_back(previous);
            trace.insert(trace.end(),links.begin(),links.end());
        }
        phase++;
    }
    L local_tables[6*rm27::stride];
    Box(int m,L len,const int* z,const int* labels,const L* tab,const L* fit,const L* h,EvalHO fallback)
      :n(m),side(len),sp(z),mark(labels),tables(tab),coeff(fit),heights(h),py(fallback),
       x(n),p(n),j(n),prev(n),sums(n),first(n),oxy(n),hyd(n),molecular(n) {
        for(int i=0;i<n;i++){
            check(sp[i]>=0 && sp[i]<4,"identity");
            if(sp[i]==3) carbons.push_back(i);
        }
        int kinds[]={7,7,6,2,1,1};
        if(!carbons.empty())
            for(int e=0;e<6;e++) std::copy_n(tables+rm27::stride*kinds[e],rm27::stride,local_tables+rm27::stride*e);
    }
    Vec diff(int i,int a) const {
        Vec d;
        for(int k=0;k<3;k++){
            L t=x[i][k]-x[a][k];
            d[k]=t>=side/2?t-side:t< -side/2?t+side:t;
        }
        return d;
    }
    void rebuild(){
        // L < 28 A. At most three owner cells per axis, so every
        // site is in this periodic 27-cell halo. Search sub-bins.
        pairs.clear();
        if(n==3){
            pairs={{0,1},{0,2},{1,2}};
            return;
        }
        constexpr L reach=halo+Q/2;
        int nc=std::max(1,int(side/reach));
        std::vector<std::vector<int>> bins(nc*nc*nc);
        for(int i=0;i<n;i++){
            int u=x[i][0]*nc/side,v=x[i][1]*nc/side,w=x[i][2]*nc/side;
            const int lo=nc<3?0:-1,hi=nc<3?nc-1:1;
            for(int r=lo;r<=hi;r++) for(int s=lo;s<=hi;s++) for(int t=lo;t<=hi;t++){
                int key=(((u+r+nc)%nc*nc+(v+s+nc)%nc)*nc+(w+t+nc)%nc);
                for(int a:bins[key]) if(norm(diff(a,i))<=sq(reach)) pairs.emplace_back(a,i);
            }
            bins[(u*nc+v)*nc+w].push_back(i);
        }
    }
    void radial(int a,int b,const L* d,L radius,L slope){
        if(!slope || !radius) return;
        for(int k=0;k<3;k++){
            L z=nearest(-I(slope)*d[k],radius*4096);
            j[a][k]=narrow(I(j[a][k])+z);
            j[b][k]=narrow(I(j[b][k])-z);
        }
    }
    // Evaluate the carbon norm on all active edges, then subtract
    // that identical calculation restricted to H/O only.
    I stars(bool ho){
        std::fill(sums.begin(),sums.end(),0);
        std::fill(first.begin(),first.end(),-1);
        for(int e=0;e<int(rows.size());e++){
            auto& a=rows[e];
            if(ho && !a.ho) continue;
            for(int v:{a.a,a.b}){
                sums[v]+=sq(a.p.a);
                a.next[v==a.b]=first[v]; first[v]=e;
            }
        }
        if(valence && !ho) return stars_valence();
        I value=0;
        for(auto& a:rows) if(!ho || a.ho){
            Pair& y=a.p;
            I power=sums[a.a]+sums[a.b]-sq(y.a);
            y.norm=power==sq(y.a)?y.a:root(power);
            y.share=!y.a?0:y.norm==y.a?F:nearest(I(y.a)*F,y.norm);
            y.share2=mul(y.share,y.share);
            value+=y.rep-mul(y.a,y.share);
        }
        for(int e=0;e<int(rows.size());e++){
            auto& a=rows[e];
            if(ho && !a.ho) continue;
            Pair& y=a.p;
            if(y.a && first[a.a]==e && first[a.b]==e && a.next[0]<0 && a.next[1]<0){
                // A single edge has share 1. Its H/O subtraction uses
                // the same rounded radial kick with the opposite sign.
                L slope=narrow(I(y.dr)-y.da);
                radial(a.a,a.b,y.d,y.r,ho?-slope:slope);
                continue;
            }
            I factor=2*I(y.share)-mul(y.share,y.share2);
            for(int v:{a.a,a.b}) for(int h=first[v];h>=0;h=rows[h].next[rows[h].b==v]){
                const Pair& z=rows[h].p;
                if(h!=e && z.share2) factor-=mul(nearest(I(y.a)*F,z.norm),z.share2);
            }
            L slope=narrow(I(y.dr)-nearest(I(y.da)*narrow(factor),F));
            radial(a.a,a.b,y.d,y.r,ho?-slope:slope);
        }
        return ho?-value:value;
    }
    static constexpr int nu[10]={0,0,0,1,2,3,1,2,3,1};
    int centre(int s) const { return s==3?4:s==2?3:0; }
    template<class Fn> void each(int v,Fn fn){
        for(int h=first[v];h>=0;h=rows[h].next[rows[h].b==v]) fn(h);
    }
    #include "rm47.hpp"
    // Mirrors valence.pairs term by term, including rounding order.
    I stars_valence(){
        int m=int(rows.size());
        int co=-1;
        if(ordered){
            std::fill_n(extra,m,0);
            for(int e=0;e<m;e++) if(type(e)==7) co=e;
        }
        factor.assign(m,0); used.assign(n,0); fw.assign(m,0); fd.assign(m,0); tau.assign(m,0);
        for(int e=0;e<m;e++){
            auto& a=rows[e]; int t=kind[sp[a.a]][sp[a.b]];
            if(!nu[t]) continue;
            L x=nearest(I(a.p.a)*F,alpha[t]);
            tau[e]=x;
            if(x>=F){fw[e]=F;fd[e]=0;}
            else{L u=F-x,u2=mul(u,u);fw[e]=F-mul(u2,u);fd[e]=3*u2;}
            for(int v:{a.a,a.b}) if(centre(sp[v])) used[v]+=units(t)*fw[e];
        }
        I value=0;
        for(int e=0;e<m;e++){
            auto& a=rows[e]; Pair& y=a.p; int t=kind[sp[a.a]][sp[a.b]];
            if(t==6 || t==3){
                int k=centre(sp[a.a])?a.a:a.b, h=a.a+a.b-k, V=centre(sp[k]);
                L ex=used[k]-V*F,psi=0,dpsi=0;
                if(ex>0){
                    if(ex<F/2){psi=kappa*nearest(I(ex)*ex,F);dpsi=kappa*2*ex;}
                    else{psi=kappa*(ex-F/4);dpsi=kappa*F;}
                }
                L xo=used[k]-fw[e],g,dg,bt=beta[sp[k]];
                if(xo>=L(V-1)*F){g=F+bt;dg=0;}
                else{L q=F-nearest(xo,V-1);g=F+mul(bt,F-mul(q,q));dg=mul(bt,nearest(2*I(q),V-1));}
                I power=sums[h]+I(y.a)*mul(y.a,psi);
                y.norm=root(power);
                L bs=y.norm?nearest(I(y.a)*F,y.norm):0;
                y.share=mul(g,bs);
                value+=y.rep-mul(y.a,y.share);
                if(!y.norm) continue;
                L sb=mul(y.share,bs),big=mul(sb,bs);
                factor[e]+=2*I(y.share)-mul(big,F+psi)-nearest(mul(big,mul(dpsi,mul(tau[e],fd[e]))),2);
                each(h,[&](int f){ if(f!=e) factor[f]-=mul(nearest(I(rows[f].p.a)*F,y.norm),sb); });
                each(k,[&](int f){
                    if(f==e) return;
                    int tf=kind[sp[rows[f].a]][sp[rows[f].b]];
                    L rho=mul(nearest(I(y.a)*F,alpha[tf]),fd[f]);
                    factor[f]+=I(units(tf))*(I(mul(dg,mul(rho,bs)))-nearest(mul(big,mul(dpsi,rho)),2));
                });
            } else {
                I power=sums[a.a]+sums[a.b]-sq(y.a);
                bool omit=co>=0 && t==1;
                if(omit) power-=sq(rows[co].p.a);
                y.norm=power==sq(y.a)?y.a:root(power);
                y.share=y.norm?nearest(I(y.a)*F,y.norm):0;
                if(e==co){
                    y.share=promoted(e,y.share);
                    value+=y.rep-mul(y.a,y.share);
                    continue;
                }
                value+=y.rep-mul(y.a,y.share);
                if(!y.norm) continue;
                L s2=mul(y.share,y.share);
                factor[e]+=2*I(y.share);
                // Union of both stars: e itself is in both, count once.
                each(a.a,[&](int f){ if(!omit || f!=co) factor[f]-=mul(nearest(I(rows[f].p.a)*F,y.norm),s2); });
                each(a.b,[&](int f){ if(f!=e && (!omit || f!=co)) factor[f]-=mul(nearest(I(rows[f].p.a)*F,y.norm),s2); });
            }
        }
        for(int e=0;e<m;e++){
            auto& a=rows[e]; Pair& y=a.p;
            L slope=narrow(I(y.dr)-nearest(I(y.da)*narrow(factor[e]),F)+(ordered?extra[e]:0));
            radial(a.a,a.b,y.d,y.r,slope);
        }
        return value;
    }
    I bend(int c,const Arm& u,const Arm& v){
        Pair f[2]{};
        for(int t=0;t<2;t++){
            Vec d=reverse(t?v.d:u.d);
            std::copy_n(d.begin(),3,f[t].d); f[t].dist=norm(d);
            if(!f[t].radial(tables+7*rm27::stride) || !f[t].a) return 0;
        }
        L k[9]{};
        L val=rm27::bend(f,k);
        int ids[]={c,u.site,v.site};
        for(int l=0;l<9;l++) j[ids[l/3]][l%3]+=k[l];
        return val;
    }
    I chain(int c,const Arm& u,const Arm& v,const Arm& w,bool& active,bool& basin){
        // Directed (terminal, attached) order, unwrapped about carbon.
        if(norm(u.d)>=sq(2*Q) || norm(w.d)>=sq((180*Q+99)/100)) return 0;
        int ids[]={c,u.site,v.site,w.site};
        L loc[12]{};
        for(int k=0;k<3;k++){
            loc[3+k]=u.d[k]; loc[6+k]=v.d[k]; loc[9+k]=v.d[k]+w.d[k];
        }
        Pair f[6]{};
        for(int l=0;l<6;l++){
            f[l].read(loc,l);
            check(f[l].dist>=sq(Q/8),"short motif");
            f[l].r=root(f[l].dist);
        }
        L k[12]{};
        I val=rm27::saddle(f,0,coeff,k);
        active|=val!=0;
        if(f[5].dist<sq((132*Q+99)/100) && f[0].dist<sq((165*Q+99)/100) &&
           f[1].dist<sq((204*Q+99)/100)){
            L old[12]{}, copy[12];
            L legacy=rm27::evaluate(f,local_tables,old);
            for(int t:{0,1}) legacy+=rm27::saddle(f,t,coeff,old);
            std::copy_n(old,12,copy);
            L adj=rm27::path_change(f,coeff+34,legacy,copy);
            val+=adj; basin|=adj!=0;
            for(int l=0;l<12;l++) k[l]+=copy[l]-old[l];
        }
        for(int l=0;l<12;l++) j[ids[l/3]][l%3]+=k[l];
        return val;
    }
    static Vec shape(L r,L s,L h){
        if(r<=3*Q/2 || r>=2*Q || s>=2*Q) return {};
        L u=(4*r-7*Q)*256;
        L y=F-mul(u,u),y2=mul(y,y),e=mul(h,mul(y2,y)),dr=mul(h,-24*mul(u,y2));
        L w=F,dw=0;
        if(s>3*Q/2){
            L t=(2*s-3*Q)*256,d=std::min(t,F-t),d2=mul(d,d);
            L tail=mul(mul(d2,d),10*F-15*d+6*d2);
            w=t<=F/2?F-tail:tail;
            dw=-60*mul(d2,mul(F-d,F-d));
        }
        return {mul(e,w),mul(dr,w),mul(e,dw)};
    }
    I barrier(const Row& no,const Row& oo,int sheet){
        const Pair& a=no.p; const Pair& b=oo.p;
        auto z=shape(a.r,b.r,heights[sheet/2-1]);
        radial(no.a,no.b,a.d,a.r,z[1]);
        radial(oo.a,oo.b,b.d,b.r,z[2]);
        return z[0];
    }
    I screen(int c,const Arm& u,const Arm& v){
        if(molecular[v.site].empty() || norm(u.d)>=sq(2*Q) ||
           norm(v.d)<=sq(2*Q) || norm(v.d)>=sq(5*Q/2)) return 0;
        L r=root(norm(v.d)),s=root(norm(u.d));
        auto z=shape(r-Q/2,s,heights[2]);
        I total=0;
        for(const auto& w:molecular[v.site]) if(w.site!=u.site){
            L t=root(norm(w.d));
            auto taper=shape(7*Q/4,t,F);
            total+=mul(z[0],taper[0]);
            radial(v.site,c,v.d.data(),r,mul(z[1],taper[0]));
            radial(u.site,c,u.d.data(),s,mul(z[2],taper[0]));
            radial(w.site,v.site,w.d.data(),t,mul(z[0],taper[2]));
        }
        return total;
    }
    static bool by_site(const Factor& a,const Factor& b){
        return a.arm->site<b.arm->site;
    }
    void no_hydrogen(int o){
        auto start=factors.size();
        for(const auto& h:hyd[o]){
            if(norm(h.d)>=sq(2*Q-Q/5)) continue;
            L t=root(norm(h.d));
            auto a=shape(7*Q/4,t+Q/5,F);
            factors.push_back({&h,o,t,F-a[0],-a[2],0});
        }
        std::sort(factors.begin()+start,factors.end(),by_site);
    }
    // Law 25. Multiply the existing gradients before appending the
    // new derivative. Reassociation would change the Q40 rounding.
    L product_term(int c,const Arm& u,const Arm& v,L r,L s,L height){
        if(!height) return 0;
        auto z=shape(r-Q/2,s,height);
        for(std::size_t i=0;i<factors.size();i++){
            auto& f=factors[i];
            if(!f.w && !f.dw) return 0;
            z[1]=mul(z[1],f.w);
            z[2]=mul(z[2],f.w);
            for(std::size_t k=0;k<i;k++) factors[k].slope=mul(factors[k].slope,f.w);
            f.slope=mul(z[0],f.dw);
            z[0]=mul(z[0],f.w);
        }
        radial(v.site,c,v.d.data(),r,z[1]);
        radial(u.site,c,u.d.data(),s,z[2]);
        for(const auto& f:factors) radial(f.arm->site,f.anchor,f.arm->d.data(),f.r,f.slope);
        return z[0];
    }
    I oxidation(int c,const Arm& u,const Arm& v){
        if(norm(u.d)>=sq(2*Q) || norm(v.d)<=sq(2*Q) || norm(v.d)>=sq(5*Q/2)) return 0;
        L r=root(norm(v.d)),s=root(norm(u.d));
        const L ha=(mark[c]&4)?0:6*F;
        const L h2=(mark[c]&1)?heights[3]:6*F;
        const L hp=(mark[c]&2)?heights[4]:6*F;
        donors.clear();
        for(const auto& w:molecular[v.site]) if(w.site!=u.site){
            L t=root(norm(w.d));
            auto a=shape(7*Q/4,t-Q/8,F);
            donors.push_back({&w,v.site,t,a[0],a[2],0});
        }
        std::sort(donors.begin(),donors.end(),by_site);
        factors.clear();
        for(const auto& f:donors) factors.push_back({f.arm,f.anchor,f.r,F-f.w,-f.dw,0});
        no_hydrogen(v.site);
        no_hydrogen(u.site);
        I total=product_term(c,u,v,r,s,ha);
        for(const auto& f:donors){
            factors.clear();
            factors.push_back(f);
            total+=product_term(c,u,v,r,s,hp);
            if(h2!=hp){
                no_hydrogen(v.site);
                no_hydrogen(f.arm->site);
                total+=product_term(c,u,v,r,s,h2-hp);
            }
        }
        return total;
    }
    I forces(bool count){
        edges.clear(); rows.clear();
        approach.clear(); target.clear();
        for(auto& a:oxy) a.clear();
        for(auto& a:hyd) a.clear();
        if(screened || activated) for(auto& a:molecular) a.clear();
        std::fill(j.begin(),j.end(),Vec{});
        // The RM-36f projectile is often outside the entire stencil.
        // A lone active NO then has either unit share or zero attraction.
        // Still observe every phase, including loss of the target bond.
        if(!valence && n==3 && sp[1]==2 && sp[2]==1 && sp[0]!=3 && (mark[1]&7)!=6 &&
           norm(diff(0,1))>sq(halo) && norm(diff(0,2))>sq(halo)){
            Pair f{};
            Vec d=diff(1,2);
            f.dist=norm(d);
            check(f.dist>=sq(Q/8),"short edge");
            std::copy_n(d.begin(),3,f.d);
            if(f.radial(tables+4*rm27::stride)){
                f.norm=f.a;
                rows.push_back({1,2,f,{},false});
                radial(1,2,f.d,f.r,f.dr-(f.a?f.da:0));
                observe();
                return I(f.rep-f.a)*(I(1)<<19);
            }
            observe();
            return 0;
        }
        I value=0;
        bool active=false,basin=false,open=false,closed=false,ho_mix=false;
        for(auto [a,b]:pairs){
            Vec d=diff(a,b);
            I dist=norm(d);
            if(dist>sq(halo)) continue;
            int t=kind[sp[a]][sp[b]];
            if(competition){
                if(t==5 && dist>sq(2*Q) && dist<sq(5*Q/2)){
                    if(!(mark[a]&8)) approach.push_back({a,b,d});
                    if(!(mark[b]&8)) approach.push_back({b,a,reverse(d)});
                }
                if(t==4 && dist<sq(2*Q)){
                    int center=sp[a]==2?a:b;
                    if((mark[center]&7)!=6)
                        target.push_back({center,a+b-center,center==a?d:reverse(d)});
                }
            }
            bool ho=sp[a]<=1 && sp[b]<=1;
            if(ho) edges.push_back({a,b,d});
            if(t==2 && ((screened && dist<sq(2*Q)) || (activated && dist<sq(17*Q/8)))){
                molecular[a].push_back({b,reverse(d)});
                molecular[b].push_back({a,d});
            }
            if(t==7 || t==1){
                int o=sp[a]==1?a:b, other=a+b-o;
                if(t==7) oxy[other].push_back({o,o==a?d:reverse(d)});
                else hyd[o].push_back({other,o==a?reverse(d):d});
            }
            if(dist>=sq((off[t]*Q+99)/100)) continue;
            check(dist>=sq(Q/8),"short edge");
            Pair f{};
            f.dist=dist;
            std::copy_n(d.begin(),3,f.d);
            if(!f.radial(tables+t*rm27::stride)) continue;
            if(t==4 && (mark[sp[a]==2?a:b]&7)==6){
                value+=f.rep; radial(a,b,f.d,f.r,f.dr); closed|=f.rep!=0;
            } else rows.push_back({a,b,f,{},ho});
        }
        // Law 30. X -> N -> O. Path arms use x_i - x_j. Add both
        // derivatives before the standard Q40 -> U conversion.
        for(const auto& xn:approach) for(const auto& no:target) if(xn.j==no.i){
            L r=root(norm(xn.d)),s=root(norm(no.d));
            Vec v=shape(r-Q/2,s,6*F);
            value+=v[0];
            radial(xn.i,xn.j,xn.d.data(),r,v[1]);
            radial(no.i,no.j,no.d.data(),s,v[2]);
        }
        value+=stars(false);
        if(shared) value+=abstraction();
        if(!ordered) observe();  // RM-47 uses Python endpoint census only.
        // Walk the full graph before constructing the restricted stars.
        for(auto& r:rows){
            if(sp[r.a]==1 && sp[r.b]==1){
                for(int o:{r.a,r.b}) for(int e=first[o];e>=0;e=rows[e].next[rows[e].b==o]){
                    auto& no=rows[e]; int l=no.a+no.b-o;
                    if(sp[l]==2){
                        I term=barrier(no,r,mark[l]&7);
                        value+=term; open|=term!=0;
                    }
                }
            } else if(sp[r.a]==0 && sp[r.b]==0 && 100*r.p.r<140*Q){
                for(int h:{r.a,r.b}) for(int e=first[h];e>=0;e=rows[e].next[rows[e].b==h]){
                    auto& t=rows[e];
                    if(sp[t.a+t.b-h]==1 && 100*t.p.r<168*Q) ho_mix=true;
                }
            }
        }
        if(!edges.empty()) value+=stars(true);
        for(int c:carbons){
            auto& arms=oxy[c];
            for(auto& v:arms) for(auto& u:arms) if(u.site!=v.site){
                if(u.site<v.site) value+=bend(c,u,v);
                if(screened) value+=screen(c,u,v);
                if(activated) value+=oxidation(c,u,v);
                for(auto& w:hyd[v.site]) value+=chain(c,u,v,w,active,basin);
            }
        }
        if(count){
            counters[0]+=ho_mix; counters[1]+=active; counters[2]+=basin;
            counters[3]+=open; counters[4]+=closed;
        }
        I result=value*(I(1)<<19);
        if(!edges.empty() && !transfer9(n,sp,edges,j.data(),result)){
            std::vector<Vec> extra(n);
            I v=0;
            check(py && py(x[0].data(),extra[0].data(),&v)==1,"TRANSFER fallback");
            for(int i=0;i<n;i++) for(int k=0;k<3;k++) j[i][k]=narrow(I(j[i][k])+extra[i][k]);
            result+=v; counters[5]+=count;
        }
        return result;
    }
    void run(int ticks,L* pos,L* mom,L* kick,unsigned char* wire,L* stat){
        stamp.assign(n*256,-2);
        trace.clear();
        positions.clear();
        if(observe_positions) positions.reserve(3*n*(ticks+1));
        const std::vector<int> inventory(sp,sp+n);
        const bool vacuum=stat[6]!=0;
        // Selectors: 0 law 23, 1 law 24, 2 law 25, 3 law 30 (competition),
        // 4 law 27 valence, 5 law 28 and 6 law 29 (RM-47 inventories only).
        check(stat[8]>=0 && stat[8]<=6,"oxidation selector");
        ordered=stat[8]>=5;
        shared=stat[8]==6;
        valence=stat[8]>=4;
        if(ordered){
            check((n==6 || n==7) && sp[0]==3 && (sp[5]==1 || (sp[5]==0 && n==6)), "RM47 inventory");
            for(int i=1;i<n;i++) if(i!=5) check(sp[i]==0,"RM47 hydrogens");
        }
        check(!valence || alpha[3],"law 27 constants");
        screened=stat[8]==1;
        activated=stat[8]==2 || stat[8]==3;
        competition=stat[8]==3;
        for(int i=0;i<n;i++) if(sp[i]==2){
            int code=competition ? mark[i]&~8 : mark[i];
            check(code==2 || code==4 || code==6,"label");
        }
        if(activated) stat[9]=0;
        for(int i=0;i<n;i++) for(int k=0;k<3;k++){
            x[i][k]=pos[3*i+k]; p[i][k]=mom[3*i+k];
            check(x[i][k]>=0 && x[i][k]<side,"wrapped positions");
        }
        I old=0;
        for(int t=0;t<=ticks;t++){
            if(observe_positions)
                for(const Vec& v:x) positions.insert(positions.end(),v.begin(),v.end());
            // Observe any prior crossing on the time-reversed dividing-surface leg.
            // The launch surface itself (t=0) must never veto the trajectory.
            if(activated && vacuum && t>0 && n>=4 && sp[0]==3 && !stat[9]){
                for(int i=2;i<n;i++) if(sp[i]==1 && norm(diff(0,i))<=sq(9*Q/4)){
                    stat[9]=1;
                    break;
                }
            }
            // Skin 0.5 A: at most 32 * 1/128 A per atom.
            if(t%32==0) rebuild();
            I v=forces(t>0);
            if(t%8==0) check(std::equal(inventory.begin(),inventory.end(),sp),"per-block atom identity");
            check(rm27::magnitude(v)<(I(1)<<74),"potential range");
            I energy=v*1024*base,delta=(v-old)*1024*base;
            Vec sum{};
            for(int i=0;i<n;i++){
                L m=mass[sp[i]];
                I cross=0,work=0;
                for(int k=0;k<3;k++){
                    L a=p[i][k],g=j[i][k];
                    check(rm27::magnitude(a)<(I(1)<<43) && rm27::magnitude(g)<(I(1)<<41),"phase range");
                    sum[k]+=g;
                    cross+=I(a)*(a+2*g);
                    if(t) work+=2*I(a)*(prev[i][k]+g);
                }
                energy+=cross*(base/m); delta+=work*(base/m);
            }
            check(sum==Vec{},"momentum");
            // n<=256 and the guards above keep both sums below signed 128 bits.
            if(!t) delta=0;
            std::memcpy(wire+32*t,&energy,16); std::memcpy(wire+32*t+16,&delta,16);
            // For isolated trials, stop with 1.40 A margin BEFORE any
            // possible image interaction (largest support 2.52 A).
            bool guard=false;
            if(vacuum) for(const auto& v:x) for(L a:v)
                guard |= 5*std::min(a,side-a)<=7*Q;
            if(t==ticks || guard){stat[6]=t;stat[7]=guard;break;}
            old=v;
            for(int i=0;i<n;i++){
                Vec d;
                for(int k=0;k<3;k++){
                    p[i][k]+=2*j[i][k];
                    // The phase guards bound the post-kick magnitude
                    // below 2^44. The divisor is even, ties go to even.
                    uint64_t u=std::abs(p[i][k]), den=128*mass[sp[i]];
                    uint64_t q=u/den, rem=u%den;
                    L step=L(q+(rem+(q&1)>den/2));
                    d[k]=p[i][k]<0?-step:step;
                    L a=x[i][k]+d[k];
                    x[i][k]=a<0?a+side:a>=side?a-side:a;
                }
                check(norm(d)<=sq(Q/128),"skin lost");
            }
            j.swap(prev);
        }
        for(int i=0;i<n;i++) for(int k=0;k<3;k++){
            pos[3*i+k]=x[i][k]; mom[3*i+k]=p[i][k]; kick[3*i+k]=j[i][k];
        }
        std::copy_n(counters,6,stat);
    }
};
}  // namespace

// View expires on the next call to mixed_segment on this thread.
extern "C" void rm36_observe(int enabled){ observe_positions = enabled != 0; }
extern "C" const L* rm36_positions(int* size){
    *size=int(positions.size());
    return positions.data();
}

extern "C" const int* rm36_graphs(int* size){
    *size=int(trace.size());
    return trace.data();
}

// Optional exact vacuum wire audit. Verify every work identity and
// return the peak absolute residual. The caller binds the start and
// final energies independently, including the incoming correction.
extern "C" int rm36_audit(const unsigned char* data,int count,const unsigned char* ref,
                           unsigned char* out){
    if(!data || !ref || !out || count<=0 || count>2049) return 0;
    I origin,prev=0,peak=0;
    std::memcpy(&origin,ref,16);
    for(int i=0;i<count;i++){
        I gas,work,diff=0,res;
        std::memcpy(&gas,data+32*i,16);
        std::memcpy(&work,data+32*i+16,16);
        if(i && __builtin_sub_overflow(gas,prev,&diff)) return 0;
        if(work!=diff || __builtin_sub_overflow(origin,gas,&res)) return 0;
        if(res<0 && __builtin_sub_overflow(I(0),res,&res)) return 0;
        peak=std::max(peak,res);
        prev=gas;
    }
    std::memcpy(out,&peak,16);
    return 1;
}

extern "C" const char* mixed_segment(int n, L side,int ticks,const int* sp,const int* labels,
    const L* tab,const L* coeff,const L* heights,L* pos,L* mom,L* kick,unsigned char* wire,L* stat,EvalHO py,
    const L* vparams){
    try{
        check(n>0 && n<=256 && side>=7*Q && side<28*Q && side%2==0 && ticks>=0 && ticks<=2048,"RM36 arguments");
        Box box(n,side,sp,labels,tab,coeff,heights,py);
        // vparams (law 27, selector 4): alpha[10], beta_N, beta_C, kappa. May be null otherwise.
        if(vparams){
            std::copy_n(vparams,10,box.alpha);
            box.beta[2]=vparams[10]; box.beta[3]=vparams[11]; box.kappa=vparams[12];
        }
        if(stat[8]==5 || stat[8]==6){
            check(vparams,"RM47 parameters");
            box.ah=vparams[13]; box.ao=vparams[14]; box.water=vparams[15];
            box.depthCO=vparams[16]; box.sigma=vparams[17]; box.piCO=vparams[18];
        }
        box.run(ticks,pos,mom,kick,wire,stat); return nullptr;
    }catch(const std::exception& e){err=e.what();return err.c_str();}
}
