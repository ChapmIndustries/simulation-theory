// Optional GD replay of compiled signed permutations. No field or scoring code.
// Private driver protocol: native fixed-width arrays, then decimal root pairs.
// Output: two hex rows per slice (physical real and imaginary numerators).
#include <cstdint>
#include <cstdio>
#include <cstdlib>
#include <iostream>
#include <stdexcept>
#include <utility>
#include <vector>
#include <gmpxx.h>

using State = std::vector<mpz_class>;
using Map = std::vector<std::int32_t>;

static void check(bool ok, const char* message) {
    if (!ok) throw std::runtime_error(message);
}

template <typename T> static std::vector<T> read_array(int size) {
    std::vector<T> a(size);
    check(bool(std::cin.read(reinterpret_cast<char*>(a.data()), sizeof(T) * size)), "short input");
    return a;
}

static Map read_map(int length) {
    auto p = read_array<std::int32_t>(length);
    std::vector<bool> seen(length);
    for (auto k : p) {
        check(k != 0 && k >= -length && k <= length, "signed address");
        int j = std::abs(k) - 1;
        check(!seen[j], "duplicate source");
        seen[j] = true;
    }
    return p;
}

static State launch(int size) {
    static_assert(sizeof(long) >= sizeof(std::int64_t), "64-bit long needed");
    auto raw = read_array<std::int64_t>(size);
    State a(size);
    for (int i = 0; i < size; ++i) a[i] = static_cast<long>(raw[i]);
    return a;
}

static void frame_check(const State& a, const State& b, const Map& perm) {
    for (size_t i = 0; i < perm.size(); ++i) {
        int address = perm[i];
        const auto& x = a[std::abs(address) - 1];
        bool equal = mpz_cmpabs(x.get_mpz_t(), b[i].get_mpz_t()) == 0;
        check(equal && sgn(x) == (address < 0 ? -1 : 1) * sgn(b[i]), "frame mismatch");
    }
}

static void advance(State& x, State& out, const Map& gather, int D, int electric) {
    const int slab = static_cast<int>(x.size()) / 4;
    mpz_class sum;
    for (int i = 0; i < slab; ++i) {
        sum = x[i] + x[slab + i] + x[2 * slab + i] + x[3 * slab + i];
        for (int j = i; j < 4 * slab; j += slab)
            x[j] = sum - 2 * x[j];
    }
    for (int site = 0; site < 4 * slab; site += D) {
        int dir = site / slab;
        // Inverse of the electric twist on arrival slots E and W.
        int add = dir == 0 ? -electric : dir == 2 ? electric : 0;
        int phase = (add % (2 * D) + 2 * D) % (2 * D);
        for (int k = 0; k < D; ++k) {
            int address = gather[site + (phase & (D - 1))];
            const auto& v = x[std::abs(address) - 1];
            if (bool(phase & D) != (address < 0)) out[site + k] = -v;
            else out[site + k] = v;
            ++phase;
        }
    }
    x.swap(out);
}

static void project(const State& a, const State& roots) {
    const size_t d = roots.size();
    mpz_class acc;
    for (size_t i = 0; i < a.size(); i += d) {
        acc = 0;
        for (size_t j = 0; j < d; ++j) {
            if (sgn(a[i+j]))
                mpz_addmul(acc.get_mpz_t(), a[i+j].get_mpz_t(), roots[j].get_mpz_t());
        }
        mpz_out_str(stdout, 16, acc.get_mpz_t());
        std::putchar(i + d < a.size() ? ' ' : '\n');
    }
}

int main() try {
    auto arg = read_array<std::int32_t>(5);
    int n = arg[0], d = arg[1], e = arg[2], stop = arg[3], pair = arg[4];
    check(n >= 4 && n <= 32 && d > 0 && d <= 128 && !(d & (d-1)), "shape");
    check(e >= -8 && e <= 8 && stop > 0 && stop <= 512 && (pair == 0 || pair == 1), "case");
    const int size = 4 * n * n * d;
    auto ma = read_map(size);
    auto a = launch(size), first_a = launch(size);
    State out(size), b, first_b;
    Map mb, frame;
    if (pair) {
        mb = read_map(size);
        b = launch(size);
        first_b = launch(size);
        frame = read_map(size);
    }
    State co(d), si(d);
    for (int i = 0; i < d; ++i) check(bool(std::cin >> co[i] >> si[i]), "roots");
    mpz_class base, trace;
    for (int t = 0; t <= stop; ++t) {
        if (t) {
            advance(a, out, ma, d, (t-1)*e);
            if (pair) advance(b, out, mb, d, (t-1)*e);
        }
        if (t == 1) check(a == first_a && (!pair || b == first_b), "step mismatch");
        if (pair) frame_check(a, b, frame);
        trace = 0;
        for (const auto& v : a)
            if (sgn(v)) mpz_addmul(trace.get_mpz_t(), v.get_mpz_t(), v.get_mpz_t());
        if (t == 0) base = trace;
        check(trace == (base << (2*t)), "trace");
        project(a, co);
        project(a, si);
    }
    return std::fflush(stdout) == 0 ? 0 : 1;
} catch (const std::exception& err) {
    std::cerr << err.what() << '\n';
    return 1;
}
