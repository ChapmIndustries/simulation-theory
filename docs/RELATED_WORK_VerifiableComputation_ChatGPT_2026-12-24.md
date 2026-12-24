# Related work on outsourced computation and useful proof of work

Sampling 64 cells in a 40,000-cell lattice-gas region catches a single wrong cell just 0.16% of the time. An honest duplicate detects it anywhere.

The simulator recomputes 64 distinct random cells per region. Independent workers recompute 10% of regions in full. Given the same inputs, deterministic integer arithmetic makes honest results bit-identical. Workers lose staked credits on a caught error. The checks add 0.16% + 10% = 10.16% in cell updates, excluding communication and disputes.

Suppose $m>0$ cells are wrong when the worker submits a fixed result. A subsequent uniform sample without replacement misses every error with probability

$$
q(m)=\frac{\binom{40000-m}{64}}{\binom{40000}{64}}.
$$

If each region has a 10% chance of honest duplication independent of errors and sampling, the probability of flagging a faulty region is $1-0.9q(m)$. It rises from 10.144% for one wrong cell to 52.72% for 400 and 99.89% for 4,000. Staking affects incentives without changing these probabilities.

## Replication and spot checks

**BOINC.** Anderson describes sending each job to two unrelated computers. Disagreement triggers further runs until a quorum agrees or the retry limit is reached. This costs at least two executions and can accept a shared mistake. Adaptive replication requests fewer copies as a host accumulates consecutive validated results with one application version. We keep duplication fixed at 10% and sample every region regardless of worker history.

**Volunteer spot checks.** Sarmenta randomly assigns test jobs with independently checkable answers. A failed test invalidates the worker's earlier results. With blacklisting, the bound on average error falls inversely with batch length. At a 10% test rate, nine productive jobs require ten assignments on average before retries. Our checks sample cells within real jobs.

**Ringers.** Golle and Mironov require workers to recover hidden inputs of a one-way function before collecting payment. The supervisor computes and sends one extra target per ringer. In the basic scheme, a rational worker can stop after finding all ringers, yet expected search coverage approaches 100% as their number grows. We sample genuine outputs without planting targets.

## Resolving disagreements

**Refereed delegation.** Canetti, Riva and Rothblum's second protocol lets a client recover the correct answer with one honest server, assuming collision-resistant hashing. Binary search over committed states isolates a disputed step in logarithmically many rounds. Each honest server does work quasilinear in execution time. Our duplicate comparison alone cannot identify which worker erred.

**Truebit.** Teutsch and Reitwießner use rewards and occasional forced errors to attract challengers. A timely challenge by an honest verifier can expose an incorrect answer. Solver and challenger both trace the computation off-chain. With a fixed number of checkpoints per round, on-chain judges process logarithmically many rounds and verify one transition. Our audits run even when nobody challenges a result.

## Useful proof of work

Useful proof of work asks whether the computation can also secure a ledger.

**Primecoin.** King's miners search for Cunningham or bi-twin chains tied to a block header hash. Nodes check difficulty and test successive terms for probable primality, avoiding the search. A composite term can still pass. Our workers compute a prescribed next state with a unique correct value per cell.

**Ofelimos.** Fitzi and colleagues embed Doubly Parallel Local Search in mining. Under their resource and hardness assumptions, they prove ledger persistence and liveness. Solution quality remains a separate question. In the baseline configuration, hashing and proof generation leave at most half the expected mining steps for search. We verify physical updates without using them to select blocks.

**Matrix multiplication.** Komargodski and Weinstein's cuPOW derives certificates from products of matrices chosen by miners. Prover cost is $1+o(1)$ times that of naive multiplication. The basic verifier repeats the work. Security against miners gaining a significant advantage for equal work remains conjectural. Our workers receive fixed regions, and the verifier checks sampled outputs directly.

## Reference checks

| Reference | ID/URL | Opened (yes/no) | Claim checked |
|---|---|---|---|
| David P. Anderson. “BOINC: A Platform for Volunteer Computing.” *Journal of Grid Computing* 18 (2020), 99–122. | [10.1007/s10723-019-09497-9](https://doi.org/10.1007/s10723-019-09497-9) · [PDF](https://boinc.berkeley.edu/boinc_a_platform_for_volunteer_computing.pdf) | Yes | §3.3, quorum, cost and adaptive replication |
| Luis F. G. Sarmenta. “Sabotage-Tolerance Mechanisms for Volunteer Computing Systems.” *CCGrid 2001*, 337–346. | [MIT PDF](https://groups.csail.mit.edu/cag/bayanihan/papers/ccgrid01/ccgrid01.pdf) | Yes | §3.2, test frequency and blacklisting bound |
| Philippe Golle and Ilya Mironov. “Uncheatable Distributed Computations.” *CT-RSA 2001*, LNCS 2020, 425–440. | [Paper](https://www.microsoft.com/en-us/research/wp-content/uploads/2001/04/dist.pdf) | Yes | §2.2, setup, coverage and stopping rule |
| Ran Canetti, Ben Riva and Guy N. Rothblum. “Refereed Delegation of Computation.” Manuscript, 17 February 2011. | [Author PDF](https://guyrothblum.wordpress.com/wp-content/uploads/2017/08/crr11.pdf) | Yes | §1.1, Protocol II, assumptions and cost |
| Jason Teutsch and Christian Reitwießner. “A scalable verification solution for blockchains.” 16 November 2017, posted 2019. | [arXiv:1908.04756v1](https://arxiv.org/abs/1908.04756v1) | Yes | §§3–4, game rounds and incentives |
| Sunny King. “Primecoin: Cryptocurrency with Prime Number Proof-of-Work.” White paper, 7 July 2013. | [Paper](https://primecoin.io/primecoin-paper.pdf) | Yes | pp. 2–4, chain tests and difficulty |
| Matthias Fitzi, Aggelos Kiayias, Giorgos Panagiotakos and Alexander Russell. “Ofelimos: Combinatorial Optimization via Proof-of-Useful-Work – A Provably Secure Blockchain Protocol.” *CRYPTO 2022*, LNCS 13508, 339–369. | [Chapter](https://link.springer.com/chapter/10.1007/978-3-031-15979-4_12) · [Preprint](https://www.pure.ed.ac.uk/ws/portalfiles/portal/443828958/FitziEtalCRYPTO2022OfelimosCombinatorialOptimization.pdf) | Yes | Preprint pp. 31–33, persistence, liveness and search share |
| Ilan Komargodski and Omri Weinstein. “Proofs of Useful Work from Arbitrary Matrix Multiplication.” 13 November 2025. | [arXiv:2504.09971v4](https://arxiv.org/abs/2504.09971v4) | Yes | §1.1 and Remark 2.2, costs and conjecture |
