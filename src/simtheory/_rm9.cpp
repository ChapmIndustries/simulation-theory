#include <memory>
// RM-9. Compile this translation unit alone. Share the unmodified RM-8
// table decoder, integer primitives and general many-body force kernel.
// HeatBath v0.2 takes ONE full tick. Never call the eight-phase evolve().
#include "_rm8.cpp"
#include "_rm9_pair.h"

namespace {
constexpr long box9 = 24*Q;
constexpr int N9 = 384;
constexpr long cap9 = 1L<<46;
using Limb = mp_limb_t;
static_assert(GMP_NUMB_BITS == 64);
Z signed_z(I v) {
    if (v<0) return -wide(-v);
    return wide(v);
}
long small9(I v) {
    need(v>=-cap9 && v<=cap9);
    return long(v);
}
I dot9(const V& v, const V& w) {
    return I(v[0])*w[0]+I(v[1])*w[1]+I(v[2])*w[2];
}

// Both OH tapers are exactly S through the whole six-point stencil.
// Work with little-endian limbs and floor even when the dot is negative.
I bend9(I dp,I aa,I bb) {
    const I r = R2.get_ui();
    I u = aa+r, v = bb+r, z = dp<0 ? -dp : dp;
    Limb a[] = {Limb(u),Limb(u>>64)}, b[] = {Limb(v),Limb(v>>64)};
    Limb d[4], n[4]{}, rem[3]{}, q[3]{};
    mpn_mul_n(d,a,b,2); // d < 2^132 and d >= R2^2 > 2^126
    Limb m[] = {Limb(z),Limb(z>>64)}, tmp[3];
    tmp[2] = mpn_mul_1(tmp,m,2,Limb(r));
    // n = abs(dot) * R2 << 98, below 2^228.
    mpn_lshift(n+1,tmp,3,34);
    int len = d[2] ? 3 : 2;
    mpn_tdiv_qr(q,rem,0,n,4,d,len);
    I c = I(q[0]) + (I(q[1])<<64);
    if (dp<0) c = -c - int((rem[0]|rem[1]|rem[2])!=0);
    c += (I(25038)<<96)/100000;
    if (c<0) c = -c;
    // |c| <= 1.251*S. Round 437*c^2 / (200*2^133) to nearest even.
    a[0]=Limb(c); a[1]=Limb(c>>64);
    mpn_mul_n(d,a,a,2);
    mpn_mul_1(d,d,4,437);
    I upper = I(d[2])+(I(d[3])<<64);
    I result = upper/6400;
    I left = upper%6400;
    return result + (left>3200 || (left==3200 && (d[0] || d[1] || (result&1))));
}

struct Contact9 : Link {
    V delta;
    int kind;
    I sq;
    bool inner() const {
        I limit=lo[kind]*Q-100;
        return 10000*sq <= limit*limit;
    }
};
using Bonds9 = vector<Link>;
struct Eval9 {
    vector<Atom> a;
    vector<V> j;
    vector<Contact9> edges;
    vector<vector<int>> inc;
    Bonds9 bonds;
    Z energy;
    const CoreTable& core;
    static V diff(const V& x,const V& y) {
        V d{};
        for (int k=0;k<3;k++) {
            d[k]=x[k]-y[k];
            if (d[k]>=box9/2) d[k]-=box9;
            if (d[k]<-box9/2) d[k]+=box9;
        }
        return d;
    }
    void discover() {
        // 11 bins along each periodic direction, width >2Q+1.
        int heads[1331], back[N9];
        std::fill_n(heads,1331,-1);
        for (int k=0;k<N9;k++) {
            auto& x=a[k].x;
            int u=int(11*x[0]/box9),v=int(11*x[1]/box9),w=int(11*x[2]/box9);
            for (int l=10;l<=12;l++) for (int m=10;m<=12;m++) for (int n=10;n<=12;n++) {
                int cell=((u+l)%11)*121+((v+m)%11)*11+(w+n)%11;
                for (int i=heads[cell];i>=0;i=back[i]) {
                    auto d=diff(a[i].x,x);
                    int type=a[i].el+a[k].el;
                    I sq=square(d), limit=hi[type]*Q+100;
                    if (10000*sq>limit*limit) continue;
                    int id=int(edges.size());
                    inc[i].push_back(id);
                    inc[k].push_back(id);
                    edges.push_back({{i,k},d,type,sq});
                }
            }
            int key=u*121+v*11+w;
            back[k]=heads[key];
            heads[key]=k;
        }
    }
    void add(int i,int k,int h,I dv) {
        j[i][h]=small9(j[i][h]+dv);
        j[k][h]=small9(j[k][h]-dv);
    }
    void pair9(const Contact9& e) {
        energy+=signed_z(core.eval(e.kind,e.sq));
        bonds.push_back({e.i,e.j});
        for (int h=0;h<3;h++) if (e.delta[h]) {
            I s=e.sq+1, d=2*e.delta[h];
            add(e.i,e.j,h,core.eval(e.kind,s-d)-core.eval(e.kind,s+d));
        }
    }
    bool leaf(int i,int o,int other) const {
        if (a[i].el || inc[i].size()>2) return false;
        for (int id:inc[i]) {
            int k=edges[id].other(i);
            if (k!=o && k!=other) return false;
        }
        return true;
    }
    void water9(int o) {
        auto& x=edges[inc[o][0]];
        auto& y=edges[inc[o][1]];
        int i=x.other(o),k=y.other(o);
        if (!x.inner() || !y.inner() || !leaf(i,o,k) || !leaf(k,o,i)) return;
        // Beyond the complete HH screening onset even at either sign.
        // No unscreened perturbation of HH or OH can change coordination.
        I onset=135*Q+100;
        if (10000*square(diff(a[i].x,a[k].x))<onset*onset) return;
        V l=diff(a[i].x,a[o].x),r=diff(a[k].x,a[o].x);
        I dp=dot9(l,r);
        pair9(x); pair9(y);
        energy+=signed_z(bend9(dp,x.sq,y.sq));
        for (int h=0;h<3;h++) {
            I u=x.sq+1,v=y.sq+1;
            add(i,o,h,bend9(dp-r[h],u-2*l[h],y.sq)-bend9(dp+r[h],u+2*l[h],y.sq));
            add(k,o,h,bend9(dp-l[h],x.sq,v-2*r[h])-bend9(dp+l[h],x.sq,v+2*r[h]));
        }
        a[i].fine=a[k].fine=a[o].fine=false;
    }
    Eval9(PyObject* sp,PyObject* x,const Tables& tab,const CoreTable& ct,bool fast)
        : a(N9),j(N9),inc(N9),core(ct) {
        need(length(sp)==N9 && length(x)==N9);
        for (int i=0;i<N9;i++) {
            long el=number(item(sp,i));
            need(el==0 || el==1);
            a[i].el=int(el);
            a[i].x=triple(item(x,i));
            a[i].fine=true;
            for (long p:a[i].x) need(0<=p && p<box9);
        }
        discover();
        if (fast) {
            for (auto& e:edges) if (inc[e.i].size()==1 && inc[e.j].size()==1 && e.inner()) {
                pair9(e);
                a[e.i].fine=a[e.j].fine=false;
            }
            for (int o=0;o<N9;o++) if (a[o].el && inc[o].size()==2) water9(o);
        }
        vector<Link> rest;
        for (auto& e:edges) {
            need(a[e.i].fine==a[e.j].fine);
            if (a[e.i].fine) rest.push_back({e.i,e.j});
        }
        Force f(a,tab,rest,box9);
        energy+=f.energy;
        for (auto& e:f.edges) {
            I cut=lo[e.kind]*Q;
            if (10000*e.sq<cut*cut) {
                Z b=(order(f.coord(e.i,e))*order(f.coord(e.j,e)))>>96;
                if (b>(S>>1)) bonds.push_back({e.i,e.j});
            }
        }
        std::sort(bonds.begin(),bonds.end(),[](Link p, Link q) {
            return p.i<q.i || (p.i==q.i && p.j<q.j);
        });
        V sum{};
        for (int i=0;i<N9;i++) for (int h=0;h<3;h++) {
            if (a[i].fine) j[i][h]=small9(checked(a[i].j[h]));
            sum[h]+=j[i][h];
        }
        need(sum==V{});
    }
};

struct CoreCache9 {
    PyObject* key = nullptr;
    std::unique_ptr<CoreTable> table;
    const CoreTable& load(PyObject* obj,const Tables& t) {
        if (key!=obj) {
            auto tmp=std::make_unique<CoreTable>(t);
            Py_INCREF(obj);
            Py_XDECREF(key);
            key=obj;
            table=std::move(tmp);
        }
        return *table;
    }
};
PyObject* vec9(V v) { return Py_BuildValue("(lll)",v[0],v[1],v[2]); }
PyObject* rows9(const vector<V>& v) {
    return pack(v.size(),[&](size_t i){return vec9(v[i]);});
}
PyObject* evaluate9(const Eval9& f) {
    return pack(3,[&](size_t i) {
        if (!i) return pyz(f.energy);
        if (i==1) return rows9(f.j);
        return pack(f.bonds.size(),[&](size_t k) {
            return Py_BuildValue("(ii)",f.bonds[k].i,f.bonds[k].j);
        });
    });
}
// Called with the GIL. Inputs: table, species, x, fast [, p, j, t, mask, draw].
PyObject* run9(PyObject*, PyObject* args) try {
    need(length(args)==4 || length(args)==9);
    auto obj=item(args,0),sp=item(args,1),x=item(args,2);
    long fast=number(item(args,3));
    need(fast==0 || fast==1);
    static CoreCache9 cache;
    const Tables& tab=knots(obj);
    const CoreTable& core=cache.load(obj,tab);
    if (length(args)==4) return evaluate9(Eval9(sp,x,tab,core,fast));
    auto pp=item(args,4), jj=item(args,5), mask=item(args,7), draw=item(args,8);
    long tick=number(item(args,6));
    need(tick>=0 && tick<655360 && length(pp)==N9 && length(jj)==N9 &&
         length(sp)==N9 && length(x)==N9 && length(mask)<=N9 && PyCallable_Check(draw));
    vector<V> pos(N9),p(N9),old(N9),delta(N9);
    for (int i=0;i<N9;i++) {
        long el=number(item(sp,i));
        need(el==0 || el==1);
        auto v=triple(item(pp,i)),q=triple(item(x,i));
        old[i]=triple(item(jj,i));
        for (int h=0;h<3;h++) {
            need(q[h]>=0 && q[h]<box9);
            long u=small9(v[h])+small9(old[i][h]);
            p[i][h]=small9(u);
            long dx=drift(u,M[el]);
            delta[i][h]=dx;
            pos[i][h]=(q[h]+box9+dx)%box9;
        }
        need(square(delta[i])<=I(Q)*Q);
    }
    using Object=std::unique_ptr<PyObject,decltype(&Py_DecRef)>;
    Object target(rows9(pos),Py_DecRef);
    if (!target) return nullptr;
    Eval9 f(sp,target.get(),tab,core,fast);
    // B/M < 2^13. With the explicit 2^46 envelope even summing
    // 1152 weighted squared synchronized momenta uses <2^120.
    I work=0,resid=0,norm=0,raw=0,post=0,heat=0,kin=0;
    V recoil{},momentum{};
    int slot=0;
    long next=length(mask) ? number(item(mask,0)) : N9;
    for (int i=0;i<N9;i++) {
        int e=f.a[i].el;
        I factor=B/M[e];
        V r=p[i],g=f.j[i];
        if (i==next) {
            Object out(PyObject_CallFunction(draw,"lii(lll)",tick,i,e,g[0],g[1],g[2]),Py_DecRef);
            if (!out) return nullptr;
            p[i]=triple(out.get());
            slot++;
            next=slot<length(mask) ? number(item(mask,slot)) : N9;
        }
        for (int h=0;h<3;h++) {
            I u=r[h],v=small9(p[i][h]),k=g[h],both=k+old[i][h];
            work+=factor*u*both;
            resid+=delta[i][h]*both;
            norm+=both<0 ? -both : both;
            raw+=factor*u*(u+k);
            post+=factor*v*(v+k);
            heat+=factor*(u-v)*(u+v+k);
            recoil[h]+=long(u-v);
            momentum[h]+=long(v);
            kin+=factor*(2*v+k)*(2*v+k);
        }
    }
    need(slot==length(mask) && raw-post==heat);
    const I metrics[]={work,resid,norm,raw,post,heat,kin};
    return pack(6,[&](size_t k) {
        switch (k) {
            case 0: return target.release();
            case 1: return rows9(p);
            case 2: return evaluate9(f);
            case 3: return pack(7,[&](size_t h){return pyz(signed_z(metrics[h]));});
            case 4: return vec9(recoil);
            default: return vec9(momentum);
        }
    });
} catch (const std::bad_alloc&) {
    return PyErr_NoMemory();
} catch (const std::exception& e) {
    if (!PyErr_Occurred()) PyErr_SetString(PyExc_ValueError,e.what());
    return nullptr;
}
PyMethodDef api9[]={{"run",run9,METH_VARARGS,"Internal RM-9 evaluation or audited step."},
                    {nullptr,nullptr,0,nullptr}};
PyModuleDef module9={PyModuleDef_HEAD_INIT,"_rm9",nullptr,-1,api9,nullptr,nullptr,nullptr,nullptr};
}
PyMODINIT_FUNC PyInit__rm9(){return PyModule_Create(&module9);}
