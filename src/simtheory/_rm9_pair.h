#pragma once
// Include after _rm8.cpp. Inner radial branch only, unit pair order.
// The caller is responsible for excluding screening of this pair.
namespace {
struct CoreTable {
    using DWord = unsigned __int128;
    static_assert(GMP_NUMB_BITS == 64 && sizeof(mp_limb_t) == 8);
    static_assert((I(-3) >> 1) == -2, "arithmetic right shift required");

    // floor(x*t / 2^96), 0 <= t < 2^96. Split at 64 bits, treating
    // the upper word of x as signed. The low product contributes only
    // its carry. The signed middle sum has magnitude < 2^125 + 2^96
    // for |x| < 2^125. Never left-shift a negative signed operand.
    static I scaled(I x, unsigned long low, unsigned high) {
        const auto a = static_cast<unsigned long>(x);
        const auto b = static_cast<long>(x >> 64);
        const auto carry = static_cast<unsigned long>((DWord(a)*low) >> 64);
        const I middle = I(b)*low + I(a)*high + carry;
        return (middle >> 32) + (I(b)*high)*(I(1) << 32);
    }

    struct Cubic {
        I y, dy, a, b;
        static I unpack(const Z& z) {
            // mpz_getlimbn indexes the absolute value.
            I m = (I(mpz_getlimbn(z.get_mpz_t(), 1)) << 64)
                  + mpz_getlimbn(z.get_mpz_t(), 0);
            return z < 0 ? -m : m;
        }
        explicit Cubic(const Poly& p) {
            // Each multiply-and-floor maps an integer to one of no
            // greater magnitude. Thus this bounds every Horner stage.
            need(abs(p.y) + abs(p.dy) + abs(p.a) + abs(p.b) < (Z(1) << 125));
            y = unpack(p.y);
            dy = unpack(p.dy);
            a = unpack(p.a);
            b = unpack(p.b);
        }
        I at(unsigned long low, unsigned high) const {
            const I z = b + scaled(a, low, high);
            const I w = dy + scaled(z, low, high);
            return y + scaled(w, low, high);
        }
    };

    struct Piece { Cubic v, a; };
    std::array<vector<Piece>, 3> table;
    std::array<I, 3> limit;
    explicit CoreTable(const Tables& t) {
        for (int k = 0; k < 3; ++k) {
            const I r = lo[k]*Q;
            limit[k] = r*r/10000;
            const size_t n = 2*lo[k]+1;
            need(t[k].size() >= n);
            table[k].reserve(n);
            for (size_t j = 0; j < n; ++j)
                table[k].push_back({Cubic(t[k][j].v), Cubic(t[k][j].a)});
        }
    }

    I eval(int kind, I sq) const {
        need(kind >= 0 && kind < 3 && sq >= 0 && sq <= limit[kind]);
        // sqrt(sq << 128) has at most 97 bits. GMP requires a nonzero
        // leading limb. A zero input maps to the first knot at t = 0.
        I r = 0;
        if (sq != 0) {
            mp_limb_t arg[4] = {0, 0, static_cast<mp_limb_t>(sq),
                               static_cast<mp_limb_t>(sq >> 64)};
            mp_limb_t out[2];
            mpn_sqrtrem(out, nullptr, arg, arg[3] ? 4 : 3);
            r = ((I(out[1]) << 64) + out[0])*200;
        }
        // r / 2^96 <= 2*lo[kind]. Bits 95..0 give the fraction.
        const auto& p = table[kind][static_cast<size_t>(r >> 96)];
        const auto low = static_cast<unsigned long>(r);
        const auto high = static_cast<unsigned>(r >> 64);
        static_assert(sizeof(high) == 4);
        const I v = p.v.at(low, high) - p.a.at(low, high);
        // |v| < 2^126. Add half minus one, plus the floor quotient's
        // parity bit, to round ties to even for either sign of v.
        return (v + ((I(1) << 36) - 1) + ((v >> 37) & 1)) >> 37;
    }
};
} // namespace
