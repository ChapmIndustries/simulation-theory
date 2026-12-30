// Included in rm15.cpp inside the private namespace. Case 5 has its own
// seven-body state. Never use an Ar code to index a two-species table.
#pragma once
namespace ar {
constexpr int count=7;
constexpr long mass[]={M[0],M[1],M[1],40907,40907,40907,40907};
constexpr int diameter[]={6,7,7,8,8,8,8};  // twice support in Å
V delta(V a,const V& b,long box) {
    for(int k=0;k<3;k++) {
        a[k]-=b[k];
        if(a[k]>=box/2) a[k]-=box;
        if(a[k]<-box/2) a[k]+=box;
    }
    return a;
}
I pair_energy(I s,int twice) {
    // (twice*Q/2)^2 / P = 8*twice^2 exactly. Each projection
    // nearest-even. The largest signed product is 16*P^2 = 2^122.
    I t=fit::P-fit::round_div(s,8*twice*twice);
    if(t<=0) return 0;
    I u=fit::mul(t,t);
    return fit::round_div(16*u*u,fit::P);
}
bool evaluate(const V* x,V* j,long box) {
    // Unwrap both O around H. Any close OO missed by this tree has
    // to straddle the H image seam. Recenter on an oxygen in that
    // case (H cannot then be close to either O, since L >= 14).
    V y[3]={{},delta(x[1],x[0],box),delta(x[2],x[0],box)};
    if(square(delta(x[1],x[2],box))<=I(2*Q+1)*(2*Q+1)) {
        y[0]=delta(x[0],x[1],box); y[1]={}; y[2]=delta(x[2],x[1],box);
    }
    fit::Model().eval(3,codes[2],y,j,9);
    std::fill(j+3,j+count,V{});
    bool active=false;
    for(int a=3;a<count;a++) for(int i=0;i<a;i++) {
        V d=delta(x[i],x[a],box);
        I s=square(d), cut=diameter[i]*Q/2;
        if(s>(cut+1)*(cut+1)) continue;
        if(i<3 && s<cut*cut) active=true;
        for(int k=0;k<3;k++) {
            I left=pair_energy(s-2*d[k]+1,diameter[i]);
            I right=pair_energy(s+2*d[k]+1,diameter[i]);
            I v=left-right;
            need(v>-(I(1)<<45) && v<(I(1)<<45));
            need(j[i][k]>-(1L<<60) && j[i][k]<(1L<<60));
            j[i][k]+=long(v); j[a][k]-=long(v);
        }
    }
    return active;
}
struct Watch {
    int contact=-1, collision=-1, since[2]={-1,-1}, duration=0;
    bool links[3]={}, complete=false;
    bool stop(int t,const V* x,const V* p,long box,int horizon,int cap,bool active) {
        V a=delta(x[0],x[1],box), b=delta(x[0],x[2],box);
        I s[]={square(a),square(b),square(delta(x[1],x[2],box))};
        if(contact<0 && std::min(s[0],s[1])<=I(2*Q)*(2*Q)) contact=t;
        if(contact>=0 && active && collision<0) collision=t;
        bool far=false;
        for(int i=0;i<3;i++) {
            int kind=i==2?2:1;
            I edge=(links[i]?hi[kind]:lo[kind])*Q;
            links[i]=(10000*s[i]<edge*edge);
            if(4*s[i]>I(11*Q)*(11*Q)) far=true;
        }
        duration=0;
        for(int i=0;i<2;i++) {
            if(!links[2] || !links[i]) since[i]=-1;
            else {
                if(since[i]<0) since[i]=t;
                duration=std::max(duration,t-since[i]);
            }
        }
        if(far) return true;
        if(contact>=0) return complete=(t-contact>=horizon);
        if(t>=cap) return true;
        if(!(t%16) && links[2]) {
            // 2*(H - O2 COM), with translation of HOO removed from
            // the sign of the radial velocity.
            V w{};
            I radial=0;
            for(int k=0;k<3;k++) {
                w[k]=a[k]+b[k];
                radial+=I(w[k])*(I(2*M[1])*p[0][k]-I(M[0])*(p[1][k]+p[2][k]));
            }
            if(25*square(w)>I(29*Q)*(29*Q) && radial>0) return true;
        }
        return false;
    }
};
PyObject* run(PyObject*,PyObject* args) {
    try {
        need(length(args)==7 && number(item(args,0))==5);
        long box=number(item(args,1)), mode=number(item(args,4));
        long horizon=number(item(args,5)), cap=number(item(args,6));
        need(box==14*Q || box==20*Q || box==32*Q);
        need(mode>=-1 && mode<=1000000 && horizon>0 && horizon<=1000000 && cap>0 && cap<=1000000);
        need(length(item(args,2))==count && length(item(args,3))==count);
        V x[count], p[count], j[count], total{};
        for(int i=0;i<count;i++) {
            x[i]=triple(item(item(args,2),i));
            p[i]=triple(item(item(args,3),i));
            check(p[i],1L<<52);
            for(int k=0;k<3;k++) {
                need(x[i][k]>=0 && x[i][k]<box);
                total[k]+=p[i][k];
            }
        }
        Watch obs;
        int t=0;
        for(;;++t) {
            bool active=evaluate(x,j,box);
            if(mode==-1) return array_py(j,count);
            if(mode ? t==mode : obs.stop(t,x,p,box,int(horizon),int(cap),active)) break;
            V net{};
            for(int i=0;i<count;i++) {
                check(j[i],1L<<55);
                V d{};
                for(int k=0;k<3;k++) {
                    p[i][k]+=2*j[i][k];
                    net[k]+=p[i][k];
                    d[k]=drift(p[i][k],128*mass[i]);
                    x[i][k]+=d[k];
                    if(x[i][k]<0) x[i][k]+=box;
                    if(x[i][k]>=box) x[i][k]-=box;
                }
                check(p[i],1L<<52);
                need(square(d)<=I(Q)*Q);
            }
            need(net==total);
        }
        return Py_BuildValue("(iiiiiNN)",t,obs.contact,obs.collision,obs.duration,int(obs.complete),
                             array_py(x,count),array_py(p,count));
    } catch(const std::exception& e) {PyErr_SetString(PyExc_ValueError,e.what());return nullptr;}
}
} // namespace ar
