"""Does the energy drift of the integer Yee scheme come from rounding *bias*? (2026-12-12)

Follow-up to integer_yee_1d.py, prompted by Gemini's RESEARCH_PriorWork_v0.1 claim that unbiased
round-to-nearest-even keeps fixed-point Yee drift negligible. integer_yee_1d.py rounds with
(2x + den) // (2 den), i.e. round-half-UP: every exact .5 goes up, a systematic bias. At Courant
1/2 the quotient is a .5 about half the time, so the bias is large.

This script runs the same 1D ring (N = 512, Gaussian pulse of height 2^16) with round-half-up and
with round-half-to-even, and tracks the Yee scheme's own discrete energy,
    sum(E^{n+1}^2) + sum(B^{n+1/2} * B^{n+3/2}),
exactly (Python integers), over 100,000 ticks.

Result (python experiments/integer_yee_rounding.py, about 45 s with NumPy):
    courant 1/2 halfup : band [+0.00%, +1283.46%], trend +128.99% per 10k ticks
    courant 1/2 even   : band [-0.019%, +0.085%],  trend +0.0054% per 10k ticks
    courant 1/4 halfup : band [+0.00%, +346.52%],  trend +34.82% per 10k ticks
    courant 1/4 even   : band [-0.026%, +0.089%],  trend +0.0051% per 10k ticks

Reading: in this 1D test the drift reported since white paper v0.3 was caused by biased rounding,
not by rounding as such. With round-half-to-even the discrete energy stays within about 0.1% for
10^5 ticks. That is one 1D test, one amplitude and one pulse; it does not show boundedness in 2D,
for all initial data, or forever (the small residual trend still needs a statistical bound, as the
roadmap's Phase 4 test requires). Kind of correctness: (c) numerical stability.
"""

import numpy as np

N = 512


def quot(x, den, mode):
    if mode == "halfup":
        return (2 * x + den) // (2 * den)
    f = np.floor_divide(x, den)
    r = x - f * den
    return f + ((2 * r > den) | ((2 * r == den) & (f % 2 == 1)))


def discrete_energy(E, B, Bnext):
    return int((E.astype(object) ** 2).sum() + (B.astype(object) * Bnext.astype(object)).sum())


def run(S, den, mode, T):
    i = np.arange(N)
    E = (S * np.exp(-(((i - N // 2) / 10) ** 2))).astype(np.int64)
    B = quot(np.roll(E, -1) - E, den, mode)  # B at half step 1/2
    m0, vals = None, []
    for t in range(T):
        E = E + quot(B - np.roll(B, 1), den, mode)
        Bn = B + quot(np.roll(E, -1) - E, den, mode)
        m = discrete_energy(E, B, Bn)
        m0 = m if m0 is None else m0
        if t % 500 == 0:
            vals.append(m / m0 - 1)
        B = Bn
    vals = np.array(vals)
    slope = np.polyfit(np.arange(len(vals)) * 500, vals, 1)[0] * 1e4
    return vals.min(), vals.max(), slope


if __name__ == "__main__":
    for den in (2, 4):
        for mode in ("halfup", "even"):
            lo, hi, sl = run(2**16, den, mode, 100_000)
            print(f"courant 1/{den} {mode:6s}: band [{lo:+.3%}, {hi:+.3%}], trend {sl:+.4%} per 10k ticks", flush=True)
