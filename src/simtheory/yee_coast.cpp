// Integer, source-free Yee wave recurrence. Build as a C++17 shared library.
// The two disjoint, contiguous [stride,stride,limbs] arrays belong to the
// caller. A value is signed two's complement, least significant limb first.
// Only the first active limbs count. Sign-extend both generations before
// increasing active. The caller supplies the entire one-cell read halo.
#include <algorithm>
#include <cstddef>
#include <cstdint>
#include <limits>

namespace {
using Word = std::uint64_t;
using Index = std::ptrdiff_t;

// For M = 2^(64*active), 16*~old + 16 = -16*old + 16*M on unsigned
// representatives. All limb sums are nonnegative and below 24*2^64.
// The high carry, corrected for the input signs and 16*M, must equal
// the sign extension of the stored result. Otherwise reject the step.
inline int cell(Word* old, const Word* p, Index row, Index dx, int active) {
    const Word* north = p + row;
    const Word* south = p - row;
    const Word* east = p + dx;
    const Word* west = p - dx;
    const int top = active - 1;
    const Word correction = 16 * (1 - (old[top] >> 63)) + 4 * (p[top] >> 63)
        + (north[top] >> 63) + (south[top] >> 63) + (east[top] >> 63) + (west[top] >> 63);
    Word carry = 16;
    for (int j = 0; j < active; ++j) {
#if defined(__SIZEOF_INT128__)
        using Wide = unsigned __int128;
        const Wide result = Wide(north[j]) + south[j] + east[j] + west[j]
            + (Wide(p[j]) << 2) + (Wide(~old[j]) << 4) + carry;
        old[j] = Word(result);
        carry = Word(result >> 64);
#else
        // Same operation in base 2^32 on targets without double-width words.
        const auto digit = [=](int shift, Word incoming) {
            const auto part = [=](Word x) { return Word(std::uint32_t(x >> shift)); };
            return part(north[j]) + part(south[j]) + part(east[j]) + part(west[j])
                + 4 * part(p[j]) + 16 * part(~old[j]) + incoming;
        };
        const Word lo = digit(0, carry);
        const Word hi = digit(32, lo >> 32);
        old[j] = (hi << 32) | std::uint32_t(lo);
        carry = hi >> 32;
#endif
    }
    return carry + (old[top] >> 63) != correction;
}
}  // namespace

// Overwrite older with 4*now + sum_neighbors(now) - 16*older on
// [-outer,outer)^2 intersect |x|+|y| <= inner. Other cells are untouched.
// 0 success, 1 invalid geometry/pointer, 2 overflow (discard this output).
extern "C" int ld_step(Word* older, const Word* now, int stride, int limbs,
                       int origin, int outer, int inner, int active) {
    if (!older || !now || older == now || active < 2 || active > limbs ||
        outer <= 0 || inner < 0 || origin <= outer || stride <= origin ||
        outer >= stride - origin ||
        std::numeric_limits<Index>::max() / sizeof(Word) / stride / stride < std::size_t(limbs))
        return 1;
    const Index row = Index(stride) * limbs;
    int overflow = 0;
#ifdef _OPENMP
#pragma omp parallel for schedule(static, 8) reduction(| : overflow) if(outer >= 32)
#endif
    for (int y = -outer; y < outer; ++y) {
        const int reach = inner - (y < 0 ? -y : y);
        if (reach < 0)
            continue;
        const int first = -std::min(outer, reach);
        const int last = std::min(outer - 1, reach);
        Index pos = Index(origin + y) * row + Index(origin + first) * limbs;
        for (int x = first; x <= last; ++x, pos += limbs)
            overflow |= cell(older + pos, now + pos, row, limbs, active);
    }
    return overflow ? 2 : 0;
}
