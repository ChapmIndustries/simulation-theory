# Ledger Universe v1.0.24 • Edits and checks

**Brief QC · 24 December 2026 · ChatGPT**

The complete replacement for `docs/WHITEPAPER.md` is based on `ChapmIndustries/simulation-theory` at `25c29318d01abf229fab6ef658078335ae91de31`. The base file matches Git blob `4b97fde28a80230e4e06aaf2715ccb297c085c2c`. The QC brief is pinned at `e880254e15d7cf0e58dbe966c4f648ad471b6803`.

The prior chat required sign-in. I reconstructed the table from the recovered PD citation instructions, the related work in §§9.1–9.2, the previous Sources list and the repository’s verified computing references. I matched the quoted phrases to v1.0.23 and checked the source links. The earlier PD file was unavailable for a byte comparison.

## Verification

| Check | Result |
| --- | --- |
| Paper | **280,749 bytes**, 2,293 lines. UTF-8, no BOM, LF, one final newline. The raw copy and the text inside the handoff fence match byte for byte. |
| Paper SHA-256 | `ec4097ff961778ac27219baefa386b1d646ac86e00304d07ba48b3e8197991b5` |
| Base SHA-256 | `ce2aa1e751d219ad4715e8b0dd96cefba5ef891913b443577af70a0ee04730cd` |
| §§9.1–9.2 | Identical in both versions. **1,046 body words** and **1,062 words with headings**, counting whitespace-separated tokens. The block contains 7,017 bytes from the first character of the §9.1 heading up to the §9.3 heading. |
| §§9.1–9.2 SHA-256 | `f887192420008fdc5f307247df5991fc1e79bba87ee68fcd40577e4fda2bac21` in both versions. |
| Sources | The Markdown parser found a 40-row table and an 11-row supplemental table, each with six columns. Every entry has a named author or organisation, year or undated marker, title, venue and working link. The citation index below checks all 51 entries in body text or technical appendices, excluding Sources and the change history. |
| Project numbers | Preserved. A line-by-line comparison retained 3,274 pre-existing numeric tokens in order after excluding link targets and accounting for the version label, the moved Hahn and Abel year and removal of the unsupported D3Q27 alternative. All added numeric tokens in those lines are publication years or reference locators. The new Sources and change note were checked separately. |
| Wording | Useful-work designs “can lose” a property. The Galilean-invariance text makes no general claim about size. The rollup comparison distinguishes an execution step from a cell. D3Q19 remains. The other uses of “slightly” refer to credits, energy and timing. |
| Attribution | Farrell 2024a covers vacuum preparation on up to 100 qubits. Farrell 2024b covers hadron dynamics on 112. The Kingston run passed 16 of 17 checks and its verdict was FAIL. The historical phrase “failed 16 of 17” now distinguishes the count from the verdict. The run note and the inherited verdict are unchanged. |
| Edit coverage | 216 table rows below. Replaying the replacements and source moves against v1.0.23 reproduced the entire delivered file byte for byte. All original headings are intact. |
| Link coverage | 150 Markdown link and image occurrences, 125 distinct destinations. The GitHub-flavored Markdown parse and an independent scan give the same destination counts. All 56 distinct original repository and in-page targets remain. |

### Link checks

| Destination | Occurrences | Distinct | How checked |
| --- | ---: | ---: | --- |
| Relative | 59 | 39 | Resolved from `docs/` and fetched each file at the QC base commit, including the two SVGs. |
| Heading | 5 | 5 | Matched each fragment to a rendered heading ID in the new paper. |
| Pinned file | 33 | 28 | Fetched each GitHub blob at the revision in its URL. The 17 archived paths absent at the QC base remain linked to the commits that contain them. |
| Repository | 1 | 1 | Checked the repository root. Shortened the displayed label to prevent a Markdown autolink parser from absorbing the destination. |
| External | 52 | 52 | Opened a paper, bibliographic record or documentation page at every listed URL. Ordinary redirects were followed. |

A successful web check identifies the linked work. It does not guarantee permanent access, open full text or a fresh HTTP success from every network. Five publisher or PubMed links responded inconsistently. Entries 15, 16, 18, 19 and S4 therefore link to OpenAlex records matched by DOI. Entries 19 and S4 also link to alternate texts. The original GPU review was inaccessible, so the specifications now point to TechSpot. EIP-2200 supplies the base storage charge alongside EIP-2929’s cold-access rule. The drand and BoLD links now open the relevant documentation.

## Citation index

Each row gives one verified use in the delivered paper. The source numbers follow the two tables. The author column identifies the corresponding entry in Sources. A project run note or source module documents the project’s own results.

| Source | Author | Section | v1.0.24 line | Citation in text |
| --- | --- | --- | ---: | --- |
| 1 | D. P. Anderson | §5 | 731 | ` Anderson 2020 ` |
| 2 | L. F. G. Sarmenta | §2.2 | 207 | ` Sarmenta 2001 ` |
| 3 | P. Golle and I. Mironov | §2.2 | 211 | ` Golle and Mironov 2001 ` |
| 4 | R. Canetti, B. Riva and G. N. Rothblum | §6.2 | 773 | ` Canetti et al. 2011 ` |
| 5 | J. Teutsch and C. Reitwießner | §6.2 | 794 | ` Teutsch and Reitwießner 2017 ` |
| 6 | S. King | §6.1 | 759 | ` King 2013 ` |
| 7 | M. Fitzi, A. Kiayias, G. Panagiotakos and A. Russell | §6.2 | 796 | ` Fitzi et al. 2022 ` |
| 8 | I. Komargodski and O. Weinstein | §6.1 | 759 | ` Komargodski and Weinstein 2025 ` |
| 9 | K. Zuse | §1 | 40 | ` Zuse 1969 ` |
| 10 | E. Fredkin | §9.1 | 871 | ` Edward Fredkin (1990) ` |
| 11 | G. ’t Hooft | §9.1 | 871 | ` Gerard ’t Hooft (2016) ` |
| 12 | S. Wolfram | §9.1 | 871 | ` Wolfram Physics Project (2020) ` |
| 13 | J. Hardy, Y. Pomeau and O. de Pazzis | §3.1 | 275 | ` Hardy et al. 1973 ` |
| 14 | N. Margolus, T. Toffoli and G. Vichniac | §4.1 | 428 | ` Margolus et al. 1985 ` |
| 15 | U. Frisch, B. Hasslacher and Y. Pomeau | §1 | 86 | ` Frisch et al. 1986 ` |
| 16 | S. Wolfram | §4.1 | 440 | ` Wolfram 1986 ` |
| 17 | G. Zanetti | §4 | 402 | ` Zanetti 1989 ` |
| 18 | L. P. Kadanoff, G. R. McNamara and G. Zanetti | §4.1 | 476 | ` Kadanoff et al. 1989 ` |
| 19 | D. d’Humières, I. Ginzburg, M. Krafczyk, P. Lallemand and L.-S. Luo | Appendix E · §4.1 | 2126 | ` d’Humières et al. 2002 ` |
| 20 | K. S. Yee | §4.2 | 567 | ` Yee 1966 ` |
| 21 | S. Dürr et al. | §9.1 | 879 | ` Dürr et al. (2008) ` |
| 22 | J. Kempe | §4.3 | 667 | ` Kempe 2003 ` |
| 23 | A. Bisio, G. M. D’Ariano and A. Tosini | Appendix C · §4.3 | 1146 | ` Bisio et al. 2015 ` |
| 24 | E. A. Martinez et al. | §4.3 | 691 | ` Martinez et al. 2016 ` |
| 25 | R. C. Farrell, M. Illa, A. N. Ciavarella and M. J. Savage | §4.3 | 691 | ` Farrell et al. 2024a ` |
| 26 | R. C. Farrell, M. Illa, A. N. Ciavarella and M. J. Savage | §4.3 | 691 | ` Farrell et al. 2024b ` |
| 27 | Ethereum.org contributors | §6.2 | 774 | ` Ethereum.org 2026 ` |
| 28 | Arbitrum | Appendix C · §6.2 | 1833 | ` Arbitrum n.d. ` |
| 29 | RISC Zero | §2.1 | 193 | ` RISC Zero n.d. ` |
| 30 | Y. Romailler | §4 | 404 | ` Romailler 2023 ` |
| 31 | F. Hoffmann | §6 | 756 | ` Hoffmann 2022 ` |
| 32 | A. Merlina, T. Garrett and R. Vitenberg | §6 | 756 | ` Merlina et al. 2024 ` |
| 33 | Gridcoin | §6.1 | 762 | ` Gridcoin n.d. ` |
| 34 | F. Hoffmann and U. Kebschull | §1 | 120 | ` Hoffmann and Kebschull 2023 ` |
| 35 | M. H. Amin et al. | §6.3 | 806 | ` Amin et al. 2025 ` |
| 36 | Lattice | §8 | 849 | ` Lattice n.d. ` |
| 37 | Dark Forest Team | §7 | 812 | ` Dark Forest Team 2020 ` |
| 38 | Ledger Universe | §8 | 857 | ` Ledger Universe 2026a ` |
| 39 | Ledger Universe | Appendix E · §4.3 | 2208 | ` Ledger Universe 2026b ` |
| 40 | Ledger Universe | Appendix C · §6.2 | 1825 | ` Ledger Universe 2026c ` |
| S1 | O. Hahn and T. Abel | §7.2 | 821 | ` Hahn and Abel 2011 ` |
| S2 | D. Levesque and L. Verlet | Appendix C · §4.2 | 1138 | ` Levesque and Verlet 1993 ` |
| S3 | W. Myrvold, M. Genovese and A. Shimony | Appendix C · §4.3 | 1146 | ` Myrvold et al. 2024 ` |
| S4 | A. A. Abdo et al. | §9.3 | 912 | ` Abdo et al. 2009 ` |
| S5 | TechSpot | §8 | 853 | ` TechSpot 2025 ` |
| S6 | IBM Quantum | §8 | 850 | ` IBM Quantum 2026 ` |
| S7 | Amazon Web Services | §8 | 850 | ` Amazon Web Services n.d. ` |
| S8 | N. Avan-Nomayo | §8 | 849 | ` Avan-Nomayo 2025 ` |
| S9 | W. Tang | §8 | 849 | ` Tang 2019 ` |
| S10 | V. Buterin and M. Swende | §8 | 849 | ` Buterin and Swende 2020 ` |
| S11 | A. Fenton | §8 | 849 | ` Fenton 2025 ` |

