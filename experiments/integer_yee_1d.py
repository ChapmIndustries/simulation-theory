"""Tiny experiment for white paper v0.3, open question 4.

1D fixed-point leapfrog (Yee-style) update of a light pulse on a ring.
Question: does an integer, exactly reversible update keep energy from drifting?

Findings (run: python3 experiments/integer_yee_1d.py, about 1 minute):
- Every variant is bit-exactly reversible (run forward, then backward, and you
  get the starting state back).
- Courant number 1 needs no rounding; the update is exact and energy stays
  within about 1% for 30,000 ticks.
- Courant numbers below 1 need rounding. The rounding injects energy, which
  grows steadily (tens of percent over 30,000 ticks). Reversibility alone does
  NOT prevent energy drift.
In 2D and 3D, Yee is only stable for Courant numbers up to 1/sqrt(2) and
1/sqrt(3), so rounding is unavoidable there and drift must be designed out.
"""
N, S, T = 512, 2**16, 30000


def run(num, den, rounding):
    def q(x):
        return x // den if rounding == "floor" else (2 * x + den) // (2 * den)

    E = [int(S * 2.718281828 ** (-(((i - N // 2) / 10) ** 2))) for i in range(N)]
    B = [0] * N
    E0, B0 = E[:], B[:]

    def energy():
        return sum(e * e for e in E) + sum(b * b for b in B)

    e0, samples = energy(), []
    for t in range(T):
        for i in range(N):
            B[i] += q(num * (E[(i + 1) % N] - E[i]))
        for i in range(N):
            E[i] += q(num * (B[i] - B[i - 1]))
        if t % 10000 == 9999:
            samples.append(energy() / e0 - 1)
    for t in range(T):  # exact time reversal
        for i in range(N):
            E[i] -= q(num * (B[i] - B[i - 1]))
        for i in range(N):
            B[i] -= q(num * (E[(i + 1) % N] - E[i]))
    return samples, (E == E0 and B == B0)


if __name__ == "__main__":
    print("courant  rounding  energy change at 10k/20k/30k ticks   reversible")
    for num, den, r in [(1, 1, "round"), (1, 2, "floor"), (1, 2, "round"), (1, 4, "round")]:
        s, ok = run(num, den, r)
        print(f"{num}/{den:<6} {r:<8}  " + "  ".join(f"{x:+.2%}" for x in s) + f"   {ok}")
