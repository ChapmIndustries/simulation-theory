// RM-26 native 8-phase stencil. g++ -O3 -std=c++17 -fPIC -shared
// air_box.cpp -lgmpxx -lgmp -o _air_box.so. See simtheory.hot_air for the wire.
#include "air_forces.hpp"
#include <algorithm>
#include <array>
#include <cstring>
#include <map>
#include <set>
#include <stdexcept>
#include <string>
#include <tuple>
#include <vector>

namespace ca {
using Pair = std::pair<int,int>;
using Triad = std::array<int,3>;
using Gate = int (*)(L, int, int, int, const L*, const L*);
using Notice = void (*)(L, int, int, int, int);
constexpr L base = 1879326696;
constexpr I cutoff = I(2*Q)*(2*Q);
constexpr I halo = I(2*Q+1)*(2*Q+1);
constexpr I entry = I(6*Q)*(6*Q);
constexpr I release = I(25*Q/4)*(25*Q/4);
constexpr int mass[] = {0,16383,14339};
static I norm(const Vec& v) {
    return I(v[0])*v[0]+I(v[1])*v[1]+I(v[2])*v[2];
}
static Pair edge(int a, int b) {return {std::min(a,b),std::max(a,b)};}
static Vec add(const Vec& a,const Vec& b) {
    return {a[0]+b[0],a[1]+b[1],a[2]+b[2]};
}
static void require(bool ok,const char* msg) {if (!ok) throw std::runtime_error(msg);}
struct Mark { L tick; int code; bool touched; };

struct Box {
    int n;
    L side,tick=0;
    std::vector<int> sp;
    std::vector<Vec> x,p,j;
    const L* table[6]{};
    Gate gate;
    Notice notice;
    const bool saddle;
    std::vector<Pair> nearby,strict;
    std::vector<std::vector<int>> halo_ids;
    std::map<Pair,int> age;
    std::map<Triad,Mark> marks;
    std::vector<int> partner,instant;
    std::vector<Edge> edges;
    I potential=0;
    std::vector<L> wire;
    // Optional passive observer, outside the state and the legacy wire.
    bool watch=false,contacted=false;
    std::vector<L> observations;
    Box(int count,L length,const int* species,const L* pos,const L* mom,const L** rows,Gate g,Notice e,
        bool use_saddle=false)
        : n(count),side(length),sp(species,species+n),x(n),p(n),j(n),gate(g),notice(e),saddle(use_saddle),
          halo_ids(n),partner(n,-1),instant(n,-1) {
        require(n>0 && n<=4096 && side>=24*Q && side<=256*Q,"box dimensions");
        for (int k: {2,4,5}) table[k]=rows[k];
        for(int a=0;a<n;a++) {
            require(sp[a]==1 || sp[a]==2,"N/O only");
            for(int k=0;k<3;k++){
                x[a][k]=pos[3*a+k]; p[a][k]=mom[3*a+k];
                require(0<=x[a][k] && x[a][k]<side,"bad position");
            }
        }
        rebuild(); evaluate();
    }
    Vec diff(const std::vector<Vec>& y,int a,int b) const {
        Vec d{};
        for (int k=0;k<3;k++) {
            L u=y[a][k]-y[b][k];
            d[k]=u>=side/2?u-side:u< -side/2?u+side:u;
        }
        return d;
    }
    void rebuild() {
        // Subdivide each >=8 A owner cell into search bins where useful.
        // Within 8 phases two atoms move <=1/4 A in relative distance.
        // A 3 A crossing requires both current distances <=4.02 A.
        // Law 21 has no entry gates. Retain the whole force halo plus
        // the same eight-phase skin, without building crossing lists.
        const L reach=saddle ? 2*Q+1+Q/4 : 9*Q/2;
        int nc=int(side/(9*Q/2));
        std::vector<std::vector<int>> cells(nc*nc*nc);
        nearby.clear();
        for(auto& local:halo_ids) local.clear();
        for(int b=0;b<n;b++){
            int u=int(x[b][0]*nc/side),v=int(x[b][1]*nc/side),w=int(x[b][2]*nc/side);
            for(int a1: {nc-1,nc,nc+1}) for(int a2: {nc-1,nc,nc+1}) for(int a3: {nc-1,nc,nc+1}) {
                int idx=(((u+a1)%nc*nc+(v+a2)%nc)*nc+(w+a3)%nc);
                for(int a: cells[idx])
                    if(norm(diff(x,a,b))<=I(reach)*reach) {
                        nearby.emplace_back(a,b);
                        if(!saddle) {
                            halo_ids[a].push_back(b);
                            halo_ids[b].push_back(a);
                        }
                    }
            }
            cells[(u*nc+v)*nc+w].push_back(b);
        }
    }
    void crossings(const std::vector<Vec>& old) {
        for(auto it=marks.begin();it!=marks.end();) {
            auto [a,b,c]=it->first;
            // After exchange a product may remain bound while the spectator
            // leaves the halo. Absence means distance >4.25 A by the skin bound.
            // For an intact target this implies midpoint distance >3.25 A.
            const auto& local=halo_ids[a];
            bool first=std::find(local.begin(),local.end(),b)!=local.end();
            bool second=std::find(local.begin(),local.end(),c)!=local.end();
            Vec u=first?diff(x,a,b):Vec{},v=second?diff(x,a,c):Vec{};
            bool clear=(!first || norm(u)>=cutoff) && (!second || norm(v)>=cutoff);
            if(clear && (!first || !second || norm(add(u,v))>release || norm(diff(x,b,c))>=cutoff)){
                notice(tick,a,b,c,2);
                it=marks.erase(it);
            } else {
                if(!clear && !it->second.touched){
                    notice(tick,a,b,c,1);
                    it->second.touched=true;
                }
                ++it;
            }
        }
        for(auto [l,r]:nearby){
            if(sp[l]==sp[r]) continue;
            int a=l,b=r;
            if(partner[a]!=-1) std::swap(a,b);
            int c=partner[b];
            if(partner[a]!=-1 || c<=b || partner[c]!=b || sp[c]!=sp[b]) continue;
            Vec u=diff(x,a,b),v=diff(x,a,c),d=add(u,v);
            // A bonded target at the seam must use a consistent image.
            if(norm(u)>I(17*Q/4)*(17*Q/4) || norm(v)>I(17*Q/4)*(17*Q/4)) continue;
            if(norm(d)>entry || norm(add(diff(old,a,b),diff(old,a,c)))<=entry) continue;
            Triad ids{a,b,c};
            if(marks.count(ids)) continue;
            require(norm(u)>=cutoff && norm(v)>=cutoff,"entrance inside support");
            L momenta[9];
            for(int z=0;z<3;z++) for(int k=0;k<3;k++) momenta[3*z+k]=p[ids[z]][k];
            int code=gate(tick,a,b,c,d.data(),momenta);
            require(code>=0 && code<=7,"surface callback");
            marks.emplace(ids,Mark{tick,code,false});
            if(watch && (code&1)){
                observations.insert(observations.end(),{tick,2,a,b,c});
                for(int id:ids) for(L z:x[id]) observations.push_back(z);
                for(L z:momenta) observations.push_back(z);
            }
        }
    }
    static void connect(std::vector<int>& graph,int a,int b) {
        graph[a]=graph[a]==-1?b:-2;
        graph[b]=graph[b]==-1?a:-2;
    }
    void evaluate() {
        std::set<Pair> blocked;
        for(auto& [ids,m]:marks) if(!(m.code&1)) {
            blocked.insert(edge(ids[0],ids[1])); blocked.insert(edge(ids[0],ids[2]));
        }
        edges.clear();
        std::map<Pair,int> next;
        std::fill(partner.begin(),partner.end(),-1);
        for(auto key:nearby) {
            auto [a,b]=key;
            Vec d=diff(x,a,b);
            I r=norm(d);
            if(r>halo || (!blocked.empty() && blocked.count(key))) continue;
            edges.push_back({a,b,d});
            if(r>=cutoff) continue;
            if(watch && n==3 && a==0 && !contacted){
                observations.insert(observations.end(),{tick,3,a,b});
                contacted=true;
            }
            L lo=sp[a]!=sp[b]?150:sp[a]==1?160:145;
            auto it=age.find(key);
            int t=it==age.end()?0:it->second;
            if(t<33) {
                if(10000*r>=I(lo*Q)*(lo*Q)) continue;
                t=tick==0?33:t+1;
            }
            next.emplace(key,t);
            if(t==33) {
                connect(partner,a,b);
                if(watch && (it==age.end() || it->second!=33))
                    observations.insert(observations.end(),{tick,1,a,b});
            }
        }
        if(watch) for(const auto& [key,t]:age) if(t==33 && !next.count(key))
            observations.insert(observations.end(),{tick,0,key.first,key.second});
        age.swap(next);
        potential=forces(edges,sp.data(),n,table,j.data(),strict,saddle);
        std::fill(instant.begin(),instant.end(),-1);
        for(auto [a,b]:strict) connect(instant,a,b);
    }
    void drift() {
        std::vector<Vec> old;
        if(!saddle) old=x;
        for(int a=0;a<n;a++) {
            Vec move{};
            for(int k=0;k<3;k++) {
                p[a][k]+=2*j[a][k];
                move[k]=nearest(p[a][k],128*mass[sp[a]]);
                x[a][k]=(x[a][k]+move[k]+side)%side;
            }
            require(norm(move)<=I(Q/64)*(Q/64),"skin bound");
        }
        ++tick;
        if(!saddle) crossings(old);
        evaluate();
    }
    void sample(I* out) const {
        // Signed 128-bit: 4096*3*2^17*2^90 < 2^121 per sum.
        // Kinetic columns are centered. Keep -|J|^2 in the cross energy.
        require(potential>-(I(1)<<65) && potential<(I(1)<<65),"energy capacity");
        std::fill(out,out+14,0);
        out[0]=potential*(I(1)<<29)*base;
        for(int a=0;a<n;a++){
            int s=sp[a];
            I factor=base/mass[s];
            for(int k=0;k<3;k++) {
                L r=p[a][k],z=j[a][k];
                constexpr L bound=L(1)<<44;
                require(r> -bound && r<bound && z> -bound && z<bound,"momentum capacity");
                out[0]+=factor*r*(r+2*z);
                out[s]+=factor*(r+z)*(r+z);
                out[3+3*(s-1)+k]+=r;
            }
            for(int h=0;h<2;h++) {
                const auto& graph=h?instant:partner;
                int b=graph[a];
                if(b==-1 && s==2) ++out[10+h*2];
                if(b>a && graph[b]==a && s!=sp[b]) ++out[9+h*2];
            }
            if(partner[a]==-1 && s==1) ++out[13];
        }
    }
    void encode() {
        wire.clear();
        for(auto* rows:{&x,&p,&j}) for(auto& v:*rows) for(L y:v) wire.push_back(y);
        wire.push_back(L(age.size()));
        for(auto [key,a]:age) wire.insert(wire.end(),{key.first,key.second,a});
        wire.push_back(L(marks.size()));
        for(auto [ids,m]:marks) wire.insert(wire.end(),{ids[0],ids[1],ids[2],m.tick,m.code,m.touched});
    }
};
static thread_local std::string error;
}
using namespace ca;
extern "C" const char* air_error(){return error.c_str();}
extern "C" void* air_init(int n,L side,const int* s,const L* x,const L* p,const L** rows,Gate g,Notice e){
    try {return new Box(n,side,s,x,p,rows,g,e);}
    catch(const std::exception& ex){error=ex.what();return nullptr;}
}
extern "C" void* air_init_saddle(int n,L side,const int* s,const L* x,const L* p,const L** rows,Gate g,Notice e){
    try {return new Box(n,side,s,x,p,rows,g,e,true);}
    catch(const std::exception& ex){error=ex.what();return nullptr;}
}
extern "C" void air_free(Box* box){delete box;}
// Enable before the first step, then read once after every block.
extern "C" int air_observe(Box* box,const L** data){
    box->watch=true;
    *data=box->observations.data();
    return int(box->observations.size());
}
extern "C" int air_run(Box* box,int steps,const L* p,void* stats,const L** data){
    try {
        box->observations.clear();
        if(p) for(int i=0;i<box->n;i++) for(int k=0;k<3;k++) box->p[i][k]=p[3*i+k];
        require(steps>=0 && steps<=8,"length");
        if(steps) box->rebuild();
        for(int t=0;t<=steps;t++){
            if(t) box->drift();
            I row[14];
            box->sample(row);
            std::memcpy(static_cast<char*>(stats)+t*sizeof row,row,sizeof row);
        }
        box->encode();
        *data=box->wire.data();
        return int(box->wire.size());
    } catch(const std::exception& ex){error=ex.what();return -1;}
}