## Every edit

Line numbers refer to the two Markdown files in the order shown. A dash marks an insertion. Each row gives literal Markdown, including punctuation and link destinations. The symbol `\n` denotes a line break inside a replacement. The register records both table headers, all source rows and the three project and review credits moved to Appendix D. Blank lines around the tables and change note provide Markdown spacing.

### Front matter and Sections 1–5

| Section | v1.0.23 line | v1.0.24 line | Old phrase | New phrase |
| --- | ---: | ---: | --- | --- |
| Front matter | 5 | 5 | ` [https://github.com/ChapmIndustries/simulation-theory] ` | ` [ChapmIndustries/simulation-theory] ` |
| Front matter | 7 | 7 | ` White paper v1.0.23 ` | ` White paper v1.0.24 ` |
| Front matter | 7 | 7 | ` rewritten related work with checked references ` | ` related work with citations throughout the paper ` |
| §1 | 40 | 40 | ` interact only with nearby parts. ` | ` interact only with nearby parts (Zuse 1969). ` |
| §1 | 86 | 86 | ` particular directions of motion. ` | ` particular directions of motion (Frisch et al. 1986, Wolfram 1986). ` |
| §1 | 92 | 92 | ` collide according to specified rules. ` | ` collide according to specified rules (Frisch et al. 1986, Wolfram 1986). ` |
| §1 | 120 | 120 | ` useful work.** ` | ` useful work.** Gridcoin rewards volunteer computing (Gridcoin n.d.). HEPchain proposes using particle physics simulations for mining (Hoffmann and Kebschull 2023). ` |
| §1 | 124 | 124 | ` audit selected calculations ` | ` audit selected calculations (Anderson 2020, Sarmenta 2001) ` |
| §1 | 132 | 132 | ` compared with theoretical predictions. ` | ` compared with theoretical predictions (Martinez et al. 2016, Farrell et al. 2024a, 2024b). ` |
| §1 | 140 | 140 | ` counts particles on a grid using whole numbers. ` | ` counts particles on a grid using whole numbers (Frisch et al. 1986, Wolfram 1986). ` |
| §1 | 148 | 148 | ` a single particle hops along a line. ` | ` a single particle hops along a line (Kempe 2003). ` |
| §1 | 148 | 148 | ` The other failed. ` | ` The other failed. See the project’s [Fez](../runs/2026-12-14_walk_momentum_v2_ibm_fez.md) and [Kingston](../runs/2026-12-13_walk_momentum_ibm_kingston.md) interference tests. ` |
| §1 | 159 | 159 | ` an electric field along a line. ` | ` an electric field along a line (Martinez et al. 2016). ` |
| §1 | 159 | 159 | ` The frozen test ` | ` [The frozen test](../runs/2026-12-23_schwinger_v1_ibm_kingston.md) ` |
| §1 | 169 | 169 | ` a shared verification protocol. ` | ` a shared verification protocol. Section 9.1 compares two ways to reward scientific computing (Gridcoin n.d., Hoffmann and Kebschull 2023). ` |
| §2.1 | 193 | 193 | ` with the recorded commitment. ` | ` with the recorded commitment. A checker can also verify a receipt for a program and its public outputs in a system such as the RISC Zero virtual machine (RISC Zero n.d.). ` |
| §2.2 | 207 | 207 | ` recalculate selected regions and compare the answers. ` | ` recalculate selected regions and compare the answers (Anderson 2020 on replication, Sarmenta 2001 on spot checks). ` |
| §2.2 | 211 | 211 | ` Spot checks can miss incorrect calculations. ` | ` Spot checks can miss incorrect calculations. Compare checks on test jobs (Sarmenta 2001), hidden targets in a search (Golle and Mironov 2001) and full duplicate jobs (Anderson 2020). ` |
| §2.4 | 239 | 239 | ` end up in opposite neighbours. ` | ` end up in opposite neighbours (Frisch et al. 1986). ` |
| §3.1 | 271 | 271 | ` hexagonal arrangement of neighboring cells. ` | ` hexagonal arrangement of neighboring cells (Frisch et al. 1986). ` |
| §3.1 | 275 | 275 | ` A square grid favors certain directions. ` | ` A square grid favors certain directions (Hardy et al. 1973, Wolfram 1986, §3.2). ` |
| §3.1 | 277 | 277 | ` **low-order directional symmetry** means here. ` | ` **low-order directional symmetry** means here (Frisch et al. 1986, Wolfram 1986, §3.2). ` |
| §3.2 | 291 | 291 | ` six directional particle channels. ` | ` six directional particle channels (Frisch et al. 1986). ` |
| §4 | 399 | 399 | ` Pomeau, respectively. ` | ` Pomeau, respectively (Hardy et al. 1973, Frisch et al. 1986). ` |
| §4 | 402 | 402 | ` alternating signs across rows. ` | ` alternating signs across rows (Zanetti 1989). ` |
| §4 | 403 | 403 | ` an electric field along a line. ` | ` an electric field along a line (Martinez et al. 2016). ` |
| §4 | 404 | 404 | ` for everyone to use. ` | ` for everyone to use. One example is drand (Romailler 2023). ` |
| §4.1 | 414 | 414 | ` according to local rules. ` | ` according to local rules (Frisch et al. 1986). ` |
| §4.1 | 416 | 416 | ` in their assigned directions. ` | ` in their assigned directions (Frisch et al. 1986). ` |
| §4.1 | 418 | 418 | ` during ordinary collisions. ` | ` during ordinary collisions (Frisch et al. 1986). ` |
| §4.1 | 422 | 422 | ` Our model departs slightly from it. ` | ` In this lattice gas the flow equation can depend on the observer’s speed (Wolfram 1986, §2.6). ` |
| §4.1 | 424 | 424 | ` Frisch, Hasslacher, and Pomeau. ` | ` Frisch, Hasslacher, and Pomeau (Frisch et al. 1986). ` |
| §4.1 | 426 | 426 | ` six moving directions. ` | ` six moving directions (Frisch et al. 1986). ` |
| §4.1 | 428 | 428 | ` additional conserved quantities. ` | ` additional conserved quantities (Hardy et al. 1973, Margolus et al. 1985, Wolfram 1986). ` |
| §4.1 | 432 | 432 | ` aspects of continuous fluid motion. ` | ` aspects of continuous fluid motion (Frisch et al. 1986, Wolfram 1986). ` |
| §4.1 | 434 | 434 | ` directional effects in the results. ` | ` directional effects in the results (Frisch et al. 1986, Wolfram 1986). ` |
| §4.1 | 440 | 440 | ` 0.7071 cells per tick. ` | ` 0.7071 cells per tick (Wolfram 1986, Eq. 2.6.6). ` |
| §4.1 | 440 | 440 | ` We measured ` | ` [We measured](../runs/2026-12-12_fhp_sound_prereg.md) ` |
| §4.1 | 452 | 452 | ` successive collisions as unrelated. ` | ` successive collisions as unrelated (Wolfram 1986, pp. 500–501). ` |
| §4.1 | 452 | 452 | ` the first wavelength ` | ` [the first wavelength](../runs/2026-12-12_fhp_viscosity_prereg.md) ` |
| §4.1 | 452 | 452 | ` A longer ripple ` | ` [A longer ripple](../runs/2026-12-12_fhp_viscosity_sources.md) ` |
| §4.1 | 458 | 458 | ` each collision forgets the past. ` | ` each collision forgets the past (Wolfram 1986, pp. 500–501). ` |
| §4.1 | 466 | 466 | ` published FHP measurements disagree with one another and are compared in a [literature note](research/fhp_viscosity_literature_v0.1.md). ` | ` published FHP measurements disagree with one another. Our [literature note](research/fhp_viscosity_literature_v0.1.md) compares the estimates and discusses earlier channel experiments (Kadanoff et al. 1989). ` |
| §4.1 | 476 | 476 | ` flow through a channel ` | ` [flow through a channel](../runs/2026-12-12_fhp_poiseuille.md) ` |
| §4.1 | 476 | 476 | ` measurements from decaying waves. ` | ` measurements from decaying waves. Earlier experiments used the parabolic flow profile in a channel to study lattice gas behaviour (Kadanoff et al. 1989). ` |
| §4.1 | 486 | 486 | ` three extra totals called **staggered momenta**. ` | ` three extra totals called **staggered momenta** (Zanetti 1989, Kadanoff et al. 1989). ` |
| §4.1 | 488 | 488 | ` (Appendix A). ` | ` (Zanetti 1989, Kadanoff et al. 1989). Appendix A gives our [test of these patterns](../runs/2026-12-12_fhp_staggered.md). ` |
| §4.1 | 520 | 520 | ` registered failure** ` | ` registered failure**\n\nAn earlier lattice gas study found logarithmic growth (Kadanoff et al. 1989). We tested our own prediction for its rate. ` |
| §4.1 | 522 | 524 | ` grew faster than predicted ` | ` [grew faster than predicted](../runs/2026-12-12_fhp_green_kubo.md) ` |
| §4.1.1 | 542 | 544 | ` two alternative outgoing pairs. ` | ` two alternative outgoing pairs (Frisch et al. 1986). ` |
| §4.2 | 563 | 565 | ` A lattice Boltzmann model using integer arithmetic and carefully accounted rounding. ` | ` A lattice Boltzmann model (d’Humières et al. 2002). We propose integer arithmetic with careful accounting for rounding. ` |
| §4.2 | 565 | 567 | ` Electromagnetism has a limited one-dimensional numerical experiment. ` | ` We tested a one-dimensional version of a grid method for electromagnetism (Yee 1966). ` |
| §4.2 | 567 | 569 | ` reported rounding test ` | ` [reported rounding test](../experiments/integer_yee_rounding.py) ` |
| §4.3 | 593 | 595 | ` charged particles and an electric field. ` | ` charged particles and an electric field (Martinez et al. 2016). ` |
| §4.3 | 665 | 667 | ` through interference. ` | ` through interference (Kempe 2003). ` |
| §4.3 | 689 | 691 | ` one spatial dimension. ` | ` one spatial dimension (Martinez et al. 2016). Earlier hardware experiments prepared the vacuum (Farrell et al. 2024a) and tracked a moving wave packet (Farrell et al. 2024b). ` |
| §4.3 | 697 | 699 | ` registered FAIL ` | ` [registered FAIL](../runs/2026-12-23_schwinger_v1_ibm_kingston.md) ` |
| §5 | 729 | 731 | ` Processors, compilers and maths libraries can also differ in how they combine multiplication and addition. ` | ` Volunteer computing systems must account for differences between machines (Anderson 2020, §3.3). For example, processors, compilers and maths libraries can differ in how they combine multiplication and addition. ` |

