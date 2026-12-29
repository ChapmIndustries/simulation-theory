// Off-ledger reader for little-endian LP64 RM-9 R hold frames.
// Exact support test for either H of a tracked pair against each O.
// A contact spans consecutive ticks, even if the nearer H changes.
#include <algorithm>
#include <array>
#include <cstdint>
#include <fstream>
#include <iostream>
#include <stdexcept>
#include <vector>

namespace {
using Wide = __int128;
using Point = std::array<int64_t, 3>;
using Frame = std::array<Point, 384>;
constexpr int64_t q = int64_t(1) << 32, box = 24*q;
constexpr Wide cut = Wide(9*q)*(9*q);
static_assert(sizeof(Frame) == 9216);
struct Episode {
    int first = -1, closest = -1, h = -1;
    Wide best = cut;
};
int64_t wrap(int64_t x) {
    return x < -box/2 ? x+box : x >= box/2 ? x-box : x;
}
// Return 25*r^2 below support, else saturate. Products use 128 bits.
Wide distance(const Point& a, const Point& b) {
    Wide total=0;
    for (int i=0;i<3;i++) {
        int64_t d = wrap(a[i]-b[i]);
        if (5*std::abs(d) >= 9*q) return cut;
        total += Wide(d)*d;
    }
    return std::min(25*total, cut);
}
struct Pair {
    int i,j;
    std::array<Episode,384> active{};
    void visit(int t, int o, const Frame& xyz, bool flush) {
        auto& e=active[o];
        Wide a = flush ? cut : distance(xyz[i],xyz[o]);
        Wide b = flush ? cut : distance(xyz[j],xyz[o]);
        Wide m = std::min(a,b);
        if (m < cut) {
            if (e.first < 0) e.first=t;
            if (m < e.best) {
                e.best=m;
                e.closest=t;
                e.h=a<=b ? i:j;
            }
        } else if (e.first >= 0) {
            std::cout<<i<<' '<<j<<' '<<o<<' '<<e.first<<' '<<t-1<<' '
                     <<e.closest<<' '<<e.h<<'\n';
            e=Episode{};
        }
    }
};
}
int main(int argc, char** argv) try {
    if (argc != 4) throw std::runtime_error("xyz64 first_tick last_tick < index");
    const uint16_t endian=1;
    if (*reinterpret_cast<const unsigned char*>(&endian)!=1) throw std::runtime_error("endian");
    int start=std::stoi(argv[2]), end=std::stoi(argv[3]);
    if (start<0 || start>end || end>655360) throw std::runtime_error("ticks");
    std::ifstream in(argv[1],std::ios::binary);
    std::array<bool,384> used{};
    std::vector<Pair> pairs;
    std::vector<int> oxy;
    int i,j;
    while (std::cin>>i) {
        if (!(std::cin>>j) || i<0 || i>=384 || used[i] || j < -1 || j>=384)
            throw std::runtime_error("index");
        used[i]=true;
        if (j==-1) oxy.push_back(i);
        else {
            if (j<=i || used[j]) throw std::runtime_error("pair");
            used[j]=true;
            pairs.push_back({i,j});
        }
    }
    if (!std::cin.eof() || pairs.empty() || oxy.empty()) throw std::runtime_error("index file");
    Frame xyz{};
    for (int t=start;t<=end+1;t++) {
        if (t<=end) {
            if (!in.read(reinterpret_cast<char*>(&xyz),sizeof(xyz))) throw std::runtime_error("short");
            for (auto& p:xyz) for (auto v:p) if (v<0 || v>=box) throw std::runtime_error("range");
        }
        for (auto& p:pairs) for (int o:oxy) p.visit(t,o,xyz,t>end);
    }
    if (in.peek()!=EOF || in.bad() || !std::cout.flush()) throw std::runtime_error("stream");
} catch (const std::exception& e) {
    std::cerr<<e.what()<<'\n';
    return 1;
}
