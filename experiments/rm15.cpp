// RM-15. CPython batch stepper, no thermostat or ledger commits.
// Build as _qct using instructions in reactive_md_rm15.py.
#include "rm15_fit.h"
#include "rm15_ho2oh.h"

namespace {
constexpr int codes[][5]={{0,0,1,0},{1,0,0},{0,1,1},{0,0,1,1},{1,0,0,1,1}};
constexpr int sizes[]={4,3,3,4,5}, cuts[]={2,1,1,1,2};
constexpr int first[]={1,2,3,4,6};
constexpr long mid=2048*Q;
constexpr long radius10[]={40,27,29,45,56};
constexpr int bit(int i,int j) {return 1<<(i*5+j);}
struct Pattern {
    int required, cross, channel;
};
struct Judge {
    int c,n,s,wait,limit;
    int links=0,seen=0,valid=0,separated=0,contact=-1,close=-1;
    int since[12],runs[8]{},best[8]{},nt=0;
    Pattern targets[12];
    Judge(int k,int w,int l,bool long_case=false): c(k),n(sizes[k]),s(cuts[k]),wait(w),limit(l) {
        std::fill_n(since,12,-1);
        // Specify one product by its atom subset. Verify both stoichiometries
        // by enumeration below. Other intrawater HH distances do not matter.
        auto add=[&](int group,int required,int id) {
            int mask=0;
            for(int i=0;i<n;i++) for(int j=i+1;j<n;j++)
                if(((group>>i)^(group>>j))&1) mask|=bit(i,j);
            targets[nt++]={required,mask,id};
        };
        if(c==0) for(int h:{0,1,3}) {
            int req=0;
            for(int j:{0,1,3}) if(j!=h) req|=bit(std::min(j,2),std::max(j,2));
            add(1<<h,req,1);
        }
        if(c==1 || c==2) for(int j:{1,2}) add(1<<(3-j),bit(0,j),first[c]);
        if(c==2) for(int j:{1,2}) add(0,bit(0,j)|bit(1,2),7);
        if(c==3) {
            for(int j:{2,3}) add(1|(1<<j),bit(0,j)|bit(1,5-j),4);
            add(3,bit(0,1)|bit(2,3),5);
            if(long_case) {
                // Case 3 only. 6 = water + O, 2 = returned H + HOO
                // (including an exchange of which hydrogen is free).
                for(int j:{2,3}) {
                    add(1<<(5-j),bit(0,j)|bit(1,j),6);
                    for(int h:{0,1}) add(1<<(1-h),bit(h,j)|bit(2,3),2);
                }
            }
        }
        if(c==4) for(int o:{0,3,4}) {
            int req=0;
            for(int h:{1,2}) req|=bit(std::min(o,h),std::max(o,h));
            for(int i:{0,3}) for(int j:{3,4}) if(i<j && i!=o && j!=o) req|=bit(i,j);
            add(6|(1<<o),req,6);
        }
    }
    bool update(int tick,const V* x) {
        int near=0, shell=0;
        for(int i=0;i<n;i++) for(int j=i+1;j<n;j++) {
            V d;
            for(int k=0;k<3;k++) d[k]=x[i][k]-x[j][k];
            I sq=square(d);
            int m=bit(i,j), t=codes[c][i]+codes[c][j];
            if(sq<=I(2*Q)*(2*Q)) {
                near|=m;
                if(i<s && j>=s && contact<0) contact=tick;
            }
            if(100*sq<=I(22*Q)*(22*Q)) shell|=m;
            I cut=lo[t]*Q;
            bool inner=10000*sq<cut*cut;
            if(inner && i<s && j>=s && close<0) close=tick;
            cut=hi[t]*Q;
            if(inner) links|=m;
            else if(10000*sq>=cut*cut) links&=~m;
        }
        if(contact<0) return false;
        bool live=false;
        for(int j=0;j<nt;j++) {
            auto [req,mask,id]=targets[j];
            // For HO2* either H-O arm may persist provided the O-O stays.
            // Each partner set has its own consecutive-frame clock.
            if((links&req)!=req || (links&mask)) {since[j]=-1;continue;}
            seen|=1<<id;
            if(mask&near) {since[j]=-1;continue;}
            if(since[j]<0 && !(mask&shell) && tick-contact<=limit) {
                since[j]=tick; runs[id]++; separated|=1<<id;
            }
            if(since[j]>=0) {
                int time=tick-since[j];
                best[id]=std::max(best[id],time);
                if(time>=wait) {
                    valid|=1<<id;
                    if(id!=7) return true;
                } else live=true;
            }
        }
        return tick-contact>=limit && !live;
    }
    // Escape of the original pair at the launch radius (COM moving apart).
    // Only cut short if original internal bonds remain and no new ones.
    bool escaped(const V* x,const V* p) const {
        constexpr int initial[]={bit(0,1)|bit(2,3),bit(1,2),bit(1,2),
            bit(1,2)|bit(2,3),bit(0,1)|bit(2,3)|bit(3,4)};
        if(links!=initial[c]) return false;
        long a=0,d=0;
        V u{},v{},z{};
        for(int i=0;i<n;i++) {
            long m=M[codes[c][i]];
            (i<s?a:d)+=m;
            for(int h=0;h<3;h++) {
                (i<s?u:v)[h]+=m*(x[i][h]-mid);
                if(i<s) z[h]+=p[i][h];
            }
        }
        I sq=0,dot=0;
        for(int h=0;h<3;h++) {
            I w=I(u[h])*d-I(v[h])*a;
            // Off-ledger shell test to one position unit per axis.
            w/=a*d;
            sq+=w*w; dot+=w*z[h];
        }
        I edge=I(radius10[c])*Q;
        return sq>edge*edge/100 && dot>0;
    }
};
void check(const V& v,long bound) {
    for(long a:v) need(a>-bound && a<bound);
}
PyObject* array_py(const V* v,int n) {
    PyObject* o=PyTuple_New(n);
    for(int i=0;i<n;i++) PyTuple_SET_ITEM(o,i,Py_BuildValue("(lll)",v[i][0],v[i][1],v[i][2]));
    return o;
}
// An independent, absorbing case-3 observer for each RM-21 deadline.
// The hysteretic HOOH subgraph may coexist with extra edges. Follow the
// first formation through the first OO break even if an OH changes first.
struct Window {
    int stop=-1,kind=-1,split=-1,formation=-1,rupture=-1;
    void observe(Judge& j,int t,int guard,const V* x,const V* p,V* out_x,V* out_p) {
        if(stop>=0) return;
        bool done=j.update(t,x);
        if(j.contact>=0 && formation<0) {
            for(int o:{2,3}) {
                int chain=bit(2,3)|bit(0,o)|bit(1,5-o);
                if((j.links&chain)==chain) formation=t;
            }
        }
        if(formation>=0 && rupture<0 && !(j.links&bit(2,3))) rupture=t;
        if(done) {
            kind=0;
            for(int id:{2,4,5,6}) if(j.valid&(1<<id)) {
                kind=id;
                split=t-j.wait-j.contact;
            }
        } else if(t%16==0 && j.escaped(x,p)) kind=1;
        else if(j.contact<0 && t>=guard) kind=3;
        else return;
        stop=t;
        std::copy_n(x,j.n,out_x);
        std::copy_n(p,j.n,out_p);
    }
    PyObject* record(const Judge& j,const V* x,const V* p) const {
        return Py_BuildValue("(iiiiiiiNN)",stop,kind,j.contact,split,formation,rupture,j.links,
            array_py(x,j.n),array_py(p,j.n));
    }
};
// RM-25: one scalar on the isolated H | HOO stencil. Coordinates are
// unwrapped in this driver. Each probe varies just ONE graph edge.
namespace capture {
using fit::P;
using fit::mul;
using fit::round_div;
struct Gate {
    V d;
    I s, value;
    int low, high;
    bool varying;
    Gate(const V& a,const V& b,int l,int h):low(l),high(h) {
        for(int k=0;k<3;k++) d[k]=a[k]-b[k];
        s=square(d);
        // Both unit probes stay on the same plateau outside this halo.
        I inner=l*Q-100, outer=h*Q+100;
        varying=10000*s>inner*inner && 10000*s<outer*outer;
        value=weight(s);
    }
    I weight(I sq) const {
        I inner=low*Q, outer=high*Q;
        if(10000*sq<=inner*inner) return P;
        if(10000*sq>=outer*outer) return 0;
        return fit::fall(fit::root(sq),low,high);
    }
};
I gate(I oo,I a,I b) {
    return mul(oo,P-mul(P-a,P-b));
}
// s = |d02+d03|^2, so s/2048 is (R/4)^2 at scale P. Reject
// distant pairs before cubing. All fixed-point products fit signed
// 128 bits (largest possible numerator is below 15 P^2).
struct Radial {
    I w=0, depth=0;
    explicit Radial(I s) {
        if(s>=I(8*Q)*(8*Q)) return;
        w=s<=I(7*Q)*(7*Q) ? P : fit::fall(fit::root(s)/2,350,400);
        I u=round_div(s,2048);
        depth=round_div(fit::at(147,10)*P,4096*mul(mul(u,u),u)+64*P);
    }
    I energy(I g) const {return -mul(mul(g,w),depth);}
};
void add(const V* x,V* kick) {
    V d;
    for(int k=0;k<3;k++) d[k]=(x[0][k]-x[2][k])+(x[0][k]-x[3][k]);
    I s=square(d);
    if(s>=I(8*Q+1)*(8*Q+1)) return;
    Gate oo(x[2],x[3],160,200);
    if(!oo.value && !oo.varying) return;
    Gate a(x[1],x[2],125,168), b(x[1],x[3],125,168);
    I g=gate(oo.value,a.value,b.value);
    auto apply=[&](int i,int j,int k,I diff) {
        I u=kick[i][k]+diff, v=kick[j][k]-diff;
        need(u>=LONG_MIN && u<=LONG_MAX && v>=LONG_MIN && v<=LONG_MAX);
        kick[i][k]=long(u); kick[j][k]=long(v);
    };
    // A probe of either incoming arm changes the sum by the same unit.
    if(g) for(int k=0;k<3;k++) if(d[k]) {
        I diff=Radial(s+1-2*d[k]).energy(g)-Radial(s+1+2*d[k]).energy(g);
        apply(0,2,k,diff);
        apply(0,3,k,diff);
    }
    if(!oo.varying && !a.varying && !b.varying) return;
    Radial radial(s);
    if(!radial.w) return;
    auto probe=[&](Gate& e,int i,int j) {
        if(!e.varying) return;
        I saved=e.value;
        for(int k=0;k<3;k++) if(e.d[k]) {
            e.value=e.weight(e.s+1-2*e.d[k]);
            I left=radial.energy(gate(oo.value,a.value,b.value));
            e.value=e.weight(e.s+1+2*e.d[k]);
            apply(i,j,k,left-radial.energy(gate(oo.value,a.value,b.value)));
        }
        e.value=saved;
    };
    probe(oo,2,3); probe(a,1,2); probe(b,1,3);
}
} // namespace capture
// mode=-1 returns kicks, mode>0 returns exactly that many steps.
// mode=0 runs the original product observer, -2 the RM-19 extension.
// -3 uses two all-exit windows (horizon, multiplicity at args 8,9).
// -4 is the RM-21 non-H|HOO control, retaining the 300 fs launch guard
// multiplier for both deadlines. Fixed-spin probes also use arg 9.
PyObject* run(PyObject*,PyObject* args) {
    try {
        auto param=[&](int i) {
            long value=number(item(args,i));
            need(value>=INT_MIN && value<=INT_MAX);
            return int(value);
        };
        int law=param(0), c=param(1);
        int mode=param(4), wait=param(5), limit=param(6);
        const bool tagged=law==14 || law==17;
        need(c>=0 && c<5 && (law==6 || law==8 || law==9 || law==10 || law==11 || law==12 || law==13 || tagged));
        bool follow=mode==-2, paired=mode==-3, control=mode==-4;
        need(mode>=-4 && mode<1000000 && wait>0 && wait<100000 && limit>0);
        int horizon=(follow || paired)?param(8):limit;
        // RM-29 only. Keep the original precontact guard independent of
        // the two post-contact clocks. Leave every legacy limit unchanged.
        const bool rm29=paired && tagged && c==3 && wait==20117 &&
                        limit==201168 && horizon==2011687;
        need(control ? ((law==9 || tagged) && c!=3 && limit<=201168) : (limit<100000 || rm29));
        const bool saddle20=law==12 || law==13;
        need(!follow || (law==9 && c==3 && horizon>=limit && horizon<1000000));
        need(!paired || rm29 || ((law==9 || law==11 || tagged) && c==3 && horizon>=limit && horizon<1000000));
        int spin=(paired || (tagged && length(args)>9))?param(9):0;
        need(spin==0 || (tagged && c==3 && (spin==1 || spin==3)));
        if(tagged && c==3) need(mode!=0 && (!paired || spin!=0));
        static const Old old(knots(item(args,7)));
        int n=sizes[c];
        V x[5],p[5],kick[5],mom{};
        for(int i=0;i<n;i++) {
            x[i]=triple(item(item(args,2),i)); p[i]=triple(item(item(args,3),i));
            check(p[i],1L<<52);
            for(int h=0;h<3;h++) mom[h]+=p[i][h];
        }
        Judge obs(c,wait,limit,paired);
        Judge longer(c,wait,horizon,follow || paired);
        Window early,late;
        int short_tick=-1,end_tick=-1,split=-1,kind=-1,at200=-1;
        V sx[5],sp[5],ex[5],ep[5];
        int tick=0, status=0;
        bool common=law==8 || law==10 || law==11 || (saddle20 && c==4);
        for(;;tick++) {
            for(int i=0;i<n;i++) for(long a:x[i]) need(a>mid/2 && a<mid+mid/2);
            // If no mixed star is geometrically possible throughout this
            // path, TRANSFER and ATCT have identical kicks, including at
            // launch. Accumulate the certificate without looking at outcomes.
            // For 10 vs 9, require no mixed star and no peroxide.
            // H|OO has only one hydrogen. In cases 3 and 4 an HOOH
            // must include at least one edge crossing the initial split.
            if(common && (law==10 || law==11) && c>=3) {
                for(int i=0;i<cuts[c];i++) for(int j=cuts[c];j<n;j++) {
                    V delta;
                    for(int k=0;k<3;k++) delta[k]=x[i][k]-x[j][k];
                    I cut=fit::cutoff[codes[c][i]+codes[c][j]]*Q+100;
                    if(10000*square(delta)<=cut*cut) common=false;
                }
            }
            if(common && (law==8 || (law==10 && c<2))) {
                for(int h=0;h<n;h++) if(!codes[c][h]) {
                    bool hh=false,oh=false;
                    for(int i=0;i<n;i++) if(i!=h) {
                        V delta;
                        for(int k=0;k<3;k++) delta[k]=x[h][k]-x[i][k];
                        I cut=fit::cutoff[codes[c][i]]*Q+100;
                        if(10000*square(delta)<=cut*cut) (codes[c][i]?oh:hh)=true;
                    }
                    if(hh && oh) common=false;
                }
            }
            if(paired) {
                const int guard=rm29 ? 301750 : 10*limit;
                early.observe(obs,tick,guard,x,p,sx,sp);
                late.observe(longer,tick,guard,x,p,ex,ep);
                if(early.stop>=0 && late.stop>=0) break;
            } else if(follow) {
                if(short_tick<0) {
                    if(obs.update(tick,x)) status=obs.valid&126?1:2;
                    else if(tick%16==0 && obs.escaped(x,p)) status=0;
                    else if(obs.contact<0 && tick>=10*limit) status=3;
                    else status=-1;
                    if(status>=0) {
                        short_tick=tick;
                        std::copy_n(x,n,sx); std::copy_n(p,n,sp);
                    }
                }
                if(obs.contact>=0 && tick-obs.contact==wait) {
                    at200=0;
                    for(int i=0;i<n;i++) for(int j=i+1;j<n;j++) {
                        V d;
                        for(int k=0;k<3;k++) d[k]=x[i][k]-x[j][k];
                        I cut=hi[codes[c][i]+codes[c][j]]*Q;
                        if(10000*square(d)<cut*cut) at200|=bit(i,j);
                    }
                }
                if(end_tick<0) {
                    if(longer.update(tick,x)) {
                        kind=0;
                        for(int id:{2,4,5,6}) if(longer.valid&(1<<id)) {
                            kind=id;
                            split=tick-wait-longer.contact;
                        }
                    } else if(tick%16==0 && longer.escaped(x,p)) kind=1;
                    else if(longer.contact<0 && tick>=10*limit) kind=3;
                    if(kind>=0) {
                        end_tick=tick;
                        std::copy_n(x,n,ex); std::copy_n(p,n,ep);
                    }
                }
                if(short_tick>=0 && end_tick>=0) break;
            } else if(mode==0 || control) {
                if(obs.update(tick,x)) {status=obs.valid&126?1:2;break;}
                if(tick%16==0 && obs.escaped(x,p)) {status=0;break;}
                if(obs.contact<0 && tick>=(control?301750:10*limit)) {status=3;break;}
            } else if(tick==mode) break;
            if(law==6) old.eval(n,codes[c],x,kick);
            else {
                // RM-25 prepares the label at launch. The observer's 2 Å
                // contact still sets both clocks, independent of the tail.
                int label=paired && law!=17 && obs.contact<0 ? 0 : spin;
                fit::Model().eval(n,codes[c],x,kick,saddle20?9:law,label);
                if(law==17 && spin==1) capture::add(x,kick);
                if(saddle20 && c==4 && ho2oh::add(law,x,kick)) common=false;
            }
            if(mode==-1) return array_py(kick,n);
            for(int i=0;i<n;i++) {
                check(kick[i],1L<<55);
                V d;
                for(int h=0;h<3;h++) {
                    p[i][h]+=2*kick[i][h];
                    d[h]=drift(p[i][h],128*M[codes[c][i]]);
                    x[i][h]+=d[h];
                }
                need(square(d)<=I(Q)*Q);
            }
        }
        // Include the final phase when certifying absence of the RM-20 halo.
        if(saddle20 && common) {
            V test[5]{};
            if(ho2oh::add(law,x,test)) common=false;
        }
        for(int i=0;i<n;i++) for(int h=0;h<3;h++) mom[h]-=p[i][h];
        need(mom==V{});
        if(paired) return Py_BuildValue("(NN)",early.record(obs,sx,sp),late.record(longer,ex,ep));
        if(follow) return Py_BuildValue("(iiiiiiiiiiiiNNiiiiNN)",short_tick,status,obs.contact,obs.close,
            obs.seen,obs.separated,obs.valid,obs.best[4],obs.best[5],obs.runs[4],obs.runs[5],0,
            array_py(sx,n),array_py(sp,n),end_tick,kind,split,at200,array_py(ex,n),array_py(ep,n));
        int i=first[c],j=c==2?7:c==3?5:0;
        return Py_BuildValue("(iiiiiiiiiiiiNN)",tick,status,obs.contact,obs.close,obs.seen,obs.separated,
            obs.valid,obs.best[i],obs.best[j],obs.runs[i],obs.runs[j],int(common),array_py(x,n),array_py(p,n));
    } catch(const std::exception& ex) {PyErr_SetString(PyExc_ValueError,ex.what());return nullptr;}
}
PyObject* trace(PyObject*,PyObject* args) {
    try {
        int c=number(item(args,0)), wait=number(item(args,1));
        need(c>=0 && c<5 && wait>0);
        Judge obs(c,wait,1000000);
        auto seq=item(args,2);
        for(int t=0;t<length(seq);t++) {
            V x[5];
            for(int i=0;i<sizes[c];i++) {x[i]=triple(item(item(seq,t),i)); check(x[i],1L<<46);}
            // Synthetic traces start at encounter.
            obs.contact=0;
            if(obs.update(t,x)) break;
        }
        return Py_BuildValue("(iii)",obs.seen,obs.separated,obs.valid);
    } catch(const std::exception& ex) {PyErr_SetString(PyExc_ValueError,ex.what());return nullptr;}
}
#include "rm15_argon.h"
PyMethodDef qct_api[]={{"run",run,METH_VARARGS,nullptr},{"trace",trace,METH_VARARGS,nullptr},
    {"argon",ar::run,METH_VARARGS,nullptr},{nullptr,nullptr,0,nullptr}};
PyModuleDef qct_module={PyModuleDef_HEAD_INIT,"_qct",nullptr,-1,qct_api};
}
PyMODINIT_FUNC PyInit__qct(){return PyModule_Create(&qct_module);}