### Sections 6–11 and glossary

| Section | v1.0.23 line | v1.0.24 line | Old phrase | New phrase |
| --- | ---: | ---: | --- | --- |
| §6 | 754 | 756 | ` in Bitcoin, miners burn electricity on puzzles whose only use is to be hard. ` | ` in Bitcoin, miners use electricity solving puzzles that help decide who appends a block (Hoffmann 2022, Merlina et al. 2024). ` |
| §6.1 | 757 | 759 | ` their difficulty can be tuned. ` | ` their difficulty can be tuned (Hoffmann 2022, Merlina et al. 2024). ` |
| §6.1 | 757 | 759 | ` The Proof-of-Useful-Work literature (section 9) shows that naive "replace the hash puzzle with science" designs usually break one of the needed properties. ` | ` Replacing a hash puzzle with a scientific calculation can lose a needed property, such as adjustable difficulty or cheap verification (Hoffmann 2022, Merlina et al. 2024). Compare Primecoin (King 2013), Ofelimos (Fitzi et al. 2022) and cuPOW (Komargodski and Weinstein 2025) in Section 9. ` |
| §6.1 | 760 | 762 | ` (ordering and anti-spam). ` | ` (ordering and anti-spam). Gridcoin uses stake for this decision (Gridcoin n.d.). HEPchain and Ofelimos instead build useful work into mining (Hoffmann and Kebschull 2023, Fitzi et al. 2022). ` |
| §6.2 | 770 | 772 | ` This catches widespread errors cheaply: if ` | ` Some systems use separate test jobs (Sarmenta 2001) or hidden search targets (Golle and Mironov 2001). We sample the submitted work itself. With uniform sampling, if ` |
| §6.2 | 771 | 773 | ` chosen after the commitment. ` | ` chosen after the commitment. BOINC also uses independent copies to check results (Anderson 2020). ` |
| §6.2 | 771 | 773 | ` A cheater who corrupts one region every tick is caught within 44 ticks with 99% probability. ` | ` This resembles narrowing a dispute to one execution step (Canetti et al. 2011, Teutsch and Reitwießner 2017). Suppose a worker corrupts one region every tick. With independent draws and honest duplicates, the [predicted](../runs/2026-12-12_pos_audit.md) chance of catching that worker by duplication alone within 44 ticks is 99%. ` |
| §6.2 | 772 | 774 | ` redoes only what depended on it. ` | ` redoes only what depended on it. Optimistic rollups also leave time for challenges (Ethereum.org 2026, Arbitrum n.d.). ` |
| §6.2 | 785 | 787 | ` Planted errors can deter trust in one source at a high enough bond, but never caught the worker comparing two sources. ` | ` Our [planted errors](../runs/2026-12-12_pos_econ.md) can deter trust in one source at a high enough bond, but never caught the [worker comparing two sources](../runs/2026-12-12_pos_adaptive.md). Compare test jobs (Sarmenta 2001) and forced errors (Teutsch and Reitwießner 2017). ` |
| §6.2 | 792 | 794 | ` Auditors may stop checking if they never find mistakes. Teutsch and Reitwießner call this the **verifier’s dilemma** in their 2017 TrueBit paper. Their remedy is to plant deliberate mistakes (**forced errors**). ` | ` BOINC adjusts replication using validation history (Anderson 2020). When checking is costly, auditors have an incentive to skip it. TrueBit discusses this **verifier’s dilemma** and proposes deliberate mistakes (**forced errors**) to reward checking even when genuine mistakes are rare (Teutsch and Reitwießner 2017). ` |
| §6.2 | 794 | 796 | ` (proof of authority). ` | ` (proof of authority). In Ofelimos, the search itself contributes to block production (Fitzi et al. 2022). ` |
| §6.3 | 804 | 806 | ` A 2025 paper ("Blockchain with proof of quantum work", arXiv 2503.14462, D-Wave) demonstrated a blockchain whose proof of work is quantum sampling, verified statistically across four annealing processors. It shows the idea is not fantasy, and its verification method is a template for ours. ` | ` A team using D-Wave hardware demonstrated a blockchain using quantum sampling as proof of work, with statistical checks across four annealing processors (Amin et al. 2025, arXiv 2503.14462). Its verification method is a possible model for ours. ` |
| §7 | 810 | 812 | ` the way a game draws only what is on screen.* ` | ` the way a game draws only what is on screen.* Dark Forest illustrates procedural generation (Dark Forest Team 2020). Our method for deciding which cells to compute follows the light cone in Section 7.3. ` |
| §7.2 | 819 | 821 | ` Combine nearby draws using weights that fade smoothly to zero about 16 cells away, then round to fixed point. This standard approach (Hahn and Abel 2011) lets us generate a patch from nearby seeds. ` | ` Combining draws with distance-dependent weights has a precedent in cosmological simulations (Hahn and Abel 2011). Here the weights would fade smoothly to zero about 16 cells away. We would then round to fixed point. This lets us generate a patch from nearby seeds. ` |
| §8 | 847 | 849 | ` a local Ethereum test network. ` | ` a local Ethereum test network. MUD is an example of a framework for building worlds on Ethereum (Lattice n.d.). ` |
| §8 | 847 | 849 | ` From November 2025 each block had a budget of 60 million gas. ` | ` In November 2025 the block budget rose to 60 million gas (Avan-Nomayo 2025). ` |
| §8 | 847 | 849 | ` Writing a new storage slot (32 bytes of data) costs about 22,100 gas. ` | ` Writing a nonzero value to a new, cold storage slot (32 bytes of data) costs about 22,100 gas (Tang 2019, Buterin and Swende 2020). ` |
| §8 | 847 | 849 | ` proposed 2026 target of about 200 million ` | ` proposed 2026 target of about 200 million (Fenton 2025) ` |
| §8 | 848 | 850 | ` a 2026 promotion lets active users opt in to 180 more minutes over 12 months) or Amazon Braket (per-task plus per-shot fees; check the pricing page before each run) \| Small circuits fit comfortably in free tiers ` | ` a 2026 promotion lets active users opt in to the resource-unit equivalent of 180 more minutes over 12 months, IBM Quantum 2026) or Amazon Braket (per-task plus per-shot fees, Amazon Web Services n.d.). Check the pricing page before each run. \| Local simulation is free. Small hardware jobs may fit IBM’s allowance. ` |
| §8 | 851 | 853 | ` 6,144 CUDA cores. ` | ` 6,144 CUDA cores (TechSpot 2025). ` |
| §8 | 855 | 857 | ` All ten registered checks passed. ` | ` All ten registered checks passed. See the [region audit](../runs/2026-12-13_pos_audit_region.md) (Ledger Universe 2026a). ` |
| §8 | 857 | 859 | ` dilute the spot checks. ` | ` dilute the spot checks. Section 9.1 explains the single-cell prediction for the [uniform audit](../runs/2026-12-13_pos_audit_region.md). The smaller run is in the [pilot note](../runs/2026-12-12_pos_audit.md). ` |
| §9.3 | 909 | 911 | ` the symmetry is still incomplete. ` | ` the symmetry is still incomplete (Frisch et al. 1986, Wolfram 1986, d’Humières et al. 2002). ` |
| §9.3 | 910 | 912 | ` If the slowdown grows in direct proportion to energy, the timing leaves room for only a tiny effect. ` | ` The bound depends on when the photons left the source. Under the study’s assumptions, the timing leaves room for only a tiny slowdown proportional to energy. ` |
| §9.3 | 910 | 912 | ` (Abdo et al., Nature 2009) ` | ` (Abdo et al. 2009) ` |
| §9.4 | 918 | 920 | ` The proof-of-useful-work design being gameable. ` | ` The proof-of-useful-work design being gameable (Hoffmann 2022, Merlina et al. 2024). ` |
| Glossary | 955 | 957 | ` hop between grid cells. ` | ` hop between grid cells (Frisch et al. 1986, d’Humières et al. 2002). ` |
| Glossary | 956 | 958 | ` one tiny step can be checked directly. ` | ` one tiny step can be checked directly (Canetti et al. 2011, Teutsch and Reitwießner 2017, Arbitrum n.d.). ` |
| Glossary | 957 | 959 | ` can be predicted and measured. ` | ` can be predicted and measured (Wolfram 1986, Kadanoff et al. 1989). ` |
| Glossary | 961 | 963 | ` redo the whole region. ` | ` redo the whole region (compare Sarmenta 2001 and Anderson 2020). ` |
| Glossary | 963 | 965 | ` a blockchain technique that accepts results first and allows a period in which anyone can prove them wrong; our challenge window is the same idea. ` | ` a blockchain technique that accepts results provisionally and allows time to challenge them (Ethereum.org 2026, Arbitrum n.d.). Our challenge window serves a similar purpose. ` |
| Glossary | 967 | 969 | ` A lattice gas obeys them on average, with known flaws. ` | ` At low speeds and large scales, averages over a suitable lattice gas can recover their form, with known limitations (Frisch et al. 1986, Wolfram 1986). ` |
| Glossary | 968 | 970 | ` Simple lattice gases break it slightly. ` | ` Simple lattice gases can break this symmetry (Wolfram 1986). ` |
| Glossary | 970 | 972 | ` colliding particles are uncorrelated. ` | ` colliding particles are uncorrelated (Wolfram 1986). ` |
| Glossary | 973 | 975 | ` alternate in sign from row to row. ` | ` alternate in sign from row to row (Zanetti 1989). ` |
| Glossary | 994 | 996 | ` built from a few quantum gates. ` | ` built from a few quantum gates (Martinez et al. 2016). ` |
| Glossary | 995 | 997 | ` updated by local quantum gates. ` | ` updated by local quantum gates (Bisio et al. 2015). ` |

### Sources

