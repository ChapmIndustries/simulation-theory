// Ordered triples at (0,r,s). Store one block per distinct-site orbit.
// Contact blocks (0,0,s) stay explicit for the joint collision in Python.
#include <algorithm>
#include <array>
#include <vector>
using namespace std;
using Six = array<int,6>;

extern "C" int plan(int L, const int *e, int *index) {
    int n=L*L;
    auto pos=[=](int x,int y){return ((x+3*L)%L)*L+(y+3*L)%L;};
    auto sub=[&](int a,int b){return pos(a/L-b/L,a%L-b%L);};
    auto sym=[&](int a,int h){
        int x=a/L,y=a%L;
        if(h&1){x+=y; y=-y;}  // reflect about channel zero
        int z=h&2 ? -1 : 1;
        return pos(z*x,z*y);
    };
    vector<int> id(n*n,-1), op(n*n), rep;
    vector<array<int,216>> dirs;
    array<int,3> p={0,1,2};
    do {
        for(int h=0;h<4;h++){
            Six d;
            for(int i=0;i<6;i++) d[i]=(6+((h&1)?-i:i)+(h&2?3:0))%6;
            array<int,216> row;
            for(int t=0;t<216;t++){
                int a[3];
                a[p[0]]=d[t/36]; a[p[1]]=d[t/6%6]; a[p[2]]=d[t%6];
                row[t]=36*a[0]+6*a[1]+a[2];
            }
            dirs.push_back(row);
        }
    } while(next_permutation(p.begin(),p.end()));
    for(int r=0;r<n;r++){
        rep.push_back(r);
        id[r]=r;
        if(r){
            id[r*n]=r; op[r*n]=4; // (0,r,0)
            id[r*n+r]=sub(0,r); op[r*n+r]=16; // (0,r,r) from (r,0,0)
        }
    }
    for(int b=0;b<n*n;b++) if(id[b]<0){
        int a[]={0,b/n,b%n}, k=0;
        do {
            for(int h=0;h<4;h++,k++){
                int u=sym(sub(a[p[1]],a[p[0]]),h)*n+sym(sub(a[p[2]],a[p[0]]),h);
                id[u]=int(rep.size()); op[u]=k;
            }
        } while(next_permutation(p.begin(),p.end()));
        rep.push_back(b);
    }
    if(!index) return int(rep.size());
    Six v;
    for(int i=0;i<6;i++) v[i]=pos(e[2*i],e[2*i+1]);
    #pragma omp parallel for num_threads(4)
    for(int b=0;b<int(rep.size());b++){
        for(int t=0;t<216;t++){
            int i=t/36,j=t/6%6,k=t%6;
            int r=sub(rep[b]/n,sub(v[j],v[i]));
            int s=sub(rep[b]%n,sub(v[k],v[i]));
            int u=r*n+s, m=216*id[u]+dirs[op[u]][t];
            index[b*216+t]=(op[u]&1)? ~m : m;
        }
    }
    return int(rep.size());
}

// Pull back through streaming, then collide only the distinct sites.
extern "C" void step(int n,int blocks,const int *index,const double *a,
                     const double *x,double *y){
    #pragma omp parallel for num_threads(4)
    for(int b=0;b<blocks;b++){
        double z[216],w[216];
        double *out=y+216*b;
        for(int t=0;t<216;t++){
            int m=index[216*b+t];
            z[t]=m<0 ? -x[~m] : x[m];
        }
        if(b<n){copy(z,z+216,out); continue;}
        // Contract the first leg and rotate it to the back three times.
        for(int pass=0;pass<3;pass++){
            double *src=pass==1?w:z, *dst=pass==0?w:(pass==1?z:out);
            for(int t=0;t<36;t++)
                for(int i=0;i<6;i++){
                    double s=0;
                    for(int j=0;j<6;j++) s+=a[6*i+j]*src[36*j+t];
                    dst[6*t+i]=s;
                }
        }
    }
}
