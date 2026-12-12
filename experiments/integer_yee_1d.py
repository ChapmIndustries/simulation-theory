"""Tiny experiment for white paper v0.3, open question 4.

1D fixed-point leapfrog (Yee-style) update of a light pulse on a ring.
Question: does an integer, exactly reversible update keep energy from drifting?

Findings (run: python3 experiments/integer_yee_1d.py, about 1 minute):
- Every variant is bit-exactly reversible (run forward, then backward, and you
  get the starting state back).
- Courant number 1 needs no rounding. The simple energy sum(E^2) + sum(B^2)
  still oscillates (about -3% to +3%, because the leapfrog scheme conserves a
  slightly different discrete energy), and over 30,000 ticks its trend is tiny
  (about +0.02% per 10,000 ticks). BUT Courant 1 is the stability limit, and
  there the checkerboard (Nyquist) mode is unstable: its alternating sums obey
  a linear map with a double eigenvalue -1, so its amplitude grows linearly
  and its energy quadratically in time. The integer-rounded Gaussian used here
  has a checkerboard component (alternating sum of E = 2), so the Courant-1 run
  is NOT bounded in the long run; the closed-form check below extrapolates it
  to 10^6 ticks. With the checkerboard component removed first (variant
  "1/1 round, no-cb"), the mode stays exactly zero and energy stays bounded.
  (Found by the automated Codex review on PR 4.)
- Courant numbers below 1 need rounding. With the round-half-UP rule used here
  ((2x + den) // (2 den)), energy grows steadily (trend of +14% to +46% per
  10,000 ticks). Reversibility alone does NOT prevent energy drift.
  CORRECTION (2026-12-12, experiments/integer_yee_rounding.py): that drift comes
  from the rounding BIAS. With unbiased round-half-to-even, the scheme's own
  discrete energy stays within about 0.1% over 100,000 ticks in this 1D test.
Energy is checked at every tick (extrema) and its trend is a least-squares fit,
so oscillation and secular drift are reported separately.
In 2D and 3D, Yee is only stable for Courant numbers up to 1/sqrt(2) and
1/sqrt(3), so rounding is unavoidable there and drift must be designed out.
"""
N, S, T = 512, 2**16, 30000


def checkerboard(v):
    return sum(x if i % 2 == 0 else -x for i, x in enumerate(v))


def checkerboard_energy_at(t_end, aE, aB=0):
    # Courant 1, no rounding: the alternating sums evolve on their own:
    # aB' = aB - 2 aE ; aE' = aE + 2 aB'. Energy of that mode = (aE^2 + aB^2) / N.
    for _ in range(t_end):
        aB -= 2 * aE
        aE += 2 * aB
    return (aE * aE + aB * aB) / N


def run(num, den, rounding, remove_cb=False):
    def q(x):
        return x // den if rounding == "floor" else (2 * x + den) // (2 * den)

    E = [int(S * 2.718281828 ** (-(((i - N // 2) / 10) ** 2))) for i in range(N)]
    if remove_cb:  # make the alternating sum zero (N is even, so cell 0 has sign +)
        E[0] -= checkerboard(E)
    B = [0] * N
    E0, B0 = E[:], B[:]

    def energy():
        return sum(e * e for e in E) + sum(b * b for b in B)

    e0, samples, lo, hi = energy(), [], 0.0, 0.0
    xs, ys = [], []
    for t in range(T):
        for i in range(N):
            B[i] += q(num * (E[(i + 1) % N] - E[i]))
        for i in range(N):
            E[i] += q(num * (B[i] - B[i - 1]))
        rel = energy() / e0 - 1
        lo, hi = min(lo, rel), max(hi, rel)  # extrema over every tick
        if t % 100 == 99:
            xs.append(t)
            ys.append(rel)
        if t % 10000 == 9999:
            samples.append(rel)
    for _ in range(T):  # exact time reversal
        for i in range(N):
            E[i] -= q(num * (B[i] - B[i - 1]))
        for i in range(N):
            B[i] -= q(num * (E[(i + 1) % N] - E[i]))
    # secular drift: least-squares slope of the sampled energy, per 10,000 ticks
    mx, my = sum(xs) / len(xs), sum(ys) / len(ys)
    slope = sum((x - mx) * (y - my) for x, y in zip(xs, ys)) / sum((x - mx) ** 2 for x in xs)
    return samples, lo, hi, slope * 1e4, (E == E0 and B == B0)


if __name__ == "__main__":
    print("courant rounding  at 10k/20k/30k ticks         min      max      trend/10k  reversible")
    variants = [(1, 1, "round", False), (1, 1, "round", True), (1, 2, "floor", False),
                (1, 2, "round", False), (1, 4, "round", False)]
    for num, den, r, nocb in variants:
        s, lo, hi, trend, ok = run(num, den, r, nocb)
        label = r + (", no-cb" if nocb else "")
        print(f"{num}/{den:<5} {label:<14}  " + "  ".join(f"{x:+.2%}" for x in s)
              + f"  {lo:+.2%}  {hi:+.2%}  {trend:+.2%}  {ok}")
    # Long-run check of the Courant-1 checkerboard mode, in closed form.
    E = [int(S * 2.718281828 ** (-(((i - N // 2) / 10) ** 2))) for i in range(N)]
    e0 = sum(e * e for e in E)
    aE = checkerboard(E)
    for t_end in (30000, 10**6):
        frac = checkerboard_energy_at(t_end, aE) / e0
        print(f"Courant 1: checkerboard sum of E at start = {aE}; its energy at {t_end} ticks"
              f" = {frac:.2%} of the initial energy")
