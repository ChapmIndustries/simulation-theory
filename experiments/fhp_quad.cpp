// FHP-I. Joint collisions only on contact blocks. A separated quartet
// uses four 6 by 6 contractions. No grid of four absolute positions.
#include <algorithm>
#include <array>
#include <cstdint>
#include <vector>
#include <stdexcept>
#include <cmath>
#include <memory>
#include <cstdio>
#include <fstream>
using namespace std;
using Four = array<int,4>;
using Key = uint64_t;

struct Part {
    Four start, dim;
    int begin, size;
};
struct Label {
    Four mask, site, dir;
    int legs, reverse;
};
struct Layout {
    vector<Part> parts;
    vector<Label> labels;
    vector<int> offset;
};
struct Block {
    Four site;
    int layout, base;
    double weight;
};
struct Entry {
    Key key = 0;
    int block = -1, action = 0;
};
struct Table {
    vector<Entry> a = vector<Entry>(1024);
    size_t used = 0;
    Entry& find(Key key) {
        size_t i = (key * 11400714819323198485ull) >> (64 - __builtin_ctzll(a.size()));
        while(a[i].block >= 0 && a[i].key != key) i = (i+1)&(a.size()-1);
        return a[i];
    }
    bool add(Entry e) {
        if(used*3 >= a.size()*2) {
            vector<Entry> tmp(2*a.size());
            tmp.swap(a);
            for(auto p:tmp) if(p.block>=0) find(p.key)=p;
        }
        Entry& f=find(e.key);
        if(f.block>=0) return false;
        f=e;
        ++used;
        return true;
    }
};