| Section | v1.0.23 line | v1.0.24 line | Old phrase | New phrase |
| --- | ---: | ---: | --- | --- |
| Sources | — | 1004 | — | ` References 1–37 cover the work discussed in Sections 9.1 and 9.2. Entries 38–40 identify the project runs and code behind the comparisons. The two Farrell papers cover vacuum preparation (2024a) and hadron dynamics (2024b). An undated page is marked “n.d.” Web pages were checked on 24 December 2026. ` |
| Sources | — | 1006 | — | ` \| No. \| Author \| Year \| Title \| Venue or record \| DOI or link \|\n\| ---: \| --- \| --- \| --- \| --- \| --- \| ` |
| Sources | — | 1008 | — | ` \| 1 \| D. P. Anderson \| 2020 \| BOINC: A Platform for Volunteer Computing \| Journal of Grid Computing 18, 99–122 \| [PDF](https://boinc.berkeley.edu/boinc_a_platform_for_volunteer_computing.pdf) · DOI 10.1007/s10723-019-09497-9 \| ` |
| Sources | — | 1009 | — | ` \| 2 \| L. F. G. Sarmenta \| 2001 \| Sabotage-Tolerance Mechanisms for Volunteer Computing Systems \| IEEE/ACM CCGrid, 337–346 \| [PDF](https://groups.csail.mit.edu/cag/bayanihan/papers/ccgrid01/ccgrid01.pdf) · DOI 10.1109/CCGRID.2001.923211 \| ` |
| Sources | — | 1010 | — | ` \| 3 \| P. Golle and I. Mironov \| 2001 \| Uncheatable Distributed Computations \| CT-RSA, LNCS 2020, 425–440 \| [PDF](https://www.microsoft.com/en-us/research/wp-content/uploads/2001/04/dist.pdf) · DOI 10.1007/3-540-45353-9_31 \| ` |
| Sources | — | 1011 | — | ` \| 4 \| R. Canetti, B. Riva and G. N. Rothblum \| 2011 \| Refereed Delegation of Computation \| Manuscript, 17 February, Protocol II \| [PDF](https://guyrothblum.wordpress.com/wp-content/uploads/2017/08/crr11.pdf) \| ` |
| Sources | 1019 | 1012 | ` - Teutsch and Reitwießner, "A scalable verification solution for blockchains" (TrueBit, 2017; verifier's dilemma, forced errors): https://arxiv.org/abs/1908.04756 ` | ` \| 5 \| J. Teutsch and C. Reitwießner \| 2017 \| A scalable verification solution for blockchains \| TrueBit manuscript, 16 November. Posted as arXiv:1908.04756v1 in 2019 \| [arXiv](https://arxiv.org/abs/1908.04756v1) \| ` |
| Sources | — | 1013 | — | ` \| 6 \| S. King \| 2013 \| Primecoin: Cryptocurrency with Prime Number Proof-of-Work \| Primecoin white paper, 7 July \| [PDF](https://primecoin.io/primecoin-paper.pdf) \| ` |
| Sources | — | 1014 | — | ` \| 7 \| M. Fitzi, A. Kiayias, G. Panagiotakos and A. Russell \| 2022 \| Ofelimos: Combinatorial Optimization via Proof-of-Useful-Work – A Provably Secure Blockchain Protocol \| CRYPTO, LNCS 13508, 339–369 \| [Preprint](https://www.pure.ed.ac.uk/ws/portalfiles/portal/443828958/FitziEtalCRYPTO2022OfelimosCombinatorialOptimization.pdf) · DOI 10.1007/978-3-031-15979-4_12 \| ` |
| Sources | — | 1015 | — | ` \| 8 \| I. Komargodski and O. Weinstein \| 2025 \| Proofs of Useful Work from Arbitrary Matrix Multiplication \| arXiv:2504.09971v4 \| [arXiv](https://arxiv.org/abs/2504.09971v4) \| ` |
| Sources | — | 1016 | — | ` \| 9 \| K. Zuse \| 1969 \| Rechnender Raum (Calculating Space) \| Vieweg, Schriften zur Datenverarbeitung 1. English translation, MIT Project MAC, 1970 \| [PDF](https://people.duke.edu/~ng46/meteorites/nc-meteorites/zuse-rechnenderraum.pdf) \| ` |
| Sources | — | 1017 | — | ` \| 10 \| E. Fredkin \| 1990 \| Digital mechanics: An informational process based on reversible universal cellular automata \| Physica D: Nonlinear Phenomena 45, 254–270 \| [Record](https://scispace.com/papers/digital-mechanics-an-informational-process-based-on-3txzvkqnlf) · DOI 10.1016/0167-2789(90)90186-S \| ` |
| Sources | — | 1018 | — | ` \| 11 \| G. ’t Hooft \| 2016 \| The Cellular Automaton Interpretation of Quantum Mechanics \| Springer, Fundamental Theories of Physics 185 \| [arXiv](https://arxiv.org/abs/1405.1548) · DOI 10.1007/978-3-319-41285-6 \| ` |
| Sources | — | 1019 | — | ` \| 12 \| S. Wolfram \| 2020 \| A Class of Models with the Potential to Represent Fundamental Physics \| Complex Systems 29, 107–536 \| [arXiv](https://arxiv.org/abs/2004.08210) · DOI 10.25088/ComplexSystems.29.2.107 \| ` |
| Sources | 1024 | 1020 | ` - Hardy, Pomeau, de Pazzis, J. Math. Phys. 14, 1746 (1973) ` | ` \| 13 \| J. Hardy, Y. Pomeau and O. de Pazzis \| 1973 \| Time evolution of a two-dimensional model system. I. Invariant states and time correlation functions \| Journal of Mathematical Physics 14, 1746–1759 \| [Record](https://scispace.com/papers/time-evolution-of-a-two-dimensional-model-system-i-invariant-iesjlmff8p) · DOI 10.1063/1.1666248 \| ` |
| Sources | — | 1021 | — | ` \| 14 \| N. Margolus, T. Toffoli and G. Vichniac \| 1985 \| Cellular Automata Supercomputers for Fluid Dynamics Modeling \| MIT Laboratory for Computer Science, Technical Memo MIT/LCS/TM-296 \| [Source](https://dspace.mit.edu/entities/publication/243ad822-8a16-416f-9dc8-88a1397172c2) \| ` |
| Sources | 1023 | 1022 | ` - Frisch, Hasslacher, Pomeau, "Lattice-gas automata for the Navier-Stokes equation", Phys. Rev. Lett. 56, 1505 (1986) ` | ` \| 15 \| U. Frisch, B. Hasslacher and Y. Pomeau \| 1986 \| Lattice-Gas Automata for the Navier-Stokes Equation \| Physical Review Letters 56, 1505–1508 \| [Record](https://openalex.org/W2014786311) · DOI 10.1103/PhysRevLett.56.1505 \| ` |
| Sources | — | 1023 | — | ` \| 16 \| S. Wolfram \| 1986 \| Cellular Automaton Fluids 1: Basic Theory \| Journal of Statistical Physics 45, 471–526 \| [Record](https://openalex.org/W2151177494) · DOI 10.1007/BF01021083 \| ` |
| Sources | 1029 | 1024 | ` - Zanetti, "Hydrodynamics of lattice-gas automata", Phys. Rev. A 40, 1539 (1989) (staggered invariants of FHP) ` | ` \| 17 \| G. Zanetti \| 1989 \| Hydrodynamics of lattice-gas automata \| Physical Review A 40, 1539–1548 \| [Record](https://pubmed.ncbi.nlm.nih.gov/9902290/) · DOI 10.1103/PhysRevA.40.1539 \| ` |
| Sources | 1028 | 1025 | ` - Kadanoff, McNamara, Zanetti, "From automata to fluid flow: comparisons of simulation and theory", Phys. Rev. A 40, 4527 (1989) ` | ` \| 18 \| L. P. Kadanoff, G. R. McNamara and G. Zanetti \| 1989 \| From automata to fluid flow: Comparisons of simulation and theory \| Physical Review A 40, 4527–4541 \| [Record](https://openalex.org/W2070465413) · DOI 10.1103/PhysRevA.40.4527 \| ` |
| Sources | 1005 | 1026 | ` - d'Humières et al., "Multiple-relaxation-time lattice Boltzmann models in three dimensions", Phil. Trans. R. Soc. A 360, 437 (2002): https://doi.org/10.1098/rsta.2001.0955 ` | ` \| 19 \| D. d’Humières, I. Ginzburg, M. Krafczyk, P. Lallemand and L.-S. Luo \| 2002 \| Multiple-relaxation-time lattice Boltzmann models in three dimensions \| Philosophical Transactions of the Royal Society A 360, 437–451 \| [Record](https://openalex.org/W2095283463) · DOI 10.1098/rsta.2001.0955 · [NASA report](https://ntrs.nasa.gov/citations/20020075050) \| ` |
| Sources | 1025 | 1027 | ` - Yee, IEEE Trans. Antennas Propag. 14, 302 (1966) ` | ` \| 20 \| K. S. Yee \| 1966 \| Numerical solution of initial boundary value problems involving Maxwell’s equations in isotropic media \| IEEE Transactions on Antennas and Propagation 14, 302–307 \| [Record](https://scispace.com/papers/numerical-solution-of-initial-boundary-value-problems-1kka1ovapd) · DOI 10.1109/TAP.1966.1138693 \| ` |
| Sources | — | 1028 | — | ` \| 21 \| S. Dürr et al. \| 2008 \| Ab Initio Determination of Light Hadron Masses \| Science 322, 1224–1227 \| [arXiv](https://arxiv.org/abs/0906.3599) · DOI 10.1126/science.1163233 \| ` |
| Sources | — | 1029 | — | ` \| 22 \| J. Kempe \| 2003 \| Quantum random walks: An introductory overview \| Contemporary Physics 44, 307–327 \| [arXiv](https://arxiv.org/abs/quant-ph/0303081) · DOI 10.1080/00107151031000110776 \| ` |
| Sources | 1026 | 1030 | ` - Bisio, D'Ariano, Tosini, "Quantum field as a quantum cellular automaton: the Dirac free evolution in one dimension", Annals of Physics 354, 244 (2015) ` | ` \| 23 \| A. Bisio, G. M. D’Ariano and A. Tosini \| 2015 \| Quantum field as a quantum cellular automaton: The Dirac free evolution in one dimension \| Annals of Physics 354, 244–264 \| [arXiv](https://arxiv.org/abs/1212.2839) · DOI 10.1016/j.aop.2014.12.016 \| ` |
| Sources | 1027 | 1031 | ` - Martinez et al., "Real-time dynamics of lattice gauge theories with a few-qubit quantum computer", Nature 534, 516 (2016), arXiv:1605.04570 ` | ` \| 24 \| E. A. Martinez et al. \| 2016 \| Real-time dynamics of lattice gauge theories with a few-qubit quantum computer \| Nature 534, 516–519 \| [arXiv](https://arxiv.org/abs/1605.04570) · DOI 10.1038/nature18318 \| ` |
| Sources | 1003 | 1032 | ` - Farrell, Illa, Ciavarella, Savage, "Scalable circuits for preparing ground states on digital quantum computers: the Schwinger model vacuum on 100 qubits", PRX Quantum 5, 020315 (2024): https://link.aps.org/doi/10.1103/PRXQuantum.5.020315 ` | ` \| 25 \| R. C. Farrell, M. Illa, A. N. Ciavarella and M. J. Savage \| 2024a \| Scalable Circuits for Preparing Ground States on Digital Quantum Computers: The Schwinger Model Vacuum on 100 Qubits \| PRX Quantum 5, 020315 \| [arXiv](https://arxiv.org/abs/2308.04481v3) · DOI 10.1103/PRXQuantum.5.020315 \| ` |
| Sources | 1004 | 1033 | ` - Farrell, Illa, Ciavarella, Savage, "Quantum simulations of hadron dynamics in the Schwinger model using 112 qubits", Phys. Rev. D 109, 114510 (2024), arXiv:2401.08044 ` | ` \| 26 \| R. C. Farrell, M. Illa, A. N. Ciavarella and M. J. Savage \| 2024b \| Quantum simulations of hadron dynamics in the Schwinger model using 112 qubits \| Physical Review D 109, 114510 \| [arXiv](https://arxiv.org/abs/2401.08044v2) · DOI 10.1103/PhysRevD.109.114510 \| ` |
| Sources | — | 1034 | — | ` \| 27 \| Ethereum.org contributors \| 2026 \| Optimistic Rollups \| Ethereum developer documentation, updated 23 November \| [Source](https://ethereum.org/developers/docs/scaling/optimistic-rollups/) \| ` |
| Sources | 1020 | 1035 | ` - Arbitrum BoLD (interactive bisection, challenge period): https://docs.arbitrum.io/bold/bold-gentle-introduction ` | ` \| 28 \| Arbitrum \| n.d. \| Overview of BoLD · How BoLD bisection works \| Arbitrum documentation \| [Bisection](https://docs.arbitrum.io/how-arbitrum-works/bold/how-bold-bisection-works) · [Overview](https://docs.arbitrum.io/how-arbitrum-works/bold/gentle-introduction) \| ` |
| Sources | — | 1036 | — | ` \| 29 \| RISC Zero \| n.d. \| zkVM Overview \| RISC Zero Developer Docs \| [Source](https://dev.risczero.com/api/zkvm/) \| ` |
| Sources | 1014 | 1037 | ` - drand / League of Entropy randomness beacon: https://drand.love/blog/2023/10/16/quicknet-is-live ` | `` \| 30 \| Y. Romailler \| 2023 \| `quicknet` is live on the League of Entropy mainnet \| drand blog, 16 October \| [Quicknet](https://docs.drand.love/blog/2023/10/16/quicknet-is-live/) · [Beacon](https://drand.love/) \| `` |
| Sources | 1016 | 1038 | ` - Challenges of Proof-of-Useful-Work: https://arxiv.org/abs/2209.03865 ` | ` \| 31 \| F. Hoffmann \| 2022 \| Challenges of Proof-of-Useful-Work (PoUW) \| arXiv:2209.03865 \| [arXiv](https://arxiv.org/abs/2209.03865) \| ` |
| Sources | 1017 | 1039 | ` - On replacing cryptopuzzles with useful computation: https://arxiv.org/abs/2404.15735 ` | ` \| 32 \| A. Merlina, T. Garrett and R. Vitenberg \| 2024 \| On Replacing Cryptopuzzles with Useful Computation in Blockchain Proof-of-Work Protocols \| arXiv:2404.15735v4 \| [arXiv](https://arxiv.org/abs/2404.15735v4) \| ` |
| Sources | — | 1040 | — | ` \| 33 \| Gridcoin \| n.d. \| Gridcoin Whitepaper \| Gridcoin project, draft \| [PDF](https://gridcoin.us/assets/docs/whitepaper.pdf) \| ` |
| Sources | 1018 | 1041 | ` - HEPchain: https://arxiv.org/abs/2304.13507 ` | ` \| 34 \| F. Hoffmann and U. Kebschull \| 2023 \| HEPchain: Novel Proof-of-Useful-Work blockchain consensus for High Energy Physics \| arXiv:2304.13507 \| [arXiv](https://arxiv.org/abs/2304.13507) \| ` |
| Sources | 1015 | 1042 | ` - Blockchain with proof of quantum work: https://arxiv.org/abs/2503.14462 ` | ` \| 35 \| M. H. Amin et al. \| 2025 \| Blockchain with proof of quantum work \| arXiv:2503.14462v1 \| [arXiv](https://arxiv.org/abs/2503.14462v1) \| ` |
| Sources | — | 1043 | — | ` \| 36 \| Lattice \| n.d. \| MUD: Framework for onchain applications \| MUD project site \| [Source](https://mud.dev/) \| ` |
| Sources | — | 1044 | — | ` \| 37 \| Dark Forest Team \| 2020 \| Announcing Dark Forest \| Dark Forest Blog, 2 August \| [Source](https://blog.zkga.me/announcing-darkforest) \| ` |
| Sources | — | 1045 | — | ` \| 38 \| Ledger Universe \| 2026a \| Audit cost at the production region size: FHP-I, k = 64, d = 10% \| Run note, 13 December \| [Run note](../runs/2026-12-13_pos_audit_region.md) \| ` |
| Sources | — | 1046 | — | ` \| 39 \| Ledger Universe \| 2026b \| schwinger-n4-v1 on IBM hardware \| Kingston run note, 23 December \| [Run note](../runs/2026-12-23_schwinger_v1_ibm_kingston.md) \| ` |
| Sources | — | 1047 | — | `` \| 40 \| Ledger Universe \| 2026c \| Proof of Simulation: commit, post-commit challenge, spot audits, duplicates, bisection \| Source code at `25c2931` \| [Uniform checks](../src/simtheory/pos.py) · [Active cells](../src/simtheory/pos_predict.py) \| `` |
| Sources | — | 1049 | — | ` ### Additional sources for methods, hardware and costs ` |
| Sources | — | 1051 | — | ` \| No. \| Author \| Year \| Title \| Venue or record \| DOI or link \|\n\| ---: \| --- \| --- \| --- \| --- \| --- \| ` |
| Sources | 1006 | 1053 | ` - Hahn and Abel, "Multi-scale initial conditions for cosmological simulations" (2011): https://arxiv.org/abs/1103.6031 ` | ` \| S1 \| O. Hahn and T. Abel \| 2011 \| Multi-scale initial conditions for cosmological simulations \| Monthly Notices of the Royal Astronomical Society 415, 2101–2121 \| [arXiv](https://arxiv.org/abs/1103.6031) · DOI 10.1111/j.1365-2966.2011.18820.x \| ` |
| Sources | 1021 | 1054 | ` - Levesque and Verlet, "Molecular dynamics and time reversibility", J. Stat. Phys. 72, 519 (1993): https://link.springer.com/article/10.1007/BF01048022 ` | ` \| S2 \| D. Levesque and L. Verlet \| 1993 \| Molecular dynamics and time reversibility \| Journal of Statistical Physics 72, 519–537 \| [Record](https://scispace.com/papers/molecular-dynamics-and-time-reversibility-25q88i9j0p) · DOI 10.1007/BF01048022 \| ` |
| Sources | 1007 | 1055 | ` - Stanford Encyclopedia of Philosophy, "Bell's Theorem": https://plato.stanford.edu/entries/bell-theorem/ ` | ` \| S3 \| W. Myrvold, M. Genovese and A. Shimony \| 2024 \| Bell’s Theorem \| Stanford Encyclopedia of Philosophy, Spring 2024 edition \| [Source](https://plato.stanford.edu/archives/spr2024/entries/bell-theorem/) \| ` |
| Sources | 1013 | 1056 | ` - Abdo et al., "A limit on the variation of the speed of light arising from quantum gravity effects", Nature 462, 331 (2009): https://www.doi.org/10.1038/NATURE08574 ` | ` \| S4 \| A. A. Abdo et al. \| 2009 \| A limit on the variation of the speed of light arising from quantum gravity effects \| Nature 462, 331–334 \| [Record](https://openalex.org/W1986842102) · DOI 10.1038/nature08574 · [Preprint](https://arxiv.org/abs/0908.1832) \| ` |
| Sources | 1009 | 1057 | ` - RTX 5070 specifications (12 GB GDDR7, 672 GB/s, 6,144 CUDA cores): https://techpowerup.com/review/nvidia-geforce-rtx-5070-founders-edition/single-page.html ` | ` \| S5 \| TechSpot \| 2025 \| Nvidia GeForce RTX 5070 \| GPU specifications, 2025 model \| [Source](https://www.techspot.com/specs/gpu/305060-nvidia-geforce-rtx-5070.html) \| ` |
| Sources | 1002 | 1058 | ` - IBM Quantum plans overview, re-checked 2026-12-12 (Open Plan: RU equivalent of 10 minutes per 28-day rolling window; 2026 promotion): https://quantum.cloud.ibm.com/docs/guides/plans-overview ` | ` \| S6 \| IBM Quantum \| 2026 \| Plans overview \| IBM Quantum Platform documentation, Open Plan \| [Source](https://quantum.cloud.ibm.com/docs/en/ibm-quantum-platform/plans-overview) \| ` |
| Sources | 1010 | 1059 | ` - Amazon Braket pricing: https://aws.amazon.com/braket/pricing/ ` | ` \| S7 \| Amazon Web Services \| n.d. \| Amazon Braket pricing \| AWS pricing, quantum processors \| [Source](https://aws.amazon.com/braket/pricing/) \| ` |
| Sources | 1011 | 1060 | ` - Ethereum block gas limit raised to 60M (Nov 2025): https://www.theblock.co/post/380687/ethereum-block-gas-limit-fusaka ` | ` \| S8 \| N. Avan-Nomayo \| 2025 \| Ethereum raises block gas limit to 60M as ecosystem throughput hits new records ahead of Fusaka upgrade \| The Block, 27 November \| [Source](https://www.theblock.co/post/380687/ethereum-block-gas-limit-fusaka) \| ` |
| Sources | — | 1061 | — | ` \| S9 \| W. Tang \| 2019 \| EIP-2200: Structured Definitions for Net Gas Metering \| Ethereum Improvement Proposals \| [Source](https://eips.ethereum.org/EIPS/eip-2200) \| ` |
| Sources | 1012 | 1062 | ` - Ethereum storage gas (SSTORE 20,000 + 2,100 cold access, EIP-2929): https://eips.ethereum.org/EIPS/eip-2929 ` | ` \| S10 \| V. Buterin and M. Swende \| 2020 \| EIP-2929: Gas cost increases for state access opcodes \| Ethereum Improvement Proposals \| [Source](https://eips.ethereum.org/EIPS/eip-2929) \| ` |
| Sources | 1022 | 1063 | ` - Ethereum 2026 gas-limit plans: https://cointelegraph.com/news/ethereum-2026-glamsterdam-hegota-fork-scaling ` | ` \| S11 \| A. Fenton \| 2025 \| Ethereum in 2026: Glamsterdam and Hegota forks, L1 scaling and more \| Cointelegraph Magazine, 25 December \| [Source](https://cointelegraph.com/news/ethereum-2026-glamsterdam-hegota-fork-scaling) \| ` |

### Appendices A–C

| Section | v1.0.23 line | v1.0.24 line | Old phrase | New phrase |
| --- | ---: | ---: | --- | --- |
| Appendix A | 1036 | 1069 | ` they were run. ` | ` they were run. Our collision rule follows the six-direction lattice gas (Frisch et al. 1986). ` |
| Appendix A | 1038 | 1071 | ` c_s = 0.7078 ± 0.0013 ` | ` [c_s = 0.7078 ± 0.0013](../runs/2026-12-12_fhp_sound_prereg.md) ` |
| Appendix A | 1038 | 1071 | ` ν = 0.692 ± 0.011 ` | ` [ν = 0.692 ± 0.011](../runs/2026-12-12_fhp_viscosity_prereg.md) ` |
| Appendix A | 1039 | 1072 | ` (mode-coupling theory; measured in lattice gases by Kadanoff, McNamara and Zanetti, 1989) ` | ` in mode-coupling theory. A lattice gas experiment observed this trend (Kadanoff et al. 1989) ` |
| Appendix A | 1039 | 1072 | ` We predicted the growth rate ` | ` [We predicted the growth rate](../runs/2026-12-12_fhp_green_kubo.md) ` |
| Appendix A | 1041 | 1074 | ` Gas driven down a channel between bounce-back walls, measured from the curvature of the steady velocity profile, agrees with the shear-wave value at the same wavenumber: ` | ` An earlier lattice gas study examined the parabolic profile of channel flow (Kadanoff et al. 1989). We drove gas down a channel between bounce-back walls and estimated viscosity from the curvature of the steady velocity profile. Our [channel result](../runs/2026-12-12_fhp_poiseuille.md) agrees with the shear-wave value at the same wavenumber: ` |
| Appendix A | 1042 | 1075 | ` the staggered momenta, that no real fluid has. ` | ` the staggered momenta, that no real fluid has (Zanetti 1989, Kadanoff et al. 1989). ` |
| Appendix A | 1042 | 1075 | ` all nine registered cases ` | ` [all nine registered cases](../runs/2026-12-12_fhp_staggered.md) ` |
| Appendix B | 1052 | 1085 | ` forced errors about 1% ` | ` forced errors (an idea from TrueBit, Teutsch and Reitwießner 2017) about 1% ` |
| Appendix B | 1056 | 1089 | ` The verifier's dilemma is sharpest on the input side: ` | ` The verifier's dilemma (Teutsch and Reitwießner 2017) is sharpest on the input side in our test: ` |
| Appendix B | 1056 | 1089 | ` Planted bad openings at rate f deter ` | ` Our analogue of a test job (Sarmenta 2001) is an opening known to be wrong. Planted bad openings at rate f deter ` |
| Appendix B | 1058 | 1091 | ` The split audit is now the reference audit. ` | ` The split audit is now the reference audit. See the [split-audit run](../runs/2026-12-13_pos_predict.md) and the [active-cell selection code](../src/simtheory/pos_predict.py) (Ledger Universe 2026c). ` |
| Appendix C · §3.1 | 1096 | 1129 | ` the hexagonal lattice in 2D (section 4.1) or weighted velocity sets in 3D. ` | ` the hexagonal lattice in 2D (Section 4.1, Frisch et al. 1986, Wolfram 1986) or weighted velocity sets in 3D (d’Humières et al. 2002). ` |
| Appendix C · §3.5 | 1101 | 1134 | ` then over the Merkle tree to the first differing cell. ` | ` then over the Merkle tree to the first differing cell. The first search resembles a dispute over a sequence of execution steps (Canetti et al. 2011, Teutsch and Reitwießner 2017, Arbitrum n.d.). The second locates a cell within a layer. ` |
| Appendix C · §4.2 | 1105 | 1138 | ` The Yee scheme (1966) updates electric and magnetic fields from neighbours only, and light waves emerge travelling at a finite speed. ` | ` The grid scheme updates electric and magnetic fields from neighbours only, and light waves emerge travelling at a finite speed (Yee 1966). ` |
| Appendix C · §4.2 | 1105 | 1138 | ` experiments/integer_yee_1d.py ` | ` [experiments/integer_yee_1d.py](../experiments/integer_yee_1d.py) ` |
| Appendix C · §4.2 | 1105 | 1138 | ` experiments/integer_yee_rounding.py ` | ` [experiments/integer_yee_rounding.py](../experiments/integer_yee_rounding.py) ` |
| Appendix C · §4.2 | 1106 | 1139 | ` 2D Yee (TE mode) ` | ` 2D transverse electric (TE) mode on a staggered grid (Yee 1966) ` |
| Appendix C · §4.3 | 1113 | 1146 | ` locality of outcomes. ` | ` locality of outcomes (Myrvold et al. 2024). ` |
| Appendix C · §4.3 | 1113 | 1146 | ` quantum cellular automata ` | ` quantum cellular automata (Bisio et al. 2015) ` |
| Appendix C · §4.3 | 1127 | 1160 | ` The reference walk is an exact integer automaton: its amplitudes ` | ` We implement the Hadamard walk (Kempe 2003) as an exact integer automaton. Its amplitudes ` |
| Appendix C · §4.3 | 1201 | 1234 | ` their electric field on a line. ` | ` their electric field on a line (Martinez et al. 2016). ` |
| Appendix C · §4.3 | 1203 | 1236 | `` Implementation: `src/simtheory/contracts/schwinger.py`; parameters after Martinez et al. (2016). `` | `` In `src/simtheory/contracts/schwinger.py`, the mass and electric-field couplings relative to the hopping strength follow the trapped-ion experiment (Martinez et al. 2016). We chose the gate angles to make the arithmetic exact. `` |
| Appendix C · §6.2 | 1791 | 1824 | ` drand (the League of Entropy) ` | ` drand (League of Entropy, Romailler 2023) ` |
| Appendix C · §6.2 | 1792 | 1825 | ` Auditors recompute k random cells from the committed parent state (checking only conserved totals is not enough: a wrong collision can conserve mass and momentum) (each needs only its neighbours). ` | ` Sarmenta uses separate test jobs with known answers (Sarmenta 2001). Here auditors recompute k random cells from the submitted job. For each FHP-I cell they read its value and those of its six source neighbours in the committed parent state. A wrong collision can conserve mass and momentum, so totals alone cannot settle the question. ` |
| Appendix C · §6.2 | 1792 | 1825 | ` If a fraction f of a region's cells is wrong, the chance of catching it is ` | ` If a fraction f of a region's cells is wrong, the detection probability for independent uniform draws with replacement is ` |
| Appendix C · §6.2 | 1792 | 1825 | ` it is only about 0.2%. ` | ` it is only about 0.2%. The table below uses this approximation. Our [uniform sampler](../src/simtheory/pos.py) draws distinct cells (Ledger Universe 2026c). Section 9.1 gives its single-error calculation. ` |
| Appendix C · §6.2 | 1800 | 1833 | ` For a cheater who corrupts one region every tick, the chance of escaping n ticks is ` | ` Assume independent draws each tick and an honest duplicate. For a cheater who corrupts one region every tick, the [modelled chance](../runs/2026-12-12_pos_audit.md) of escaping duplication alone for n ticks is ` |
| Appendix C · §6.2 | 1800 | 1833 | ` a second, randomly chosen worker. ` | ` a second, randomly chosen worker. Compare BOINC’s use of replication (Anderson 2020). ` |
| Appendix C · §6.2 | 1800 | 1833 | ` This is how optimistic-rollup fraud proofs work. ` | ` The analogy to a verification game is the repeated narrowing of a disagreement (Canetti et al. 2011, Teutsch and Reitwießner 2017). ` |
| Appendix C · §6.2 | 1800 | 1833 | ` Interactive bisection of this kind is used in production by Arbitrum. ` | ` Arbitrum’s BoLD narrows a sequence of execution steps to a single step (Arbitrum n.d.). Our search within a tick narrows a region to a single cell. ` |
| Appendix C · §6.2 | 1801 | 1834 | ` (as with optimistic rollups) ` | ` (compare optimistic rollups, Ethereum.org 2026, Arbitrum n.d.) ` |
| Appendix C · §6.2 | 1801 | 1834 | ` Optimistic rollups on Ethereum use about a week, because they must allow time for strangers to notice and respond. ` | ` A typical Ethereum optimistic rollup allows about a week for challenges (Ethereum.org 2026). This gives independent observers time to notice an error and respond. ` |

### Appendices D–F and review credits

| Section | v1.0.23 line | v1.0.24 line | Old phrase | New phrase |
| --- | ---: | ---: | --- | --- |
| Appendix D | — | 1840 | — | ` **Changes since v1.0.23 (2026-12-24).** ChatGPT (brief QC) merged the 40 references from brief PD with the existing sources and added citations beside the claims they support. Project measurements point to run notes. The two Farrell studies now have separate year labels throughout. The text qualifies the claims about useful work and Galilean invariance, compares the cell search with BoLD bisection and limits the example of a three-dimensional velocity set to D3Q19. Sections 9.1 and 9.2 and all project results are unchanged. ` |
| Sources → Appendix D | 1001 | 1842 | ` - Project repository (experiments/integer_yee_1d.py and the docs/ mirrors of this paper): https://github.com/ChapmIndustries/simulation-theory ` | `` **Earlier review credits.** The project repository linked at the start of the paper holds the experiments, including `experiments/integer_yee_1d.py`, and the paper under `docs/`. `` |
| Sources → Appendix D | 1008 | 1842 | ` - Reviews folded into this version: REVIEW_Physics_v0.3_ChatGPT_2026-12-12, REVIEW_FactCheck_v0.3_Gemini_2026-12-12 and REVIEW_Engineering_v0.3_Grok_2026-12-12 (project Drive folder) ` | `` The v0.3 review record names `REVIEW_Physics_v0.3_ChatGPT_2026-12-12`, `REVIEW_FactCheck_v0.3_Gemini_2026-12-12` and `REVIEW_Engineering_v0.3_Grok_2026-12-12` in the project Drive folder. `` |
| Sources → Appendix D | 1030 | 1842 | `` - Outside reviews of the work folded into v0.8 and v1.0: `docs/reviews/` in the repository (ChatGPT, Grok, Gemini) `` | `` The repository’s `docs/reviews/` directory contains outside reviews by ChatGPT, Grok and Gemini incorporated in v0.8 and v1.0. `` |
| Appendix D | 1807 | 1844 | ` Still to do: merge ChatGPT's 40-entry reference table and line-level citation map into Sources. ` | ` The 40-entry table and citation map were still pending in that version. ` |
| Appendix D | 1833 | 1870 | ` Dirac cellular automata ` | ` Dirac cellular automata (Bisio et al. 2015) ` |
| Appendix D | 1833 | 1870 | ` pair production ` | ` pair production (Martinez et al. 2016) ` |
| Appendix D | 1833 | 1870 | ` 100 qubits for vacuum preparation and 112 for hadron dynamics (Farrell et al., 2024) ` | ` 100 qubits for vacuum preparation (Farrell et al. 2024a) and 112 for hadron dynamics (Farrell et al. 2024b) ` |
| Appendix D | 1833 | 1870 | ` A comparable walk ` | ` [A comparable walk](../runs/2026-12-12_walk_hardware_ibm_fez.md) ` |
| Appendix D | 1833 | 1870 | ` It ran on 2026-12-23 and failed 16 of 17; see section 4.3. ` | ` The [2026-12-23 run](../runs/2026-12-23_schwinger_v1_ibm_kingston.md) passed 16 of 17 checks and received a registered FAIL (Section 4.3). ` |
| Appendix D | 1927 | 1964 | ` The Schwinger model (electrons, positrons and the electric field between them in one dimension) is implemented ` | ` The Schwinger model describes electrons, positrons and the electric field between them in one dimension (Martinez et al. 2016). Our version is implemented ` |
| Appendix D | 1957 | 1994 | ` Farrell et al., Phys. Rev. D 109, 114510 (2024); PRX Quantum 5, 020315 (2024) is the companion 100-qubit vacuum-preparation paper. ` | ` in Phys. Rev. D 109, 114510 (Farrell et al. 2024b). PRX Quantum 5, 020315 (Farrell et al. 2024a) is the companion 100-qubit vacuum-preparation paper. ` |
| Appendix D | 1967 | 2004 | ` Forced errors start at about 1% of regions. ` | ` We propose starting forced errors (Teutsch and Reitwießner 2017) at about 1% of regions. ` |
| Appendix D | 1977 | 2014 | ` model without rest particles ` | ` model without rest particles (Wolfram 1986, Eq. 2.6.6) ` |
| Appendix D | 1978 | 2015 | ` integer lattice Boltzmann method ` | ` integer lattice Boltzmann method (for the underlying method, d’Humières et al. 2002) ` |
| Appendix D | 1979 | 2016 | ` fixed-point Yee scheme ` | ` fixed-point Yee scheme (field layout after Yee 1966) ` |
| Appendix D | 1981 | 2018 | ` only together with stated assumptions ` | ` only together with stated assumptions (Myrvold et al. 2024) ` |
| Appendix D | 1982 | 2019 | ` (Farrell et al., PRX Quantum 2024) as evidence it fits IBM hardware. ` | ` (Farrell et al. 2024b, Phys. Rev. D) as a hardware precedent. ` |
| Appendix D | 1983 | 2020 | ` our citation is correct. ` | ` the original paper is the lattice gas article in Physical Review Letters (Frisch et al. 1986). ` |
| Appendix E · §4.1 | 2050 | 2087 | ` (Hardy, Pomeau, de Pazzis, 1973) uses a square lattice. ` | ` uses a square lattice (Hardy et al. 1973). ` |
| Appendix E · §4.1 | 2051 | 2088 | ` (Frisch, Hasslacher, Pomeau, 1986) uses a hexagonal lattice with six channels. ` | ` uses a hexagonal lattice with six channels (Frisch et al. 1986). ` |
| Appendix E · §4.1 | 2053 | 2090 | ` in the low-speed, small-amplitude limit ` | ` in the low-speed, small-amplitude limit (Wolfram 1986, Eq. 2.6.6) ` |
| Appendix E · §4.1 | 2089 | 2126 | ` D3Q19 or D3Q27 velocity sets; d'Humières et al. 2002 is the standard reference for the multiple-relaxation-time version. ` | ` The D3Q19 velocity set supports a multiple-relaxation-time model (d’Humières et al. 2002). ` |
| Appendix E · §4.1.1 | 2096 | 2133 | ` The six FHP velocities point at 60° steps ` | ` The six FHP velocities point at 60° steps (Frisch et al. 1986) ` |
| Appendix E · §4.1.1 | 2098 | 2135 | `` (both `(0, 0)`), chosen by `hash(seed, tick, cell)`. `` | `` with momentum `(0, 0)` in both cases (Frisch et al. 1986). Our rule chooses the rotation using `hash(seed, tick, cell)`. `` |
| Appendix E · §4.1.1 | 2099 | 2136 | `` `(0, 1) + (−1, 0) + (1, −1) = (0, 0)`. `` | `` `(0, 1) + (−1, 0) + (1, −1) = (0, 0)` (Frisch et al. 1986). `` |
| Appendix E · §4.2 | 2115 | 2152 | ` (the Yee scheme, 1966) ` | ` (Yee 1966) ` |
| Appendix E · §4.3 | 2121 | 2158 | ` locality of outcomes. ` | ` locality of outcomes (Myrvold et al. 2024). ` |
| Appendix E · §4.3 | 2171 | 2208 | ` quantum-block references: ` | ` quantum-block references: earlier hardware studies (Martinez et al. 2016, Farrell et al. 2024a, 2024b) and our [Kingston run note](../runs/2026-12-23_schwinger_v1_ibm_kingston.md) (Ledger Universe 2026b). Project records include ` |
| Appendix E · §4.1 | 2194 | 2231 | ` a smoother **lattice Boltzmann method** track using wide integer arithmetic with conservative rounding leftovers. ` | ` a smoother approach based on the **lattice Boltzmann method** (d’Humières et al. 2002). For the latter we plan to use wide integer arithmetic and retain rounding remainders to preserve the totals. ` |
| Appendix E · §4.2 | 2198 | 2235 | ` the standard grid method for electromagnetic waves (the **Yee scheme**, which updates electric and magnetic fields on staggered grid positions) ` | ` the **Yee scheme** for electromagnetic waves, with electric and magnetic fields on staggered grid positions (Yee 1966, Fig. 1), ` |
| Appendix F | 2213 | 2250 | ` A plausible cause is correlated re-collisions, which the simple theory ignores and which are long-lived in two-dimensional fluids, but the project's own quantitative prediction of logarithmic growth failed. ` | ` A plausible cause is correlated re-collisions, which the simple theory ignores (Wolfram 1986). Earlier lattice gas simulations found logarithmic growth (Kadanoff et al. 1989). The project’s own [quantitative prediction of the growth rate](../runs/2026-12-12_fhp_green_kubo.md) failed. ` |
| Appendix F | 2226 | 2263 | ` when a cell holds a head-on pair ` | ` when a cell holds a head-on pair (Frisch et al. 1986) ` |

## Relative file checks

Each of these paths resolved from the paper’s directory at `25c29318d01abf229fab6ef658078335ae91de31`. The last column identifies the Git blob returned for the target.

| Target from docs/ | Uses | Git blob |
| --- | ---: | --- |
| `../experiments/fhp_pair_closure_long_lag.py` | 1 | `3978bb1743a3103e7e487cd52663d87258c78bc1` |
| `../experiments/integer_yee_1d.py` | 1 | `07a68fade92e63b46f2bf01c01d379e7ad0bbb77` |
| `../experiments/integer_yee_rounding.py` | 2 | `eb0c9c5ae96e8830ce70981f20299fa3de0c5d22` |
| `../runs/2026-12-12_fhp_green_kubo.md` | 3 | `b1ee900e8247636ab43df64fe263b4228fa67b41` |
| `../runs/2026-12-12_fhp_poiseuille.md` | 2 | `4b6d7d28da8399e8e59bd0e07f9b7cf0010f1fce` |
| `../runs/2026-12-12_fhp_sound_prereg.md` | 2 | `b4244ebc4e36e63cf044c85eee4e5470e8086ded` |
| `../runs/2026-12-12_fhp_staggered.md` | 2 | `de3c593a1c511521a0f4568d52b4c2f7c2c585b4` |
| `../runs/2026-12-12_fhp_viscosity_prereg.md` | 2 | `7f48c8a0e7d609d05a5a98d252e224fcd825e77f` |
| `../runs/2026-12-12_fhp_viscosity_sources.md` | 1 | `fed2638f5502d65c1bdfbc5181d6f4a173215ac2` |
| `../runs/2026-12-12_pos_adaptive.md` | 1 | `54e03957895cdcad0952f80d3d377f2e70879a47` |
| `../runs/2026-12-12_pos_audit.md` | 3 | `e1ea68e41c8ea0c5e5bb4a94b569a96a55db105f` |
| `../runs/2026-12-12_pos_econ.md` | 1 | `7fa1f735eb499bd42783c55fcf23800a47e2327c` |
| `../runs/2026-12-12_walk_hardware_ibm_fez.md` | 1 | `4c2b7e96522bd825307a1ced1107f1fd20df77b1` |
| `../runs/2026-12-13_pos_audit_region.md` | 4 | `b64d3950714abb18263d5161657f7339ec32b68a` |
| `../runs/2026-12-13_pos_predict.md` | 1 | `c6021239410ac2e5b0074af060eb87a38b985d24` |
| `../runs/2026-12-13_walk_momentum_ibm_kingston.md` | 1 | `5ce2a9d49f79a6b25b5a1ed3dfc183e49bca49a3` |
| `../runs/2026-12-14_walk_momentum_v2_ibm_fez.md` | 1 | `81354c91c0dc0162f38adfe39e2704b205b42bd6` |
| `../runs/2026-12-17_qblock_steer_v7.md` | 1 | `24060636e258ba3d869d7ec5d72d572242f1107d` |
| `../runs/2026-12-20_fhp_residual_stress.md` | 1 | `ab42bd7d401eef5124d696ca4c94ef88bba52e81` |
| `../runs/2026-12-20_fhp_residual_stress_REGISTRATION.md` | 1 | `036027494da4bebe8cdd28aefb5c473b8dfdb6cc` |
| `../runs/2026-12-20_q2_followup_REGISTRATION.md` | 1 | `ebdbac1d997f3c4740bb5111d31c99071573fe45` |
| `../runs/2026-12-20_q2_followup_main.md` | 1 | `295966ff054e6ae96ca2c42a9c6f91b2609100a6` |
| `../runs/2026-12-20_sparse_root.md` | 1 | `91d970bb55a79bb22f62f8af7473500c3078e6de` |
| `../runs/2026-12-21_excess_viscosity.md` | 1 | `f5868bd36a110ba2a345ab9b1acd9705bf27f634` |
| `../runs/2026-12-21_pair_closure_long_lag.md` | 1 | `c3ac97f5d736c6d7d0d711bdcba0ebb0542c3b50` |
| `../runs/2026-12-22_closure_second_density.md` | 1 | `0d2c9e24b42fa2f2db0e41e17fffd77fe993c0d1` |
| `../runs/2026-12-22_degree_four.md` | 1 | `79e2e057e884b6cc017b12deea57a23db85fb51b` |
| `../runs/2026-12-22_degree_four_K64_cost.md` | 1 | `56a233ec9bea71ea0162c4dfb4734cb94d87150e` |
| `../runs/2026-12-22_degree_four_REGISTRATION.md` | 1 | `a26517b55330e37209ebf8f6df05e9c00bef7744` |
| `../runs/2026-12-22_degree_four_RESULT.md` | 1 | `d4dbab81581c7d2a5010dfac0b593b00d722b766` |
| `../runs/2026-12-22_triplet_closure.md` | 1 | `e48a33e5cef83dba69e65add4e5453552b143b48` |
| `../runs/2026-12-23_schwinger_v1_ibm_kingston.md` | 7 | `95024239623aa08aaf6f708b60720eae53102d85` |
| `../runs/2026-12-23_three_eighths_RESULT.md` | 1 | `b47df0f4cd766fb8cf9d7a834ef65770599b842f` |
| `../src/simtheory/pos.py` | 2 | `150943e6b0a9a9c6ce704a6ec856b307ffb3f5bb` |
| `../src/simtheory/pos_predict.py` | 2 | `0effd904a7e70f20988da1074205f0ae0afc4ab5` |
| `figures/box_vs_cone.svg` | 1 | `6a96ed9ea547086911385ddd0390e1b3875905d3` |
| `figures/fhp_tick.svg` | 1 | `955b04faa567d417e17a05645369da2268a41bed` |
| `research/excess_viscosity_v0.1.md` | 1 | `e249713af23610786537a527612b447c7bcea431` |
| `research/fhp_viscosity_literature_v0.1.md` | 1 | `d4433b6d615ab7d175eaccded806480a598d1126` |

## Historical file checks

Each historical URL was checked at its own revision. The destination column gives the repository path. A short revision in the paper is preserved here.

| Revision | Destination | Uses | Git blob |
| --- | --- | ---: | --- |
| `245044a1387ba27d2e81d535897bb460c6c45d0b` | `runs/2026-12-13_pos_audit_region.md` | 1 | `b64d3950714abb18263d5161657f7339ec32b68a` |
| `4470158bc72d9c80ce007277868bfe2cc6d7ab97` | `runs/2026-12-13_pos_settle.md` | 1 | `ae9fc9be6fde1dec3044d0f1de5d12b90162bfd5` |
| `4cddd58e4581a593af67aa63213e1f41f9fbf15c` | `tests/golden/tampered_chains_v0_1.json` | 1 | `4cba0f94c8d4181fb89486cfe700442314638c09` |
| `4df834e3325c83b444f16a06d3c370119848b2b9` | `experiments/qblock_abort_retry.py` | 2 | `9203e0cc0440a9716c4b288963af8382ea940829` |
| `4df834e3325c83b444f16a06d3c370119848b2b9` | `experiments/qblock_abort_retry_v3.py` | 2 | `1ced72594e20b783ef324e6200de14f8eed6a820` |
| `4df834e3325c83b444f16a06d3c370119848b2b9` | `experiments/qblock_backdate_v3.py` | 2 | `2c1a4ce6b051e994dd7245896f697cdd34e860ad` |
| `4df834e3325c83b444f16a06d3c370119848b2b9` | `experiments/qblock_backdate_v4.py` | 1 | `0fc1af15d0048d24afda3b391a41d9d96a958620` |
| `4df834e3325c83b444f16a06d3c370119848b2b9` | `experiments/qblock_genesis_grind_v5.py` | 1 | `ff33dc251d10b14fc8f67757221cda629dfb68d6` |
| `4df834e3325c83b444f16a06d3c370119848b2b9` | `experiments/qblock_presign_v4.py` | 1 | `3cb5dd70696c3fe8760ba4e36d8a8657bf02313b` |
| `4df834e3325c83b444f16a06d3c370119848b2b9` | `experiments/qblock_steering_v2.py` | 1 | `4e11790afd5f088133a050957e8f5663e273eb1b` |
| `4df834e3325c83b444f16a06d3c370119848b2b9` | `experiments/qblock_steering_v3.py` | 2 | `c8719c8ffa27f2f1863ca97c2baab8fde43cc166` |
| `4df834e3325c83b444f16a06d3c370119848b2b9` | `src/simtheory/quantum/qblock_audit.py` | 1 | `fe688b632f007b00932e9e965403b5140a142726` |
| `4df834e3325c83b444f16a06d3c370119848b2b9` | `src/simtheory/quantum/qblock_chain2.py` | 1 | `048dc8f17597bbdf6d19146304c4fe0df0200bed` |
| `4df834e3325c83b444f16a06d3c370119848b2b9` | `src/simtheory/quantum/qblock_chain3.py` | 2 | `e396aefc3874b0791290ddb78024ad9a4993ea28` |
| `4df834e3325c83b444f16a06d3c370119848b2b9` | `src/simtheory/quantum/qblock_chain4.py` | 1 | `247dabc675a9dc5957eb0397ba3a04112c20d440` |
| `4df834e3325c83b444f16a06d3c370119848b2b9` | `src/simtheory/quantum/qblock_registration.py` | 1 | `718edd0ffeaeae9f26f86c54bbe08bd418fa4919` |
| `4df834e3325c83b444f16a06d3c370119848b2b9` | `src/simtheory/quantum/qblock_select3.py` | 1 | `e5975b3cbd1b4815ea25896becf8df9865d3843e` |
| `4df834e3325c83b444f16a06d3c370119848b2b9` | `tests/test_qblock_backdate_v3.py` | 1 | `b9445787a6d9cd8fdb56b44a76299b83fcc656eb` |
| `4df834e3325c83b444f16a06d3c370119848b2b9` | `tests/test_qblock_presign_v4.py` | 1 | `5f2619b104e8d9ce22704f819813a1c00482fd50` |
| `4e03c181bc38dd867d31a9176b396e0310907ca6` | `runs/2026-12-13_pos_predict.md` | 1 | `c6021239410ac2e5b0074af060eb87a38b985d24` |
| `64ac1f2ce424ee4b7d3e39a930d39eb2c32b899e` | `runs/2026-12-13_fhp_tail_measured.md` | 1 | `040aab49768a4758fa57eebe6dafcce0c11c5d92` |
| `7dd032a7626c0b5018855793acbe074a99b33d4b` | `runs/2026-12-13_schwinger_v1.md` | 1 | `e089649351c89732ec8ce02ce4d42cee61916251` |
| `cfc1003fee74c0742e97448aa88c474f20b5a2ad` | `runs/2026-12-13_pos_escrow.md` | 1 | `698fba6017ac01eba5c44ada1061e13533fbca2f` |
| `d1469647189c86621e99f54512393231d02f81e4` | `runs/2026-12-12_fhp_tail_box3.md` | 1 | `ab53cd523870b02b6983597bcb43a017a3397347` |
| `d66172d1aa88e91597f2996595fadffef0197245` | `runs/2026-12-13_walk_momentum_plan.md` | 1 | `54beb275afdca9f45f51351fea3d7d6969f361ae` |
| `eb9f2a5` | `runs/2026-12-13_walk_replication_ibm_kingston.md` | 1 | `af0ea0ce4a00c67779c190c9dc878c23b53c5d41` |
| `eb9f2a5` | `runs/quantum/2026-12-13_ibm_kingston.jsonl` | 1 | `2c7acf486c8ddb0a2c019c1e5c7609d5d96ee2cf` |
| `ee597fd6516f81ceab8c7ddc373af41bbcfa3bba` | `runs/2026-12-13_forced_chain_js_replication.md` | 1 | `9922f5ed11864ac786ff2417d462919bf0c6fc0a` |