struct Model {
    int L, n, width=0;
    const double* v;
    int back[4096][6], sym[4][4096], mask[4][64]{};
    vector<Block> blocks;
    Table dict;
    Layout layouts[5]; // 0 reserved for three singles only
    int sub(int a,int b) const {
        int x=a/L-b/L, y=a%L-b%L;
        return (x+(x<0?L:0))*L+y+(y<0?L:0);
    }
    int pos(int x,int y) const {
        return (x+3*L)%L*L+(y+3*L)%L;
    }
    static int code(Four a) {
        return a[0]+(a[1]<<6)+(a[2]<<12)+(a[3]<<18);
    }
    Model(int side,const int* e,const int* groups,const double* vertex):
        L(side), n(L*L), v(vertex) {
        for(int s=0;s<n;s++) {
            for(int i=0;i<6;i++) back[s][i]=pos(s/L-e[2*i],s%L-e[2*i+1]);
            for(int h=0;h<4;h++) {
                int x=s/L,y=s%L,z=h&2?-1:1;
                if(h&1) {x+=y; y=-y;}
                sym[h][s]=pos(z*x,z*y);
                if(!s) for(int m=1;m<64;m++) for(int i=0;i<6;i++)
                    if(m>>i&1) mask[h][m]|=1<<((6+((h&1)?-i:i)+(h&2?3:0))%6);
            }
        }
        int first[]={0,0,6,21,41,56};
        for(int id=0;id<=4;id++) {
            int k=id?id:3;
            auto& q=layouts[id];
            if(k<4) q.offset.assign(1<<(6*k),-1);
            // Each allowed degree partition indexes one Cartesian product.
            for(int b=0;b<(1<<(2*k));b++) {
                Part p{{},{},int(q.labels.size()),1};
                int degree=0;
                for(int i=0;i<k;i++) {
                    int d=1+((b>>(2*i))&3);
                    degree+=d;
                    p.start[i]=first[d];
                    p.dim[i]=first[d+1]-first[d];
                    p.size*=p.dim[i];
                }
                if(degree>(id?4:3)) continue;
                q.parts.push_back(p);
                for(int j=0;j<p.size;j++) {
                    Label l{};
                    int t=j;
                    for(int i=0;i<k;i++) {
                        int m=groups[p.start[i]+t%p.dim[i]];
                        t/=p.dim[i];
                        l.mask[i]=m;
                        for(int d=0;d<6;d++) if(m>>d&1) {
                            l.site[l.legs]=i;
                            l.dir[l.legs++]=d;
                        }
                    }
                    if(k<4) q.offset[code(l.mask)]=int(q.labels.size());
                    q.labels.push_back(l);
                }
            }
            for(auto& l:q.labels) {
                Four m=l.mask;
                for(int& x:m) x=mask[2][x];
                l.reverse=offset(id,m);
            }
        }
    }
    int offset(int id,Four m) const {
        if(id!=4) return layouts[id].offset[code(m)];
        int r=0;
        for(int i=3;i>=0;i--) r=r*6+__builtin_ctz(m[i]);
        return r;
    }
    // For every possible occupied origin, store the inverse permutation
    // and channel action. Stabilizers count only once in the orbit weight.
    void insert(Four s,int id) {
        int k=id?id:3, index=int(blocks.size()), count=0;
        for(int h=0;h<4;h++) for(int j=0;j<k;j++) {
            Four u{};
            for(int i=0;i<k;i++) u[i]=4*sym[h][sub(s[i],s[j])]+i;
            sort(u.begin(),u.begin()+k);
            Key key=0;
            int action=h;
            for(int i=0;i<k;i++) {
                key=(key<<12)+(u[i]>>2);
                action|=(u[i]&3)<<(2+2*i);
            }
            if(!h && !j && dict.find(key).block>=0) return;
            count+=dict.add({key,index,action});
        }
        blocks.push_back({s,id,width,double(count)/k});
        width+=int(layouts[id].labels.size());
        if(width>1800000000) throw length_error("index");
    }
    // Only supports inside a translated causal hexagon can be populated.
    // Slide it until a site touches the leading edge. For a whole torus
    // one origin suffices.
    void cone(int t,bool bulk=true) {
        vector<int> ball,edge;
        vector<int> inside(n);
        for(int x=-t;x<=t;x++) for(int y=-t;y<=t;y++)
            if(abs(x+y)<=t && !inside[pos(x,y)]++) ball.push_back(pos(x,y));
        if(2*t+1>=L) {
            ball.clear();
            for(int s=0;s<n;s++) ball.push_back(s);
            edge.push_back(0);
        }
        else for(int s:ball) if(!inside[pos(s/L-1,s%L)]) edge.push_back(s);
        for(int a:edge) {
            insert({a},1);
            for(int i=0;i<int(ball.size());i++) if(ball[i]!=a) {
                insert({a,ball[i]},2);
                for(int j=0;j<i;j++) if(ball[j]!=a) {
                    insert({a,ball[i],ball[j]},3);
                    if(bulk) for(int k=0;k<j;k++) if(ball[k]!=a)
                        insert({a,ball[i],ball[j],ball[k]},4);
                }
            }
        }
    }
    int pull(const Block& b,const Label& l) {
        Four z{},m{};
        int o=back[b.site[0]][l.dir[0]];
        for(int i=0;i<l.legs;i++) {
            int d=l.dir[i], r=sub(back[b.site[l.site[i]]][d],o);
            z[i]=r*64+(1<<d);
            for(int j=i;j>0 && z[j]<z[j-1];j--) swap(z[j],z[j-1]);
        }
        Key key=0;
        int k=0;
        for(int i=0;i<l.legs;i++) {
            int r=z[i]>>6;
            if(i && r!=int(key&4095)) {key=(key<<12)+r; ++k;}
            m[k]|=z[i]&63;
        }
        auto e=dict.find(key);
        if(e.block<0) return 0;
        auto& src=blocks[e.block];
        int h=e.action&3;
        Four orig{};
        for(int i=0;i<=k;i++) orig[(e.action>>(2+2*i))&3]=mask[h][m[i]];
        int j=offset(src.layout,orig);
        if(j<0) return 0;
        return (h&1?-1:1)*(1+src.base+j);
    }
    // Map every input partition to every allowed output partition. Rotate
    // the contracted leg to the back. No intermediate degree projection.
    void collide(int id,const double* x,double* y) const {
        int k=id?id:3;
        auto& q=layouts[id];
        if(id==4 || id==0) {
            // The same 6 by 6 tensor power for every separated support.
            double aux[2][1296];
            const double* a=x;
            int stride=id?216:36;
            for(int i=0;i<k;i++) {
                double* out=i==k-1?y:aux[i&1];
                for(int t=0;t<stride;t++) for(int h=0;h<6;h++) {
                    double u=0;
                    for(int j=0;j<6;j++) u+=v[56*h+j]*a[6*t+j];
                    out[stride*h+t]=u;
                }
                a=out;
            }
            return;
        }
        fill_n(y,q.labels.size(),0.);
        double tmp[2][4096];
        for(auto& p:q.parts) for(auto& r:q.parts) {
            int size=p.size;
            const double* a=x+p.begin;
            for(int i=0;i<k;i++) {
                int ncol=p.dim[i], nrow=r.dim[i], stride=size/ncol;
                double* out=tmp[i&1];
                for(int h=0;h<nrow;h++) {
                    double* row=out+h*stride;
                    fill_n(row,stride,0.);
                    for(int j=0;j<ncol;j++) {
                        double w=v[56*(r.start[i]+h)+p.start[i]+j];
                        for(int t=0;t<stride;t++) row[t]+=w*a[j+ncol*t];
                    }
                }
                size=stride*nrow;
                a=out;
            }
            for(int i=0;i<size;i++) y[r.begin+i]+=a[i];
        }
    }
    // Eliminate free quartets. G[m] is (SA)^(m-1) S on a single leg,
    // H[m] = G[m] A. For each past contact layer use G^tensor4 on
    // its output minus H^tensor4 on its input. This cancels the
    // fictitious free collision, including repeated-channel outputs.
    using Matrix = array<double,36>;
    vector<vector<Matrix>> G,H;
    vector<vector<double>> X,Y;
    void green(int lag) {
        G.resize(lag+1);
        H.resize(lag+1);
        for(int t=1;t<=lag;t++) {
            G[t].resize(n);
            H[t].resize(n);
            for(int s=0;s<n;s++) for(int i=0;i<6;i++) for(int j=0;j<6;j++) {
                auto& a=G[t][s][6*i+j];
                if(t==1) a=double(i==j && !back[s][i]);
                else for(int k=0;k<6;k++) a+=v[56*i+k]*G[t-1][back[s][i]][6*k+j];
            }
            for(int s=0;s<n;s++) for(int i=0;i<6;i++) for(int j=0;j<6;j++)
                for(int k=0;k<6;k++) H[t][s][6*i+j]+=G[t][s][6*i+k]*v[56*k+j];
        }
    }
    double flight(int t,const Block& dest,const Label& out) const {
        double total=0;
        // The preceding support is separated. The last contact must
        // be at least two streams back. Sum over all leg bijections.
        for(int m=2;m<=t;m++) {
            auto& x=X[t-m];
            auto& y=Y[t-m];
            for(auto& b:blocks) {
                if(b.base+1>=int(x.size())) break;
                auto& labels=layouts[b.layout].labels;
                for(int l=0;l<int(labels.size());l++) {
                    auto& src=labels[l];
                    int u=1+b.base+l;
                    if(src.legs!=4 || (!x[u] && !y[u])) continue;
                    for(int h=0;h<4;h++) {
                        Four r{},d{},p{0,1,2,3};
                        for(int i=0;i<4;i++) {
                            r[i]=sym[h][dest.site[out.site[i]]];
                            d[i]=6*__builtin_ctz(mask[h][1<<out.dir[i]]);
                        }
                        double a=0;
                        do {
                            for(int z=0;z<n;z++) {
                                double f=y[u], g=x[u];
                                for(int i=0;i<4;i++) {
                                    int j=p[i], s=sub(sub(r[i],z),b.site[src.site[j]]);
                                    int k=d[i]+src.dir[j];
                                    f*=G[m][s][k];
                                    g*=H[m][s][k];
                                    if(!f && !g) break;
                                }
                                a+=f-g;
                            }
                        } while(next_permutation(p.begin(),p.end()));
                        total+=(h&1?-a:a)*b.weight/4;
                    }
                }
            }
        }
        return total;
    }
    // Memory reference for the Schur complement. No separated quartet
    // is stored. The direct Green sums are expensive even for short lags.
    void contacts(int lag,const double* stress,double* result) {
        green(lag);
        vector<int> ends;
        for(int r=0;2*r<lag;r++) {
            if(r<=L/2) cone(r,false);
            ends.push_back(int(blocks.size()));
        }
        result[0]=.25;
        for(int t=0;t<lag;t++) {
            int end=ends[min(t,lag-1-t)];
            int size=1+(end==int(blocks.size())?width:blocks[end].base);
            auto& x=X.emplace_back(size);
            auto& y=Y.emplace_back(size);
            #pragma omp parallel for num_threads(4) schedule(dynamic,1)
            for(int i=0;i<end;i++) {
                auto& b=blocks[i];
                auto& labels=layouts[b.layout].labels;
                double* in=x.data()+1+b.base;
                if(!t) copy_n(stress,6,in);
                else for(int j=0;j<int(labels.size());j++) {
                    int u=pull(b,labels[j]);
                    if(!u && labels[j].legs==4) in[j]=flight(t,b,labels[j]);
                    else if(abs(u)<int(Y[t-1].size()))
                        in[j]=u<0?-Y[t-1][-u]:Y[t-1][u];
                }
                collide(b.layout,in,y.data()+1+b.base);
            }
            double c=0;
            for(int j=0;j<6;j++) c+=stress[j]*y[1+j];
            result[t+1]=c/3;
        }
    }
    // Fixed-radius diagnostic. Keep all of degrees 1..3, all two-site
    // blocks, and degree four on up to radius R for three and four sites.
    vector<int> index;
    void restricted(int radius) {
        for(int t=0;t<=radius;t++) cone(t);
        for(int i=1;i<n;i++) {
            insert({0,i},2);
            for(int j=1;j<i;j++) insert({0,i,j},0);
        }
        index.resize(width);
        #pragma omp parallel for num_threads(4) schedule(dynamic,64)
        for(int i=0;i<int(blocks.size());i++) {
            auto& b=blocks[i];
            auto& labels=layouts[b.layout].labels;
            for(int j=0;j<int(labels.size());j++) index[b.base+j]=pull(b,labels[j]);
        }
        dict=Table{};
    }
    void run(int lag,const double* stress,double* result, const char* path,int radius) {
        if(radius>=0) restricted(radius);
        unique_ptr<double[]> old;
        int size=0;
        result[0]=0.25;
        for(int t=0;2*t<lag;t++) {
            if(radius<0 && t<=L/2) cone(t);
            if(width>870000000) throw length_error("workspace");
            unique_ptr<double[]> next(new double[width+1]);
            next[0]=0;
            vector<double> odd(blocks.size()), even(blocks.size());
            // Spill a sequential prefix at the peak. Read it back only
            // after freeing the preceding layer, never during a gather.
            int cut=0;
            if(width+size>990000000) {
                while(cut<int(blocks.size()) && blocks[cut].base<320000000) ++cut;
            }
            fstream fp;
            fp.exceptions(ios::failbit|ios::badbit);
            if(cut) fp.open(path,ios::in|ios::out|ios::trunc|ios::binary);
            for(int lo=0;lo<int(blocks.size());) {
                int hi=lo<cut?min(cut,lo+8192):int(blocks.size());
                int start=blocks[lo].base+1, stop=hi==int(blocks.size())?width+1:blocks[hi].base+1;
                vector<double> chunk(lo<cut?stop-start:0);
                #pragma omp parallel for num_threads(4) schedule(dynamic,32)
                for(int i=lo;i<hi;i++) {
                    auto& b=blocks[i];
                    auto& labels=layouts[b.layout].labels;
                    double x[1836]{};
                    double* y=lo<cut?&chunk[1+b.base-start]:&next[1+b.base];
                    if(!t) {if(!i) copy_n(stress,6,x);}
                    else for(int j=0;j<int(labels.size());j++) {
                        int u=index.empty()?pull(b,labels[j]):index[b.base+j];
                        if(abs(u)<size) x[j]=u<0?-old[-u]:old[u];
                    }
                    collide(b.layout,x,y);
                    double a=0, c=0;
                    for(int j=0;j<int(labels.size());j++) {
                        int r=labels[j].reverse;
                        a+=x[j]*y[r];
                        if(1+b.base+r<size) c+=x[j]*old[1+b.base+r];
                    }
                    odd[i]=a*b.weight;
                    even[i]=c*b.weight;
                }
                if(lo<cut) fp.write(reinterpret_cast<char*>(chunk.data()),8*chunk.size());
                lo=hi;
            }
            old.reset();
            if(cut) {
                fp.seekg(0);
                fp.read(reinterpret_cast<char*>(next.get()+1),8ull*blocks[cut].base);
            }
            size=width+1;
            double a=0,c=0;
            for(size_t i=0;i<blocks.size();i++) {a+=odd[i];c+=even[i];}
            result[2*t+1]=a/3;
            if(t) result[2*t]=c/3;
            old.swap(next);
        }
        // Final even lag needs only the previous support on both sides.
        if(lag && lag%2==0) {
            vector<double> sums(blocks.size());
            #pragma omp parallel for num_threads(4)
            for(int i=0;i<int(blocks.size());i++) {
                auto& b=blocks[i];
                auto& labels=layouts[b.layout].labels;
                double c=0;
                for(int j=0;j<int(labels.size());j++) {
                    int u=index.empty()?pull(b,labels[j]):index[b.base+j];
                    c+=(u<0?-old[-u]:old[u])*old[1+b.base+labels[j].reverse];
                }
                sums[i]=c*b.weight;
            }
            double c=0;
            for(double x:sums) c+=x;
            result[lag]=c/3;
        }
    }
};
extern "C" int quad(int L,int lag,const int* e,const int* groups,const double* v,
                    const double* stress,double* result, const char* path,int radius) {
    try {
        Model m(L,e,groups,v);
        if(radius==-2) m.contacts(lag,stress,result);
        else m.run(lag,stress,result,path,radius);
        return m.width;
    } catch(...) {return -1;}
}
